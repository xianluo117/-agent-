"""Actual stage_state + operate + journal/restore; only infrastructure IO mocked."""
import ast
import contextlib
import io
import json
import pathlib
import sys
import types
import unittest

SOURCE = pathlib.Path(__file__).resolve().parents[1] / 'scripts/upgrade.py'
TREE = ast.parse(SOURCE.read_text())
NAMES = {'fail','stage_state','operate','journal','restore'}
MODULE = ast.Module(body=[n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name in NAMES],type_ignores=[])

class FakePath:
    def __init__(self, path, fs): self.path,self.fs=path,fs
    @property
    def name(self): return self.path.rsplit('/',1)[-1]
    def __truediv__(self,name): return FakePath(self.path+'/'+name,self.fs)
    def iterdir(self): return [self/name for name in self.fs]
    def unlink(self): raise AssertionError('journal.next must never be deleted')

class PendingTests(unittest.TestCase):
    def setUp(self):
        self.fs={'old-wrapper.backup':b'oldW','old-receipt.backup':b'oldR','journal':b'COMMITTED\n'}
        self.events=[]; self.pair=('NEW','NEW',False)
        self.data={'old-wrapper.py':b'oldW','old-receipt.json':b'oldR'}
        def read(path,mode,expected=None):
            self.assertEqual(mode,0o600)
            result=self.fs[path.name]
            if expected is not None and result!=expected: raise RuntimeError('FILE_BYTES_MISMATCH')
            return result
        def forbidden(*a,**kw): self.events.append('MUTATION'); raise AssertionError('unexpected mutation')
        self.ns=dict(STAGE=FakePath('/fixed',self.fs), absent=lambda p:p.name not in self.fs if p.path!='/fixed' else False,
            directory=lambda p,m:None,read_file=read,json=json,
            sys=types.SimpleNamespace(stderr=io.StringIO()),
            JOURNALS={s:(s+'\n').encode() for s in ('PREPARED','COMMITTED','ROLLBACK','ROLLED_BACK')},
            tree_state=lambda *a,**kw:self.pair,prepare=forbidden,replace_pair=forbidden,
            create_file=forbidden,sync_dir=forbidden,os=types.SimpleNamespace(replace=forbidden))
        exec(compile(MODULE,str(SOURCE),'exec'),self.ns)
    def reject_pending(self,canonical,next_bytes,pattern='PENDING_JOURNAL'):
        self.fs['journal']=(canonical+'\n').encode(); self.fs['journal.next']=next_bytes
        before=dict(self.fs)
        for mode,recover in (('check',False),('upgrade',False),('rollback',False),('rollback',True)):
            with self.subTest(canonical=canonical,mode=mode,recover=recover):
                output=io.StringIO()
                with contextlib.redirect_stdout(output), self.assertRaisesRegex(RuntimeError,pattern):
                    self.ns['operate'](mode,self.data,recover)
                self.assertNotIn('"complete": true',output.getvalue())
                self.assertEqual(self.fs,before); self.assertEqual(self.events,[])
    def test_committed_rollback_next(self): self.reject_pending('COMMITTED',b'ROLLBACK\n')
    def test_rolled_back_next(self):
        self.pair=('OLD','OLD',False); self.reject_pending('ROLLED_BACK',b'PREPARED\n')
    def test_prepared_next(self): self.reject_pending('PREPARED',b'COMMITTED\n')
    def test_rollback_next(self): self.reject_pending('ROLLBACK',b'ROLLED_BACK\n')
    def test_foreign_truncated_next(self):
        for value in (b'ROLL',b'',b'FOREIGN\n'):
            with self.subTest(value=value):self.reject_pending('COMMITTED',value,'UNKNOWN_JOURNAL_TEMP')
    def test_committed_temp_free_complete_and_noop(self):
        output=io.StringIO()
        with contextlib.redirect_stdout(output):self.ns['operate']('check',self.data)
        self.assertTrue(json.loads(output.getvalue())['complete'])
        self.ns['operate']('upgrade',self.data); self.assertEqual(self.events,[])
    def test_rolled_back_temp_free_complete_and_noop(self):
        self.fs['journal']=b'ROLLED_BACK\n'; self.pair=('OLD','OLD',False)
        output=io.StringIO()
        with contextlib.redirect_stdout(output):self.ns['operate']('check',self.data)
        self.assertTrue(json.loads(output.getvalue())['complete'])
        self.ns['operate']('rollback',self.data); self.assertEqual(self.events,[])
    def test_journal_direct_refuses_existing_next(self):
        self.fs['journal.next']=b'ROLLBACK\n'; before=dict(self.fs)
        with self.assertRaisesRegex(RuntimeError,'PENDING_JOURNAL'):self.ns['journal']('ROLLBACK')
        self.assertEqual(before,self.fs); self.assertEqual(self.events,[])
    def test_restore_actual_stage_refuses_pending(self):
        self.fs['journal.next']=b'ROLLBACK\n'
        with self.assertRaisesRegex(RuntimeError,'PENDING_JOURNAL'):self.ns['restore'](self.data)
        self.assertEqual(self.events,[])
    def test_backup_mismatch_still_preserved(self):
        self.fs['old-receipt.backup']=b'foreign'; self.fs['journal.next']=b'ROLLBACK\n'
        before=dict(self.fs)
        with self.assertRaisesRegex(RuntimeError,'FILE_BYTES_MISMATCH'):self.ns['operate']('check',self.data)
        self.assertEqual(before,self.fs)

if __name__=='__main__': unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout,verbosity=2))
