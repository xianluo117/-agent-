"""显式触发的交付接口与独立回执；不连接选品业务数据库。"""

import asyncio
from copy import deepcopy
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
import urllib.error
import urllib.request
from urllib.parse import quote, urlsplit

from .adapter import AutoexcelClient, AutoexcelError, Selection, _NoRedirect, _text, HTTP_USER_AGENT


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


@dataclass(frozen=True)
class DeliveryReceipt:
    operation_id: str
    state: str
    response: dict | None = None
    error: str | None = None
    evidence: dict | None = None


class ReceiptStore:
    """调用方显式指定独立文件；已有非回执数据库拒绝打开，不保存鉴权信息。"""

    def __init__(self, path):
        self.path = Path(path).resolve()
        if not self.path.parent.is_dir():
            raise ValueError('回执父目录不存在')
        with self._connect() as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables - {'autoexcel_delivery_receipts'}:
                raise ValueError('必须使用独立交付回执数据库')
            db.execute('''CREATE TABLE IF NOT EXISTS autoexcel_delivery_receipts (
                scope TEXT NOT NULL, operation_id TEXT NOT NULL, path TEXT NOT NULL,
                body TEXT NOT NULL, idempotency_key TEXT NOT NULL, state TEXT NOT NULL,
                response TEXT, error TEXT, evidence TEXT, PRIMARY KEY(scope, operation_id))''')

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(str(self.path), timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _receipt(row):
        return DeliveryReceipt(row['operation_id'], row['state'],
                               json.loads(row['response']) if row['response'] else None, row['error'],
                               json.loads(row['evidence']) if row['evidence'] else None)

    def get(self, scope, operation_id):
        with self._connect() as db:
            db.row_factory = sqlite3.Row
            row = db.execute('SELECT * FROM autoexcel_delivery_receipts WHERE scope=? AND operation_id=?',
                             (scope, operation_id)).fetchone()
        return dict(row) if row else None

    def reserve(self, scope, operation_id, path, body, evidence=None):
        _text(operation_id, 128)
        serialized = _json(body)
        if len(serialized.encode()) > 256 * 1024:
            raise ValueError('交付请求超过下游256KB限制')
        key = hashlib.sha256((scope + '\n' + operation_id).encode()).hexdigest()
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            changed = db.execute('''INSERT OR IGNORE INTO autoexcel_delivery_receipts
                (scope,operation_id,path,body,idempotency_key,state,evidence) VALUES (?,?,?,?,?,'intent',?)''',
                                 (scope, operation_id, path, serialized, key, _json(evidence) if evidence else None)).rowcount
            db.row_factory = sqlite3.Row
            row = db.execute('SELECT * FROM autoexcel_delivery_receipts WHERE scope=? AND operation_id=?',
                             (scope, operation_id)).fetchone()
            if row['path'] != path or row['body'] != serialized:
                raise ValueError('交付操作标识已用于其他请求')
        return dict(row), bool(changed)

    def reconcile_batch(self, original, batch):
        evidence = json.loads(original['evidence']) if original['evidence'] else {}
        evidence['reconciliation'] = {
            'method': 'authenticated_get', 'batch_id': batch['id'],
            'original_state': original['state'], 'original_error': original['error'],
            'original_response': json.loads(original['response']) if original['response'] else None,
            'request_sha256': hashlib.sha256(original['body'].encode()).hexdigest(),
        }
        with self._connect() as db:
            changed = db.execute('''UPDATE autoexcel_delivery_receipts
                SET state='succeeded',response=?,error=NULL,evidence=?
                WHERE scope=? AND operation_id=? AND state='unknown' AND path=?
                AND body=? AND idempotency_key=? AND response IS ? AND error IS ? AND evidence IS ?''',
                (_json({'batch': batch}), _json(evidence), original['scope'], original['operation_id'],
                 original['path'], original['body'], original['idempotency_key'],
                 original['response'], original['error'], original['evidence'])).rowcount
            if changed != 1:
                raise ValueError('原回执已变化，禁止覆盖')
        return self._receipt(self.get(original['scope'], original['operation_id']))

    def finish(self, scope, operation_id, state, response=None, error=None):
        with self._connect() as db:
            db.execute('''UPDATE autoexcel_delivery_receipts SET state=?,response=?,error=?
                WHERE scope=? AND operation_id=?''',
                       (state, _json(response) if response is not None else None, error, scope, operation_id))
        return self._receipt(self.get(scope, operation_id))


def _delivery_transport(request, timeout):
    with urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout) as response:
        return response.read(64 * 1024 * 1024 + 1)


