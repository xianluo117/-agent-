"""持续交付离线测试；所有付费和导出依赖均为内存假实现。"""
import asyncio
from collections import Counter
import json
from pathlib import Path
import tempfile
import threading
import unittest

from selection_pipeline.continuous_delivery import ContinuousDelivery, ContinuousStore, receipt_exclusions
from test_delivery_runner import selection


def fixtures(count, start=0):
    candidates, entries = [], []
    for i in range(start, start + count):
        key = '1688:' + str(i)
        candidates.append({'id': str(i), 'source_platform': '1688', 'product_id': str(i), 'generation': 1,
                           'run_id': 'run-' + str(i), 'rules': [{'version': 'v11'}], 'summary': {'state': 'candidate'}})
        entries.append({'source_product_key': key, 'generation': 1, 'product': {'spu': 'SPU-' + str(i)},
                        'task_ids': ['task-' + str(i)], 'selection': selection('t' + str(i % 2))})
    return candidates, entries


class FakeRunner:
    def __init__(self, fail=(), once=(), waiting=False):
        self.fail, self.once = set(fail), set(once)
        self.calls = Counter()
        self.submitted = []
        self.waiting = waiting

    async def prepare(self, entry):
        spu = entry['product']['spu']
        self.calls[spu] += 1
        if spu in self.fail or (spu in self.once and self.calls[spu] == 1):
            raise ValueError('image_unknown')
        return entry['product'], [{'tasks': entry['task_ids']}]

    async def _submit_ready(self, ready, results):
        self.submitted.append([e['product']['spu'] for e, _, _ in ready])
        return {'results': [{'state': 'waiting' if self.waiting else 'completed', 'batch_id': 'remote'}]}

    async def resume_waiting(self, result, **kwargs):
        return {'results': [{'state': 'completed', 'batch_id': 'remote'}]}


class ContinuousTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'queue.sqlite3'
        self.store = ContinuousStore(self.path)

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def pipeline(self, candidates, entries, runner=None, **kwargs):
        async def discover(store):
            store.discover(candidates, entries)
        return ContinuousDelivery(self.store, runner or FakeRunner(), discover, **kwargs)

    def test_authorized_template_selection_keeps_image_isolated_members(self):
        from selection_pipeline.continuous_delivery import authorized_template_selection
        candidates, _ = fixtures(2)
        candidates[0]['generation'] = 2
        candidates[1]['generation'] = 2
        selected = authorized_template_selection(candidates, excluded_keys=(), known=())
        self.assertEqual({p['product_id'] for p in selected}, {'0', '1'})
        # 图片隔离只限制图片执行，不得从模板重选中删除成员。
        selected = authorized_template_selection(candidates, excluded_keys={'1688:0'}, known=())
        self.assertEqual({p['product_id'] for p in selected}, {'1'})

    def test_authorized_scope_binds_manifest_and_parent(self):
        from selection_pipeline.continuous_delivery import authorization_scope
        authorization = {'authorization_id': 'new', 'manifest_sha256': 'digest',
                         'parent_template_scopes': ['parent'], 'rule_version': 'v4'}
        first = authorization_scope(authorization, 'parent')
        self.assertNotEqual(first, 'parent')
        self.assertNotEqual(first, authorization_scope({**authorization, 'manifest_sha256': 'other'}, 'parent'))
        with self.assertRaises(ValueError):
            authorization_scope(authorization, 'wrong-shop')

    def test_authorized_parent_proof_is_read_only_and_rejects_changed_intents(self):
        import hashlib
        from selection_pipeline.continuous_delivery import verify_parent_intents
        from selection_pipeline.image_delivery import encoded
        proof = encoded({'scope': 'parent', 'context': 'context', 'attempt': 1})
        with self.store.db:
            self.store.db.execute("INSERT INTO continuous_selection_intents VALUES('old','unknown',?)", (proof,))
        ref = {'id': 'old', 'store': 'independent', 'state': 'unknown', 'scope': 'parent', 'attempt': 1,
               'context_sha256': hashlib.sha256(b'context').hexdigest(),
               'evidence_sha256': hashlib.sha256(proof.encode()).hexdigest()}
        authorization = {'parent_template_scopes': ['parent'], 'template_intent_refs': [ref]}
        before = [tuple(r) for r in self.store.db.execute('SELECT * FROM continuous_selection_intents')]
        verify_parent_intents(authorization, self.store.db, self.store.db)
        self.assertEqual(before, [tuple(r) for r in self.store.db.execute('SELECT * FROM continuous_selection_intents')])
        with self.store.db:
            self.store.db.execute("UPDATE continuous_selection_intents SET state='received'")
        with self.assertRaises(ValueError):
            verify_parent_intents(authorization, self.store.db, self.store.db)

    def test_authorized_candidate_filter_rejects_wrong_generation_and_proof(self):
        from copy import deepcopy
        from selection_pipeline.continuous_delivery import authorized_candidates, authorization_batch
        authorization = {'authorization_id': 'a', 'manifest_sha256': 'digest',
                         'members': [['1688:0', 1, 'old-run', 'old-batch', '0']]}
        candidates, _ = fixtures(2)
        candidates[0].update({'generation': 2, 'batch_id': authorization_batch(authorization),
            'summary': {'reassessment': {'authorization_id': 'a', 'authorization_digest': 'digest',
                'source_generation': 1, 'source_run_id': 'old-run', 'source_batch_id': 'old-batch'}}})
        self.assertEqual(authorized_candidates(candidates, authorization), candidates[:1])
        for field, value in [('generation', 3), ('batch_id', 'wrong'), ('id', 'wrong')]:
            changed = deepcopy(candidates)
            changed[0][field] = value
            with self.assertRaises(ValueError):
                authorized_candidates(changed, authorization)
        changed = deepcopy(candidates)
        changed[0]['summary']['reassessment']['authorization_digest'] = 'wrong'
        with self.assertRaises(ValueError):
            authorized_candidates(changed, authorization)

    def test_authorized_isolation_includes_old_and_current_calls(self):
        import sqlite3
        from types import SimpleNamespace
        from selection_pipeline.continuous_delivery import authorized_image_isolation
        db = sqlite3.connect(':memory:')
        try:
            db.execute('CREATE TABLE image_tasks(payload_json,generation_status,upload_status,remote_receipt,artifact,upload_receipt)')
            authorization = {'members': [['old', 1], ['current', 1], ['planned', 1], ['isolated', 1]],
                             'image_isolated_product_keys': ['isolated']}
            for key, generation, status in [('old', 1, 'unknown'), ('current', 2, 'generated'), ('planned', 1, 'planned')]:
                db.execute('INSERT INTO image_tasks VALUES(?,?,?,NULL,NULL,NULL)',
                           (json.dumps({'product_key': key, 'generation': generation}), status, 'pending'))
            self.assertEqual(authorized_image_isolation(SimpleNamespace(db=db), authorization), {'old', 'current', 'isolated'})
        finally:
            db.close()

    def test_authorized_timeout_never_retries_and_records_parent_proof(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        from unittest.mock import patch
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        calls = []
        async def selector(payload):
            calls.append(payload)
            raise TimeoutError('离线超时')
        authorization = {'authorization_id': 'new', 'manifest_sha256': 'digest',
                         'parent_template_scopes': ['parent'], 'rule_version': 'v4'}
        async def exercise():
            for _ in range(2):
                cached = CachedTemplateAdapter(Adapter(), self.store, 'new-scope', authorize_retry=True,
                                               authorization=authorization)
                context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
                with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]):
                    result = await cached.adapt(context, selector)
                self.assertEqual(result.reason, 'model_timeout')
            self.assertEqual(len(calls), 1)
            row = self.store.db.execute('SELECT state,evidence FROM continuous_selection_intents').fetchone()
            self.assertEqual(row['state'], 'unknown')
            proof = json.loads(row['evidence'])
            self.assertEqual(proof['authorization_id'], 'new')
            self.assertEqual(proof['parent_scopes'], ['parent'])
            self.assertTrue(proof['new_evaluation_not_replay'])
        asyncio.run(exercise())

    def test_scoped_discover_does_not_change_historical_queued_products(self):
        from selection_pipeline.delivery_runner import identity
        old, entries = fixtures(1)
        self.store.discover(old, entries)
        new, new_entries = fixtures(1, 1)
        self.store.discover(new, new_entries, allowed_ids={identity(['1688:1', 1])})
        self.assertEqual(self.store.db.execute("SELECT state FROM continuous_products WHERE product_key='1688:0'").fetchone()[0], 'queued')
        batch = self.store.freeze_batch(allowed_ids={identity(['1688:1', 1])})
        self.assertEqual(json.loads(batch['members']), [identity(['1688:1', 1])])

    def test_authorized_cli_rejects_delivery_combinations(self):
        from selection_pipeline.continuous_delivery import main
        for extra in (['--authorization-manifest', 'manifest'], ['--templates-only'],
                      ['--authorization-manifest', 'manifest', '--templates-only', '--watch']):
            with self.subTest(extra=extra), self.assertRaises(SystemExit):
                main(['--source-db', 'source', '--state-db', 'state', '--queue-db', 'queue',
                      '--output-dir', self.tmp.name, '--palette', 'palette', *extra])

    def test_every_fifty_across_templates_and_new_candidates(self):
        candidates, entries = fixtures(121)
        runner = FakeRunner()
        pipeline = self.pipeline(candidates, entries, runner)
        asyncio.run(pipeline.run())
        batches = self.store.db.execute('SELECT members FROM continuous_batches ORDER BY rowid').fetchall()
        self.assertEqual([len(json.loads(r[0])) for r in batches], [20, 20, 20, 20, 20, 20, 1])
        self.assertEqual(sum(map(len, runner.submitted)), 121)
        new_candidates, new_entries = fixtures(1, 200)
        candidates.extend(new_candidates)
        entries.extend(new_entries)
        asyncio.run(pipeline.run())
        self.assertEqual(sum(map(len, runner.submitted)), 122)

    def test_explicit_reconciliation_preserves_frozen_history_and_attempt(self):
        from unittest.mock import AsyncMock
        candidates, entries = fixtures(1)
        runner = FakeRunner()
        pipeline = self.pipeline(candidates, entries, runner)
        self.store.discover(candidates, entries)
        batch = self.store.freeze_batch()
        row = self.store.products(batch['id'])[0]
        asyncio.run(pipeline._prepare(row))
        pipeline._freeze_groups(batch['id'])
        group = dict(self.store.db.execute('SELECT * FROM continuous_groups').fetchone())
        original_result = json.dumps({'results': [{'state': 'unknown', 'stage': 'batch'}]})
        with self.store.db:
            self.store.db.execute("UPDATE continuous_groups SET state='reconcile',result=?", (original_result,))
            self.store.db.execute("UPDATE continuous_products SET state='reconcile',attempt=1")
        frozen = self.store.db.execute('SELECT entry,prepared,attempt,batch_id FROM continuous_products').fetchone()
        runner.reconcile_ready = AsyncMock(return_value={'results': [{'state': 'waiting', 'batch_id': 'remote'}]})
        asyncio.run(pipeline.reconcile([(group['id'], 'remote')]))
        after = self.store.db.execute('SELECT entry,prepared,attempt,batch_id FROM continuous_products').fetchone()
        self.assertEqual(tuple(frozen), tuple(after))
        self.assertEqual(runner.calls['SPU-0'], 1)
        audit = json.loads(self.store.db.execute("SELECT data FROM continuous_events WHERE kind='reconciliation_started'").fetchone()[0])
        self.assertEqual(audit['original_result'], json.loads(original_result))
        self.assertEqual(self.store.db.execute('SELECT ready FROM continuous_groups').fetchone()[0], group['ready'])
        asyncio.run(pipeline.reconcile([(group['id'], 'remote')]))
        self.assertEqual(runner.reconcile_ready.await_count, 1)
        self.assertEqual(runner.calls['SPU-0'], 1)
        self.assertEqual(self.store.db.execute('SELECT state FROM continuous_groups').fetchone()[0], 'delivered')
        with self.assertRaises(ValueError):
            asyncio.run(pipeline.reconcile([(group['id'], 'remote')]))

    def test_waiting_get_failure_preserves_original_receipt(self):
        from unittest.mock import AsyncMock
        candidates, entries = fixtures(1)
        runner = FakeRunner(waiting=True)
        pipeline = self.pipeline(candidates, entries, runner)
        asyncio.run(pipeline.cycle())
        group = dict(self.store.db.execute('SELECT * FROM continuous_groups').fetchone())
        original = json.loads(group['result'])['results']
        runner.resume_waiting = AsyncMock(side_effect=TimeoutError('secret-download-url'))
        asyncio.run(pipeline._submit(group))
        updated = self.store.db.execute('SELECT state,result FROM continuous_groups').fetchone()
        self.assertEqual(updated['state'], 'waiting')
        self.assertEqual(json.loads(updated['result'])['results'], original)
        self.assertNotIn('secret', updated['result'])

    def test_one_retry_then_skip_does_not_block_other_products(self):
        candidates, entries = fixtures(4)
        runner = FakeRunner(fail=['SPU-0'], once=['SPU-1'])
        asyncio.run(self.pipeline(candidates, entries, runner, authorize_retry=True).run())
        self.assertEqual(runner.calls['SPU-0'], 2)
        self.assertEqual(runner.calls['SPU-1'], 2)
        states = {r['spu']: (r['state'], r['attempt']) for r in self.store.db.execute('SELECT * FROM continuous_products')}
        self.assertEqual(states['SPU-0'], ('skipped', 1))
        self.assertEqual(states['SPU-1'], ('delivered', 1))
        self.assertEqual(sum(map(len, runner.submitted)), 3)

    def test_retry_uses_explicit_identity_and_preserves_old_intent(self):
        candidates, entries = fixtures(1)
        runner = FakeRunner(once=['SPU-0'])
        original = json.dumps(entries[0]['task_ids'])
        calls = []
        old_unknown = {'task-0': {'state': 'unknown', 'receipt': None}}
        async def retry(entry, authorization):
            calls.append(authorization)
            self.assertEqual(authorization['attempt'], 1)
            return {**entry, 'task_ids': ['retry-task-0']}
        asyncio.run(self.pipeline(candidates, entries, runner, authorize_retry=True, retry_prepare=retry).run())
        self.assertEqual(len(calls), 1)
        self.assertEqual(old_unknown, {'task-0': {'state': 'unknown', 'receipt': None}})
        self.assertEqual(json.dumps(entries[0]['task_ids']), original)
        row = self.store.db.execute('SELECT * FROM continuous_products').fetchone()
        self.assertEqual(json.loads(row['entry'])['task_ids'], ['retry-task-0'])

    def test_restart_preserves_members_and_retry_budget(self):
        candidates, entries = fixtures(55)
        self.store.discover(candidates, entries)
        frozen = self.store.freeze_batch()
        first = self.store.products(frozen['id'])[0]
        self.store.update(first['id'], 'retrying', attempt=1)
        self.store.close()
        self.store = ContinuousStore(self.path)
        self.assertEqual(self.store.freeze_batch()['members'], frozen['members'])
        runner = FakeRunner(fail=['SPU-0'])
        asyncio.run(self.pipeline(candidates, entries, runner, authorize_retry=True).run())
        self.assertEqual(runner.calls['SPU-0'], 1)
        self.assertEqual(self.store.db.execute("SELECT state FROM continuous_products WHERE spu='SPU-0'").fetchone()[0], 'skipped')
        self.assertEqual(sum(map(len, runner.submitted)), 54)

    def test_existing_sixty_and_unknown_are_never_resubmitted(self):
        candidates, entries = fixtures(64)
        self.store.discover(candidates, entries, excluded_spus={'SPU-' + str(i) for i in range(61)})
        runner = FakeRunner()
        asyncio.run(self.pipeline(candidates, entries, runner).run())
        self.assertEqual(sum(map(len, runner.submitted)), 3)
        self.assertEqual(self.store.db.execute("SELECT count(*) FROM continuous_products WHERE state='excluded'").fetchone()[0], 61)

    def test_waiting_batch_does_not_block_next_business_batch(self):
        candidates, entries = fixtures(51)
        runner = FakeRunner(waiting=True)
        asyncio.run(self.pipeline(candidates, entries, runner).run())
        self.assertEqual(sum(map(len, runner.submitted)), 51)
        self.assertEqual(self.store.db.execute("SELECT count(*) FROM continuous_products WHERE state='waiting'").fetchone()[0], 0)

    def test_crash_after_group_freeze_reuses_same_ready_members(self):
        candidates, entries = fixtures(3)
        runner = FakeRunner()
        pipeline = self.pipeline(candidates, entries, runner)
        self.store.discover(candidates, entries)
        batch = self.store.freeze_batch()
        async def prepare():
            for row in self.store.products(batch['id']):
                await pipeline._prepare(row)
        asyncio.run(prepare())
        pipeline._freeze_groups(batch['id'])
        frozen = [r['ready'] for r in self.store.db.execute('SELECT ready FROM continuous_groups')]
        self.store.close()
        self.store = ContinuousStore(self.path)
        pipeline = self.pipeline(candidates, entries, runner)
        asyncio.run(pipeline.run())
        self.assertEqual(sum(map(len, runner.submitted)), 3)
        self.assertEqual([r['ready'] for r in self.store.db.execute('SELECT ready FROM continuous_groups')], frozen)
        self.assertEqual(sum(runner.calls.values()), 3)

    def test_multivalue_price_report_skipped_without_network(self):
        candidates, entries = fixtures(1)
        report = {'source_product_key': '1688:0', 'generation': 1, 'reasons': ['retained_sku_price_conflict']}
        self.store.discover(candidates, [], [report])
        runner = FakeRunner()
        asyncio.run(self.pipeline(candidates, [], runner).run())
        row = self.store.db.execute('SELECT * FROM continuous_products').fetchone()
        self.assertEqual(row['state'], 'skipped')
        self.assertEqual(row['reason'], 'retained_sku_price_conflict')
        self.assertEqual(sum(runner.calls.values()), 0)

    def test_stop_without_drain_does_not_discover(self):
        candidates, entries = fixtures(1)
        stop = threading.Event()
        stop.set()
        asyncio.run(self.pipeline(candidates, entries).run(watch=True, stop=stop))
        self.assertEqual(self.store.db.execute('SELECT count(*) FROM continuous_products').fetchone()[0], 0)

    def test_drain_resumes_waiting_without_resubmitting(self):
        candidates, entries = fixtures(1)
        runner = FakeRunner(waiting=True)
        pipeline = self.pipeline(candidates, entries, runner)
        asyncio.run(pipeline.cycle())
        self.assertEqual(len(runner.submitted), 1)
        stop = threading.Event()
        stop.set()
        asyncio.run(pipeline.run(stop=stop, drain=True, interval=0.001))
        self.assertEqual(len(runner.submitted), 1)
        self.assertEqual(self.store.db.execute('SELECT state FROM continuous_products').fetchone()[0], 'delivered')

    def test_receipt_reader_keeps_unknown_and_success_excludes_rejected(self):
        from selection_pipeline.autoexcel.delivery import ReceiptStore
        from types import SimpleNamespace
        receipts = ReceiptStore(Path(self.tmp.name) / 'receipts.sqlite3')
        for state, spu in [('succeeded', 'old'), ('unknown', 'uncertain'), ('intent', 'intent'), ('rejected', 'rejected')]:
            receipts.reserve('scope', spu, '/products', {'products': [{'product': {'spu': spu}}]})
            receipts.finish('scope', spu, state)
        self.assertEqual(receipt_exclusions(SimpleNamespace(receipts=receipts, _scope='scope')), {'old', 'uncertain', 'intent'})

    def test_shared_batch_template_gets_and_selector_intent_are_deduplicated(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        calls = Counter()
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs):
                calls['list'] += 1
                await asyncio.sleep(0)
                return [detail]
            async def get_template(self, key):
                calls['detail'] += 1
                await asyncio.sleep(0)
                return detail
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope')
            contexts = [ProductContext('标题' + str(i), 'long_pants', ('S', 'M'), False, False, 'shop') for i in range(4)]
            async def selector(payload):
                calls['selector'] += 1
                await asyncio.sleep(0)
                return {'template_id': 'template', 'reason': '匹配'}
            await asyncio.gather(*(cached.adapt(c, selector) for c in contexts))
            self.assertEqual(calls['list'], 1)
            self.assertEqual(calls['detail'], 1)
            self.assertEqual(self.store.db.execute('SELECT count(*) FROM continuous_selection_cache').fetchone()[0], 4)
            before = dict(calls)
            await asyncio.gather(*(cached.adapt(c, selector) for c in contexts))
            self.assertEqual(dict(calls), before)
        asyncio.run(exercise())

    def test_failed_template_cache_keeps_disk_evidence_without_memory_contracts(self):
        from dataclasses import replace
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        failed = replace(selection(), state='not_ready', reason='no_compatible_candidate')
        calls = []
        class Adapter:
            async def adapt(self, context, selector):
                calls.append(context)
                return failed
        context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope')
            result = await cached.adapt(context, None)
            self.assertEqual(result.candidates, ())
            self.assertEqual(result.reason, failed.reason)
            stored = json.loads(self.store.db.execute('SELECT selection FROM continuous_selection_cache').fetchone()[0])
            self.assertEqual(len(stored['candidates']), len(failed.candidates))
            self.assertEqual((await cached.adapt(context, None)).candidates, ())
            cached.begin_batch()
            restarted = CachedTemplateAdapter(Adapter(), self.store, 'scope')
            self.assertEqual((await restarted.adapt(context, None)).candidates, ())
            self.assertEqual(len(calls), 1)
            self.assertEqual(self.store.db.execute('SELECT count(*) FROM continuous_selection_intents').fetchone()[0], 0)
        asyncio.run(exercise())

    def test_configured_template_timeout_applies_to_initial_and_retry(self):
        from selection_pipeline.config import Settings
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext, select_template
        from unittest.mock import patch
        detail = selection().candidates[0].template
        settings = Settings(vision_timeout=83)
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        calls = []
        async def selector(payload):
            calls.append(payload)
            if len(calls) == 1:
                raise TimeoutError('离线首次超时')
            return {'status': 'matched', 'templateId': 'template', 'reason': '匹配'}
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True,
                                           selection_timeout=settings.vision_timeout)
            context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
            with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]), \
                    patch('selection_pipeline.autoexcel.adapter.select_template', wraps=select_template) as select:
                result = await cached.adapt(context, selector)
            self.assertEqual(result.state, 'ready')
            self.assertEqual([call.kwargs['timeout'] for call in select.call_args_list], [83, 83])
            self.assertEqual(len(calls), 2)
        asyncio.run(exercise())

    def test_discover_waits_for_reader_and_writer_locks_without_replaying_work(self):
        import sqlite3
        from unittest.mock import patch
        from selection_pipeline.continuous_delivery import pack
        self.assertEqual(self.store.db.execute('PRAGMA busy_timeout').fetchone()[0], 60000)
        for writer in (False, True):
            with self.subTest(writer=writer):
                locked, committing = threading.Event(), threading.Event()
                errors = []
                def hold_lock():
                    from contextlib import closing
                    try:
                        with closing(sqlite3.connect(self.path)) as other:
                            other.execute('BEGIN IMMEDIATE' if writer else 'BEGIN')
                            other.execute('SELECT count(*) FROM continuous_products').fetchone()
                            locked.set()
                            if not committing.wait(5):
                                raise AssertionError('未收到事务开始信号')
                            threading.Event().wait(0.1)
                    except Exception as error:
                        errors.append(error)
                thread = threading.Thread(target=hold_lock)
                thread.start()
                self.assertTrue(locked.wait(5))
                self.store.db.set_trace_callback(lambda sql: committing.set()
                    if sql == ('BEGIN IMMEDIATE' if writer else 'COMMIT') else None)
                candidates, entries = fixtures(1, 400 + int(writer))
                def outside_transaction(entry):
                    self.assertFalse(self.store.db.in_transaction)
                    return pack(entry)
                try:
                    with patch('selection_pipeline.continuous_delivery.pack', side_effect=outside_transaction):
                        self.assertEqual(self.store.discover(candidates, entries), 1)
                finally:
                    committing.set()
                    thread.join(5)
                    self.store.db.set_trace_callback(None)
                self.assertFalse(thread.is_alive())
                self.assertEqual(errors, [])
        self.assertEqual(self.store.db.execute('SELECT count(*) FROM continuous_events').fetchone()[0], 2)

    def test_receipt_commit_failure_never_triggers_paid_retry(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        from unittest.mock import patch
        import sqlite3
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        calls = []
        async def selector(payload):
            calls.append(payload)
            return {'status': 'matched', 'templateId': 'template', 'reason': '匹配'}
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True,
                intent_path=Path(self.tmp.name) / 'locked-intents.sqlite3')
            try:
                self.assertEqual(cached.intent_db.execute('PRAGMA busy_timeout').fetchone()[0], 60000)
                cached.intent_db.execute("CREATE TRIGGER fail_received BEFORE UPDATE ON continuous_selection_intents "
                                        "WHEN NEW.state='received' BEGIN SELECT RAISE(ABORT,'离线模拟回执持久化失败'); END")
                context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
                with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]):
                    with self.assertRaises(sqlite3.IntegrityError):
                        await cached.adapt(context, selector)
                self.assertEqual(len(calls), 1)
                self.assertEqual(list(cached.intent_db.execute('SELECT state FROM continuous_selection_intents')), [('unknown',)])
                self.assertEqual(self.store.db.execute('SELECT count(*) FROM continuous_selection_cache').fetchone()[0], 0)
            finally:
                cached.intent_db.close()
        asyncio.run(exercise())

    def test_template_error_retries_once_and_restart_shared_budget(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        from unittest.mock import patch
        from types import SimpleNamespace
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs):
                return [detail]
            async def get_template(self, key):
                return detail
        context = ProductContext('真实标题', 'long_pants', ('S', 'M'), False, False, 'shop')
        intent_path = Path(self.tmp.name) / 'shared-intents.sqlite3'
        calls = []
        async def fail(payload):
            calls.append(payload)
            raise RuntimeError('模型错误')
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True, intent_path=intent_path)
            candidate = selection().candidates[0]
            with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=candidate):
                result = await cached.adapt(context, fail)
            self.assertEqual(result.reason, 'model_error')
            self.assertEqual(len(calls), 2)
            self.assertEqual(cached.intent_db.execute('SELECT count(*) FROM continuous_selection_intents').fetchone()[0], 2)
            other = ContinuousStore(Path(self.tmp.name) / 'other-queue.sqlite3')
            restarted = CachedTemplateAdapter(Adapter(), other, 'scope', authorize_retry=True, intent_path=intent_path)
            try:
                with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=candidate):
                    await restarted.adapt(context, fail)
                self.assertEqual(len(calls), 2)
            finally:
                restarted.intent_db.close()
                other.close()
                cached.intent_db.close()
        asyncio.run(exercise())

    def test_retry_intent_without_cache_never_issues_new_initial_call(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        from selection_pipeline.delivery_runner import identity
        from selection_pipeline.image_delivery import encoded
        from unittest.mock import patch
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
        key = encoded(context.as_payload())
        retry_id = identity(['scope', key, 1])
        with self.store.db:
            self.store.db.execute("INSERT INTO continuous_selection_intents VALUES(?,'unknown',?)",
                                  (retry_id, encoded({'attempt': 1, 'context': key, 'scope': 'scope'})))
        before = [tuple(row) for row in self.store.db.execute('SELECT * FROM continuous_selection_intents')]
        calls = []
        async def selector(payload):
            calls.append(payload)
            return {'status': 'matched', 'templateId': 'template', 'reason': '匹配'}
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True)
            with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]):
                result = await cached.adapt(context, selector)
            self.assertEqual(result.state, 'not_ready')
            self.assertEqual(calls, [])
            self.assertEqual([tuple(row) for row in self.store.db.execute('SELECT * FROM continuous_selection_intents')], before)
        asyncio.run(exercise())

    def test_existing_initial_intent_does_not_spend_retry_and_reports_reconciliation(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        from selection_pipeline.delivery_runner import identity
        from selection_pipeline.image_delivery import encoded
        from unittest.mock import patch
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
        key = encoded(context.as_payload())
        initial_id = identity(['scope', key, 0])
        with self.store.db:
            self.store.db.execute("INSERT INTO continuous_selection_intents VALUES(?,'unknown',?)",
                                  (initial_id, encoded({'attempt': 0, 'context': key, 'scope': 'scope'})))
        before = [tuple(row) for row in self.store.db.execute('SELECT * FROM continuous_selection_intents')]
        calls = []
        async def selector(payload):
            calls.append(payload)
            return {'status': 'matched', 'templateId': 'template'}
        async def exercise():
            for _ in range(2):
                cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True)
                with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]):
                    result = await cached.adapt(context, selector)
                self.assertEqual(result.reason, 'template_selection_unknown_requires_reconciliation')
                self.assertEqual(result.diagnostic['stage'], 'intent')
                self.assertEqual(result.diagnostic['code'], result.reason)
                self.assertEqual(calls, [])
                self.assertEqual([tuple(row) for row in self.store.db.execute('SELECT * FROM continuous_selection_intents')], before)
        asyncio.run(exercise())

    def test_invalid_selector_response_is_not_retried(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext, model_selector
        from unittest.mock import patch
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        calls = []
        class Model:
            async def ask(self, prompt, payload):
                calls.append(payload)
                return {'invalid': 'secret-body'}
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True)
            context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
            with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]):
                result = await cached.adapt(context, model_selector(Model()))
            self.assertEqual(result.reason, 'invalid_model_selection')
            self.assertEqual(result.diagnostic['stage'], 'selection_parse')
            self.assertEqual(len(calls), 1)
            self.assertEqual(self.store.db.execute('SELECT count(*) FROM continuous_selection_intents').fetchone()[0], 1)
            self.assertEqual(self.store.db.execute('SELECT state FROM continuous_selection_intents').fetchone()[0], 'unknown')
            self.assertNotIn('secret-body', json.dumps(result.diagnostic))
        asyncio.run(exercise())

    def test_template_failure_then_success_preserves_first_unknown(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from selection_pipeline.autoexcel.adapter import ProductContext
        from unittest.mock import patch
        detail = selection().candidates[0].template
        class Adapter:
            async def list_templates(self, **kwargs): return [detail]
            async def get_template(self, key): return detail
        calls = []
        async def selector(payload):
            calls.append(payload)
            if len(calls) == 1: raise TimeoutError('timeout')
            return {'status': 'matched', 'templateId': 'template', 'reason': '匹配'}
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'scope', authorize_retry=True)
            context = ProductContext('标题', 'long_pants', ('S', 'M'), False, False, 'shop')
            with patch('selection_pipeline.autoexcel.adapter._candidate', return_value=selection().candidates[0]):
                result = await cached.adapt(context, selector)
            self.assertEqual(result.state, 'ready')
            self.assertEqual(len(calls), 2)
            states = [r[0] for r in self.store.db.execute('SELECT state FROM continuous_selection_intents ORDER BY rowid')]
            self.assertEqual(states, ['unknown', 'received'])
        asyncio.run(exercise())

    def test_legacy_template_skipped_migrates_once_to_queue_or_exhausted(self):
        candidates, entries = fixtures(1)
        report = {'source_product_key': '1688:0', 'generation': 1, 'reasons': ['template_not_ready']}
        self.store.discover(candidates, [], [report])
        self.assertEqual(self.store.db.execute('SELECT state FROM continuous_products').fetchone()[0], 'skipped')
        self.store.discover(candidates, entries)
        restored = self.store.db.execute('SELECT state,spu FROM continuous_products').fetchone()
        self.assertEqual(tuple(restored), ('queued', 'SPU-0'))
        self.store.discover(candidates, [], excluded_spus={'SPU-0'})
        self.assertEqual(self.store.db.execute('SELECT state FROM continuous_products').fetchone()[0], 'excluded')
        with self.store.db:
            self.store.db.execute("UPDATE continuous_products SET state='skipped',reason='template_not_ready'")
        self.store.discover(candidates, [], [report])
        self.assertEqual(self.store.db.execute('SELECT reason FROM continuous_products').fetchone()[0], 'template_retry_exhausted_or_static')

    def test_inherited_configuration_uses_original_prompt_identity(self):
        from selection_pipeline.continuous_delivery import inherited_configuration
        from selection_pipeline.image_delivery import DeliveryStore
        state = DeliveryStore(Path(self.tmp.name) / 'image.sqlite3')
        try:
            for slot in (1, 2, 3):
                payload = {'provider': 'legacy', 'slot': slot, 'prompt': {'text': '原始提示词', 'version': 'frozen'}, 'blocked_config': []}
                state.db.execute('INSERT INTO image_tasks VALUES(?,?,?,?,?,?,?,?)', (str(slot), json.dumps(payload), 'generated', 'pending', None, None, None, 'now'))
            state.db.commit()
            config = inherited_configuration(state, {'provider': 'legacy', 'blocked_config': ['IMAGE_DELIVERY_PROMPT_1'], 'prompts': {}})
            self.assertEqual(config['blocked_config'], [])
            self.assertTrue(all(p['version'] == 'frozen' for p in config['prompts'].values()))
        finally:
            state.close()

    def test_template_cache_empty_watch_and_restart_zero_extra_llm(self):
        from selection_pipeline.continuous_delivery import CachedTemplateAdapter
        from types import SimpleNamespace
        calls = []
        class Adapter:
            async def adapt(self, context, selector):
                calls.append(context.as_payload())
                return selection()
        context = lambda name: SimpleNamespace(as_payload=lambda: {'source_generation_rule': name, 'shop_id': 'shop'})
        async def exercise():
            cached = CachedTemplateAdapter(Adapter(), self.store, 'server-shop-policy-palette')
            await cached.adapt(context('first'), None)
            await cached.adapt(context('first'), None)
            self.assertEqual(len(calls), 1)
            restarted = CachedTemplateAdapter(Adapter(), self.store, 'server-shop-policy-palette')
            await restarted.adapt(context('first'), None)
            self.assertEqual(len(calls), 1)
            await restarted.adapt(context('new-candidate'), None)
            self.assertEqual(len(calls), 2)
            isolated = CachedTemplateAdapter(Adapter(), self.store, 'other-server-shop-policy')
            await isolated.adapt(context('first'), None)
            self.assertEqual(len(calls), 3)
        asyncio.run(exercise())

    def test_immutable_generation_and_source_evidence(self):
        candidates, entries = fixtures(1)
        self.store.discover(candidates, entries)
        candidates[0]['rules'] = [{'version': 'changed'}]
        entries[0]['product']['spu'] = 'changed'
        self.store.discover(candidates, entries)
        row = self.store.db.execute('SELECT * FROM continuous_products').fetchone()
        self.assertEqual(row['spu'], 'SPU-0')
        self.assertEqual(json.loads(row['evidence'])['rules'], [{'version': 'v11'}])


