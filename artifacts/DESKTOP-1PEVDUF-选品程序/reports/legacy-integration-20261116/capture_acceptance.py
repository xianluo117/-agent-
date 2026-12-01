"""Task-scoped evidence capture; no production imports or pipe-captured children.
Run with this worktree's Python -I -B. Never installs, connects to PG, or commits.
"""
from pathlib import Path
import csv
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PYTHON = ROOT / '.venv/Scripts/python.exe'
BASE = 'd1ba56de982677c89e6f663ddb73643f85cfa91b'
PLAN = 'plan/B-PC-选品程序-旧成果集成提交前验收.md'
PENDING = {'tools/harden_task_tmp.ps1', 'tools/password_file_preflight.py',
           'tools/run_task_pg_cluster.py', 'tools/validate_pg_live.py'}

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def run(name, args, expected=(0,)):
    original = name
    index = 2
    while (OUT / (name + '.command.json')).exists():
        name = original + '-' + str(index)
        index += 1
    start = dt.datetime.now().astimezone().isoformat()
    tick = time.monotonic()
    # File handles, not PIPEs: compatible with the Windows confined-process boundary.
    with (OUT / (name + '.stdout.txt')).open('wb') as stdout, (OUT / (name + '.stderr.txt')).open('wb') as stderr:
        result = subprocess.run(args, cwd=ROOT, stdout=stdout, stderr=stderr, check=False)
    entry = {'name': name, 'cwd': str(ROOT), 'argv': [str(a) for a in args],
             'command': subprocess.list2cmdline([str(a) for a in args]), 'started_at': start,
             'ended_at': dt.datetime.now().astimezone().isoformat(), 'seconds': time.monotonic()-tick,
             'exit_code': result.returncode, 'expected_exit_codes': list(expected),
             'stdout': name+'.stdout.txt', 'stderr': name+'.stderr.txt'}
    if name.startswith(('proof-', 'tests-')):
        text = (OUT / entry['stderr']).read_text(encoding='utf-8', errors='replace')
        entry['unittest_summary'] = re.findall(r'(?m)^(?:Ran \d+ tests? in .*|OK(?: \(.*\))?|FAILED \(.*\))$', text)
        entry['skip_lines'] = [line for line in text.splitlines() if '... skipped ' in line]
    save(name+'.command.json', entry)
    print(json.dumps(entry, ensure_ascii=False), flush=True)
    if result.returncode not in expected:
        raise SystemExit(result.returncode or 1)
    return entry

def git(name, *args):
    entry = run(name, ['git', '--no-optional-locks', '-c', 'core.quotepath=false', *args])
    return (OUT / entry['stdout']).read_text(encoding='utf-8', errors='replace')

def classify(path, kind):
    if kind == 'ignored' or path.startswith(('backup/', '.taste-skill/')) or path.lower().endswith(('.zip', '.7z', '.rar', '.tar', '.gz')):
        return 'exclude', 'reference/runtime/cache/dependency; not candidate', 'pre-existing external/reference or runtime; not this task'
    if path.startswith('reports/'):
        return 'evidence-only', 'acceptance/historical evidence; review before any publication', ('current acceptance task' if path.startswith('reports/legacy-integration-20261116/') else 'historical task; attribution from reports only')
    if path in PENDING:
        return 'pending', 'PG bootstrap/ACL/live-operation tool; execution NOT approved here', 'legacy PG task; separate operational review required'
    if path.startswith('plan/'):
        return 'include', 'requirements and acceptance plan', ('current acceptance task' if path == PLAN else 'legacy planning/frontend task; retained')
    if kind == 'tracked' or path.startswith(('selection_pipeline/', 'migrations/', 'tools/')) or path.startswith('test_') or path in {'alembic.ini', 'requirements-read-web.txt'}:
        return 'include', ('unchanged baseline context; not automatically a staged change' if kind == 'tracked' else 'legacy implementation/test/config candidate'), 'legacy worktree; current task owns only recorded delta'
    return 'pending', 'unclassified; fail-closed outside whitelist', 'unknown; no ownership assumed'

def sensitive(path):
    lower = path.lower()
    # Source files describing password handling are not password material.
    if Path(lower).suffix in {'.py', '.ps1', '.md', '.css', '.html'}:
        return False
    parts = lower.split('/')
    return (any(p.startswith('.env') or any(k in p for k in ('credential', 'password', 'secret', 'token', 'cookie')) for p in parts)
            or lower.endswith(('.sqlite', '.sqlite3', '.db', '.sqlite3-wal', '.sqlite3-shm', '.csv', '.xlsx', '.xls'))
            or lower.startswith(('.test-tmp/', '.selection_pipeline/', 'output/'))
            or (lower.startswith('reports/') and any(k in lower for k in ('instance', 'requests', 'stdout', 'stderr', 'runtime-'))))

