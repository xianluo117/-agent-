"""Read-only git and byte manifests; NUL-separated UTF-8 paths avoid shell quoting."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

report = Path(__file__).resolve().parent
stage = sys.argv[1]
assert stage in ('before', 'after')
for label, root in [('source', Path(r'D:\Code\xuanping')), ('protected', Path(r'D:\Code\xuanping-worktrees\selection-refactor-20261115'))]:
    data = {'root': str(root), 'commands': []}
    def git(*args):
        command = ['git', '--no-optional-locks', '-c', 'core.quotepath=false', '-C', str(root), *args]
        completed = subprocess.run(command, capture_output=True, check=True)
        data['commands'].append(command)
        return completed.stdout
    data['head'] = git('rev-parse', 'HEAD').decode().strip()
    data['branch'] = git('branch', '--show-current').decode().strip()
    data['status'] = git('status', '--porcelain=v1', '-z').decode('utf-8').split('\x00')
    data['diff_sha256'] = hashlib.sha256(git('diff', '--binary')).hexdigest()
    data['index_diff_sha256'] = hashlib.sha256(git('diff', '--cached', '--binary')).hexdigest()
    listing = ('ls-files', '--cached', '--others', '--exclude-standard', '-z') if label == 'source' else ('ls-files', '--cached', '-z')
    data['hash_scope'] = 'tracked and nonignored untracked' if label == 'source' else 'tracked files only; untracked names via status'
    paths = git(*listing).decode('utf-8').split('\x00')
    data['files'] = []
    for relative in sorted(set(paths)):
        if not relative:
            continue
        path = root / relative
        if path.is_file():
            data['files'].append({'path': relative, 'bytes': path.stat().st_size,
                                  'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    target = report / (label + '-snapshot-' + stage + '.json')
    target.write_text(json.dumps(data, indent=2, ensure_ascii=True) + '\n', encoding='ascii')
    print(label, stage, 'head=', data['head'], 'files=', len(data['files']))
    if stage == 'after':
        before = json.loads((report / (label + '-snapshot-before.json')).read_text())
        assert data == before, label + ' state or file bytes changed'
        print(label, 'UNCHANGED')
