import unittest
from unittest.mock import Mock, AsyncMock, patch

from selection_pipeline.guarded_resume import GuardedStorage, reconcile_running, resume
from selection_pipeline.handlers import SkuHandler, BatchStopError
from selection_pipeline.config import Settings


class GuardTests(unittest.TestCase):
    def test_failure_limit_stops_claims_and_success_resets(self):
        storage = Mock()
        storage.flow_finish.return_value = True
        guarded = GuardedStorage(storage, 2)
        task = {'id': 'one', 'stage': 'sku'}
        guarded.flow_finish(task, error=RuntimeError())
        guarded.flow_finish(task, result={})
        self.assertEqual(guarded.consecutive_failures, 0)
        guarded.flow_finish(task, error=RuntimeError())
        guarded.flow_finish(task, error=RuntimeError())
        self.assertIsNone(guarded.flow_claim('sku', 'batch'))
        storage.flow_claim.assert_not_called()
        self.assertTrue(guarded.guard_stopped)
        guarded.flow_claim('spec', 'batch')
        storage.flow_claim.assert_called_once_with('spec', 'batch')

    def test_non_sku_failure_does_not_change_guard(self):
        guarded = GuardedStorage(Mock(), 1)
        guarded.flow_finish({'id': 'one', 'stage': 'title'}, error=RuntimeError())
        self.assertFalse(guarded.guard_stopped)


class ReconcileTests(unittest.IsolatedAsyncioTestCase):
    def storage(self, checkpoint):
        storage = Mock()
        storage.db.execute.return_value.fetchall.return_value = [{'id': 'local'}]
        storage.flow_task.return_value = {'id': 'local', 'stage': 'sku', 'source': {},
                                          'checkpoint': checkpoint}
        return storage

    async def test_missing_id_blocks_without_network(self):
        handler = Mock()
        result = await reconcile_running(self.storage(None), handler, 'batch')
        self.assertEqual(result['unknown_running'], 1)
        self.assertEqual(result['deferred'][0]['reason'], 'missing_remote_id_no_post')
        handler.assert_not_called()

    async def test_original_remote_id_gets_terminal_failure_no_post(self):
        storage = self.storage({'remote_task_id': 'original'})
        def checkpoint(task_id, value):
            storage.flow_task.return_value['checkpoint'] = value
        storage.checkpoint.side_effect = checkpoint
        handler = SkuHandler()
        handler.request = Mock(return_value={'task_id': 'original', 'status': 'failed',
                                              'error': {'message': 'field_missing'}})
        self.assertEqual((await reconcile_running(storage, handler, 'batch'))['reconciled'], 1)
        handler.request.assert_called_once_with('GET', '/api/v2/sku-tasks/original', None, None)
        self.assertIsInstance(storage.flow_finish.call_args.kwargs['error'], RuntimeError)

    async def test_nonterminal_failure_preserves_running(self):
        storage = self.storage({'remote_task_id': 'original'})
        handler = SkuHandler()
        handler.request = Mock(side_effect=RuntimeError('连接失败'))
        result = await reconcile_running(storage, handler, 'batch')
        self.assertEqual(len(result['deferred']), 1)
        self.assertEqual(result['deferred'][0]['remote_id'], 'original')
        storage.flow_finish.assert_not_called()
        handler.request.assert_called_once_with('GET', '/api/v2/sku-tasks/original', None, None)

    async def test_temporary_failure_continues_other_original_ids(self):
        storage = self.storage({'remote_task_id': 'first'})
        tasks = {name: {'id': name, 'stage': 'sku', 'source': {},
                        'checkpoint': {'remote_task_id': name}} for name in ('first', 'second')}
        storage.db.execute.return_value.fetchall.return_value = [{'id': name} for name in tasks]
        storage.flow_task.side_effect = lambda task_id: tasks[task_id]
        handler = AsyncMock(side_effect=[TimeoutError(), {'result': {}}])
        result = await reconcile_running(storage, handler, 'batch')
        self.assertEqual(result['reconciled'], 1)
        self.assertEqual(result['deferred'][0]['remote_id'], 'first')
        self.assertEqual(handler.await_count, 2)
        storage.flow_finish.assert_called_once_with(tasks['second'], result={'result': {}})
        self.assertEqual(tasks['first']['checkpoint'], {'remote_task_id': 'first'})

    async def test_risk_stops_before_pending_execution(self):
        storage = self.storage({'remote_task_id': 'original'})
        handler = SkuHandler()
        handler.request = Mock(return_value={'status': 'running', 'scheduler': {'state': 'paused'}})
        with patch('selection_pipeline.guarded_resume.configure_http_workers'), patch(
                'selection_pipeline.guarded_resume.sku_handler', return_value=handler), patch(
                'selection_pipeline.guarded_resume.execute_flow', new_callable=AsyncMock) as execute:
            with self.assertRaises(BatchStopError):
                await resume(storage, Mock(), 'batch')
            execute.assert_not_called()
        handler.request.assert_called_once_with('GET', '/api/v2/sku-tasks/original', None, None)
        storage.flow_finish.assert_not_called()

    async def test_deferred_tasks_do_not_block_safe_pending(self):
        storage = self.storage(None)
        with patch('selection_pipeline.guarded_resume.configure_http_workers'), patch(
                'selection_pipeline.guarded_resume.execute_flow', new_callable=AsyncMock, return_value={}) as execute:
            result = await resume(storage, Settings(), 'batch')
            guarded = execute.call_args.args[0]
            self.assertFalse(guarded.guard_stopped)
            self.assertEqual(result['unknown_running'], 1)
            self.assertEqual(len(result['deferred']), 1)


if __name__ == '__main__':
    unittest.main()
