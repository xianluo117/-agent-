"""SKU复用重评与批次恢复离线回归。"""
import asyncio
import json
import unittest

from selection_pipeline.cli import parser
from selection_pipeline.reassess import reassess, run_local_reassessment
from selection_pipeline.storage import Storage
from selection_pipeline.stages import RULE_VERSION
from selection_pipeline.workflow import run_flow


class ReassessTests(unittest.TestCase):
    def setUp(self):
        self.s = Storage(':memory:')
        self.addCleanup(self.s.close)

    def review(self, product='1', failed=False):
        batch = self.s.flow_enqueue([{'product_id': product}], [{'规则版本': 'old'}])
        sku = self.s.flow_claim('sku', batch)
        self.s.flow_checkpoint(sku['id'], {'remote_task_id': 'remote-' + product})
        self.s.flow_finish(sku, {'result': {'status': 'success', 'data': {}, 'meta': {}}})
        task = self.s.flow_claim('spec', batch)
        self.s.flow_finish(task, error=TimeoutError()) if failed else self.s.flow_finish(
            task, {'decision': 'review'})
        return batch, sku

    def test_reuses_immutable_success_and_provenance(self):
        batch, sku = self.review()
        before = self.s.flow_task(sku['id'])
        other, _ = self.review('2')
        new = reassess(self.s, batch, ['review'])
        self.assertEqual(new['records'], 1)
        after = self.s.flow_task(sku['id'])
        self.assertEqual(after.pop('current_generation'), 2)
        original = dict(before)
        original.pop('current_generation')
        self.assertEqual(original, after)
        self.assertIsNone(self.s.flow_claim('sku', new['batch_id']))
        task = self.s.flow_claim('spec', new['batch_id'])
        self.assertEqual(task['context']['sku'], before['result'])
        self.assertEqual(task['generation'], 2)
        product = self.s.flow_products(new['batch_id'])[0]
        self.assertEqual(product['summary']['reassessment']['source_sku_task_id'], sku['id'])
        self.assertEqual(product['summary']['rule_version'], RULE_VERSION)
        self.assertEqual(len(self.s.flow_products(other)), 1)
        self.assertEqual(reassess(self.s, batch, ['review'])['records'], 0)

    def test_failed_business_only_not_failed_sku(self):
        batch, _ = self.review(failed=True)
        new = reassess(self.s, batch, ['failed'])
        self.assertEqual(new['records'], 1)
        failed_batch = self.s.flow_enqueue([{'product_id': '2'}], [])
        self.s.flow_finish(self.s.flow_claim('sku', failed_batch), error=TimeoutError())
        self.assertEqual(reassess(self.s, failed_batch, ['failed'])['records'], 0)

    def test_rejects_unbounded_or_terminal_states(self):
        for batch, states in [(None, ['review']), ('x', []), ('x', ['in_progress']), ('x', ['excluded'])]:
            with self.assertRaises(ValueError):
                reassess(self.s, batch, states)
        with self.assertRaises(SystemExit):
            parser().parse_args(['flow-reassess', '--states', 'review'])

    def candidate(self, product):
        from test_text_business_rules import context, RULES
        evidence = context()
        batch = self.s.flow_enqueue([dict(evidence['source'], product_id=product)], RULES)
        sku = self.s.flow_claim('sku', batch)
        self.s.flow_finish(sku, evidence['sku'])
        self.s.flow_finish(self.s.flow_claim('spec', batch), {'decision': 'review'})
        new = reassess(self.s, batch, ['review'])['batch_id']

        async def business(task, storage):
            return {'decision': 'pass', 'data': {'category': 'long_pants'}}

        asyncio.run(run_flow(self.s, dict.fromkeys(('sku', 'spec', 'title', 'category'), business),
                             batch_id=new))
        return new, sku

    def test_candidate_explicit_current_source_and_immutable_success(self):
        batch, sku = self.candidate('1')
        other, _ = self.candidate('2')
        old_tasks = [tuple(row) for row in self.s.db.execute(
            "SELECT * FROM flow_tasks WHERE status='succeeded'")]
        self.assertEqual(reassess(self.s, batch, ['review'])['records'], 0)
        new = reassess(self.s, batch, ['candidate'])
        self.assertEqual(new['records'], 1)
        self.assertEqual(self.s.flow_products(new['batch_id'])[0]['generation'], 3)
        self.assertEqual(len(self.s.flow_products(other)), 1)
        for row in old_tasks:
            self.assertEqual(tuple(self.s.db.execute('SELECT * FROM flow_tasks WHERE id=?',
                                                    (row[0],)).fetchone()), row)
        self.assertIsNone(self.s.flow_claim('sku', new['batch_id']))
        self.assertEqual(reassess(self.s, batch, ['candidate'])['records'], 0)
        args = parser().parse_args(['flow-reassess', '--batch', batch, '--states', 'candidate', '--run-local'])
        self.assertTrue(args.run_local)
        result = asyncio.run(run_local_reassessment(self.s, new['batch_id']))
        self.assertEqual(result['processed'], 3)
        self.assertEqual(result['candidate'], 1)
        self.assertEqual(result['failed'], 0)
        title = self.s.db.execute("SELECT t.result FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id "
                                 "WHERE r.batch_id=? AND t.stage='title'", (new['batch_id'],)).fetchone()
        self.assertFalse(json.loads(title['result'])['local_execution']['model_called'])

    def test_local_execution_reuses_valid_title_category_without_model(self):
        from test_text_business_rules import context, FakeModel, RULES
        from selection_pipeline.stages import StageHandlers
        evidence = context()
        batch = self.s.flow_enqueue([dict(evidence['source'], product_id='1')], RULES)
        self.s.flow_finish(self.s.flow_claim('sku', batch), evidence['sku'])
        model = FakeModel(fail=True)

        async def business(task, storage):
            return await getattr(StageHandlers(model, RULES), task['stage'])(task['context'])

        asyncio.run(run_flow(self.s, dict.fromkeys(('sku', 'spec', 'title', 'category'), business),
                             batch_id=batch))
        new = reassess(self.s, batch, ['candidate'])
        result = asyncio.run(run_local_reassessment(self.s, new['batch_id']))
        self.assertEqual(result['candidate'], 1)
        rows = self.s.db.execute("SELECT t.result FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id "
                                 "WHERE r.batch_id=? AND t.stage IN ('title','category')",
                                 (new['batch_id'],)).fetchall()
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertFalse(json.loads(row['result'])['evidence_reuse']['model_called'])

    def test_local_v4_filters_reused_sku_without_changing_original_evidence(self):
        from test_text_business_rules import context, RULES
        evidence = context(size='3XL')
        batch = self.s.flow_enqueue([{'product_id': '999'}], RULES)
        sku = self.s.flow_claim('sku', batch)
        self.s.flow_finish(sku, evidence['sku'])
        self.s.flow_finish(self.s.flow_claim('spec', batch), {'decision': 'review'})
        original = self.s.flow_task(sku['id'])['result']
        new = reassess(self.s, batch, ['review'])
        result = asyncio.run(run_local_reassessment(self.s, new['batch_id']))
        self.assertEqual(result['excluded'], 1)
        row = self.s.db.execute("SELECT t.result FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id "
                                "WHERE r.batch_id=? AND t.stage='spec'", (new['batch_id'],)).fetchone()
        spec = json.loads(row['result'])
        self.assertEqual(spec['data']['rule_version'], 'text-business-v4-s-to-2xl')
        self.assertEqual(spec['data']['retained_spec']['sales_skus'], [])
        self.assertEqual(spec['data']['variant_filter']['size_decisions'][0]['code'], 'out_of_range')
        self.assertFalse(spec['local_execution']['network_called'])
        self.assertEqual(self.s.flow_task(sku['id'])['result'], original)

    def test_candidate_without_successful_sku_is_not_reassessed(self):
        batch = self.s.flow_enqueue([{'product_id': '3'}], [])
        self.s.db.execute('UPDATE flow_products SET summary_json=?',
                          (json.dumps({'state': 'candidate'}),))
        self.s.db.commit()
        self.assertEqual(reassess(self.s, batch, ['candidate'])['records'], 0)
        self.assertEqual(self.s.flow_products(batch)[0]['generation'], 1)

    def test_local_execution_requires_reassessment_batch(self):
        batch, _ = self.review()
        with self.assertRaises(ValueError):
            asyncio.run(run_local_reassessment(self.s, batch))

    def test_recover_scoped(self):
        batches = [self.s.flow_enqueue([{'product_id': str(i)}], []) for i in (1, 2)]
        for batch in batches:
            self.s.flow_claim('sku', batch)
        self.assertEqual(self.s.flow_recover(batches[0]), 1)
        self.assertEqual(self.s.flow_status(batches[1])['tasks'][0]['status'], 'running')

    def members(self, batches):
        return [tuple(row) for row in self.s.db.execute(
            'SELECT p.source_platform||\':\'||p.product_id,p.generation,r.id,r.batch_id,p.id '
            'FROM flow_products p JOIN flow_runs r ON r.product_key=p.id AND r.generation=p.generation '
            'WHERE r.batch_id IN (' + ','.join('?' for _ in batches) + ') ORDER BY p.product_id', batches)]

    def test_authorized_exact_members_cross_batches_are_atomic_and_idempotent(self):
        first, _ = self.review('1')
        second, _ = self.review('2')
        other, _ = self.review('3')
        members = self.members([first, second])
        before = [tuple(row) for row in self.s.db.execute(
            "SELECT * FROM flow_tasks WHERE status='succeeded'")]
        args = dict(included_source_members=members, authorization_id='explicit-841',
                    authorization_digest='a' * 64)
        new = reassess(self.s, None, ['review'], **args)
        self.assertEqual(new['records'], 2)
        self.assertEqual(len(self.s.flow_products(other)), 1)
        self.assertEqual(self.s.flow_products(other)[0]['generation'], 1)
        for product in self.s.flow_products(new['batch_id']):
            proof = product['summary']['reassessment']
            self.assertEqual(proof['authorization_id'], 'explicit-841')
            self.assertEqual(proof['authorization_digest'], 'a' * 64)
            self.assertIn(proof['source_batch_id'], (first, second))
        for row in before:
            self.assertEqual(tuple(self.s.db.execute('SELECT * FROM flow_tasks WHERE id=?',
                                                    (row[0],)).fetchone()), row)
        counts = [self.s.db.execute('SELECT count(*) FROM ' + table).fetchone()[0]
                  for table in ('batches', 'flow_runs', 'flow_tasks', 'flow_events')]
        again = reassess(self.s, None, ['review'], **args)
        self.assertTrue(again['reused_authorization'])
        self.assertEqual(again['batch_id'], new['batch_id'])
        self.assertEqual(counts, [self.s.db.execute('SELECT count(*) FROM ' + table).fetchone()[0]
                                for table in ('batches', 'flow_runs', 'flow_tasks', 'flow_events')])
        with self.assertRaises(ValueError):
            reassess(self.s, None, ['review'], **{**args, 'authorization_digest': 'b' * 64})
        with self.assertRaises(ValueError):
            reassess(self.s, None, ['review'], **{**args, 'included_source_members': members[:1]})

    def test_authorized_members_reject_drift_exclusions_and_missing_evidence_atomically(self):
        first, _ = self.review('1')
        second, _ = self.review('2')
        members = self.members([first, second])
        args = dict(included_source_members=members, authorization_id='exact',
                    authorization_digest='c' * 64)
        before = self.s.db.execute('SELECT count(*) FROM flow_runs').fetchone()[0]
        for index, value in ((0, '1688:wrong'), (1, 99), (2, 'missing-run'),
                             (3, 'missing-batch'), (4, 'missing-product')):
            changed = [list(m) for m in members]
            changed[1][index] = value
            with self.assertRaises(ValueError):
                reassess(self.s, None, ['review'], **{**args, 'included_source_members': changed})
            self.assertEqual(self.s.db.execute('SELECT count(*) FROM flow_runs').fetchone()[0], before)
        with self.assertRaises(ValueError):
            reassess(self.s, None, ['review'], excluded_product_keys=[members[1][0]], **args)
        with self.assertRaises(ValueError):
            reassess(self.s, None, ['candidate'], **args)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM flow_runs').fetchone()[0], before)
        missing = self.s.flow_enqueue([{'product_id': '999'}], [])
        with self.assertRaises(ValueError):
            reassess(self.s, None, ['review'], **{
                **args, 'included_source_members': members + self.members([missing])})
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM flow_runs').fetchone()[0], before + 1)

    def test_authorized_members_require_explicit_identity_and_unique_members(self):
        batch, _ = self.review()
        members = self.members([batch])
        for args in ({'included_source_members': members},
                     {'authorization_id': 'x', 'authorization_digest': 'a' * 64},
                     {'included_source_members': [], 'authorization_id': 'x', 'authorization_digest': 'a' * 64},
                     {'included_source_members': members * 2, 'authorization_id': 'x', 'authorization_digest': 'a' * 64}):
            with self.assertRaises(ValueError):
                reassess(self.s, batch, ['review'], **args)
        with self.assertRaises(ValueError):
            reassess(self.s, 'other-batch', ['review'], included_source_members=members,
                     authorization_id='x', authorization_digest='a' * 64)

    def test_authorized_replay_after_local_execution_never_creates_another_generation(self):
        batch, _ = self.candidate('1')
        args = dict(included_source_members=self.members([batch]), authorization_id='local',
                    authorization_digest='d' * 64)
        new = reassess(self.s, None, ['candidate'], **args)
        asyncio.run(run_local_reassessment(self.s, new['batch_id']))
        generation = self.s.flow_products(new['batch_id'])[0]['generation']
        again = reassess(self.s, None, ['candidate'], **args)
        self.assertTrue(again['reused_authorization'])
        self.assertEqual(self.s.flow_products(new['batch_id'])[0]['generation'], generation)

    def test_reassessment_never_submits_sku(self):
        batch, _ = self.review()
        new = reassess(self.s, batch, ['review'])['batch_id']

        async def sku(*args):
            self.fail('重评不得提交SKU')

        async def business(task, storage):
            return {'decision': 'pass', 'data': {'category': '长裤'}}

        result = asyncio.run(run_flow(self.s, {'sku': sku, 'spec': business,
                                              'title': business, 'category': business}, batch_id=new))
        self.assertEqual(result['candidate'], 1)
        self.assertEqual(result['processed'], 3)


if __name__ == '__main__':
    unittest.main()
