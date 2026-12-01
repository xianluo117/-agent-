"""Reconstruct two offline wheels from read-only installed files, checking RECORD hashes.
These are local reconstructed artifacts, NOT authenticated upstream wheel archives.
No source interpreter is executed and no source package is imported or written.
"""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

report = Path(__file__).resolve().parent
source = Path(r'D:\Code\xuanping-worktrees\selection-refactor-20261115\.venv\Lib\site-packages')
records = []
for distribution in ('pypinyin-0.55.0', 'pillow-13.0.0'):
    info = source / (distribution + '.dist-info')
    original_record = (info / 'RECORD').read_bytes()
    files = []
    skipped = []
    for row in csv.reader(io.StringIO(original_record.decode('utf-8'))):
        relative, expected, size = row
        path = (source / relative).resolve()
        if not path.is_relative_to(source) or '__pycache__' in path.parts or relative.endswith(('/RECORD', '/INSTALLER', '/REQUESTED', '/direct_url.json')):
            skipped.append(relative)
            continue
        if not expected.startswith('sha256='):
            raise RuntimeError('Missing RECORD SHA256: ' + relative)
        allowed_package = 'pypinyin' if distribution.startswith('pypinyin-') else 'PIL'
        if Path(relative).parts[0] not in (allowed_package, info.name):
            raise RuntimeError('Unexpected installed file: ' + relative)
        if path.is_symlink() or path.is_junction():
            raise RuntimeError('Refusing source link: ' + relative)
        data = path.read_bytes()
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()
        if expected != 'sha256=' + digest or str(len(data)) != size:
            raise RuntimeError('Installed RECORD mismatch: ' + relative)
        files.append((relative, data, digest))
    tags = [line[5:] for line in (info / 'WHEEL').read_text().splitlines() if line.startswith('Tag: ')]
    compatible = [tag for tag in tags if tag.startswith(('py3-', 'cp312-'))]
    if len(compatible) != 1:
        raise RuntimeError('Expected one Python 3.12-compatible wheel tag')
    wheel = report / 'wheelhouse' / (distribution + '-' + compatible[0] + '.whl')
    record = io.StringIO(newline='')
    writer = csv.writer(record, lineterminator='\n')
    with zipfile.ZipFile(wheel, 'w', zipfile.ZIP_DEFLATED) as archive:
        for relative, data, digest in files:
            archive.writestr(relative, data)
            writer.writerow((relative, 'sha256=' + digest, str(len(data))))
        writer.writerow((info.name + '/RECORD', '', ''))
        archive.writestr(info.name + '/RECORD', record.getvalue())
    # Verify unchanged source bytes after reading them; do not import any package.
    for relative, data, digest in files:
        assert (source / relative).read_bytes() == data, relative
    assert (info / 'RECORD').read_bytes() == original_record
    records.append({'source': str(info), 'source_record_sha256': hashlib.sha256(original_record).hexdigest(),
                    'wheel': wheel.name, 'wheel_sha256': hashlib.sha256(wheel.read_bytes()).hexdigest(),
                    'verified_files': len(files), 'skipped': skipped,
                    'source_files': [{'path': relative, 'sha256': hashlib.sha256(data).hexdigest()} for relative, data, _ in files]})
    print(distribution, 'verified_files=', len(files), 'wheel_sha256=', records[-1]['wheel_sha256'])
(report / 'reconstructed-wheel-provenance.json').write_text(json.dumps(records, indent=2) + '\n', encoding='ascii')
