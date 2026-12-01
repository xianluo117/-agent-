"""增量同步离线回归：所有远端读写均为内存替身。"""
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from selection_pipeline.config import Settings
from selection_pipeline.feishu import Feishu, FeishuError, PRODUCT_FIELDS, HISTORY_FIELDS
from selection_pipeline.storage import Storage, database_lock
from selection_pipeline.cli import parser, main


class MemoryFeishu(Feishu):
    def __init__(self, size=2):
        super().__init__(Settings(analysis_base_token='offline-test-base', analysis_table_id='products', history_table_id='events',
                                 feishu_sync_batch_size=size, feishu_product_capacity=1000,
                                 feishu_history_capacity=1000, analysis_shards='', history_shards=''))
        self.tables = {'products': {}, 'events': {}}
        self.fail_verify = False
        self.unknown = False
        self.hook = None
        self.names = {'products': '产品总库', 'events': '运行明细历史'}
        self.unknown_table = False
        self.hidden_tables = False
        self.table_creates = 0

    def _table_list(self):
        return [{'table_id': table, 'name': name} for table, name in self.names.items()
                if not self.hidden_tables or table in ('products', 'events')]

    def _schema_names(self, table, base):
        return [field['name'] for field in PRODUCT_FIELDS + HISTORY_FIELDS]

    def _remote_index(self, table, field, base_token=None):
        return {row[field]: rid for rid, row in self.tables[table].items()}

    def _create(self, table, records, base_token=None):
        ids = []
        for record in records:
            rid = 'rec' + str(len(self.tables[table]))
            self.tables[table][rid] = dict(record)
            ids.append(rid)
        if self.unknown:
            self.unknown = False
            raise FeishuError('写入结果未知')
        return ids

    def _json_run(self, args, value, flag='--json'):
        if '+table-create' in args:
            self.table_creates += 1
            table = 'shard' + str(self.table_creates)
            self.tables[table] = {}
            self.names[table] = args[args.index('--name') + 1]
            if self.unknown_table:
                raise FeishuError('离线模拟创建超时')
            return {'table_id': table}
        table = args[args.index('--table-id') + 1]
        for rid, fields in value['update_records'].items():
            self.tables[table][rid].update(fields)
        return {}

    def _verify_updates(self, table, expected):
        if self.hook:
            hook, self.hook = self.hook, None
            hook()
        if self.fail_verify:
            raise FeishuError('离线模拟读回失败')
        for rid, fields in expected.items():
            for key, value in fields.items():
                assert self.tables[table][rid][key] == value


class IncrementalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'state.sqlite3'
        self.store = Storage(self.path)
        self.remote = MemoryFeishu()

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def enqueue(self, *ids):
        return self.store.flow_enqueue([{'product_id': str(i)} for i in ids], [])

    def size_tasks(self):
        raw = {'specifications': [
            {'dimension_id': 'color', 'name': '颜色', 'role': 'color', 'options': [
                {'option_id': 'blue', 'value': '同名蓝色'}, {'option_id': 'warm', 'value': '同名蓝色'}]},
            {'dimension_id': 'size', 'name': '尺码', 'role': 'size', 'options': [
                {'option_id': 'xl', 'value': ' XXL （120-130斤） '},
                {'option_id': 'big', 'value': '3XL'}, {'option_id': 'unused', 'value': '无关联码'}]}],
            'skus': [{'sku_id': 's1', 'option_ids': ['blue', 'xl']},
                     {'sku_id': 's2', 'option_ids': ['warm', 'big']}],
            'size_summary': ['S', 'M', 'L']}
        batch = self.enqueue(1)
        sku = self.store.flow_claim('sku', batch)
        result = {'decision': 'pass', 'result': {'status': 'success', 'data': raw,
                                                'meta': {'completeness': 'unknown'}}}
        self.store.flow_finish(sku, result)
        spec = self.store.flow_claim('spec', batch)
        self.store.flow_finish(spec, {'decision': 'exclude', 'data': {
            'variant_filter': {'retained_sku_ids': ['s1']}}})
        return batch, sku, result

    def test_raw_size_evidence_joins_skus_without_normalizing_or_filtering(self):
        import json
        batch, sku, original = self.size_tasks()
        p = self.store.sync_snapshot(batch)['products'][0]
        fields = self.remote._product_fields(p)
        colors = json.loads(fields['原始尺码（按颜色）'])
        self.assertEqual([g['color_option_id'] for g in colors], ['blue', 'warm'])
        self.assertEqual([g['sizes'][0]['raw'] for g in colors], [' XXL （120-130斤） ', '3XL'])
        self.assertEqual([g['sizes'][0]['sku_id'] for g in colors], ['s1', 's2'])
        self.assertNotIn('无关联码', fields['原始尺码（按颜色）'])
        self.assertEqual(json.loads(fields['保留尺码（按颜色）']), [colors[0]])
        self.assertEqual(self.store.flow_task(sku['id'])['result'], original)
        self.assertEqual(self.store.flow_products(batch)[0]['size_evidence'], p['size_evidence'])

    def test_missing_size_evidence_preserves_existing_columns_and_generation(self):
        batch, sku, _ = self.size_tasks()
        self.remote.sync_pending(self.store, batch)
        row = next(iter(self.remote.tables['products'].values()))
        raw, retained = row['原始尺码（按颜色）'], row['保留尺码（按颜色）']
        self.enqueue(1)
        product = self.store.flow_products()[0]
        product['summary']['sku_task_ref'] = sku['id']
        self.assertEqual(self.store.product_size_evidence(product)['status'], 'missing')
        self.remote.sync_pending(self.store)
        self.assertEqual((row['原始尺码（按颜色）'], row['保留尺码（按颜色）']), (raw, retained))
        self.assertIn('missing_current_sku_evidence', row['尺码证据'])

    def test_broken_association_does_not_fall_back_to_api_summary(self):
        batch, sku, _ = self.size_tasks()
        p = self.store.flow_products(batch)[0]
        # 不修改不可变任务，用只读查询替身提供损坏旧证据。
        from selection_pipeline.rules import build_lookup
        with patch('selection_pipeline.rules.build_lookup', return_value={
                'dimensions': [], 'problems': ['broken_sku_references']}):
            evidence = self.store.product_size_evidence(p)
        self.assertEqual(evidence['status'], 'unverifiable')
        p['size_evidence'] = evidence
        self.assertNotIn('原始尺码（按颜色）', self.remote._product_fields(p))

    def test_size_backfill_dry_run_scoped_and_idempotent(self):
        batch, sku, original = self.size_tasks()
        self.remote.sync_pending(self.store, batch)
        self.enqueue(2)
        count = self.store.db.execute('SELECT COUNT(*) FROM flow_outbox').fetchone()[0]
        preview = self.store.queue_size_backfill(batch)
        self.assertEqual((preview['verified'], preview['queued']), (1, 0))
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM flow_outbox').fetchone()[0], count)
        self.assertEqual(self.store.queue_size_backfill(batch, apply=True)['queued'], 1)
        self.assertEqual(self.store.queue_size_backfill(batch, apply=True)['queued'], 0)
        self.assertEqual(self.store.flow_task(sku['id'])['result'], original)
        with self.assertRaises(ValueError):
            self.store.queue_size_backfill('')

    def test_size_schema_additive_and_unknown_result_not_repeated(self):
        from selection_pipeline.feishu import SIZE_FIELDS
        remote = Feishu(self.remote.settings)
        old = [f for f in PRODUCT_FIELDS if f not in SIZE_FIELDS]
        response = lambda fields: {'fields': fields}
        with patch.object(remote, 'run', side_effect=[response(old), response(PRODUCT_FIELDS)]), \
                patch.object(remote, '_json_run', return_value={}) as create:
            self.assertIn('尺码证据', remote._schema_names('products', 'offline-test-base'))
            self.assertEqual(create.call_args.args[1], SIZE_FIELDS)
        remote = Feishu(self.remote.settings)
        with patch.object(remote, 'run', return_value=response(old)), \
                patch.object(remote, '_json_run', side_effect=FeishuError('结果未知')) as create:
            for _ in range(2):
                with self.assertRaises(FeishuError):
                    remote._schema_names('products', 'offline-test-base')
            self.assertEqual(create.call_count, 1)

    def test_bounded_merge_and_concurrent_ack(self):
        batch = self.enqueue(1, 2, 3)
        task = self.store.flow_claim('sku', batch)
        self.store.flow_finish(task, {'decision': 'exclude'})
        before = self.store.sync_snapshot(limit=2)
        selected = {p['id']: p['outbox_ids'] for p in before['products']}
        self.assertGreater(len(next(iter(selected.values()))), 1)
        other = Storage(self.path)
        try:
            self.remote.hook = lambda: other.flow_enqueue([{'product_id': '1'}], [])
            result = self.remote.sync_pending(self.store)
        finally:
            other.close()
        self.assertEqual(result['products'], 2)
        pending = self.store.sync_snapshot(limit=10)['products']
        self.assertIn('1688:1', {p['key'] for p in pending})
        for ids in selected.values():
            for oid in ids:
                self.assertEqual(self.store.db.execute('SELECT status FROM flow_outbox WHERE id=?',
                                                      (oid,)).fetchone()[0], 'synced')

    def test_terminal_priority_and_oldest_fairness(self):
        batch = self.enqueue(*range(1, 31))
        for _ in range(30):
            task = self.store.flow_claim('sku', batch)
            if task['payload']['product_id'] == '30':
                self.store.flow_finish(task, {'decision': 'exclude'})
        keys = [p['key'] for p in self.store.sync_snapshot(limit=2)['products']]
        self.assertEqual(keys, ['1688:1', '1688:30'])
        self.remote.sync_pending(self.store)
        self.assertEqual(self.store.sync_snapshot(limit=2)['products'][0]['key'], '1688:2')
        self.assertTrue(self.remote.tables['events'])

    def test_failure_keeps_queue_and_unknown_create_deduplicates(self):
        self.enqueue(1)
        self.remote.unknown = True
        with self.assertRaises(FeishuError):
            self.remote.sync_pending(self.store)
        self.assertEqual(len(self.store.sync_snapshot()['products']), 1)
        self.remote.fail_verify = True
        with self.assertRaises(FeishuError):
            self.remote.sync_pending(self.store)
        self.assertEqual(len(self.store.sync_snapshot()['products']), 1)
        self.remote.fail_verify = False
        self.remote.sync_pending(self.store)
        self.assertEqual(len(self.remote.tables['products']), 1)
        self.assertFalse(self.store.sync_snapshot()['products'])

    def test_event_readback_failure_and_unknown_dedupe(self):
        self.enqueue(1)
        events = [i['event'] for i in self.store.sync_snapshot()['events']]
        self.remote.unknown = True
        with self.assertRaises(FeishuError):
            self.remote.sync_history(events)
        self.remote.fail_verify = True
        with self.assertRaises(FeishuError):
            self.remote.sync_history(events)
        self.remote.fail_verify = False
        self.remote.sync_history(events)
        self.assertEqual(len(self.remote.tables['events']), 1)
        self.assertEqual(len(self.store.sync_snapshot()['events']), 1)

    def test_manual_fields_unchanged_on_update(self):
        self.enqueue(1)
        self.remote.sync_pending(self.store)
        row = next(iter(self.remote.tables['products'].values()))
        row.update(人工决定='保留', 人工备注='人工内容', 侵权检查='人工检查')
        self.enqueue(1)
        self.remote.sync_pending(self.store)
        self.assertEqual((row['人工决定'], row['人工备注'], row['侵权检查']),
                         ('保留', '人工内容', '人工检查'))

    def test_watch_full_and_tail_timer(self):
        self.enqueue(1)
        stop = threading.Event()
        current = datetime.now(timezone.utc)
        class Timer:
            ticks = 0
            def is_set(inner):
                return stop.is_set()
            def wait(inner, seconds):
                inner.ticks += 1
                if inner.ticks > 1:
                    stop.set()
        timer = Timer()
        times = iter([current, current, current + timedelta(seconds=61),
                      current + timedelta(seconds=61)])
        result = self.remote.sync_pending(self.store, watch=True, stop_event=timer,
                                          clock=lambda: next(times))
        self.assertEqual(result['products'], 1)
        self.assertEqual(result['events'], 1)
        self.enqueue(2, 3)
        stop.clear()
        self.remote.hook = stop.set
        result = self.remote.sync_pending(self.store, watch=True, stop_event=stop)
        self.assertEqual(result['products'], 2)

    def test_wal_and_independent_lock(self):
        self.assertEqual(self.store.db.execute('PRAGMA journal_mode').fetchone()[0], 'wal')
        with database_lock(self.path):
            with database_lock(str(self.path) + '.sync'):
                with self.assertRaises(RuntimeError):
                    with database_lock(str(self.path) + '.sync'):
                        pass

    def test_cli_watch_uses_sync_lock_without_analysis(self):
        self.assertTrue(parser().parse_args(['flow-sync', '--watch']).watch)
        with database_lock(self.path), patch('selection_pipeline.cli.load_env'), \
                patch('selection_pipeline.cli.Feishu') as remote, \
                patch('selection_pipeline.cli.execute_flow', side_effect=AssertionError('禁止分析')):
            remote.return_value.sync_pending.return_value = {'products': 0}
            self.assertEqual(main(['--db', str(self.path), 'flow-sync', '--watch']), 0)
            self.assertTrue(remote.return_value.sync_pending.call_args.kwargs['watch'])

    def test_real_readback_rejects_mismatch(self):
        import json
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        def reply(args):
            path = remote.cwd / args[args.index('--output') + 1]
            path.write_text(json.dumps({'record_id': 'rec1', 'fields': {'产品键': 'wrong'}}) + '\n',
                            encoding='utf-8')
            return {'records_count': 1}
        with patch.object(remote, 'run', side_effect=reply) as read, \
                patch('selection_pipeline.feishu.threading.Event') as timer:
            with self.assertRaises(FeishuError):
                remote._verify_updates('products', {'rec1': {'产品键': 'expected'}})
            self.assertEqual(read.call_count, 3)
            self.assertEqual([c.args[0] for c in timer.return_value.wait.call_args_list], [1, 2])
            remote._verify_updates('products', {'rec1': {'产品键': 'wrong'}})

    def test_readback_async_visibility_and_field_union(self):
        import json
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        expected = {'rec1': {'产品键': 'a'}, 'rec2': {'说明': '首行\n次行'}}
        responses = [[], [{'record_id': rid, **fields} for rid, fields in expected.items()]]
        def reply(args):
            self.assertIn('产品键', args)
            self.assertIn('说明', args)
            rows = responses.pop(0)
            (remote.cwd / args[args.index('--output') + 1]).write_text(
                ''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8-sig')
            return {'records_count': len(rows)}
        with patch.object(remote, 'run', side_effect=reply) as read, \
                patch('selection_pipeline.feishu.threading.Event'), \
                patch.object(remote, '_json_run', side_effect=AssertionError('禁止写入')):
            remote._verify_updates('products', expected)
            self.assertEqual(read.call_count, 2)
        self.assertEqual(len(list((remote.cwd / '.selection_pipeline/sync-receipts').rglob('*.ndjson'))), 2)

    def test_readback_rejects_invalid_schema_and_preserves_text(self):
        import json
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        cases = [
            ([{'record_id': 'rec1', '说明': '首行\\n次行'}], 1),
            ([{'record_id': 'rec1', '说明': '首行\r\n次行'}], 1),
            ([{'record_id': 'rec1', '说明': '首行 次行'}], 1),
            ([{'record_id': 'rec1', '说明': '首行\n次行'}] * 2, 2),
            ([{'record_id': 'rec1', '说明': '首行\n次行'}], 2),
            ([None], 1),
            ([{'说明': '首行\n次行'}], 1),
        ]
        for rows, count in cases:
            with self.subTest(rows=rows, count=count):
                def reply(args):
                    (remote.cwd / args[args.index('--output') + 1]).write_text(
                        ''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8')
                    return {'records_count': count}
                with patch.object(remote, 'run', side_effect=reply), \
                        patch('selection_pipeline.feishu.threading.Event'):
                    with self.assertRaises(FeishuError):
                        remote._verify_updates('products', {'rec1': {'说明': '首行\n次行'}})

    def test_readback_missing_empty_field_is_not_acknowledged(self):
        import json
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        def reply(args):
            (remote.cwd / args[args.index('--output') + 1]).write_text(
                json.dumps({'record_id': 'rec1'}) + '\n', encoding='utf-8')
            return {'records_count': 1}
        with patch.object(remote, 'run', side_effect=reply), \
                patch('selection_pipeline.feishu.threading.Event'):
            with self.assertRaises(FeishuError):
                remote._verify_updates('products', {'rec1': {'说明': ''}})

    def test_receipts_retained_unique_and_never_unlinked(self):
        import json
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        paths = []
        def reply(args):
            if '--output' not in args:
                return {}
            path = remote.cwd / args[args.index('--output') + 1]
            self.assertFalse(path.exists())
            paths.append(path)
            path.write_text(json.dumps({'record_id': 'r', '产品键': 'a'}) + '\n', encoding='utf-8')
            path.with_suffix('.manifest.json').write_text('{}', encoding='utf-8')
            return {'records_count': 1, 'page_count': 1, 'has_more': False}
        with patch.object(remote, 'run', side_effect=reply), \
                patch.object(Path, 'unlink', side_effect=AssertionError('同步禁止删除')):
            remote._json_run(['write'], {'local': '敏感信息'})
            remote.read_records('products', ['产品键'])
            remote._verify_updates('products', {'r': {'产品键': 'a'}})
        self.assertEqual(len(set(paths)), 2)
        self.assertTrue(all(path.exists() and path.with_suffix('.manifest.json').exists() for path in paths))
        other = Feishu(self.remote.settings)
        other.cwd = remote.cwd
        self.assertNotEqual(remote._artifact_dir(), other._artifact_dir())
        self.assertTrue(list(remote._artifact_dir().glob('*.json')))
        remote.settings.feishu_receipt_max_bytes = 1
        with patch.object(remote, 'run', side_effect=AssertionError('预算不足禁止调用')):
            with self.assertRaises(FeishuError):
                remote.read_records('products', ['产品键'])

    def test_receipt_budget_counts_all_formats_across_instances(self):
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        other = Feishu(self.remote.settings)
        other.cwd = remote.cwd
        with patch.object(remote, 'run', return_value={}):
            remote._json_run(['write'], {'local': '中文请求'})
        exported = other._receipt_path('.ndjson')
        exported.write_bytes(b'{}\n')
        manifest = exported.with_suffix('.manifest.json')
        manifest.write_bytes(b'{}')
        root = remote._artifact_dir().parent
        receipts = [*remote._artifact_dir().glob('feishu-*.json'), exported, manifest]
        used = sum(path.stat().st_size for path in receipts)
        self.assertNotEqual(remote._artifact_dir(), other._artifact_dir())
        self.assertEqual(remote._receipt_bytes(root), used)
        remote.settings.feishu_receipt_max_bytes = used
        remote._receipt_path('.json')
        with self.assertRaises(FeishuError) as error:
            remote._receipt_path('.json', 1)
        self.assertIn(f'回执已用={used} 字节', str(error.exception))
        self.assertIn(f'预算={used} 字节', str(error.exception))
        self.assertIn('预留=1 字节', str(error.exception))
        self.assertNotIn('offline-test-base', str(error.exception))

    def test_receipt_budget_excludes_and_retains_database_backups(self):
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        directory = remote._artifact_dir()
        backups = [directory / 'before-retry.sqlite3', directory / 'feishu-backup.sqlite3']
        for path in backups:
            path.write_bytes(b'backup' * 100)
        receipt = remote._receipt_path('.json')
        receipt.write_bytes(b'{}')
        remote.settings.feishu_receipt_max_bytes = 2
        with patch.object(Path, 'unlink', side_effect=AssertionError('禁止删除备份')), \
                patch.object(Path, 'rename', side_effect=AssertionError('禁止移动备份')):
            self.assertEqual(remote._receipt_bytes(directory.parent), 2)
            remote._receipt_path('.json')
        self.assertTrue(all(path.read_bytes() == b'backup' * 100 for path in backups))

    def test_receipt_budget_blocks_ndjson_reserve_before_remote_call(self):
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        receipt = remote._receipt_path('.json')
        receipt.write_bytes(b'{}')
        reserve = 16 * 1024 ** 2
        remote.settings.feishu_receipt_max_bytes = reserve + 1
        for operation in (
                lambda: remote.read_records('products', ['产品键']),
                lambda: remote._verify_updates('products', {'r': {'产品键': 'a'}})):
            with self.subTest(operation=operation), \
                    patch.object(remote, 'run', side_effect=AssertionError('预算不足禁止远端调用')):
                with self.assertRaises(FeishuError) as error:
                    operation()
                self.assertIn('回执已用=2 字节', str(error.exception))
                self.assertIn(f'预算={reserve + 1} 字节', str(error.exception))
                self.assertIn(f'预留={reserve} 字节', str(error.exception))
        self.assertEqual(list(remote._artifact_dir().iterdir()), [receipt])
        remote.settings.feishu_receipt_max_bytes = reserve + 2
        remote._receipt_path('.ndjson', reserve)

    def test_retry_cannot_read_retained_old_output(self):
        import json
        remote = Feishu(self.remote.settings)
        remote.cwd = Path(self.temp.name)
        paths = []
        def reply(args):
            path = remote.cwd / args[args.index('--output') + 1]
            paths.append(path)
            if len(paths) == 1:
                path.write_text(json.dumps({'record_id': 'r', '产品键': 'old'}) + '\n', encoding='utf-8')
            return {'records_count': 1}
        with patch.object(remote, 'run', side_effect=reply), \
                patch('selection_pipeline.feishu.threading.Event'):
            with self.assertRaises(FeishuError):
                remote._verify_updates('products', {'r': {'产品键': 'new'}})
        self.assertEqual(len(paths), 2)
        self.assertNotEqual(*paths)
        self.assertTrue(paths[0].exists())
        self.assertFalse(paths[1].exists())

    def test_drain_scopes_batch_finishes_products_then_history(self):
        batch = self.enqueue(1, 2, 3, 4, 5)
        self.enqueue(99)
        order = []
        product_sync = self.remote.sync_products
        event_sync = self.remote.sync_history
        def products(items, **kwargs):
            order.append('products')
            return product_sync(items, **kwargs)
        def events(items):
            order.append('events')
            return event_sync(items)
        with patch.object(self.remote, 'sync_products', side_effect=products), \
                patch.object(self.remote, 'sync_history', side_effect=events):
            result = self.remote.sync_pending(self.store, batch_id=batch, drain=True)
        self.assertEqual((result['products'], result['events']), (5, 5))
        self.assertEqual(order, ['products'] * 3 + ['events'] * 3)
        self.assertFalse(any(self.store.sync_snapshot(batch).values()))
        self.assertEqual(len(self.store.sync_snapshot()['products']), 1)
        self.assertTrue(parser().parse_args(['flow-sync', '--batch', batch, '--drain']).drain)
        for args in (['flow-sync', '--drain'], ['flow-sync', '--batch', batch, '--watch', '--drain']):
            with self.assertRaises(SystemExit):
                parser().parse_args(args)

    def test_capacity_shards_persist_and_update_original_table(self):
        self.enqueue(1, 2)
        self.remote.settings.feishu_product_capacity = 1
        self.remote.settings.feishu_history_capacity = 1
        self.remote.sync_pending(self.store)
        self.assertEqual(len(self.remote.tables['products']), 1)
        product_route = self.store.remote_route('product', '1688:2')
        self.assertNotEqual(product_route['table_id'], 'products')
        self.assertEqual(product_route['base_token'], 'offline-test-base')
        events = [item['event'] for item in self.store.outbox_items(kind='event')]
        self.assertFalse(events)
        self.store.close()
        self.store = Storage(self.path)
        restarted = MemoryFeishu()
        restarted.settings = self.remote.settings
        restarted.tables, restarted.names = self.remote.tables, self.remote.names
        restarted.table_creates = self.remote.table_creates
        self.enqueue(2)
        restarted.sync_pending(self.store)
        self.assertEqual(self.store.remote_route('product', '1688:2'), product_route)
        self.assertEqual(sum(len(rows) for table, rows in restarted.tables.items()
                             if table == 'products' or restarted.names[table].startswith('产品总库__')), 2)

    def test_unknown_table_creation_recovers_by_name(self):
        self.enqueue(1, 2)
        self.remote.settings.feishu_product_capacity = 1
        self.remote.unknown_table = True
        self.remote.sync_pending(self.store)
        self.assertEqual(self.remote.table_creates, 1)
        self.assertIsNotNone(self.store.remote_route('product', '1688:2'))

    def test_unknown_invisible_table_not_created_again_after_restart(self):
        self.enqueue(1, 2)
        self.remote.settings.feishu_product_capacity = 1
        self.remote.unknown_table = self.remote.hidden_tables = True
        with self.assertRaises(FeishuError):
            self.remote.sync_pending(self.store)
        self.assertEqual(self.remote.table_creates, 1)
        restarted = MemoryFeishu()
        restarted.settings = self.remote.settings
        restarted.tables, restarted.names = self.remote.tables, self.remote.names
        restarted.hidden_tables = True
        restarted.table_creates = 1
        with self.assertRaises(FeishuError):
            restarted.sync_pending(self.store)
        self.assertEqual(restarted.table_creates, 1)
        restarted.hidden_tables = False
        restarted.sync_pending(self.store)
        self.assertEqual(restarted.table_creates, 1)

    def test_events_cross_shard_unknown_create_deduplicates(self):
        self.enqueue(1, 2)
        events = [item['event'] for item in self.store.sync_snapshot()['events']]
        self.remote.settings.feishu_history_capacity = 1
        self.remote.sync_history(events[:1])
        self.remote.unknown = True
        with self.assertRaises(FeishuError):
            self.remote.sync_history(events)
        self.remote.sync_history(events)
        self.assertEqual(sum(len(rows) for table, rows in self.remote.tables.items()
                             if table != 'products'), 2)
        self.remote.tables['events']['duplicate'] = dict(next(iter(self.remote.tables['shard1'].values())))
        with self.assertRaises(FeishuError):
            self.remote.sync_history(events)

    def test_legacy_routes_migrate_without_replacement(self):
        self.enqueue(1)
        product = self.store.sync_snapshot()['products'][0]
        self.remote.tables['products']['legacy'] = self.remote._product_fields(product)
        self.store.mark_synced(product['outbox_ids'][0], 'legacy')
        self.enqueue(1)
        self.remote.sync_pending(self.store)
        self.assertEqual(self.store.remote_route('product', '1688:1'),
                         {'base_token': 'offline-test-base', 'table_id': 'products', 'record_id': 'legacy'})
        self.assertEqual(self.store.db.execute('SELECT remote_record_id FROM flow_routes').fetchone()[0], 'legacy')

    def test_explicit_shards_and_readback_failure_keep_outbox(self):
        self.enqueue(1)
        self.remote.tables['extra'] = {}
        self.remote.names['extra'] = '显式分表'
        self.remote.settings.analysis_shards = '["extra"]'
        self.remote.settings.feishu_product_capacity = 1
        self.remote.tables['products']['existing'] = {'产品键': '1688:999'}
        self.remote.fail_verify = True
        with self.assertRaises(FeishuError):
            self.remote.sync_pending(self.store)
        self.assertIsNone(self.store.remote_route('product', '1688:1'))
        self.assertEqual(len(self.store.sync_snapshot()['products']), 1)
        self.remote.fail_verify = False
        self.remote.sync_pending(self.store)
        self.assertEqual(self.store.remote_route('product', '1688:1')['table_id'], 'extra')
        self.assertEqual(self.remote.table_creates, 0)

    def test_multibatch_readback_and_capacity_boundaries(self):
        self.enqueue(*range(1, 406))
        self.remote.settings.feishu_sync_batch_size = 500
        self.remote.settings.feishu_product_capacity = 201
        self.remote.settings.feishu_history_capacity = 201
        with patch.object(self.remote, '_verify_updates', wraps=self.remote._verify_updates) as verify:
            self.remote.sync_pending(self.store)
        sizes = [len(call.args[1]) for call in verify.call_args_list]
        self.assertEqual(sizes, [200, 1, 200, 1, 3] * 2)
        self.assertTrue(all(len(rows) <= 201 for rows in self.remote.tables.values()))
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM flow_remote_routes').fetchone()[0], 810)
        self.assertFalse(self.store.sync_snapshot()['products'])
        self.assertFalse(self.store.sync_snapshot()['events'])

    def test_existing_database_route_schema_migration(self):
        self.enqueue(1)
        product = self.store.sync_snapshot()['products'][0]
        self.store.mark_synced(product['outbox_ids'][0], 'legacy')
        self.store.db.execute('DROP TABLE flow_remote_routes')
        self.store.db.execute('PRAGMA user_version = 1')
        self.store.db.commit()
        self.store.close()
        self.store = Storage(self.path)
        self.store.migrate_remote_routes('offline-test-base', 'products')
        self.assertEqual(self.store.remote_route('product', '1688:1')['record_id'], 'legacy')
        self.assertEqual(self.store.db.execute('PRAGMA user_version').fetchone()[0], 2)

    def test_budget_defaults_and_shard_validation(self):
        settings = Settings(analysis_base_token='offline-test-base')
        self.assertEqual((settings.feishu_product_capacity, settings.feishu_history_capacity), (2000, 2000))
        for value in ('{}', '[1]', '[{"base_token":"other","table_id":"tbl"}]'):
            settings.analysis_shards = value
            with self.assertRaises(ValueError):
                settings.validate_sync()

    def test_old_batch_sync_uses_current_product_snapshot(self):
        old_batch = self.enqueue(1)
        self.enqueue(1)
        snapshot = self.store.sync_snapshot(old_batch)
        self.assertEqual(snapshot['products'][0]['generation'], 2)
        self.remote.sync_pending(self.store, old_batch)
        self.assertEqual(next(iter(self.remote.tables['products'].values()))['运行版本'], '2')
        self.assertTrue(self.store.sync_snapshot()['products'])

    def test_capacity_and_shards_fail_closed(self):
        self.enqueue(1)
        self.remote.settings.feishu_product_capacity = 0
        with self.assertRaises(FeishuError):
            self.remote.sync_pending(self.store)
        self.assertFalse(self.remote.tables['products'])
        self.remote.settings.analysis_shards = 'configured'
        with self.assertRaises(ValueError):
            self.remote.sync_pending(self.store)
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                Settings(feishu_sync_batch_size=value).validate_sync()


if __name__ == '__main__':
    unittest.main()
