"""Actual AST functions with fake OS/signal. No real target IO or account actions."""
import ast, base64, contextlib, hashlib, io, json, pathlib, stat, sys, types, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
WT=ast.parse((ROOT/'scripts/restricted-wrapper.py').read_text())
UT=ast.parse((ROOT/'scripts/upgrade.py').read_text())
class Fake:
    O_PATH=1; O_DIRECTORY=2; O_NOFOLLOW=4; O_CLOEXEC=8
    def __init__(self):
        self.fds={}; self.closed=[]; self.next=10; self.after=False; self.mode='ok'; self.opens=[]; self.mutations=[]
        paths=['/','/www','/www/wwwroot','/www/wwwroot/temuproductanlay','/www/wwwroot/temuproductanlay/data','/www/wwwroot/temuproductanlay/data/database']
        self.db=paths[-1]; self.main=self.db+'/temu-analytics.sqlite'
        self.nodes={p:self.node(i,stat.S_IFDIR|0o755,4096) for i,p in enumerate(paths)}
        self.nodes[self.main]=self.node(50,stat.S_IFREG|0o755,2448166912)
        self.callback=None
    def node(self,i,mode,size):return types.SimpleNamespace(st_dev=7,st_ino=i,st_mode=mode,st_uid=1000,st_gid=1000,st_size=size,st_mtime_ns=10,st_ctime_ns=11)
    def lstat(self,p):return self.stat(p)
    def stat(self,p,dir_fd=None,follow_symlinks=False):
        assert follow_symlinks is False
        if dir_fd is not None:p=self.fds[dir_fd].rstrip('/')+'/'+p
        if p not in self.nodes:raise FileNotFoundError()
        return self.nodes[p]
    def open(self,p,flags,dir_fd=None):
        assert flags==15
        if dir_fd is not None:p=self.fds[dir_fd].rstrip('/')+'/'+p
        assert stat.S_ISDIR(self.nodes[p].st_mode)
        fd=self.next;self.next+=1;self.fds[fd]=p;self.opens.append(p)
        if self.mode=='openrace' and p==self.db:self.nodes[p]=self.node(999,stat.S_IFDIR|0o755,4096)
        return fd
    def fstat(self,fd):return self.nodes[self.fds[fd]]
    def fstatvfs(self,fd):
        assert self.fds[fd]==self.db
        if self.mode=='vfs':raise PermissionError('SECRET')
        if self.mode=='timeout':raise self.deadline()
        if self.callback:self.callback()
        return types.SimpleNamespace(f_frsize=-1 if self.mode=='invalid' else 1024,f_bsize=8192,f_bfree=10,f_bavail=8,f_ffree=3,f_favail=2)
    def close(self,fd):
        self.closed.append(fd)
        if self.mode=='close' and len(self.closed)==1:raise OSError('SECRET')
    def getuid(self):return 49371
    def getgid(self):return 49371
    def getgroups(self):return [49371]
    def uname(self):return types.SimpleNamespace(nodename='kvm17711')
