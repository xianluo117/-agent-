"""编排核心离线假依赖测试，不执行网络或读取环境凭据。"""
import asyncio
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from selection_pipeline.autoexcel.adapter import Requirements, Selection, _candidate
from selection_pipeline.autoexcel.delivery import DeliveryReceipt
from selection_pipeline.delivery_runner import DeliveryRunner, RunnerStore, inspect_state, main, scoped_operation
from selection_pipeline.image_delivery import DeliveryStore, encoded, now
from selection_pipeline.image_executor import Blocked


class IncrementalTests(unittest.TestCase):
    def test_submitted_and_unknown_spus_are_excluded(self):
        from selection_pipeline.delivery_runner import incremental_entries
        entries = [{'product': {'spu': name}} for name in ('old', 'unknown', 'new')]
        rows = [{'state': state, 'body': json.dumps({'products': [{'product': {'spu': name}}]})}
                for state, name in [('succeeded', 'old'), ('unknown', 'unknown')]]
        self.assertEqual(incremental_entries(entries, rows), [entries[2]])
        self.assertEqual(incremental_entries(entries, list(reversed(rows))), [entries[2]])


class ExactColorTests(unittest.TestCase):
    def test_only_explicit_non_color_metadata_is_removed(self):
        from selection_pipeline.delivery_runner import exact_color_mapping
        palette = ('黑色', '蓝色')
        self.assertEqual(exact_color_mapping([{'id': 'a', 'color': '9222黑色【直筒裤】'}], palette), {'a': '黑色'})
        self.assertEqual(exact_color_mapping([{'id': 'a', 'color': '黑色【无弹】'}], palette), {'a': '黑色'})
        self.assertIsNone(exact_color_mapping([{'id': 'a', 'color': '深蓝色'}], palette))
        self.assertIsNone(exact_color_mapping([{'id': 'a', 'color': '黑色修身款'}, {'id': 'b', 'color': '黑色宽松款'}], palette))
        self.assertIsNone(exact_color_mapping([{'id': 'a', 'color': '黑色'}, {'id': 'b', 'color': '2023黑色'}], palette))


class SourceColorRuleTests(unittest.TestCase):
    def test_explicit_aliases_without_inventing_dark_blue(self):
        from selection_pipeline.delivery_runner import source_color_rule
        palette = ('黑色', '卡其色', '粉红色', '蓝色')
        self.assertEqual(source_color_rule([{'id': 'a', 'color': '卡其'}], palette), {'a': '卡其色'})
        self.assertEqual(source_color_rule([{'id': 'a', 'color': '粉色'}], palette), {'a': '粉红色'})
        self.assertIsNone(source_color_rule([{'id': 'a', 'color': '深蓝'}], palette))
        self.assertIsNone(source_color_rule([{'id': 'a', 'color': '卡其'}, {'id': 'b', 'color': '卡其色'}], palette))


class OperationIdentityTests(unittest.TestCase):
    def test_server_and_shop_isolation(self):
        a = scoped_operation('same', 'https://one.test/api/v1', '654')
        self.assertEqual(a, scoped_operation('same', 'https://one.test/api/v1', '654'))
        self.assertNotEqual(a, scoped_operation('same', 'https://two.test/api/v1', '654'))
        self.assertNotEqual(a, scoped_operation('same', 'https://one.test/api/v1', '655'))
        with self.assertRaises(Blocked):
            scoped_operation('same', 'https://one.test/api/v1', None)


def selection(identifier='template'):
    profile = {'group': '欧美', 'type': '常规', 'sizes': ['S', 'M']}
    detail = {'id': identifier, 'status': 'enabled', 'category': '裤装', 'shopId': 'shop',
              'version': 'Y2', 'contractFingerprint': 'fingerprint-' + identifier,
              'parsed': {'contractSha256': 'fingerprint-' + identifier,
                         'contract': {'valid': True, 'fields': [], 'sizeProfiles': [profile]}}}
    candidate = _candidate(detail, detail, Requirements('shop', '裤装', ('S', 'M')))
    return Selection('ready', 'matched', identifier, (candidate,), '真实匹配', 'Y2', detail['contractFingerprint'])


