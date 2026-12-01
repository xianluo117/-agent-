"""AST extracted transaction tests only; no OS operations/account reads/subprocesses."""
import ast
import io
import json
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TREE = ast.parse((ROOT/'scripts/upgrade.py').read_text())

class Transaction(unittest.TestCase):
    def setUp(self):
        self.stage='ABSENT'; self.tree=('OLD','OLD',False); self.events=[]
        self.ns={'json':json,'sys':types.SimpleNamespace(stderr=io.StringIO()),
                 'JOURNALS':{s:(s+'\n').encode() for s in ('PREPARED','COMMITTED','ROLLBACK','ROLLED_BACK')}}
        nodes=[n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name in ('fail','operate','restore')]
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'transaction','exec'),self.ns)
        self.ns.update(stage_state=lambda data:self.stage,tree_state=lambda data,allow_temp=False:self.tree,
                       prepare=self.prepare,replace_pair=self.replace,journal=self.journal)
    def prepare(self,data): self.stage='PREPARED'; self.events.append('backup')
    def journal(self,state): self.stage=state; self.events.append(state)
    def replace(self,data,old): self.tree=('OLD','OLD',False) if old else ('NEW','NEW',False); self.events.append('restore' if old else 'install')
    def test_happy_upgrade(self):
        self.ns['operate']('upgrade',{})
        self.assertEqual(self.stage,'COMMITTED'); self.assertEqual(self.tree,('NEW','NEW',False))
        self.assertEqual(self.events,['backup','install','COMMITTED'])
    def test_idempotent_upgrade(self):
        self.stage='COMMITTED'; self.tree=('NEW','NEW',False)
        self.ns['operate']('upgrade',{}); self.assertEqual(self.events,[])
    def test_exact_rollback(self):
        self.stage='COMMITTED'; self.tree=('NEW','NEW',False)
        self.ns['operate']('rollback',{}); self.assertEqual(self.stage,'ROLLED_BACK'); self.assertEqual(self.tree,('OLD','OLD',False))
    def test_failure_restores_old_and_preserves_primary(self):
        primary=RuntimeError('PRIMARY')
        def replace(data,old):
            if old:return self.replace(data,old)
            self.tree=('NEW','OLD',False); raise primary
        self.ns['replace_pair']=replace
        with self.assertRaises(RuntimeError) as c:self.ns['operate']('upgrade',{})
        self.assertIs(c.exception,primary); self.assertEqual(self.tree,('OLD','OLD',False))
    def test_crash_requires_explicit_recovery(self):
        self.stage='PREPARED'; self.tree=('NEW','OLD',True)
        with self.assertRaises(RuntimeError):self.ns['operate']('rollback',{})
        self.assertEqual(self.events,[])
        self.ns['operate']('rollback',{},True); self.assertEqual(self.stage,'ROLLED_BACK')
    def test_partial_check(self):
        self.stage='ROLLBACK'; self.tree=('OLD','NEW',False)
        with self.assertRaises(RuntimeError):self.ns['operate']('check',{})
        self.assertEqual(self.events,[])
    def test_mismatch_preserved(self):
        def mismatch(*a,**kw):raise RuntimeError('FOREIGN')
        self.ns['tree_state']=mismatch
        for mode in ('upgrade','rollback','check'):
            with self.subTest(mode=mode),self.assertRaises(RuntimeError):self.ns['operate'](mode,{})
        self.assertEqual(self.events,[])
    def test_recovery_failure_does_not_mask_primary(self):
        primary=RuntimeError('PRIMARY')
        def replace(data,old):raise RuntimeError('RECOVERY') if old else primary
        self.ns['replace_pair']=replace
        with self.assertRaises(RuntimeError) as c:self.ns['operate']('upgrade',{})
        self.assertIs(c.exception,primary); self.assertIn('SECONDARY',self.ns['sys'].stderr.getvalue())
    def test_prepare_failure_no_tree_mutation(self):
        def prepare(data):raise RuntimeError('PARTIAL_BACKUP')
        self.ns['prepare']=prepare
        with self.assertRaises(RuntimeError):self.ns['operate']('upgrade',{})
        self.assertEqual(self.tree,('OLD','OLD',False)); self.assertEqual(self.events,[])
    def test_payloads_and_exact_receipt_derivation(self):
        import hashlib,base64
        ns={'hashlib':hashlib}
        nodes=[n for n in TREE.body if (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ('PIN','PAYLOADS') for x in n.targets)) or (isinstance(n,ast.FunctionDef) and n.name in ('inputs','fail'))]
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'payload','exec'),ns)
        data=ns['inputs']()
        for name,value in data.items():self.assertEqual(value,(ROOT/'scripts'/name).read_bytes())
        old=json.loads(data['old-receipt.json']); new=json.loads(data['new-receipt.json'])
        self.assertEqual(old['revision'],3); self.assertEqual(new['revision'],23)
        self.assertEqual(set(old['files']),set(new['files']))
    def test_inline_dispatch(self):
        wrapper=ast.parse((ROOT/'scripts/restricted-wrapper.py').read_text())
        # Only dispatch statements, no metadata helper execution.
        cut=next(i for i,n in enumerate(wrapper.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SELF' for t in n.targets))
        import builtins
        for command,code in [('identity',None),('probe',None),('inventory-discovery',0),('not-allowed',126),('inventory-discovery x',126)]:
            fakeos=types.SimpleNamespace(getuid=lambda:49371,getgid=lambda:49371,getgroups=lambda:[49371],environ={'SSH_ORIGINAL_COMMAND':command},uname=lambda:types.SimpleNamespace(nodename='kvm17711'))
            def exit(c):raise SystemExit(c)
            ns=dict(os=fakeos,sys=types.SimpleNamespace(argv=['/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper','-c','/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper'],exit=exit),emit=lambda:0)
            codeobj=compile(ast.Module(body=[n for n in wrapper.body[cut:] if not isinstance(n,(ast.Import,ast.ImportFrom))],type_ignores=[]),'dispatch','exec')
            with self.subTest(command=command):
                if code is None:exec(codeobj,ns)
                else:
                    with self.assertRaises(SystemExit) as c:exec(codeobj,ns)
                    self.assertEqual(c.exception.code,code)
    def test_no_subprocess_or_accounttools(self):
        text=(ROOT/'scripts/upgrade.py').read_text()
        self.assertNotIn('subprocess',text.replace('No subprocess',''))
        self.assertFalse(any(isinstance(n,ast.Attribute) and n.attr in ('system','popen','rmtree') for n in ast.walk(TREE)))

if __name__=='__main__':unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout,verbosity=2))