def _segment(value):
    return quote(_text(value), safe='')


class AutoexcelDeliveryClient(AutoexcelClient):
    """POST 不自动重试；重启或重复调用返回本地回执，未知结果须显式核查/重放。"""

    def __init__(self, settings, receipts, transport=None):
        super().__init__(settings, transport or _delivery_transport)
        self.receipts = receipts
        # 绑定服务和调用身份，避免同一回执文件在不同服务/账号间混用。
        self._scope = hashlib.sha256((settings.base_url.rstrip('/') + '\n' + settings.api_key).encode()).hexdigest()

    def receipt(self, operation_id):
        row = self.receipts.get(self._scope, operation_id)
        return self.receipts._receipt(row) if row else None

    async def _once(self, path, body=None, key=None):
        headers = {'Authorization': 'Bearer ' + self._settings.api_key, 'Accept': 'application/json',
                   'User-Agent': HTTP_USER_AGENT}
        data = None
        if body is not None:
            headers['Content-Type'] = 'application/json'
            data = _json(body).encode()
        if key is not None:
            headers['Idempotency-Key'] = key
        request = urllib.request.Request(self._settings.base_url.rstrip('/') + path, data=data,
                                         headers=headers, method='POST' if body is not None else 'GET')
        async with self._semaphore:
            if self._closed:
                raise AutoexcelError('client_closed')
            return await asyncio.get_running_loop().run_in_executor(
                self._executor, self._transport, request, self._settings.timeout)

    async def _send_reserved(self, row):
        operation_id = row['operation_id']
        try:
            raw = await self._once(row['path'], json.loads(row['body']), row['idempotency_key'])
            if not isinstance(raw, bytes) or len(raw) > 4 * 1024 * 1024:
                raise ValueError
            response = json.loads(raw)
            if not isinstance(response, dict):
                raise ValueError
            if row['path'] == '/batches':
                valid = (isinstance(response.get('batch'), dict) and bool(response['batch'].get('id'))
                         and response['batch'].get('templateId') == json.loads(row['body'])['templateId'])
            elif row['path'].endswith('/product-groups'):
                valid = (isinstance(response.get('results'), list)
                         and len(response['results']) == len(json.loads(row['body'])['products'])
                         and all(isinstance(item, dict) and isinstance(item.get('productId'), str)
                                 and item['productId'] for item in response['results']))
            else:
                valid = isinstance(response.get('export'), dict) and bool(response['export'].get('id'))
            if not valid:
                raise ValueError
        except asyncio.CancelledError:
            self.receipts.finish(self._scope, operation_id, 'unknown', error='request_cancelled')
            raise
        except urllib.error.HTTPError as error:
            status = error.code
            diagnostic = {'http_status': status}
            try:
                raw_error = error.read(65537)
                diagnostic['body_sha256'] = hashlib.sha256(raw_error).hexdigest()
                diagnostic['content_type'] = error.headers.get('Content-Type', '')[:128]
                if len(raw_error) <= 65536:
                    value = json.loads(raw_error)
                    detail = value.get('error', {}) if isinstance(value, dict) else {}
                    if isinstance(detail, dict):
                        for field in ('code', 'message'):
                            text = detail.get(field)
                            if isinstance(text, str):
                                text = text.replace(self._settings.api_key, '[REDACTED]')
                                diagnostic[field] = text[:500]
            except Exception:
                pass
            finally:
                error.close()
            # 408/5xx可能在事务提交后产生；不能把未知结果当成确定失败。
            state = 'rejected' if 400 <= status < 500 and status != 408 else 'unknown'
            return self.receipts.finish(self._scope, operation_id, state, response={'diagnostic': diagnostic},
                                        error='http_' + str(status))
        except Exception:
            return self.receipts.finish(self._scope, operation_id, 'unknown', error='response_unknown')
        return self.receipts.finish(self._scope, operation_id, 'succeeded', response)

    async def _post(self, operation_id, path, body, evidence=None):
        row, created = self.receipts.reserve(self._scope, operation_id, path, body, evidence)
        if not created:
            return self.receipts._receipt(row)
        return await self._send_reserved(row)

    async def replay_intent(self, operation_id):
        """仅由调用方显式触发；使用原路径、原请求体和原幂等键，禁止生成新键。"""
        row = self.receipts.get(self._scope, operation_id)
        if not row:
            raise ValueError('交付回执不存在')
        if row['state'] not in ('intent', 'unknown'):
            return self.receipts._receipt(row)
        return await self._send_reserved(row)

    async def replay_rejected(self, operation_id):
        """显式恢复明确4xx拒绝，严格沿用原请求体、operation及幂等键。"""
        row = self.receipts.get(self._scope, operation_id)
        if not row or row['state'] != 'rejected' or row['error'] != 'http_403' or row['path'] != '/batches':
            raise ValueError('仅允许显式恢复确定拒绝的原始请求')
        return await self._send_reserved(row)

    async def _checked_selection(self, selection):
        if not isinstance(selection, Selection) or selection.state != 'ready':
            raise ValueError('未匹配模板，禁止交付')
        matches = [candidate for candidate in selection.candidates
                   if candidate.template_id == selection.template_id and candidate.eligible]
        if len(matches) != 1 or selection.contract_fingerprint != matches[0].template.get('contractFingerprint'):
            raise ValueError('模板选择证据无效')
        candidate = matches[0]
        current = await self.get_template(candidate.template_id)
        if (current.get('status') != 'enabled'
                or current.get('contractFingerprint') != selection.contract_fingerprint
                or current.get('version') != selection.template_version):
            raise ValueError('模板已变更，须重新匹配')
        # 通过原始商品约束重新核验远端契约、店铺与完整尺码组。
        refreshed = type(candidate)(candidate.template_id, candidate.status, candidate.available,
                                    deepcopy(candidate.evidence), current)
        if not refreshed.eligible:
            raise ValueError('模板当前契约不兼容')
        return candidate

    @staticmethod
    def _selection_evidence(selection):
        return {'templateId': selection.template_id, 'reason': selection.selection_reason,
                'version': selection.template_version, 'contractFingerprint': selection.contract_fingerprint}

    async def create_batch(self, operation_id, name, selection, *, profit_margin_override=None):
        _text(name)
        await self._checked_selection(selection)
        body = {'name': name, 'templateId': selection.template_id}
        if profit_margin_override is not None:
            body['profitMarginOverride'] = profit_margin_override
        return await self._post(operation_id, '/batches', body, self._selection_evidence(selection))

    async def list_batches(self):
        items, offset, total = [], 0, None
        while True:
            page = await self._get('/batches', {'limit': 100, 'offset': offset})
            values = page.get('items')
            if (not isinstance(values, list) or type(page.get('total')) is not int
                    or page['total'] < 0 or (total is not None and total != page['total'])):
                raise ValueError('批次列表不完整或查询期间变化')
            total = page['total']
            items.extend(values)
            offset += len(values)
            if offset == total:
                break
            if not values or offset > total or offset > 1000000:
                raise ValueError('批次列表分页不完整')
        if len({v['id'] for v in items}) != len(items):
            raise ValueError('批次列表重复')
        return items

    async def reconcile_created_batch(self, operation_id, batch_id, name, selection, *, allow_succeeded=False):
        """显式GET对账，不重放创建请求；全部身份和空批证据通过后CAS原回执。"""
        original = self.receipts.get(self._scope, operation_id)
        expected_body = _json({'name': name, 'templateId': selection.template_id})
        key = hashlib.sha256((self._scope + '\n' + operation_id).encode()).hexdigest()
        if (not original or original['path'] != '/batches'
                or original['body'] != expected_body or original['idempotency_key'] != key):
            raise ValueError('不是当前身份下的原始未知建批回执')
        evidence = json.loads(original['evidence']) if original['evidence'] else {}
        prior = evidence.get('reconciliation', {})
        reconciled = (original['state'] == 'succeeded' and prior.get('method') == 'authenticated_get'
                      and prior.get('original_state') == 'unknown' and prior.get('batch_id') == batch_id
                      and prior.get('request_sha256') == hashlib.sha256(original['body'].encode()).hexdigest()
                      and json.loads(original['response'] or '{}').get('batch', {}).get('id') == batch_id)
        known_success = (allow_succeeded and original['state'] == 'succeeded'
                         and json.loads(original['response'] or '{}').get('batch', {}).get('id') == batch_id
                         and json.loads(original['response'] or '{}').get('batch', {}).get('templateId') == selection.template_id)
        if original['state'] != 'unknown' and not reconciled and not known_success:
            raise ValueError('回执不是未知或已核对的原建批')
        if any(evidence.get(k) != v for k, v in self._selection_evidence(selection).items()):
            raise ValueError('原建批模板证据不一致')
        await self._checked_selection(selection)
        matches = [v for v in await self.list_batches() if v.get('name') == name]
        if len(matches) != 1 or matches[0].get('id') != batch_id:
            raise ValueError('原批次名称未唯一对应指定ID')
        batch = await self.get_batch(batch_id)
        if (batch.get('id') != batch_id or batch.get('name') != name
                or batch.get('templateId') != selection.template_id
                or batch.get('contractFingerprint') != selection.contract_fingerprint
                or batch.get('source') != 'api' or batch.get('status') != 'draft'
                or batch.get('version') != 1 or batch.get('products') != []
                or not batch.get('ownerId')
                or any(matches[0].get(k) != batch.get(k) for k in
                       ('ownerId', 'name', 'templateId', 'contractFingerprint', 'version', 'status', 'source'))):
            raise ValueError('原建批GET证据不完整或批次已使用')
        progress = await self.get_progress(batch_id)
        if progress.get('items') != []:
            raise ValueError('原批次已有商品流程')
        if reconciled or known_success:
            if self.receipts.get(self._scope, operation_id) != original:
                raise ValueError('原回执已变化，禁止续接')
            return self.receipts._receipt(original)
        return self.receipts.reconcile_batch(original, batch)

    async def recover_submitted_products(self, operation, name, products, selections, batch_id=None):
        """只读核验原成功回执，重建等待检查点，不调用任何POST。"""
        batch_row = self.receipts.get(self._scope, 'batch-' + operation)
        product_row = self.receipts.get(self._scope, 'products-' + operation)
        export_row = self.receipts.get(self._scope, 'export-' + operation)
        if not batch_row or not product_row or any(r['state'] != 'succeeded' for r in (batch_row, product_row)):
            raise ValueError('仅允许原建批及商品提交均已成功的回执')
        selected = selections[0]
        saved_batch = json.loads(batch_row['response'] or '{}').get('batch', {})
        original_id = saved_batch.get('id')
        if not original_id or (batch_id is not None and batch_id != original_id):
            raise ValueError('原批次ID不一致')
        expected_batch = {'name': name, 'templateId': selected.template_id}
        if batch_row['path'] != '/batches' or batch_row['body'] != _json(expected_batch):
            raise ValueError('原建批请求不一致')
        expected_selection = self._selection_evidence(selected)
        if any(json.loads(batch_row['evidence'] or '{}').get(k) != v for k, v in expected_selection.items()):
            raise ValueError('原建批证据不一致')
        batch = await self.get_batch(original_id)
        if (batch.get('id') != original_id or batch.get('name') != name
                or batch.get('templateId') != selected.template_id
                or batch.get('contractFingerprint') != selected.contract_fingerprint
                or batch.get('source') != 'api' or not batch.get('ownerId')):
            raise ValueError('远端批次身份不一致')
        body = self.product_group_body(products, selections, batch)
        if (product_row['path'] != '/batches/' + _segment(original_id) + '/product-table/product-groups'
                or product_row['body'] != _json(body)
                or json.loads(product_row['evidence'] or '{}') !=
                   {'selections': [self._selection_evidence(s) for s in selections]}):
            raise ValueError('原商品请求或模板证据不一致')
        response = json.loads(product_row['response'] or '{}')
        results = response.get('results')
        remote_products = batch.get('products')
        if (not isinstance(results, list) or len(results) != len(products)
                or not isinstance(remote_products, list) or len(remote_products) != len(products)
                or {p.get('spu') for p in remote_products} != {p['product']['spu'] for p in products}
                or {p.get('id') for p in remote_products} != {p.get('productId') for p in results}
                or any(not p.get('productId') for p in results)
                or any(next((p.get('spu') for p in remote_products if p.get('id') == result.get('productId')), None)
                       != submitted['product']['spu'] for submitted, result in zip(products, results))):
            raise ValueError('远端商品成员或提交回执不一致')
        checkpoint = {'state': 'waiting', 'stage': 'progress', 'batch_id': original_id,
                      'operation_id': operation, 'export_operation': 'export-' + operation}
        if export_row:
            if export_row['state'] != 'succeeded' or export_row['path'] != '/batches/' + _segment(original_id) + '/exports':
                raise ValueError('导出存在未决或非原成功意图')
            export_body = json.loads(export_row['body'])
            exported = json.loads(export_row['response'] or '{}').get('export', {})
            if set(export_body) != {'version'} or type(export_body['version']) is not int or not exported.get('id'):
                raise ValueError('原导出回执无效')
            checkpoint.update(stage='export', export_id=exported['id'])
        for row in (batch_row, product_row, export_row):
            if row is None:
                continue
            key = hashlib.sha256((self._scope + '\n' + row['operation_id']).encode()).hexdigest()
            if row['idempotency_key'] != key or self.receipts.get(self._scope, row['operation_id']) != row:
                raise ValueError('原回执身份变化')
        return {'results': [checkpoint]}

    async def get_batch(self, batch_id):
        return await self._get('/batches/' + _segment(batch_id))

    async def get_progress(self, batch_id):
        return await self._get('/batches/' + _segment(batch_id) + '/table-flow-progress')

    @staticmethod
    def product_group_body(products, selections, batch):
        products = deepcopy(products)
        if not isinstance(products, list) or not 1 <= len(products) <= 100 or len(selections) != len(products):
            raise ValueError('须为1至100个完整商品并逐项提供模板选择')
        spus = set()
        for item, selection in zip(products, selections):
            candidates = [c for c in selection.candidates if c.template_id == selection.template_id and c.eligible]
            if selection.state != 'ready' or len(candidates) != 1:
                raise ValueError('原模板证据无效')
            candidate = candidates[0]
            if batch.get('templateId') != selection.template_id or batch.get('contractFingerprint') != selection.contract_fingerprint:
                raise ValueError('批次绑定模板与商品选择不一致')
            if not isinstance(item, dict) or set(item) != {'product', 'colors'} or not isinstance(item['product'], dict):
                raise ValueError('商品组契约无效')
            product = item['product']
            spu = _text(product.get('spu'), 1000)
            if spu in spus:
                raise ValueError('货号重复')
            spus.add(spu)
            if product.get('sizes') != candidate.evidence['requested_sizes']:
                raise ValueError('商品尺码必须完整保留，不得裁剪或改写')
            profiles = candidate.evidence['matching_size_profiles']
            profile = product.get('sizeTable') or product.get('sizeProfile')
            if profile is not None and (not isinstance(profile, dict) or not any(
                    p.get('group') == profile.get('group') and p.get('type') == profile.get('type') for p in profiles)):
                raise ValueError('商品尺码组不兼容')
            mappings = candidate.evidence.get('size_label_mappings', [])
            compatible = [m for m in mappings if profile is None or (
                m['group'] == profile.get('group') and m['type'] == profile.get('type'))]
            if not compatible:
                raise ValueError('商品尺码标签映射缺失')
            chosen = compatible[0]
            if any(m['mapping'] != chosen['mapping'] for m in compatible):
                raise ValueError('商品尺码标签映射不唯一')
            product['sizes'] = [chosen['mapping'][size] for size in product['sizes']]
            if product.get('sizeTable'):
                for row in product['sizeTable']['rows']:
                    row['size'] = chosen['mapping'][row['size']]
            elif profile is None and any(k != v for k, v in chosen['mapping'].items()):
                product['sizeProfile'] = {'group': chosen['group'], 'type': chosen['type']}
            if not isinstance(item['colors'], list) or not item['colors']:
                raise ValueError('必须提供完整颜色图片清单')
            names = set()
            for color in item['colors']:
                if not isinstance(color, dict) or set(color) != {'name', 'urls'}:
                    raise ValueError('颜色清单契约无效')
                name = _text(color['name'])
                if name in names:
                    raise ValueError('色名去空白后重复，禁止静默合并')
                names.add(name)
                if not isinstance(color['urls'], list) or not color['urls']:
                    raise ValueError('颜色必须包含图片链接')
                for url in color['urls']:
                    parsed = urlsplit(_text(url, 8192))
                    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
                        raise ValueError('图片必须为无内嵌凭据的HTTP链接')
        return {'products': products}

    async def submit_product_groups(self, operation_id, batch_id, products, selections):
        batch = await self.get_batch(batch_id)
        for selection in selections:
            await self._checked_selection(selection)
        body = self.product_group_body(products, selections, batch)
        return await self._post(operation_id, '/batches/' + _segment(batch_id) + '/product-table/product-groups',
                                body, {'selections': [self._selection_evidence(s) for s in selections]})

    async def validate_batch(self, batch_id):
        # 下游预检为POST但不写业务；同样不自动重试。
        try:
            result = json.loads(await self._once('/batches/' + _segment(batch_id) + '/validate', {}))
            if not isinstance(result, dict):
                raise ValueError
            return result
        except Exception:
            raise AutoexcelError('validation_response_unknown') from None

    async def create_export(self, operation_id, batch_id):
        path = '/batches/' + _segment(batch_id) + '/exports'
        existing = self.receipts.get(self._scope, operation_id)
        if existing:
            if existing['path'] != path:
                raise ValueError('交付操作标识已用于其他请求')
            return self.receipts._receipt(existing)
        batch = await self.get_batch(batch_id)
        if not isinstance(batch.get('products'), list) or not batch['products']:
            raise ValueError('禁止导出空批次')
        progress = await self.get_progress(batch_id)
        items = progress.get('items')
        if (not isinstance(items, list) or not items or len(items) != len(batch['products'])
                or any(item.get('state') != 'completed' for item in items)):
            raise ValueError('商品图片流程尚未全部完成')
        validation = await self.validate_batch(batch_id)
        if validation.get('valid') is not True or type(validation.get('version')) is not int:
            raise ValueError('导出预检未通过')
        return await self._post(operation_id, path, {'version': validation['version']})

    async def get_export(self, batch_id, export_id):
        return await self._get('/batches/' + _segment(batch_id) + '/exports/' + _segment(export_id))

    async def download_export(self, batch_id, export_id):
        """返回xlsx字节，由调用方决定保存位置；不获取含API Key的浏览器链接。"""
        result = await self.get_export(batch_id, export_id)
        if result.get('status') != 'succeeded':
            raise ValueError('导出尚未成功，禁止下载')
        try:
            data = await self._once('/batches/' + _segment(batch_id) + '/exports/' + _segment(export_id) + '/download')
        except Exception:
            raise AutoexcelError('download_failed') from None
        if not isinstance(data, bytes) or not data.startswith(b'PK') or len(data) > 64 * 1024 * 1024:
            raise AutoexcelError('invalid_export_file')
        return data
