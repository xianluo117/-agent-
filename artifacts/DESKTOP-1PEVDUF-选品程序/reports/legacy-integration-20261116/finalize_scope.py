"""Apply the independent review's source-only dependency-closure decision.
Evidence-only finalization; no changes to tested input or Git index.
"""
from pathlib import Path
import csv
import hashlib
import json
import difflib

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]

def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

whitelist=json.loads((OUT/'candidate-whitelist.json').read_text(encoding='utf-8'))
freeze=json.loads((OUT/'source-freeze.json').read_text(encoding='utf-8'))
entries={e['path']:e for e in freeze['entries']}
paths=sorted({'.gitignore',*whitelist['untracked_include'],*whitelist['pending']})
reviewed=[]
for path in paths:
    actual=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    assert actual==entries[path]['sha256'],path
    reviewed.append({**entries[path],'status':'include','purpose':'reviewed candidate source/documentation; not git staging authorization',
        'ownership':'legacy task retained; current acceptance owns only acceptance-delta changes',
        'execution_status':'pending-not-authorized' if path in whitelist['pending'] else 'offline-only-reviewed',
        'decision':'include-code; independent source review completed' if path in whitelist['pending'] else 'include-code'})
save('scope-decision.json',{'base_HEAD':freeze['base_HEAD'],'reviewer':'0cb4b3cd-d34c-45d1-94ca-ce5417bdb4a6',
    'candidate_count':len(reviewed),'candidate_paths':reviewed,
    'evidence_only':['reports/**'],
    'exclude':['backup/**','.taste-skill/**','.venv/**','**/__pycache__/**','.test-tmp/**',
               '.env*','credentials/private runtime/databases','temuautoimage-main.zip'],
    'notes':['Supersedes candidate-whitelist.json pending source decision without changing its frozen historical snapshot.',
             'The four operational tools are included as source dependencies only; PG/ACL actions remain pending-not-authorized.',
             'Current and historical reports require selective evidence publication review; do not git add reports wholesale.',
             'No commit, merge, push, deploy, database migration or process termination occurred.']})
with (OUT/'approved-source.diff').open('w',encoding='utf-8',newline='\n') as stream:
    stream.write((OUT/'tracked-head-diff.stdout.txt').read_text(encoding='utf-8'))
    for path in paths:
        if path == '.gitignore':
            continue
        stream.writelines(difflib.unified_diff([], (ROOT/path).read_text(encoding='utf-8').splitlines(keepends=True),
            fromfile='/dev/null', tofile='b/'+path))
        stream.write('\n')
inv=json.loads((OUT/'final-inventory.json').read_text(encoding='utf-8'))
for row in inv['rows']:
    if row['hash_status'] == 'not-read:sensitive-or-private-runtime':
        row.update(status='exclude', purpose='sensitive/private runtime or data; metadata only; not candidate',
                   ownership='pre-existing private/runtime input; not claimed by this task')
    row['execution_status']='not-authorized' if row['status'] in {'exclude','pending'} else 'not-applicable-or-offline-only'
    if row['path'] in whitelist['pending']:
        row.update(status='include',purpose='source dependency closure; PG/ACL operation NOT authorized',
            ownership='legacy PG task; independent source review completed in this attempt',
            execution_status='pending-not-authorized')
inv['notes'].append('Four prior pending tools resolved to include-code / pending-not-authorized execution; see scope-decision.json.')
save('final-inventory.json',inv)
with (OUT/'final-inventory.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(inv['rows'][0]))
    writer.writeheader(); writer.writerows(inv['rows'])
# Preserve raw bytes; rendering is a separately named convenience artifact.
encodings=[]
for name in ('proof-timeout-validation','tests-relevant','tests-full'):
    for channel in ('stdout','stderr'):
        source=OUT/(name+'.'+channel+'.txt')
        data=source.read_bytes()
        for encoding in ('utf-8','gb18030'):
            try: text=data.decode(encoding); break
            except UnicodeError: pass
        else:
            encoding='utf-8 (replacement decoding; raw remains authoritative)'
            text=data.decode('utf-8',errors='replace')
        target=OUT/(name+'.'+channel+'.utf8.txt')
        target.write_text(text,encoding='utf-8')
        encodings.append({'raw':source.name,'raw_sha256':hashlib.sha256(data).hexdigest(),
            'decoded_as':encoding,'rendered':target.name})
save('log-encodings.json',{'notes':['Raw stdout/stderr are unchanged authoritative evidence; UTF-8 files are derived views only.'],
    'logs':encodings})
print('Reviewed candidate source paths:',len(reviewed))
