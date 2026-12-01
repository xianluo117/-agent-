"""Report package provenance and enforce that imports resolve inside this task venv."""
import importlib
import importlib.metadata
import json
from pathlib import Path
import platform
import struct
import sys

root = Path(__file__).resolve().parents[2]
prefix = (root / '.venv').resolve()
assert Path(sys.prefix).resolve() == prefix
assert sys.prefix != sys.base_prefix
assert struct.calcsize('P') == 8
results = {'executable': sys.executable, 'prefix': sys.prefix, 'base_prefix': sys.base_prefix,
           'python': sys.version, 'bits': struct.calcsize('P') * 8, 'packages': []}
for distribution, module in [('SQLAlchemy', 'sqlalchemy'), ('psycopg', 'psycopg'),
                             ('alembic', 'alembic'), ('fastapi', 'fastapi'),
                             ('Jinja2', 'jinja2'), ('pypinyin', 'pypinyin'), ('Pillow', 'PIL')]:
    package = importlib.import_module(module)
    location = Path(package.__file__).resolve()
    assert location.is_relative_to(prefix), str(location)
    results['packages'].append({'name': distribution, 'version': importlib.metadata.version(distribution),
                                'module': module, 'path': str(location)})
print(json.dumps(results, indent=2))
from pypinyin import Style, lazy_pinyin
assert ''.join(lazy_pinyin('\u670d\u88c5', style=Style.FIRST_LETTER)) == 'fz'
from PIL import Image
import io
stream = io.BytesIO()
Image.new('RGB', (24, 32), 'blue').save(stream, format='PNG')
with Image.open(io.BytesIO(stream.getvalue())) as image:
    assert image.size == (24, 32)
print('PYPlNYIN_AND_PILLOW_SMOKE_OK')
print('TASK_VENV_IMPORT_BOUNDARY_OK')
assert not any('selection-refactor-20261115' in path or 'xuanping-integration-20261117' in path for path in sys.path)
