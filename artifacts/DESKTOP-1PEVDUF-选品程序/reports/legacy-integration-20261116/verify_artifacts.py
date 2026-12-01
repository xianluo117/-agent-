"""Read-only verification of approved acceptance artifacts; writes evidence only."""
from pathlib import Path
import collections
import hashlib
import json
import re
import os
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(name, obj):
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if len(sys.argv) > 1 and sys.argv[1] == 'manifest':
    manifest=json.loads((OUT/'artifact-manifest.json').read_text(encoding='utf-8'))
    bad=[e['path'] for e in manifest['artifacts'] if not (ROOT/e['path']).is_file()
         or (ROOT/e['path']).stat().st_size!=e['size'] or digest(ROOT/e['path'])!=e['sha256']]
    assert not bad, 'Artifact mismatch: '+repr(bad)
    print('Artifact manifest verified:',len(manifest['artifacts']))
    print('artifact-manifest.json SHA256:',digest(OUT/'artifact-manifest.json'))
    raise SystemExit(0)

frozen = json.loads((OUT/'source-freeze.json').read_text(encoding='utf-8'))['entries']
checks = [{'path':e['path'],'expected':e['sha256'],'actual':digest(ROOT/e['path'])} for e in frozen]
assert all(e['actual']==e['expected'] for e in checks), 'frozen source drift'
save('hash-verification.json',{'all_match':True,'count':len(checks),'entries':checks})
save('runtime-identity.json',{'artifact_host':os.environ.get('COMPUTERNAME'),
    'session_id':os.environ.get('DSH_SESSION_ID'),'project':'xuanping','cwd':str(ROOT),
    'python_executable':sys.executable,'python_version':sys.version,
    'requirement_id':'selection-refactor-20261115','task_id':'selection-legacy-integration-review-20261116',
    'attempt_id':'attempt-02','branch':'refactor/selection-refactor-20261115',
    'base_HEAD':'d1ba56de982677c89e6f663ddb73643f85cfa91b',
    'note':'Branch/HEAD are validated by separate captured Git commands, not inferred from this constant.'})
patterns = {
    'private-key-header': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'credential-bearing-url': re.compile(r'(?i)(?:postgres(?:ql)?(?:\+psycopg)?|https?)://[^\s/:]+:[^\s/@]+@'),
    'aws-access-key-shape': re.compile(r'\bAKIA[0-9A-Z]{16}\b'),
    'github-token-shape': re.compile(r'\bgh[pousr]_[A-Za-z0-9]{30,}\b'),
}
# Scan whitelisted source and task-produced textual evidence, not external references,
# .env files, databases or historical private runtime artifacts. Never print matches.
paths = {ROOT/e['path'] for e in frozen}
paths |= {p for p in OUT.rglob('*') if p.is_file() and 'baseline-source' not in p.parts
          and p.suffix in {'.json','.txt','.md','.py','.diff','.csv'}}
findings=[]
links=[]
for path in sorted(paths):
    if path.is_symlink():
        links.append(path.relative_to(ROOT).as_posix()); continue
    try: text=path.read_text(encoding='utf-8-sig')
    except (UnicodeError,OSError): continue
    for line_number,line in enumerate(text.splitlines(),1):
        for rule,pattern in patterns.items():
            if pattern.search(line): findings.append({'path':path.relative_to(ROOT).as_posix(),'line':line_number,'rule':rule})
save('secret-scan.json',{'result':'REVIEW' if findings or links else 'NO_PATTERN_MATCHES',
    'scanned_path_count':len(paths),'findings':findings,'links':links,
    'limitations':['Pattern scan is not proof of absence of secrets.',
      'No .env/credentials/real DB/private runtime files opened.',
      'Synthetic secret-like literals and csrf/cookie test logic are fixtures, not production credentials.',
      'Raw stdout/stderr files are local evidence, not automatic publication approval.']})
packages=json.loads((OUT/'dependencies.stdout.txt').read_text(encoding='utf-8'))
(OUT/'installed-versions.txt').write_text('# Observed installed versions; not a wheel-hash lock or install authorization.\n'+
    ''.join(p['name']+'=='+p['version']+'\n' for p in sorted(packages,key=lambda x:x['name'].lower())),encoding='utf-8')
if (OUT/'final-inventory.json').is_file():
    inventory=json.loads((OUT/'final-inventory.json').read_text(encoding='utf-8'))
    save('inventory-summary.json',{'git_states':inventory['counts'],
       'scope_status':dict(collections.Counter(r['status'] for r in inventory['rows'])),
       'hash_status':dict(collections.Counter(r['hash_status'] for r in inventory['rows'])),
       'notes':['Counts are the inventory timestamp snapshot; later evidence files use artifact-manifest.json.']})
print('Frozen input hashes verified:',len(checks))
print('Secret pattern findings:',len(findings),'links:',len(links))
