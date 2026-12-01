"""No real target filesystem, SSH, subprocess, Linux account or inventory access."""
import ast
import errno
import io
import json
import os
import pathlib
import stat
import sys
import types
import unittest
from contextlib import redirect_stdout

BASE = pathlib.Path(__file__).resolve().parents[1]
TREE = ast.parse((BASE / 'scripts/inventory_discovery.py').read_text())
SELECTED = [n for n in TREE.body if not isinstance(n, (ast.Import, ast.ImportFrom))]

class Tests(unittest.TestCase):
    def setUp(self):
        self.ns = dict(errno=errno, json=json, stat=stat, os=types.SimpleNamespace())
        exec(compile(ast.Module(body=SELECTED, type_ignores=[]), 'mock-helper', 'exec'), self.ns)
    def node(self, ino=1, mode=stat.S_IFDIR | 0o755):
        return types.SimpleNamespace(st_dev=1, st_ino=ino, st_mode=mode, st_uid=0, st_gid=0, st_size=0)
    def test_exact_operation_parser(self):
        for x in ('identity', 'probe', 'inventory-discovery'): self.assertEqual(self.ns['parse_operation'](x), x)
        for x in ('inventory-discovery x', '', 'sh', '../data', 'not-allowed'): self.assertIsNone(self.ns['parse_operation'](x))
    def test_containment_allowlist(self):
        for x in ('../data', '/data', 'data/../.env', 'data/security', 'data/images/secret', 'data\\images'):
            with self.subTest(x=x), self.assertRaises(self.ns['DiscoveryError']): self.ns['components'](x)
        self.assertEqual(self.ns['components']('data/database/temu-analytics.sqlite'), ['data','database','temu-analytics.sqlite'])
    def test_no_follow_flags(self):
        calls = []
        s = self.node()
        self.ns['os'] = types.SimpleNamespace(stat=lambda *a, **k: s, fstat=lambda fd:s,
            open=lambda *a, **k: calls.append((a,k)) or 10, close=lambda fd:None,
            O_PATH=1,O_DIRECTORY=2,O_NOFOLLOW=4,O_CLOEXEC=8)
        self.assertEqual(self.ns['open_dir'](3,'data','/fixed/data','/fixed')[0],10)
        self.assertEqual(calls[0][0][1],15)
        self.assertEqual(calls[0][1]['dir_fd'],3)
    def test_symlink_never_opened(self):
        self.ns['os'] = types.SimpleNamespace(stat=lambda *a, **k:self.node(mode=stat.S_IFLNK|0o777))
        with self.assertRaises(self.ns['DiscoveryError']) as c: self.ns['open_dir'](3,'data','/fixed/data','/fixed')
        self.assertEqual(c.exception.code,'SYMLINK_NOT_FOLLOWED')
    def test_race_closes_fd(self):
        closed=[]; seq=iter([self.node(1),self.node(2)])
        self.ns['os']=types.SimpleNamespace(stat=lambda *a,**k:next(seq),fstat=lambda fd:self.node(1),open=lambda *a,**k:10,close=closed.append,O_PATH=1,O_DIRECTORY=2,O_NOFOLLOW=4,O_CLOEXEC=8)
        with self.assertRaises(self.ns['DiscoveryError']) as c:self.ns['open_dir'](3,'data','/fixed/data','/fixed')
        self.assertEqual(c.exception.code,'RACE_DETECTED'); self.assertEqual(closed,[10])
    def test_permission_exact_parent_no_raw_message(self):
        e=self.ns['mapped_error'](PermissionError(errno.EACCES,'SECRET'),'/fixed/data','/fixed')
        self.assertEqual(e.code,'PERMISSION_DENIED'); self.assertIn('/fixed',e.permission)
        self.assertNotIn('SECRET',json.dumps(self.ns['error_record'](e)))
    def test_leaf_symlink_metadata_only(self):
        self.ns['os']=types.SimpleNamespace(stat=lambda *a,**k:self.node(mode=stat.S_IFLNK|0o777),close=lambda fd:None)
        row=self.ns['inspect_candidate'](3,'data')
        self.assertEqual(row['status'],'SYMLINK_NOT_FOLLOWED')
        self.assertNotIn('target',row)
    def test_output_bound(self):
        with self.assertRaises(self.ns['DiscoveryError']): self.ns['encode']({'x':'x'*20000})
    def test_no_listing_content_or_subprocess(self):
        attrs={n.attr for n in ast.walk(TREE) if isinstance(n,ast.Attribute)}
        self.assertFalse(attrs & {'scandir','listdir','read','read_bytes','read_text','readlink','unlink','mkdir','system','popen','environ'})
    def test_actual_wrapper_dispatch(self):
        source=(BASE/'scripts/restricted-wrapper.py').read_text()
        for command, expected in [('identity',None),('probe',None),('inventory-discovery',0),('not-allowed',126),('inventory-discovery x',126)]:
            with self.subTest(command=command):
                fakeos=types.SimpleNamespace(getuid=lambda:49371,getgid=lambda:49371,getgroups=lambda:[49371],environ={'SSH_ORIGINAL_COMMAND':command},uname=lambda:types.SimpleNamespace(nodename='kvm17711'))
                def exit(code): raise SystemExit(code)
                fakesys=types.SimpleNamespace(argv=['/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper','-c','/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper'],exit=exit)
                imports={'os':fakeos,'sys':fakesys,'runpy':types.SimpleNamespace(run_path=lambda p:{'emit':lambda:0})}
                import builtins
                ns={'__builtins__':dict(vars(builtins),__import__=lambda n,*a,**k:imports[n])}
                out=io.StringIO()
                with redirect_stdout(out):
                    if expected is None: exec(compile(source,'wrapper','exec'),ns)
                    else:
                        with self.assertRaises(SystemExit) as c:exec(compile(source,'wrapper','exec'),ns)
                        self.assertEqual(c.exception.code,expected)
                if command=='identity':self.assertIn('hostname=kvm17711',out.getvalue())
                if command=='probe':self.assertIn('protocol=1 identity,probe only',out.getvalue())

if __name__=='__main__': unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout,verbosity=2))
