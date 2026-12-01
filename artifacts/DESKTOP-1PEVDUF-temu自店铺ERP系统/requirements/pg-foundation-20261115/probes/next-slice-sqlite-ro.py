"""Environment probe only; no project imports, no existing DB accepted as input."""
import hashlib
import json
import pathlib
import sqlite3
import sys

root = pathlib.Path(__file__).resolve().parent
fixture = root / 'next-slice-uri-fixture.sqlite'
missing = root / 'next-slice-must-not-create.sqlite'
if fixture.exists() or missing.exists():
    raise RuntimeError('Refuse existing probe database paths')
fixture.touch(exist_ok=False)
with sqlite3.connect(str(fixture)) as db:
    db.execute('CREATE TABLE probe (id INTEGER PRIMARY KEY, value TEXT, quantity INTEGER)')
    db.execute('INSERT INTO probe VALUES (?, ?, ?)', (9223372036854775807, '001 中文', 0))
before = hashlib.sha256(fixture.read_bytes()).hexdigest()
results = {}
ro = sqlite3.connect(fixture.as_uri() + '?mode=ro', uri=True)
try:
    results['row'] = list(ro.execute('SELECT CAST(id AS TEXT), value, CAST(quantity AS TEXT) FROM probe').fetchone())
    for label, sql in [('mode_ro_write', "UPDATE probe SET value='changed'"), ('mode_ro_ddl', 'CREATE TABLE forbidden(id INTEGER)')]:
        try:
            ro.execute(sql)
            raise AssertionError('read-only write unexpectedly succeeded')
        except sqlite3.OperationalError as exc:
            assert 'readonly' in str(exc).lower()
            results[label] = str(exc)
    ro.execute('PRAGMA query_only=ON')
    assert ro.execute('PRAGMA query_only').fetchone()[0] == 1
    try:
        ro.execute('CREATE TEMP TABLE forbidden_temp(id INTEGER)')
        raise AssertionError('query_only temp write unexpectedly succeeded')
    except sqlite3.OperationalError as exc:
        assert 'readonly' in str(exc).lower()
        results['query_only_temp_write'] = str(exc)
finally:
    ro.close()
try:
    sqlite3.connect(missing.as_uri() + '?mode=ro', uri=True)
    raise AssertionError('mode=ro created missing database')
except sqlite3.OperationalError as exc:
    results['missing_ro'] = str(exc)
assert not missing.exists()
after = hashlib.sha256(fixture.read_bytes()).hexdigest()
assert before == after
with sqlite3.connect(':memory:') as memory:
    memory.execute('CREATE TABLE probe (id INTEGER)')
    memory.execute('PRAGMA query_only=ON')
    try:
        memory.execute('INSERT INTO probe VALUES (1)')
        raise AssertionError('query_only memory write succeeded')
    except sqlite3.OperationalError as exc:
        assert 'readonly' in str(exc).lower()
        results['memory_query_only'] = str(exc)
print(json.dumps({'host':'DESKTOP-1PEVDUF','project':'temu自店铺ERP系统','requirement_id':'pg-foundation-20261115','task_id':'pgexec-20261115-next','attempt_id':'attempt-plan-01','python':sys.version.split()[0],'executable':sys.executable,'sqlite':sqlite3.sqlite_version,'fixture':str(fixture),'sha256_before':before,'sha256_after':after,'results':results}, ensure_ascii=True))
