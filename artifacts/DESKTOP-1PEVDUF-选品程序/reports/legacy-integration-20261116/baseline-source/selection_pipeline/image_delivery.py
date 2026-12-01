"""可移除的图片交付离线清单；仅只读选品库，不导入或执行参考工程。"""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(encoded(value).encode('utf-8')).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def configuration(env=None):
    env = os.environ if env is None else env
    provider = env.get('IMAGE_DELIVERY_PROVIDER', '')
    required = ['IMAGE_DELIVERY_COLOR_ADAPTER', 'IMAGE_DELIVERY_UPLOAD_ADAPTER']
    if provider == 'legacy':
        required += ['STUDIO_IMAGE_BASE_URL', 'STUDIO_IMAGE_MODEL', 'STUDIO_IMAGE_API_KEY']
    elif provider == 'gemini':
        required += ['STUDIO_GEMINI_BASE_URL', 'STUDIO_GEMINI_MODEL', 'STUDIO_GEMINI_API_KEY']
    else:
        required += ['IMAGE_DELIVERY_PROVIDER']
    required += ['IMAGE_DELIVERY_GENERATION_ADAPTER']
    missing = [name for name in required if not env.get(name)]
    prompts = {}
    for slot in (1, 2, 3):
        name = 'IMAGE_DELIVERY_PROMPT_' + ('1' if slot == 1 else '23')
        path = env.get(name)
        if path and Path(path).is_file():
            text = Path(path).read_text(encoding='utf-8-sig').replace('{产品类型}', '下装')
            if text.strip():
                prompts[slot] = {'text': text, 'version': digest(text)}
                continue
        missing.append(name)
        prompts[slot] = {'text': None, 'version': 'unconfigured:' + name}
    # 适配器名称只作待接线配置，不代表实现已可调用；本模块永不执行网络请求。
    return {'provider': provider, 'blocked_config': sorted(set(missing)), 'prompts': prompts}


def _images(raw):
    images = []
    for name in ('image', 'image_url', 'images', 'image_urls'):
        values = raw.get(name, [])
        if isinstance(values, str):
            values = [values]
        if not isinstance(values, list):
            continue
        for value in values:
            if not isinstance(value, str):
                continue
            try:
                parsed = urlsplit(value)
                valid = parsed.scheme in ('http', 'https') and parsed.hostname and not parsed.username and not parsed.password
            except ValueError:
                valid = False
            if valid and value not in images:
                images.append(value)
    return images


def read_candidates(source_db, batch_id=None):
    """同一只读事务冻结当前代次的候选和完整成功spec证据。"""
    uri = Path(source_db).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        sql = ('SELECT p.*,r.id AS run_id,r.batch_id,r.rules_json FROM flow_products p '
               'JOIN flow_runs r ON r.product_key=p.id AND r.generation=p.generation '
               "WHERE json_extract(p.summary_json,'$.state')='candidate'")
        args = []
        if batch_id is not None:
            sql += ' AND r.batch_id=?'
            args.append(batch_id)
        products = []
        for row in db.execute(sql + ' ORDER BY p.source_platform,p.product_id', args):
            product = dict(row)
            for name in ('source', 'summary', 'manual', 'rules'):
                product[name] = json.loads(product.pop(name + '_json'))
            spec = db.execute("SELECT id,result FROM flow_tasks WHERE run_id=? AND stage='spec' AND status='succeeded'",
                              (product['run_id'],)).fetchone()
            product['spec_task_id'] = spec['id'] if spec else None
            product['spec'] = json.loads(spec['result']) if spec and spec['result'] else {}
            products.append(product)
        return products