def paths_snapshot(prefix):
    result = {}
    for kind, flags in [('tracked', ['ls-files', '-z']), ('untracked', ['ls-files', '--others', '--exclude-standard', '-z']), ('ignored', ['ls-files', '--others', '--ignored', '--exclude-standard', '-z'])]:
        text = git(prefix+'-'+kind, *flags)
        result[kind] = [p for p in text.split('\0') if p]
    return result

def inventory(prefix):
    groups = paths_snapshot(prefix)
    rows = []
    for kind, paths in groups.items():
        for path in paths:
            target = ROOT / path
            status, purpose, owner = classify(path, kind)
            hash_status = 'sha256'
            digest = None
            size = None
            try:
                if target.is_symlink():
                    hash_status = 'not-read:symlink'
                elif not target.is_file():
                    hash_status = 'not-read:missing/nonregular'
                else:
                    size = target.stat().st_size
                    if sensitive(path):
                        hash_status = 'not-read:sensitive-or-private-runtime'
                    elif path.startswith('reports/legacy-integration-20261116/'):
                        hash_status = 'deferred:dynamic-evidence; see artifact-manifest.json'
                    else:
                        digest = sha(target)
            except OSError as exc:
                hash_status = 'unreadable:' + type(exc).__name__
            rows.append({'path':path, 'git_state':kind, 'size':size, 'sha256':digest,
                         'hash_status':hash_status, 'purpose':purpose, 'ownership':owner, 'status':status})
    save(prefix+'-inventory.json', {'generated_at':dt.datetime.now().astimezone().isoformat(),
        'root':str(ROOT), 'counts':{k:len(v) for k,v in groups.items()}, 'rows':rows,
        'notes':['Ownership is scope/attribution, not inferred exclusive live process ownership.',
                 'Excluded secret/database/runtime files are metadata-only; null SHA256 is intentional.',
                 'Inventory is a point-in-time snapshot; its own and later artifacts use final artifact manifest.']})
    with (OUT / (prefix+'-inventory.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    return rows

def source_paths():
    groups = paths_snapshot('scope')
    paths = {p for kind in ('tracked','untracked') for p in groups[kind]
        if (classify(p, kind)[0] == 'include' or p in PENDING)
        and not p.startswith('reports/') and not sensitive(p)}
    paths.add('reports/legacy-integration-20261116/capture_acceptance.py')
    return sorted(paths)

def snapshot_sources(name, copy=False):
    entries = []
    for path in source_paths():
        target = ROOT/path
        if not target.is_file():
            continue
        entries.append({'path':path,'size':target.stat().st_size,'sha256':sha(target)})
        if copy:
            dest=OUT/'baseline-source'/path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(target,dest)
    save(name, {'base_HEAD':BASE,'entries':entries})
    return entries

def freeze():
    entries = snapshot_sources('source-freeze.json')
    all_groups = paths_snapshot('freeze')
    head = git('freeze-head','rev-parse','HEAD').strip()
    branch = git('freeze-branch','branch','--show-current').strip()
    if head != BASE or branch != 'refactor/selection-refactor-20261115':
        raise SystemExit('baseline/branch mismatch')
    changed = git('tracked-name-status','diff','--name-status',BASE)
    if any(line.split('\t') != ['M', '.gitignore'] for line in changed.splitlines()):
        raise SystemExit('unexpected tracked changes; review before diff capture')
    git('tracked-head-diff','diff','--binary','--no-ext-diff','--no-textconv',BASE,'--','.gitignore')
    staged = git('staged-name-status','diff','--cached','--name-status')
    if staged.strip(): raise SystemExit('unexpected staged changes')
    git('staged-diff','diff','--cached','--binary','--no-ext-diff','--no-textconv','--','.gitignore')
    git('tracked-whitespace','diff','--check')
    candidates = sorted(p for p in all_groups['untracked'] if classify(p,'untracked')[0]=='include' and not sensitive(p))
    save('candidate-whitelist.json', {'base_HEAD':BASE,'tracked_changes':changed.splitlines(),
         'untracked_include':candidates,'pending':sorted(PENDING),
         'note':'Not git staging authorization; unchanged tracked sources remain context only.'})
    with (OUT/'untracked-candidate.diff').open('w', encoding='utf-8', newline='\n') as stream:
        for path in candidates:
            text=(ROOT/path).read_text(encoding='utf-8',errors='strict').splitlines(keepends=True)
            stream.writelines(difflib.unified_diff([],text,fromfile='/dev/null',tofile='b/'+path))
            stream.write('\n')
    previous = {e['path']:e for e in json.loads((OUT/'source-before.json').read_text(encoding='utf-8'))['entries']}
    current = {e['path']:e for e in entries}
    baseline_paths = {r['path'] for r in json.loads((OUT/'baseline-inventory.json').read_text(encoding='utf-8'))['rows']}
    delta = []
    with (OUT/'acceptance-delta.diff').open('w',encoding='utf-8',newline='\n') as stream:
        for path in sorted(previous.keys() | current.keys()):
            old, new = previous.get(path), current.get(path)
            if old == new:
                continue
            if classify(path, 'tracked')[0] == 'exclude':
                delta.append({'path':path, 'status':'scope-excluded', 'before':old, 'after':new})
                continue
            status = ('newly-fingerprinted-existing-input' if path in baseline_paths else 'added') if old is None else 'deleted' if new is None else 'modified'
            delta.append({'path':path,'status':status,'before':old,'after':new})
            if status == 'newly-fingerprinted-existing-input':
                stream.write('Previously existing input newly fingerprinted: ' + path + ' (see delta manifest)\n')
                continue
            before, after = OUT/'baseline-source'/path, ROOT/path
            if old and not before.is_file():
                stream.write('Baseline copy unavailable: ' + path + ' (see delta manifest)\n')
                continue
            try:
                old_text = before.read_text(encoding='utf-8').splitlines(keepends=True) if old else []
                new_text = after.read_text(encoding='utf-8').splitlines(keepends=True) if new else []
            except UnicodeError:
                stream.write('Binary files differ: ' + path + ' (see delta manifest)\n')
            else:
                stream.writelines(difflib.unified_diff(old_text, new_text,
                    fromfile='before/'+path if old else '/dev/null',
                    tofile='after/'+path if new else '/dev/null'))
    save('acceptance-delta.json', {'changes':delta})
    print('Freeze entries:',len(entries),flush=True)

def check_freeze():
    frozen=json.loads((OUT/'source-freeze.json').read_text(encoding='utf-8'))['entries']
    current=snapshot_sources('source-after-tests.json')
    changed=[e['path'] for e in frozen if not (ROOT/e['path']).is_file() or sha(ROOT/e['path'])!=e['sha256']]
    added=sorted({e['path'] for e in current}-{e['path'] for e in frozen})
    save('source-stability.json',{'unchanged':not changed and not added,'changed':changed,'added':added})
    if changed or added: raise SystemExit('SOURCE DRIFT: '+repr((changed,added)))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='baseline':
        git('baseline-head','rev-parse','HEAD'); git('baseline-branch','branch','--show-current')
        git('baseline-status','status','--short','--untracked-files=all')
        git('baseline-worktrees','worktree','list','--porcelain')
        run('python-version',[str(PYTHON),'-I','-B','--version'])
        run('dependencies',[str(PYTHON),'-I','-B','-m','pip','list','--format=json','--disable-pip-version-check'])
        run('dependency-check',[str(PYTHON),'-I','-B','-m','pip','check'])
        snapshot_sources('source-before.json',copy=True)
        inventory('baseline')
    elif mode=='proof':
        run('proof-timeout-validation',[str(PYTHON),'-I','-B','tools/run_isolated_tests.py',
            'test_pg_read.PgCompileTests.test_timeout_rejects_non_integer_before_engine_creation',
            'test_pg_read.PgCompileTests.test_repository_timeout_rejects_non_integer_without_io',
            'test_pg_product_number.PgProductNumberTests.test_timeout_rejects_non_integer_before_engine_creation',
            'test_pg_product_number.PgProductNumberTests.test_store_timeout_rejects_non_integer_without_io'],expected=(1,))
    elif mode=='freeze': freeze()
    elif mode in ('relevant','full'):
        args=[str(PYTHON),'-I','-B','tools/run_isolated_tests.py']
        if mode=='relevant':
            args += ['test_pg_read','test_pg_product_number','test_pg_delivery_receipt','test_pg_backup_receipt',
                     'test_migration_audit','test_number_snapshot','test_web_read','test_read_form',
                     'test_read_http','test_read_bridge','test_frontend_redesign']
        try: run('tests-'+mode,args)
        finally: check_freeze()
    elif mode=='inventory': inventory('final')
    elif mode=='check': check_freeze()
    elif mode=='manifest':
        save('artifact-manifest.json',{'note':'Manifest excludes itself and its external hash; baseline-source copies are included.',
            'artifacts':[{'path':p.relative_to(ROOT).as_posix(),'size':p.stat().st_size,'sha256':sha(p)}
             for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='artifact-manifest.json']})
    else: raise SystemExit('unknown mode')
