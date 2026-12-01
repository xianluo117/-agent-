"""独立执行器离线测试；所有HTTP均为注入假传输。"""
import asyncio
import base64
import io
import json
import sqlite3
from pathlib import Path
from contextlib import closing
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from selection_pipeline.image_delivery import DeliveryStore, encoded, now
from selection_pipeline.image_executor import Blocked, ImageExecutor, RequestUnknown, Response, inspect_image, validate_colors


def picture():
    stream = io.BytesIO()
    Image.new('RGB', (24, 32), 'blue').save(stream, format='PNG')
    return stream.getvalue()


class FakeTransport:
    def __init__(self, handler):
        self.handler = handler
        self.calls = []

    def request(self, method, url, headers, body, timeout, limit):
        self.calls.append((method, url, headers, body))
        return self.handler(method, url, headers, body)


def response(value, status=200):
    return Response(status, json.dumps(value).encode(), {})


class TransportHeaderTests(unittest.TestCase):
    def test_real_transport_sets_application_user_agent_without_mutating_headers(self):
        from unittest.mock import MagicMock, patch
        from selection_pipeline.config import HTTP_USER_AGENT
        from selection_pipeline.image_executor import HttpTransport
        for supplied in ({'Authorization': 'Bearer test-only'}, {'user-agent': 'Python-default'}):
            headers = dict(supplied)
            response = MagicMock()
            response.__enter__.return_value = response
            response.read.return_value = b'ok'
            response.code = 200
            response.headers = {}
            opener = MagicMock()
            opener.open.return_value = response
            with patch('selection_pipeline.image_executor.urllib.request.build_opener', return_value=opener):
                result = HttpTransport().request('GET', 'https://example.test/api/auth/me', headers, None, 5, 100)
            request = opener.open.call_args.args[0]
            self.assertEqual(request.get_header('User-agent'), HTTP_USER_AGENT)
            self.assertEqual(headers, supplied)
            self.assertEqual(result.status, 200)


class ExecutorTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.store = DeliveryStore(self.directory / 'delivery.sqlite3')
        self.executors = []
        self.env = {'STUDIO_IMAGE_BASE_URL': 'https://generation.test/v1', 'STUDIO_IMAGE_MODEL': 'image-model',
                    'STUDIO_IMAGE_API_KEY': '测试密钥不应出现在错误中', 'IMAGE_DELIVERY_GENERATION_ENABLED': 'true',
                    'IMAGE_DELIVERY_GENERATION_CONCURRENCY': '2', 'IMAGE_DELIVERY_UPLOAD_CONCURRENCY': '2',
                    'IMAGEHOST_BASE_URL': 'https://host.test', 'IMAGEHOST_USERNAME': 'user', 'IMAGEHOST_PASSWORD': 'password'}

    async def asyncTearDown(self):
        for executor in self.executors:
            executor.close()
        self.store.close()
        self.temp.cleanup()

    def task(self, identifier='one', slot=1, parent=None):
        payload = {'provider': 'legacy', 'slot': slot, 'depends_on': parent, 'product_key': 'platform:sku',
                   'generation': 3, 'color': {'color_option_id': 'blue'}, 'prompt': {'text': '展示服装产品细节'},
                   'original_images': ['https://source.test/image'], 'blocked_config': [], 'blocked_data': []}
        with self.store.db:
            self.store.db.execute('INSERT INTO image_tasks(id,payload_json,generation_status,updated_at) VALUES(?,?,?,?)',
                                  (identifier, encoded(payload), 'planned', now()))
        return identifier

    def executor(self, handler, env=None):
        transport = FakeTransport(handler)
        executor = ImageExecutor(self.store, self.directory, self.env if env is None else env, transport)
        self.executors.append(executor)
        return executor, transport

    async def test_color_uses_existing_vision_chat_config_without_image_key(self):
        env = {**self.env, 'VISION_API_BASE_URL': 'https://vision.test/v1',
               'VISION_MODEL': 'vision-model', 'VISION_API_KEY': 'vision-key'}
        def handler(method, url, headers, body):
            if method == 'GET':
                return Response(200, picture(), {'Content-Type': 'image/png'})
            self.assertEqual(url, 'https://vision.test/v1/chat/completions')
            self.assertEqual(headers['Authorization'], 'Bearer vision-key')
            self.assertEqual(json.loads(body)['model'], 'vision-model')
            return response({'choices': [{'message': {'content': '[{"id":"c","color":"蓝色"}]'}}]})
        executor, _ = self.executor(handler, env)
        self.assertEqual(await executor.match_colors('下装', [{'id': 'c', 'color': '蓝色',
                         'images': ['https://source.test/image']}], ['蓝色']), {'c': '蓝色'})

    def generation_handler(self, method, url, headers, body):
        if method == 'GET':
            return Response(200, picture(), {'Content-Type': 'image/png'})
        value = json.loads(body)
        self.assertEqual(value['size'], '1536x2048')
        return response({'id': 'real-request-id', 'data': [{'b64_json': base64.b64encode(picture()).decode()}]})

    async def test_generation_write_confirmation_is_persistent_without_probe_deletion(self):
        executor, transport = self.executor(self.generation_handler)
        with patch.object(Path, 'unlink', side_effect=AssertionError('禁止删除写探针')):
            await executor.generate(self.task('first'))
            await executor.generate(self.task('second'))
        records = [json.loads(line) for line in
                   (self.directory / 'generation-write-confirmations.jsonl').read_text(encoding='utf-8').splitlines()]
        self.assertEqual([r['task_id'] for r in records], ['first', 'second'])
        self.assertEqual(len(list(self.directory.glob('.write-check-*'))), 0)
        self.assertEqual(sum(c[0] == 'POST' for c in transport.calls), 2)

    async def test_success_and_no_regeneration(self):
        task = self.task()
        executor, transport = self.executor(self.generation_handler)
        await executor.generate(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'generated')
        self.assertTrue(Path(self.store.task(task)['artifact']).is_file())
        with self.assertRaises(Blocked):
            await executor.generate(task)
        self.assertEqual(sum(x[0] == 'POST' for x in transport.calls), 1)

    async def test_timeout_unknown_and_redacted_no_resend(self):
        task = self.task()
        observed = []
        def handler(method, url, headers, body):
            if method == 'GET':
                return Response(200, picture(), {})
            with closing(sqlite3.connect(self.directory / 'delivery.sqlite3')) as db:
                status = db.execute('SELECT generation_status FROM image_tasks WHERE id=?', (task,)).fetchone()[0]
            observed.append(status)
            raise TimeoutError(self.env['STUDIO_IMAGE_API_KEY'] + url)
        executor, transport = self.executor(handler)
        with self.assertRaises(RequestUnknown) as caught:
            await executor.generate(task)
        self.assertEqual(observed, ['unknown'])
        self.assertNotIn(self.env['STUDIO_IMAGE_API_KEY'], str(caught.exception))
        self.assertNotIn('https://', str(caught.exception))
        self.assertEqual(self.store.task(task)['generation_status'], 'unknown')
        with self.assertRaises(Blocked):
            await executor.generate(task)
        self.assertEqual(sum(x[0] == 'POST' for x in transport.calls), 1)

    async def test_parent_dependency_uses_generated_image(self):
        self.task('parent')
        self.task('child', 2, 'parent')
        executor, transport = self.executor(self.generation_handler)
        with self.assertRaises(Blocked):
            await executor.generate('child')
        self.assertEqual(len(transport.calls), 0)
        await executor.generate('parent')
        await executor.generate('child')
        self.assertEqual(sum(x[0] == 'GET' for x in transport.calls), 1)
        self.assertEqual(self.store.task('child')['generation_status'], 'generated')

    async def test_download_failure_preserves_submitted_receipt(self):
        task = self.task()
        def handler(method, url, headers, body):
            if url.endswith('/image'):
                return Response(200, picture(), {})
            if method == 'POST':
                return response({'id': 'upstream-id', 'data': [{'url': 'https://result.test/fail'}]})
            raise TimeoutError('下载超时')
        executor, transport = self.executor(handler)
        with self.assertRaises(RequestUnknown):
            await executor.generate(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'submitted')
        with self.assertRaises(Blocked):
            await executor.generate(task)
        self.assertEqual(sum(x[0] == 'POST' for x in transport.calls), 1)

    async def test_upload_failure_does_not_regenerate_or_resubmit(self):
        task = self.task()
        generator, _ = self.executor(self.generation_handler)
        await generator.generate(task)
        def handler(method, url, headers, body):
            if url.endswith('/login'):
                return response({'access_token': 'token'})
            if url.endswith('/me'):
                return response({'employee_id': 'employee'})
            raise TimeoutError('上传结果未知')
        uploader, transport = self.executor(handler)
        with self.assertRaises(RequestUnknown):
            await uploader.upload(task)
        self.assertEqual(self.store.task(task)['upload_status'], 'unknown')
        self.assertEqual(self.store.task(task)['generation_status'], 'generated')
        with self.assertRaises(Blocked):
            await uploader.upload(task)
        with self.assertRaises(Blocked):
            await uploader.generate(task)
        self.assertEqual(sum('/images/upload' in x[1] for x in transport.calls), 1)

    async def test_real_host_contract_success(self):
        task = self.task()
        generator, _ = self.executor(self.generation_handler)
        await generator.generate(task)
        filenames = []
        def handler(method, url, headers, body):
            if url.endswith('/login'):
                self.assertIn(b'username=user', body)
                return response({'access_token': 'token'})
            if url.endswith('/me'):
                return response({'employee_id': 'employee'})
            if url.endswith('/upload'):
                name = body.split(b'filename="')[1].split(b'"')[0].decode()
                filenames.append(name)
                return response({'results': [{'filename': name, 'success': True, 'image': {'id': 42, 'original_filename': name}}]})
            return response({'status': 'completed', 'current_revision': 'rev1', 'original_filename': filenames[0]})
        uploader, _ = self.executor(handler)
        await uploader.upload(task)
        state = self.store.task(task)
        self.assertEqual(state['upload_status'], 'uploaded')
        self.assertIn('/processed?rev=rev1', json.loads(state['upload_receipt'])['url'])

    async def test_explicit_imagehost_sku_preserves_frozen_product_identity(self):
        task = self.task()
        generator, _ = self.executor(self.generation_handler)
        await generator.generate(task)
        frozen = self.store.task(task)['payload']
        filenames = []
        sku = 'INT-1688-1000200850387'
        def handler(method, url, headers, body):
            if url.endswith('/login'):
                return response({'access_token': 'token'})
            if url.endswith('/me'):
                return response({'employee_id': 'employee'})
            if url.endswith('/upload'):
                self.assertIn(('name="sku"\r\n\r\n' + sku + '\r\n').encode(), body)
                self.assertIn(b'name="min_short_side_px"\r\n\r\n1500\r\n', body)
                name = body.split(b'filename="')[1].split(b'"')[0].decode()
                filenames.append(name)
                return response({'results': [{'filename': name, 'success': True, 'image': {'id': 42, 'original_filename': name}}]})
            return response({'status': 'completed', 'current_revision': 'rev1', 'original_filename': filenames[0]})
        uploader, transport = self.executor(handler)
        await uploader.upload(task, imagehost_sku=sku)
        self.assertEqual(self.store.task(task)['payload'], frozen)
        self.assertEqual(uploader.receipts.load(task, 'upload')['sku'], sku)
        self.assertIn('/' + sku + '/', json.loads(self.store.task(task)['upload_receipt'])['url'])
        self.assertEqual(sum(call[1].endswith('/upload') for call in transport.calls), 1)

    async def test_invalid_explicit_imagehost_sku_blocks_before_network(self):
        task = self.task()
        generator, _ = self.executor(self.generation_handler)
        await generator.generate(task)
        uploader, transport = self.executor(lambda *args: self.fail('无效商品标识不得请求网络'))
        for sku in ('', ' ', 'sku\r\nx', 42):
            with self.assertRaises(Blocked):
                await uploader.upload(task, imagehost_sku=sku)
        self.assertEqual(transport.calls, [])
        self.assertEqual(self.store.task(task)['upload_status'], 'pending')

    async def test_gemini_protocol(self):
        task = self.task()
        payload = self.store.task(task)['payload']
        payload['provider'] = 'gemini'
        with self.store.db:
            self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (encoded(payload), task))
        env = dict(self.env, STUDIO_GEMINI_BASE_URL='https://gemini.test/v1beta', STUDIO_GEMINI_MODEL='gemini-image', STUDIO_GEMINI_API_KEY='key')
        def handler(method, url, headers, body):
            if method == 'GET':
                return Response(200, picture(), {})
            self.assertTrue(url.endswith('/models/gemini-image:generateContent'))
            self.assertIn('x-goog-api-key', headers)
            self.assertEqual(json.loads(body)['generationConfig']['responseModalities'], ['IMAGE'])
            return response({'responseId': 'gemini-request', 'candidates': [{'content': {'parts': [
                {'inlineData': {'mimeType': 'image/png', 'data': base64.b64encode(picture()).decode()}}]}}]})
        executor, _ = self.executor(handler, env)
        await executor.generate(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'generated')

    async def test_missing_request_id_stays_unknown(self):
        task = self.task()
        def handler(method, url, headers, body):
            return Response(200, picture(), {}) if method == 'GET' else response({'data': [{'b64_json': base64.b64encode(picture()).decode()}]})
        executor, _ = self.executor(handler)
        with self.assertRaises(RequestUnknown):
            await executor.generate(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'unknown')

    async def test_invalid_image_before_submission(self):
        task = self.task()
        executor, transport = self.executor(lambda *args: Response(200, b'<html>not image</html>', {}))
        with self.assertRaises(Blocked):
            await executor.generate(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'planned')
        self.assertEqual(sum(x[0] == 'POST' for x in transport.calls), 0)

    async def test_configuration_no_fixed_concurrency_cap(self):
        executor, _ = self.executor(lambda *args: None, dict(self.env, IMAGE_DELIVERY_GENERATION_CONCURRENCY='129'))
        self.assertEqual(executor.generation_pool._max_workers, 129)
        with self.assertRaises(Blocked):
            ImageExecutor(self.store, self.directory, dict(self.env, IMAGE_DELIVERY_UPLOAD_CONCURRENCY='0'))

    async def test_color_mapping_blocked_instead_of_merging(self):
        with self.assertRaises(Blocked):
            validate_colors('[{"id":"a","color":"蓝"},{"id":"b","color":"蓝"}]', ['a', 'b'], ['蓝', '黑'])
        with self.assertRaises(Blocked):
            validate_colors('[]', ['a'], ['蓝'])
        self.assertEqual(validate_colors('[{"id":"a","color":"蓝"}]', ['a'], ['蓝']), {'a': '蓝'})

    async def test_concurrent_same_task_submits_once(self):
        task = self.task()
        executor, transport = self.executor(self.generation_handler)
        results = await asyncio.gather(executor.generate(task), executor.generate(task), return_exceptions=True)
        self.assertEqual(sum(isinstance(value, dict) for value in results), 1)
        self.assertEqual(sum(x[0] == 'POST' for x in transport.calls), 1)

    async def test_color_http_protocol_and_conflict_blocking(self):
        env = dict(self.env, STUDIO_COLOR_LLM_BASE_URL='https://color.test/v1',
                   STUDIO_COLOR_LLM_MODEL='vision-model', STUDIO_COLOR_LLM_API_KEY='color-key')
        def handler(method, url, headers, body):
            if method == 'GET':
                return Response(200, picture(), {})
            self.assertTrue(url.endswith('/chat/completions'))
            request = json.loads(body)
            self.assertEqual(request['model'], 'vision-model')
            self.assertEqual(request['messages'][1]['content'][-1]['type'], 'image_url')
            return response({'choices': [{'message': {'content': '[{"id":"a","color":"蓝"},{"id":"b","color":"蓝"}]'}}]})
        executor, _ = self.executor(handler, env)
        with self.assertRaises(Blocked):
            await executor.match_colors('下装', [{'id': 'a', 'color': '浅蓝', 'images': ['https://source.test/a']},
                                                {'id': 'b', 'color': '深蓝', 'images': ['https://source.test/b']}], ['蓝', '黑'])

    async def test_generation_resume_after_restart_has_zero_post(self):
        task = self.task()
        def first(method, url, headers, body):
            if method == 'POST':
                return response({'id': 'persistent-id', 'data': [{'url': 'https://result.test/generated'}]})
            if url.endswith('/image'):
                return Response(200, picture(), {})
            raise TimeoutError('下载中断')
        executor, transport = self.executor(first)
        with self.assertRaises(RequestUnknown):
            await executor.generate(task)
        self.assertEqual(sum(call[0] == 'POST' for call in transport.calls), 1)
        executor.close()
        self.executors.remove(executor)
        self.store.close()
        self.store = DeliveryStore(self.directory / 'delivery.sqlite3')
        def resumed(method, url, headers, body):
            self.assertEqual(method, 'GET')
            return Response(200, picture(), {})
        executor, transport = self.executor(resumed)
        await executor.resume_generation(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'generated')
        self.assertEqual([call[0] for call in transport.calls], ['GET'])

    async def test_upload_resume_after_restart_has_zero_post(self):
        task = self.task()
        generator, _ = self.executor(self.generation_handler)
        await generator.generate(task)
        names = []
        def first(method, url, headers, body):
            if url.endswith('/login'):
                return response({'access_token': 'must-not-persist'})
            if url.endswith('/me'):
                return response({'employee_id': 'employee'})
            if url.endswith('/upload'):
                name = body.split(b'filename="')[1].split(b'"')[0].decode()
                names.append(name)
                return response({'results': [{'filename': name, 'success': True, 'image': {'id': 9, 'original_filename': name}}]})
            raise TimeoutError('轮询中断')
        uploader, transport = self.executor(first)
        with self.assertRaises(RequestUnknown):
            await uploader.upload(task)
        self.assertEqual(sum(call[1].endswith('/upload') for call in transport.calls), 1)
        for instance in self.executors:
            instance.close()
        self.executors.clear()
        self.store.close()
        self.store = DeliveryStore(self.directory / 'delivery.sqlite3')
        def resumed(method, url, headers, body):
            self.assertEqual(method, 'GET')
            self.assertTrue(url.endswith('/api/images/9'))
            return response({'status': 'completed', 'current_revision': 'revision', 'original_filename': names[0]})
        executor, transport = self.executor(resumed)
        await executor.resume_upload(task, token='explicit-new-token')
        self.assertEqual(self.store.task(task)['upload_status'], 'uploaded')
        self.assertEqual([call[0] for call in transport.calls], ['GET'])
        saved = executor.receipts.load(task, 'upload')
        self.assertNotIn('must-not-persist', json.dumps(saved))

    async def test_resume_upload_login_me_once_for_concurrent_tasks(self):
        executor, transport = self.executor(lambda *args: None)
        for identifier in ('first', 'second'):
            self.task(identifier)
            with self.store.db:
                self.store.db.execute("UPDATE image_tasks SET generation_status='generated',upload_status='unknown' WHERE id=?", (identifier,))
            executor.receipts.save(identifier, 'upload', {'base': 'https://host.test', 'employee': 'employee',
                'sku': identifier, 'remote_id': identifier, 'filename': identifier + '.png'})
        def handler(method, url, headers, body):
            if url.endswith('/login'):
                return response({'access_token': 'memory-only-token'})
            if url.endswith('/me'):
                return response({'employee_id': 'employee'})
            self.assertEqual(method, 'GET')
            return response({'status': 'completed', 'current_revision': 'v1'})
        transport.handler = handler
        await asyncio.gather(executor.resume_upload('first'), executor.resume_upload('second'))
        self.assertEqual(sum(c[1].endswith('/login') for c in transport.calls), 1)
        self.assertEqual(sum(c[1].endswith('/me') for c in transport.calls), 1)
        self.assertFalse(any(c[1].endswith('/upload') for c in transport.calls))
        self.assertNotIn('memory-only-token', json.dumps(executor.receipts.load('first', 'upload')))

    async def test_resume_upload_auth_failure_does_not_upload_or_retry(self):
        task = self.task()
        executor, transport = self.executor(lambda *args: Response(401, b'{}', {}))
        with self.store.db:
            self.store.db.execute("UPDATE image_tasks SET generation_status='generated',upload_status='unknown' WHERE id=?", (task,))
        executor.receipts.save(task, 'upload', {'base': 'https://host.test', 'employee': 'employee',
            'sku': task, 'remote_id': '9', 'filename': 'one.png'})
        for _ in range(2):
            with self.assertRaises((Blocked, RequestUnknown)):
                await executor.resume_upload(task)
        self.assertEqual(len(transport.calls), 1)
        self.assertTrue(transport.calls[0][1].endswith('/login'))

    async def test_reconcile_missing_upload_uses_list_and_original_id_only(self):
        task = self.task()
        executor, transport = self.executor(self.generation_handler)
        await executor.generate(task)
        with self.store.db:
            self.store.db.execute("UPDATE image_tasks SET upload_status='unknown' WHERE id=?", (task,))
        import hashlib
        filename = hashlib.sha256(task.encode()).hexdigest() + '.png'
        sku = str(self.store.task(task)['payload']['product_key'])
        def handler(method, url, headers, body):
            if url.endswith('/login'):
                return response({'access_token': 'memory-only'})
            if url.endswith('/me'):
                return response({'employee_id': 'employee'})
            self.assertEqual(method, 'GET')
            if '/api/images?' in url:
                return response({'total': 1, 'items': [{'id': 91, 'employee_id': 'employee', 'sku': sku, 'original_filename': filename}]})
            self.assertTrue(url.endswith('/api/images/91'))
            return response({'status': 'completed', 'current_revision': 'v1', 'original_filename': filename})
        transport.calls.clear()
        transport.handler = handler
        result = await executor.reconcile_upload(task)
        self.assertEqual(result['upload_status'], 'uploaded')
        self.assertEqual([c[0] for c in transport.calls], ['POST', 'GET', 'GET', 'GET'])
        self.assertFalse(any('/upload' in c[1] for c in transport.calls))

    async def test_unknown_without_receipt_cannot_resume(self):
        task = self.task()
        self.store.begin_generation(task)
        executor, transport = self.executor(lambda *args: self.fail('无回执不应发请求'))
        with self.assertRaises(Blocked):
            await executor.resume_generation(task)
        self.assertEqual(transport.calls, [])

    async def test_receipt_refuses_different_overwrite(self):
        executor, _ = self.executor(lambda *args: None)
        executor.receipts.save('task', 'generation', {'request_id': 'one'})
        with self.assertRaises(Blocked):
            executor.receipts.save('task', 'generation', {'request_id': 'two'})

    async def test_preexisting_artifact_blocks_before_unknown(self):
        import hashlib
        task = self.task()
        artifact = self.directory / (hashlib.sha256(task.encode()).hexdigest() + '.png')
        artifact.write_bytes(picture())
        executor, transport = self.executor(self.generation_handler)
        with self.assertRaises(Blocked):
            await executor.generate(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'planned')
        self.assertFalse(any(call[0] == 'POST' for call in transport.calls))

    async def test_async_202_not_claimed_supported(self):
        task = self.task()
        def handler(method, url, headers, body):
            if method == 'GET':
                return Response(200, picture(), {})
            return response({'id': 'async-task'}, status=202)
        executor, transport = self.executor(handler)
        with self.assertRaises(RequestUnknown):
            await executor.generate(task)
        with self.assertRaises(Blocked):
            await executor.resume_generation(task)
        self.assertEqual(self.store.task(task)['generation_status'], 'unknown')
        self.assertEqual(sum(call[0] == 'POST' for call in transport.calls), 1)

    async def test_content_and_pixel_limits(self):
        with self.assertRaises(Blocked):
            inspect_image(picture(), 1, 100000)
        with self.assertRaises(Blocked):
            inspect_image(picture(), 100000, 1)


if __name__ == '__main__':
    unittest.main()
