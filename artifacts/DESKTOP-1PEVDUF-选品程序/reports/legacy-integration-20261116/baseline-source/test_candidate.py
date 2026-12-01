"""候选同步离线测试，不访问飞书或模型。"""
import unittest
from unittest.mock import patch

from test_feishu_incremental import MemoryFeishu
from selection_pipeline.candidate import CandidateSync, CANDIDATE_FIELDS, classification
from selection_pipeline.feishu import FeishuError
from selection_pipeline.cli import parser


class CandidateRemote(MemoryFeishu):
    def _schema_names(self, table, base):
        return [f['name'] for f in CANDIDATE_FIELDS]

    def read_records(self, table, fields, base_token=None, limit=None):
        return [{'record_id': rid, 'fields': {k: v for k, v in row.items() if k in fields}}
                for rid, row in self.tables[table].items()]


class CandidateTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        from selection_pipeline.storage import Storage
        self.temp = tempfile.TemporaryDirectory()
        self.store = Storage(Path(self.temp.name) / 'test.sqlite3')
        self.remote = CandidateRemote()
        self.sync = CandidateSync(self.remote, self.store)

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def product(self, key='1688:1', kind='long_pants', state='candidate'):
        self.store.save_remote_route('product', key, {
            'base_token': self.remote.settings.analysis_base_token, 'table_id': 'products', 'record_id': 'master' + key})
        return {'key': key, 'product_id': key.split(':')[1], 'summary': {
            'state': state, 'category': {'data': {'category': kind}}}, 'source': {'title': '牛仔裤'}}

    def test_idempotent_manual_and_route_isolation(self):
        p = self.product()
        self.sync.sync([p], full=True)
        route = self.store.db.execute('SELECT * FROM candidate_routes').fetchone()
        row = self.remote.tables[route['table_id']][route['record_id']]
        row.update(人工决定='人工保留', 人工备注='不能覆盖', 侵权检查='人工结论')
        self.assertEqual(self.sync.sync([p], full=True)['active'], 1)
        self.assertEqual(row['人工备注'], '不能覆盖')
        self.assertEqual(row['侵权检查'], '人工结论')
        self.assertEqual(self.store.remote_route('product', p['key'])['table_id'], 'products')
        self.assertEqual(sum(len(t) for t in self.remote.tables.values()), 1)

    def test_category_change_and_non_candidate_invalidation(self):
        p = self.product()
        self.sync.sync([p], full=True)
        p['summary']['category']['data']['category'] = 'shorts'
        result = self.sync.sync([p], full=True)
        self.assertEqual((result['active'], result['inactive']), (1, 1))
        p['summary']['state'] = 'excluded'
        result = self.sync.sync([p], full=True)
        self.assertEqual((result['active'], result['inactive']), (0, 2))
        p['summary']['state'] = 'candidate'
        self.assertEqual(self.sync.sync([p], full=True)['active'], 1)

    def test_capacity_boundary_and_batch(self):
        self.remote.settings.feishu_candidate_capacity = 2
        products = [self.product('1688:' + str(i)) for i in range(5)]
        result = self.sync.sync(products, full=True)
        self.assertEqual(result['active'], 5)
        self.assertEqual(sorted(t['total'] for t in result['tables'].values()), [0, 1, 2, 2])
        self.assertEqual(self.sync.sync(products, full=True)['active'], 5)

    def test_unknown_record_result_recovered_without_duplicate(self):
        p = self.product()
        self.remote.unknown = True
        with self.assertRaises(FeishuError):
            self.sync.sync([p], full=True)
        self.assertEqual(self.sync.sync([p], full=True)['active'], 1)
        self.assertEqual(sum(len(t) for t in self.remote.tables.values()), 1)

    def test_unknown_table_find_by_name_and_no_recreate(self):
        p = self.product()
        self.remote.unknown_table = True
        self.remote.hidden_tables = True
        with self.assertRaises(FeishuError):
            self.sync.sync([p], full=True)
        count = self.remote.table_creates
        with self.assertRaises(FeishuError):
            self.sync.sync([p], full=True)
        self.assertEqual(self.remote.table_creates, count)
        self.remote.hidden_tables = False
        self.assertEqual(self.sync.sync([p], full=True)['active'], 1)

    def test_readback_failure_and_missing_reference(self):
        p = self.product()
        self.remote.fail_verify = True
        with self.assertRaises(FeishuError):
            self.sync.sync([p], full=True)
        self.remote.fail_verify = False
        self.assertEqual(self.sync.sync([p], full=True)['active'], 1)
        p['key'] = '1688:unknown'
        result = self.sync.sync([p], full=True)
        self.assertEqual(result['master_reference_pending'], 1)
        self.assertEqual(result['active'], 1)

    def test_title_fallback_does_not_mutate_summary(self):
        p = self.product(kind=None)
        self.assertEqual(classification(p), ('long_pants', '原标题派生（非模型结论）'))
        self.assertIsNone(p['summary']['category']['data']['category'])
        self.assertTrue(parser().parse_args(['candidate-sync', '--drain']).drain)

    def test_flow_ack_waits_for_candidate(self):
        self.store.flow_enqueue([{'product_id': '1'}], [])
        with patch('selection_pipeline.candidate.CandidateSync.sync', side_effect=FeishuError('模拟镜像失败')):
            with self.assertRaises(FeishuError):
                self.remote.sync_pending(self.store)
        self.assertTrue(self.store.sync_snapshot()['products'])


if __name__ == '__main__':
    unittest.main()
