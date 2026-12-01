"""持久化20商品业务批；只由显式主进程执行，不重置任何图片或下游回执。"""

import argparse
import asyncio
from collections import defaultdict
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
import sqlite3
import threading
import uuid

from .delivery_runner import identity
from .image_delivery import encoded, now, read_candidates
from .storage import database_lock


def pack(entry):
    value = dict(entry)
    if hasattr(value.get('selection'), '__dataclass_fields__'):
        value['selection'] = asdict(value['selection'])
    return value


def unpack(entry):
    from .autoexcel.adapter import Candidate, Selection
    value = dict(entry)
    raw = value.get('selection')
    if isinstance(raw, dict):
        value['selection'] = Selection(**{**raw, 'candidates': tuple(Candidate(**v) for v in raw.get('candidates', []))})
    return value


def load_authorization(path, source_db, queue_db):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    digest = value.pop('manifest_sha256', None)
    actual = hashlib.sha256(encoded(value).encode()).hexdigest()
    if digest != actual or value.get('schema_version') != 'authorized-reassessment-v1':
        raise ValueError('授权名单摘要或版本无效')
    value['manifest_sha256'] = digest
    members = value.get('members') or []
    if (not members or len(members) != value.get('records')
            or any(not isinstance(m, list) or len(m) != 5 for m in members)
            or len({m[0] for m in members}) != len(members)
            or hashlib.sha256(json.dumps(members, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
               != value.get('members_sha256')
            or not value.get('authorization_id') or not value.get('parent_template_scopes')
            or value.get('template_retry_budget') != 1
            or value.get('new_evaluation_not_replay') is not True
            or value.get('unknown_policy') != 'preserve_old_unknown_no_automatic_replay'
            or Path(value['source_db']).resolve() != Path(source_db).resolve()
            or Path(value['queue_db']).resolve() != Path(queue_db).resolve()):
        raise ValueError('授权名单成员、预算或原库身份无效')
    from .stages import RULE_VERSION
    if value.get('rule_version') != RULE_VERSION:
        raise ValueError('授权规则版本不一致')
    keys = {m[0] for m in members}
    isolated = set(value.get('image_isolated_product_keys', []))
    planned_raw = value.get('image_verified_planned_only_product_keys', [])
    planned = set(planned_raw) if isinstance(planned_raw, list) else (keys - isolated if planned_raw == len(keys - isolated) else set())
    value['image_verified_planned_only_product_keys'] = sorted(planned)
    if isolated & planned or isolated | planned != keys:
        raise ValueError('授权图片隔离与未调用成员必须完整分区')
    return value


def verify_parent_intents(authorization, queue_db, intent_db):
    """旧意图只校验，绝不修改其状态或把缺失记录当成未调用。"""
    refs = authorization.get('template_intent_refs', [])
    for ref in refs:
        db = {'queue_legacy': queue_db, 'independent': intent_db}.get(ref.get('store'))
        if db is None or ref.get('scope') not in authorization['parent_template_scopes']:
            raise ValueError('父模板意图来源无效')
        row = db.execute('SELECT state,evidence FROM continuous_selection_intents WHERE id=?', (ref['id'],)).fetchone()
        if (not row or row[0] != ref['state']
                or hashlib.sha256(row[1].encode()).hexdigest() != ref['evidence_sha256']):
            raise ValueError('父模板意图已变化，必须重新核验授权')
        proof = json.loads(row[1])
        if (proof.get('scope') != ref['scope'] or proof.get('attempt') != ref['attempt']
                or hashlib.sha256(proof.get('context', '').encode()).hexdigest() != ref['context_sha256']):
            raise ValueError('父模板意图证据无效')


def authorization_scope(authorization, parent_scope):
    if parent_scope not in authorization['parent_template_scopes']:
        raise ValueError('当前店铺、服务或色板与授权父作用域不一致')
    return identity({'authorization_id': authorization['authorization_id'],
                     'manifest_sha256': authorization['manifest_sha256'],
                     'parent_scope': parent_scope, 'rule_version': authorization['rule_version']})


def authorization_batch(value):
    return uuid.uuid5(uuid.NAMESPACE_URL, 'selection-reassessment:' + value['authorization_id']).hex


def authorized_candidates(candidates, authorization):
    members = {m[0]: m for m in authorization['members']}
    selected = []
    for product in candidates:
        key = product['source_platform'] + ':' + product['product_id']
        if key not in members:
            continue
        old = members[key]
        proof = product['summary'].get('reassessment') or {}
        if (product['id'] != old[4] or product['generation'] != old[1] + 1
                or product['batch_id'] != authorization_batch(authorization)
                or proof.get('authorization_id') != authorization['authorization_id']
                or proof.get('authorization_digest') != authorization['manifest_sha256']
                or proof.get('source_generation') != old[1] or proof.get('source_run_id') != old[2]
                or proof.get('source_batch_id') != old[3]):
            raise ValueError('授权候选新代次或来源证据不一致')
        selected.append(product)
    return selected


def authorized_image_isolation(state, authorization):
    members = {m[0]: m[1] + 1 for m in authorization['members']}
    isolated = set(authorization['image_isolated_product_keys'])
    for raw, generation, upload, receipt, artifact, upload_receipt in state.db.execute(
            'SELECT payload_json,generation_status,upload_status,remote_receipt,artifact,upload_receipt FROM image_tasks'):
        payload = json.loads(raw)
        key = payload.get('product_key')
        if (key in members
                and (generation != 'planned' or upload != 'pending' or receipt or artifact or upload_receipt)):
            isolated.add(key)
    return isolated


def authorized_template_selection(candidates, *, excluded_keys=(), known=()):
    """模板重选不受图片隔离影响；仅排除最新回执和已有同代队列成员。"""
    excluded_keys, known = set(excluded_keys), set(known)
    return [p for p in candidates
            if p['source_platform'] + ':' + p['product_id'] not in excluded_keys
            and (p['source_platform'] + ':' + p['product_id'], p['generation']) not in known]


class ContinuousStore:
    def __init__(self, path):
        self.path = str(path)
        if not Path(path).resolve().parent.is_dir():
            raise ValueError('队列父目录不存在')
        self.db = sqlite3.connect(path, timeout=60)
        self.db.row_factory = sqlite3.Row
        tables = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables - {'continuous_products', 'continuous_batches', 'continuous_groups', 'continuous_events', 'continuous_selection_cache', 'continuous_selection_intents'}:
            self.db.close()
            raise ValueError('持续交付队列必须使用独立数据库')
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS continuous_products (
                id TEXT PRIMARY KEY, product_key TEXT NOT NULL, generation INTEGER NOT NULL,
                spu TEXT, evidence TEXT NOT NULL, entry TEXT, state TEXT NOT NULL,
                attempt INTEGER NOT NULL DEFAULT 0 CHECK(attempt BETWEEN 0 AND 1),
                reason TEXT, batch_id TEXT, prepared TEXT, UNIQUE(product_key,generation));
            CREATE TABLE IF NOT EXISTS continuous_batches (
                id TEXT PRIMARY KEY, members TEXT NOT NULL, state TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS continuous_groups (
                id TEXT PRIMARY KEY, batch_id TEXT NOT NULL, members TEXT NOT NULL,
                ready TEXT NOT NULL, result TEXT, state TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS continuous_events (
                id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, kind TEXT NOT NULL, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS continuous_selection_cache (
                id TEXT PRIMARY KEY, scope TEXT NOT NULL, context TEXT NOT NULL,
                template_id TEXT NOT NULL, version TEXT NOT NULL, fingerprint TEXT NOT NULL,
                selection TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS continuous_selection_intents (
                id TEXT PRIMARY KEY, state TEXT NOT NULL, evidence TEXT NOT NULL);
        ''')

    def event(self, kind, data):
        self.db.execute('INSERT INTO continuous_events(created_at,kind,data) VALUES(?,?,?)', (now(), kind, encoded(data)))

    def close(self):
        self.db.close()

    def discover(self, candidates, entries, reports=(), excluded_spus=(), *, allowed_ids=None):
        """正式库只读候选为准；一旦入队的代次与证据永不覆盖。"""
        lookup = {(e['source_product_key'], e['generation']): e for e in entries}
        failures = {(r['source_product_key'], r['generation']): r for r in reports}
        excluded = set(excluded_spus)
        count = 0
        latest = {p['source_platform'] + ':' + p['product_id']: p['generation'] for p in candidates}
        prepared = []
        for p in sorted(candidates, key=lambda v: (v['source_platform'], v['product_id'])):
            key, generation = p['source_platform'] + ':' + p['product_id'], p['generation']
            entry, report = lookup.get((key, generation)), failures.get((key, generation))
            if entry is None and report is None:
                continue
            evidence = {k: p.get(k) for k in ('id', 'generation', 'run_id', 'spec_task_id', 'rules', 'summary')}
            prepared.append((key, generation, entry['product']['spu'] if entry else None,
                             encoded(evidence), encoded(pack(entry)) if entry else None, report))
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            # 昂贵的契约序列化已在事务外完成；写事务内不执行任何网络调用。
            # 尚未冻结成员只允许当前最新代次进入业务批。
            for row in self.db.execute("SELECT id,product_key,generation,spu FROM continuous_products WHERE state='queued'").fetchall():
                if allowed_ids is not None and row['id'] not in allowed_ids:
                    continue
                if row['spu'] in excluded:
                    self.db.execute("UPDATE continuous_products SET state='excluded',reason='existing_submission_or_delivery' WHERE id=?", (row['id'],))
                elif latest.get(row['product_key']) != row['generation']:
                    self.db.execute("UPDATE continuous_products SET state='skipped',reason='candidate_generation_no_longer_current' WHERE id=?", (row['id'],))
            for key, generation, spu, evidence_json, entry_json, report in prepared:
                prior = self.db.execute("SELECT 1 FROM continuous_products WHERE product_key=? AND state IN ('delivered','excluded','reconcile')", (key,)).fetchone()
                duplicate = spu and self.db.execute("SELECT 1 FROM continuous_products WHERE spu=? AND state<>'skipped' AND (product_key<>? OR generation<>?)", (spu, key, generation)).fetchone()
                state = 'excluded' if spu in excluded or prior or duplicate else ('queued' if entry_json else 'skipped')
                reason = 'existing_submission_or_delivery' if state == 'excluded' else (';'.join(report.get('reasons', [])) if report else None)
                if entry_json and state == 'queued':
                    self.db.execute("UPDATE continuous_products SET entry=?,spu=?,state='queued',reason=NULL WHERE product_key=? AND generation=? AND state='skipped' AND reason='template_not_ready'",
                        (entry_json, spu, key, generation))
                elif report:
                    self.db.execute("UPDATE continuous_products SET reason='template_retry_exhausted_or_static' WHERE product_key=? AND generation=? AND state='skipped' AND reason='template_not_ready'", (key, generation))
                changed = self.db.execute('INSERT OR IGNORE INTO continuous_products(id,product_key,generation,spu,evidence,entry,state,reason) VALUES(?,?,?,?,?,?,?,?)',
                    (identity([key, generation]), key, generation, spu, evidence_json, entry_json, state, reason)).rowcount
                if changed:
                    count += 1
                    self.event('discovered', {'product_key': key, 'generation': generation, 'state': state, 'reason': reason})
        return count

    def freeze_batch(self, allowed_ids=None):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            active = next((r for r in self.db.execute(
                "SELECT * FROM continuous_batches WHERE state='active' ORDER BY rowid")
                if allowed_ids is None or set(json.loads(r['members'])) <= allowed_ids), None)
            if active:
                return dict(active)
            rows = [r for r in self.db.execute("SELECT id FROM continuous_products WHERE state='queued' ORDER BY rowid")
                    if allowed_ids is None or r['id'] in allowed_ids][:20]
            if not rows:
                return None
            members = [r['id'] for r in rows]
            batch_id = identity({'continuous_business_batch_v1': members})
            self.db.execute('INSERT INTO continuous_batches VALUES(?,?,?,?)', (batch_id, encoded(members), 'active', now()))
            self.db.executemany("UPDATE continuous_products SET batch_id=?,state='preparing' WHERE id=?", [(batch_id, key) for key in members])
            self.event('batch_frozen', {'batch_id': batch_id, 'members': members})
            return dict(self.db.execute('SELECT * FROM continuous_batches WHERE id=?', (batch_id,)).fetchone())

    def products(self, batch_id):
        return [dict(r) for r in self.db.execute('SELECT * FROM continuous_products WHERE batch_id=? ORDER BY rowid', (batch_id,))]

    def update(self, key, state, reason=None, **values):
        allowed = {'attempt', 'prepared', 'entry'}
        if set(values) - allowed:
            raise ValueError('无效队列更新')
        with self.db:
            fields = {'state': state, 'reason': reason, **values}
            self.db.execute('UPDATE continuous_products SET ' + ','.join(k + '=?' for k in fields) + ' WHERE id=?', [*fields.values(), key])
            self.event('product_state', {'id': key, 'state': state, 'reason': reason, 'attempt': values.get('attempt')})


class CachedTemplateAdapter:
    def __init__(self, adapter, queue, scope, *, authorize_retry=False, intent_path=None, selection_timeout=15,
                 authorization=None):
        if type(selection_timeout) not in (int, float) or not 0 < selection_timeout < float('inf'):
            raise ValueError('模板选择超时必须为有限正数')
        self.adapter, self.queue, self.scope = adapter, queue, scope
        self.authorize_retry = authorize_retry
        self.authorization = authorization
        self.selection_timeout = selection_timeout
        self.intent_db = sqlite3.connect(intent_path, timeout=60) if intent_path else queue.db
        self.intent_db.execute('CREATE TABLE IF NOT EXISTS continuous_selection_intents (id TEXT PRIMARY KEY, state TEXT NOT NULL, evidence TEXT NOT NULL)')
        self.intent_db.commit()
        self.cache = {}
        rows = queue.db.execute('SELECT id,context FROM continuous_selection_cache WHERE scope=?', (scope,)).fetchall()
        for row in rows:
            # 每条独立结束读语句，不以遍历3GB契约的长游标阻塞其他连接提交。
            raw = queue.db.execute("SELECT CASE WHEN json_extract(selection,'$.state')='ready' "
                                   "THEN selection ELSE json_remove(selection,'$.candidates') END "
                                   "FROM continuous_selection_cache WHERE id=?", (row['id'],)).fetchone()[0]
            self.cache[row['context']] = unpack({'selection': json.loads(raw)})['selection']

        self.begin_batch()

    def begin_batch(self):
        self.get_futures = {}
        self.selection_futures = {}

    async def _get_once(self, key, call):
        if key not in self.get_futures:
            self.get_futures[key] = asyncio.create_task(call())
        return await self.get_futures[key]

    def _retry_allowed(self, selection):
        if not self.authorize_retry or selection.reason not in ('model_timeout', 'model_error'):
            return False
        if self.authorization:
            diagnostic = selection.diagnostic or {}
            return diagnostic.get('http_status') in (400, 401, 403, 404, 422, 429)
        return True

    async def adapt(self, context, selector):
        key = encoded(context.as_payload())
        if key in self.cache:
            retry_id = identity([self.scope, key, 1])
            exhausted = self.intent_db.execute('SELECT 1 FROM continuous_selection_intents WHERE id=?', (retry_id,)).fetchone()
            if exhausted or not self._retry_allowed(self.cache[key]):
                return self.cache[key]
        if key not in self.selection_futures:
            self.selection_futures[key] = asyncio.create_task(self._adapt(context, selector, key))
        return await self.selection_futures[key]

    async def _adapt(self, context, selector, key):
        from .autoexcel.adapter import Selection, TemplateSelectionError, _candidate, select_template
        attempt = 1 if key in self.cache and self.cache[key].reason in ('model_timeout', 'model_error') else 0
        persistence_error = None
        async def guarded_selector(payload):
            nonlocal persistence_error
            try:
                return await persisted_selector(payload)
            except sqlite3.Error as error:
                persistence_error = error
                raise
        async def persisted_selector(payload):
            intent = identity([self.scope, key, attempt])
            proof = {'scope': self.scope, 'context': key, 'candidates_digest': identity(payload), 'attempt': attempt,
                     'authorization': 'explicit_user_once' if attempt else 'initial'}
            if self.authorization:
                proof.update({'authorization_id': self.authorization['authorization_id'],
                              'authorization_digest': self.authorization['manifest_sha256'],
                              'parent_scopes': self.authorization['parent_template_scopes'],
                              'parent_intents_digest': identity(self.authorization.get('template_intent_refs', [])),
                              'rule_version': self.authorization['rule_version'],
                              'new_evaluation_not_replay': True})
            with self.intent_db:
                # 旧库可能仅保留重试意图；缓存缺失也不能补发一次“初始”付费调用。
                retry_id = identity([self.scope, key, 1])
                changed = self.intent_db.execute(
                    "INSERT OR IGNORE INTO continuous_selection_intents SELECT ?,'unknown',? "
                    "WHERE ?=1 OR NOT EXISTS (SELECT 1 FROM continuous_selection_intents WHERE id=?)",
                    (intent, encoded(proof), attempt, retry_id)).rowcount
            with self.queue.db:
                self.queue.event('template_selection_intent', {'id': intent, 'context': key, 'attempt': attempt})
            if not changed:
                raise TemplateSelectionError('intent', 'template_selection_unknown_requires_reconciliation',
                                             reason='template_selection_unknown_requires_reconciliation')
            value = await selector(payload)
            proof['response_digest'] = identity(value)
            proof['response_type'] = type(value).__name__
            with self.intent_db:
                self.intent_db.execute("UPDATE continuous_selection_intents SET state='received',evidence=? WHERE id=?", (encoded(proof), intent))
            return value
        if hasattr(self.adapter, 'list_templates'):
            try:
                items = await self._get_once(('list', context.shop_id), lambda: self.adapter.list_templates(shop_id=context.shop_id))
                async def hydrate(item):
                    try:
                        detail = await self._get_once(('detail', item['id'], item.get('version'), item.get('contractFingerprint')),
                            lambda: self.adapter.get_template(item['id'])) if item.get('status') == 'enabled' else {}
                        return _candidate(item, detail, context)
                    except Exception:
                        return _candidate(item, {}, context, 'template_detail_incomplete')
                candidates = tuple(await asyncio.gather(*(hydrate(item) for item in items)))
                selected = await select_template(candidates, guarded_selector, timeout=self.selection_timeout)
                if persistence_error is not None:
                    raise persistence_error
                if attempt == 0 and self._retry_allowed(selected):
                    attempt = 1
                    selected = await select_template(candidates, guarded_selector, timeout=self.selection_timeout)
                    if persistence_error is not None:
                        raise persistence_error
            except sqlite3.Error:
                raise
            except Exception:
                selected = Selection('not_ready', 'template_query_incomplete')
        else:
            selected = await self.adapter.adapt(context, guarded_selector)
        cache_id = identity([self.scope, key, selected.template_id, selected.template_version, selected.contract_fingerprint])
        selection_json = encoded(asdict(selected))
        with self.queue.db:
            self.queue.db.execute('INSERT OR IGNORE INTO continuous_selection_cache VALUES(?,?,?,?,?,?,?)',
                (cache_id, self.scope, key, str(selected.template_id), str(selected.template_version),
                 str(selected.contract_fingerprint), selection_json))
            if attempt == 1:
                self.queue.db.execute('UPDATE continuous_selection_cache SET selection=? WHERE scope=? AND context=?',
                    (selection_json, self.scope, key))
            self.queue.event('template_selection_finished', {'context': key, 'state': selected.state, 'reason': selected.reason})
        # 完整失败契约只留磁盘审计；缓存和已完成future均不跨批持有副本。
        if selected.state != 'ready':
            selected = replace(selected, candidates=())
        self.cache[key] = selected
        return selected


class ContinuousDelivery:
    def __init__(self, store, runner, discover, *, retry_prepare=None, authorize_retry=False):
        self.store, self.runner, self.discover_source = store, runner, discover
        self.retry_prepare, self.authorize_retry = retry_prepare, authorize_retry

    async def _prepare(self, row):
        if row['state'] not in ('preparing', 'retry_pending', 'retrying'):
            return
        entry = unpack(json.loads(row['entry']))
        # retrying表示新身份已持久化；崩溃后仍用该身份续查，绝不再申请一次付费。
        if row['state'] in ('retry_pending', 'retrying'):
            if not self.authorize_retry:
                self.store.update(row['id'], 'skipped', 'retry_not_authorized')
                return
            self.store.update(row['id'], 'retrying', attempt=1)
            try:
                if self.retry_prepare:
                    entry = await self.retry_prepare(entry, {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': row['id']})
                self.store.update(row['id'], 'retrying', entry=encoded(pack(entry)))
            except Exception as error:
                self.store.update(row['id'], 'skipped', 'retry_identity:' + type(error).__name__)
                return
        try:
            product, evidence = await self.runner.prepare(entry)
            self.store.update(row['id'], 'ready', prepared=encoded({'product': product, 'evidence': evidence}))
        except Exception as error:
            attempt = self.store.db.execute('SELECT attempt FROM continuous_products WHERE id=?', (row['id'],)).fetchone()[0]
            reason = str(error) if isinstance(error, ValueError) else type(error).__name__
            static = reason.startswith('not_ready:') and not any(value in reason for value in (
                'dependent_image_incomplete', 'image_missing', 'upload_missing', 'color_result_unknown', 'generation_blocked'))
            self.store.update(row['id'], 'retry_pending' if attempt == 0 and not static else 'skipped', reason)

    def _freeze_groups(self, batch_id):
        groups = defaultdict(list)
        for row in self.store.products(batch_id):
            if row['state'] != 'ready':
                continue
            entry = unpack(json.loads(row['entry']))
            selection = entry['selection']
            candidate = next(c for c in selection.candidates if c.template_id == selection.template_id)
            group = (selection.template_id, selection.contract_fingerprint, str(selection.template_version), candidate.template.get('shopId'))
            groups[group].append(row)
        with self.store.db:
            for rows in groups.values():
                rows.sort(key=lambda r: r['spu'])
                members = [r['id'] for r in rows]
                ready = [{'entry': json.loads(r['entry']), **json.loads(r['prepared'])} for r in rows]
                group_id = identity([batch_id, members])
                self.store.db.execute("INSERT OR IGNORE INTO continuous_groups VALUES(?,?,?,?,NULL,'pending')", (group_id, batch_id, encoded(members), encoded(ready)))
                self.store.db.executemany("UPDATE continuous_products SET state='submitting' WHERE id=?", [(key,) for key in members])

    async def _submit(self, group):
        try:
            if group['result']:
                result = await self.runner.resume_waiting(json.loads(group['result']), interval=0, max_polls=1)
            else:
                ready = [(unpack(v['entry']), v['product'], v['evidence']) for v in json.loads(group['ready'])]
                result = await self.runner._submit_ready(ready, [])
            values = result['results']
            state = 'delivered' if values and all(v['state'] == 'completed' for v in values) else ('waiting' if any(v['state'] == 'waiting' for v in values) else 'reconcile')
        except Exception as error:
            if group.get('state') == 'waiting' and group['result']:
                result, state = json.loads(group['result']), 'waiting'
                result['diagnostic'] = {'error_type': type(error).__name__, 'stage': 'resume_waiting'}
            else:
                result, state = {'results': [{'state': 'unknown', 'reason': type(error).__name__}]}, 'reconcile'
        with self.store.db:
            self.store.db.execute('UPDATE continuous_groups SET state=?,result=? WHERE id=?', (state, encoded(result), group['id']))
            self.store.db.executemany('UPDATE continuous_products SET state=?,reason=? WHERE id=?', [(state, None if state == 'delivered' else 'submission_requires_original_receipt', key) for key in json.loads(group['members'])])
            self.store.event('submission_result', {'group_id': group['id'], 'state': state, 'result': result})

    async def reconcile(self, targets):
        """显式指定原组；保留原result审计，不经过prepare或修改重试预算。"""
        if not targets or len({key for key, _ in targets}) != len(targets):
            raise ValueError('必须指定不重复的原对账组')
        with database_lock(self.store.path):
            groups = []
            for group_id, remote_id in targets:
                row = self.store.db.execute('SELECT * FROM continuous_groups WHERE id=?', (group_id,)).fetchone()
                if not row or row['state'] not in ('reconcile', 'waiting'):
                    raise ValueError('仅允许恢复指定reconcile或waiting组')
                group = dict(row)
                members = json.loads(group['members'])
                ready = json.loads(group['ready'])
                products = {v['id']: v for v in self.store.products(group['batch_id'])}
                if (not members or len(set(members)) != len(members) or len(members) != len(ready)
                        or identity([group['batch_id'], members]) != group_id):
                    raise ValueError('冻结组身份无效')
                for member, value in zip(members, ready):
                    product = products.get(member)
                    if (not product or product['state'] != group['state']
                            or json.loads(product['entry']) != value['entry']
                            or json.loads(product['prepared']) != {'product': value['product'], 'evidence': value['evidence']}):
                        raise ValueError('冻结成员证据不一致')
                groups.append((group, remote_id, ready))
            results = []
            for group, remote_id, ready in groups:
                with self.store.db:
                    self.store.event('reconciliation_started', {'group_id': group['id'],
                        'original_result': json.loads(group['result']) if group['result'] else None,
                        'remote_batch_id': remote_id, 'ready_sha256': identity(ready)})
                if group['state'] == 'waiting':
                    prior = json.loads(group['result'])
                    if (not prior.get('results') or any(v.get('state') != 'waiting' or not v.get('batch_id')
                            or (remote_id and v['batch_id'] != remote_id) for v in prior['results'])):
                        raise ValueError('原等待回执身份不完整')
                    result = await self.runner.resume_waiting(prior, interval=0, max_polls=1)
                else:
                    result = await self.runner.reconcile_ready(
                        [(unpack(v['entry']), v['product'], v['evidence']) for v in ready], batch_id=remote_id)
                values = result['results']
                state = 'delivered' if values and all(v['state'] == 'completed' for v in values) else (
                    'waiting' if any(v['state'] == 'waiting' for v in values) else 'reconcile')
                with self.store.db:
                    changed = self.store.db.execute(
                        "UPDATE continuous_groups SET state=?,result=? WHERE id=? AND state=? AND ready=? AND result IS ?",
                        (state, encoded(result), group['id'], group['state'], group['ready'], group['result'])).rowcount
                    if changed != 1:
                        raise ValueError('原对账组已变化，禁止覆盖')
                    self.store.db.executemany('UPDATE continuous_products SET state=?,reason=? WHERE id=?',
                        [(state, None if state == 'delivered' else 'submission_requires_original_receipt', key)
                         for key in json.loads(group['members'])])
                    self.store.event('reconciliation_result', {'group_id': group['id'], 'state': state, 'result': result})
                results.append({'group_id': group['id'], 'state': state, 'result': result})
            return results

    async def cycle(self, *, discover=True):
        if discover:
            await self.discover_source(self.store)
        # 原批续查一次即让位，不用等待一个远端批次阻塞新商品。
        waiting = self.store.db.execute("SELECT * FROM continuous_groups WHERE state='waiting' ORDER BY rowid").fetchall()
        for group in waiting:
            await self._submit(dict(group))
        batch = self.store.freeze_batch()
        if not batch:
            return False
        # 每轮清理失败future；同轮跨商品及颜色共享同一个executor额度。
        self.runner._slot_futures = {}
        self.runner._generation_futures = {}
        await asyncio.gather(*(self._prepare(row) for row in self.store.products(batch['id'])))
        retries = [r for r in self.store.products(batch['id']) if r['state'] == 'retry_pending']
        if retries:
            self.runner._slot_futures = {}
            self.runner._generation_futures = {}
            await asyncio.gather(*(self._prepare(row) for row in retries))
        self._freeze_groups(batch['id'])
        for group in self.store.db.execute("SELECT * FROM continuous_groups WHERE batch_id=? AND state='pending' ORDER BY rowid", (batch['id'],)).fetchall():
            await self._submit(dict(group))
        with self.store.db:
            self.store.db.execute("UPDATE continuous_batches SET state='closed' WHERE id=?", (batch['id'],))
            self.store.event('batch_closed', {'batch_id': batch['id']})
        return True

    async def run(self, *, watch=False, stop=None, drain=False, interval=10):
        if interval <= 0:
            raise ValueError('轮询间隔必须大于0')
        stop = stop or threading.Event()
        with database_lock(self.store.path):
            while True:
                if Path(self.store.path + '.stop-after-current-batch').exists():
                    break
                if stop.is_set() and not drain:
                    break
                worked = await self.cycle(discover=not stop.is_set())
                waiting = self.store.db.execute("SELECT 1 FROM continuous_groups WHERE state='waiting' LIMIT 1").fetchone() is not None
                if stop.is_set() and not worked and not (drain and waiting):
                    break
                if not watch and not worked and not (drain and waiting):
                    break
                if not worked:
                    if stop.is_set():
                        await asyncio.sleep(interval)
                    else:
                        await asyncio.to_thread(stop.wait, interval)


def receipt_exclusions(client):
    """所有非明确拒绝的产品提交意图均隔离；含成功60SPU和unknown。"""
    with client.receipts._connect() as db:
        rows = db.execute('SELECT body,state FROM autoexcel_delivery_receipts WHERE scope=?', (client._scope,)).fetchall()
    return {p['product']['spu'] for body, state in rows if state != 'rejected'
            for p in json.loads(body).get('products', [])}


def inherited_configuration(state, configured):
    """缺失提示词时只继承现有库唯一有效冻结配置，不猜提示词或更换身份。"""
    if not configured['blocked_config']:
        return configured
    variants = {}
    for row in state.db.execute('SELECT payload_json FROM image_tasks'):
        payload = json.loads(row[0])
        if payload.get('retry_attempt') or payload.get('blocked_config'):
            continue
        prompt = payload.get('prompt') or {}
        if prompt.get('text') and prompt.get('version'):
            variants.setdefault((payload.get('provider'), payload.get('slot')), {})[encoded(prompt)] = prompt
    provider = configured['provider']
    prompts = {}
    for slot in (1, 2, 3):
        choices = variants.get((provider, slot), {})
        if len(choices) != 1:
            raise ValueError('现有冻结提示词不唯一或缺失，必须显式配置')
        prompts[slot] = next(iter(choices.values()))
    return {'provider': provider, 'prompts': prompts, 'blocked_config': []}


async def execute_authorized_templates(args):
    """授权新评估只选择模板；不创建图片执行器，不恢复历史交付。"""
    from .config import Settings, load_env
    from .autoexcel import AutoexcelClient, AutoexcelSettings, model_selector
    from .autoexcel.delivery import AutoexcelDeliveryClient, ReceiptStore
    from .delivery_manifest import build_manifest, read_palette, _source_spu
    from .image_delivery import DeliveryStore, configuration
    from .llm import ModelClient
    import os
    authorization = load_authorization(args.authorization_manifest, args.source_db, args.queue_db)
    output = Path(args.output_dir)
    intent_path = output / 'continuous-selection-intents.sqlite3'
    if not all(Path(p).is_file() for p in (args.state_db, args.queue_db, intent_path,
                                           output / 'autoexcel-delivery.sqlite3')):
        raise ValueError('授权模板选择必须沿用原状态、队列和意图库')
    # 所有已冻结父意图在加载网络配置之前只读核验。
    with sqlite3.connect(Path(args.queue_db).resolve().as_uri() + '?mode=ro', uri=True) as old_queue:
        with sqlite3.connect(intent_path.resolve().as_uri() + '?mode=ro', uri=True) as old_intents:
            verify_parent_intents(authorization, old_queue, old_intents)
    candidates = authorized_candidates(read_candidates(args.source_db), authorization)
    if len(candidates) != authorization['records']:
        raise ValueError('授权新批次候选不完整')
    load_env(args.env_file)
    palette = read_palette(args.palette)
    shop_id = args.shop_id or os.environ.get('AUTOEXCEL_SHOP_ID')
    if not shop_id:
        raise ValueError('必须明确店铺ID')
    settings = Settings()
    settings.validate_concurrency()
    remote_settings = AutoexcelSettings.from_env()
    parent_scope = identity({'server': remote_settings.base_url, 'shop': shop_id,
                             'policy': 'source_sizes_unchanged:v1', 'palette': palette})
    scope = authorization_scope(authorization, parent_scope)
    state = DeliveryStore(args.state_db)
    queue = ContinuousStore(args.queue_db)
    client = AutoexcelDeliveryClient(remote_settings, ReceiptStore(output / 'autoexcel-delivery.sqlite3'))
    cached = None
    try:
        with database_lock(queue.path):
            isolated = authorized_image_isolation(state, authorization)
            allowed_ids = {identity([m[0], m[1] + 1]) for m in authorization['members']}
            selected = []
            excluded_count = 0
            exclusions = receipt_exclusions(client) | set(authorization.get('excluded_receipt_spus', []))
            queue_excluded = {r[0] for r in queue.db.execute(
                "SELECT product_key FROM continuous_products WHERE state IN ('delivered','excluded','reconcile','waiting','submitting')")}
            queue_excluded.update(authorization.get('excluded_queue_product_keys', []))
            known = {(r[0], r[1]) for r in queue.db.execute('SELECT product_key,generation FROM continuous_products')}
            for product in candidates:
                key = product['source_platform'] + ':' + product['product_id']
                source = product.get('source') or {}
                spec = (product.get('spec') or {}).get('data') or {}
                spu, _ = _source_spu(source, [source, source.get('source_fields') or {}, spec], key)
                if spu != authorization.get('source_spus', {}).get(key):
                    raise ValueError('授权商品SPU证据不一致')
                if spu in exclusions or key in queue_excluded:
                    excluded_count += 1
            selected = authorized_template_selection(
                candidates,
                excluded_keys={p['source_platform'] + ':' + p['product_id'] for p in candidates
                               if authorization.get('source_spus', {}).get(p['source_platform'] + ':' + p['product_id']) in exclusions}
                              | queue_excluded,
                known=known)
            results = {'state': 'template_selection_only', 'authorization_id': authorization['authorization_id'],
                       'scope': scope, 'authorized_candidates': len(candidates), 'image_isolated': len(isolated),
                       'image_planned_only': len(authorization['image_verified_planned_only_product_keys']),
                       'latest_excluded': excluded_count, 'selected_products': 0, 'ready': 0, 'not_ready': 0,
                       'template_success': 0, 'template_failed': 0, 'template_unknown': 0,
                       'image_generation_calls': 0, 'upload_calls': 0, 'submission_calls': 0}
            async with AutoexcelClient(remote_settings) as adapter:
                cached = CachedTemplateAdapter(adapter, queue, scope, authorize_retry=args.authorize_retry_once,
                    intent_path=intent_path, selection_timeout=settings.vision_timeout, authorization=authorization)
                verify_parent_intents(authorization, queue.db, cached.intent_db)
                for start in range(0, len(selected), 20):
                    if Path(queue.path + '.stop-after-current-batch').exists():
                        results['stopped'] = True
                        break
                    current = authorized_candidates(read_candidates(args.source_db), authorization)
                    current_ids = {(p['id'], p['generation'], p['run_id']) for p in current}
                    group = selected[start:start + 20]
                    if any((p['id'], p['generation'], p['run_id']) not in current_ids for p in group):
                        raise ValueError('授权候选在选择前已发生变化')
                    latest_exclusions = receipt_exclusions(client)
                    group = [p for p in group if authorization['source_spus'][p['source_platform'] + ':' + p['product_id']]
                             not in latest_exclusions]
                    keys = {p['source_platform'] + ':' + p['product_id'] for p in group}
                    if not keys:
                        continue
                    frozen = state.freeze(args.source_db, inherited_configuration(state, configuration()),
                                          product_keys=keys, reuse_existing=True)
                    cached.begin_batch()
                    manifest = await build_manifest(args.state_db, snapshot_id=frozen['snapshot_id'],
                        template_adapter=cached, selector=model_selector(ModelClient(settings)), palette=palette,
                        shop_id=shop_id, product_keys=keys,
                        adapt_concurrency=settings.title_concurrency or settings.pipeline_concurrency)
                    queue.discover(current, manifest['entries'], manifest['reports'], receipt_exclusions(client),
                                   allowed_ids=allowed_ids)
                    results['selected_products'] += manifest['summary']['products']
                    results['ready'] += manifest['summary']['ready']
                    results['not_ready'] += manifest['summary']['not_ready']
                    results['template_success'] += manifest['summary']['ready']
                    for report in manifest['reports']:
                        reasons = set(report.get('reasons', []))
                        if 'template_not_ready' in reasons or 'template_selection_incomplete' in reasons:
                            results['template_unknown'] += 1
                        else:
                            results['template_failed'] += 1
            return results
    finally:
        if cached is not None and cached.intent_db is not queue.db:
            cached.intent_db.close()
        await client.aclose()
        queue.close()
        state.close()


async def execute(args):
    from .config import Settings, load_env
    from .autoexcel import AutoexcelClient, AutoexcelSettings, model_selector
    from .autoexcel.delivery import AutoexcelDeliveryClient, ReceiptStore
    from .delivery_manifest import build_manifest, read_palette
    from .delivery_runner import DeliveryRunner, RunnerStore
    from .image_delivery import DeliveryStore, configuration
    from .image_executor import ImageExecutor
    from .llm import ModelClient
    load_env(args.env_file)
    import os
    if os.environ.get('IMAGE_DELIVERY_GENERATION_ENABLED') != 'true':
        raise ValueError('真实生图未显式启用')
    output = Path(args.output_dir)
    if not output.is_dir():
        raise ValueError('产物目录须已存在')
    palette = read_palette(args.palette)
    shop_id = args.shop_id or os.environ.get('AUTOEXCEL_SHOP_ID')
    if not shop_id:
        raise ValueError('必须明确店铺ID')
    state = DeliveryStore(args.state_db)
    queue = ContinuousStore(args.queue_db)
    colors = RunnerStore(output / 'delivery-runner.sqlite3')
    executor = ImageExecutor(state, output)
    client = AutoexcelDeliveryClient(AutoexcelSettings.from_env(), ReceiptStore(output / 'autoexcel-delivery.sqlite3'))
    stop = threading.Event()
    import signal
    previous = signal.signal(signal.SIGINT, lambda *_: stop.set())
    try:
        async with AutoexcelClient(AutoexcelSettings.from_env()) as adapter:
            cache_scope = identity({'server': adapter._settings.base_url, 'shop': shop_id,
                                    'policy': 'source_sizes_unchanged:v1', 'palette': palette})
            model_settings = Settings()
            model_settings.validate_concurrency()
            cached_adapter = CachedTemplateAdapter(adapter, queue, cache_scope, authorize_retry=args.authorize_retry_once,
                intent_path=output / 'continuous-selection-intents.sqlite3', selection_timeout=model_settings.vision_timeout)
            adapt_concurrency = model_settings.title_concurrency or model_settings.pipeline_concurrency

            async def discover(store):
                candidates = read_candidates(args.source_db)
                known = {(r[0], r[1]) for r in store.db.execute("SELECT product_key,generation FROM continuous_products WHERE NOT(state='skipped' AND reason='template_not_ready')")}
                unknown = [p for p in candidates if (p['source_platform'] + ':' + p['product_id'], p['generation']) not in known]
                exclusions = receipt_exclusions(client)
                from .delivery_manifest import _source_spu
                retained = []
                excluded_entries = []
                for p in unknown:
                    key = p['source_platform'] + ':' + p['product_id']
                    source = p.get('source') or {}
                    spec = (p.get('spec') or {}).get('data') or {}
                    spu, _ = _source_spu(source, [source, source.get('source_fields') or {}, spec], key)
                    if spu in exclusions:
                        excluded_entries.append({'source_product_key': key, 'generation': p['generation'], 'product': {'spu': spu}})
                    else:
                        retained.append(p)
                if excluded_entries:
                    store.discover(candidates, excluded_entries, excluded_spus=exclusions)
                unknown = sorted(retained, key=lambda p: (p['source_platform'], p['product_id']))[:20]
                if not unknown:
                    store.discover(candidates, [], excluded_spus=exclusions)
                    return
                freeze_config = inherited_configuration(state, configuration())
                selected_keys = {p['source_platform'] + ':' + p['product_id'] for p in unknown}
                frozen = state.freeze(args.source_db, freeze_config, product_keys=selected_keys, reuse_existing=True)
                cached_adapter.begin_batch()
                manifest = await build_manifest(args.state_db, snapshot_id=frozen['snapshot_id'], template_adapter=cached_adapter,
                    selector=model_selector(ModelClient(model_settings)), palette=palette, shop_id=shop_id,
                    product_keys={p['source_platform'] + ':' + p['product_id'] for p in unknown}, adapt_concurrency=adapt_concurrency)
                store.discover(read_candidates(args.source_db), manifest['entries'], manifest['reports'], receipt_exclusions(client))
            export_dir = Path(args.export_dir) if args.export_dir else output
            export_dir.mkdir(parents=True, exist_ok=True)
            runner = DeliveryRunner(state, executor, client, colors, palette, export_dir)
            retry = getattr(runner, 'retry_entry', None)
            await ContinuousDelivery(queue, runner, discover, retry_prepare=retry,
                authorize_retry=args.authorize_retry_once).run(watch=args.watch, stop=stop, drain=args.drain, interval=args.poll_interval)
    finally:
        signal.signal(signal.SIGINT, previous)
        if 'cached_adapter' in locals() and cached_adapter.intent_db is not queue.db:
            cached_adapter.intent_db.close()
        await client.aclose()
        executor.close()
        colors.close()
        queue.close()
        state.close()


def inspect_plan(args):
    """不加载.env、不创建库、不进行网络或模型调用。"""
    from .delivery_manifest import _source_spu
    candidates = read_candidates(args.source_db)
    receipt_path = Path(args.output_dir) / 'autoexcel-delivery.sqlite3'
    excluded = set()
    if receipt_path.is_file():
        db = sqlite3.connect(receipt_path.resolve().as_uri() + '?mode=ro', uri=True)
        try:
            for body, state in db.execute('SELECT body,state FROM autoexcel_delivery_receipts'):
                if state != 'rejected':
                    excluded.update(v['product']['spu'] for v in json.loads(body).get('products', []))
        finally:
            db.close()
    queue_counts = {}
    if Path(args.queue_db).is_file():
        db = sqlite3.connect(Path(args.queue_db).resolve().as_uri() + '?mode=ro', uri=True)
        try:
            queue_counts = dict(db.execute('SELECT state,count(*) FROM continuous_products GROUP BY state'))
        finally:
            db.close()
    excluded_current = 0
    for p in candidates:
        key = p['source_platform'] + ':' + p['product_id']
        source = p.get('source') or {}
        spec = (p.get('spec') or {}).get('data') or {}
        spu, _ = _source_spu(source, [source, source.get('source_fields') or {}, spec], key)
        excluded_current += spu in excluded
    return {'state': 'read_only_plan', 'current_candidates': len(candidates), 'business_batch_size': 20,
            'retry_budget': 1, 'receipt_excluded_spus': len(excluded), 'current_candidates_excluded': excluded_current,
            'remaining_before_validation': len(candidates) - excluded_current, 'queue': queue_counts,
            'network_calls': 0, 'paid_calls': 0}


async def execute_reconciliation(args):
    from dataclasses import replace
    from .config import load_env
    from .autoexcel import AutoexcelSettings
    from .autoexcel.delivery import AutoexcelDeliveryClient, ReceiptStore
    from .delivery_runner import DeliveryRunner
    load_env(args.env_file)
    settings = AutoexcelSettings.from_env()
    if args.downstream_timeout is not None:
        settings = replace(settings, timeout=args.downstream_timeout)
    settings.validate()
    targets = []
    for value in args.reconcile_group:
        group, separator, remote = value.partition('=')
        if len(group) != 64 or any(c not in '0123456789abcdef' for c in group) or (separator and not remote):
            raise ValueError('对账目标必须为原group或原group=原batch_id')
        targets.append((group, remote if separator else None))
    output = Path(args.output_dir)
    if not Path(args.queue_db).is_file() or not (output / 'autoexcel-delivery.sqlite3').is_file():
        raise ValueError('必须沿用已存在的原队列和回执库')
    queue = ContinuousStore(args.queue_db)
    client = AutoexcelDeliveryClient(settings, ReceiptStore(output / 'autoexcel-delivery.sqlite3'))
    try:
        runner = DeliveryRunner(None, None, client, None, (), args.export_dir or output)
        return await ContinuousDelivery(queue, runner, None).reconcile(targets)
    finally:
        await client.aclose()
        queue.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description='持续发现当前候选，每20独立商品逐批交付；默认仅校验参数')
    for name in ('source-db', 'state-db', 'queue-db', 'output-dir', 'palette'):
        parser.add_argument('--' + name, required=name in ('queue-db', 'output-dir'))
    parser.add_argument('--export-dir', help='仅成品xlsx目录；回执和状态仍沿用output-dir')
    parser.add_argument('--env-file', default='.env')
    parser.add_argument('--shop-id')
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--authorization-manifest', help='精确新批次授权名单')
    parser.add_argument('--templates-only', action='store_true', help='仅授权模板选择，禁止生图、上传与交付')
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--drain', action='store_true')
    parser.add_argument('--authorize-retry-once', action='store_true')
    parser.add_argument('--poll-interval', type=float, default=10)
    parser.add_argument('--reconcile-group', action='append', default=[], help='显式原group或group=原batch_id；可重复指定')
    parser.add_argument('--downstream-timeout', type=float, help='仅本次对账下游超时，不修改环境或重试预算')
    args = parser.parse_args(argv)
    if not args.reconcile_group and any(not getattr(args, name) for name in ('source_db', 'state_db', 'palette')):
        parser.error('常规交付需要source-db/state-db/palette')
    if args.authorization_manifest or args.templates_only:
        if (not args.authorization_manifest or not args.templates_only or args.watch or args.drain
                or args.reconcile_group):
            parser.error('授权入口必须组合authorization-manifest/templates-only，禁止watch/drain/对账')
        if args.execute:
            print(json.dumps(asyncio.run(execute_authorized_templates(args)), ensure_ascii=False))
        else:
            authorization = load_authorization(args.authorization_manifest, args.source_db, args.queue_db)
            candidates = authorized_candidates(read_candidates(args.source_db), authorization)
            print(json.dumps({'state': 'read_only_authorized_plan', 'authorized_candidates': len(candidates),
                'authorization_id': authorization['authorization_id'],
                'image_isolated': len(authorization['image_isolated_product_keys']),
                'planned_only': len(authorization['image_verified_planned_only_product_keys']),
                'network_calls': 0, 'paid_calls': 0}, ensure_ascii=False))
    elif args.reconcile_group:
        if not args.execute or args.watch or args.drain or args.authorize_retry_once:
            parser.error('对账只允许显式--execute，不得组合watch/drain/图片重试')
        print(json.dumps(asyncio.run(execute_reconciliation(args)), ensure_ascii=False))
    elif args.execute:
        asyncio.run(execute(args))
    else:
        print(json.dumps(inspect_plan(args), ensure_ascii=False))


if __name__ == '__main__':
    main()