class Tests(unittest.TestCase):
    def setUp(self):
        self.os=Fake();self.alarms=[];self.handlers=[]
        def sig(n,h):self.handlers.append(h);return 'prior'
        self.ns=dict(os=self.os,stat=stat,json=json,signal=types.SimpleNamespace(SIGALRM=14,signal=sig,alarm=self.alarms.append))
        nodes=[n for n in WT.body if (isinstance(n,(ast.FunctionDef,ast.ClassDef)) and (n.name.startswith('_a32') or n.name in ('Deadline','PreflightError','parse_operation'))) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id.startswith('_A32') for t in n.targets))]
        exec(compile(ast.Module(body=nodes,type_ignores=[]),'mock-functions','exec'),self.ns)
        self.os.deadline=self.ns['Deadline']
    def runop(self):
        stream=io.StringIO()
        def checked_print(*args, **kwargs):
            self.assertEqual(len(self.os.closed), len(self.os.fds), 'output preceded FD cleanup')
            print(*args, **kwargs)
        self.ns['print'] = checked_print
        with contextlib.redirect_stdout(stream):code=self.ns['_a32_preflight']()
        self.assertEqual(len(self.os.closed),len(self.os.fds))
        self.assertEqual(self.alarms,[5,0]);self.assertEqual(self.handlers[-1],'prior')
        text=stream.getvalue();self.assertLessEqual(len(text.encode()),16384)
        return code,json.loads(text)
    def test_required_optional_fragment_units(self):
        c,r=self.runop();self.assertEqual(c,0);self.assertEqual([x.get('status') for x in r['files']],['METADATA','ABSENT','ABSENT']);self.assertEqual(r['sourceFilesystem']['freeBytes'],'10240');self.assertEqual(r['sourceFilesystem']['availableBytes'],'8192');self.assertEqual(r['totalObservedFileBytes'],'2448166912')
    def test_main_absent(self):
        del self.os.nodes[self.os.main];c,r=self.runop();self.assertEqual((c,r['error']),(2,'MAIN_ABSENT'))
    def test_ancestor_symlink(self):
        self.os.nodes['/www']=self.os.node(99,stat.S_IFLNK|0o777,1);c,r=self.runop();self.assertEqual(c,2);self.assertEqual(self.os.opens,['/'])
    def test_main_nonregular(self):
        self.os.nodes[self.os.main]=self.os.node(50,stat.S_IFLNK|0o777,4);c,r=self.runop();self.assertEqual((c,r['error']),(2,'LEAF_NONREGULAR_OR_SYMLINK'))
    def test_component_race(self):
        self.os.mode='openrace';c,r=self.runop();self.assertEqual((c,r['error']),(2,'ANCESTOR_RACE'))
    def test_global_file_changes(self):
        for mode in ('changed','appeared','vanished','symlink'):
            with self.subTest(mode=mode):
                self.setUp()
                def change():
                    if mode=='changed':self.os.nodes[self.os.main]=self.os.node(50,stat.S_IFREG|0o755,999)
                    if mode=='appeared':self.os.nodes[self.os.main+'-wal']=self.os.node(51,stat.S_IFREG|0o600,2)
                    if mode=='vanished':del self.os.nodes[self.os.main]
                    if mode=='symlink':self.os.nodes[self.os.main]=self.os.node(50,stat.S_IFLNK|0o777,2)
                self.os.callback=change;c,r=self.runop();self.assertEqual(c,2);self.assertIn(r['error'],('LEAF_RACE','LEAF_NONREGULAR_OR_SYMLINK'))
    def test_final_ancestor_drift(self):
        self.os.callback=lambda:self.os.nodes.update({'/www':self.os.node(999,stat.S_IFDIR|0o755,4096)})
        c,r=self.runop();self.assertEqual((c,r['error']),(2,'ANCESTOR_RACE'))
    def test_statvfs_error_invalid(self):
        for mode,error in [('vfs','PLATFORM_OR_METADATA_ERROR'),('invalid','STATVFS_INVALID')]:
            with self.subTest(mode=mode):
                self.setUp();self.os.mode=mode;c,r=self.runop();self.assertEqual((c,r['error']),(2,error))
    def test_close_error_all_attempted_before_print(self):
        self.os.mode='close';c,r=self.runop();self.assertEqual((c,r['status'],r['error']),(2,'UNKNOWN','CLOSE_FAILED'))
    def test_alarm_timeout_and_restore(self):
        self.os.mode='timeout';c,r=self.runop();self.assertEqual((c,r['error']),(124,'TIMEOUT'))
    def test_output_limit_and_unsupported(self):
        self.ns['_A32_MAX']=200;c,r=self.runop();self.assertEqual((c,r['error']),(2,'OUTPUT_LIMIT'))
        self.setUp();delattr(Fake,'O_PATH')
        try:c,r=self.runop();self.assertEqual((c,r['error']),(2,'PLATFORM_UNSUPPORTED'));self.assertEqual(self.os.opens,[])
        finally:Fake.O_PATH=1
    def test_dispatch_actual_ast_and_pins(self):
        dispatch=WT.body[next(i for i,n in enumerate(WT.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='command' for t in n.targets)):]
        for cmd in ('identity','probe','inventory-discovery','db-source-preflight','db-source-preflight x','not-allowed'):
            with self.subTest(cmd=cmd):
                self.os.environ={'SSH_ORIGINAL_COMMAND':cmd};calls=[]
                def stop(n):raise SystemExit(n)
                ns=dict(os=self.os,sys=types.SimpleNamespace(exit=stop),emit=lambda:calls.append('old') or 0,_a32_preflight=lambda:calls.append('new') or 0)
                out=io.StringIO()
                with contextlib.redirect_stdout(out):
                    try:exec(compile(ast.Module(body=dispatch,type_ignores=[]),'dispatch','exec'),ns);code=0
                    except SystemExit as e:code=e.code
                if cmd=='identity':self.assertIn('hostname=kvm17711',out.getvalue())
                elif cmd=='probe':self.assertIn('protocol=1 identity,probe only',out.getvalue())
                elif cmd in ('inventory-discovery','db-source-preflight'):self.assertEqual(calls,['old' if cmd=='inventory-discovery' else 'new']);self.assertEqual(code,0)
                else:self.assertEqual(code,126)
                self.assertEqual(self.ns['parse_operation'](cmd),cmd if cmd in ('identity','probe','inventory-discovery','db-source-preflight') else None)
        vals={n.targets[0].id:ast.literal_eval(n.value) for n in UT.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('PIN','PAYLOADS')}
        for name,(digest,size) in vals['PIN'].items():
            blob=base64.b64decode(vals['PAYLOADS'][name]);self.assertEqual(blob,(ROOT/'scripts'/name).read_bytes());self.assertEqual((hashlib.sha256(blob).hexdigest(),len(blob)),(digest,size))
        old=json.loads((ROOT/'scripts/old-receipt.json').read_bytes());new=json.loads((ROOT/'scripts/new-receipt.json').read_bytes())
        self.assertEqual(set(old['files']),set(new['files']));self.assertEqual(new['files']['restricted-wrapper']['bytes'],len((ROOT/'scripts/restricted-wrapper.py').read_bytes()));self.assertLess(new['files']['restricted-wrapper']['bytes'],16384)
        previous=ast.parse((ROOT.parent/'attempt24-journal-repair/scripts/upgrade.py').read_text())
        funcs=lambda t:{n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,ast.FunctionDef)}
        a,b=funcs(previous),funcs(UT)
        self.assertEqual([k for k in a if a[k]!=b[k]],['main'])
        self.assertEqual(b['main'],a['main'].replace('ROOT_APPROVED_A24','ROOT_APPROVED_A32'))

if __name__=='__main__':unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout,verbosity=2))
