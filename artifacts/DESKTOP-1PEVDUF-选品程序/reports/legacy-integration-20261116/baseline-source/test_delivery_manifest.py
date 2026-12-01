"""自动组装清单到真实编排器的离线验收，不执行网络。"""

from contextlib import redirect_stdout
from copy import deepcopy
from decimal import Decimal
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from selection_pipeline.autoexcel import Selection
from selection_pipeline.autoexcel.adapter import _candidate
from selection_pipeline.delivery_manifest import build_manifest, main, read_palette, persist_entries
from selection_pipeline.delivery_runner import DeliveryRunner, RunnerStore
from selection_pipeline.image_delivery import DeliveryStore, encoded, now
from test_delivery_runner import FakeClient, FakeImages


class ElasticityTests(unittest.TestCase):
    fields = [{'name': '面料', 'options': ['中弹', '微弹', '高弹', '无弹']}]

    def prepare(self, product, fields=None, evidence=()):
        from selection_pipeline.delivery_manifest import prepare_elasticity
        before = deepcopy(product)
        result = prepare_elasticity(product, self.fields if fields is None else fields, evidence)
        self.assertEqual(product, before)
        return result

    def test_explicit_values_not_overwritten(self):
        for value in ('中弹', '微弹', '高弹', '无弹'):
            with self.subTest(value=value):
                result, audit = self.prepare({'attributes': {'面料': value}})
                self.assertEqual(result['attributes']['面料'], value)
                self.assertEqual(audit['basis'], 'retained_explicit_value')

    def test_missing_defaults_not_supplier_proof(self):
        for attributes in ({}, {'面料': None}, {'面料': ''}):
            result, audit = self.prepare({'attributes': attributes})
            self.assertEqual(result['attributes']['面料'], '无弹')
            self.assertEqual(audit['basis'], 'user_default_not_measured')

    def test_invalid_values_are_audited_not_explicit(self):
        for value in ('棉', '弹力', '超高弹', ['中弹'], True):
            result, audit = self.prepare({'attributes': {'面料': value}})
            self.assertEqual(result['attributes']['面料'], '无弹')
            self.assertEqual(audit['basis'], 'user_default_not_measured')
            self.assertEqual(audit['input_value'], value)
            self.assertIn('warning', audit)

    def test_source_evidence_precedes_default(self):
        result, audit = self.prepare({}, evidence=[{'path': 'source.attributes.面料', 'value': '微弹'}])
        self.assertEqual(result['attributes']['面料'], '微弹')
        self.assertEqual(audit['basis'], 'explicit_source_evidence')

    def test_conflicting_evidence_blocks_default(self):
        with self.assertRaises(ValueError):
            self.prepare({}, evidence=[{'value': '微弹'}, {'value': '高弹'}])

    def test_only_elasticity_fabric_is_changed(self):
        product = {'attributes': {'季节': '春/秋', '材质': '棉', '弹性': '高弹'}, 'fieldValues': {'AB': '原值'}}
        result, _ = self.prepare(product)
        self.assertEqual({k: v for k, v in result['attributes'].items() if k != '面料'}, product['attributes'])
        self.assertEqual(result['fieldValues'], product['fieldValues'])
        for fields in ([], [{'name': '面料', 'options': ['棉', '麻']}],
                       [{'name': '弹性', 'options': ['中弹', '微弹', '高弹', '无弹']}],
                       [{'name': '面料', 'options': ['微弹', '无弹']}]):
            unchanged, audit = self.prepare(product, fields)
            self.assertEqual(unchanged, product)
            self.assertIsNone(audit)

    def test_default_is_idempotent(self):
        result, _ = self.prepare({})
        repeated, _ = self.prepare(result)
        self.assertEqual(repeated, result)


class ManifestTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.path = self.directory / 'images.sqlite3'
        self.store = DeliveryStore(self.path)
        self.frozen = {'generation': 4, 'source': {'spu': 'REAL-001', 'title': '真实长裤标题', 'originalPrice': '12.50'},
                       'summary': {}, 'spec': {'data': {'color_size_consistency': {'colors': [
                           {'color_option_id': 'blue-id', 'normalized_sizes': ['S', 'M']},
                           {'color_option_id': 'black-id', 'normalized_sizes': ['S', 'M']}]}}}, 'blocked_data': []}
        with self.store.db:
            self.store.db.execute('INSERT INTO image_snapshots VALUES(?,?,?)', ('snapshot', 'not-opened', now()))
            self.store.db.execute('INSERT INTO image_products VALUES(?,?,?,?,?)',
                                  ('snapshot', '1688:actual-id', 'long_pants', 1, encoded(self.frozen)))
            for color in ('blue-id', 'black-id'):
                for slot in (1, 2, 3):
                    payload = {'product_key': '1688:actual-id', 'generation': 4, 'color': {'color_option_id': color},
                               'slot': slot, 'depends_on': color + '-1' if slot > 1 else None,
                               'normalized_sizes': ['S', 'M'], 'original_images': ['https://source.test/' + color],
                               'original_option': {'name': color}, 'blocked_config': [], 'blocked_data': []}
                    self.store.db.execute('INSERT INTO image_tasks(id,payload_json,generation_status,updated_at) VALUES(?,?,?,?)',
                                          (color + '-' + str(slot), encoded(payload), 'planned', now()))
        self.calls = []
        outer = self
        class Adapter:
            async def adapt(inner, context, selector):
                outer.calls.append(context)
                detail = {'id': 'dynamic-template', 'status': 'enabled', 'shopId': None, 'category': '真实裤装类目',
                          'version': 'Y2', 'contractFingerprint': 'hash', 'parsed': {'contractSha256': 'hash',
                          'contract': {'valid': True, 'fields': [], 'sizeProfiles': [
                              {'group': '成人', 'type': '常规', 'sizes': ['S', 'M']}]}}}
                candidate = _candidate(detail, detail, context)
                await selector({'product': context.as_payload(), 'candidates': [{'templateId': 'dynamic-template'}]})
                return Selection('ready', 'matched', 'dynamic-template', (candidate,), '实际语义匹配', 'Y2', 'hash')
        self.adapter = Adapter()

    async def asyncTearDown(self):
        self.store.close()
        self.temp.cleanup()

    async def selector(self, payload):
        self.assertEqual(payload['product']['category'], 'long_pants')
        return {'status': 'matched', 'templateId': 'dynamic-template', 'reason': '实际语义匹配'}

    async def build(self):
        return await build_manifest(self.path, template_adapter=self.adapter, selector=self.selector, palette=['蓝', '黑'])

    def save_frozen(self):
        with self.store.db:
            self.store.db.execute('UPDATE image_products SET frozen_json=?', (encoded(self.frozen),))

    async def test_parallel_static_missing_price_or_images_never_adapts(self):
        for missing in ('price', 'images'):
            self.frozen['source']['originalPrice'] = '12.50'
            if missing == 'price':
                self.frozen['source'].pop('originalPrice')
            self.save_frozen()
            with self.store.db:
                for row in self.store.db.execute('SELECT id,payload_json FROM image_tasks').fetchall():
                    payload = json.loads(row['payload_json'])
                    payload['original_images'] = [] if missing == 'images' else ['https://source.test/image']
                    self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(payload), row['id']))
            self.calls.clear()
            result = await build_manifest(self.path, template_adapter=self.adapter, selector=self.selector,
                                          palette=['蓝', '黑'], adapt_concurrency=8)
            self.assertEqual(self.calls, [])
            self.assertEqual(len(result['entries']), 0)

    async def test_parallel_adaptation_gate_stable_order_and_failure_isolation(self):
        import asyncio
        from unittest.mock import patch
        import selection_pipeline.delivery_manifest as module
        row = {'snapshot_id': 'snapshot', 'product_key': '1688:actual-id', 'class': 'long_pants', 'frozen': self.frozen}
        rows = [deepcopy(row) for _ in range(5)]
        original = module._assemble
        index = iter(range(5))
        def assemble(*args):
            entry, reasons, context = original(*args)
            entry['product']['spu'] = 'SPU-' + str(next(index))
            return entry, reasons, context
        active, peak, count = 0, 0, 0
        adapter = self.adapter
        async def adapt(context, selector):
            nonlocal active, peak, count
            count += 1
            current = count
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.001)
            active -= 1
            if current == 2:
                raise RuntimeError('单商品错误')
            return await adapter.adapt(context, selector)
        class ParallelAdapter:
            pass
        parallel = ParallelAdapter()
        parallel.adapt = adapt
        tasks = []
        for task in self.store.db.execute('SELECT id,payload_json,generation_status FROM image_tasks'):
            tasks.append({'id': task['id'], 'payload': json.loads(task['payload_json']), 'generation_status': task['generation_status']})
        with patch.object(module, 'read_snapshot', return_value=('snapshot', rows, tasks)), patch.object(module, '_assemble', side_effect=assemble):
            result = await build_manifest(self.path, template_adapter=parallel, selector=self.selector, palette=['蓝', '黑'], adapt_concurrency=2)
        self.assertEqual(peak, 2)
        self.assertEqual(len(result['entries']), 4)
        self.assertEqual(len(result['reports']), 1)
        self.assertEqual([e['product']['spu'] for e in result['entries']], ['SPU-0', 'SPU-2', 'SPU-3', 'SPU-4'])

    async def test_automatic_manifest_to_runner_two_colors_three_slots(self):
        before = self.path.read_bytes()
        manifest = await self.build()
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(manifest['summary']['ready'], 1)
        entry = manifest['entries'][0]
        self.assertEqual(entry['source_product_key'], '1688:actual-id')
        self.assertEqual(entry['generation'], 4)
        self.assertEqual(entry['source_color_ids'], ['blue-id', 'black-id'])
        self.assertEqual(len(entry['task_ids']), 6)
        self.assertEqual(entry['product']['spu'], 'REAL-001')
        self.assertEqual(entry['product']['originalPrice'], '12.50')
        self.assertEqual(entry['product']['sizes'], ['S', 'M'])
        self.assertIsInstance(entry['selection'], Selection)
        receipts = RunnerStore(self.directory / 'runner.sqlite3')
        try:
            client = FakeClient()
            images = FakeImages(self.store, self.directory)
            result = await DeliveryRunner(self.store, images, client, receipts, manifest['palette']).run(manifest['entries'])
            self.assertEqual(result['results'][0]['state'], 'completed')
            submitted = next(v for k, v in client.calls if k == 'products')
            self.assertEqual([len(c['urls']) for c in submitted[0]['colors']], [3, 3])
            self.assertEqual(len(result['results'][0]['source_colors']), 2)
        finally:
            receipts.close()

    async def test_elasticity_manifest_and_prepare_chain(self):
        original_adapt = self.adapter.adapt
        async def adapt(*args):
            selection = await original_adapt(*args)
            selection.candidates[0].template['parsed']['contract']['fields'] = deepcopy(ElasticityTests.fields)
            return selection
        self.adapter.adapt = adapt
        for title, expected, basis in (('真实长裤标题', '无弹', 'user_default_not_measured'),
                                       ('真实微弹长裤', '微弹', 'explicit_source_evidence')):
            self.frozen['source']['title'] = title
            self.save_frozen()
            before = self.path.read_bytes()
            manifest = await self.build()
            self.assertEqual(self.path.read_bytes(), before)
            entry = manifest['entries'][0]
            self.assertEqual(entry['product']['attributes']['面料'], expected)
            self.assertEqual(entry['attribute_preparation']['面料']['basis'], basis)
            receipts = RunnerStore(self.directory / (expected + '.sqlite3'))
            try:
                images = FakeImages(self.store, self.directory)
                runner = DeliveryRunner(self.store, images, FakeClient(), receipts, manifest['palette'])
                prepared, evidence = await runner.prepare(entry)
                self.assertEqual(prepared['product']['attributes']['面料'], expected)
                self.assertEqual(evidence[0]['attribute_preparation']['面料']['basis'], basis)
            finally:
                receipts.close()

    async def test_prepare_old_manifest_applies_default(self):
        manifest = await self.build()
        entry = manifest['entries'][0]
        entry['selection'].candidates[0].template['parsed']['contract']['fields'] = deepcopy(ElasticityTests.fields)
        receipts = RunnerStore(self.directory / 'old-manifest.sqlite3')
        try:
            runner = DeliveryRunner(self.store, FakeImages(self.store, self.directory), FakeClient(), receipts, manifest['palette'])
            prepared, evidence = await runner.prepare(entry)
            self.assertEqual(prepared['product']['attributes']['面料'], '无弹')
            self.assertEqual(evidence[0]['attribute_preparation']['面料']['basis'], 'user_default_not_measured')
            self.assertNotIn('attributes', entry['product'])
        finally:
            receipts.close()

    async def test_missing_range_generic_and_conflicting_price_block(self):
        source = deepcopy(self.frozen['source'])
        for value in (None, '12-20', {'min': 12, 'max': 20}, True):
            self.frozen['source'] = {**source, 'originalPrice': value}
            self.save_frozen()
            result = await self.build()
            self.assertEqual(result['summary']['missing_price'], 1)
            self.assertEqual(result['entries'], [])
        self.frozen['source'] = {'spu': 'REAL', 'title': '标题', 'price': '12.50'}
        self.save_frozen()
        self.assertEqual((await self.build())['summary']['missing_price'], 1)
        self.assertEqual(self.calls, [])

    async def test_missing_spu_never_derived_from_1688_id_or_price(self):
        del self.frozen['source']['spu']
        self.save_frozen()
        result = await self.build()
        self.assertIn('missing_source_spu', result['reports'][0]['reasons'])
        self.assertEqual(result['entries'], [])

    def add_sku_quotes(self, amount='12.50'):
        spec = self.frozen['spec']['data']
        spec['skus'] = []
        spec['retained_spec'] = {'sales_skus': []}
        for color in spec['color_size_consistency']['colors']:
            color['sku_ids'] = []
            for size in color['normalized_sizes']:
                sku_id = color['color_option_id'] + '-' + size
                color['sku_ids'].append(sku_id)
                spec['retained_spec']['sales_skus'].append({'sku_id': sku_id})
                spec['skus'].append({'sku_id': sku_id, 'price': {
                    'amount': amount, 'currency': 'CNY', 'status': 'available',
                    'basis': 'detail_html_sku_original_quote_without_promotion', 'source': 'real.original.quote'}})
        return spec

    async def test_internal_spu_is_traceable_stable_and_not_price_encoded(self):
        source = self.frozen['source']
        del source['spu']
        source.update(source_platform='1688', product_id='actual_id')
        # 内部标识只接受无歧义安全源ID；不从缺失source字段反推。
        with self.store.db:
            self.store.db.execute("UPDATE image_products SET product_key='1688:actual_id'")
            for row in self.store.db.execute('SELECT id,payload_json FROM image_tasks').fetchall():
                payload = json.loads(row['payload_json'])
                payload['product_key'] = '1688:actual_id'
                self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (encoded(payload), row['id']))
        self.save_frozen()
        manifest = await self.build()
        entry = manifest['entries'][0]
        self.assertEqual(entry['identity_kind'], 'internal_source_product')
        self.assertEqual(entry['product']['spu'], 'INT-1688-actual_id')
        self.assertNotIn('identity_kind', entry['product'])
        receipts = RunnerStore(self.directory / 'runner.sqlite3')
        try:
            runner = DeliveryRunner(self.store, FakeImages(self.store, self.directory), FakeClient(), receipts, manifest['palette'])
            self.assertEqual(len(runner.check(entry)), 2)
        finally:
            receipts.close()
        source['originalPrice'] = '15'
        self.save_frozen()
        self.assertEqual((await self.build())['entries'][0]['product']['spu'], entry['product']['spu'])
        source['product_id'] = 'wrong_id'
        self.save_frozen()
        self.assertIn('missing_source_spu', (await self.build())['reports'][0]['reasons'])

    async def test_all_retained_cny_quotes_map_without_picking_wholesale_or_dropship(self):
        del self.frozen['source']['originalPrice']
        self.frozen['source']['source_fields'] = {'代发价': '15', '批发价': '10'}
        spec = self.add_sku_quotes()
        spec['skus'][0]['price'].update(basis='detail_html_sku_discount_quote', source='real.discount.quote')
        spec['skus'].append({'sku_id': 'removed-thermal', 'price': {'amount': '999', 'currency': 'USD'}})
        self.save_frozen()
        result = await self.build()
        entry = result['entries'][0]
        self.assertEqual(entry['product']['originalPrice'], '12.50')
        evidence = entry['price_evidence']['retained_sku_quotes']
        self.assertEqual(evidence['currency'], 'CNY')
        self.assertEqual(evidence['semantics'], 'retained_sku_quote_not_final_settlement')
        self.assertEqual(len(evidence['quotes']), 4)
        self.assertEqual(evidence['quotes'][0]['price']['basis'], 'detail_html_sku_discount_quote')

    async def test_retained_price_invalid_missing_currency_and_identity_block(self):
        base = deepcopy(self.frozen)
        cases = [('amount', None, 'retained_sku_price_unavailable'),
                 *[('amount', value, 'retained_sku_price_unavailable')
                   for value in ('', '12-20', 'NaN', 'Infinity', '0', '-1', True, {}, '1.1234567')],
                 ('currency', 'USD', 'retained_sku_price_currency'),
                 ('currency', None, 'retained_sku_price_currency'),
                 ('status', 'unavailable', 'retained_sku_price_unavailable'),
                 ('basis', 'retail_price', 'retained_sku_price_semantics'),
                 ('source', '', 'retained_sku_price_semantics'),
                 ('source', None, 'retained_sku_price_semantics')]
        for field, value, reason in cases:
            self.frozen = deepcopy(base)
            spec = self.add_sku_quotes()
            spec['skus'][0]['price'][field] = value
            self.save_frozen()
            result = await self.build()
            self.assertEqual(result['entries'], [])
            self.assertIn(reason, result['reports'][0]['reasons'])
            self.assertEqual(result['summary']['missing_price'], int(reason == 'retained_sku_price_unavailable'))
        for mutation in ('missing', 'duplicate', 'retained_mismatch', 'invalid_retained_id', 'duplicate_retained_id',
                         'duplicate_color_id', 'missing_quote'):
            self.frozen = deepcopy(base)
            spec = self.add_sku_quotes()
            if mutation == 'missing':
                spec['skus'].pop()
            elif mutation == 'duplicate':
                spec['skus'].append(deepcopy(spec['skus'][0]))
            elif mutation == 'retained_mismatch':
                spec['retained_spec']['sales_skus'].pop()
            elif mutation == 'invalid_retained_id':
                spec['retained_spec']['sales_skus'][0]['sku_id'] = []
            elif mutation == 'duplicate_retained_id':
                spec['retained_spec']['sales_skus'][0] = deepcopy(spec['retained_spec']['sales_skus'][1])
            elif mutation == 'duplicate_color_id':
                spec['color_size_consistency']['colors'][0]['sku_ids'].append('blue-id-S')
            else:
                spec['skus'][0].pop('price')
            self.save_frozen()
            result = await self.build()
            self.assertEqual(result['entries'], [])
            expected = 'retained_sku_price_unavailable' if mutation == 'missing_quote' else 'retained_sku_price_identity'
            self.assertIn(expected, result['reports'][0]['reasons'])

    async def test_retained_max_overrides_old_spu_summaries_and_encoded_price(self):
        spec = self.add_sku_quotes('15')
        spec['skus'][0]['price']['amount'] = '16.25'
        self.frozen['source']['spu'] = 'AB99-CD001'
        for old_price in ('12.50', '999', None, '12-20'):
            with self.subTest(old_price=old_price):
                self.frozen['source']['originalPrice'] = old_price
                self.frozen['source']['source_fields'] = {'purchase_price': '888'}
                spec['original_price'] = '777'
                self.save_frozen()
                before = self.path.read_bytes()
                result = await self.build()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(result['reports'], [])
                self.assertEqual(result['entries'][0]['product']['originalPrice'], '16.25')
        # 有旧价也不能掩盖最终保留SKU缺价。
        spec['skus'][-1]['price']['amount'] = None
        self.save_frozen()
        result = await self.build()
        self.assertEqual(result['entries'], [])
        self.assertIn('retained_sku_price_unavailable', result['reports'][0]['reasons'])

    async def test_retained_max_keeps_lower_quotes_and_ignores_filtered_high_prices(self):
        spec = self.add_sku_quotes('12.50')
        spec['skus'][1]['price']['amount'] = '13.75'
        spec['skus'].extend([
            {'sku_id': 'removed-thermal', 'price': {'amount': '999', 'currency': 'CNY'}},
            {'sku_id': 'removed-size', 'price': {'amount': '888', 'currency': 'CNY'}},
        ])
        before = deepcopy(self.frozen)
        self.save_frozen()
        snapshot = self.path.read_bytes()
        result = await self.build()
        self.assertEqual(self.path.read_bytes(), snapshot)
        self.assertEqual(self.frozen, before)
        entry = result['entries'][0]
        self.assertEqual(entry['product']['originalPrice'], '13.75')
        evidence = entry['price_evidence']['retained_sku_quotes']
        self.assertEqual(evidence['policy'], 'max_retained_sku_quote')
        self.assertEqual(evidence['min_amount'], '12.50')
        self.assertEqual(evidence['max_amount'], '13.75')
        self.assertEqual(evidence['price_difference'], '1.25')
        self.assertEqual(evidence['selected_sku_ids'], ['blue-id-M'])
        self.assertEqual(evidence['quotes'], [{'sku_id': sku['sku_id'], 'price': sku['price']}
                                               for sku in spec['skus'][:4]])
        self.assertEqual(len(spec['retained_spec']['sales_skus']), 4)

    def test_decimal_quotes_and_equal_max_identity_are_exact(self):
        from selection_pipeline.delivery_manifest import _retained_sku_price
        for amounts in ((Decimal('0.100001'), Decimal('0.300003'), Decimal('0.300003'), Decimal('0.200002')),
                        (Decimal('12.50'), Decimal('12.500'), Decimal('12.5'), Decimal('12.5000'))):
            with self.subTest(amounts=amounts):
                spec = self.add_sku_quotes()
                for sku, amount in zip(spec['skus'], amounts):
                    sku['price']['amount'] = amount
                before = deepcopy(spec)
                price, issue, evidence = _retained_sku_price(spec)
                self.assertIsNone(issue)
                self.assertEqual(Decimal(price), max(amounts))
                self.assertEqual(Decimal(evidence['min_amount']), min(amounts))
                self.assertEqual(Decimal(evidence['max_amount']), max(amounts))
                self.assertEqual(Decimal(evidence['price_difference']), max(amounts) - min(amounts))
                self.assertEqual(evidence['selected_sku_ids'], [sku['sku_id'] for sku, amount
                                                               in zip(spec['skus'], amounts) if amount == max(amounts)])
                self.assertEqual(spec, before)
                self.assertEqual([q['price']['amount'] for q in evidence['quotes']], list(amounts))

    async def test_entries_export_blocks_without_fake_selection(self):
        path = self.directory / 'entries.json'
        blocked = await build_manifest(self.path, palette=['蓝', '黑'])
        self.assertEqual(persist_entries(blocked, path)['state'], 'blocked')
        self.assertFalse(path.exists())
        ready = await self.build()
        self.assertEqual(persist_entries(ready, path)['state'], 'saved')
        from selection_pipeline.delivery_runner import read_entries
        self.assertEqual(read_entries(path)[0]['selection'].state, 'ready')
        with self.assertRaises(FileExistsError):
            persist_entries(ready, path)

    async def test_explicit_shop_id_restricts_template_evidence(self):
        result = await build_manifest(self.path, template_adapter=self.adapter,
                                      selector=self.selector, palette=['蓝', '黑'], shop_id='654')
        self.assertEqual(self.calls[0].shop_id, '654')
        self.assertEqual(result['entries'], [])
        self.assertIn('template_evidence_mismatch', result['reports'][0]['reasons'])

    async def test_missing_template_blocks_without_paid_actions(self):
        async def no_match(context, selector):
            return Selection('not_ready', 'no_match')
        self.adapter.adapt = no_match
        result = await self.build()
        self.assertIn('template_not_ready', result['reports'][0]['reasons'])
        self.assertEqual(result['entries'], [])

    async def test_omitted_whole_source_color_or_slot_blocks(self):
        with self.store.db:
            self.store.db.execute("DELETE FROM image_tasks WHERE id LIKE 'black-id-%'")
        result = await self.build()
        self.assertIn('incomplete_source_colors', result['reports'][0]['reasons'])
        self.assertEqual(self.calls, [])

    async def test_frozen_config_reported_not_repaired_or_reselected(self):
        row = self.store.db.execute('SELECT id,payload_json FROM image_tasks LIMIT 1').fetchone()
        payload = json.loads(row['payload_json'])
        payload['blocked_config'] = ['IMAGE_DELIVERY_PROVIDER']
        with self.store.db:
            self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (encoded(payload), row['id']))
        before = self.path.read_bytes()
        result = await self.build()
        self.assertIn('frozen_config_blocked', result['reports'][0]['reasons'])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(self.calls, [])

    async def test_default_cli_never_loads_env_or_connects(self):
        before = self.path.read_bytes()
        output = io.StringIO()
        with patch('selection_pipeline.config.load_env', side_effect=AssertionError('不读环境文件')), \
                patch('urllib.request.OpenerDirector.open', side_effect=AssertionError('禁止网络')), redirect_stdout(output):
            # 同步CLI在异步测试的工作线程执行，避免嵌套asyncio.run。
            import asyncio
            await asyncio.to_thread(main, ['--state-db', str(self.path)])
        result = json.loads(output.getvalue())
        self.assertEqual(result['execution'], 'read_only_plan')
        self.assertNotIn('source', output.getvalue())
        self.assertEqual(self.path.read_bytes(), before)

    async def test_empty_data_blocker_does_not_inherit_configuration_blocker(self):
        with self.store.db:
            for row in self.store.db.execute('SELECT id,payload_json FROM image_tasks').fetchall():
                payload = json.loads(row['payload_json'])
                payload.update(blocked_config=['PROVIDER'], blocked_data=[])
                self.store.db.execute("UPDATE image_tasks SET payload_json=?,generation_status='blocked' WHERE id=?",
                                      (encoded(payload), row['id']))
        result = await self.build()
        reasons = result['reports'][0]['reasons']
        self.assertIn('frozen_config_blocked', reasons)
        self.assertNotIn('frozen_data_blocked', reasons)
        self.assertNotIn('frozen_task_blocked', reasons)

    async def test_nested_source_fields_keep_prices_without_choosing_purchase_policy(self):
        self.frozen['source'] = {'source_fields': {'货号': 'REAL-001', '商品标题': '原始标题',
                                                  '代发价': '12.50', '批发价': '11.00'}}
        self.save_frozen()
        result = await self.build()
        self.assertEqual(result['summary']['missing_price'], 0)
        self.assertEqual(result['summary']['purchase_price_semantics_unmapped'], 1)
        report = result['reports'][0]
        self.assertEqual(report['price_evidence'], {'代发价': '12.50', '批发价': '11.00'})
        self.assertNotIn('missing_source_spu', report['reasons'])
        self.assertNotIn('missing_original_title', report['reasons'])
        self.assertEqual(self.calls, [])
        self.frozen['source']['source_fields']['originalPrice'] = '12.50'
        self.save_frozen()
        self.assertEqual((await self.build())['summary']['ready'], 1)

    async def test_read_injected_palette_and_price_spu_conflict(self):
        path = self.directory / 'palette.json'
        path.write_text('["蓝","黑"]', encoding='utf-8')
        self.assertEqual(read_palette(path), ('蓝', '黑'))
        text_path = self.directory / '真实字典.txt'
        text_path.write_text('\ufeff 蓝 \n\n黑\n', encoding='utf-8')
        self.assertEqual(read_palette(text_path), ('蓝', '黑'))
        self.frozen['source']['spu'] = 'AB99-CD001'
        self.save_frozen()
        result = await self.build()
        self.assertIn('spu_price_conflict', result['reports'][0]['reasons'])


if __name__ == '__main__':
    unittest.main()
