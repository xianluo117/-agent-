"""SQLite 持久化与原子任务领取。"""

import json
import os
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit
from contextlib import contextmanager
import uuid
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def database_lock(path):
    """所有 CLI 命令共用非阻塞进程锁，退出或崩溃由操作系统释放。"""
    lock_path = Path(str(Path(path).resolve()) + '.lock')
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open('a+b') as handle:
        handle.seek(0, 2)
        if handle.tell() == 0:
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RuntimeError('该数据库正被另一条流水线命令使用，请等待其结束') from None
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == 'nt':
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


class Storage:
    def __init__(self, path):
        if str(path) != ':memory:':
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path), timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA journal_mode = WAL')
        self.db.execute('PRAGMA foreign_keys = ON')
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS batches (
                id TEXT PRIMARY KEY, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES batches(id),
                stage TEXT NOT NULL, payload TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK(status IN ('pending','running','succeeded','failed')),
                result TEXT, error TEXT, checkpoint TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS task_queue ON tasks(stage, status);
            CREATE TABLE IF NOT EXISTS backup_receipts (
                source TEXT PRIMARY KEY, name TEXT NOT NULL,
                status TEXT NOT NULL, receipt TEXT, error TEXT,
                updated_at TEXT NOT NULL
            );
        ''')
        self._flow_schema()

    def _flow_schema(self):
        # 兼容已有本地流水线数据；SQLite 会同步修正外键引用。
        with self.db:
            for name in ('products', 'runs', 'tasks', 'events', 'outbox', 'routes'):
                old = 'workflow_' + name
                new = 'flow_' + name
                tables = {row[0] for row in self.db.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")}
                if old in tables and new not in tables:
                    self.db.execute('ALTER TABLE ' + old + ' RENAME TO ' + new)
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS flow_products (
                id TEXT PRIMARY KEY, source_platform TEXT NOT NULL,
                product_id TEXT NOT NULL, generation INTEGER NOT NULL,
                source_json TEXT NOT NULL, summary_json TEXT NOT NULL,
                manual_json TEXT NOT NULL DEFAULT '{}', updated_at TEXT NOT NULL,
                UNIQUE(source_platform, product_id)
            );
            CREATE TABLE IF NOT EXISTS flow_runs (
                id TEXT PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES batches(id),
                product_key TEXT NOT NULL REFERENCES flow_products(id),
                generation INTEGER NOT NULL, source_json TEXT NOT NULL,
                rules_json TEXT NOT NULL, created_at TEXT NOT NULL,
                UNIQUE(product_key, generation)
            );
            CREATE TABLE IF NOT EXISTS flow_tasks (
                id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES flow_runs(id),
                stage TEXT NOT NULL CHECK(stage IN ('sku','spec','title','category')),
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK(status IN ('pending','running','succeeded','failed','stale')),
                checkpoint TEXT, result TEXT, attempts INTEGER NOT NULL DEFAULT 0,
                error TEXT, updated_at TEXT NOT NULL, UNIQUE(run_id, stage)
            );
            CREATE INDEX IF NOT EXISTS flow_queue ON flow_tasks(stage,status);
            CREATE TABLE IF NOT EXISTS flow_events (
                id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES flow_runs(id),
                task_id TEXT REFERENCES flow_tasks(id), kind TEXT NOT NULL,
                data_json TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS flow_outbox (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('product','event')),
                product_key TEXT NOT NULL REFERENCES flow_products(id),
                generation INTEGER NOT NULL, run_id TEXT NOT NULL REFERENCES flow_runs(id),
                event_id TEXT REFERENCES flow_events(id), status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL, synced_at TEXT
            );
            CREATE INDEX IF NOT EXISTS flow_sync ON flow_outbox(status,kind);
            CREATE TABLE IF NOT EXISTS flow_routes (
                product_key TEXT PRIMARY KEY REFERENCES flow_products(id),
                remote_record_id TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TRIGGER IF NOT EXISTS flow_result_immutable
            BEFORE UPDATE ON flow_tasks WHEN OLD.status='succeeded'
            BEGIN SELECT RAISE(ABORT, '成功任务不可修改'); END;
        ''')
        self._route_schema()
        self.db.execute('''CREATE TABLE IF NOT EXISTS flow_table_creations (
            base_token TEXT NOT NULL, table_name TEXT NOT NULL,
            created_at TEXT NOT NULL, PRIMARY KEY(base_token,table_name)
        )''')
        if self.db.execute('PRAGMA user_version').fetchone()[0] < 2:
            self.db.execute('PRAGMA user_version = 2')

    def close(self):
        self.db.close()

    @staticmethod
    def _json(value):
        return json.dumps(value, ensure_ascii=False, allow_nan=False)

    @staticmethod
    def _source(record):
        if not isinstance(record, dict):
            raise ValueError('每条记录必须是对象')
        source = dict(record)
        platform = source.get('source_platform') or source.get('platform') or '1688'
        product_id = source.get('product_id')
        url = source.get('product_url') or ''
        if not isinstance(platform, str) or not platform.strip() or not isinstance(url, str):
            raise ValueError('来源平台和链接必须是字符串')
        platform, url = platform.strip(), url.strip()
        url_ids = []
        if url:
            parsed = urlsplit(url)
            host = (parsed.hostname or '').lower()
            if parsed.scheme not in ('http', 'https') or not host or parsed.username or parsed.password:
                raise ValueError('商品链接必须是有效 HTTP(S) 链接')
            if platform == '1688' and not (host == '1688.com' or host.endswith('.1688.com')):
                raise ValueError('1688 商品链接域名不匹配')
            match = re.fullmatch(r'/offer/(\d+)\.html/?', parsed.path)
            if match:
                url_ids.append(match.group(1))
            query = parse_qs(parsed.query)
            for key in ('id', 'offerId', 'offer_id', 'product_id'):
                url_ids.extend(query.get(key, []))
            if not url_ids or len(set(url_ids)) != 1:
                raise ValueError('商品链接缺少唯一商品 ID')
        if product_id is None or product_id == '':
            product_id = url_ids[0] if url_ids else None
        if isinstance(product_id, bool) or not isinstance(product_id, (str, int)) or not str(product_id).strip():
            raise ValueError('记录缺少有效 product_id，且不能从 product_url 提取')
        product_id = str(product_id).strip()
        if platform == '1688' and not re.fullmatch(r'[0-9]+', product_id):
            raise ValueError('1688 商品 ID 必须是数字')
        if url_ids and url_ids[0] != product_id:
            raise ValueError('product_id 与 product_url 不一致')
        source.update(source_platform=platform, product_id=product_id, product_url=url)
        for key in ('title', 'main_image', 'source_record_id'):
            value = source.get(key)
            if value is None:
                value = ''
            if not isinstance(value, (str, int)) or isinstance(value, bool):
                raise ValueError('来源字段必须是文本或整数')
            source[key] = str(value)
        return source

    def _flow_outbox(self, run, kind, event_id=None):
        self.db.execute(
            'INSERT INTO flow_outbox(id,kind,product_key,generation,run_id,event_id,created_at) '
            'VALUES(?,?,?,?,?,?,?)',
            (uuid.uuid4().hex, kind, run['product_key'], run['generation'], run['id'], event_id, now()))

    def _flow_event(self, run, kind, task_id=None, data=None):
        event_id = uuid.uuid4().hex
        stored_run = self.db.execute('SELECT * FROM flow_runs WHERE id=?', (run['id'],)).fetchone()
        source = json.loads(stored_run['source_json'])
        task = self._flow_row(task_id) if task_id else None
        checkpoint = json.loads(task['checkpoint']) if task and task['checkpoint'] else {}
        refs = {'source_ref': run['id'], 'rules_ref': run['id'], 'task_id': task_id,
                'attempt': task['attempts'] if task else 0,
                'result_ref': task_id if task and task['status'] == 'succeeded' else None}
        refs['stage_refs'] = {row['stage']: row['id'] for row in self.db.execute(
            "SELECT stage,id FROM flow_tasks WHERE run_id=? AND status='succeeded'", (run['id'],))}
        if isinstance(checkpoint, dict) and checkpoint.get('remote_task_id'):
            refs['remote_task_id'] = checkpoint['remote_task_id']
        details = {'batch_id': stored_run['batch_id'],
                   'product_key': source['source_platform'] + ':' + source['product_id'],
                   'product_id': source['product_id'], 'generation': run['generation'],
                   'stage': task['stage'] if task else 'sku',
                   'attempt': task['attempts'] if task else 0,
                   'attempts': task['attempts'] if task else 0,
                   'status': task['status'] if task else 'pending',
                   'error': task['error'] if task else None, 'refs': refs,
                   'evidence': refs}
        details.update(data or {})
        self.db.execute('INSERT INTO flow_events VALUES(?,?,?,?,?,?)',
                        (event_id, run['id'], task_id, kind, self._json(details), now()))
        self._flow_outbox(run, 'event', event_id)
        return event_id

    def flow_enqueue(self, records, rules):
        """每次显式导入均生成新代次；同批重复商品也按输入顺序递增。"""
        if not isinstance(records, list) or not records or not isinstance(rules, list):
            raise ValueError('records 必须是非空列表，rules 必须是列表')
        sources = [self._source(record) for record in records]
        rules_json = self._json(rules)
        batch_id = uuid.uuid4().hex
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            self.db.execute('INSERT INTO batches VALUES(?,?)', (batch_id, now()))
            for source in sources:
                old = self.db.execute(
                    'SELECT * FROM flow_products WHERE source_platform=? AND product_id=?',
                    (source['source_platform'], source['product_id'])).fetchone()
                product_key = old['id'] if old else uuid.uuid4().hex
                generation = old['generation'] + 1 if old else 1
                run = {'id': uuid.uuid4().hex, 'product_key': product_key, 'generation': generation}
                summary = {'state': 'in_progress', 'stage': 'sku', 'ip_status': 'deferred',
                           'scope_notice': '未做侵权审核', 'source_ref': run['id'],
                           'reason': '', 'reason_codes': [], 'sku_task_ref': None,
                           'batch_id': batch_id,
                           'rule_versions': list(dict.fromkeys(str(rule.get('规则版本', '')) for rule in rules))}
                source_json = self._json(source)
                if old:
                    self.db.execute(
                        'UPDATE flow_products SET generation=?,source_json=?,summary_json=?,updated_at=? WHERE id=?',
                        (generation, source_json, self._json(summary), now(), product_key))
                    self.db.execute(
                        "UPDATE flow_tasks SET status='stale',updated_at=? WHERE status IN ('pending','failed') "
                        'AND run_id IN (SELECT id FROM flow_runs WHERE product_key=?)', (now(), product_key))
                else:
                    self.db.execute(
                        'INSERT INTO flow_products(id,source_platform,product_id,generation,source_json,summary_json,updated_at) '
                        'VALUES(?,?,?,?,?,?,?)', (product_key, source['source_platform'], source['product_id'],
                                                generation, source_json, self._json(summary), now()))
                self.db.execute('INSERT INTO flow_runs VALUES(?,?,?,?,?,?,?)',
                                (run['id'], batch_id, product_key, generation, source_json, rules_json, now()))
                self.db.execute('INSERT INTO flow_tasks(id,run_id,stage,updated_at) VALUES(?,?,?,?)',
                                (uuid.uuid4().hex, run['id'], 'sku', now()))
                self._flow_event(run, 'enqueued')
                self._flow_outbox(run, 'product')
        return batch_id

    def _flow_row(self, task_id):
        row = self.db.execute(
            'SELECT t.*,r.batch_id,r.product_key,r.generation,r.source_json,r.rules_json,'
            'p.generation AS current_generation FROM flow_tasks t '
            'JOIN flow_runs r ON r.id=t.run_id JOIN flow_products p ON p.id=r.product_key '
            'WHERE t.id=?', (task_id,)).fetchone()
        if row is None:
            raise ValueError('流水线任务不存在')
        return dict(row)

    def flow_task(self, taskid):
        """按任务引用读取完整本地证据和冻结的来源、规则，不触发执行。"""
        task = self._flow_row(taskid)
        for field in ('checkpoint', 'result'):
            task[field] = json.loads(task[field]) if task[field] is not None else None
        task['source'] = json.loads(task.pop('source_json'))
        task['rules'] = json.loads(task.pop('rules_json'))
        return task

    def flow_claim(self, stage, batch_id=None):
        if stage not in ('sku', 'spec', 'title', 'category'):
            raise ValueError('未知流水线阶段')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            sql = ("SELECT t.id FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id "
                   "JOIN flow_products p ON p.id=r.product_key WHERE t.status='pending' "
                   'AND t.stage=? AND r.generation=p.generation')
            args = [stage]
            if batch_id is not None:
                sql += ' AND r.batch_id=?'
                args.append(batch_id)
            found = self.db.execute(sql + ' ORDER BY t.rowid LIMIT 1', args).fetchone()
            if found is None:
                return None
            self.db.execute("UPDATE flow_tasks SET status='running',attempts=attempts+1,updated_at=? WHERE id=?",
                            (now(), found['id']))
            task = self._flow_row(found['id'])
            run = {'id': task['run_id'], 'product_key': task['product_key'], 'generation': task['generation']}
            self._flow_event(run, 'started', task['id'], {'attempt': task['attempts']})
            previous, stage_refs = {}, {}
            for row in self.db.execute("SELECT id,stage,result FROM flow_tasks WHERE run_id=? AND status='succeeded'",
                                       (task['run_id'],)):
                previous[row['stage']] = json.loads(row['result'])
                stage_refs[row['stage']] = {'task_id': row['id'], 'result_ref': row['id']}
            source = json.loads(task.pop('source_json'))
            rules = json.loads(task.pop('rules_json'))
            task['checkpoint'] = json.loads(task['checkpoint']) if task['checkpoint'] else None
            task['payload'] = source
            task['context'] = {'source': source, 'rules': rules, **previous, 'stage_refs': stage_refs}
            return task

    def flow_checkpoint(self, taskid, value):
        with self.db:
            row = self._flow_row(taskid)
            if row['status'] != 'running':
                raise ValueError('仅运行中任务可保存检查点')
            old = json.loads(row['checkpoint']) if row['checkpoint'] else {}
            if isinstance(old, dict) and old.get('remote_task_id'):
                if not isinstance(value, dict) or value.get('remote_task_id') != old['remote_task_id']:
                    raise ValueError('不得清除或替换远端任务 ID')
            self.db.execute('UPDATE flow_tasks SET checkpoint=?,updated_at=? WHERE id=?',
                            (self._json(value), now(), taskid))

    @staticmethod
    def _flow_error(stage, error):
        if isinstance(error, TimeoutError):
            category = 'timeout'
        elif isinstance(error, ConnectionError):
            category = 'connection'
        elif isinstance(error, (ValueError, TypeError)) or (
                isinstance(error, str) and error == '处理器结果不符合契约'):
            category = 'result_contract'
        elif isinstance(error, OSError):
            category = 'io'
        else:
            # 只解析客户端固定文案中的三位状态码，不持久化任意第三方异常正文。
            match = re.fullmatch(r'(?:SKU HTTP (?:请求失败|状态异常)，状态码 |模型服务 HTTP 状态异常：)([1-5][0-9]{2})', str(error))
            if match:
                category = 'http_' + match.group(1)
            elif str(error) in ('SKU 连接或请求失败（敏感请求信息已隐藏）', '模型服务连接失败'):
                category = 'connection'
            else:
                category = 'handler'
        return stage + ':' + category

    @staticmethod
    def _flow_data(stage, result):
        data = result.get('data')
        data = data if isinstance(data, dict) else result
        if stage == 'title':
            dimensions = data.get('dimensions') or {}
            return {'dimensions': {name: {'value': (dimensions.get(name) or {}).get('value')}
                                   for name in ('cross_border', 'plus_size')},
                    'combination': data.get('combination')}
        if stage == 'spec':
            sizes = data.get('unsupported_sizes') or []
            return {'unsupported_sizes': [
                {key: str(item[key])[:120] for key in ('label', 'reason_code') if key in item}
                for item in sizes[:10] if isinstance(item, dict)],
                'unsupported_sizes_count': len(sizes),
                'rule_version': data.get('rule_version'),
                'color_size_consistency': {
                    'rule_version': (data.get('color_size_consistency') or {}).get('rule_version'),
                    'status': (data.get('color_size_consistency') or {}).get('status'),
                    'reason_codes': (data.get('color_size_consistency') or {}).get('reason_codes', []),
                    'colors': [{key: item[key] for key in
                                ('color_option_id', 'color_dimension_id', 'color_label', 'normalized_sizes')}
                               for item in (data.get('color_size_consistency') or {}).get('colors', [])],
                    'differences': (data.get('color_size_consistency') or {}).get('differences', []),
                },
                'variant_filter': {
                    'rule_version': (data.get('variant_filter') or {}).get('rule_version'),
                    'original_sales_sku_count': (data.get('variant_filter') or {}).get('original_sales_sku_count'),
                    'retained_sku_count': len((data.get('variant_filter') or {}).get('retained_sku_ids', [])),
                    'excluded_sku_count': len((data.get('variant_filter') or {}).get('excluded_skus', [])),
                    'uncertain_sku_count': len((data.get('variant_filter') or {}).get('uncertain_sku_ids', [])),
                    'basis': (data.get('variant_filter') or {}).get('basis'),
                }}
        if stage == 'category':
            return {'category': data.get('category')}
        return {}

    def flow_finish(self, task, result=None, error=None):
        """以阶段 decision 为准；兼容旧 outcome，完整结果与小型摘要分开保存。"""
        taskid = task['id'] if isinstance(task, dict) else task
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row = self._flow_row(taskid)
            if row['status'] == 'succeeded' or row['status'] == 'stale':
                return False
            if row['status'] != 'running':
                raise ValueError('仅运行中任务可完成')
            current = row['generation'] == row['current_generation']
            decision, reason, reason_codes, data = 'review', '', [], {}
            if error is None:
                if isinstance(result, dict):
                    if 'decision' in result:
                        decision = result['decision']
                    elif 'outcome' in result:
                        outcomes = {'passed': 'pass', 'review': 'review', 'excluded': 'exclude'}
                        if result['outcome'] not in outcomes:
                            raise ValueError('outcome 必须是 passed/review/excluded')
                        decision = outcomes[result['outcome']]
                    elif row['stage'] == 'sku':
                        wrapper = result.get('result')
                        if isinstance(wrapper, dict) and wrapper.get('status') in ('success', 'partial_success'):
                            decision = 'pass'
                    reason = result.get('reason', '')
                    reason_codes = result.get('reason_codes', [])
                    if not isinstance(reason, str) or not isinstance(reason_codes, list) or any(
                            not isinstance(code, str) for code in reason_codes):
                        raise ValueError('reason/reason_codes 格式无效')
                    data = self._flow_data(row['stage'], result)
                if decision not in ('pass', 'review', 'exclude'):
                    raise ValueError('decision 必须是 pass/review/exclude')
                if row['stage'] == 'category' and decision == 'pass':
                    if data.get('category') not in ('长裤', '短裤', 'long_pants', 'shorts'):
                        decision = 'review'
                        reason = '类别不明确，需复核'
                        reason_codes = [*reason_codes, 'category_not_supported']
            safe_error = None if error is None else self._flow_error(row['stage'], error)
            if error is not None:
                decision, reason, reason_codes = 'failed', safe_error, [safe_error]
            outcome = {'pass': 'passed', 'exclude': 'excluded'}.get(decision, decision)
            self.db.execute('UPDATE flow_tasks SET status=?,result=?,error=?,updated_at=? WHERE id=?',
                            ('failed' if error is not None else 'succeeded',
                             self._json(result) if error is None else None, safe_error, now(), taskid))
            run = {'id': row['run_id'], 'product_key': row['product_key'], 'generation': row['generation']}
            self._flow_event(run, 'failed' if error is not None else 'succeeded', taskid,
                             {'outcome': outcome, 'decision': decision, 'reason': reason,
                              'reason_codes': reason_codes, 'ignored': not current,
                              'result_ref': taskid if error is None else None, 'error': safe_error})
            if not current:
                return True
            product = self.db.execute('SELECT summary_json FROM flow_products WHERE id=?', (row['product_key'],)).fetchone()
            summary = json.loads(product['summary_json'])
            stage_summary = {'task_id': taskid, 'outcome': outcome, 'decision': decision,
                             'reason': reason[:500], 'reason_codes': reason_codes, 'data': data}
            summary[row['stage']] = stage_summary
            if row['stage'] == 'sku' and error is None:
                summary['completeness'] = result.get('result', {}).get('meta', {}).get('completeness', 'unknown')
            summary.update(stage=row['stage'], error=safe_error,
                           reason=reason[:500], reason_codes=reason_codes)
            if row['stage'] == 'sku' and error is None:
                summary['sku_task_ref'] = taskid
            if error is not None:
                summary['state'] = 'failed'
            elif outcome in ('review', 'excluded'):
                summary['state'] = outcome
            elif row['stage'] == 'category':
                summary['state'] = 'candidate'
            else:
                stages = ('sku', 'spec', 'title', 'category')
                following = stages[stages.index(row['stage']) + 1]
                self.db.execute('INSERT INTO flow_tasks(id,run_id,stage,updated_at) VALUES(?,?,?,?)',
                                (uuid.uuid4().hex, row['run_id'], following, now()))
                summary.update(state='in_progress', stage=following)
            self.db.execute('UPDATE flow_products SET summary_json=?,updated_at=? WHERE id=? AND generation=?',
                            (self._json(summary), now(), row['product_key'], row['generation']))
            self._flow_outbox(run, 'product')
            return True

    def flow_recover(self, batch_id=None):
        """调用方须确保旧执行器已退出；保留远端检查点，不自动重试失败任务。"""
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            sql = "SELECT t.id FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id WHERE t.status='running'"
            args = []
            if batch_id is not None:
                sql += ' AND r.batch_id=?'
                args.append(batch_id)
            rows = self.db.execute(sql, args).fetchall()
            for item in rows:
                row = self._flow_row(item['id'])
                status = 'pending' if row['generation'] == row['current_generation'] else 'stale'
                self.db.execute('UPDATE flow_tasks SET status=?,error=?,updated_at=? WHERE id=?',
                                (status, '上次执行中断，保留检查点', now(), row['id']))
                self._flow_event({'id': row['run_id'], 'product_key': row['product_key'], 'generation': row['generation']},
                                 'interrupted', row['id'], {'status': status})
            return len(rows)

    def flow_retry(self, stage=None, batch_id=None):
        if stage is not None and stage not in ('sku', 'spec', 'title', 'category'):
            raise ValueError('未知流水线阶段')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            rows = self.db.execute("SELECT id FROM flow_tasks WHERE status='failed'").fetchall()
            count = 0
            for item in rows:
                row = self._flow_row(item['id'])
                if (row['generation'] != row['current_generation'] or
                        (stage is not None and row['stage'] != stage) or
                        (batch_id is not None and row['batch_id'] != batch_id)):
                    continue
                checkpoint = json.loads(row['checkpoint']) if row['checkpoint'] else {}
                if isinstance(checkpoint, dict) and (checkpoint.get('remote_terminal') is True or
                        checkpoint.get('remote_status') in ('failed', 'cancelled')):
                    continue
                self.db.execute("UPDATE flow_tasks SET status='pending',error=NULL,updated_at=? WHERE id=?",
                                (now(), row['id']))
                run = {'id': row['run_id'], 'product_key': row['product_key'], 'generation': row['generation']}
                self._flow_event(run, 'retry_requested', row['id'])
                product = self.db.execute('SELECT summary_json FROM flow_products WHERE id=?', (row['product_key'],)).fetchone()
                summary = json.loads(product['summary_json'])
                summary.update(state='in_progress', stage=row['stage'], error=None, reason='', reason_codes=[])
                summary[row['stage']] = {'task_id': row['id'], 'outcome': 'pending',
                                         'decision': 'pending', 'reason': '', 'reason_codes': [], 'data': {}}
                self.db.execute('UPDATE flow_products SET summary_json=?,updated_at=? WHERE id=?',
                                (self._json(summary), now(), row['product_key']))
                self._flow_outbox(run, 'product')
                count += 1
            return count

    def product_size_evidence(self, product):
        """只读当前代次成功任务；原始采集与成功结果均不回写。"""
        summary = product.get('summary') or {}
        evidence = {'status': 'missing', 'reason_codes': [], 'colors': [],
                    'scope': '仅限本次采集可验证SKU关联；原文、未过滤、未换码，不代表全量库存'}
        task_id = summary.get('sku_task_ref')
        row = self.db.execute(
            "SELECT t.*,r.product_key,r.generation FROM flow_tasks t "
            "JOIN flow_runs r ON r.id=t.run_id WHERE t.id=?", (task_id,)).fetchone()
        if (not row or row['stage'] != 'sku' or row['status'] != 'succeeded'
                or row['product_key'] != product.get('id')
                or row['generation'] != product.get('generation')):
            evidence['reason_codes'] = ['missing_current_sku_evidence']
            return evidence
        wrapper = (json.loads(row['result']) or {}).get('result') or {}
        evidence.update(sku_task_ref=task_id, run_id=row['run_id'],
                        completeness=(wrapper.get('meta') or {}).get('completeness', 'unknown'))
        raw = wrapper.get('data')
        if wrapper.get('status') not in ('success', 'partial_success') or not isinstance(raw, dict):
            evidence['reason_codes'] = ['invalid_sku_evidence']
            return evidence
        from .rules import build_lookup
        lookup = build_lookup(raw)
        colors = [d for d in lookup['dimensions'] if d['role'] == 'color']
        sizes = [d for d in lookup['dimensions'] if d['role'] == 'size']
        problems = list(lookup['problems'])
        if len(colors) != 1 or len(sizes) != 1:
            problems.append('ambiguous_color_size_dimensions')
        if problems:
            evidence.update(status='unverifiable', reason_codes=problems)
            return evidence
        groups = {}
        for sku in lookup['sales_skus']:
            options = [lookup['options'][oid] for oid in sku['option_ids']]
            color = next(o for o in options if o['dimension_id'] == colors[0]['dimension_id'])
            size = next(o for o in options if o['dimension_id'] == sizes[0]['dimension_id'])
            group = groups.setdefault(color['option_id'], {
                'color_dimension_id': color['dimension_id'], 'color_option_id': color['option_id'],
                'color_label': color['label'], 'sizes': []})
            group['sizes'].append({'size_dimension_id': size['dimension_id'],
                                   'size_option_id': size['option_id'], 'raw': size['label'],
                                   'sku_id': sku['sku_id']})
        evidence.update(status='verified', colors=list(groups.values()))
        spec_ref = (summary.get('spec') or {}).get('task_id')
        spec = self.db.execute(
            "SELECT result FROM flow_tasks WHERE id=? AND run_id=? AND stage='spec' "
            "AND status='succeeded'", (spec_ref, row['run_id'])).fetchone()
        if spec:
            data = (json.loads(spec['result']) or {}).get('data') or {}
            ids = (data.get('variant_filter') or {}).get('retained_sku_ids')
            known = {sku['sku_id'] for sku in lookup['sales_skus']}
            if (isinstance(ids, list) and all(isinstance(sid, (str, int))
                    and not isinstance(sid, bool) and sid in known for sid in ids)
                    and len(set(ids)) == len(ids)):
                evidence['spec_task_ref'] = spec_ref
                evidence['retained_colors'] = [dict(group, sizes=[
                    dict(size) for size in group['sizes'] if size['sku_id'] in ids])
                    for group in groups.values() if any(s['sku_id'] in ids for s in group['sizes'])]
        return evidence

    def queue_size_backfill(self, batch_id, apply=False):
        """限定当前批次，只补同步队列；默认预演，不重评、不改原快照。"""
        if not isinstance(batch_id, str) or not batch_id.strip() or type(apply) is not bool:
            raise ValueError('必须显式指定批次及布尔apply')
        counts = {'products': 0, 'verified': 0, 'missing': 0, 'queued': 0, 'apply': apply}
        with self.db:
            self.db.execute('BEGIN IMMEDIATE' if apply else 'BEGIN')
            for product in self.flow_products(batch_id):
                counts['products'] += 1
                evidence = self.product_size_evidence(product)
                if evidence['status'] != 'verified':
                    counts['missing'] += 1
                    continue
                counts['verified'] += 1
                if apply and product['sync_status'] != 'pending':
                    run = self.db.execute('SELECT * FROM flow_runs WHERE product_key=? AND generation=?',
                                          (product['id'], product['generation'])).fetchone()
                    self._flow_outbox(dict(run), 'product')
                    counts['queued'] += 1
        return counts

    def flow_products(self, batch_id=None):
        sql = 'SELECT p.* FROM flow_products p'
        args = []
        if batch_id is not None:
            sql += (' WHERE EXISTS (SELECT 1 FROM flow_runs r WHERE r.product_key=p.id '
                    'AND r.generation=p.generation AND r.batch_id=?)')
            args.append(batch_id)
        products = []
        for row in self.db.execute(sql + ' ORDER BY p.rowid', args):
            product = dict(row)
            product['key'] = product['source_platform'] + ':' + product['product_id']
            for field in ('source', 'summary', 'manual'):
                product[field] = json.loads(product.pop(field + '_json'))
            product['sync_status'] = 'pending' if self.db.execute(
                "SELECT 1 FROM flow_outbox WHERE product_key=? AND generation=? AND kind='product' AND status='pending' LIMIT 1",
                (product['id'], product['generation'])).fetchone() else 'synced'
            product['size_evidence'] = self.product_size_evidence(product)
            products.append(product)
        return products

    def flow_status(self, batch_id=None):
        sql = ('SELECT r.batch_id,t.stage,t.status,COUNT(*) AS count FROM flow_tasks t '
               'JOIN flow_runs r ON r.id=t.run_id')
        args = []
        if batch_id is not None:
            sql += ' WHERE r.batch_id=?'
            args.append(batch_id)
        tasks = [dict(row) for row in self.db.execute(sql + ' GROUP BY r.batch_id,t.stage,t.status', args)]
        states = {}
        for product in self.flow_products(batch_id):
            state = product['summary']['state']
            states[state] = states.get(state, 0) + 1
        return {'tasks': tasks, 'products': states, 'pending': self.flow_pending(batch_id)}

    def flow_pending(self, batch_id=None):
        sql = ("SELECT COUNT(*) FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id "
               "JOIN flow_products p ON p.id=r.product_key WHERE t.status IN ('pending','running') "
               'AND r.generation=p.generation')
        args = []
        if batch_id is not None:
            sql += ' AND r.batch_id=?'
            args.append(batch_id)
        return self.db.execute(sql, args).fetchone()[0]

    def outbox_items(self, batch_id=None, kind=None, limit=100):
        """只读待同步项；产品为当前摘要，事件为不可变历史引用，无隐式远端操作。"""
        if kind not in (None, 'product', 'event') or not isinstance(limit, int) or limit < 1:
            raise ValueError('无效 outbox 参数')
        sql = ("SELECT o.* FROM flow_outbox o JOIN flow_runs r ON r.id=o.run_id "
               "JOIN flow_products p ON p.id=o.product_key WHERE o.status='pending' "
               "AND (o.kind='event' OR o.generation=p.generation)")
        args = []
        if batch_id is not None:
            sql += ' AND r.batch_id=?'
            args.append(batch_id)
        if kind is not None:
            sql += ' AND o.kind=?'
            args.append(kind)
        rows = self.db.execute(sql + ' ORDER BY o.rowid LIMIT ?', [*args, limit]).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            run = self.db.execute('SELECT batch_id,source_json FROM flow_runs WHERE id=?', (row['run_id'],)).fetchone()
            source = json.loads(run['source_json'])
            item.update(batch_id=run['batch_id'], product_id=source['product_id'],
                        key=source['source_platform'] + ':' + source['product_id'])
            route = self.db.execute('SELECT remote_record_id FROM flow_routes WHERE product_key=?', (row['product_key'],)).fetchone()
            item['remote_record_id'] = route['remote_record_id'] if route else None
            if row['kind'] == 'event':
                event = dict(self.db.execute('SELECT * FROM flow_events WHERE id=?', (row['event_id'],)).fetchone())
                event['data'] = json.loads(event.pop('data_json'))
                # 展示字段只读创建时的快照，不能从可重试任务重建失败历史。
                for field in ('batch_id', 'product_key', 'product_id', 'stage', 'attempt', 'attempts',
                              'generation', 'status', 'decision', 'reason', 'reason_codes',
                              'error', 'refs', 'evidence', 'result_ref'):
                    if field in event['data']:
                        event[field] = event['data'][field]
                item['event'] = event
            else:
                product = self.db.execute('SELECT source_json,summary_json FROM flow_products WHERE id=?', (row['product_key'],)).fetchone()
                item['source'] = json.loads(product['source_json'])
                item['summary'] = json.loads(product['summary_json'])
            items.append(item)
        return items

    def sync_snapshot(self, batch_id=None, limit=100):
        """冻结有界商品和事件及精确 ack ID；读事务在任何远端调用前结束。"""
        if type(limit) is not int or limit < 1:
            raise ValueError('同步批次必须是正整数')
        scope = "o.status='pending'"
        args = []
        if batch_id is not None:
            scope += ' AND r.batch_id=?'
            args.append(batch_id)
        with self.db:
            self.db.execute('BEGIN')
            grouped = (
                'SELECT p.*,MIN(o.rowid) AS oldest,MIN(o.created_at) AS queued_at '
                'FROM flow_outbox o JOIN flow_runs r ON r.id=o.run_id '
                'JOIN flow_products p ON p.id=o.product_key WHERE ' + scope +
                " AND o.kind='product' GROUP BY p.id ")
            # 每批保留一个最老商品槽位，其他槽位优先终态；处理中积压不能挡住结果。
            oldest = self.db.execute(grouped + ' ORDER BY oldest LIMIT 1', args).fetchone()
            rows = []
            if oldest:
                rows = self.db.execute(
                    grouped + " ORDER BY (p.id=?) DESC,"
                    "(json_extract(p.summary_json,'$.state')='in_progress'),oldest LIMIT ?",
                    [*args, oldest['id'], limit]).fetchall()
            products = []
            for row in rows:
                product = dict(row)
                product['key'] = product['source_platform'] + ':' + product['product_id']
                for field in ('source', 'summary', 'manual'):
                    product[field] = json.loads(product.pop(field + '_json'))
                product['outbox_ids'] = [item[0] for item in self.db.execute(
                    'SELECT o.id FROM flow_outbox o JOIN flow_runs r ON r.id=o.run_id '
                    'WHERE ' + scope + " AND o.kind='product' AND o.product_key=?",
                    [*args, product['id']])]
                route = self.db.execute('SELECT remote_record_id FROM flow_routes WHERE product_key=?',
                                        (product['id'],)).fetchone()
                product['remote_record_id'] = route[0] if route else None
                product['size_evidence'] = self.product_size_evidence(product)
                products.append(product)
            events = self.outbox_items(batch_id, 'event', limit)
        return {'products': products, 'events': events}

    def _route_schema(self):
        # 完整路由与旧 flow_routes 并存，旧表保留供原调用方使用。
        self.db.execute('''CREATE TABLE IF NOT EXISTS flow_remote_routes (
            kind TEXT NOT NULL CHECK(kind IN ('product','event')),
            route_key TEXT NOT NULL, base_token TEXT NOT NULL,
            table_id TEXT NOT NULL, record_id TEXT NOT NULL,
            updated_at TEXT NOT NULL, PRIMARY KEY(kind,route_key),
            UNIQUE(kind,base_token,table_id,record_id)
        )''')

    def table_creation_pending(self, base, name):
        return self.db.execute('SELECT 1 FROM flow_table_creations WHERE base_token=? AND table_name=?',
                               (base, name)).fetchone() is not None

    def start_table_creation(self, base, name):
        with self.db:
            self.db.execute('INSERT INTO flow_table_creations VALUES(?,?,?)', (base, name, now()))

    def remote_tables(self, kind, base):
        return [row[0] for row in self.db.execute(
            'SELECT DISTINCT table_id FROM flow_remote_routes WHERE kind=? AND base_token=?', (kind, base))]

    def migrate_remote_routes(self, base, table):
        if not base or not table:
            return
        rows = self.db.execute(
            'SELECT p.source_platform,p.product_id,r.remote_record_id FROM flow_routes r '
            'JOIN flow_products p ON p.id=r.product_key').fetchall()
        for row in rows:
            key = row['source_platform'] + ':' + row['product_id']
            old = self.remote_route('product', key)
            if old:
                if old['record_id'] != row['remote_record_id']:
                    raise ValueError('旧路由与完整路由冲突，拒绝迁移')
                continue
            self.save_remote_route('product', key, {'base_token': base, 'table_id': table,
                                                    'record_id': row['remote_record_id']})

    def remote_route(self, kind, key):
        self._route_schema()
        row = self.db.execute(
            'SELECT base_token,table_id,record_id FROM flow_remote_routes '
            'WHERE kind=? AND route_key=?', (kind, key)).fetchone()
        return dict(row) if row else None

    def save_remote_route(self, kind, key, route):
        if kind not in ('product', 'event') or not isinstance(key, str) or not key:
            raise ValueError('无效路由键')
        if not isinstance(route, dict) or any(
                not isinstance(route.get(name), str) or not route[name]
                for name in ('base_token', 'table_id', 'record_id')):
            raise ValueError('路由必须包含 base_token/table_id/record_id')
        self._route_schema()
        with self.db:
            old = self.remote_route(kind, key)
            if old:
                if old != route:
                    raise ValueError('已有完整远端路由不可隐式替换')
                return
            self.db.execute(
                'INSERT INTO flow_remote_routes VALUES(?,?,?,?,?,?)',
                (kind, key, route['base_token'], route['table_id'], route['record_id'], now()))

    def mark_synced(self, outbox_id, remote_record_id=None):
        """逐 ID 确认成功；只确认本次读取项，不吞掉随后产生的更新。"""
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row = self.db.execute('SELECT * FROM flow_outbox WHERE id=?', (outbox_id,)).fetchone()
            if row is None:
                raise ValueError('outbox 项不存在')
            if remote_record_id is not None:
                if row['kind'] != 'product' or not isinstance(remote_record_id, str) or not remote_record_id:
                    raise ValueError('仅产品同步可登记非空远端记录 ID')
                route = self.db.execute('SELECT remote_record_id FROM flow_routes WHERE product_key=?', (row['product_key'],)).fetchone()
                if route and route['remote_record_id'] != remote_record_id:
                    raise ValueError('已有远端路由不可隐式替换')
                self.db.execute('INSERT OR IGNORE INTO flow_routes VALUES(?,?,?)',
                                (row['product_key'], remote_record_id, now()))
            return self.db.execute("UPDATE flow_outbox SET status='synced',synced_at=? WHERE id=? AND status='pending'",
                                   (now(), outbox_id)).rowcount == 1

    def enqueue(self, records, stages):
        if not isinstance(records, list) or not records:
            raise ValueError('输入必须是非空 JSON 记录列表')
        if not all(isinstance(record, dict) for record in records):
            raise ValueError('每条 JSON 记录必须是对象')
        batch_id = uuid.uuid4().hex
        with self.db:
            self.db.execute('INSERT INTO batches VALUES (?, ?)', (batch_id, now()))
            for record in records:
                payload = json.dumps(record, ensure_ascii=False)
                for stage in dict.fromkeys(stages):
                    self.db.execute(
                        'INSERT INTO tasks(id,batch_id,stage,payload,updated_at) VALUES(?,?,?,?,?)',
                        (uuid.uuid4().hex, batch_id, stage, payload, now()),
                    )
        return batch_id

    def recover(self):
        with self.db:
            count = self.db.execute(
                "UPDATE tasks SET status='pending', error=?, updated_at=? WHERE status='running'",
                ('上次执行中断，已恢复待处理；保留提交检查点', now()),
            ).rowcount
            self.db.execute(
                "UPDATE backup_receipts SET status='failed', error=?, updated_at=? WHERE status='running'",
                ('导入过程被中断，远程结果未知；禁止自动重建，请人工核对', now()),
            )
        return count

    def claim(self, stage, batch_id=None):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            sql = "SELECT * FROM tasks WHERE stage=? AND status='pending'"
            args = [stage]
            if batch_id:
                sql += ' AND batch_id=?'
                args.append(batch_id)
            row = self.db.execute(sql + ' ORDER BY rowid LIMIT 1', args).fetchone()
            if row is None:
                return None
            self.db.execute(
                "UPDATE tasks SET status='running', attempts=attempts+1, updated_at=? WHERE id=?",
                (now(), row['id']),
            )
        task = dict(row)
        task['payload'] = json.loads(task['payload'])
        task['checkpoint'] = json.loads(task['checkpoint']) if task['checkpoint'] else None
        return task

    def checkpoint(self, task_id, value):
        if self.db.execute('SELECT 1 FROM flow_tasks WHERE id=?', (task_id,)).fetchone():
            return self.flow_checkpoint(task_id, value)
        with self.db:
            self.db.execute('UPDATE tasks SET checkpoint=?, updated_at=? WHERE id=?',
                            (json.dumps(value, ensure_ascii=False), now(), task_id))

    def finish(self, task_id, result=None, error=None):
        with self.db:
            self.db.execute(
                'UPDATE tasks SET status=?, result=?, error=?, updated_at=? WHERE id=?',
                ('failed' if error is not None else 'succeeded',
                 json.dumps(result, ensure_ascii=False) if result is not None else None,
                 error, now(), task_id),
            )

    def retry_failed(self, stage, batch_id=None):
        sql = "UPDATE tasks SET status='pending', error=NULL, updated_at=? WHERE status='failed' AND stage=?"
        args = [now(), stage]
        if batch_id:
            sql += ' AND batch_id=?'
            args.append(batch_id)
        with self.db:
            return self.db.execute(sql, args).rowcount

    def status(self, batch_id=None):
        sql = 'SELECT batch_id,stage,status,COUNT(*) AS count FROM tasks'
        args = []
        if batch_id:
            sql += ' WHERE batch_id=?'
            args.append(batch_id)
        rows = self.db.execute(sql + ' GROUP BY batch_id,stage,status ORDER BY batch_id,stage,status', args)
        return {'tasks': [dict(row) for row in rows],
                'backup_receipts': [dict(row) for row in self.db.execute(
                    'SELECT source,name,status,receipt,error,updated_at FROM backup_receipts ORDER BY updated_at')]}

    def backup_receipt(self, source):
        row = self.db.execute('SELECT * FROM backup_receipts WHERE source=?', (source,)).fetchone()
        if row is None:
            return None
        saved = dict(row)
        saved['receipt'] = json.loads(saved['receipt']) if saved['receipt'] else None
        return saved

    def start_backup(self, source, name, receipt=None):
        try:
            with self.db:
                self.db.execute('INSERT INTO backup_receipts VALUES(?,?,?,?,?,?)',
                                (source, name, 'running', self._json(receipt) if receipt is not None else None,
                                 None, now()))
        except sqlite3.IntegrityError:
            raise ValueError('该源文件已有导入记录，禁止重复创建；请通过 status 查看 receipt 并人工核对') from None

    def finish_backup(self, source, receipt, error=None):
        with self.db:
            self.db.execute(
                'UPDATE backup_receipts SET status=?,receipt=?,error=?,updated_at=? WHERE source=?',
                (receipt['status'] if receipt.get('version') == 1 and receipt.get('kind') == 'bitable_import'
                 and receipt.get('status') in ('succeeded', 'failed', 'unknown')
                 else ('failed' if error else 'succeeded'), json.dumps(receipt, ensure_ascii=False),
                 error, now(), source),
            )
