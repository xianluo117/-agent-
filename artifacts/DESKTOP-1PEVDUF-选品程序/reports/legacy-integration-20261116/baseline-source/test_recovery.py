"""精确网络恢复离线事务与禁止重提交回归。"""

import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from selection_pipeline.handlers import SkuHandler
from selection_pipeline.recovery import recover_connections
from selection_pipeline.storage import Storage, database_lock


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'offline.sqlite3'
        self.s = Storage(self.path)
        self.addCleanup(self.s.close)
        self.batch = self.s.flow_enqueue([{'product_id': str(i)} for i in (1, 2, 3)], [])
        self.tasks = []
        for i in (1, 2, 3):
            task = self.s.flow_claim('sku', self.batch)
            remote = 'remote-' + str(i)
            self.s.flow_checkpoint(task['id'], {'remote_task_id': remote,
                                               'raw_response': {'status': 'running'}})
            self.s.flow_finish(task, error=ConnectionError())
            self.tasks.append((task['id'], remote))

    def snapshot(self):
        return {name: [tuple(row) for row in self.s.db.execute('SELECT * FROM ' + name + ' ORDER BY rowid')]
                for name in ('flow_tasks', 'flow_products', 'flow_events', 'flow_outbox')}

    def test_exact_allowlist_preserves_history_checkpoint_and_attempts(self):
        first, second, untouched = self.tasks
        before = self.snapshot()
        statements = []
        self.s.db.set_trace_callback(statements.append)
        report = recover_connections(self.s, self.batch, dict((first, second)))
        self.s.db.set_trace_callback(None)
        self.assertEqual(sum(sql == 'BEGIN IMMEDIATE' for sql in statements), 1)
        self.assertEqual(report['recovered'], 2)
        self.assertFalse(report['network_called'])
        for identity, remote in (first, second):
            task = self.s.flow_task(identity)
            self.assertEqual(task['status'], 'pending')
            self.assertEqual(task['attempts'], 1)
            self.assertEqual(task['checkpoint']['remote_task_id'], remote)
        old = next(row for row in before['flow_tasks'] if row[0] == untouched[0])
        self.assertEqual(tuple(self.s.db.execute('SELECT * FROM flow_tasks WHERE id=?',
                                                (untouched[0],)).fetchone()), old)
        products = self.s.flow_products(self.batch)
        self.assertEqual(sum(p['summary']['state'] == 'in_progress' for p in products), 2)
        events = self.s.db.execute("SELECT data_json FROM flow_events WHERE kind='retry_requested'").fetchall()
        self.assertEqual(len(events), 2)
        self.assertTrue(all(json.loads(r[0])['checkpoint_preserved'] for r in events))
        self.assertEqual(len(self.snapshot()['flow_outbox']) - len(before['flow_outbox']), 4)

    def test_invalid_inputs_and_mismatches_leave_everything_unchanged(self):
        identity, remote = self.tasks[0]
        for batch, mapping in [('', {identity: remote}), (self.batch, {}),
                               ('wrong', {identity: remote}), (self.batch, {identity: 'wrong'}),
                               (self.batch, {'missing': remote})]:
            with self.subTest(batch=batch, mapping=mapping):
                before = self.snapshot()
                with self.assertRaises(ValueError):
                    recover_connections(self.s, batch, mapping)
                self.assertEqual(self.snapshot(), before)

    def test_rejects_old_generation_missing_checkpoint_and_nonconnection(self):
        identity, remote = self.tasks[0]
        for sql, args in [
                ('UPDATE flow_products SET generation=2', ()),
                ('UPDATE flow_tasks SET checkpoint=NULL WHERE id=?', (identity,)),
                ("UPDATE flow_tasks SET error='sku:handler' WHERE id=?", (identity,)),
                ('UPDATE flow_tasks SET checkpoint=? WHERE id=?',
                 (json.dumps({'remote_task_id': remote, 'remote_terminal': True}), identity))]:
            with self.subTest(sql=sql):
                self.s.db.execute('SAVEPOINT fixture')
                self.s.db.execute(sql, args)
                self.s.db.execute('RELEASE fixture')
                before = self.snapshot()
                with self.assertRaises(ValueError):
                    recover_connections(self.s, self.batch, {identity: remote})
                self.assertEqual(self.snapshot(), before)
                self.s.db.execute('UPDATE flow_products SET generation=1')
                self.s.db.execute("UPDATE flow_tasks SET status='failed',error='sku:connection',checkpoint=? WHERE id=?",
                                  (json.dumps({'remote_task_id': remote}), identity))
                self.s.db.commit()

    def test_later_allowlist_mismatch_rolls_back_entire_request(self):
        before = self.snapshot()
        mapping = dict(self.tasks[:2])
        mapping[self.tasks[1][0]] = 'wrong-remote'
        with self.assertRaises(ValueError):
            recover_connections(self.s, self.batch, mapping)
        self.assertEqual(self.snapshot(), before)

    def test_lock_conflict_is_not_bypassed(self):
        before = self.snapshot()
        with database_lock(self.path):
            with self.assertRaises(RuntimeError):
                recover_connections(self.s, self.batch, dict(self.tasks[:1]))
        self.assertEqual(self.snapshot(), before)

    def test_mid_transaction_error_rolls_back_tasks_products_events_and_outbox(self):
        before = self.snapshot()
        real = self.s._flow_outbox
        calls = 0

        def fail_second_product(run, kind, event_id=None):
            nonlocal calls
            if kind == 'product':
                calls += 1
                if calls == 2:
                    raise RuntimeError('离线注入事务故障')
            return real(run, kind, event_id)

        with patch.object(self.s, '_flow_outbox', side_effect=fail_second_product):
            with self.assertRaises(RuntimeError):
                recover_connections(self.s, self.batch, dict(self.tasks[:2]))
        self.assertEqual(self.snapshot(), before)

    def test_successful_original_task_is_immutable(self):
        identity, remote = self.tasks[2]
        self.s.db.execute("UPDATE flow_tasks SET status='succeeded' WHERE id=?", (identity,))
        self.s.db.commit()
        original = tuple(self.s.db.execute('SELECT * FROM flow_tasks WHERE id=?', (identity,)).fetchone())
        with self.assertRaises(ValueError):
            recover_connections(self.s, self.batch, {identity: remote})
        recover_connections(self.s, self.batch, dict(self.tasks[:2]))
        self.assertEqual(tuple(self.s.db.execute('SELECT * FROM flow_tasks WHERE id=?', (identity,)).fetchone()), original)

    def test_resumed_handler_gets_same_remote_id_and_never_posts(self):
        identity, remote = self.tasks[0]
        recover_connections(self.s, self.batch, {identity: remote})
        task = self.s.flow_claim('sku', self.batch)
        self.assertEqual(task['id'], identity)
        body = {'task_id': remote, 'status': 'succeeded', 'result': {
            'status': 'success', 'data': {'product': {'id': '1'}, 'skus': [{'sku_id': 'one'}]}, 'meta': {}}}
        methods = []

        def get_only(method, path, payload=None, idempotency_key=None):
            self.assertEqual(method, 'GET', '恢复不得POST')
            self.assertTrue(path.endswith('/' + remote))
            methods.append(method)
            return body

        handler = SkuHandler()
        with patch.object(handler, 'request', side_effect=get_only):
            result = asyncio.run(handler(task, self.s))
        self.assertEqual(methods, ['GET'])
        self.assertEqual(result['remote_task_id'], remote)
        self.s.flow_finish(task, result)
        self.assertEqual(self.s.flow_task(identity)['status'], 'succeeded')


if __name__ == '__main__':
    unittest.main()
