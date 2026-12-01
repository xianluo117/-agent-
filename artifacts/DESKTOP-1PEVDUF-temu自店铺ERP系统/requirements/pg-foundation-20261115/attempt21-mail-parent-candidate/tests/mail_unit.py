"""Only AST-extracted functions and fake metadata. No real Linux/mail/account operations."""
import ast
import io
import pathlib
import stat
import types
import unittest
import sys

script = pathlib.Path(__file__).resolve().parents[1] / 'scripts/provision.py'
tree = ast.parse(script.read_text(encoding='utf-8-sig'))
names = {'fail', 'mail_snapshot', 'useradd_with_mail_postcheck'}
module = ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names], type_ignores=[])
USER = 'pgb_a15_5a6fa776'

def node(ino, mode=stat.S_IFDIR | 0o755, uid=0, gid=0):
    return types.SimpleNamespace(st_dev=1, st_ino=ino, st_mode=mode, st_uid=uid, st_gid=gid)

class MailTests(unittest.TestCase):
    def setUp(self):
        self.nodes = {p: node(i + 1) for i, p in enumerate(('/', '/var', '/var/spool', '/var/mail', '/var/spool/mail'))}
        self.nodes['/var/spool/mail'] = node(6, stat.S_IFLNK | 0o777)
        self.links = {'/var/spool/mail': '../mail'}
        self.calls = []
        def lstat(p):
            self.calls.append(('lstat', p))
            if p not in self.nodes: raise FileNotFoundError(p)
            v = self.nodes[p]
            if isinstance(v, Exception): raise v
            return v
        def readlink(p):
            self.calls.append(('readlink', p))
            return self.links[p]
        self.ns = dict(os=types.SimpleNamespace(lstat=lstat, readlink=readlink), stat=stat, USER=USER,
                       grp=types.SimpleNamespace(getgrnam=lambda name: types.SimpleNamespace(gr_gid=8)),
                       sys=types.SimpleNamespace(stderr=io.StringIO()))
        exec(compile(module, str(script), 'exec'), self.ns)
    def snapshot(self): return self.ns['mail_snapshot']()
    def test_two_real_directories_refused(self):
        self.nodes['/var/spool/mail'] = node(6)
        with self.assertRaisesRegex(RuntimeError, 'ALIAS_REQUIRED'): self.snapshot()
    def test_allowed_alias_deduplicates(self):
        self.nodes['/var/spool/mail'] = node(6, stat.S_IFLNK | 0o777)
        self.links['/var/spool/mail'] = '../mail'
        self.assertEqual(len(self.snapshot()[1]), 1)
        self.assertNotIn(('lstat', '/var/spool/mail/' + USER), self.calls)
    def test_reverse_alias(self):
        self.nodes['/var/mail'] = node(6, stat.S_IFLNK | 0o777)
        self.links['/var/mail'] = 'spool/mail'
        with self.assertRaisesRegex(RuntimeError, 'ALIAS_UNKNOWN'): self.snapshot()
    def test_unknown_alias_no_follow(self):
        self.nodes['/var/mail'] = node(6, stat.S_IFLNK | 0o777)
        self.links['/var/mail'] = '/secret'
        with self.assertRaisesRegex(RuntimeError, 'ALIAS_UNKNOWN'): self.snapshot()
        self.assertFalse(any(p == '/secret' for _, p in self.calls))
    def test_alias_cycle(self):
        for p, target in (('/var/mail', 'spool/mail'), ('/var/spool/mail', '../mail')):
            self.nodes[p] = node(6, stat.S_IFLNK | 0o777)
            self.links[p] = target
        with self.assertRaisesRegex(RuntimeError, 'ALIAS_UNKNOWN'): self.snapshot()
    def test_untrusted_parent(self):
        for mode, uid in ((stat.S_IFDIR | 0o775, 0), (stat.S_IFDIR | 0o755, 123)):
            with self.subTest(mode=mode, uid=uid):
                self.nodes['/var/mail'] = node(4, mode, uid)
                with self.assertRaises(RuntimeError): self.snapshot()
    def test_parent_enoent_not_mail_absence(self):
        del self.nodes['/var/spool']
        with self.assertRaisesRegex(RuntimeError, 'PARENT_METADATA'): self.snapshot()
    def test_leaf_permission_denied(self):
        self.nodes['/var/mail/' + USER] = PermissionError('not absence')
        with self.assertRaisesRegex(RuntimeError, 'PATH_METADATA'): self.snapshot()
    def test_any_preexisting_inode_refused(self):
        for mode in (stat.S_IFREG | 0o600, stat.S_IFDIR | 0o700, stat.S_IFLNK | 0o777):
            with self.subTest(mode=mode):
                self.nodes['/var/mail/' + USER] = node(7, mode, 49371)
                with self.assertRaisesRegex(RuntimeError, 'PATH_PRESENT'): self.snapshot()
    def test_parent_drift(self):
        original = self.ns['os'].lstat
        hits = 0
        def changing(p):
            nonlocal hits
            if p == '/var':
                hits += 1
                if hits == 2: return node(999)
            return original(p)
        self.ns['os'].lstat = changing
        with self.assertRaisesRegex(RuntimeError, 'PARENT_CHANGED'): self.snapshot()
    def test_new_spool_postcheck_stops(self):
        baseline = self.snapshot()
        self.ns['useradd_argv'] = lambda: ['candidate']
        self.ns['run'] = lambda argv: self.nodes.update({'/var/mail/' + USER: node(7, stat.S_IFREG | 0o600, 49371)})
        with self.assertRaisesRegex(RuntimeError, 'PATH_PRESENT'): self.ns['useradd_with_mail_postcheck'](baseline)
        self.assertIn('/var/mail/' + USER, self.nodes)  # no deletion
    def test_failure_finally_primary_preserved(self):
        baseline = self.snapshot()
        primary = RuntimeError('PRIMARY_SANITIZED_EXIT3')
        self.ns['useradd_argv'] = lambda: ['candidate']
        def failed(argv):
            self.nodes['/var/mail/' + USER] = node(7, stat.S_IFREG | 0o600)
            raise primary
        self.ns['run'] = failed
        with self.assertRaises(RuntimeError) as cm: self.ns['useradd_with_mail_postcheck'](baseline)
        self.assertIs(cm.exception, primary)
        self.assertIn('SECONDARY: MAIL_POSTCHECK_FAILED', self.ns['sys'].stderr.getvalue())
    def test_success_absent(self):
        baseline = self.snapshot()
        self.ns.update(useradd_argv=lambda: ['candidate'], run=lambda a: None)
        self.ns['useradd_with_mail_postcheck'](baseline)
    def test_failure_absent_still_observed(self):
        baseline = self.snapshot()
        self.calls.clear()
        self.ns['useradd_argv'] = lambda: ['candidate']
        def failed(a): raise RuntimeError('PRIMARY')
        self.ns['run'] = failed
        with self.assertRaisesRegex(RuntimeError, 'PRIMARY'): self.ns['useradd_with_mail_postcheck'](baseline)
        self.assertIn(('lstat', '/var/mail/' + USER), self.calls)
    def test_postcheck_permission_failure(self):
        baseline = self.snapshot()
        self.ns['useradd_argv'] = lambda: ['candidate']
        self.ns['run'] = lambda a: self.nodes.update({'/var/mail/' + USER: PermissionError('denied')})
        with self.assertRaisesRegex(RuntimeError, 'PATH_METADATA'): self.ns['useradd_with_mail_postcheck'](baseline)
    def test_postcheck_mapping_drift(self):
        baseline = self.snapshot()
        self.ns['useradd_argv'] = lambda: ['candidate']
        self.ns['run'] = lambda a: self.nodes.update({'/var/mail': node(999)})
        with self.assertRaisesRegex(RuntimeError, 'MAPPING_CHANGED'): self.ns['useradd_with_mail_postcheck'](baseline)
    def exception_parent(self):
        self.nodes['/var/mail'] = node(4, stat.S_IFDIR | 0o2775, gid=8)
    def test_exact_exception_success_no_member_access(self):
        self.exception_parent()
        names = []
        class Group:
            gr_gid = 8
            @property
            def gr_mem(self): raise AssertionError('member access forbidden')
        def lookup(name):
            names.append(name)
            return Group()
        self.ns['grp'].getgrnam = lookup
        self.assertEqual(len(self.snapshot()[1]), 1)
        self.assertEqual(names, ['mail', 'mail'])
    def test_exception_wrong_gid_mode_or_uid(self):
        for gid, mode, uid in ((9, 0o2775, 0), (8, 0o775, 0), (8, 0o2777, 0), (8, 0o3775, 0), (8, 0o2775, 1)):
            with self.subTest(gid=gid, mode=mode, uid=uid):
                self.nodes['/var/mail'] = node(4, stat.S_IFDIR | mode, uid, gid)
                with self.assertRaises(RuntimeError): self.snapshot()
    def test_exception_not_other_paths(self):
        self.exception_parent()
        for path in ('/', '/var', '/var/spool'):
            with self.subTest(path=path):
                saved = self.nodes[path]
                self.nodes[path] = node(9, stat.S_IFDIR | 0o2775, gid=8)
                with self.assertRaises(RuntimeError): self.snapshot()
                self.nodes[path] = saved
    def test_mail_group_resolution_failures(self):
        self.exception_parent()
        for exc in (KeyError('mail'), PermissionError('denied')):
            def lookup(name): raise exc
            self.ns['grp'].getgrnam = lookup
            with self.assertRaisesRegex(RuntimeError, 'GROUP_LOOKUP_FAILED'): self.snapshot()
        self.ns['grp'].getgrnam = lambda name: types.SimpleNamespace(gr_gid=9)
        with self.assertRaisesRegex(RuntimeError, 'GROUP_GID_MISMATCH'): self.snapshot()
    def test_mail_group_drift_during_snapshot(self):
        self.exception_parent()
        gids = iter((8, 9))
        self.ns['grp'].getgrnam = lambda name: types.SimpleNamespace(gr_gid=next(gids))
        with self.assertRaisesRegex(RuntimeError, 'GROUP_GID_MISMATCH'): self.snapshot()
    def test_absolute_and_other_aliases_refused(self):
        for target in ('/var/mail', '../../var/mail', '../mail/', '/secret'):
            self.links['/var/spool/mail'] = target
            with self.assertRaisesRegex(RuntimeError, 'ALIAS_UNKNOWN'): self.snapshot()
    def test_alias_owner_refused(self):
        self.nodes['/var/spool/mail'] = node(6, stat.S_IFLNK | 0o777, uid=123)
        with self.assertRaisesRegex(RuntimeError, 'NOT_ROOT'): self.snapshot()
    def test_exception_prepost_drift(self):
        for change in ('inode', 'mode', 'gid', 'alias'):
            with self.subTest(change=change):
                self.setUp()
                self.exception_parent()
                baseline = self.snapshot()
                self.ns['useradd_argv'] = lambda: ['candidate']
                def mutate(a):
                    if change == 'inode': self.nodes['/var/mail'].st_ino = 999
                    elif change == 'mode': self.nodes['/var/mail'].st_mode = stat.S_IFDIR | 0o755
                    elif change == 'gid': self.nodes['/var/mail'].st_gid = 9
                    else: self.links['/var/spool/mail'] = '/var/mail'
                self.ns['run'] = mutate
                with self.assertRaises(RuntimeError): self.ns['useradd_with_mail_postcheck'](baseline)
    def test_no_content_or_delete_apis(self):
        attrs = {n.attr for n in ast.walk(module) if isinstance(n, ast.Attribute)}
        self.assertFalse(attrs & {'exists', 'lexists', 'open', 'read_bytes', 'read_text', 'unlink', 'remove', 'rmdir', 'resolve', 'walk'})
    def test_main_precheck_and_postcheck_wiring(self):
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
        calls = [(n.func.id, n.lineno) for n in ast.walk(main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        pre = next(line for name, line in calls if name == 'mail_snapshot')
        mutation = min(line for name, line in calls if name in {'mkdir_new', 'write_new', 'run'})
        self.assertLess(pre, mutation)
        self.assertEqual(sum(name == 'useradd_with_mail_postcheck' for name, _ in calls), 1)
        self.assertFalse(any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'run' and n.args and isinstance(n.args[0], ast.Call) for n in ast.walk(main)))

if __name__ == '__main__':
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
