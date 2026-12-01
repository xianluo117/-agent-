"""当前候选镜像；独立注册表，永不改写分析、历史或人工字段。"""
import json
import re
import threading

from .feishu import FeishuError, PRODUCT_FIELDS, _fields, _text


NAMES = {'long_pants': '长裤候选', 'shorts': '短裤候选'}
CANDIDATE_FIELDS = PRODUCT_FIELDS + [
    {'name': name, 'type': 'text'} for name in
    ('候选有效性', '分类来源', '总库表ID', '总库记录ID', '总库引用状态', '本地产品引用')
]


def classification(product):
    summary = product.get('summary') or {}
    category = ((summary.get('category') or {}).get('data') or {}).get('category')
    if category:
        return category, 'summary.category.data.category'
    title = _fields(product.get('source') or {}).get('title', '')
    if re.search(r'短裤|五分|5分|中裤|shorts', title, re.I):
        return 'shorts', '原标题派生（非模型结论）'
    if re.search(r'长裤|牛仔裤|long\s*pants|jeans', title, re.I):
        return 'long_pants', '原标题派生（非模型结论）'
    return None, '原标题无法明确分类'


class CandidateSync:
    def __init__(self, feishu, storage):
        self.remote, self.storage = feishu, storage
        feishu._storage = storage
        self.base = feishu.settings.analysis_base_token
        self.db = storage.db
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS candidate_tables (
                base_token TEXT NOT NULL, kind TEXT NOT NULL,
                table_name TEXT NOT NULL, table_id TEXT,
                PRIMARY KEY(base_token,table_name), UNIQUE(base_token,table_id)
            );
            CREATE TABLE IF NOT EXISTS candidate_routes (
                base_token TEXT NOT NULL, kind TEXT NOT NULL, product_key TEXT NOT NULL,
                table_id TEXT NOT NULL, record_id TEXT NOT NULL,
                PRIMARY KEY(base_token,kind,product_key),
                UNIQUE(base_token,table_id,record_id)
            );
        ''')

    def _table(self, kind, name, listed):
        found = [r for r in listed if r.get('name') == name]
        if len(found) > 1:
            raise FeishuError('候选表同名冲突，拒绝写入')
        old = self.db.execute('SELECT table_id FROM candidate_tables WHERE base_token=? AND table_name=?',
                              (self.base, name)).fetchone()
        if not found:
            if old:
                raise FeishuError('候选建表结果未知或已登记表缺失；禁止重复创建，需按名找回')
            with self.db:
                self.db.execute('INSERT INTO candidate_tables VALUES(?,?,?,NULL)', (self.base, kind, name))
            try:
                self.remote._json_run([*self.remote._args('+table-create'), '--name', name],
                                      CANDIDATE_FIELDS, '--fields')
            except FeishuError:
                pass
            found = [r for r in self.remote._table_list() if r.get('name') == name]
            if len(found) != 1:
                raise FeishuError('候选建表结果未知，保留登记；仅允许按名找回')
        table = found[0].get('table_id', found[0].get('id'))
        if not table or (old and old[0] and old[0] != table):
            raise FeishuError('候选表ID与注册表冲突')
        schema = self.remote._schema_names(table, self.base)
        missing = [f for f in CANDIDATE_FIELDS if f['name'] not in schema]
        if missing:
            if any(f['name'] not in ('总库引用状态', '本地产品引用') for f in missing):
                raise FeishuError('候选表字段不完整，拒绝写入')
            self.remote._json_run(self.remote._args('+field-create', table_id=table), missing)
            for attempt in range(3):
                if attempt:
                    threading.Event().wait(attempt)
                schema = self.remote._schema_names(table, self.base)
                if all(f['name'] in schema for f in CANDIDATE_FIELDS):
                    break
            else:
                raise FeishuError('候选新增引用字段读回不一致；只重读，不重发创建')
        with self.db:
            self.db.execute('INSERT INTO candidate_tables VALUES(?,?,?,?) '
                            'ON CONFLICT(base_token,table_name) DO UPDATE SET table_id=excluded.table_id',
                            (self.base, kind, name, table))
        return table

    def _load(self):
        listed = self.remote._table_list()
        tables, rows = {}, {}
        for kind, name in NAMES.items():
            names = {name}
            names.update(r['name'] for r in listed if re.fullmatch(re.escape(name) + r'__分表_[0-9]{4,}', r.get('name', '')))
            names.update(r[0] for r in self.db.execute(
                'SELECT table_name FROM candidate_tables WHERE base_token=? AND kind=?', (self.base, kind)))
            for title in sorted(names):
                table = self._table(kind, title, listed)
                tables[table] = kind
                rows[table] = self.remote.read_records(table, [f['name'] for f in CANDIDATE_FIELDS])
        return tables, rows

    def _write(self, table, updates):
        size = min(200, self.remote.settings.feishu_sync_batch_size)
        pairs = list(updates.items())
        for start in range(0, len(pairs), size):
            batch = dict(pairs[start:start + size])
            receipt = self.remote._json_run(self.remote._args('+record-batch-update', table_id=table),
                                             {'update_records': batch})
            if isinstance(receipt, dict) and (receipt.get('ignored_fields') or receipt.get('failed_records')):
                raise FeishuError('候选更新部分失败，保留待同步项')
            self.remote._verify_updates(table, batch)

    def sync(self, products, full=False):
        self.remote.settings.validate_sync()
        capacity = getattr(self.remote.settings, 'feishu_candidate_capacity', 2000)
        if type(capacity) is not int or capacity < 0 or capacity > 2000:
            raise ValueError('候选单表容量必须为0至2000的整数')
        products = {p['key']: p for p in products}
        desired = {}
        for key, product in products.items():
            if product.get('summary', {}).get('state') == 'candidate':
                kind, source = classification(product)
                if kind not in NAMES:
                    raise FeishuError('候选分类无法明确，未修改分析结果；请人工核对')
                desired[key] = (kind, source)
        # 普通flow处理中没有候选且从未创建镜像时无需空建表，保持旧mock兼容。
        registered = self.db.execute('SELECT 1 FROM candidate_tables WHERE base_token=?', (self.base,)).fetchone()
        if not full and not desired and not registered:
            return {'active': 0, 'inactive': 0, 'tables': {}}
        tables, rows = self._load()
        indexes, counts = {}, {}
        for table, records in rows.items():
            counts[table] = len(records)
            for row in records:
                fields = _fields(row)
                key, rid = _text(fields.get('产品键')), row.get('record_id')
                index_key = (tables[table], key)
                if not key or not rid or index_key in indexes:
                    raise FeishuError('候选跨分表产品键重复或缺失')
                indexes[index_key] = (table, rid, fields)
        for route in self.db.execute('SELECT * FROM candidate_routes WHERE base_token=?', (self.base,)):
            actual = indexes.get((route['kind'], route['product_key']))
            if not actual or actual[:2] != (route['table_id'], route['record_id']):
                raise FeishuError('候选持久路由与远端不一致，拒绝覆盖')
        refs = {}
        for key in desired:
            ref = self.storage.remote_route('product', key)
            if ref:
                if ref['base_token'] != self.base:
                    raise FeishuError('候选总库引用不在同一Base')
                refs[key] = ref
        if len(refs) != len(desired):
            remote_refs, _ = self.remote._all_routes('product')
            refs.update({key: remote_refs[key] for key in desired if key in remote_refs})
        missing_refs = set(desired) - set(refs)
        primary = self.remote._require_table('analysis_table_id')
        updates, pending = {}, []
        for (kind, key), (table, rid, fields) in indexes.items():
            if key not in products and not full:
                continue
            if key not in desired or desired[key][0] != kind:
                # 只写有效性，不覆盖旧机器快照或人工字段。
                if fields.get('候选有效性') != '失效':
                    updates.setdefault(table, {})[rid] = {'候选有效性': '失效'}
        for key, (kind, source) in desired.items():
            fields = self.remote._product_fields(products[key])
            fields.update(产品分类=NAMES[kind].removesuffix('候选'), 分类来源=source,
                          候选有效性='有效', 总库表ID=refs.get(key, {}).get('table_id', primary),
                          总库记录ID=refs.get(key, {}).get('record_id', ''),
                          总库引用状态='总库记录待同步' if key in missing_refs else '已关联',
                          本地产品引用='flow_products:' + str(products[key].get('id', key)))
            actual = indexes.get((kind, key))
            if actual:
                table, rid, old = actual
                # 重试恢复未知结果也严格读回，人工字段不在机器payload中。
                updates.setdefault(table, {})[rid] = fields
            else:
                pending.append((kind, key, dict(fields, 侵权检查='暂缓／未评估')))
        for table, batch in updates.items():
            self._write(table, batch)
        size = min(200, self.remote.settings.feishu_sync_batch_size)
        for kind in NAMES:
            remaining = [item for item in pending if item[0] == kind]
            while remaining:
                if not capacity:
                    raise FeishuError('候选表容量为0，禁止新增')
                table = next((t for t in tables if tables[t] == kind and counts[t] < capacity), None)
                if table is None:
                    number = 1
                    known_names = {r[0] for r in self.db.execute(
                        'SELECT table_name FROM candidate_tables WHERE base_token=?', (self.base,))}
                    while NAMES[kind] + '__分表_%04d' % number in known_names:
                        number += 1
                    table = self._table(kind, NAMES[kind] + '__分表_%04d' % number, self.remote._table_list())
                    tables[table], counts[table] = kind, 0
                count = min(size, capacity - counts[table], len(remaining))
                batch, remaining = remaining[:count], remaining[count:]
                payload = [item[2] for item in batch]
                ids = self.remote._create(table, payload)
                self.remote._verify_updates(table, dict(zip(ids, payload)))
                for (_, key, fields), rid in zip(batch, ids):
                    indexes[(kind, key)] = (table, rid, fields)
                counts[table] += count
                print(json.dumps({'candidate_batch': kind, 'written': count}, ensure_ascii=False), flush=True)
        with self.db:
            for (kind, key), (table, rid, _) in indexes.items():
                self.db.execute('INSERT INTO candidate_routes VALUES(?,?,?,?,?) '
                                'ON CONFLICT(base_token,kind,product_key) DO UPDATE SET '
                                'table_id=excluded.table_id,record_id=excluded.record_id',
                                (self.base, kind, key, table, rid))
        # 最终独立全量读回，核验有效集合和分表容量，不依赖写入回执计数。
        result, active, inactive = {}, set(), 0
        for table, kind in tables.items():
            records = self.remote.read_records(table, ['产品键', '候选有效性'])
            if len(records) > capacity:
                raise FeishuError('候选表总记录超过容量预算')
            keys = [_text(_fields(r).get('产品键')) for r in records]
            if len(keys) != len(set(keys)):
                raise FeishuError('候选最终读回产品键重复')
            valid = 0
            for row in records:
                fields = _fields(row)
                key = _text(fields.get('产品键'))
                if fields.get('候选有效性') == '有效':
                    if key in active:
                        raise FeishuError('候选跨类有效记录重复')
                    active.add(key)
                    valid += 1
                    if (full or key in products) and (key not in desired or desired[key][0] != kind):
                        raise FeishuError('候选有效集合与快照不一致')
                elif fields.get('候选有效性') == '失效':
                    inactive += 1
                else:
                    raise FeishuError('候选有效性缺失或无效')
            result[table] = {'kind': kind, 'total': len(records), 'active': valid, 'inactive': len(records) - valid}
        if not set(desired).issubset(active) or (full and active != set(desired)):
            raise FeishuError('候选有效集合与本地快照不一致')
        return {'active': len(active), 'inactive': inactive, 'master_reference_pending': len(missing_refs), 'tables': result}

    def snapshot(self, batch_id=None):
        # SQLite显式读事务保证所有产品来自同一时点，远端I/O前释放事务。
        with self.db:
            self.db.execute('BEGIN')
            products = self.storage.flow_products(batch_id)
        return self.sync(products, full=batch_id is None)