class FakeImages:
    def __init__(self, store, directory):
        self.store, self.directory = store, directory
        self.output_dir = directory
        self.calls = []

    async def match_colors(self, kind, records, palette):
        self.calls.append(('colors', [r['id'] for r in records]))
        return {r['id']: palette[i] for i, r in enumerate(records)}

    async def generate(self, task_id):
        self.calls.append(('generate', task_id))
        self.store.begin_generation(task_id)
        path = self.directory / (task_id + '.png')
        path.write_bytes(b'fake-artifact')
        self.store.generation_receipt(task_id, {'request_id': task_id}, str(path))

    async def resume_generation(self, task_id):
        self.calls.append(('resume_generation', task_id))
        path = self.directory / (task_id + '.png')
        path.write_bytes(b'fake-artifact')
        self.store.generation_receipt(task_id, {'request_id': task_id}, str(path))

    async def upload(self, task_id):
        self.calls.append(('upload', task_id))
        self.store.begin_upload(task_id)
        self.store.upload_receipt(task_id, {'remote_id': task_id, 'url': 'https://image.test/' + task_id})

    async def resume_upload(self, task_id):
        self.calls.append(('resume_upload', task_id))
        self.store.upload_receipt(task_id, {'remote_id': task_id, 'url': 'https://image.test/' + task_id})


class FakeClient:
    def __init__(self):
        self.calls, self.saved = [], {}

    async def create_batch(self, operation, name, selected):
        self.calls.append(('batch', selected.template_id))
        if operation not in self.saved:
            self.saved[operation] = DeliveryReceipt(operation, 'succeeded', {'batch': {'id': operation}})
        return self.saved[operation]

    async def submit_product_groups(self, operation, batch, products, selections):
        self.calls.append(('products', deepcopy(products)))
        self.count = len(products)
        return DeliveryReceipt(operation, 'succeeded', {'results': [{'productId': str(i)} for i in range(len(products))]})

    async def get_progress(self, batch):
        return {'items': [{'state': 'completed'}] * self.count}

    async def create_export(self, operation, batch):
        self.calls.append(('export', batch))
        return DeliveryReceipt(operation, 'succeeded', {'export': {'id': 'export'}})

    async def get_export(self, batch, export):
        return {'status': 'succeeded'}

    async def download_export(self, batch, export):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive:
            archive.writestr('[Content_Types].xml', '<Types/>')
            archive.writestr('xl/workbook.xml', '<workbook/>')
        return stream.getvalue()


class RunnerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.store = DeliveryStore(self.directory / 'images.sqlite3')
        self.receipts = RunnerStore(self.directory / 'runner.sqlite3')
        self.images = FakeImages(self.store, self.directory)
        self.client = FakeClient()
        self.runner = DeliveryRunner(self.store, self.images, self.client, self.receipts, ['蓝', '黑'])

    async def asyncTearDown(self):
        self.receipts.close()
        self.store.close()
        self.temp.cleanup()

    def entry(self, index=0, template='template'):
        ids = []
        for color in ('source-blue', 'source-black'):
            for slot in (1, 2, 3):
                task_id = f'{index}-{color}-{slot}'
                payload = {'product_key': 'platform:' + str(index), 'generation': 3,
                           'color': {'color_option_id': color}, 'slot': slot,
                           'depends_on': f'{index}-{color}-1' if slot > 1 else None,
                           'normalized_sizes': ['S', 'M'], 'original_images': ['https://source.test/' + color],
                           'original_option': {'name': color}, 'blocked_config': [], 'blocked_data': []}
                with self.store.db:
                    self.store.db.execute('INSERT INTO image_tasks(id,payload_json,generation_status,updated_at) VALUES(?,?,?,?)',
                                          (task_id, encoded(payload), 'planned', now()))
                ids.append(task_id)
        return {'task_ids': ids, 'selection': selection(template),
                'product': {'spu': str(index), 'title': '产品标题', 'englishTitle': 'Product title',
                            'originalPrice': '12.50', 'sizes': ['S', 'M'],
                            'sizeTable': {'group': '欧美', 'type': '常规', 'rows': [
                                {'size': 'S', 'values': {'waist': '60'}}, {'size': 'M', 'values': {'waist': '64'}}]}}}

    async def test_independent_rule_keeps_old_unknown_and_skips_model(self):
        from selection_pipeline.delivery_runner import identity
        entry = self.entry()
        records = []
        for identifier, slots in self.runner.check(entry).items():
            p = slots[1]['payload']
            records.append({'id': identifier, 'color': p['original_option']['name'], 'images': p['original_images']})
        old_key = identity({'tasks': sorted(entry['task_ids']), 'records': records, 'palette': self.runner.palette})
        self.receipts.reserve(old_key)
        rule_key = identity({'rule': 'source_color_rule:v1', 'source_color_key': old_key})
        self.receipts.reserve(rule_key)
        self.receipts.finish(rule_key, {r['id']: self.runner.palette[i] for i, r in enumerate(records)})
        await self.runner.prepare(entry)
        self.assertFalse(any(c[0] == 'colors' for c in self.images.calls))
        self.assertEqual(self.receipts.db.execute('SELECT state FROM delivery_runner_colors WHERE id=?', (old_key,)).fetchone()[0], 'unknown')

    async def test_legacy_unknown_receipt_never_resubmitted_with_new_scope(self):
        self.client._settings = SimpleNamespace(base_url='https://service.test/api/v1')
        self.client.receipt = lambda operation: DeliveryReceipt(operation, 'unknown')
        result = await self.runner.run([self.entry()])
        self.assertEqual(result['results'][0]['reason'], 'downstream_incomplete')
        self.assertEqual(self.client.calls, [])

    async def test_downstream_diagnostic_does_not_expose_exception_message(self):
        entry = self.entry()
        self.client.create_batch = AsyncMock(side_effect=RuntimeError('secret-key https://secret.test/download'))
        result = await self.runner._submit_ready([(entry, {'product': entry['product'], 'colors': []}, [])], [])
        value = result['results'][0]
        self.assertEqual((value['stage'], value['error_type']), ('batch', 'RuntimeError'))
        self.assertEqual(len(value['operation_id']), 64)
        self.assertNotIn('secret', json.dumps(result))
        self.assertEqual(self.images.calls, [])

    async def test_product_success_progress_failure_retains_original_waiting_identity(self):
        entry = self.entry()
        self.client.get_progress = AsyncMock(side_effect=TimeoutError('secret'))
        result = await self.runner._submit_ready([(entry, {'product': entry['product'], 'colors': []}, [])], [])
        value = result['results'][0]
        self.assertEqual((value['state'], value['stage']), ('waiting', 'progress'))
        self.assertTrue(value['batch_id'])
        self.assertTrue(value['export_operation'].startswith('export-'))
        self.assertNotIn('secret', json.dumps(result))
        self.assertEqual(self.images.calls, [])

    async def test_reconcile_missing_intent_never_prepares_images(self):
        entry = self.entry()
        self.client._settings = SimpleNamespace(base_url='https://service.test/api/v1')
        self.client.receipt = lambda operation: None
        self.client.list_batches = AsyncMock(return_value=[])
        from selection_pipeline.autoexcel.delivery import ReceiptStore
        self.client.receipts = ReceiptStore(self.directory / 'autoexcel.sqlite3')
        self.client._scope = 'offline'
        self.runner._submit_ready = AsyncMock(return_value={'results': [{'state': 'waiting'}]})
        ready = [(entry, {'product': entry['product'], 'colors': []}, [])]
        await self.runner.reconcile_ready(ready)
        self.runner._submit_ready.assert_awaited_once_with(ready, [])
        self.assertEqual(self.images.calls, [])
        self.client.receipt = lambda operation: DeliveryReceipt(operation, 'unknown')
        with self.assertRaises(Blocked):
            await self.runner.reconcile_ready(ready)
        self.assertEqual(self.runner._submit_ready.await_count, 1)

    async def test_hard_exit_successful_products_rebuilds_waiting_without_resubmission(self):
        from selection_pipeline.autoexcel.delivery import AutoexcelDeliveryClient, ReceiptStore
        from selection_pipeline.autoexcel.adapter import AutoexcelSettings
        from selection_pipeline.delivery_runner import identity
        entry = self.entry()
        product = {'product': entry['product'], 'colors': [{'name': '蓝', 'urls': ['https://image.test/1']}]}
        ready = [(entry, product, [])]
        legacy = identity({'products': [product], 'tasks': [sorted(entry['task_ids'])], 'template': 'template'})
        operation = scoped_operation(legacy, 'https://service.test/api/v1', 'shop')
        store = ReceiptStore(self.directory / 'autoexcel.sqlite3')
        batch = {'id': 'original-batch', 'name': 'selection-' + operation[:16], 'templateId': 'template',
                 'contractFingerprint': 'fingerprint-template', 'source': 'api', 'ownerId': 'owner',
                 'products': [{'id': 'original-product', 'spu': entry['product']['spu']}]}
        calls = []
        def transport(request, timeout):
            calls.append(request.method)
            self.assertEqual(request.method, 'GET')
            return json.dumps(batch).encode()
        client = AutoexcelDeliveryClient(AutoexcelSettings('https://service.test/api/v1', 'offline'), store, transport)
        self.addAsyncCleanup(client.aclose)
        self.runner.client = client
        store.reserve(client._scope, 'batch-' + operation, '/batches',
                      {'name': batch['name'], 'templateId': 'template'}, client._selection_evidence(entry['selection']))
        store.finish(client._scope, 'batch-' + operation, 'succeeded', {'batch': batch})
        store.reserve(client._scope, 'products-' + operation, '/batches/original-batch/product-table/product-groups',
                      client.product_group_body([product], [entry['selection']], batch),
                      {'selections': [client._selection_evidence(entry['selection'])]})
        store.finish(client._scope, 'products-' + operation, 'succeeded', {'results': [{'productId': 'original-product'}]})
        self.runner._submit_ready = AsyncMock(side_effect=AssertionError('禁止重新提交'))
        result = await self.runner.reconcile_ready(ready)
        self.assertEqual(result['results'][0]['state'], 'waiting')
        self.assertEqual(calls, ['GET'])
        self.assertEqual(self.images.calls, [])
        self.runner._submit_ready.assert_not_awaited()
        store.reserve(client._scope, 'other-operation', '/batches/other/product-table/product-groups', {'products': [product]})
        with self.assertRaises(Blocked):
            await self.runner.reconcile_ready(ready)
        self.assertEqual(calls, ['GET'])

    async def test_cross_product_color_concurrency_uses_executor_limits_and_dependencies(self):
        entries = [self.entry(i) for i in range(4)]
        original_generate, original_upload = self.images.generate, self.images.upload
        generation_gate, upload_gate = asyncio.Semaphore(3), asyncio.Semaphore(2)
        active = {'generation': 0, 'upload': 0}
        peaks = dict(active)
        calls = []
        async def generate(task_id):
            async with generation_gate:
                payload = self.store.task(task_id)['payload']
                if payload['depends_on']:
                    self.assertEqual(self.store.task(payload['depends_on'])['generation_status'], 'generated')
                active['generation'] += 1
                peaks['generation'] = max(peaks['generation'], active['generation'])
                await asyncio.sleep(0.001)
                await original_generate(task_id)
                calls.append(task_id)
                active['generation'] -= 1
        async def upload(task_id):
            async with upload_gate:
                active['upload'] += 1
                peaks['upload'] = max(peaks['upload'], active['upload'])
                await asyncio.sleep(0.001)
                await original_upload(task_id)
                active['upload'] -= 1
        self.images.generate, self.images.upload = generate, upload
        result = await self.runner.run(entries)
        self.assertEqual(peaks, {'generation': 3, 'upload': 2})
        self.assertEqual(len(calls), 24)
        self.assertEqual(len(set(calls)), 24)
        self.assertTrue(all(v['state'] == 'completed' for v in result['results']))
        self.assertEqual(active, {'generation': 0, 'upload': 0})

    async def test_product_failure_drains_other_product_tasks(self):
        entries = [self.entry(0), self.entry(1)]
        original = self.images.generate
        async def generate(task_id):
            if task_id == entries[0]['task_ids'][0]:
                raise Blocked('测试生成失败')
            await asyncio.sleep(0.001)
            await original(task_id)
        self.images.generate = generate
        result = await self.runner.run(entries)
        self.assertTrue(any(v['state'] == 'completed' for v in result['results']))
        self.assertTrue(any(v['state'] == 'not_ready' for v in result['results']))
        self.assertTrue(all(f.done() for f in self.runner._slot_futures.values()))
        self.assertTrue(all(f.done() for f in self.runner._generation_futures.values()))
        self.assertTrue(all(self.store.task(t)['generation_status'] == 'generated' for t in entries[1]['task_ids']))

    async def test_waiting_resume_only_polls_and_exports_without_products_post(self):
        self.client.count = 1
        pending = {'results': [{'state': 'waiting', 'stage': 'progress', 'batch_id': 'existing',
                                'export_operation': 'export-existing'}]}
        result = await self.runner.resume_waiting(pending, interval=1, max_polls=2)
        self.assertEqual(result['results'][0]['state'], 'completed')
        self.assertFalse(any(k in ('products', 'batch') for k, _ in self.client.calls))

    async def test_cached_exact_colors_do_not_call_color_model(self):
        from selection_pipeline.delivery_runner import identity
        entry = self.entry()
        groups = self.runner.check(entry)
        records = [{'id': key, 'color': slots[1]['payload']['original_option']['name'],
                    'images': slots[1]['payload']['original_images']} for key, slots in groups.items()]
        key = identity({'tasks': sorted(entry['task_ids']), 'records': records, 'palette': self.runner.palette})
        self.receipts.reserve(key)
        self.receipts.finish(key, {value['id']: self.runner.palette[i] for i, value in enumerate(records)})
        with patch.object(self.images, 'match_colors', side_effect=AssertionError('不得重复颜色模型调用')):
            result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'completed')

    async def test_two_colors_three_images_full_flow(self):
        result = await self.runner.run([self.entry()])
        self.assertEqual(result['results'][0]['state'], 'completed')
        self.assertTrue(Path(result['results'][0]['file']).is_file())
        self.assertGreater(Path(result['results'][0]['file']).stat().st_size, 0)
        products = next(value for name, value in self.client.calls if name == 'products')
        self.assertEqual(products[0]['product']['sizes'], ['S', 'M'])
        self.assertEqual([c['name'] for c in products[0]['colors']], ['蓝', '黑'])
        self.assertEqual([len(c['urls']) for c in products[0]['colors']], [3, 3])
        sources = result['results'][0]['source_colors']
        self.assertEqual([c['source_color_id'] for c in sources], ['source-blue', 'source-black'])
        self.assertEqual(sum(call[0] == 'generate' for call in self.images.calls), 6)

    async def test_unknown_only_resume(self):
        entry = self.entry()
        first = entry['task_ids'][0]
        self.store.begin_generation(first)
        await self.runner.run([entry])
        self.assertIn(('resume_generation', first), self.images.calls)
        self.assertNotIn(('generate', first), self.images.calls)
        self.images.calls.clear()
        with self.store.db:
            self.store.db.execute("UPDATE image_tasks SET upload_status='unknown',upload_receipt=NULL WHERE id=?", (first,))
        await self.runner.run([entry])
        self.assertIn(('resume_upload', first), self.images.calls)
        self.assertNotIn(('upload', first), self.images.calls)
        self.assertFalse(any(call[0] == 'generate' for call in self.images.calls))

    async def test_missing_business_field_no_network(self):
        entry = self.entry()
        del entry['product']['originalPrice']
        result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'not_ready')
        self.assertEqual(self.images.calls, [])
        self.assertEqual(self.client.calls, [])

    async def test_omitted_whole_source_color_blocked(self):
        entry = self.entry()
        entry['task_ids'] = entry['task_ids'][:3]
        result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'not_ready')
        self.assertEqual(self.images.calls, [])
        self.assertEqual(self.client.calls, [])

    async def test_missing_slot_no_submit(self):
        entry = self.entry()
        entry['task_ids'].pop()
        result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'not_ready')
        self.assertEqual(self.client.calls, [])

    async def test_unready_template_no_paid_actions(self):
        entry = self.entry()
        entry['selection'] = Selection('not_ready', 'no_match')
        await self.runner.run([entry])
        self.assertEqual(self.images.calls, [])
        self.assertEqual(self.client.calls, [])

    async def test_color_unknown_not_repeated(self):
        entry = self.entry()
        async def failed(*args):
            self.images.calls.append(('colors_failure', None))
            raise TimeoutError('不暴露服务细节')
        self.images.match_colors = failed
        await self.runner.run([entry])
        await self.runner.run([entry])
        self.assertEqual(sum(call[0] == 'colors_failure' for call in self.images.calls), 1)
        self.assertEqual(self.client.calls, [])

    async def test_batches_hundred_and_template_isolation(self):
        entries = [self.entry(i) for i in range(101)] + [self.entry(101, 'other')]
        async def prepared(entry):
            return {'product': entry['product'], 'colors': [{'name': '蓝', 'urls': ['https://image.test/a'] * 3}]}, []
        self.runner.prepare = prepared
        result = await self.runner.run(entries)
        groups = [value for name, value in self.client.calls if name == 'products']
        self.assertEqual([len(group) for group in groups], [100, 1, 1])
        self.assertEqual([value for name, value in self.client.calls if name == 'batch'], ['template', 'template', 'other'])
        self.assertEqual(len(result['results']), 3)

    async def test_frozen_ready_members_reused_without_prepare(self):
        entries = [self.entry(i) for i in range(3)]
        plan = self.directory / 'members.json'
        async def prepared(entry):
            if entry['product']['spu'] == '1':
                raise Blocked('单款未就绪')
            return {'product': entry['product'], 'colors': []}, []
        self.runner.prepare = prepared
        await self.runner.run(entries, submission_plan=plan)
        groups = [value for name, value in self.client.calls if name == 'products']
        self.assertEqual([[p['product']['spu'] for p in group] for group in groups], [['0', '2']])
        self.client.calls.clear()
        with patch.object(self.runner, 'prepare', side_effect=AssertionError('冻结后不得重算ready')):
            await self.runner.run(entries, submission_plan=plan)
        groups = [value for name, value in self.client.calls if name == 'products']
        self.assertEqual([[p['product']['spu'] for p in group] for group in groups], [['0', '2']])
        entries[0]['product']['title'] = '身份变化'
        with self.assertRaises(Blocked):
            await self.runner.run(entries, submission_plan=plan)

    async def test_logical_batch_limit_before_prepare(self):
        with patch.object(self.runner, 'prepare', side_effect=AssertionError('不得准备超量批次')):
            with self.assertRaises(Blocked):
                await self.runner.run([{'product': {'spu': str(i)}} for i in range(201)])
        self.assertEqual(self.client.calls, [])

    async def test_default_cli_read_only(self):
        entry = self.entry()
        before = (self.directory / 'images.sqlite3').read_bytes()
        output = io.StringIO()
        with patch('selection_pipeline.delivery_runner.execute', side_effect=AssertionError('禁止执行')), redirect_stdout(output):
            main(['--state-db', str(self.directory / 'images.sqlite3')])
        self.assertEqual(json.loads(output.getvalue())['execution'], 'read_only')
        self.assertEqual((self.directory / 'images.sqlite3').read_bytes(), before)

    async def test_partial_image_failure_never_submits(self):
        entry = self.entry()
        original = self.images.generate
        async def failed(task_id):
            if task_id.endswith('-2'):
                raise Blocked('not_ready:image_failed')
            await original(task_id)
        self.images.generate = failed
        result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'not_ready')
        self.assertEqual(self.client.calls, [])

    async def test_downstream_generated_titles_and_sizes_not_required(self):
        entry = self.entry()
        for key in ('title', 'englishTitle', 'sizeTable'):
            del entry['product'][key]
        result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'completed')
        submitted = next(value for name, value in self.client.calls if name == 'products')[0]['product']
        self.assertNotIn('englishTitle', submitted)
        self.assertNotIn('sizeTable', submitted)
        self.assertEqual(submitted['sizes'], ['S', 'M'])

    async def test_price_from_existing_spu_contract_not_fabricated(self):
        entry = self.entry()
        entry['product']['spu'] = 'AB12.5-CD123'
        del entry['product']['originalPrice']
        result = await self.runner.run([entry])
        self.assertEqual(result['results'][0]['state'], 'completed')
        submitted = next(value for name, value in self.client.calls if name == 'products')[0]['product']
        self.assertNotIn('originalPrice', submitted)

    async def test_empty_export_never_completed(self):
        async def empty(*args):
            return b''
        self.client.download_export = empty
        result = await self.runner.run([self.entry()])
        self.assertEqual(result['results'][0]['state'], 'not_ready')
        self.assertEqual(list(self.directory.glob('*.xlsx')), [])

    async def test_export_uses_beijing_first_save_date_and_preserves_bytes(self):
        from selection_pipeline.delivery_runner import identity
        data = await self.client.download_export('batch', 'export')
        instant = datetime(2026, 11, 12, 16, 30, tzinfo=timezone.utc)
        with patch.object(self.client, 'download_export', AsyncMock(return_value=data)), \
                patch('selection_pipeline.delivery_runner.datetime') as clock:
            clock.now.side_effect = lambda tz: instant.astimezone(tz)
            target = Path(await self.runner._save_export('batch', 'export'))
        self.assertEqual(target, self.directory.resolve() / '2026-11-13' / ('export-' + identity(['batch', 'export']) + '.xlsx'))
        clock.now.assert_called_once_with(timezone(timedelta(hours=8)))
        self.assertEqual(target.read_bytes(), data)
        self.assertTrue((self.directory / 'runner.sqlite3').is_file())
        self.assertTrue((self.directory / 'images.sqlite3').is_file())
        self.assertEqual(list(target.parent.iterdir()), [target])
        self.assertEqual(self.client.calls, [])

    async def test_export_cross_day_retry_reuses_original_date_without_rewrite(self):
        data = await self.client.download_export('batch', 'export')
        with patch.object(self.client, 'download_export', AsyncMock(return_value=data)), \
                patch('selection_pipeline.delivery_runner.datetime') as clock:
            clock.now.return_value = datetime(2026, 11, 12, tzinfo=timezone(timedelta(hours=8)))
            first = Path(await self.runner._save_export('batch', 'export'))
            original_mtime = first.stat().st_mtime_ns
            clock.now.return_value = datetime(2026, 11, 13, tzinfo=timezone(timedelta(hours=8)))
            restarted = DeliveryRunner(self.store, self.images, self.client, self.receipts, ['蓝', '黑'])
            second = Path(await restarted._save_export('batch', 'export'))
        self.assertEqual(first, second)
        self.assertEqual(first.parent.name, '2026-11-12')
        self.assertEqual(first.stat().st_mtime_ns, original_mtime)
        self.assertEqual(first.read_bytes(), data)
        self.assertFalse((self.directory / '2026-11-13').exists())
        self.assertEqual([path.resolve() for path in self.directory.rglob('*.xlsx')], [first])
        self.assertEqual(self.client.calls, [])

    async def test_export_legacy_root_file_reused_without_migration(self):
        from selection_pipeline.delivery_runner import identity
        data = await self.client.download_export('batch', 'export')
        target = self.directory / ('export-' + identity(['batch', 'export']) + '.xlsx')
        target.write_bytes(data)
        original_mtime = target.stat().st_mtime_ns
        with patch.object(self.client, 'download_export', AsyncMock(return_value=data)), \
                patch('selection_pipeline.delivery_runner.datetime') as clock:
            actual = await self.runner._save_export('batch', 'export')
        self.assertEqual(actual, str(target.resolve()))
        self.assertEqual(target.stat().st_mtime_ns, original_mtime)
        self.assertEqual(list(self.directory.rglob('*.xlsx')), [target])
        clock.now.assert_not_called()

    async def test_export_date_conflict_not_hidden_by_matching_root_file(self):
        from selection_pipeline.delivery_runner import identity
        data = await self.client.download_export('batch', 'export')
        filename = 'export-' + identity(['batch', 'export']) + '.xlsx'
        root = self.directory / filename
        root.write_bytes(data)
        dated = self.directory / '2026-11-11'
        dated.mkdir()
        conflict = dated / filename
        conflict.write_bytes(b'existing-different-content')
        with patch.object(self.client, 'download_export', AsyncMock(return_value=data)):
            with self.assertRaisesRegex(Blocked, 'export_content_conflict'):
                await self.runner._save_export('batch', 'export')
        self.assertEqual(root.read_bytes(), data)
        self.assertEqual(conflict.read_bytes(), b'existing-different-content')
        self.assertEqual(len(list(self.directory.rglob('*.xlsx'))), 2)

    async def test_export_only_reuses_valid_calendar_date_directories(self):
        from selection_pipeline.delivery_runner import identity
        filename = 'export-' + identity(['batch', 'export']) + '.xlsx'
        for name in ('2026-02-29', '2026-13-01', '0000-01-01', '2026-1-01', '２０２６-１１-１２', 'archive'):
            directory = self.directory / name
            directory.mkdir()
            (directory / filename).write_bytes(b'unrelated-content')
        data = await self.client.download_export('batch', 'export')
        valid = self.directory / '2024-02-29'
        valid.mkdir()
        target = valid / filename
        target.write_bytes(data)
        with patch.object(self.client, 'download_export', AsyncMock(return_value=data)):
            actual = await self.runner._save_export('batch', 'export')
        self.assertEqual(actual, str(target.resolve()))
        self.assertEqual(target.read_bytes(), data)

    async def test_export_rejects_symlink_paths(self):
        from selection_pipeline.delivery_runner import identity
        filename = 'export-' + identity(['batch', 'export']) + '.xlsx'
        dated = self.directory / '2026-11-12'
        dated.mkdir()
        paths = [self.directory, self.directory.parent, self.directory / filename,
                 dated, dated / filename]
        for linked in paths:
            with self.subTest(path=str(linked)), \
                    patch.object(Path, 'is_symlink', autospec=True, side_effect=lambda path: path == linked):
                with self.assertRaisesRegex(Blocked, 'export_symlink'):
                    await self.runner._save_export('batch', 'export')
        self.assertEqual(list(self.directory.rglob('*.xlsx')), [])

    async def test_export_different_content_never_overwritten(self):
        from selection_pipeline.delivery_runner import identity
        target = self.directory / ('export-' + identity(['batch', 'export']) + '.xlsx')
        target.write_bytes(b'existing-different-content')
        with self.assertRaises(Blocked):
            await self.runner._save_export('batch', 'export')
        self.assertEqual(target.read_bytes(), b'existing-different-content')

    async def test_trimmed_size_or_missing_measurement_blocked(self):
        entry = self.entry()
        entry['product']['sizes'] = ['S']
        await self.runner.run([entry])
        self.assertEqual(self.images.calls, [])
        entry['product']['sizes'] = ['S', 'M']
        entry['product']['sizeTable']['rows'][0]['values'] = {'waist': 'not-a-number'}
        await self.runner.run([entry])
        self.assertEqual(self.images.calls, [])


if __name__ == '__main__':
    unittest.main()
