"""独立交付编排；默认只读，显式执行且仅消费已有冻结任务。"""

import argparse
import asyncio
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import asdict
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
import os
import re
import zipfile
import io
from pathlib import Path
import sqlite3
from contextlib import closing
from urllib.parse import urlsplit

from .image_executor import Blocked, ImageExecutor, validate_colors
from .image_delivery import DeliveryStore
from .autoexcel.adapter import AutoexcelSettings, Candidate, Selection
from .autoexcel.delivery import AutoexcelDeliveryClient, ReceiptStore
from .config import load_env
from .delivery_manifest import prepare_elasticity


def identity(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def scoped_operation(operation, base_url, shop_id):
    if not isinstance(shop_id, str) or not shop_id.strip():
        raise Blocked('not_ready:explicit_shop_required')
    origin = urlsplit(base_url)
    return identity({'legacy_operation': operation,
                     'server_origin': origin.scheme + '://' + origin.netloc,
                     'shop_id': shop_id})


def incremental_entries(entries, submission_rows):
    """所有已提交或结果未决SPU均排除，不能通过新批次重复提交。"""
    excluded = set()
    for row in submission_rows:
        if row['state'] != 'rejected':
            excluded.update(p['product']['spu'] for p in json.loads(row['body'])['products'])
    return [entry for entry in entries if entry['product']['spu'] not in excluded]


def exact_color_mapping(records, palette):
    """只剥离明确款号和非颜色规格备注，剩余必须逐字命中标准字典。"""
    mapping = {}
    for record in records:
        label = record['color'].strip()
        label = re.sub(r'^\d+(?=[\u4e00-\u9fff])', '', label)
        label = re.sub(r'【(?:直筒裤|无弹|不含腰带)】$', '', label)
        label = re.sub(r'-优选品质$', '', label)
        if label not in palette:
            return None
        mapping[record['id']] = label
    if len(set(mapping.values())) != len(mapping):
        return None
    return mapping


def source_color_rule(records, palette):
    """独立采集色名规则；不推断深浅蓝，不合并同色不同款式。"""
    aliases = {'卡其': '卡其色', '粉色': '粉红色'}
    normalized = []
    for record in records:
        label = record['color'].strip()
        normalized.append({**record, 'color': aliases.get(label, label)})
    return exact_color_mapping(normalized, palette)


class RunnerStore:
    """颜色调用意图及对应源色ID独立持久化，不触碰candidate。"""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        names = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if names - {'delivery_runner_colors'}:
            self.db.close()
            raise Blocked('编排回执必须独立数据库')
        self.db.execute('CREATE TABLE IF NOT EXISTS delivery_runner_colors (id TEXT PRIMARY KEY,state TEXT NOT NULL,mapping TEXT)')
        self.db.commit()

    def reserve(self, key):
        with self.db:
            changed = self.db.execute("INSERT OR IGNORE INTO delivery_runner_colors VALUES(?,'unknown',NULL)", (key,)).rowcount
        row = self.db.execute('SELECT state,mapping FROM delivery_runner_colors WHERE id=?', (key,)).fetchone()
        return bool(changed), row[0], json.loads(row[1]) if row[1] else None

    def finish(self, key, mapping):
        with self.db:
            self.db.execute("UPDATE delivery_runner_colors SET state='complete',mapping=? WHERE id=? AND state='unknown'", (json.dumps(mapping, ensure_ascii=False), key))

    def close(self):
        self.db.close()


class DeliveryRunner:
    def __init__(self, store, executor, client, receipts, palette, output_dir=None):
        self.store, self.executor, self.client = store, executor, client
        self.receipts = receipts
        self._slot_futures = {}
        self._generation_futures = {}
        self.palette = tuple(palette)
        self.output_dir = Path(output_dir or executor.output_dir)
        if not self.output_dir.is_dir():
            raise Blocked('导出目录须已存在')

    def check(self, entry):
        """全部静态业务与身份校验优先，缺失不伪造价格或尺寸。"""
        product, selection = entry.get('product'), entry.get('selection')
        if not isinstance(product, dict) or not isinstance(selection, Selection) or selection.state != 'ready':
            raise Blocked('not_ready:product_or_template')
        candidates = [c for c in selection.candidates if c.template_id == selection.template_id and c.eligible]
        if len(candidates) != 1 or selection.contract_fingerprint != candidates[0].template.get('contractFingerprint'):
            raise Blocked('not_ready:template_evidence')
        allowed = {'spu', 'title', 'englishTitle', 'originalPrice', 'attributes', 'fieldValues', 'fixedOverrides',
                   'fixedAttributeOverrides', 'billingWeightKg', 'templateWeightG', 'warehouseStocks',
                   'warehouseBindings', 'skuWarehouseStocks', 'sizes', 'sizeProfile', 'sizeTable'}
        if set(product) - allowed:
            raise Blocked('not_ready:product_contract')
        # 标题及尺码测量可由下游候选生成；基础货号不能编造。
        if not isinstance(product.get('spu'), str) or not product['spu'].strip():
            raise Blocked('not_ready:spu')
        for field in ('title', 'englishTitle'):
            if field in product and (not isinstance(product[field], str) or len(product[field]) > 1000):
                raise Blocked('not_ready:' + field)
        encoded_price = re.fullmatch(r'[A-Za-z]+(\d+(?:\.\d{1,6})?)-(?:[A-Za-z]+|[23]XLY)\d+', product['spu'].strip(), re.I)
        price_value = encoded_price.group(1) if encoded_price else product.get('originalPrice')
        try:
            if isinstance(price_value, bool) or not re.fullmatch(r'\d+(?:\.\d{1,6})?', str(price_value)):
                raise ValueError
            price = float(price_value)
            if not math.isfinite(price) or price <= 0:
                raise ValueError
        except (ValueError, TypeError):
            raise Blocked('not_ready:originalPrice') from None
        sizes = product.get('sizes')
        if not isinstance(sizes, list) or not sizes or sizes != candidates[0].evidence.get('requested_sizes'):
            raise Blocked('not_ready:complete_sizes')
        table = product.get('sizeTable')
        profiles = candidates[0].evidence.get('matching_size_profiles', [])
        profile = table if table is not None else product.get('sizeProfile')
        if profile is not None and (not isinstance(profile, dict) or not any(
                p.get('group') == profile.get('group') and p.get('type') == profile.get('type') for p in profiles)):
            raise Blocked('not_ready:size_profile')
        if table is not None:
            if (not isinstance(table.get('rows'), list) or
                    any(not isinstance(row, dict) for row in table['rows']) or
                    [row.get('size') for row in table['rows']] != sizes):
                raise Blocked('not_ready:sizeTable')
            for row in table['rows']:
                values = row.get('values')
                if not isinstance(values, dict):
                    raise Blocked('not_ready:measurements')
                for value in values.values():
                    if value == '':
                        continue
                    if isinstance(value, bool) or not re.fullmatch(r'\d+(?:\.\d{1,6})?', str(value)):
                        raise Blocked('not_ready:measurements')
        tasks = [self.store.task(task_id) for task_id in entry.get('task_ids', [])]
        if not tasks or len({t['id'] for t in tasks}) != len(tasks):
            raise Blocked('not_ready:task_ids')
        groups, owner = defaultdict(dict), None
        for task in tasks:
            payload = task['payload']
            self.store.validate_retry(task)
            current = (payload.get('product_key'), payload.get('generation'), payload.get('retry_attempt'))
            owner = current if owner is None else owner
            if current != owner or payload.get('blocked_config') or payload.get('blocked_data'):
                raise Blocked('not_ready:frozen_identity_or_blockers')
            color_id = (payload.get('color') or {}).get('color_option_id')
            if color_id is None:
                raise Blocked('not_ready:source_color_id')
            key = json.dumps(color_id, ensure_ascii=False, sort_keys=True)
            slot = payload.get('slot')
            if slot not in (1, 2, 3) or slot in groups[key]:
                raise Blocked('not_ready:slot_identity')
            groups[key][slot] = task
            if payload.get('normalized_sizes') != sizes:
                raise Blocked('not_ready:frozen_sizes_mismatch')
            if task['generation_status'] == 'blocked':
                raise Blocked('not_ready:frozen_task_blocked')
        frozen_ids = set()
        for row in self.store.db.execute('SELECT id,payload_json FROM image_tasks'):
            payload = json.loads(row['payload_json'])
            if (payload.get('product_key'), payload.get('generation'), payload.get('retry_attempt')) == owner:
                frozen_ids.add(row['id'])
        if frozen_ids != {task['id'] for task in tasks}:
            raise Blocked('not_ready:incomplete_frozen_colors')
        for slots in groups.values():
            if set(slots) != {1, 2, 3} or any(slots[s]['payload'].get('depends_on') != slots[1]['id'] for s in (2, 3)):
                raise Blocked('not_ready:three_slots')
            if not slots[1]['payload'].get('original_images'):
                raise Blocked('not_ready:source_images')
        return groups

    async def retry_entry(self, entry, authorization):
        """已知回执仅续查；无回执失败槽使用一次授权的新身份。"""
        if (authorization.get('attempt') != 1 or authorization.get('authorization') != 'explicit_user_once'
                or not isinstance(authorization.get('queue_id'), str) or not authorization['queue_id']):
            raise Blocked('retry_authorization_required')
        result = deepcopy(entry)
        tasks = [self.store.task(key) for key in entry['task_ids']]
        if any(t['payload'].get('retry_attempt') for t in tasks):
            if not all((t['payload'].get('retry_provenance') or {}).get('authorization') == authorization for t in tasks):
                raise Blocked('retry_budget_exhausted')
            for task in tasks:
                self.store.validate_retry(task)
            return result
        self.check(entry)
        for task in tasks:
            if task['generation_status'] in ('unknown', 'submitted'):
                saved = None
                try:
                    saved = self.executor.receipts.load(task['id'], 'generation')
                except (Blocked, AttributeError):
                    pass
                if task['remote_receipt'] or saved:
                    try:
                        await self.executor.resume_generation(task['id'])
                    except Exception:
                        raise Blocked('retry_remote_generation_requires_resume') from None
            current = self.store.task(task['id'])
            if current['upload_status'] == 'unknown':
                try:
                    await self.executor.resume_upload(task['id'])
                except Exception:
                    try:
                        await self.executor.reconcile_upload(task['id'])
                    except Exception:
                        saved_upload = None
                        try:
                            saved_upload = self.executor.receipts.load(task['id'], 'upload')
                        except (Blocked, AttributeError):
                            pass
                        if saved_upload and saved_upload.get('remote_id'):
                            raise Blocked('retry_remote_upload_requires_reconciliation') from None
                        try:
                            proof = self.executor.receipts.load(task['id'], 'upload_reconciliation')
                        except (Blocked, AttributeError):
                            raise Blocked('retry_remote_upload_requires_reconciliation') from None
                        if proof.get('state') != 'not_found':
                            raise Blocked('retry_remote_upload_requires_reconciliation') from None
        result['task_ids'] = self.store.derive_retry(entry['task_ids'], authorization)
        self.check(result)
        return result

    async def _images(self, task_id):
        task = self.store.task(task_id)
        state = task['generation_status']
        if state == 'planned':
            await self.executor.generate(task_id)
        elif state in ('unknown', 'submitted'):
            await self.executor.resume_generation(task_id)
        elif state != 'generated':
            raise Blocked('not_ready:generation_blocked')
        if self.store.task(task_id)['generation_status'] != 'generated':
            raise Blocked('not_ready:image_missing')

    async def prepare(self, entry):
        groups = self.check(entry)
        entry = deepcopy(entry)
        candidate = next(c for c in entry['selection'].candidates
                         if c.template_id == entry['selection'].template_id and c.eligible)
        fields = candidate.template.get('parsed', {}).get('contract', {}).get('fields', [])
        evidence = [{'path': 'product.title', 'value': value} for value in
                    set(re.findall('中弹|微弹|高弹|无弹', entry['product'].get('title', '')))]
        entry['product'], audit = prepare_elasticity(entry['product'], fields, evidence)
        if audit and audit['basis'] != 'retained_explicit_value':
            entry.setdefault('attribute_preparation', {})['面料'] = audit
        records = []
        for identifier, slots in groups.items():
            payload = slots[1]['payload']
            raw = payload.get('original_option') or {}
            records.append({'id': identifier, 'color': raw.get('label') or raw.get('name') or raw.get('value')
                            or (raw.get('raw') or {}).get('value') or '',
                            'images': payload.get('original_images') or []})
        if not self.palette:
            raise Blocked('not_ready:standard_palette')
        color_task_ids = [(self.store.task(key)['payload'].get('retry_provenance') or {}).get('source_task_id', key)
                          for key in entry['task_ids']]
        color_key = identity({'tasks': sorted(color_task_ids), 'records': records, 'palette': self.palette})
        rule_key = identity({'rule': 'source_color_rule:v1', 'source_color_key': color_key})
        visual_key = identity({'rule': 'visual_color_adjudication:20261111:v1', 'source_color_key': color_key})
        rule_row = self.receipts.db.execute('SELECT state,mapping FROM delivery_runner_colors WHERE id=?', (visual_key,)).fetchone()
        if not rule_row or rule_row[0] != 'complete':
            rule_row = self.receipts.db.execute('SELECT state,mapping FROM delivery_runner_colors WHERE id=?', (rule_key,)).fetchone()
        if rule_row and rule_row[0] == 'complete':
            created, state, mapping = False, 'complete', json.loads(rule_row[1])
        else:
            created, state, mapping = self.receipts.reserve(color_key)
        if created:
            mapping = await self.executor.match_colors('下装', records, self.palette)
            mapping = validate_colors(json.dumps([{'id': k, 'color': v} for k, v in mapping.items()], ensure_ascii=False),
                                      [r['id'] for r in records], self.palette)
            self.receipts.finish(color_key, mapping)
        elif state != 'complete':
            raise Blocked('not_ready:color_result_unknown')
        mapping = validate_colors(json.dumps([{'id': k, 'color': v} for k, v in mapping.items()], ensure_ascii=False),
                                  list(groups), self.palette)
        async def prepare_color(identifier, slots):
            outcomes = await asyncio.gather(*(self._slot(slots[s]['id']) for s in (1, 2, 3)),
                                            return_exceptions=True)
            failures = []
            for slot, value in zip((1, 2, 3), outcomes):
                if isinstance(value, BaseException):
                    task = self.store.task(slots[slot]['id'])
                    failures.append({'slot': slot, 'task_id': task['id'],
                                     'generation': task['generation_status'], 'upload': task['upload_status'],
                                     'error_type': type(value).__name__})
            if failures:
                raise Blocked('not_ready:dependent_image_incomplete:' + json.dumps(failures, separators=(',', ':')))
            return ({'name': mapping[identifier], 'urls': outcomes},
                    {'source_color_id': slots[1]['payload']['color']['color_option_id'],
                     'standard_color': mapping[identifier], 'task_ids': [slots[s]['id'] for s in (1, 2, 3)],
                     'sizes': deepcopy(entry['product']['sizes']),
                     'attribute_preparation': deepcopy(entry.get('attribute_preparation', {}))})
        outcomes = await asyncio.gather(*(prepare_color(k, v) for k, v in groups.items()), return_exceptions=True)
        failures = [v for v in outcomes if isinstance(v, BaseException)]
        if failures:
            raise failures[0]
        return {'product': deepcopy(entry['product']), 'colors': [v[0] for v in outcomes]}, [v[1] for v in outcomes]

    async def _slot(self, task_id):
        if task_id not in self._slot_futures:
            self._slot_futures[task_id] = asyncio.create_task(self._prepare_slot(task_id))
        return await self._slot_futures[task_id]

    async def _prepare_slot(self, task_id):
        task = self.store.task(task_id)
        parent = task['payload'].get('depends_on')
        if parent:
            # 父任务生成即可供参考，不必等待图床上传。
            await self._generated(parent)
        await self._generated(task_id)
        task = self.store.task(task_id)
        if task['upload_status'] in ('pending', 'failed'):
            await self.executor.upload(task_id)
        elif task['upload_status'] == 'unknown':
            await self.executor.resume_upload(task_id)
        task = self.store.task(task_id)
        if task['upload_status'] != 'uploaded' or not task['upload_receipt']:
            raise Blocked('not_ready:upload_missing')
        receipt = json.loads(task['upload_receipt'])
        if not receipt.get('remote_id') or not receipt.get('url'):
            raise Blocked('not_ready:upload_receipt')
        return receipt['url']

    async def _generated(self, task_id):
        if task_id not in self._generation_futures:
            self._generation_futures[task_id] = asyncio.create_task(self._images(task_id))
        return await self._generation_futures[task_id]

    async def _save_export(self, batch_id, export_id):
        data = await self.client.download_export(batch_id, export_id)
        if not isinstance(data, bytes) or not data or len(data) > 64 * 1024 * 1024:
            raise Blocked('not_ready:empty_or_oversized_export')
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                if not {'[Content_Types].xml', 'xl/workbook.xml'} <= set(archive.namelist()) or archive.testzip() is not None:
                    raise ValueError
        except (ValueError, zipfile.BadZipFile, RuntimeError):
            raise Blocked('not_ready:invalid_xlsx_export') from None
        if any(path.is_symlink() for path in (self.output_dir, *self.output_dir.parents)):
            raise Blocked('not_ready:export_symlink')
        filename = 'export-' + identity([batch_id, export_id]) + '.xlsx'
        candidates = [self.output_dir / filename]
        for directory in sorted(self.output_dir.iterdir()):
            if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', directory.name):
                continue
            try:
                date.fromisoformat(directory.name)
            except ValueError:
                continue
            if directory.is_symlink():
                raise Blocked('not_ready:export_symlink')
            if directory.is_dir():
                candidates.append(directory / filename)
        existing = []
        for target in candidates:
            if target.is_symlink():
                raise Blocked('not_ready:export_symlink')
            if target.exists():
                if not target.is_file() or target.read_bytes() != data:
                    raise Blocked('not_ready:export_content_conflict')
                existing.append(target)
        if existing:
            return str(existing[0].resolve())
        # 按首次落盘的北京时间归档；跨天重试只复用上面的原文件。
        directory = self.output_dir / datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d')
        if directory.is_symlink():
            raise Blocked('not_ready:export_symlink')
        directory.mkdir(exist_ok=True)
        target = directory / filename
        if target.is_symlink():
            raise Blocked('not_ready:export_symlink')
        try:
            with target.open('xb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
        except FileExistsError:
            if target.is_symlink():
                raise Blocked('not_ready:export_symlink') from None
            if not target.is_file() or target.read_bytes() != data:
                raise Blocked('not_ready:export_content_conflict') from None
        return str(target.resolve())

    async def run(self, entries, *, submission_plan=None):
        entries = list(entries)
        if len(entries) > 200:
            raise Blocked('not_ready:logical_batch_exceeds_200')
        input_identity = identity([{'product': e['product'], 'tasks': sorted(e['task_ids']),
                                    'selection': asdict(e['selection'])} for e in entries])
        plan_path = Path(submission_plan) if submission_plan else None
        if plan_path and plan_path.exists():
            frozen = json.loads(plan_path.read_text(encoding='utf-8'))
            if frozen['input_identity'] != input_identity:
                raise Blocked('not_ready:frozen_submission_identity_changed')
            entries_by_spu = {e['product']['spu']: e for e in entries}
            ready = [(entries_by_spu[row['spu']], row['product'], row['evidence']) for row in frozen['ready']]
            return await self._submit_ready(ready, frozen['results'])
        self._slot_futures = {}
        self._generation_futures = {}
        ready, results = [], []
        seen, accepted = set(), []
        for entry in entries:
            key = (entry.get('product') or {}).get('spu')
            if key in seen:
                results.append({'state': 'not_ready', 'reason': 'not_ready:duplicate_spu'})
                continue
            seen.add(key)
            accepted.append(entry)
        outcomes = await asyncio.gather(*(self.prepare(entry) for entry in accepted), return_exceptions=True)
        for entry, outcome in zip(accepted, outcomes):
            if isinstance(outcome, BaseException):
                results.append({'state': 'not_ready', 'reason': str(outcome) if isinstance(outcome, Blocked) else 'execution_incomplete'})
            else:
                product, evidence = outcome
                ready.append((entry, product, evidence))
        if plan_path:
            frozen = {'input_identity': input_identity, 'results': results,
                      'ready': [{'spu': e['product']['spu'], 'product': p, 'evidence': v} for e, p, v in ready]}
            with plan_path.open('x', encoding='utf-8') as stream:
                json.dump(frozen, stream, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
        return await self._submit_ready(ready, results)

    async def _submit_ready(self, ready, results):
        grouped = defaultdict(list)
        for entry, product, evidence in ready:
            selection = entry['selection']
            candidate = next(c for c in selection.candidates if c.template_id == selection.template_id)
            grouped[(selection.template_id, selection.contract_fingerprint, str(selection.template_version),
                     candidate.template.get('shopId'))].append((entry, product, evidence))
        for group in grouped.values():
            group.sort(key=lambda row: row[0]['product']['spu'])
            for offset in range(0, len(group), 100):
                chunk = group[offset:offset + 100]
                operation = identity({'products': [p for _, p, _ in chunk], 'tasks': [sorted(e['task_ids']) for e, _, _ in chunk],
                                      'template': chunk[0][0]['selection'].template_id})
                stage, batch_id, checkpoint = 'identity', None, None
                try:
                    legacy_operation = operation
                    settings = getattr(self.client, '_settings', None)
                    if settings is not None:
                        candidate = next(c for c in chunk[0][0]['selection'].candidates
                                         if c.template_id == chunk[0][0]['selection'].template_id)
                        shop_id = candidate.template.get('shopId')
                        if not isinstance(shop_id, str) or not shop_id.strip():
                            raise Blocked('not_ready:explicit_shop_required')
                        if self.client.receipt('batch-' + legacy_operation) is not None:
                            raise Blocked('not_ready:legacy_receipt_requires_reconciliation')
                        operation = scoped_operation(legacy_operation, settings.base_url, shop_id)
                    stage = 'batch'
                    batch = await self.client.create_batch('batch-' + operation, 'selection-' + operation[:16], chunk[0][0]['selection'])
                    if batch.state != 'succeeded':
                        results.append({'state': batch.state, 'stage': 'batch', 'operation_id': operation})
                        continue
                    batch_id = batch.response['batch']['id']
                    stage = 'products'
                    receipt = await self.client.submit_product_groups('products-' + operation, batch_id,
                        [p for _, p, _ in chunk], [e['selection'] for e, _, _ in chunk])
                    if receipt.state != 'succeeded':
                        results.append({'state': receipt.state, 'stage': 'products',
                                        'operation_id': operation, 'batch_id': batch_id})
                        continue
                    checkpoint = {'state': 'waiting', 'stage': 'progress', 'batch_id': batch_id,
                                  'export_operation': 'export-' + operation}
                    stage = 'progress'
                    progress = await self.client.get_progress(batch_id)
                    items = progress.get('items')
                    if not isinstance(items, list) or len(items) != len(chunk) or any(x.get('state') != 'completed' for x in items):
                        results.append({'state': 'waiting', 'stage': 'progress', 'batch_id': batch_id,
                                        'export_operation': 'export-' + operation})
                        continue
                    stage = 'export'
                    export = await self.client.create_export('export-' + operation, batch_id)
                    result = {'state': export.state, 'stage': 'export', 'batch_id': batch_id,
                              'products': len(chunk), 'source_colors': [v for _, _, values in chunk for v in values]}
                    if export.state == 'succeeded':
                        export_id = export.response['export']['id']
                        checkpoint = {**result, 'state': 'waiting', 'export_id': export_id}
                        status = await self.client.get_export(batch_id, export_id)
                        result['state'] = 'waiting'
                        result['export_id'] = export_id
                        if status.get('status') == 'succeeded':
                            result['file'] = await self._save_export(batch_id, export_id)
                            result['state'] = 'completed'
                    results.append(result)
                except Exception as error:
                    diagnostic = {'state': 'not_ready', 'reason': 'downstream_incomplete',
                                  'stage': stage, 'operation_id': operation,
                                  'error_type': type(error).__name__}
                    if batch_id:
                        diagnostic['batch_id'] = batch_id
                    code = getattr(error, 'code', None)
                    if code in ('client_closed', 'http_error', 'transport_timeout_or_connection',
                                'transport_error', 'invalid_response'):
                        diagnostic['error_code'] = code
                    if checkpoint and not isinstance(error, Blocked):
                        checkpoint['diagnostic'] = diagnostic
                        results.append(checkpoint)
                    else:
                        results.append(diagnostic)
        return {'results': results}

    async def reconcile_ready(self, ready, *, batch_id=None):
        """只恢复原冻结组；成功商品回执仅重建等待检查点，未知意图绝不重发。"""
        ready = sorted(ready, key=lambda row: row[0]['product']['spu'])
        if not ready or len(ready) > 100:
            raise Blocked('reconcile_group_size')
        selected = ready[0][0]['selection']
        candidate = next(c for c in selected.candidates if c.template_id == selected.template_id)
        signature = (selected.template_id, selected.contract_fingerprint, selected.template_version,
                     candidate.template.get('shopId'))
        for entry, product, _ in ready:
            current = entry['selection']
            match = next(c for c in current.candidates if c.template_id == current.template_id)
            if (not match.eligible or (current.template_id, current.contract_fingerprint,
                    current.template_version, match.template.get('shopId')) != signature
                    or product['product']['spu'] != entry['product']['spu']):
                raise Blocked('reconcile_frozen_group_mismatch')
        legacy = identity({'products': [p for _, p, _ in ready],
                           'tasks': [sorted(e['task_ids']) for e, _, _ in ready],
                           'template': selected.template_id})
        operation = scoped_operation(legacy, self.client._settings.base_url, signature[3])
        if any(self.client.receipt(prefix + legacy) is not None for prefix in ('products-', 'export-')):
            raise Blocked('reconcile_existing_downstream_intent')
        own_products = self.client.receipt('products-' + operation)
        own_export = self.client.receipt('export-' + operation)
        if ((own_products is not None and own_products.state != 'succeeded')
                or (own_export is not None and (own_products is None or own_export.state != 'succeeded'))):
            raise Blocked('reconcile_existing_downstream_intent')
        if self.client.receipt('batch-' + legacy) is not None:
            raise Blocked('reconcile_legacy_intent')
        spus = {e['product']['spu'] for e, _, _ in ready}
        if len(spus) != len(ready):
            raise Blocked('reconcile_duplicate_spu')
        with self.client.receipts._connect() as db:
            rows = db.execute('SELECT operation_id,body FROM autoexcel_delivery_receipts WHERE scope=?',
                              (self.client._scope,)).fetchall()
        if any(p.get('product', {}).get('spu') in spus for row in rows
               if row[0] != 'products-' + operation
               for p in json.loads(row[1]).get('products', [])):
            raise Blocked('reconcile_existing_spu_intent')
        name = 'selection-' + operation[:16]
        original = self.client.receipt('batch-' + operation)
        if own_products is not None:
            return await self.client.recover_submitted_products(operation, name,
                [p for _, p, _ in ready], [e['selection'] for e, _, _ in ready], batch_id)
        if original is not None and original.state == 'succeeded' and batch_id is None:
            batch_id = (original.response or {}).get('batch', {}).get('id')
        if batch_id:
            if original is None or original.state not in ('unknown', 'succeeded'):
                raise Blocked('reconcile_original_unknown_required')
            await self.client.reconcile_created_batch('batch-' + operation, batch_id, name, selected,
                                                      allow_succeeded=original.state == 'succeeded')
        else:
            if original is not None:
                raise Blocked('reconcile_existing_batch_intent')
            if any(v.get('name') == name for v in await self.client.list_batches()):
                raise Blocked('reconcile_remote_batch_exists')
        return await self._submit_ready(ready, [])

    async def resume_waiting(self, result, *, interval=10, max_polls=180):
        """只续接已提交批次；轮询GET，导出沿用原operation回执。"""
        for item in result['results']:
            if item.get('state') != 'waiting' or not item.get('batch_id'):
                continue
            batch_id = item['batch_id']
            for attempt in range(max_polls):
                if attempt:
                    await asyncio.sleep(interval)
                if item.get('stage') == 'progress':
                    progress = await self.client.get_progress(batch_id)
                    values = progress.get('items')
                    if not values or any(v.get('state') != 'completed' for v in values):
                        continue
                    export = await self.client.create_export(item['export_operation'], batch_id)
                    if export.state != 'succeeded':
                        item['state'] = export.state
                        break
                    item.update(stage='export', export_id=export.response['export']['id'])
                status = await self.client.get_export(batch_id, item['export_id'])
                if status.get('status') == 'succeeded':
                    item['file'] = await self._save_export(batch_id, item['export_id'])
                    item['state'] = 'completed'
                    break
        return result


def inspect_state(path):
    """只读已有交付库；不创建文件、不访问正式选品库。"""
    uri = Path(path).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        names = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if names - {'image_snapshots', 'image_products', 'image_tasks'} or 'image_tasks' not in names:
            raise Blocked('需要独立图片交付状态库')
        rows = db.execute('SELECT generation_status,upload_status,count(*) FROM image_tasks GROUP BY generation_status,upload_status').fetchall()
    return {'execution': 'read_only', 'tasks': [{'generation': a, 'upload': b, 'count': n} for a, b, n in rows]}


def read_entries(path):
    values = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(values, list):
        raise Blocked('执行清单必须是商品数组')
    for entry in values:
        raw = entry['selection']
        entry['selection'] = Selection(**{**raw, 'candidates': tuple(Candidate(**v) for v in raw.get('candidates', []))})
    return values


async def execute(args):
    # 必须显式执行才读取环境配置；不读取或重冻正式候选库。
    if getattr(args, 'wait', False) and (not 1 <= args.poll_interval <= 3600 or not 1 <= args.max_polls <= 10000):
        raise Blocked('轮询间隔或次数无效')
    load_env(args.env_file)
    settings = AutoexcelSettings.from_env()
    settings.validate()
    if os.environ.get('IMAGE_DELIVERY_GENERATION_ENABLED') != 'true':
        raise Blocked('真实生图未显式启用')
    if not args.manifest or not args.output_dir or not args.palette:
        raise Blocked('执行需要完整业务清单、产物目录及标准色字典')
    required = ['IMAGEHOST_BASE_URL', 'IMAGEHOST_USERNAME', 'IMAGEHOST_PASSWORD']
    if any(not os.environ.get(key, '').strip() for key in required):
        raise Blocked('网络执行配置未齐全')
    entries = read_entries(args.manifest)
    palette = [x.strip() for x in Path(args.palette).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
    output = Path(args.output_dir)
    if not output.is_dir():
        raise Blocked('产物目录须已存在')
    inspect_state(args.state_db)
    store = DeliveryStore(args.state_db)
    receipts = RunnerStore(output / 'delivery-runner.sqlite3')
    executor = ImageExecutor(store, output)
    client = AutoexcelDeliveryClient(settings, ReceiptStore(output / 'autoexcel-delivery.sqlite3'))
    try:
        # 验证全清单生图三项配置后才允许任何颜色或下游请求。
        for entry in entries:
            for task_id in entry.get('task_ids', []):
                executor._provider(store.task(task_id)['payload'])
        runner = DeliveryRunner(store, executor, client, receipts, palette)
        checkpoint = output / ('delivery-progress-' + identity(str(Path(args.manifest).resolve())) + '.json')
        if checkpoint.exists():
            result = json.loads(checkpoint.read_text(encoding='utf-8'))
        else:
            # 缺少编排检查点时不能凭变化后的ready子集生成新operation重提旧商品。
            with client.receipts._connect() as receipt_db:
                prior = receipt_db.execute(
                    'SELECT 1 FROM autoexcel_delivery_receipts WHERE scope=? LIMIT 1',
                    (client._scope,)).fetchone()
            if prior:
                raise Blocked('已有下游回执但缺少当前manifest检查点，须对账后按原批次续接')
            result = await runner.run(entries)
            checkpoint.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        if getattr(args, 'wait', False):
            result = await runner.resume_waiting(result, interval=args.poll_interval, max_polls=args.max_polls)
            checkpoint.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        return result
    finally:
        await client.aclose()
        executor.close()
        receipts.close()
        store.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description='独立交付编排；默认只读，不生成或提交商品')
    parser.add_argument('command', nargs='?', choices=['plan', 'status'], default='plan')
    parser.add_argument('--state-db', required=True)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--env-file', default='.env')
    parser.add_argument('--manifest')
    parser.add_argument('--output-dir')
    parser.add_argument('--palette')
    parser.add_argument('--wait', action='store_true')
    parser.add_argument('--poll-interval', type=float, default=10)
    parser.add_argument('--max-polls', type=int, default=180)
    args = parser.parse_args(argv)
    try:
        result = asyncio.run(execute(args)) if args.execute else inspect_state(args.state_db)
    except Exception:
        result = {'state': 'not_ready', 'reason': 'configuration_or_manifest_not_ready'}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