class DeliveryStore:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path), timeout=30)
        self.db.row_factory = sqlite3.Row
        tables = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables - {'image_snapshots', 'image_products', 'image_tasks'}:
            self.db.close()
            raise ValueError('交付状态库必须独立，拒绝写入其他业务库')
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS image_snapshots (
                id TEXT PRIMARY KEY, source_db TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS image_products (
                snapshot_id TEXT NOT NULL, product_key TEXT NOT NULL, class TEXT NOT NULL,
                batch_number INTEGER NOT NULL, frozen_json TEXT NOT NULL,
                PRIMARY KEY(snapshot_id,product_key));
            CREATE TABLE IF NOT EXISTS image_tasks (
                id TEXT PRIMARY KEY, payload_json TEXT NOT NULL,
                generation_status TEXT NOT NULL, upload_status TEXT NOT NULL DEFAULT 'pending',
                remote_receipt TEXT, artifact TEXT, upload_receipt TEXT, updated_at TEXT NOT NULL);
        ''')

    def close(self):
        self.db.close()

    def freeze(self, source_db, config, batch_id=None, require_rule_version=None, product_keys=None, reuse_existing=False):
        if Path(source_db).resolve() == Path(self.db.execute('PRAGMA database_list').fetchone()[2]).resolve():
            raise ValueError('源库与交付状态库不能相同')
        products = read_candidates(source_db, batch_id)
        if product_keys is not None:
            products = [p for p in products if p['source_platform'] + ':' + p['product_id'] in product_keys]
        if require_rule_version:
            invalid = [p['id'] for p in products if (p['spec'].get('data') or {}).get('rule_version') != require_rule_version]
            if invalid:
                raise ValueError('候选存在非指定规则版本，拒绝冻结：' + str(len(invalid)))
        snapshot = digest({'products': products, 'prompts': config['prompts'], 'blocked_config': config['blocked_config'],
                           'provider': config['provider']})
        counts, task_ids = Counter(), []
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            previous_by_product = {}
            if reuse_existing:
                wanted = {(p['source_platform'] + ':' + p['product_id'], p['generation']) for p in products}
                # 在首次写入前只扫描一次；保留原颜色ID的相等语义及重复槽证据。
                for previous in self.db.execute('SELECT id,payload_json FROM image_tasks'):
                    payload = json.loads(previous['payload_json'])
                    product_identity = (payload.get('product_key'), payload.get('generation'))
                    if product_identity in wanted and not payload.get('retry_attempt'):
                        previous_by_product.setdefault(product_identity, []).append(
                            ((payload.get('color') or {}).get('color_option_id'), payload.get('slot'), previous['id']))
            self.db.execute('INSERT OR IGNORE INTO image_snapshots VALUES(?,?,?)', (snapshot, str(Path(source_db).resolve()), now()))
            for product in products:
                summary = product['summary']
                kind = ((summary.get('category') or {}).get('data') or {}).get('category')
                kind = {'长裤': 'long_pants', '短裤': 'shorts'}.get(kind, kind)
                if kind not in ('long_pants', 'shorts'):
                    kind = 'unresolved'
                key = product['source_platform'] + ':' + product['product_id']
                counts[kind] += 1
                batch_number = (counts[kind] - 1) // 100 + 1
                spec = product['spec'].get('data') or {}
                colors = (spec.get('color_size_consistency') or {}).get('colors') or []
                retained = (spec.get('variant_filter') or {}).get('retained_sku_ids')
                blocked = []
                if kind == 'unresolved':
                    blocked.append('candidate_class')
                if not isinstance(retained, list) or not retained:
                    blocked.append('retained_sku_ids')
                if not colors:
                    blocked.append('retained_color_option_ids')
                frozen = dict(product, blocked_data=blocked)
                self.db.execute('INSERT OR IGNORE INTO image_products VALUES(?,?,?,?,?)',
                                (snapshot, key, kind, batch_number, encoded(frozen)))
                options = {encoded(o['option_id']): o for o in spec.get('options', []) if 'option_id' in o}
                seen = set()
                for color in colors:
                    oid = color.get('color_option_id')
                    if oid is None or encoded(oid) in seen:
                        raise ValueError('保留颜色ID缺失或重复')
                    seen.add(encoded(oid))
                    option = options.get(encoded(oid), {})
                    sku_ids = color.get('sku_ids') or []
                    errors = list(blocked)
                    if not sku_ids or not set(sku_ids) <= set(retained or []):
                        errors.append('retained_color_sku_association')
                    if not color.get('normalized_sizes'):
                        errors.append('normalized_sizes')
                    images = _images(option.get('raw') or {})
                    if not images:
                        errors.append('original_color_images:' + str(oid))
                    ids = {slot: digest([key, product['generation'], oid, slot, config['prompts'][slot]['version']])
                           for slot in (1, 2, 3)}
                    previous_slots = {}
                    for old_color, old_slot, old_id in previous_by_product.get((key, product['generation']), ()):
                        if old_color == oid:
                            if old_slot in previous_slots:
                                raise ValueError('原商品颜色槽身份重复，须对账')
                            previous_slots[old_slot] = old_id
                    if previous_slots:
                        if set(previous_slots) != {1, 2, 3}:
                            raise ValueError('原商品颜色槽不完整，须对账')
                        ids = previous_slots
                    for slot in (1, 2, 3):
                        if previous_slots:
                            original = self.task(ids[slot])['payload']
                            if (original.get('normalized_sizes') != color.get('normalized_sizes', [])
                                    or original.get('sku_ids') != sku_ids
                                    or original.get('depends_on') != (ids[1] if slot > 1 else None)):
                                raise ValueError('既有冻结源尺码/SKU/父依赖变化，须对账')
                            task_ids.append(ids[slot])
                            continue
                        payload = {'product_key': key, 'generation': product['generation'], 'run_id': product['run_id'],
                                   'spec_task_id': product['spec_task_id'], 'class': kind,
                                   'rule_versions': summary.get('rule_versions', []), 'spec_rule_version': spec.get('rule_version'),
                                   'color_filter_rule_version': (spec.get('variant_filter') or {}).get('rule_version'),
                                   'color_size_rule_version': (spec.get('color_size_consistency') or {}).get('rule_version'),
                                   'color': color, 'original_option': option, 'sku_ids': sku_ids,
                                   'normalized_sizes': color.get('normalized_sizes', []), 'original_images': images,
                                   'slot': slot, 'depends_on': ids[1] if slot > 1 else None,
                                   'reference_policy': 'original_color_images' if slot == 1 else 'slot_1_generated_image',
                                   'prompt': config['prompts'][slot], 'provider': config['provider'],
                                   'blocked_config': config['blocked_config'], 'blocked_data': errors}
                        status = 'blocked' if errors or config['blocked_config'] else 'planned'
                        old = self.db.execute('SELECT payload_json,generation_status FROM image_tasks WHERE id=?', (ids[slot],)).fetchone()
                        # 同一付费身份遇到数据/配置变化不可覆盖既有结果或悄然再次付费。
                        if old and json.loads(old[0]) != payload:
                            previous = json.loads(old[0])
                            comparable = lambda p: {k: v for k, v in p.items() if k not in ('blocked_config', 'provider')}
                            if comparable(previous) != comparable(payload):
                                raise ValueError('相同任务身份的冻结输入变化；请核对generation或prompt版本')
                            if old['generation_status'] not in ('blocked', 'planned'):
                                raise ValueError('已提交任务不能切换provider或配置；请先对账')
                            self.db.execute('UPDATE image_tasks SET payload_json=?,generation_status=?,updated_at=? WHERE id=?',
                                            (encoded(payload), status, now(), ids[slot]))
                        self.db.execute('INSERT OR IGNORE INTO image_tasks(id,payload_json,generation_status,updated_at) VALUES(?,?,?,?)',
                                        (ids[slot], encoded(payload), status, now()))
                        task_ids.append(ids[slot])
        return {'snapshot_id': snapshot, 'products': len(products), 'classes': dict(counts), 'task_ids': task_ids,
                'blocked_config': config['blocked_config'], 'execution': 'offline_only'}

    def task(self, task_id):
        row = self.db.execute('SELECT * FROM image_tasks WHERE id=?', (task_id,)).fetchone()
        if row is None:
            raise ValueError('图片任务不存在')
        result = dict(row)
        result['payload'] = json.loads(result.pop('payload_json'))
        return result

    def derive_retry(self, task_ids, authorization):
        """一次显式授权的不可变派生；原unknown、成功产物和回执均不覆盖。"""
        if (authorization.get('attempt') != 1 or authorization.get('authorization') != 'explicit_user_once'
                or not isinstance(authorization.get('queue_id'), str) or not authorization['queue_id']):
            raise ValueError('retry_authorization_required')
        tasks = [self.task(key) for key in task_ids]
        if not tasks or any(t['payload'].get('retry_attempt') for t in tasks):
            raise ValueError('retry_budget_exhausted')
        owners = {(t['payload']['product_key'], t['payload']['generation']) for t in tasks}
        if len(owners) != 1:
            raise ValueError('retry_source_identity_mismatch')
        owner = next(iter(owners))
        all_ids = {r['id'] for r in self.db.execute('SELECT id,payload_json FROM image_tasks')
                   if (lambda p: (p.get('product_key'), p.get('generation')) == owner and not p.get('retry_attempt'))(json.loads(r['payload_json']))}
        if all_ids != set(task_ids):
            raise ValueError('retry_incomplete_source_tasks')
        for row in self.db.execute('SELECT payload_json FROM image_tasks'):
            previous = json.loads(row['payload_json'])
            proof = previous.get('retry_provenance') or {}
            if proof.get('source_task_id') in task_ids and proof.get('authorization') != authorization:
                raise ValueError('retry_budget_exhausted')
        token = digest({'retry_v1': authorization, 'source_ids': sorted(task_ids)})
        ids = {t['id']: digest(['retry_v1', token, t['id']]) for t in tasks}
        existing = [self.db.execute('SELECT id FROM image_tasks WHERE id=?', (ids[t['id']],)).fetchone() for t in tasks]
        if any(existing):
            if not all(existing):
                raise ValueError('retry_partial_freeze')
            return [ids[key] for key in task_ids]
        with self.db:
            for task in tasks:
                payload = json.loads(encoded(task['payload']))
                if task['generation_status'] == 'blocked' or payload.get('blocked_data') or payload.get('blocked_config'):
                    raise ValueError('retry_static_blocker')
                if task['generation_status'] != 'generated' and task['remote_receipt']:
                    raise ValueError('retry_remote_generation_requires_resume')
                parent = payload.get('depends_on')
                if task['generation_status'] == 'generated' and parent and self.task(parent)['generation_status'] != 'generated':
                    raise ValueError('retry_parent_provenance_missing')
                provenance = {'authorization': authorization, 'source_task_id': task['id'],
                              'source_payload_digest': digest(task['payload']), 'source_owner': list(owner),
                              'source_artifact_digest': hashlib.sha256(Path(task['artifact']).read_bytes()).hexdigest() if task['artifact'] else None,
                              'source_parent': parent}
                payload.update(retry_attempt=token, retry_provenance=provenance)
                payload['depends_on'] = ids[parent] if parent else None
                generated = task['generation_status'] == 'generated'
                self.db.execute('INSERT INTO image_tasks VALUES(?,?,?,?,?,?,?,?)',
                    (ids[task['id']], encoded(payload), 'generated' if generated else 'planned',
                     task['upload_status'] if generated and task['upload_status'] != 'unknown' else 'pending', task['remote_receipt'] if generated else None,
                     task['artifact'] if generated else None, task['upload_receipt'] if generated else None, now()))
        return [ids[key] for key in task_ids]

    def validate_retry(self, task):
        payload = task['payload']
        proof = payload.get('retry_provenance')
        if not payload.get('retry_attempt'):
            if proof:
                raise ValueError('retry_provenance_without_attempt')
            return
        if not isinstance(proof, dict):
            raise ValueError('retry_provenance_missing')
        source = self.task(proof['source_task_id'])
        auth = proof['authorization']
        token = digest({'retry_v1': auth, 'source_ids': sorted(r['id'] for r in self.db.execute('SELECT id,payload_json FROM image_tasks')
            if (lambda p: (p.get('product_key'), p.get('generation')) == tuple(proof['source_owner']) and not p.get('retry_attempt'))(json.loads(r['payload_json'])))})
        expected = dict(source['payload'], retry_attempt=token, retry_provenance=proof)
        if expected.get('depends_on'):
            expected['depends_on'] = digest(['retry_v1', token, expected['depends_on']])
        if (auth.get('attempt') != 1 or auth.get('authorization') != 'explicit_user_once'
                or digest(source['payload']) != proof['source_payload_digest'] or payload != expected
                or task['id'] != digest(['retry_v1', token, source['id']])):
            raise ValueError('retry_provenance_mismatch')
        if proof.get('source_artifact_digest'):
            if not task['artifact'] or hashlib.sha256(Path(task['artifact']).read_bytes()).hexdigest() != proof['source_artifact_digest']:
                raise ValueError('retry_reused_artifact_changed')

    def begin_generation(self, task_id):
        """适配器提交前先标记unknown；崩溃或无回执绝不自动重发。"""
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            task = self.task(task_id)
            if task['generation_status'] != 'planned':
                raise ValueError('仅planned任务可提交；未知结果须先对账，不得盲重发')
            parent = task['payload']['depends_on']
            if parent and self.task(parent)['generation_status'] != 'generated':
                raise ValueError('须先取得slot1生成图，不能用原图替代')
            self.db.execute("UPDATE image_tasks SET generation_status='unknown',updated_at=? WHERE id=?", (now(), task_id))
        return task['payload']

    def generation_receipt(self, task_id, receipt, artifact=None):
        if not isinstance(receipt, dict) or not receipt.get('request_id'):
            raise ValueError('须提供真实request_id回执')
        with self.db:
            task = self.task(task_id)
            if task['generation_status'] not in ('unknown', 'submitted'):
                raise ValueError('任务未提交或已有生成结果')
            if task['remote_receipt'] and json.loads(task['remote_receipt']) != receipt:
                raise ValueError('不得替换已有远端回执')
            if artifact is not None and (not isinstance(artifact, str) or not Path(artifact).is_file()):
                raise ValueError('生成产物须为已取得的本地文件')
            self.db.execute('UPDATE image_tasks SET generation_status=?,remote_receipt=?,artifact=?,updated_at=? WHERE id=?',
                            ('generated' if artifact else 'submitted', encoded(receipt), artifact, now(), task_id))

    def begin_upload(self, task_id):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            task = self.task(task_id)
            if task['generation_status'] != 'generated' or task['upload_status'] not in ('pending', 'failed'):
                raise ValueError('上传须有生成产物，未知上传结果须先对账')
            self.db.execute("UPDATE image_tasks SET upload_status='unknown',updated_at=? WHERE id=?", (now(), task_id))
        return task['artifact']

    def upload_receipt(self, task_id, receipt):
        if not isinstance(receipt, dict) or not receipt.get('remote_id') or not _images({'image': receipt.get('url')}):
            raise ValueError('上传回执须包含真实remote_id和HTTP(S) URL')
        with self.db:
            if self.task(task_id)['upload_status'] != 'unknown':
                raise ValueError('上传未提交或已确认')
            self.db.execute("UPDATE image_tasks SET upload_status='uploaded',upload_receipt=?,updated_at=? WHERE id=?",
                            (encoded(receipt), now(), task_id))

    def status(self):
        states = [dict(r) for r in self.db.execute('SELECT generation_status,upload_status,COUNT(*) AS count '
                                                  'FROM image_tasks GROUP BY generation_status,upload_status')]
        blocked = Counter()
        for row in self.db.execute('SELECT payload_json FROM image_tasks'):
            payload = json.loads(row[0])
            blocked.update(payload['blocked_config'] + payload['blocked_data'])
        blocked_products = []
        for row in self.db.execute('SELECT snapshot_id,product_key,frozen_json FROM image_products'):
            reasons = json.loads(row['frozen_json']).get('blocked_data', [])
            if reasons:
                blocked_products.append({'snapshot_id': row['snapshot_id'], 'product_key': row['product_key'],
                                         'blocked_data': reasons})
        return {'tasks': states, 'blocked': dict(blocked), 'blocked_products': blocked_products, 'execution': 'offline_only'}


def main():
    parser = argparse.ArgumentParser(description='独立图片交付离线清单，不执行生图、上传或采集')
    parser.add_argument('--state-db', required=True, help='独立交付SQLite路径，父目录须已存在')
    commands = parser.add_subparsers(dest='command', required=True)
    freeze = commands.add_parser('freeze', help='只读正式库冻结候选和任务')
    freeze.add_argument('--source-db', required=True)
    freeze.add_argument('--verbose', action='store_true', help='显式输出全部任务ID；默认仅摘要')
    freeze.add_argument('--batch-id')
    freeze.add_argument('--require-rule-version', help='只接受指定spec规则版本，发现旧版则拒绝整次冻结')
    commands.add_parser('status', help='查看本地状态和明确阻塞配置名')
    task = commands.add_parser('task', help='查看冻结任务及输入关联')
    task.add_argument('task_id')
    args = parser.parse_args()
    if args.command == 'freeze' and Path(args.source_db).resolve() == Path(args.state_db).resolve():
        parser.error('源库与交付状态库不能相同')
    store = DeliveryStore(args.state_db)
    try:
        if args.command == 'freeze':
            result = store.freeze(args.source_db, configuration(), args.batch_id, args.require_rule_version)
            result['task_count'] = len(result['task_ids'])
            if not args.verbose:
                del result['task_ids']
        elif args.command == 'task':
            result = store.task(args.task_id)
        else:
            result = store.status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        store.close()


if __name__ == '__main__':
    main()
