"""autoexcel 独立模块离线测试；禁止真实 HTTP、模型和业务库访问。"""

import asyncio
from contextlib import closing, redirect_stdout
from copy import deepcopy
import importlib
import io
import json
import os
from pathlib import Path
import threading
import tempfile
import unittest
from unittest.mock import patch
import urllib.error
from urllib.parse import parse_qs, urlsplit

from selection_pipeline.autoexcel import (
    AutoexcelClient, AutoexcelSettings, ProductContext, Requirements, model_selector,
    parse_selection, select_template,
)
from selection_pipeline.autoexcel.adapter import AutoexcelError
from selection_pipeline.autoexcel.__main__ import main
from selection_pipeline.llm import ModelResponseError, parse_chat_response


class ChatResponseDiagnosticTests(unittest.TestCase):
    def test_chat_text_and_text_parts(self):
        for content in ('{"status":"no_match"}', [{'type': 'text', 'text': '{"status":"no_match"}'}]):
            raw = json.dumps({'id': 'resp_test', 'choices': [{'message': {'content': content}}]}).encode()
            self.assertEqual(parse_chat_response(raw), {'status': 'no_match'})

    def test_empty_array_and_missing_protocol_are_parse_failures(self):
        for content, code in (('', 'empty_content'), ('[]', 'expected_json_object')):
            raw = json.dumps({'id': 'resp_test', 'choices': [{'message': {'content': content}}]}).encode()
            with self.assertRaises(ModelResponseError) as caught:
                parse_chat_response(raw)
            self.assertEqual(caught.exception.diagnostic['code'], code)
            self.assertEqual(caught.exception.diagnostic['http_status'], 200)
        with self.assertRaises(ModelResponseError):
            parse_chat_response(b'{"output": [{"text":"not Chat Completions"}]}')

    def test_refusal_is_not_a_transport_failure(self):
        with self.assertRaises(ModelResponseError) as caught:
            parse_chat_response(b'{"id":"resp_test","choices":[{"message":{"content":null,"refusal":"no"}}]}')
        self.assertEqual(caught.exception.diagnostic['code'], 'model_refusal')


def detail(template_id='t1', sizes=None):
    return {'id': template_id, 'status': 'enabled', 'fileName': '动态模板.xlsx',
            'shopId': 'shop', 'category': '服装', 'contractFingerprint': 'hash',
            'parsed': {'contractSha256': 'hash', 'contract': {
                'valid': True, 'fields': [], 'sizeProfiles': [
                    {'group': '成人', 'type': '标准', 'sizes': sizes or ['S', 'M', 'L']}]}}}


class FakeTransport:
    def __init__(self, details=None):
        self.details = details or {'t1': detail()}
        self.requests = []

    def __call__(self, request, timeout):
        self.requests.append(request)
        path = urlsplit(request.full_url).path
        if path == '/api/v1/templates':
            items = [{k: v for k, v in value.items() if k != 'parsed'}
                     for value in self.details.values()]
            return json.dumps({'items': items, 'total': len(items)}).encode()
        return json.dumps(self.details[path.rsplit('/', 1)[1]]).encode()


def client(transport, **options):
    return AutoexcelClient(AutoexcelSettings('http://localhost/api/v1', 'secret-key', **options), transport)


class SizeAliasTests(unittest.TestCase):
    def test_alias_mapping_one_group_and_no_collision(self):
        from selection_pipeline.autoexcel.adapter import _profile_mapping
        self.assertEqual(_profile_mapping(['2XL', '3XL'], {'sizes': ['XXL', 'XXXL']}),
                         {'2XL': 'XXL', '3XL': 'XXXL'})
        self.assertIsNone(_profile_mapping(['2XL', 'XXL'], {'sizes': ['XXL']}))
        self.assertIsNone(_profile_mapping(['2XL'], {'sizes': ['2XL', 'XXL']}))
        self.assertIsNone(_profile_mapping(['3XL'], {'sizes': ['XXL']}))


class AutoexcelTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.requirements = Requirements('shop', '服装', ('S', 'L'))

    async def test_query_contract_and_evidence(self):
        fake = FakeTransport()
        candidates = await client(fake).discover(self.requirements, file_name=' 动态 ')
        query = parse_qs(urlsplit(fake.requests[0].full_url).query)
        self.assertEqual(query, {'fileName': ['动态'], 'shopId': ['shop']})
        self.assertTrue(all(r.method == 'GET' and r.data is None for r in fake.requests))
        self.assertEqual(fake.requests[0].get_header('Authorization'), 'Bearer secret-key')
        candidate = candidates[0]
        self.assertTrue(candidate.eligible)
        self.assertEqual(candidate.evidence['requested_sizes'], ['S', 'L'])
        self.assertEqual(candidate.evidence['template_shop_id'], 'shop')
        self.assertEqual(candidate.evidence['template_category'], '服装')
        with self.assertRaises(TypeError):
            await client(fake).list_templates(category='服装')

    async def test_async_concurrency_in_worker_threads(self):
        barrier = threading.Barrier(2)
        threads = []
        fake = FakeTransport({'t1': detail(), 't2': detail('t2')})

        def transport(request, timeout):
            if not request.full_url.endswith('/templates?shopId=shop'):
                threads.append(threading.get_ident())
                barrier.wait(timeout=3)
            return fake(request, timeout)

        candidates = await client(transport, concurrency=2).discover(self.requirements)
        self.assertEqual(len(candidates), 2)
        self.assertEqual(len(set(threads)), 2)
        self.assertNotIn(threading.get_ident(), threads)

    async def test_independent_executor_and_close(self):
        adapter = client(FakeTransport(), concurrency=40)
        self.assertEqual(adapter._executor._max_workers, 40)
        async with adapter:
            self.assertTrue((await adapter.discover(self.requirements))[0].eligible)
        self.assertTrue(adapter._closed)
        with self.assertRaises(AutoexcelError):
            await adapter.list_templates()

    async def test_no_silent_size_truncation_or_cross_profile_union(self):
        template = detail(sizes=['S'])
        template['parsed']['contract']['sizeProfiles'].append({'group': '另一组', 'sizes': ['L']})
        candidates = await client(FakeTransport({'t1': template})).discover(self.requirements)
        candidate = candidates[0]
        self.assertFalse(candidate.eligible)
        self.assertEqual(candidate.evidence['requested_sizes'], ['S', 'L'])
        self.assertEqual(candidate.evidence['missing_sizes_by_profile'], [['L'], ['S']])
        model = unittest.mock.AsyncMock()
        result = await select_template(candidates, model)
        self.assertEqual(result.reason, 'no_compatible_candidate')
        model.assert_not_called()
        self.assertEqual(self.requirements.sizes, ('S', 'L'))

    async def test_shop_category_status_and_fingerprint_fail_closed(self):
        for mutate in (
            lambda d: d.update(shopId='other'), lambda d: d.update(category='其他'),
            lambda d: d.update(status='disabled'),
            lambda d: d['parsed'].update(contractSha256='changed'),
            lambda d: d['parsed']['contract'].update(valid=False),
            lambda d: d['parsed']['contract'].update(sizeProfiles=None),
        ):
            template = detail()
            mutate(template)
            candidates = await client(FakeTransport({'t1': template})).discover(self.requirements)
            self.assertFalse(candidates[0].eligible)

    async def test_selection_is_injected_and_allowlisted(self):
        candidates = await client(FakeTransport()).discover(self.requirements)
        self.assertEqual((await select_template(candidates)).reason, 'selector_not_configured')
        cases = [({'status': 'matched', 'templateId': 'invented'}, 'invalid_model_selection'),
                 ({'status': 'matched', 'templateId': ['t1']}, 'invalid_model_selection'),
                 ({'status': 'ambiguous'}, 'ambiguous'),
                 ({'status': 'no_match'}, 'no_match'),
                 ({'templateId': 't1'}, 'invalid_model_selection'),
                 ({'status': 'matched', 'templateId': 't1', 'sizes': ['S']}, 'invalid_model_selection')]
        for response, reason in cases:
            async def model(payload):
                payload[0]['evidence']['requested_sizes'].clear()
                return response
            result = await select_template(candidates, model)
            self.assertEqual((result.state, result.reason, result.template_id), ('not_ready', reason, None))
            self.assertEqual(candidates[0].evidence['requested_sizes'], ['S', 'L'])
        async def model(payload):
            return {'status': 'matched', 'templateId': payload[0]['templateId']}
        self.assertEqual((await select_template(candidates, model)).template_id, 't1')
        async def broken(payload):
            raise RuntimeError('secret-key')
        self.assertEqual((await select_template(candidates, broken)).reason, 'model_error')
        async def hung(payload):
            await asyncio.Event().wait()
        timeout_result = await select_template(candidates, hung, timeout=0.01)
        self.assertEqual(timeout_result.reason, 'model_timeout')
        self.assertEqual(timeout_result.diagnostic['code'], 'timeout_outcome_unknown')
        self.assertNotIn('secret-key', str((await select_template(candidates, broken)).diagnostic))

    async def test_selector_separates_ask_and_selection_parse_without_sensitive_text(self):
        from selection_pipeline.llm import ModelResponseError
        candidates = await client(FakeTransport()).discover(self.requirements)
        class Model:
            def __init__(self, error=None): self.error = error
            async def ask(self, prompt, payload):
                if self.error:
                    raise self.error
                return {'private_body': 'secret-key'}
        for error, reason, stage, code in (
            (ValueError('secret-key'), 'model_error', 'ask', 'model_ask_failed'),
            (None, 'invalid_model_selection', 'selection_parse', 'invalid_model_selection'),
            (ModelResponseError('transport', 'http_error', status=503), 'model_error', 'transport', 'http_error'),
        ):
            result = await select_template(candidates, model_selector(Model(error)))
            self.assertEqual((result.reason, result.diagnostic['stage'], result.diagnostic['code']),
                             (reason, stage, code))
            self.assertNotIn('secret-key', str(result.diagnostic))
            self.assertNotIn('private_body', str(result.diagnostic))

    async def test_model_cannot_choose_incompatible_or_duplicate_candidate(self):
        fake = FakeTransport({'t1': detail(), 't2': detail('t2', ['S'])})
        candidates = await client(fake).discover(self.requirements)
        async def model(payload):
            self.assertEqual([c['templateId'] for c in payload], ['t1'])
            return {'status': 'matched', 'templateId': 't2'}
        self.assertEqual((await select_template(candidates, model)).reason, 'invalid_model_selection')
        async def choose_first(payload):
            return {'status': 'matched', 'templateId': 't1'}
        duplicate = (candidates[0], candidates[0])
        self.assertEqual((await select_template(duplicate, choose_first)).reason, 'invalid_model_selection')

    async def test_concurrency_limit(self):
        active = peak = 0
        lock = threading.Lock()
        fake = FakeTransport()
        def transport(request, timeout):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            try:
                return fake(request, timeout)
            finally:
                with lock:
                    active -= 1
        shared = client(transport, concurrency=1)
        await asyncio.gather(*(shared.list_templates() for _ in range(8)))
        self.assertEqual(peak, 1)
        self.assertEqual(len(fake.requests), 8)

    async def test_transport_errors_redacted_and_retries_bounded(self):
        calls = []
        def timeout(request, seconds):
            calls.append(1)
            raise TimeoutError('secret-key sensitive-url')
        with self.assertRaises(AutoexcelError) as caught:
            await client(timeout, retries=2).list_templates()
        self.assertEqual(len(calls), 3)
        self.assertNotIn('secret-key', str(caught.exception))
        self.assertIsNone(caught.exception.__cause__)
        calls.clear()
        def unauthorized(request, seconds):
            calls.append(1)
            raise urllib.error.HTTPError(request.full_url, 401, 'secret-key', {}, None)
        with self.assertRaises(AutoexcelError):
            await client(unauthorized, retries=3).list_templates()
        self.assertEqual(len(calls), 1)
        def unavailable(request, seconds):
            if '/templates?' in request.full_url:
                return FakeTransport()(request, seconds)
            raise TimeoutError('secret-key')
        candidate = (await client(unavailable, retries=0).discover(self.requirements))[0]
        self.assertFalse(candidate.available)
        self.assertEqual(candidate.evidence['availability_error'], 'transport_timeout_or_connection')

    async def test_get_retry_success_and_invalid_response(self):
        count = 0
        def recover(request, timeout):
            nonlocal count
            count += 1
            if count == 1:
                raise urllib.error.HTTPError(request.full_url, 503, 'secret', {}, None)
            return b'{"items": [], "total": 0}'
        self.assertEqual(await client(recover).list_templates(), [])
        self.assertEqual(count, 2)
        for raw in (b'bad secret-key', b'[]', b'{"items": [], "total": 1}'):
            with self.assertRaises(AutoexcelError):
                await client(lambda req, timeout: raw).list_templates()

    async def test_empty_and_malformed_candidates_are_not_ready(self):
        empty = client(lambda request, timeout: b'{"items": [], "total": 0}')
        self.assertEqual((await select_template(await empty.discover(self.requirements))).state, 'not_ready')
        for malformed in ({'parsed': None}, {'parsed': {'contract': None}}, {}):
            def transport(request, timeout):
                if '/templates?' in request.full_url:
                    return FakeTransport()(request, timeout)
                return json.dumps(malformed).encode()
            candidates = await client(transport).discover(self.requirements)
            self.assertFalse(candidates[0].eligible)
            self.assertEqual((await select_template(candidates)).state, 'not_ready')

    async def test_adapt_query_failure_is_not_product_rejection(self):
        def broken(request, timeout):
            raise TimeoutError('secret-key private-body')
        result = await client(broken, retries=0).adapt(self.requirements)
        self.assertEqual((result.state, result.template_id), ('not_ready', None))
        self.assertEqual(result.reason, 'query_transport_timeout_or_connection')
        self.assertNotIn('secret-key', repr(result))
        self.assertEqual(self.requirements.sizes, ('S', 'L'))

    async def test_selection_rechecks_mutated_candidate_details(self):
        candidates = await client(FakeTransport()).discover(self.requirements)
        candidates[0].template['parsed']['contract']['sizeProfiles'][0]['sizes'] = ['S']
        selector = unittest.mock.AsyncMock()
        result = await select_template(candidates, selector)
        self.assertEqual(result.state, 'not_ready')
        selector.assert_not_called()

    async def test_malformed_model_status_is_not_ready(self):
        candidates = await client(FakeTransport()).discover(self.requirements)
        for response in ({'status': []}, {'status': {}},
                         {'status': 'ambiguous', 'templateId': 't1'}, None, ['t1']):
            async def model(payload):
                return response
            result = await select_template(candidates, model)
            self.assertEqual((result.state, result.reason),
                             ('not_ready', 'invalid_model_selection'))

    async def test_real_query_encoding_and_detail_unavailability(self):
        fake = FakeTransport()
        await client(fake).list_templates(file_name='裙 & +中文.xlsx', shop_id='店/铺?')
        self.assertEqual(parse_qs(urlsplit(fake.requests[0].full_url).query),
                         {'fileName': ['裙 & +中文.xlsx'], 'shopId': ['店/铺?']})
        def transport(request, timeout):
            if '/templates?' in request.full_url:
                return fake(request, timeout)
            raise urllib.error.HTTPError(request.full_url, 409, 'secret-key', {}, None)
        result = await client(transport).adapt(self.requirements)
        self.assertEqual(result.state, 'not_ready')
        self.assertFalse(result.candidates[0].available)
        self.assertEqual(result.candidates[0].evidence['availability_error'], 'http_error')

    async def test_semantic_selection_sees_product_and_dynamic_categories(self):
        product = ProductContext('跨境大码阔腿长裤', 'long_pants', ('S', 'L'), True, True)
        pants = detail('dynamic-pants')
        pants.update(category='女装/长裤', version=7)
        shorts = detail('dynamic-shorts')
        shorts.update(category='女装/短裤')
        fake = FakeTransport({'dynamic-pants': pants, 'dynamic-shorts': shorts})

        async def selector(payload):
            self.assertEqual(payload['product'], product.as_payload())
            self.assertEqual({c['template']['category'] for c in payload['candidates']},
                             {'女装/长裤', '女装/短裤'})
            return {'status': 'matched', 'templateId': 'dynamic-pants', 'reason': '原标题明确为长裤'}

        async with client(fake) as adapter:
            result = await adapter.adapt(product, selector)
        self.assertEqual(parse_qs(urlsplit(fake.requests[0].full_url).query), {})
        self.assertEqual((result.state, result.template_id), ('ready', 'dynamic-pants'))
        self.assertEqual(result.selection_reason, '原标题明确为长裤')
        self.assertEqual((result.template_version, result.contract_fingerprint), (7, 'hash'))
        self.assertEqual(product.sizes, ('S', 'L'))

    async def test_semantic_hard_checks_and_explicit_shop(self):
        product = ProductContext('短裤', 'shorts', ('S', 'L'), shop_id='shop')
        for mutate in (
            lambda d: d.update(shopId='other'),
            lambda d: d.update(status='disabled'),
            lambda d: d['parsed'].update(contractSha256='stale'),
            lambda d: d['parsed']['contract'].update(valid=False),
            lambda d: d['parsed']['contract'].update(sizeProfiles=[{'sizes': ['S']}, {'sizes': ['L']}]),
        ):
            template = detail()
            template.update(category='中文真实类目')
            mutate(template)
            selector = unittest.mock.AsyncMock()
            async with client(FakeTransport({'t1': template})) as adapter:
                result = await adapter.adapt(product, selector)
            self.assertEqual(result.state, 'not_ready')
            selector.assert_not_called()
        async with client(FakeTransport()) as adapter:
            candidates = await adapter.discover(product)
        candidates[0].template['shopId'] = 'other'
        self.assertFalse(candidates[0].eligible)

    async def test_model_client_bridge_offline_and_parser(self):
        class FakeModel:
            async def ask(inner, prompt, payload):
                self.assertIn('禁止编造', prompt)
                self.assertEqual(payload['product']['category'], 'shorts')
                return {'status': 'matched', 'templateId': payload['candidates'][0]['templateId'],
                        'reason': '短裤模板适配'}

        product = ProductContext('短裤', 'shorts', ('S', 'L'))
        async with client(FakeTransport()) as adapter:
            result = await adapter.adapt(product, model_selector(FakeModel()))
        self.assertEqual(result.state, 'ready')
        self.assertEqual(result.selection_reason, '短裤模板适配')
        self.assertEqual(parse_selection({'status': 'ambiguous', 'reason': '缺少信息'})['reason'], '缺少信息')
        for result in ({'status': 'matched', 'templateId': 't1', 'sizes': []},
                       {'status': 'no_match', 'reason': []}):
            with self.assertRaises(ValueError):
                parse_selection(result)

    async def test_semantic_no_match_unknown_id_and_mutation_are_not_rejection(self):
        product = ProductContext('长裤', 'long_pants', ('S', 'L'))
        async with client(FakeTransport()) as adapter:
            candidates = await adapter.discover(product)
        for response, expected in (({'status': 'no_match', 'reason': '无适配'}, 'no_match'),
                                   ({'status': 'matched', 'templateId': 'unknown'}, 'invalid_model_selection')):
            async def selector(payload):
                payload['product']['sizes'].clear()
                return response
            result = await select_template(candidates, selector)
            self.assertEqual((result.state, result.reason), ('not_ready', expected))
            self.assertEqual(candidates[0].evidence['product']['sizes'], ['S', 'L'])

    async def test_id_encoding_and_no_redirect_transport(self):
        requests = []
        def transport(request, timeout):
            requests.append(request)
            return b'{}'
        await client(transport).get_template('../a?x#y')
        self.assertTrue(requests[0].full_url.endswith('/templates/..%2Fa%3Fx%23y'))


class DeliveryTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from selection_pipeline.autoexcel import AutoexcelDeliveryClient, ReceiptStore
        self.temp = tempfile.TemporaryDirectory()
        self.store = ReceiptStore(Path(self.temp.name) / 'receipts.sqlite')
        self.calls = []
        self.batch = {'id': 'batch-1', 'templateId': 't1', 'contractFingerprint': 'hash',
                      'version': 2, 'products': [{'id': 'product-1'}]}
        self.progress = {'items': [{'productId': 'product-1', 'state': 'completed'}]}
        self.fail_post = False
        self.fail_after_send = False
        self.template = detail()
        self.template['version'] = 'Y2'

        def transport(request, timeout):
            self.calls.append(request)
            path = urlsplit(request.full_url).path
            if request.method == 'POST' and not path.endswith('/validate'):
                # 验证在发送请求前intent已经持久化，而非仅驻留内存。
                with self.store._connect() as db:
                    self.assertGreater(db.execute('SELECT count(*) FROM autoexcel_delivery_receipts').fetchone()[0], 0)
                if self.fail_post:
                    raise TimeoutError('敏感异常不得进入回执')
                if self.fail_after_send:
                    return b'invalid-response'
                if path.endswith('/product-groups'):
                    return b'{"batchVersion":3,"results":[{"productId":"product-1"}],"jobIds":[]}'
                if path.endswith('/exports'):
                    return b'{"export":{"id":"export-1","status":"queued"},"jobId":"job-1"}'
                return json.dumps({'batch': self.batch, 'resourceId': 'batch-1'}).encode()
            if path.endswith('/templates/t1'):
                return json.dumps(self.template).encode()
            if path.endswith('/table-flow-progress'):
                return json.dumps(self.progress).encode()
            if path.endswith('/validate'):
                return b'{"valid":true,"version":2}'
            if path.endswith('/exports/export-1/download'):
                return b'PK-offline-xlsx'
            if path.endswith('/exports/export-1'):
                return b'{"id":"export-1","status":"succeeded"}'
            return json.dumps(self.batch).encode()

        self.adapter = AutoexcelDeliveryClient(AutoexcelSettings('http://localhost/api/v1', 'fake-key', retries=3),
                                                self.store, transport)
        self.addAsyncCleanup(self.adapter.aclose)
        self.addCleanup(self.temp.cleanup)
        async with client(FakeTransport({'t1': self.template})) as query:
            async def choose(payload):
                return {'status': 'matched', 'templateId': 't1', 'reason': '离线适配'}
            self.selection = await query.adapt(ProductContext('原始长裤', 'long_pants', ('S', 'L')), choose)
        self.products = [{'product': {'spu': 'spu-1', 'title': '原始长裤', 'sizes': ['S', 'L']},
                          'colors': [{'name': '蓝色', 'urls': ['https://images.example.test/blue.jpg']}]}]

    def post_calls(self):
        return [request for request in self.calls if request.method == 'POST']

    async def test_delivery_contract_and_repeated_operation_is_local(self):
        receipt = await self.adapter.create_batch('create-1', '独立批次', self.selection)
        self.assertEqual(receipt.state, 'succeeded')
        self.assertEqual(receipt.evidence, {'templateId': 't1', 'reason': '离线适配',
                                           'version': 'Y2', 'contractFingerprint': 'hash'})
        create_request = self.post_calls()[0]
        self.assertEqual(json.loads(create_request.data), {'name': '独立批次', 'templateId': 't1'})
        self.assertTrue(create_request.get_header('Idempotency-key'))
        self.assertEqual((await self.adapter.create_batch('create-1', '独立批次', self.selection)).state, 'succeeded')
        self.assertEqual(len(self.post_calls()), 1)
        result = await self.adapter.submit_product_groups('group-1', 'batch-1', self.products, [self.selection])
        self.assertEqual(result.state, 'succeeded')
        self.assertEqual(json.loads(self.post_calls()[-1].data), {'products': self.products})
        self.assertTrue(self.post_calls()[-1].full_url.endswith('/product-table/product-groups'))
        with self.assertRaises(ValueError):
            await self.adapter.create_batch('create-1', '不同批次名', self.selection)

    async def test_timeout_unknown_persisted_no_blind_retry_and_explicit_replay(self):
        from selection_pipeline.autoexcel import ReceiptStore
        self.fail_post = True
        result = await self.adapter.create_batch('unknown-1', '独立批次', self.selection)
        self.assertEqual((result.state, result.error), ('unknown', 'response_unknown'))
        self.assertEqual(len(self.post_calls()), 1)
        self.assertNotIn('敏感', repr(result))
        self.adapter.receipts = ReceiptStore(self.store.path)
        again = await self.adapter.create_batch('unknown-1', '独立批次', self.selection)
        self.assertEqual(again.state, 'unknown')
        self.assertEqual(len(self.post_calls()), 1)
        first = self.post_calls()[0]
        self.fail_post = False
        replay = await self.adapter.replay_intent('unknown-1')
        self.assertEqual(replay.state, 'succeeded')
        second = self.post_calls()[1]
        self.assertEqual((first.data, first.get_header('Idempotency-key')),
                         (second.data, second.get_header('Idempotency-key')))

    async def test_rejected_replay_preserves_intent_and_application_diagnostic(self):
        original = self.adapter._transport
        def rejected(request, timeout):
            if request.method == 'POST':
                self.assertEqual(request.get_header('User-agent'), 'AutoexcelTemplateAdapter/0.1')
                raise urllib.error.HTTPError(request.full_url, 403, '拒绝',
                    {'Content-Type': 'application/json'}, io.BytesIO(json.dumps(
                        {'error': {'code': 'FORBIDDEN', 'message': '无权执行此操作'}}).encode()))
            return original(request, timeout)
        self.adapter._transport = rejected
        receipt = await self.adapter.create_batch('rejected-original', '批次', self.selection)
        self.assertEqual(receipt.response['diagnostic']['code'], 'FORBIDDEN')
        before = self.store.get(self.adapter._scope, 'rejected-original')
        self.adapter._transport = original
        result = await self.adapter.replay_rejected('rejected-original')
        after = self.store.get(self.adapter._scope, 'rejected-original')
        self.assertEqual(result.state, 'succeeded')
        self.assertEqual((before['body'], before['idempotency_key']), (after['body'], after['idempotency_key']))
        self.store.reserve(self.adapter._scope, 'unresolved', '/batches', {'name': '批次', 'templateId': 't1'})
        with self.assertRaises(ValueError):
            await self.adapter.replay_rejected('unresolved')

    async def test_reconcile_unknown_batch_uses_only_get_and_retains_history(self):
        self.fail_post = True
        await self.adapter.create_batch('original', '原批', self.selection)
        original = self.store.get(self.adapter._scope, 'original')
        self.batch = {'id': 'batch-1', 'name': '原批', 'templateId': 't1',
                      'contractFingerprint': 'hash', 'status': 'draft', 'source': 'api',
                      'ownerId': 'owner', 'version': 1, 'products': []}
        self.progress = {'items': []}
        transport = self.adapter._transport
        def listed(request, timeout):
            if urlsplit(request.full_url).path.endswith('/batches') and request.method == 'GET':
                self.calls.append(request)
                return json.dumps({'items': [self.batch], 'total': 1}).encode()
            return transport(request, timeout)
        self.adapter._transport = listed
        posts = len(self.post_calls())
        result = await self.adapter.reconcile_created_batch('original', 'batch-1', '原批', self.selection)
        self.assertEqual(result.state, 'succeeded')
        self.assertEqual(result.evidence['reconciliation']['original_state'], 'unknown')
        self.assertEqual(result.evidence['reconciliation']['original_error'], 'response_unknown')
        updated = self.store.get(self.adapter._scope, 'original')
        self.assertEqual((updated['body'], updated['idempotency_key']),
                         (original['body'], original['idempotency_key']))
        self.assertEqual(len(self.post_calls()), posts)
        again = await self.adapter.reconcile_created_batch('original', 'batch-1', '原批', self.selection)
        self.assertEqual(again, result)
        self.assertEqual(len(self.post_calls()), posts)
        with self.assertRaises(ValueError):
            self.store.reconcile_batch(original, self.batch)

    async def test_reconcile_rejects_wrong_identity_and_nonempty_batch(self):
        self.fail_post = True
        await self.adapter.create_batch('original', '原批', self.selection)
        before = self.store.get(self.adapter._scope, 'original')
        with self.assertRaises(ValueError):
            await self.adapter.reconcile_created_batch('original', 'batch-1', '另一批', self.selection)
        self.adapter.list_batches = unittest.mock.AsyncMock(return_value=[{
            **self.batch, 'name': '原批', 'ownerId': 'owner', 'status': 'draft', 'source': 'api'}])
        with self.assertRaises(ValueError):
            await self.adapter.reconcile_created_batch('original', 'batch-1', '原批', self.selection)
        self.assertEqual(self.store.get(self.adapter._scope, 'original'), before)

    async def test_reconcile_fails_closed_for_each_remote_identity_field(self):
        from unittest.mock import AsyncMock
        self.fail_post = True
        await self.adapter.create_batch('original', '原批', self.selection)
        before = self.store.get(self.adapter._scope, 'original')
        valid = {'id': 'batch-1', 'name': '原批', 'templateId': 't1',
                 'contractFingerprint': 'hash', 'status': 'draft', 'source': 'api',
                 'ownerId': 'owner', 'version': 1, 'products': []}
        for field, bad in [('id', 'other'), ('name', 'other'), ('templateId', 'other'),
                           ('contractFingerprint', 'other'), ('status', 'completed'),
                           ('source', 'web'), ('ownerId', None), ('version', 2),
                           ('products', [{'id': 'used'}])]:
            with self.subTest(field=field):
                self.adapter.list_batches = AsyncMock(return_value=[valid])
                self.adapter.get_batch = AsyncMock(return_value={**valid, field: bad})
                with self.assertRaises(ValueError):
                    await self.adapter.reconcile_created_batch('original', 'batch-1', '原批', self.selection)
                self.assertEqual(self.store.get(self.adapter._scope, 'original'), before)
        self.adapter.list_batches = AsyncMock(return_value=[valid, {**valid, 'id': 'duplicate'}])
        with self.assertRaises(ValueError):
            await self.adapter.reconcile_created_batch('original', 'batch-1', '原批', self.selection)
        self.assertEqual(len(self.post_calls()), 1)

    async def test_hard_exit_after_products_receipt_recovers_waiting_without_post(self):
        operation = 'hard-exit'
        await self.adapter.create_batch('batch-' + operation, '原批', self.selection)
        await self.adapter.submit_product_groups('products-' + operation, 'batch-1', self.products, [self.selection])
        self.batch.update(name='原批', source='api', ownerId='owner', products=[{'id': 'product-1', 'spu': 'spu-1'}])
        before = len(self.post_calls())
        result = await self.adapter.recover_submitted_products(operation, '原批', self.products, [self.selection])
        self.assertEqual(result['results'][0]['stage'], 'progress')
        self.assertEqual(result['results'][0]['batch_id'], 'batch-1')
        self.assertEqual(len(self.post_calls()), before)
        await self.adapter.create_export('export-' + operation, 'batch-1')
        before = len(self.post_calls())
        result = await self.adapter.recover_submitted_products(operation, '原批', self.products, [self.selection])
        self.assertEqual((result['results'][0]['stage'], result['results'][0]['export_id']), ('export', 'export-1'))
        self.assertEqual(len(self.post_calls()), before)
        changed = deepcopy(self.products)
        changed[0]['product']['title'] = '不同内容'
        with self.assertRaises(ValueError):
            await self.adapter.recover_submitted_products(operation, '原批', changed, [self.selection])
        self.store.finish(self.adapter._scope, 'products-' + operation, 'unknown')
        with self.assertRaises(ValueError):
            await self.adapter.recover_submitted_products(operation, '原批', self.products, [self.selection])
        self.assertEqual(len(self.post_calls()), before)

    async def test_invalid_success_response_and_crash_intent_remain_unknown(self):
        self.fail_after_send = True
        receipt = await self.adapter.create_batch('bad-response', '批次', self.selection)
        self.assertEqual(receipt.state, 'unknown')
        self.store.reserve(self.adapter._scope, 'crash', '/batches', {'name': '批次', 'templateId': 't1'})
        before = len(self.post_calls())
        receipt = await self.adapter.create_batch('crash', '批次', self.selection)
        self.assertEqual(receipt.state, 'intent')
        self.assertEqual(len(self.post_calls()), before)

    async def test_submission_rejects_unmatched_stale_sizes_and_color_collision(self):
        from selection_pipeline.autoexcel import Selection
        with self.assertRaises(ValueError):
            await self.adapter.create_batch('blocked', '批次', Selection('not_ready', 'no_match'))
        for mutate in (
            lambda p: p[0]['product'].update(sizes=['S']),
            lambda p: p[0]['colors'].append({'name': ' 蓝色 ', 'urls': ['https://images.example.test/a.jpg']}),
            lambda p: p[0]['colors'][0].update(urls=['file:///private/a.jpg']),
            lambda p: p[0]['product'].update(sizeProfile={'group': '不存在', 'type': '标准'}),
        ):
            products = deepcopy(self.products)
            mutate(products)
            with self.assertRaises(ValueError):
                await self.adapter.submit_product_groups('blocked', 'batch-1', products, [self.selection])
        self.batch['templateId'] = 'different'
        with self.assertRaises(ValueError):
            await self.adapter.submit_product_groups('blocked', 'batch-1', self.products, [self.selection])
        self.template['version'] = 'changed'
        with self.assertRaises(ValueError):
            await self.adapter.create_batch('blocked', '批次', self.selection)
        self.assertEqual(self.post_calls(), [])
        self.assertEqual(self.products[0]['product']['sizes'], ['S', 'L'])

    async def test_export_nonempty_progress_validation_and_download(self):
        receipt = await self.adapter.create_export('export-op', 'batch-1')
        self.assertEqual(receipt.state, 'succeeded')
        self.assertEqual(json.loads(self.post_calls()[-1].data), {'version': 2})
        count = len(self.post_calls())
        await self.adapter.create_export('export-op', 'batch-1')
        self.assertEqual(len(self.post_calls()), count)
        self.assertEqual(await self.adapter.download_export('batch-1', 'export-1'), b'PK-offline-xlsx')
        self.batch['products'] = []
        with self.assertRaises(ValueError):
            await self.adapter.create_export('empty', 'batch-1')
        self.batch['products'] = [{'id': 'product-1'}]
        self.progress['items'][0]['state'] = 'preparing'
        with self.assertRaises(ValueError):
            await self.adapter.create_export('incomplete', 'batch-1')
        self.assertEqual(len(self.post_calls()), count)

    async def test_http_failures_are_redacted_and_never_automatically_retried(self):
        original = self.adapter._transport
        for code, state in ((400, 'rejected'), (408, 'unknown'), (503, 'unknown')):
            calls = []
            def transport(request, timeout):
                if request.method == 'POST':
                    calls.append(request)
                    raise urllib.error.HTTPError(request.full_url, code, '敏感内容', {}, None)
                return original(request, timeout)
            self.adapter._transport = transport
            result = await self.adapter.create_batch('http-' + str(code), '批次', self.selection)
            self.assertEqual((result.state, result.error), (state, 'http_' + str(code)))
            self.assertEqual(len(calls), 1)
        self.adapter._transport = original
        def invalid_validation(request, timeout):
            if request.full_url.endswith('/validate'):
                return b'{"valid":false,"version":2}'
            return original(request, timeout)
        self.adapter._transport = invalid_validation
        with self.assertRaises(ValueError):
            await self.adapter.create_export('invalid-export', 'batch-1')
        self.assertIsNone(self.adapter.receipt('invalid-export'))

    async def test_cancelled_post_persists_unknown_intent(self):
        entered = asyncio.Event()
        async def blocked(path, body=None, key=None):
            entered.set()
            await asyncio.Event().wait()
        self.adapter._once = blocked
        task = asyncio.create_task(self.adapter._post('cancelled', '/batches', {'name': '批次', 'templateId': 't1'}))
        await entered.wait()
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertEqual(self.adapter.receipt('cancelled').state, 'unknown')
        self.assertEqual(self.adapter.receipt('cancelled').error, 'request_cancelled')

    async def test_receipt_store_refuses_business_database(self):
        import sqlite3
        from selection_pipeline.autoexcel import ReceiptStore
        path = Path(self.temp.name) / 'business.sqlite'
        with closing(sqlite3.connect(path)) as db:
            db.execute('CREATE TABLE products(id TEXT)')
            db.commit()
        with self.assertRaises(ValueError):
            ReceiptStore(path)


