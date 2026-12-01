"""单张验收离线测试，不访问真实网络。"""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from selection_pipeline.image_delivery import DeliveryStore, digest
from selection_pipeline.image_executor import Blocked, Response
from selection_pipeline.config import load_env
from selection_pipeline.image_smoke import main, prepare, runtime_environment, SingleAttemptTransport


class SmokeTests(unittest.TestCase):
    def host_environment(self):
        return {'IMAGEHOST_BASE_URL': 'https://host.test',
                'IMAGEHOST_USERNAME': 'user', 'IMAGEHOST_PASSWORD': 'secret'}

    def test_runtime_uses_project_configuration_without_reading_files(self):
        original = self.host_environment()
        before = dict(original)
        with patch('pathlib.Path.read_text', side_effect=AssertionError('禁止读取跨项目配置')):
            result = runtime_environment(original)
        self.assertEqual(original, before)
        for name, value in before.items():
            self.assertEqual(result[name], value)

    def test_runtime_rejects_missing_host_configuration(self):
        for name in self.host_environment():
            for value in (None, '', '   '):
                with self.subTest(name=name, value=value):
                    env = self.host_environment()
                    env[name] = value
                    with self.assertRaisesRegex(Blocked, name):
                        runtime_environment(env)

    def test_runtime_rejects_invalid_host_addresses(self):
        for base in ('not-a-url', 'ftp://host.test', 'https://user:secret@host.test',
                     'https://host.test/#fragment', 'https://host.test/?token=secret',
                     'https://host.test:bad', 'https://host.test/a b'):
            with self.subTest(base=base):
                env = self.host_environment()
                env['IMAGEHOST_BASE_URL'] = base
                with self.assertRaises(Blocked):
                    runtime_environment(env)

    def test_env_duplicate_last_value_preserves_system_empty_and_comments(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env'
            path.write_text('# A=ignored\nA=old\nexport A="new"\nB=first\nB=\n'
                            'C=file\nexport\tD=quoted # literal\ninvalid line\n', encoding='utf-8')
            with patch.dict(os.environ, {'C': '', 'D': 'system'}, clear=True):
                load_env(path)
                self.assertEqual(os.environ['A'], 'new')
                self.assertEqual(os.environ['B'], '')
                self.assertEqual(os.environ['C'], '')
                self.assertEqual(os.environ['D'], 'system')
            with patch.dict(os.environ, {}, clear=True):
                load_env(path)
                self.assertEqual(os.environ['D'], 'quoted # literal')

    def test_project_env_does_not_overwrite_existing_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env'
            path.write_text('IMAGEHOST_BASE_URL=https://file.test\n'
                            'IMAGEHOST_USERNAME=file-user\nIMAGEHOST_PASSWORD=file-secret\n',
                            encoding='utf-8')
            existing = self.host_environment()
            with patch.dict(os.environ, existing, clear=True):
                load_env(path)
                self.assertEqual(runtime_environment(os.environ)['IMAGEHOST_PASSWORD'],
                                 existing['IMAGEHOST_PASSWORD'])
                for name, value in existing.items():
                    self.assertEqual(os.environ[name], value)
            with patch.dict(os.environ, {}, clear=True):
                load_env(path)
                self.assertEqual(runtime_environment(os.environ)['IMAGEHOST_USERNAME'], 'file-user')

    def test_cli_defaults_to_project_env_without_global_config(self):
        arguments = ['image_smoke', '--snapshot', 'snapshot', '--output-dir', 'output',
                     '--prompt-dir', 'prompts']
        env = {**self.host_environment(), 'IMAGE_DELIVERY_GENERATION_ENABLED': 'true'}
        with patch.dict(os.environ, env, clear=True), patch('sys.argv', arguments), \
                patch('selection_pipeline.image_smoke.load_env') as load, \
                patch('selection_pipeline.image_smoke.prepare', return_value='task'), \
                patch('pathlib.Path.read_text', side_effect=AssertionError('禁止读取跨项目配置')), \
                patch('builtins.print'):
            main()
        project_env = Path(__file__).resolve().parent / '.env'
        load.assert_called_once_with(str(project_env))

    def test_prepare_keeps_provenance_and_only_one_task(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '下装.txt').write_text('展示下装', encoding='utf-8')
            (root / '2.txt').write_text('展示{产品类型}', encoding='utf-8')
            payload = {'slot': 1, 'generation': 3, 'product_key': '1688:123',
                       'color': {'color_option_id': 'd1_o1'}, 'blocked_data': [],
                       'blocked_config': ['old_missing_prompt'], 'original_images': ['https://source.test/a']}
            row = {'product_key': '1688:123', 'class': 'long_pants', 'batch_number': 1,
                   'frozen': {'generation': 3, 'blocked_data': []}}
            selection = ('snapshot', row, {'id': 'original_task', 'payload': payload}, {'amount': '20'})
            output = root / 'smoke'
            with patch('selection_pipeline.image_smoke.select_source', return_value=selection):
                task_id = prepare(root / 'source.sqlite3', output, root)
            store = DeliveryStore(output / 'smoke-state.sqlite3')
            try:
                task = store.task(task_id)
                self.assertEqual(store.db.execute('SELECT count(*) FROM image_tasks').fetchone()[0], 1)
                self.assertEqual(task['generation_status'], 'planned')
                provenance = task['payload']['smoke_provenance']
                self.assertEqual(provenance['source_payload_digest'], digest(payload))
                self.assertEqual(provenance['snapshot_id'], 'snapshot')
                self.assertEqual(task['payload']['color'], payload['color'])
                self.assertEqual(payload['blocked_config'], ['old_missing_prompt'])
            finally:
                store.close()
            with self.assertRaises(Blocked):
                prepare(root / 'source.sqlite3', output, root)

    def test_blocked_source_not_bypassed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '下装.txt').write_text('产品展示', encoding='utf-8')
            (root / '2.txt').write_text('产品展示', encoding='utf-8')
            selection = ('snapshot', {}, {'payload': {'blocked_data': ['missing_images']}}, {})
            with patch('selection_pipeline.image_smoke.select_source', return_value=selection):
                with self.assertRaises(Blocked):
                    prepare(root / 'source.sqlite3', root / 'smoke', root)
            self.assertFalse((root / 'smoke').exists())

    def test_single_post_and_response_whitelist(self):
        transport = SingleAttemptTransport()
        response = Response(200, json.dumps({'id': 'request', 'data': [{'url': 'secret-url'}],
                                           'private': 'secret-token'}).encode(), {})
        with patch('selection_pipeline.image_smoke.HttpTransport.request', return_value=response):
            transport.request('POST', 'https://provider.test/images/edits', {}, b'{}', 5, 1000)
            with self.assertRaises(Blocked):
                transport.request('POST', 'https://provider.test/images/edits', {}, b'{}', 5, 1000)
        saved = json.dumps(transport.response_shape)
        self.assertNotIn('secret', saved)
        self.assertEqual(transport.counts['generation'], 1)


if __name__ == '__main__':
    unittest.main()
