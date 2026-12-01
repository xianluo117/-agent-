"""AST-selected pure functions with fake process objects. No provision import/main/tool execution."""
import ast
import contextlib
import io
import pathlib
import types
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'scripts' / 'provision.py'
tree = ast.parse(SCRIPT.read_text(encoding='utf-8-sig'))
selected = {'fail', 'useradd_argv', 'safe_diagnostic', 'run'}
module = ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in selected], type_ignores=[])

class FakeProc:
    def __init__(self, data, code):
        self.stderr = io.BytesIO(data)
        self.code = code
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def wait(self): return self.code

class StaticTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.data, self.code = b'', 0
        def fake_popen(argv, **kw):
            self.calls.append((argv, kw))
            return FakeProc(self.data, self.code)
        self.ns = dict(Path=pathlib.PurePosixPath, USER='pgb_a15_5a6fa776', ID=49371,
                       ROOT=pathlib.PurePosixPath('/var/lib/pg-channel-a15-5a6fa776'),
                       SHELL='/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper',
                       TAG='pg-channel-20261116-attempt15-5a6fa776',
                       subprocess=types.SimpleNamespace(Popen=fake_popen, DEVNULL=-3, PIPE=-1),
                       sys=types.SimpleNamespace(stderr=io.StringIO()))
        exec(compile(module, str(SCRIPT), 'exec'), self.ns)
    def test_exact_candidate(self):
        argv = self.ns['useradd_argv']()
        self.assertIn('--system', argv)
        self.assertEqual(argv[argv.index('--uid') + 1], '49371')
        self.assertEqual(argv[argv.index('--gid') + 1], 'pgb_a15_5a6fa776')
        self.assertEqual(argv[argv.index('--password') + 1], '!')
        self.assertNotIn('--add-subids-for-system', argv)
        self.assertFalse(any('SUB_UID_COUNT' in x or 'SUB_GID_COUNT' in x for x in argv))
    def test_no_key_overrides(self):
        argv = self.ns['useradd_argv']()
        self.assertFalse(any(x == '-K' or x.startswith('--key') or x.startswith('-K') for x in argv))
        self.assertFalse(any('CREATE_MAIL_SPOOL' in x for x in argv))
        self.assertNotIn('-F', argv)
    def test_exact_pinned_argv(self):
        self.assertEqual(self.ns['useradd_argv'](), [
            '/usr/sbin/useradd', '--system', '--uid', '49371', '--gid', 'pgb_a15_5a6fa776',
            '--no-create-home', '--no-user-group', '--no-log-init', '--home-dir',
            '/var/lib/pg-channel-a15-5a6fa776', '--shell',
            '/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper', '--comment',
            'pg-channel-20261116-attempt15-5a6fa776', '--password', '!', 'pgb_a15_5a6fa776'])
    def test_exact_creation_runner_reachable_mock(self):
        for argv in (self.ns['useradd_argv'](), ['/usr/sbin/groupadd', '--gid', '49371', self.ns['USER']]):
            with self.subTest(tool=argv[0]): self.ns['run'](argv)
        self.assertEqual(len(self.calls), 2)
    def test_modified_allowed_tool_argv_rejected(self):
        for argv in (['/usr/sbin/userdel', 'other'], ['/usr/sbin/userdel', '-r', self.ns['USER']],
                     ['/usr/sbin/groupdel', self.ns['USER'], 'extra']):
            with self.subTest(argv=argv):
                with self.assertRaisesRegex(RuntimeError, 'exact allowlist'): self.ns['run'](argv)
        self.assertEqual(self.calls, [])
    def test_groupdel_mock_allowed(self):
        self.ns['run'](['/usr/sbin/groupdel', self.ns['USER']])
        self.assertEqual(len(self.calls), 1)
    def test_success(self):
        self.ns['run'](['/usr/sbin/userdel', self.ns['USER']])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0][1]['env']['LC_ALL'], 'C')
    def test_exit3_sanitized(self):
        self.data = b'useradd: invalid argument SECRET_TOKEN /secret/file\n'
        self.code = 3
        with self.assertRaises(RuntimeError) as cm: self.ns['run'](['/usr/sbin/userdel', self.ns['USER']])
        text = str(cm.exception)
        self.assertIn('exit=3', text)
        self.assertIn('INVALID_ARGUMENT', text)
        self.assertNotIn('SECRET_TOKEN', text)
        self.assertNotIn('/secret', text)
        self.assertNotIn('--password', text)
    def test_unknown_and_controls_redacted(self):
        self.assertEqual(self.ns['safe_diagnostic'](b'\x1b[31mPASSWORD\x00'), 'UNCLASSIFIED_STDERR_REDACTED')
    def test_bounded(self):
        self.data = b'x' * 100000 + b'invalid argument SECRET'
        self.code = 3
        with self.assertRaises(RuntimeError) as cm: self.ns['run'](['/usr/sbin/userdel', self.ns['USER']])
        self.assertIn('truncated=true', str(cm.exception))
        self.assertNotIn('INVALID_ARGUMENT', str(cm.exception))
        self.assertLess(len(str(cm.exception)), 200)
    def test_warning_success(self):
        self.data = b'useradd warning: SYS_UID_MAX 999\n'
        self.ns['run'](['/usr/sbin/userdel', self.ns['USER']])
        self.assertIn('PINNED_UID_OUTSIDE_SYSTEM_AUTO_RANGE', self.ns['sys'].stderr.getvalue())
    def test_reject_other_argv_without_spawn(self):
        with self.assertRaises(RuntimeError): self.ns['run'](['/bin/sh', '-c', 'secret'])
        self.assertEqual(self.calls, [])
    def test_launch_error_no_leak(self):
        def denied(*a, **kw): raise OSError('SECRET_TOKEN')
        self.ns['subprocess'].Popen = denied
        with self.assertRaises(RuntimeError) as cm: self.ns['run'](['/usr/sbin/userdel', self.ns['USER']])
        self.assertNotIn('SECRET_TOKEN', str(cm.exception))
    def test_enabled_main_approval_gates(self):
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
        guards = [n for n in ast.walk(main) if isinstance(n, ast.Constant) and isinstance(n.value, str) and 'apply disabled' in n.value]
        self.assertEqual(len(guards), 0)
        # Execute only AST-extracted main with fake parser/root check and an import trap.
        import builtins
        fake_args = types.SimpleNamespace(mode='apply', approved='LEAD-REVIEWED-EXACT-BUNDLE', channel_config_reviewed=True)
        class Parser:
            def add_argument(self, *a, **kw): pass
            def parse_args(self): return fake_args
        def forbidden_import(*a, **kw): raise AssertionError('guard must precede imports/IO')
        safe_builtins = dict(vars(builtins), __import__=forbidden_import)
        ns = dict(__builtins__=safe_builtins, argparse=types.SimpleNamespace(ArgumentParser=Parser),
                  require_root_ids=lambda: None, fail=self.ns['fail'])
        exec(compile(ast.Module(body=[main], type_ignores=[]), 'mock-main', 'exec'), ns)
        def reached(path): raise RuntimeError('APPROVED_GATE_REACHED')
        ns.update(Path=pathlib.PurePosixPath, trusted_parent=reached)
        fake_args.approved = None
        with self.assertRaisesRegex(RuntimeError, 'Lead review gate'): ns['main']()
        fake_args.approved = 'LEAD-REVIEWED-EXACT-BUNDLE'
        fake_args.channel_config_reviewed = False
        with self.assertRaisesRegex(RuntimeError, 'precheck'): ns['main']()
        fake_args.channel_config_reviewed = True
        with self.assertRaisesRegex(RuntimeError, 'APPROVED_GATE_REACHED'): ns['main']()

if __name__ == '__main__':
    import sys
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
