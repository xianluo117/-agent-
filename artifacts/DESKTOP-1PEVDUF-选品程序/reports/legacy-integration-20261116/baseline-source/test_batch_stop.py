"""批次停止离线回归；仅内存 SQLite 和模拟请求。"""

import asyncio
import errno
import io
import os
import socket
import urllib.error
import json
import threading
import unittest
from unittest.mock import patch

from selection_pipeline.handlers import BatchStopError, SkuHandler, SkuRequestError, SkuHttpError
from selection_pipeline.storage import Storage
from selection_pipeline.workflow import STAGES, run_flow
from selection_pipeline.runner import run
from selection_pipeline import cli


class BatchStopTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.storage = Storage(':memory:')
        self.addCleanup(self.storage.close)

    def enqueue(self, count=5):
        return self.storage.flow_enqueue([
            {'product_id': str(index + 1)} for index in range(count)], [])

    async def test_network_diagnostics_are_safe_and_preserve_remote_state(self):
        cases = [
            (urllib.error.URLError(socket.timeout('SECRET_TOKEN')), 'timeout', None),
            (urllib.error.URLError(ConnectionRefusedError(errno.ECONNREFUSED, 'SECRET_TOKEN')),
             'connection_refused', errno.ECONNREFUSED),
            (OSError(errno.ECONNRESET, 'SECRET_TOKEN'), 'connection', errno.ECONNRESET),
            (urllib.error.URLError('SECRET_TOKEN https://secret.invalid/?key=SECRET_TOKEN'),
             'connection', None),
        ]
        for error, category, number in cases:
            for existing in (False, True):
                with self.subTest(category=category, existing=existing):
                    batch = self.enqueue(1)
                    task = self.storage.flow_claim('sku', batch)
                    task['payload']['product_url'] = 'https://detail.1688.com/offer/1.html'
                    if existing:
                        task['checkpoint'] = {'remote_task_id': 'SECRET_TOKEN',
                                              'raw_response': {'status': 'running'}}
                        self.storage.checkpoint(task['id'], task['checkpoint'])
                    handler = SkuHandler()
                    with patch.dict(os.environ, {'SKU_API_BASE_URL': 'https://example.invalid',
                                                 'SKU_API_KEY': 'SECRET_TOKEN'}), \
                            patch('urllib.request.OpenerDirector.open', side_effect=error):
                        with self.assertRaises(SkuRequestError) as caught:
                            await handler(task, self.storage)
                    saved = self.storage.flow_task(task['id'])
                    diagnostic = saved['checkpoint']['request_error']
                    self.assertEqual(diagnostic['reason_category'], category)
                    self.assertEqual(diagnostic['errno'], number)
                    self.assertEqual(diagnostic['has_remote_id'], existing)
                    self.assertEqual(diagnostic['method'], 'GET' if existing else 'POST')
                    self.assertEqual(diagnostic['route'], '/api/v2/sku-tasks/{remote_id}' if existing
                                     else '/api/v2/sku-tasks')
                    self.assertFalse(diagnostic['remote_terminal'])
                    self.assertNotIn('SECRET_TOKEN', json.dumps(diagnostic) + str(caught.exception))
                    self.assertEqual(saved['status'], 'running')
                    self.assertNotIn('remote_terminal', saved['checkpoint'])
                    if existing:
                        self.assertEqual(saved['checkpoint']['remote_task_id'], 'SECRET_TOKEN')
                        self.assertEqual(saved['checkpoint']['raw_response']['status'], 'running')

    async def test_http_diagnostics_preserve_unknown_submit_and_redact_body(self):
        for status in (503, 401, 403):
            for existing in (False, True):
                for raw in (json.dumps({'code': 'BUSY', 'message': 'SECRET_TOKEN token=OTHER_SECRET ' +
                                       'https://secret.invalid/?key=OTHER_SECRET ' + 'x' * 400,
                                       'private': 'SHOULD_NOT_SAVE'}).encode(), b'<html>SECRET_TOKEN</html>'):
                    batch = self.enqueue(1)
                    task = self.storage.flow_claim('sku', batch)
                    task['payload']['product_url'] = 'https://detail.1688.com/offer/1.html'
                    if existing:
                        task['checkpoint'] = {'remote_task_id': 'original', 'raw_response': {'status': 'queued'}}
                        self.storage.checkpoint(task['id'], task['checkpoint'])
                    error = urllib.error.HTTPError('https://secret.invalid', status, 'SECRET_TOKEN',
                                                   {'server': 'test', 'cf-ray': 'ray-id',
                                                    'x-request-id': 'request-id', 'retry-after': '60'},
                                                   io.BytesIO(raw))
                    with patch.dict(os.environ, {'SKU_API_BASE_URL': 'https://example.invalid',
                                                 'SKU_API_KEY': 'SECRET_TOKEN'}), \
                            patch('urllib.request.OpenerDirector.open', side_effect=error) as request:
                        with self.assertRaises(SkuHttpError):
                            await SkuHandler()(task, self.storage)
                    request.assert_called_once()
                    cp = self.storage.flow_task(task['id'])['checkpoint']
                    diagnostic = cp['request_error']
                    self.assertEqual(diagnostic['status'], status)
                    self.assertEqual(diagnostic['stage'], 'poll' if existing else 'submit')
                    self.assertEqual(diagnostic['has_remote_id'], existing)
                    self.assertEqual(diagnostic['request_id'], 'request-id')
                    self.assertEqual(diagnostic['retry_after'], '60')
                    self.assertFalse(diagnostic['remote_terminal'])
                    evidence = json.dumps(cp)
                    for secret in ('SECRET_TOKEN', 'OTHER_SECRET', 'SHOULD_NOT_SAVE', 'secret.invalid'):
                        self.assertNotIn(secret, evidence)
                    if existing:
                        self.assertEqual(cp['remote_task_id'], 'original')
                        self.assertEqual(cp['raw_response']['status'], 'queued')
                    else:
                        self.assertEqual(cp['submission_outcome'], 'outcome_unknown')
                        self.assertNotIn('remote_task_id', cp)

    async def test_original_get_retries_once_and_keeps_attempt_evidence(self):
        for succeeds in (False, True):
            batch = self.enqueue(1)
            task = self.storage.flow_claim('sku', batch)
            task['payload']['product_url'] = 'https://detail.1688.com/offer/1.html'
            task['checkpoint'] = {'remote_task_id': 'original', 'raw_response': {'status': 'queued'}}
            self.storage.checkpoint(task['id'], task['checkpoint'])
            error = SkuRequestError(TimeoutError('SECRET'), 'GET', '/ignored?key=SECRET')
            handler = SkuHandler()
            responses = [error, self.success_response() if succeeds else error]
            with patch.object(handler, 'request', side_effect=responses) as request:
                if succeeds:
                    result = await handler(task, self.storage)
                    self.assertEqual(result['remote_task_id'], 'original')
                else:
                    with self.assertRaises(SkuRequestError):
                        await handler(task, self.storage)
            self.assertEqual(request.call_count, 2)
            self.assertTrue(all(call.args == ('GET', '/api/v2/sku-tasks/original', None, None)
                                for call in request.call_args_list))
            cp = self.storage.flow_task(task['id'])['checkpoint']
            self.assertEqual(cp['remote_task_id'], 'original')
            self.assertEqual([item['retry_count'] for item in cp['request_errors']],
                             [0] if succeeds else [0, 1])
            self.assertNotIn('SECRET', json.dumps(cp))
            if succeeds:
                self.assertTrue(cp['remote_terminal'])
                self.assertEqual(cp['request_retry_count'], 1)
            else:
                self.assertNotIn('remote_terminal', cp)
                self.assertEqual(cp['raw_response']['status'], 'queued')

    async def test_auth_risk_and_terminal_gets_are_never_retried(self):
        cases = [RuntimeError('SKU HTTP 请求失败，状态码 401'),
                 RuntimeError('SKU HTTP 请求失败，状态码 403'),
                 {'status': 'running', 'code': 'RISK_CONTROL'},
                 {'status': 'running', 'scheduler': {'state': 'paused'}},
                 {'status': 'failed'}]
        for response in cases:
            batch = self.enqueue(1)
            task = self.storage.flow_claim('sku', batch)
            task['checkpoint'] = {'remote_task_id': 'original'}
            self.storage.checkpoint(task['id'], task['checkpoint'])
            handler = SkuHandler()
            with patch.object(handler, 'request', side_effect=[response]) as request:
                with self.assertRaises(RuntimeError):
                    await handler(task, self.storage)
            request.assert_called_once_with('GET', '/api/v2/sku-tasks/original', None, None)

    async def test_stop_preserves_success_pending_and_checkpoints(self):
        batch = self.enqueue()
        started = asyncio.Event()
        cancelled = []

        async def handler(task, storage):
            product = task['payload']['product_id']
            storage.checkpoint(task['id'], {'remote_task_id': 'remote-' + product})
            if product == '1':
                return {'decision': 'pass'}
            if product == '2':
                await started.wait()
                raise BatchStopError('unsupported_encoding')
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancelled.append(task['id'])
                raise

        counts = await run_flow(self.storage, dict.fromkeys(STAGES, handler),
                                concurrency=3, batch_id=batch)
        self.assertTrue(counts['stopped'])
        self.assertEqual(counts['stop_reason'], 'unsupported_encoding')
        self.assertEqual(counts['failed'], 0)
        self.assertEqual(counts['succeeded'], 1)
        rows = list(self.storage.db.execute('SELECT * FROM flow_tasks ORDER BY rowid'))
        self.assertEqual([row['status'] for row in rows],
                         ['succeeded', 'running', 'running', 'pending', 'pending', 'pending'])
        self.assertEqual(len(cancelled), 1)
        self.assertTrue(all(row['checkpoint'] for row in rows[:3]))
        self.assertEqual(self.storage.flow_products(batch)[1]['summary']['state'], 'in_progress')
        before = dict(rows[0])
        self.storage.flow_finish(rows[0]['id'], error='不能覆盖')
        after = dict(self.storage.db.execute('SELECT * FROM flow_tasks WHERE id=?',
                                            (rows[0]['id'],)).fetchone())
        self.assertEqual(before, after)

    async def test_sku_stop_on_submit_and_get_even_when_failed(self):
        responses = [
            ({'status': 'failed', 'result': {'meta': {'reason': 'unsupported_encoding'}}},
             'unsupported_encoding'),
            ({'status': 'running', 'scheduler': {'status': 'paused'}}, 'scheduler_paused'),
            ({'status': 'running', 'scheduler': {'state': 'paused'}}, 'scheduler_paused'),
            ({'status': 'running', 'scheduler': {'state': 'paused', 'status': 'normal'}},
             'scheduler_paused'),
            ({'status': 'running', 'scheduler': {'state': 'normal', 'status': 'paused'}},
             'scheduler_paused'),
            ({'status': 'failed', 'code': 'RISK_CONTROL'}, 'RISK_CONTROL'),
        ]
        for body, reason in responses:
            for existing in (False, True):
                with self.subTest(reason=reason, existing=existing):
                    batch = self.enqueue(1)
                    task = self.storage.flow_claim('sku', batch)
                    if existing:
                        task['checkpoint'] = {'remote_task_id': 'remote'}
                        self.storage.checkpoint(task['id'], task['checkpoint'])
                    response = {**body, 'task_id': 'remote'}
                    handler = SkuHandler()
                    with patch.object(handler, 'request', return_value=response) as request:
                        with self.assertRaises(BatchStopError) as caught:
                            await handler(task, self.storage)
                    self.assertEqual(caught.exception.reason, reason)
                    self.assertEqual(request.call_count, 1)
                    self.assertEqual(request.call_args.args[0], 'GET' if existing else 'POST')
                    saved = self.storage.flow_task(task['id'])
                    self.assertEqual(saved['status'], 'running')
                    self.assertEqual(saved['checkpoint']['batch_stop_reason'], reason)
                    self.assertEqual(saved['checkpoint']['remote_task_id'], 'remote')
                    task['checkpoint'] = saved['checkpoint']
                    if body['status'] == 'failed':
                        with patch.object(handler, 'request', side_effect=AssertionError('禁止联网')) as retry:
                            with self.assertRaises(RuntimeError) as recovered:
                                await handler(task, self.storage)
                        self.assertNotIsInstance(recovered.exception, BatchStopError)
                        retry.assert_not_called()
                    else:
                        with patch.object(handler, 'request', return_value=response) as retry:
                            with self.assertRaises(BatchStopError):
                                await handler(task, self.storage)
                        retry.assert_called_once_with('GET', '/api/v2/sku-tasks/remote', None, None)

    def test_scheduler_normal_and_ambiguous_signals_do_not_stop(self):
        for scheduler in ({'state': 'normal'}, {'status': 'normal'},
                          {'state': 'normal', 'status': 'normal'},
                          {'state': 'pausing'}, {'state': 'PAUSED'},
                          {'state': None}, {'state': {'status': 'paused'}},
                          {}, None):
            with self.subTest(scheduler=scheduler):
                self.assertIsNone(SkuHandler.stop_reason(
                    {'status': 'running', 'scheduler': scheduler}))
        self.assertIsNone(SkuHandler.stop_reason({'status': 'paused'}))

    def test_scheduler_state_preserves_existing_risk_signal_priority(self):
        self.assertEqual(SkuHandler.stop_reason({
            'status': 'running', 'code': 'RISK_CONTROL',
            'scheduler': {'state': 'paused'}}), 'RISK_CONTROL')

    def success_response(self):
        return {'status': 'succeeded', 'result': {
            'status': 'success', 'meta': {},
            'data': {'product': {'id': '1'}, 'skus': [{'id': 'sku-1'}]}}}

    async def test_old_stop_resumes_with_latest_normal_get(self):
        for reason in ('scheduler_paused', 'RISK_CONTROL', 'unsupported_encoding', None):
            with self.subTest(reason=reason):
                batch = self.enqueue(1)
                task = self.storage.flow_claim('sku', batch)
                task['payload']['product_url'] = 'https://detail.1688.com/offer/1.html'
                task['checkpoint'] = {
                    'remote_task_id': 'original/id',
                    'raw_response': {'status': 'running', 'scheduler': 'paused'}}
                if reason:
                    task['checkpoint']['batch_stop_reason'] = reason
                handler = SkuHandler()
                with patch.object(handler, 'request', return_value=self.success_response()) as request:
                    result = await handler(task, self.storage)
                request.assert_called_once_with('GET', '/api/v2/sku-tasks/original%2Fid', None, None)
                self.assertEqual(result['remote_task_id'], 'original/id')
                self.assertNotIn('batch_stop_reason', self.storage.flow_task(task['id'])['checkpoint'])

    async def test_old_terminal_failure_does_not_stop_batch(self):
        for state in ('failed', 'cancelled'):
            for reason in ('scheduler_paused', 'unsupported_encoding', 'RISK_CONTROL'):
                with self.subTest(state=state, reason=reason):
                    batch = self.enqueue(2)
                    task = self.storage.flow_claim('sku', batch)
                    self.storage.checkpoint(task['id'], {
                        'remote_task_id': 'old-id', 'remote_terminal': True,
                        'remote_status': state, 'batch_stop_reason': reason,
                        'raw_response': {'status': state, 'scheduler': 'paused',
                                         'result': {'meta': {'reason': 'unsupported_encoding'}}}})
                    self.storage.flow_recover()
                    seen = []
                    sku = SkuHandler()

                    async def handler(task, storage):
                        seen.append(task['payload']['product_id'])
                        if task.get('checkpoint'):
                            return await sku(task, storage)
                        raise RuntimeError('普通技术失败')

                    with patch.object(sku, 'request', side_effect=AssertionError('禁止联网')) as request:
                        counts = await run_flow(self.storage, dict.fromkeys(STAGES, handler),
                                                concurrency=1, batch_id=batch)
                    request.assert_not_called()
                    self.assertEqual(seen, ['1', '2'])
                    self.assertEqual(counts['failed'], 2)
                    self.assertFalse(counts.get('stopped'))

    async def test_success_snapshot_reused_despite_historical_stop(self):
        for reason in ('scheduler paused', 'RISK_CONTROL', None):
            with self.subTest(reason=reason):
                batch = self.enqueue(1)
                task = self.storage.flow_claim('sku', batch)
                task['payload']['product_url'] = 'https://detail.1688.com/offer/1.html'
                snapshot = self.success_response()
                snapshot['scheduler'] = {'status': 'paused'}
                if reason:
                    snapshot['result']['meta']['reason'] = reason
                task['checkpoint'] = {
                    'remote_task_id': 'saved-id', 'remote_terminal': True,
                    'remote_status': 'succeeded', 'batch_stop_reason': 'scheduler_paused',
                    'raw_response': snapshot}
                handler = SkuHandler()
                with patch.object(handler, 'request', side_effect=AssertionError('禁止联网')) as request:
                    result = await handler(task, self.storage)
                request.assert_not_called()
                self.assertEqual(result['raw_response'], snapshot)

    async def test_unsupported_encoding_success_snapshot_is_ordinary_failure(self):
        batch = self.enqueue(1)
        task = self.storage.flow_claim('sku', batch)
        snapshot = self.success_response()
        snapshot['result']['meta']['reason'] = 'unsupported_encoding'
        task['checkpoint'] = {'remote_task_id': 'saved-id', 'remote_terminal': True,
                              'remote_status': 'succeeded', 'raw_response': snapshot,
                              'batch_stop_reason': 'unsupported_encoding'}
        handler = SkuHandler()
        with patch.object(handler, 'request', side_effect=AssertionError('禁止联网')) as request:
            with self.assertRaises(RuntimeError) as caught:
                await handler(task, self.storage)
        self.assertNotIsInstance(caught.exception, BatchStopError)
        request.assert_not_called()

    async def test_stop_without_remote_id_blocks_without_post(self):
        for checkpoint in ({'batch_stop_reason': 'scheduler_paused'},
                           {'raw_response': {'status': 'running', 'scheduler': 'paused'}}):
            with self.subTest(checkpoint=checkpoint):
                batch = self.enqueue(1)
                task = self.storage.flow_claim('sku', batch)
                task['checkpoint'] = checkpoint
                handler = SkuHandler()
                with patch.object(handler, 'request', side_effect=AssertionError('禁止联网')) as request:
                    with self.assertRaises(BatchStopError):
                        await handler(task, self.storage)
                request.assert_not_called()

    async def test_cancel_post_drains_and_saves_remote_id(self):
        batch = self.enqueue(1)
        task = self.storage.flow_claim('sku', batch)
        entered = threading.Event()
        release = threading.Event()
        handler = SkuHandler()

        def request(*args):
            entered.set()
            if not release.wait(5):
                raise AssertionError('模拟请求未释放')
            return {'task_id': 'remote-created', 'status': 'queued'}

        with patch.object(handler, 'request', side_effect=request):
            running = asyncio.create_task(handler(task, self.storage))
            self.assertTrue(await asyncio.to_thread(entered.wait, 5))
            running.cancel()
            await asyncio.sleep(0)
            release.set()
            with self.assertRaises(asyncio.CancelledError):
                await running
        saved = self.storage.flow_task(task['id'])
        self.assertEqual(saved['status'], 'running')
        self.assertEqual(saved['checkpoint']['remote_task_id'], 'remote-created')

    async def test_flow_stop_waits_for_inflight_post_receipt(self):
        batch = self.enqueue(3)
        entered = threading.Event()
        release = threading.Event()
        sku = SkuHandler()

        def request(*args):
            entered.set()
            if not release.wait(5):
                raise AssertionError('模拟提交未释放')
            return {'task_id': 'inflight-remote', 'status': 'queued'}

        async def handler(task, storage):
            if task['payload']['product_id'] == '1':
                self.assertTrue(await asyncio.to_thread(entered.wait, 5))
                asyncio.get_running_loop().call_soon(release.set)
                raise BatchStopError('scheduler_paused')
            return await sku(task, storage)

        with patch.object(sku, 'request', side_effect=request) as request_mock:
            counts = await run_flow(self.storage, dict.fromkeys(STAGES, handler),
                                    concurrency=2, batch_id=batch)
        self.assertTrue(counts['stopped'])
        self.assertEqual(request_mock.call_count, 1)
        rows = list(self.storage.db.execute('SELECT * FROM flow_tasks ORDER BY rowid'))
        self.assertEqual([row['status'] for row in rows], ['running', 'running', 'pending'])
        self.assertEqual(json.loads(rows[1]['checkpoint'])['remote_task_id'], 'inflight-remote')

    async def test_ordinary_failure_does_not_stop_batch(self):
        batch = self.enqueue(2)

        async def failed(task, storage):
            raise ConnectionError('敏感正文不得保存')

        counts = await run_flow(self.storage, dict.fromkeys(STAGES, failed),
                                concurrency=1, batch_id=batch)
        self.assertEqual(counts['failed'], 2)
        self.assertFalse(counts.get('stopped'))
        errors = [row[0] for row in self.storage.db.execute('SELECT error FROM flow_tasks')]
        self.assertEqual(errors, ['sku:connection', 'sku:connection'])

    async def test_legacy_executor_does_not_swallow_stop(self):
        batch = self.storage.enqueue([{}, {}, {}], ['sku'])

        async def stop(task, storage):
            storage.checkpoint(task['id'], {'remote_task_id': 'remote'})
            raise BatchStopError('RISK_CONTROL')

        counts = await run(self.storage, 'sku', batch_id=batch, concurrency=1, handler=stop)
        self.assertTrue(counts['stopped'])
        self.assertEqual(counts['failed'], 0)
        self.assertEqual([row[0] for row in self.storage.db.execute('SELECT status FROM tasks ORDER BY rowid')],
                         ['running', 'pending', 'pending'])

    def test_cli_stop_exit_code_and_safe_output(self):
        async def stopped(*args):
            return {'failed': 0, 'stopped': True, 'stop_reason': 'RISK_CONTROL'}

        args = cli.parser().parse_args(['--db', ':memory:', 'flow-run', '--batch', 'mock'])
        with patch.object(cli, 'execute_flow', side_effect=stopped), patch('builtins.print') as output:
            self.assertEqual(cli.execute(args), 2)
        result = json.loads(output.call_args.args[0])
        self.assertEqual(result['stop_reason'], 'RISK_CONTROL')


if __name__ == '__main__':
    unittest.main()
