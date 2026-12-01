"""限定批次的新代次业务重评；仅复用已成功的本地SKU证据。"""

from copy import deepcopy
import hashlib
import json
import uuid

from .stages import RULE_VERSION, StageHandlers, _input, _titles
from .workflow import run_flow
from .storage import now


def reassess(storage, batch_id, states, *, excluded_product_keys=(),
             included_source_members=None, authorization_id=None, authorization_digest=None):
    precise = included_source_members is not None
    if not precise and (not isinstance(batch_id, str) or not batch_id.strip()):
        raise ValueError('必须指定来源批次')
    if not states or not set(states) <= {'review', 'failed', 'candidate'}:
        raise ValueError('仅允许显式指定review、failed或candidate状态')
    authorization = None
    members = None
    if precise:
        if (not isinstance(authorization_id, str) or not authorization_id.strip()
                or not isinstance(authorization_digest, str) or len(authorization_digest) != 64
                or any(c not in '0123456789abcdef' for c in authorization_digest)):
            raise ValueError('精确重评必须绑定显式授权ID及名单文件摘要')
        members = [tuple(member) for member in included_source_members]
        if (not members or any(len(m) != 5 or type(m[1]) is not int or m[1] < 1
                or any(not isinstance(m[i], str) or not m[i].strip() for i in (0, 2, 3, 4))
                for m in members) or len({m[0] for m in members}) != len(members)
                or len({m[4] for m in members}) != len(members)):
            raise ValueError('精确重评成员必须为不重复的来源五元组')
        members.sort()
        if batch_id is not None and any(m[3] != batch_id for m in members):
            raise ValueError('精确成员与来源批次不一致')
        authorization = {'authorization_id': authorization_id,
                         'authorization_digest': authorization_digest,
                         'members_digest': hashlib.sha256(json.dumps(
                             members, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()}
    elif authorization_id is not None or authorization_digest is not None:
        raise ValueError('授权重评必须提供精确来源成员')
    db = storage.db
    batch = (uuid.uuid5(uuid.NAMESPACE_URL, 'selection-reassessment:' + authorization_id).hex
             if precise else uuid.uuid4().hex)
    selected = []
    with db:
        db.execute('BEGIN IMMEDIATE')
        if precise and db.execute('SELECT 1 FROM batches WHERE id=?', (batch,)).fetchone():
            previous = db.execute(
                "SELECT r.*,e.data_json FROM flow_runs r JOIN flow_events e ON e.run_id=r.id "
                "AND e.kind='sku_reused' WHERE r.batch_id=?", (batch,)).fetchall()
            original_members = []
            for row in previous:
                proof = json.loads(row['data_json'])
                source = json.loads(row['source_json'])
                if any(proof.get(k) != v for k, v in authorization.items()):
                    raise ValueError('既有授权批次身份或名单摘要不一致')
                original_members.append((source['source_platform'] + ':' + source['product_id'],
                    proof['source_generation'], proof['source_run_id'],
                    proof['source_batch_id'], row['product_key']))
            if sorted(original_members) != members:
                raise ValueError('既有授权批次成员不完整或不一致')
            return {'batch_id': batch, 'records': len(members), 'source_batch_id': batch_id,
                    'rule_version': RULE_VERSION, 'reused_authorization': True, **authorization}
        query = (
            'SELECT r.*,p.summary_json,t.id AS sku_task_id,t.result,t.checkpoint '
            'FROM flow_runs r JOIN flow_products p ON p.id=r.product_key AND p.generation=r.generation '
            "JOIN flow_tasks t ON t.run_id=r.id AND t.stage='sku' AND t.status='succeeded' ")
        if precise:
            rows = []
            for key, generation, run_id, source_batch, internal_id in members:
                row = db.execute(query + 'WHERE r.id=? AND r.product_key=? AND r.generation=? AND r.batch_id=?',
                                 (run_id, internal_id, generation, source_batch)).fetchone()
                if row is None:
                    raise ValueError('精确重评来源身份或成功SKU证据已变化')
                source = json.loads(row['source_json'])
                if source.get('source_platform', '1688') + ':' + str(source.get('product_id', '')) != key:
                    raise ValueError('精确重评来源外部身份不一致')
                rows.append(row)
        else:
            rows = db.execute(query + 'WHERE r.batch_id=? ORDER BY r.rowid', (batch_id,)).fetchall()
        for row in rows:
            summary = json.loads(row['summary_json'])
            source = json.loads(row['source_json'])
            external_key = str(source.get('source_platform', '1688')) + ':' + str(source.get('product_id', ''))
            if (summary.get('state') not in states or row['product_key'] in excluded_product_keys
                    or external_key in excluded_product_keys):
                if precise:
                    raise ValueError('精确重评成员状态已变化或存在排除成员')
                continue
            result = json.loads(row['result'])
            wrapper = result.get('result', {})
            if (wrapper.get('status') not in ('success', 'partial_success')
                    or not isinstance(wrapper.get('data'), dict)
                    or not isinstance(wrapper.get('meta'), dict)):
                raise ValueError('成功SKU证据结构无效')
            if summary['state'] == 'failed' and not db.execute(
                    "SELECT 1 FROM flow_tasks WHERE run_id=? AND stage!='sku' AND status='failed'",
                    (row['id'],)).fetchone():
                if precise:
                    raise ValueError('精确重评失败成员没有业务失败证据')
                continue
            if db.execute("SELECT 1 FROM flow_tasks WHERE run_id=? AND status='running'",
                          (row['id'],)).fetchone():
                raise ValueError('待重评商品仍有运行中任务')
            selected.append(row)
        if not selected:
            return {'batch_id': None, 'records': 0, 'source_batch_id': batch_id}
        db.execute('INSERT INTO batches VALUES(?,?)', (batch, now()))
        for row in selected:
            run = {'id': uuid.uuid4().hex, 'product_key': row['product_key'],
                   'generation': row['generation'] + 1}
            task_id = uuid.uuid4().hex
            provenance = {'source_batch_id': row['batch_id'], 'source_run_id': row['id'],
                          'source_sku_task_id': row['sku_task_id'],
                          'source_generation': row['generation'], 'rule_version': RULE_VERSION,
                          **(authorization or {})}
            summary = {'state': 'in_progress', 'stage': 'spec', 'ip_status': 'deferred',
                       'scope_notice': '未做侵权审核', 'source_ref': run['id'], 'batch_id': batch,
                       'reason': '', 'reason_codes': [], 'sku_task_ref': task_id,
                       'reassessment': provenance, 'rule_version': RULE_VERSION,
                       'rule_versions': list(dict.fromkeys(str(rule.get('规则版本', ''))
                                             for rule in json.loads(row['rules_json'])))}
            db.execute('INSERT INTO flow_runs VALUES(?,?,?,?,?,?,?)',
                       (run['id'], batch, run['product_key'], run['generation'],
                        row['source_json'], row['rules_json'], now()))
            db.execute('UPDATE flow_products SET generation=?,summary_json=?,updated_at=? WHERE id=?',
                       (run['generation'], storage._json(summary), now(), run['product_key']))
            db.execute("UPDATE flow_tasks SET status='stale',updated_at=? WHERE run_id=? "
                       "AND status IN ('pending','failed')", (now(), row['id']))
            db.execute('INSERT INTO flow_tasks(id,run_id,stage,status,checkpoint,result,updated_at) '
                       "VALUES(?,?,'sku','succeeded',?,?,?)",
                       (task_id, run['id'], row['checkpoint'], row['result'], now()))
            db.execute('INSERT INTO flow_tasks(id,run_id,stage,updated_at) VALUES(?,?,?,?)',
                       (uuid.uuid4().hex, run['id'], 'spec', now()))
            storage._flow_event(run, 'sku_reused', task_id, provenance)
            storage._flow_outbox(run, 'product')
    return {'batch_id': batch, 'records': len(selected), 'source_batch_id': batch_id,
            'rule_version': RULE_VERSION, **(authorization or {})}


async def run_local_reassessment(storage, batch_id):
    """仅运行已标记重评批次；复用不受规格变更影响的证据，禁止网络调用。"""
    products = storage.flow_products(batch_id)
    if not products or any(
            product['summary'].get('reassessment', {}).get('rule_version') != RULE_VERSION
            for product in products):
        raise ValueError('仅允许当前规则创建的非空重评批次')

    class LocalTextFallback:
        async def ask(self, prompt, payload):
            raise RuntimeError('显式本地文字兜底；未调用模型')

    async def no_sku(task, storage):
        raise RuntimeError('本地重评禁止采集')

    async def business(task, storage):
        context, stage = task['context'], task['stage']
        handlers = StageHandlers(LocalTextFallback(), context['rules'])
        if stage in ('title', 'category'):
            product = storage.db.execute(
                'SELECT summary_json FROM flow_products WHERE id=?',
                (task['product_key'],)).fetchone()
            provenance = json.loads(product['summary_json'])['reassessment']
            previous = storage.db.execute(
                "SELECT id,result FROM flow_tasks WHERE run_id=? AND stage=? AND status='succeeded'",
                (provenance['source_run_id'], stage)).fetchone()
            if previous:
                result = json.loads(previous['result'])
                data = result.get('data', {})
                source, sku = _input(context)
                titles = _titles(source, sku['data'])
                valid = result.get('decision') == 'pass' and data.get('titles') == titles
                if stage == 'title':
                    valid = valid and data.get('rule_snapshot') == context['rules'] and all(
                        type((data.get('dimensions', {}).get(dim) or {}).get('value')) is bool
                        for dim in ('cross_border', 'plus_size'))
                else:
                    valid = valid and data.get('rule_version') in (
                        'text-business-v2', 'text-business-v3-color-size-set', RULE_VERSION)
                    valid = valid and data.get('category') in ('long_pants', 'shorts')
                if valid:
                    result = deepcopy(result)
                    result['evidence_reuse'] = {
                        'source_task_id': previous['id'], 'source_run_id': provenance['source_run_id'],
                        'reason': '标题与关键词快照不变；本轮仅变更原档S至2XL过滤及保留颜色尺码集合规则',
                        'model_called': False}
                    return result
        result = await getattr(handlers, stage)(context)
        result['local_execution'] = {'mode': 'explicit_local_text_fallback',
                                     'model_called': False, 'network_called': False}
        return result

    return await run_flow(storage, {'sku': no_sku, 'spec': business,
                                    'title': business, 'category': business}, batch_id=batch_id)
