"""图片任务离线测试；所有数据与产物均在临时目录，无网络调用。"""

import asyncio
from contextlib import closing
import copy
import io
import json
from contextlib import redirect_stdout
from unittest.mock import patch
from pathlib import Path
import sqlite3
import tempfile
import unittest

from selection_pipeline.image_delivery import DeliveryStore, configuration, read_candidates
from selection_pipeline.stages import StageHandlers
from selection_pipeline.storage import Storage
from test_text_business_rules import context, FakeModel, RULES


class ImageDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / 'source.db'
        self.storage = Storage(self.source)
        self.store = DeliveryStore(self.root / 'images.db')
        self.config = {'provider': 'legacy', 'blocked_config': [], 'prompts': {
            slot: {'text': '离线商品展示' + str(slot), 'version': 'v' + str(slot)} for slot in (1, 2, 3)}}

    def tearDown(self):
        self.store.close()
        self.storage.close()
        self.temp.cleanup()

    def add_candidate(self, number, image=True, ctx=None):
        ctx = ctx if ctx is not None else context(labels=('蓝色', '黑色加绒'))
        options = ctx['sku']['result']['data']['specifications'][0]['options']
        options[0]['image'] = 'https://images.example.test/blue.png' if image else ''
        spec = asyncio.run(StageHandlers(FakeModel(), RULES).spec(ctx))
        batch = self.storage.flow_enqueue([{'product_id': str(number), 'title': '长裤',
                                           'main_image': 'https://images.example.test/main.png'}], RULES)
        product = self.storage.flow_products(batch)[0]
        run = self.storage.db.execute('SELECT id FROM flow_runs WHERE batch_id=?', (batch,)).fetchone()[0]
        summary = {'state': 'candidate', 'rule_versions': ['test'],
                   'category': {'data': {'category': 'long_pants'}}}
        with self.storage.db:
            self.storage.db.execute('UPDATE flow_products SET summary_json=? WHERE id=?', (json.dumps(summary), product['id']))
            self.storage.db.execute("INSERT INTO flow_tasks(id,run_id,stage,status,result,updated_at) VALUES(?,?,'spec','succeeded',?,'test')",
                                    ('spec-' + str(number), run, json.dumps(spec)))
        return batch

    def test_frozen_retained_colors_identity_read_only_and_batches(self):
        for number in range(1, 102):
            self.add_candidate(number)
        before = self.storage.db.total_changes
        first = self.store.freeze(self.source, self.config)
        self.assertEqual(first['products'], 101)
        self.assertEqual(len(first['task_ids']), 303)
        self.assertEqual(self.storage.db.total_changes, before)
        batches = list(self.store.db.execute('SELECT batch_number,COUNT(*) FROM image_products GROUP BY batch_number'))
        self.assertEqual([tuple(row) for row in batches], [(1, 100), (2, 1)])
        task = self.store.task(first['task_ids'][0])
        self.assertEqual(task['payload']['color']['color_option_id'], 'o0')
        self.assertEqual(task['payload']['sku_ids'], ['s0'])
        self.assertEqual(task['payload']['normalized_sizes'], ['XL'])
        self.assertNotIn('main.png', str(task['payload']))
        self.assertEqual(first, self.store.freeze(self.source, self.config))
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM image_tasks').fetchone()[0], 303)
        with closing(sqlite3.connect(self.source.resolve().as_uri() + '?mode=ro', uri=True)) as db:
            with self.assertRaises(sqlite3.OperationalError):
                db.execute('DELETE FROM flow_products')

    def test_v4_filtered_skus_sizes_flow_to_freeze_and_manifest(self):
        from collections import defaultdict
        from selection_pipeline.delivery_manifest import _assemble, read_snapshot
        ctx = context(labels=('蓝色', '黑色'), size='XXL')
        raw = ctx['sku']['result']['data']
        raw['specifications'][1]['options'].append({'option_id': 'outside', 'value': '3XL'})
        raw['skus'][1]['option_ids'][-1] = 'outside'
        raw['skus'].append({'sku_id': 'blue-outside', 'option_ids': ['o0', 'outside']})
        for sku in raw['skus']:
            sku['price'] = {'status': 'available', 'currency': 'CNY',
                            'amount': '12.50' if sku['sku_id'] == 's0' else '99',
                            'basis': 'detail_html_sku_original_quote_without_promotion',
                            'source': '离线原始报价证据'}
        self.add_candidate(1, ctx=ctx)
        result = self.store.freeze(self.source, self.config, require_rule_version='text-business-v4-s-to-2xl')
        self.assertEqual(len(result['task_ids']), 3)
        for task_id in result['task_ids']:
            payload = self.store.task(task_id)['payload']
            self.assertEqual(payload['sku_ids'], ['s0'])
            self.assertEqual(payload['normalized_sizes'], ['2XL'])
            self.assertEqual(payload['color']['color_option_id'], 'o0')
            self.assertEqual(payload['blocked_data'], [])
        _, rows, tasks = read_snapshot(self.root / 'images.db')
        index = defaultdict(list)
        for task in tasks:
            payload = task['payload']
            index[(payload['product_key'], payload['generation'])].append(task)
        entry, reasons, _ = _assemble(rows[0], index)
        self.assertEqual(reasons, [])
        self.assertEqual(entry['product']['sizes'], ['2XL'])
        self.assertEqual(entry['product']['originalPrice'], '12.50')
        self.assertEqual(entry['source_color_ids'], ['o0'])
        self.assertEqual(len(rows[0]['frozen']['spec']['data']['skus']), 3)

    def test_missing_color_image_never_falls_back_to_main_image(self):
        self.add_candidate(1, image=False)
        result = self.store.freeze(self.source, self.config)
        task = self.store.task(result['task_ids'][0])
        self.assertEqual(task['generation_status'], 'blocked')
        self.assertEqual(task['payload']['original_images'], [])
        self.assertIn('original_color_images:o0', task['payload']['blocked_data'])
        with self.assertRaises(ValueError):
            self.store.begin_generation(task['id'])

    def test_unknown_generation_and_upload_are_independent(self):
        self.add_candidate(1)
        ids = self.store.freeze(self.source, self.config)['task_ids']
        with self.assertRaises(ValueError):
            self.store.begin_generation(ids[1])
        self.store.begin_generation(ids[0])
        with self.assertRaises(ValueError):
            self.store.begin_generation(ids[0])
        self.store.generation_receipt(ids[0], {'request_id': 'real-offline-fixture'})
        with self.assertRaises(ValueError):
            self.store.begin_generation(ids[0])
        artifact = self.root / 'fixture.png'
        artifact.write_bytes(b'offline-test')
        self.store.generation_receipt(ids[0], {'request_id': 'real-offline-fixture'}, str(artifact))
        self.store.begin_generation(ids[1])
        self.store.begin_upload(ids[0])
        with self.assertRaises(ValueError):
            self.store.begin_upload(ids[0])
        self.store.upload_receipt(ids[0], {'remote_id': 'offline-upload', 'url': 'https://images.example.test/result.png'})
        self.assertEqual(self.store.task(ids[0])['generation_status'], 'generated')
        self.assertEqual(self.store.task(ids[0])['upload_status'], 'uploaded')
        with self.assertRaises(ValueError):
            self.store.begin_generation(ids[0])

    def test_missing_configuration_and_no_false_success(self):
        config = configuration({})
        for name in ('IMAGE_DELIVERY_PROVIDER', 'IMAGE_DELIVERY_COLOR_ADAPTER',
                     'IMAGE_DELIVERY_UPLOAD_ADAPTER', 'IMAGE_DELIVERY_PROMPT_1', 'IMAGE_DELIVERY_PROMPT_23'):
            self.assertIn(name, config['blocked_config'])
        self.add_candidate(1)
        result = self.store.freeze(self.source, config)
        self.assertEqual(self.store.task(result['task_ids'][0])['generation_status'], 'blocked')
        self.assertTrue(self.store.status()['blocked'])
        self.assertEqual(len(read_candidates(self.source)), 1)

    def test_cli_default_summary_and_explicit_verbose(self):
        from selection_pipeline.image_delivery import main
        payload = {'products': 1004, 'task_ids': ['test-task'] * 9513}
        for verbose in (False, True):
            output = io.StringIO()
            args = ['image_delivery', '--state-db', str(self.root / 'cli.db'), 'freeze',
                    '--source-db', str(self.source)] + (['--verbose'] if verbose else [])
            with patch('sys.argv', args), patch.object(DeliveryStore, 'freeze', return_value=copy.deepcopy(payload)), redirect_stdout(output):
                main()
            result = json.loads(output.getvalue())
            self.assertEqual(result['task_count'], 9513)
            self.assertEqual('task_ids' in result, verbose)
            if not verbose:
                self.assertLess(len(output.getvalue()), 200)

    def test_require_rule_version_rejects_old_candidates(self):
        self.add_candidate(1)
        with self.assertRaises(ValueError):
            self.store.freeze(self.source, self.config, require_rule_version='obsolete-rule')
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM image_snapshots').fetchone()[0], 0)
        result = self.store.freeze(self.source, self.config, require_rule_version='text-business-v4-s-to-2xl')
        self.assertEqual(result['products'], 1)

    def test_configuration_can_unblock_without_new_paid_identity(self):
        self.add_candidate(1)
        blocked = copy.deepcopy(self.config)
        blocked['blocked_config'] = ['STUDIO_IMAGE_API_KEY']
        ids = self.store.freeze(self.source, blocked)['task_ids']
        self.assertEqual(self.store.task(ids[0])['generation_status'], 'blocked')
        self.assertEqual(ids, self.store.freeze(self.source, self.config)['task_ids'])
        self.assertEqual(self.store.task(ids[0])['generation_status'], 'planned')
        self.store.begin_generation(ids[0])
        changed = copy.deepcopy(self.config)
        changed['provider'] = 'gemini'
        with self.assertRaises(ValueError):
            self.store.freeze(self.source, changed)

    def test_reuse_existing_noncanonical_slots_and_filter_fifty(self):
        for number in range(1, 53):
            self.add_candidate(number)
        original = self.store.freeze(self.source, self.config)
        old_ids = original['task_ids']
        replacements = {key: 'old-smoke-' + key for key in old_ids}
        with self.store.db:
            for key in old_ids:
                task = self.store.task(key)
                payload = task['payload']
                if payload.get('depends_on'):
                    payload['depends_on'] = replacements[payload['depends_on']]
                self.store.db.execute('UPDATE image_tasks SET id=?,payload_json=? WHERE id=?', (replacements[key], json.dumps(payload), key))
        keys = {self.store.task(replacements[key])['payload']['product_key'] for key in old_ids[:150]}
        subset = self.store.freeze(self.source, self.config, product_keys=keys, reuse_existing=True)
        self.assertEqual(subset['products'], 50)
        self.assertEqual(len(subset['task_ids']), 150)
        self.assertTrue(all(key.startswith('old-smoke-') for key in subset['task_ids']))
        self.assertEqual(self.store.db.execute('SELECT count(*) FROM image_tasks').fetchone()[0], len(old_ids))

    def test_reuse_scans_existing_slots_once_before_writes_for_multiple_colors(self):
        self.add_candidate(1, ctx=context(labels=('蓝色', '黑色')))
        self.add_candidate(2, ctx=context(labels=('蓝色', '黑色')))
        original = self.store.freeze(self.source, self.config)
        self.assertEqual(len(original['task_ids']), 12)
        statements = []
        self.store.db.set_trace_callback(statements.append)
        try:
            reused = self.store.freeze(self.source, self.config, reuse_existing=True)
        finally:
            self.store.db.set_trace_callback(None)
        self.assertEqual(reused['task_ids'], original['task_ids'])
        scan = 'SELECT id,payload_json FROM image_tasks'
        self.assertEqual(statements.count(scan), 1)
        self.assertLess(statements.index(scan), next(i for i, sql in enumerate(statements) if sql.startswith('INSERT')))
        self.assertIn('BEGIN IMMEDIATE', statements)

    def test_reuse_preserves_unknown_and_rejects_missing_slot_sku_or_dependency_changes(self):
        self.add_candidate(1)
        original = self.store.freeze(self.source, self.config)
        self.store.begin_generation(original['task_ids'][0])
        before = [self.store.task(key) for key in original['task_ids']]
        self.assertEqual(self.store.freeze(self.source, self.config, reuse_existing=True)['task_ids'], original['task_ids'])
        self.assertEqual([self.store.task(key) for key in original['task_ids']], before)
        key = original['task_ids'][1]
        payload = self.store.task(key)['payload']
        for fields in ({'sku_ids': ['changed']}, {'depends_on': 'changed'}, {'generation': payload['generation'] + 1}):
            with self.subTest(fields=fields):
                with self.store.db:
                    self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(dict(payload, **fields)), key))
                with self.assertRaises(ValueError):
                    self.store.freeze(self.source, self.config, reuse_existing=True)
                with self.store.db:
                    self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(payload), key))

    def test_reuse_rejects_changed_sizes_or_duplicate_source_slot(self):
        self.add_candidate(1)
        first = self.store.freeze(self.source, self.config)
        key = first['task_ids'][0]
        original = self.store.task(key)
        changed = dict(original['payload'], normalized_sizes=['S', 'L'])
        with self.store.db:
            self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(changed), key))
        with self.assertRaises(ValueError):
            self.store.freeze(self.source, self.config, reuse_existing=True)
        with self.store.db:
            self.store.db.execute('UPDATE image_tasks SET payload_json=? WHERE id=?', (json.dumps(original['payload']), key))
            self.store.db.execute('INSERT INTO image_tasks VALUES(?,?,?,?,?,?,?,?)', ('duplicate', json.dumps(original['payload']), 'planned', 'pending', None, None, None, 'now'))
        with self.assertRaises(ValueError):
            self.store.freeze(self.source, self.config, reuse_existing=True)

    def test_retry_derivatives_do_not_pollute_original_manifest(self):
        from selection_pipeline.delivery_manifest import read_snapshot
        self.add_candidate(1)
        first = self.store.freeze(self.source, self.config)
        derived = self.store.derive_retry(first['task_ids'], {'attempt': 1, 'authorization': 'explicit_user_once', 'queue_id': 'manifest'})
        self.assertEqual(len(derived), 3)
        _, _, tasks = read_snapshot(self.root / 'images.db', first['snapshot_id'])
        self.assertEqual({t['id'] for t in tasks}, set(first['task_ids']))
        frozen = self.store.freeze(self.source, self.config, reuse_existing=True)
        self.assertEqual(frozen['task_ids'], first['task_ids'])

    def test_source_cannot_be_state_database(self):
        with self.assertRaises(ValueError):
            DeliveryStore(self.source)

    def test_prompt_version_changes_identity(self):
        self.add_candidate(1)
        first = self.store.freeze(self.source, self.config)['task_ids']
        config = copy.deepcopy(self.config)
        config['prompts'][1] = {'text': '新提示词', 'version': 'v-new'}
        with self.assertRaises(ValueError):
            self.store.freeze(self.source, config)
        # slot2/3的依赖变化须升级对应prompt版本，不能静默覆盖旧身份。
        config['prompts'][2]['version'] = 'v2-new'
        config['prompts'][3]['version'] = 'v3-new'
        second = self.store.freeze(self.source, config)['task_ids']
        self.assertTrue(all(a != b for a, b in zip(first, second)))


if __name__ == '__main__':
    unittest.main()
