"""Summarize raw runs, verify recovery inputs, preserve states, and hash evidence."""
import hashlib
import json
from pathlib import Path
import re
import sys

report = Path(__file__).resolve().parent
root = report.parents[1]
mode = sys.argv[1]
if mode == 'summary':
    summary = []
    for label in ('tests-baseline-dependencies-utf8', 'tests-relevant', 'tests-full', 'tests-http', 'isolation-guards'):
        stderr = (report / (label + '.stderr.txt')).read_text(encoding='utf-8')
        count = re.search(r'^Ran (\d+) tests? in ([0-9.]+)s$', stderr, re.M)
        assert count, label
        failed = re.search(r'^FAILED \(([^\n]+)\)', stderr, re.M)
        skipped = re.search(r'\bskipped=(\d+)', stderr)
        summary.append({'label': label, 'tests': int(count[1]), 'seconds': float(count[2]),
                        'exit_code': int((report / (label + '.exit-code.txt')).read_text()),
                        'result': failed[0] if failed else 'OK',
                        'skipped': int(skipped[1]) if skipped else 0,
                        'missing_pypinyin': stderr.count("ModuleNotFoundError: No module named 'pypinyin'"),
                        'missing_PIL': stderr.count("ModuleNotFoundError: No module named 'PIL'")})
    (report / 'test-summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='ascii')
    print(json.dumps(summary, indent=2))
    for item in json.loads((report / 'reconstructed-wheel-provenance.json').read_text()):
        source = Path(item['source'])
        assert hashlib.sha256((source / 'RECORD').read_bytes()).hexdigest() == item['source_record_sha256']
        for file in item['source_files']:
            assert hashlib.sha256((source.parent / file['path']).read_bytes()).hexdigest() == file['sha256']
        assert hashlib.sha256((report / 'wheelhouse' / item['wheel']).read_bytes()).hexdigest() == item['wheel_sha256']
        print('RECOVERY_INPUT_UNCHANGED', source.name, len(item['source_files']))
    for item in json.loads((report / 'offline-cache-inventory.json').read_text()):
        assert hashlib.sha256((report / 'wheelhouse' / item['wheel']).read_bytes()).hexdigest() == item['sha256']
    print('WHEELHOUSE_HASHES_OK')
    for item in summary[1:]:
        assert item['exit_code'] == 0 and item['result'] == 'OK' and item['skipped'] == 0, item
    assert summary[0]['exit_code'] == 1
elif mode == 'hash':
    excluded = {'evidence-sha256.txt', 'evidence-sha256-manifest.sha256', 'hash-evidence.command.txt',
                'hash-evidence.stdout.txt', 'hash-evidence.stderr.txt', 'hash-evidence.exit-code.txt',
                'hash-evidence.timing.txt'}
    rows = []
    for path in sorted(report.rglob('*')):
        relative = path.relative_to(report).as_posix()
        if not path.is_file() or path.name in excluded or '__pycache__' in path.parts:
            continue
        rows.append(hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + relative)
    requirements = root / 'requirements-read-web.txt'
    assert requirements.is_file(), requirements
    rows.append(hashlib.sha256(requirements.read_bytes()).hexdigest() + '  ../../requirements-read-web.txt')
    manifest = report / 'evidence-sha256.txt'
    manifest.write_text('\n'.join(rows) + '\n', encoding='ascii')
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    (report / 'evidence-sha256-manifest.sha256').write_text(digest + '  evidence-sha256.txt\n', encoding='ascii')
    for row in manifest.read_text(encoding='ascii').splitlines():
        expected, relative = row.split('  ', 1)
        assert hashlib.sha256((report / relative).read_bytes()).hexdigest() == expected, relative
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == digest
    print('HASHED_FILES', len(rows))
    print('MANIFEST_SHA256', digest)
    print('MANIFEST_ALL_ENTRIES_VERIFIED')
else:
    raise SystemExit('Expected summary or hash')
