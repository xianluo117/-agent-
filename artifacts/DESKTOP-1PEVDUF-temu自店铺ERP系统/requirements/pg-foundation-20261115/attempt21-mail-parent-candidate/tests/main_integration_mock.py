"""Reviewer-only AST main/runner integration; all OS/account operations replaced."""
import ast
import builtins
import contextlib
import io
import pathlib
import types
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'scripts/provision.py'
TREE = ast.parse(SCRIPT.read_text(encoding='utf-8-sig'))
NAMES = {'main', 'fail', 'run', 'safe_diagnostic', 'useradd_argv', 'useradd_with_mail_postcheck'}
MODULE = ast.Module(body=[n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name in NAMES], type_ignores=[])

class Integration(unittest.TestCase):
    def scenario(self, approved=True, config=True, pre_error=False, spool=False, tool_error=False):
        events = []
        args = types.SimpleNamespace(mode='apply', approved='LEAD-REVIEWED-EXACT-BUNDLE' if approved else None, channel_config_reviewed=config)
        class Parser:
            def add_argument(self, *a, **k): pass
            def parse_args(self): return args
        fake_fcntl = types.SimpleNamespace(LOCK_EX=1, LOCK_NB=2, flock=lambda *a: None)
        def fake_import(name, *a, **k):
            if name == 'fcntl': return fake_fcntl
            if name == 'spwd': return types.SimpleNamespace()
            raise AssertionError('Unexpected import: ' + name)
        class Proc:
            def __init__(self, argv):
                events.append(('tool', argv[0]))
                self.code = 3 if tool_error and argv[0].endswith('useradd') else 0
                self.stderr = io.BytesIO(b'invalid argument' if self.code else b'')
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def wait(self): return self.code
        baseline = ('fixed',)
        def snapshot():
            events.append(('mail',))
            if pre_error or (spool and any(e == ('tool', '/usr/sbin/useradd') for e in events)):
                raise RuntimeError('MAIL_REFUSED')
            return baseline
        inspections = iter(('absent', 'complete'))
        ns = dict(__builtins__=dict(vars(builtins), __import__=fake_import),
            argparse=types.SimpleNamespace(ArgumentParser=Parser),
            Path=pathlib.PurePosixPath, USER='pgb_a15_5a6fa776', ID=49371,
            ROOT=pathlib.PurePosixPath('/var/lib/pg-channel-a15-5a6fa776'),
            SHELL='/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper',
            TAG='pg-channel-20261116-attempt15-5a6fa776',
            sys=types.SimpleNamespace(stderr=io.StringIO()),
            subprocess=types.SimpleNamespace(Popen=lambda argv, **kw: Proc(argv), DEVNULL=-3, PIPE=-1),
            os=types.SimpleNamespace(path=types.SimpleNamespace(isfile=lambda p: True), access=lambda *a: True,
                X_OK=1, O_RDONLY=0, O_DIRECTORY=1, open=lambda *a: 99, umask=lambda *a: None),
            require_root_ids=lambda: None, trusted_parent=lambda p: None,
            build=lambda: {'receipt.json': (384, b'r'), 'restricted-wrapper': (493, b'w'), '.ssh/authorized_keys': (420, b'p')},
            inspect=lambda f: next(inspections), mail_snapshot=snapshot,
            mkdir_new=lambda p: events.append(('mkdir', str(p))),
            write_new=lambda *a: events.append(('write', str(a[0]))),
            verify_all_filesystem=lambda f: events.append(('verify',)), accounts=lambda: (None, None))
        exec(compile(MODULE, str(SCRIPT), 'exec'), ns)
        error = None
        try:
            with contextlib.redirect_stdout(io.StringIO()): ns['main']()
        except RuntimeError as exc: error = str(exc)
        return events, error, ns['sys'].stderr.getvalue()
    def test_creation_reaches_actual_runner_with_fake_popen(self):
        events, error, _ = self.scenario()
        self.assertIsNone(error)
        self.assertEqual([e for e in events if e[0] == 'tool'], [('tool', '/usr/sbin/groupadd'), ('tool', '/usr/sbin/useradd')])
        self.assertEqual(events[0], ('mail',))
        self.assertEqual(events[-1], ('mail',))
    def test_both_approval_failures_precede_io(self):
        for kwargs in ({'approved': False}, {'config': False}):
            events, error, _ = self.scenario(**kwargs)
            self.assertIsNotNone(error)
            self.assertEqual(events, [])
    def test_mail_precheck_failure_precedes_mutation(self):
        events, error, _ = self.scenario(pre_error=True)
        self.assertEqual(error, 'MAIL_REFUSED')
        self.assertEqual(events, [('mail',)])
    def test_successful_useradd_new_spool_stops(self):
        events, error, _ = self.scenario(spool=True)
        self.assertEqual(error, 'MAIL_REFUSED')
        self.assertIn(('tool', '/usr/sbin/useradd'), events)
    def test_failed_useradd_postcheck_keeps_primary(self):
        events, error, diagnostic = self.scenario(spool=True, tool_error=True)
        self.assertIn('exit=3', error)
        self.assertIn('SECONDARY: MAIL_POSTCHECK_FAILED', diagnostic)
        self.assertEqual(events[-1], ('mail',))

if __name__ == '__main__':
    import sys
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