from test_delivery_runner import RunnerTests


class RetryInterfaceTests(RunnerTests):
    async def test_retry_interface_preserves_unknown_reuses_success_and_is_idempotent(self):
        entry = self.entry()
        unknown = entry['task_ids'][1]
        successful = entry['task_ids'][0]
        await self.images.generate(successful)
        await self.images.upload(successful)
        self.store.begin_generation(unknown)
        before = self.store.task(unknown)
        auth = {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': 'stable-queue'}
        retried = await self.runner.retry_entry(entry, auth)
        self.assertNotEqual(retried['task_ids'], entry['task_ids'])
        self.assertEqual(self.store.task(unknown), before)
        copied = self.store.task(retried['task_ids'][0])
        self.assertEqual(copied['artifact'], self.store.task(successful)['artifact'])
        self.assertEqual(copied['upload_receipt'], self.store.task(successful)['upload_receipt'])
        again = await self.runner.retry_entry(entry, auth)
        self.assertEqual(again['task_ids'], retried['task_ids'])
        self.assertEqual((await self.runner.retry_entry(retried, auth))['task_ids'], retried['task_ids'])
        await self.runner.prepare(retried)
        generations = [call[1] for call in self.images.calls if call[0] == 'generate']
        self.assertNotIn(retried['task_ids'][0], generations)
        self.assertEqual(generations.count(retried['task_ids'][1]), 1)
        self.assertEqual(self.store.task(unknown), before)

    async def test_continuous_queue_calls_real_retry_entry_and_submits_once(self):
        candidate, _ = fixtures(1)
        entry = self.entry()
        entry.update(source_product_key='1688:0', generation=1)
        source = entry['task_ids'][1]
        original = self.images.generate
        calls = Counter()
        async def generate(key):
            calls[key] += 1
            if key == source:
                self.store.begin_generation(key)
                raise RuntimeError('response_unknown')
            return await original(key)
        self.images.generate = generate
        queue = ContinuousStore(self.directory / 'continuous.sqlite3')
        async def discover(store):
            store.discover(candidate, [entry])
        try:
            pipeline = ContinuousDelivery(queue, self.runner, discover, retry_prepare=self.runner.retry_entry, authorize_retry=True)
            await pipeline.run()
            row = queue.db.execute('SELECT * FROM continuous_products').fetchone()
            self.assertEqual(row['attempt'], 1)
            self.assertEqual(row['state'], 'delivered')
            self.assertEqual(self.store.task(source)['generation_status'], 'unknown')
            self.assertEqual(calls[source], 1)
            derived = json.loads(row['entry'])['task_ids'][1]
            self.assertEqual(calls[derived], 1)
            await pipeline.run()
            self.assertEqual(calls[derived], 1)
        finally:
            queue.close()

    async def test_real_executor_retry_sends_exactly_one_new_post_after_restart(self):
        import base64
        from test_image_executor import FakeTransport, Response, picture, response
        from selection_pipeline.image_executor import ImageExecutor
        entry = self.entry()
        for key in entry['task_ids']:
            task = self.store.task(key)
            task['payload'].update(provider='legacy', prompt={'text': '服装展示'})
            with self.store.db:
                self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(task['payload']), key))
        for key in entry['task_ids']:
            if key != entry['task_ids'][1]:
                await self.images.generate(key)
                await self.images.upload(key)
        for key in entry['task_ids']:
            artifact = self.store.task(key)['artifact']
            if artifact:
                Path(artifact).write_bytes(picture())
        unknown = entry['task_ids'][1]
        self.store.begin_generation(unknown)
        auth = {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': 'restart'}
        retried = await self.runner.retry_entry(entry, auth)
        again = await self.runner.retry_entry(entry, auth)
        self.assertEqual(retried['task_ids'], again['task_ids'])
        def handler(method, url, headers, body):
            if method == 'GET':
                return Response(200, picture(), {'Content-Type': 'image/png'})
            return response({'id': 'retry-request', 'data': [{'b64_json': base64.b64encode(picture()).decode()}]})
        env = {'STUDIO_IMAGE_BASE_URL': 'https://generation.test/v1', 'STUDIO_IMAGE_MODEL': 'image-model',
               'STUDIO_IMAGE_API_KEY': 'test', 'IMAGE_DELIVERY_GENERATION_ENABLED': 'true'}
        transport = FakeTransport(handler)
        executor = ImageExecutor(self.store, self.directory, env, transport)
        try:
            await executor.generate(retried['task_ids'][1])
            self.assertEqual(sum(c[0] == 'POST' for c in transport.calls), 1)
            with self.assertRaises(ValueError):
                await executor.generate(retried['task_ids'][1])
            with self.assertRaises(ValueError):
                await self.runner.retry_entry(entry, {**auth, 'queue_id': 'another'})
            self.assertEqual(sum(c[0] == 'POST' for c in transport.calls), 1)
            self.assertEqual(self.store.task(unknown)['generation_status'], 'unknown')
        finally:
            executor.close()

    async def test_upload_unknown_not_found_retries_upload_without_generation(self):
        from selection_pipeline.image_executor import ReceiptStore, Blocked
        entry = self.entry()
        for key in entry['task_ids']:
            await self.images.generate(key)
        unknown = entry['task_ids'][0]
        self.store.begin_upload(unknown)
        receipts = ReceiptStore(self.directory / 'executor.sqlite3')
        self.images.receipts = receipts
        async def missing(key):
            raise Blocked('missing_receipt')
        async def reconcile(key):
            receipts.save(key, 'upload_reconciliation', {'state': 'not_found'})
            raise Blocked('not_found')
        self.images.resume_upload = missing
        self.images.reconcile_upload = reconcile
        try:
            retried = await self.runner.retry_entry(entry, {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': 'upload'})
            task = self.store.task(retried['task_ids'][0])
            self.assertEqual(task['generation_status'], 'generated')
            self.assertEqual(task['upload_status'], 'pending')
            self.assertEqual(self.store.task(unknown)['upload_status'], 'unknown')
            before = len([c for c in self.images.calls if c[0] == 'generate'])
            await self.runner.prepare(retried)
            self.assertEqual(len([c for c in self.images.calls if c[0] == 'generate']), before)
        finally:
            receipts.close()

    async def test_retry_known_remote_id_resumes_before_derivation(self):
        entry = self.entry()
        key = entry['task_ids'][0]
        self.store.begin_generation(key)
        self.store.generation_receipt(key, {'request_id': key})
        retried = await self.runner.retry_entry(entry, {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': 'remote'})
        self.assertIn(('resume_generation', key), self.images.calls)
        self.assertEqual(self.store.task(retried['task_ids'][0])['generation_status'], 'generated')
        self.assertNotIn(('generate', retried['task_ids'][0]), self.images.calls)

    async def test_retry_rejects_changed_provenance_and_second_authorization(self):
        entry = self.entry()
        auth = {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': 'stable'}
        retried = await self.runner.retry_entry(entry, auth)
        with self.assertRaises(ValueError):
            await self.runner.retry_entry(retried, {**auth, 'queue_id': 'other'})
        task = self.store.task(retried['task_ids'][0])
        task['payload']['original_images'] = ['https://changed.test/image']
        with self.store.db:
            self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(task['payload']), task['id']))
        with self.assertRaises(ValueError):
            self.runner.check(retried)


if __name__ == '__main__':
    unittest.main()