class IsolationTests(unittest.TestCase):
    def test_import_no_io(self):
        import selection_pipeline.autoexcel.adapter as adapter
        import selection_pipeline.autoexcel.__main__ as cli
        # 恢复重载前的类身份，避免污染后续依赖 Selection isinstance 的测试。
        with patch.dict(adapter.__dict__), patch.dict(cli.__dict__), \
                patch('urllib.request.OpenerDirector.open', side_effect=AssertionError('网络禁止')), \
                patch('sqlite3.connect', side_effect=AssertionError('数据库禁止')), \
                patch.object(Path, 'read_text', side_effect=AssertionError('读取禁止')), \
                patch.dict(os.environ, {}, clear=True), redirect_stdout(io.StringIO()) as output:
            importlib.reload(adapter)
            importlib.reload(cli)
        self.assertEqual(output.getvalue(), '')

    def test_config_repr_and_validation(self):
        self.assertNotIn('secret-key', repr(AutoexcelSettings('', 'secret-key')))
        for options in ({'retries': 4}, {'concurrency': 0}, {'timeout': float('nan')}):
            with self.assertRaises(ValueError):
                AutoexcelSettings('http://localhost/api/v1', 'secret-key', **options).validate()
        with self.assertRaises(ValueError):
            AutoexcelSettings('http://localhost/api/v1?secret=1', 'secret-key').validate()

    def test_cli_is_offline_and_main_thread_output(self):
        template = detail()
        snapshot = {'items': [{k: v for k, v in template.items() if k != 'parsed'}],
                    'details': {'t1': template}}
        for command in ('query', 'select'):
            with patch.object(Path, 'read_text', return_value=json.dumps(snapshot)), \
                    patch('urllib.request.OpenerDirector.open', side_effect=AssertionError('网络禁止')), \
                    patch('sqlite3.connect', side_effect=AssertionError('数据库禁止')), \
                    redirect_stdout(io.StringIO()) as output:
                main([command, '--snapshot', 'fake.json', '--shop-id', 'shop', '--category', '服装',
                      '--sizes', 'S', 'L', '--choice', 't1'])
            result = json.loads(output.getvalue())
            self.assertTrue(result['dry_run'])
            if command == 'select':
                self.assertEqual(result['state'], 'ready')


if __name__ == '__main__':
    unittest.main()
