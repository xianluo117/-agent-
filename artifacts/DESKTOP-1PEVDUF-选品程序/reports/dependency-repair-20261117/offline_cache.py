"""Inventory and copy cached wheels only; no network or existing venv imports."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile
import io
from pip._vendor import msgpack

report = Path(__file__).resolve().parent
cache = Path.home() / 'AppData/Local/pip/cache'
wheelhouse = report / 'wheelhouse'
wheelhouse.mkdir(exist_ok=True)
records = []
for path in sorted(cache.rglob('*')):
    if not path.is_file():
        continue
    try:
        data = path.read_bytes()
        if data.startswith(b'cc='):
            data = msgpack.loads(data.split(b',', 1)[1], raw=False)['response']['body']
        if not data.startswith(b'PK'):
            continue
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            wheels = [name for name in archive.namelist() if name.endswith('.dist-info/WHEEL')]
            if len(wheels) != 1:
                continue
            stem = wheels[0].split('/')[0].removesuffix('.dist-info')
            tags = [line.removeprefix('Tag: ') for line in archive.read(wheels[0]).decode().splitlines() if line.startswith('Tag: ')]
            if not tags:
                continue
            compatible = [tag for tag in tags if tag.startswith(('py3-', 'cp312-'))]
            if not compatible:
                continue
            name = stem + '-' + compatible[0] + '.whl'
        target = wheelhouse / name
        target.write_bytes(data)
        records.append({'source': str(path), 'wheel': name, 'sha256': hashlib.sha256(target.read_bytes()).hexdigest()})
    except zipfile.BadZipFile:
        pass
(report / 'offline-cache-inventory.json').write_text(json.dumps(records, indent=2) + '\n', encoding='ascii')
for record in records:
    print(record['wheel'], record['sha256'])
print('Cached wheel count:', len(records))
