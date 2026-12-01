"""Offline exact logical-row parity. Never connects, migrates, or repairs data.

Input is an explicitly prepared, authorized JSON snapshot, not arbitrary database
files. Caller must export a consistent snapshot with ALL columns and type tags.
Hash equality proves supplied representation equality, not export completeness.
"""
import hashlib
import json

LEGACY_TABLES = (
    'batches', 'tasks', 'backup_receipts', 'flow_products', 'flow_runs', 'flow_tasks',
    'flow_events', 'flow_outbox', 'flow_routes', 'flow_table_creations',
    'flow_remote_routes', 'candidate_tables', 'candidate_routes', 'image_snapshots',
    'image_products', 'image_tasks', 'executor_receipts', 'autoexcel_delivery_receipts',
    'continuous_products', 'continuous_batches', 'continuous_groups', 'continuous_events',
    'continuous_selection_cache', 'continuous_selection_intents', 'delivery_runner_colors',
    'product_numbers',
)


def canonical(value):
    """No string/JSON-body normalization: frozen payload byte-text stays exact."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(',', ':')).encode('utf-8')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def _validate_value(value):
    # Floats are deliberately rejected: represent decimals/timestamps/binary as
    # explicit tagged objects, e.g. {'$decimal':'1.00'}, {'$bytes_hex':'00ff'}.
    if value is None or type(value) in (str, bool, int):
        return
    if type(value) is list:
        for item in value:
            _validate_value(item)
        return
    if type(value) is dict and all(type(k) is str for k in value):
        for item in value.values():
            _validate_value(item)
        return
    raise ValueError('unsupported snapshot value; use exact type-tagged values')


def make_manifest(snapshot):
    if type(snapshot) is not dict or set(snapshot) != {'version', 'inventory', 'tables'} or type(snapshot['version']) is not int or snapshot['version'] != 1:
        raise ValueError('snapshot v1 with explicit inventory/tables required')
    inventory = snapshot['inventory']
    if type(inventory) is not list or not inventory:
        raise ValueError('explicit nonempty instance/table inventory required')
    expected = set()
    for entry in inventory:
        if type(entry) is not dict or set(entry) != {'instance', 'table'}:
            raise ValueError('invalid inventory entry')
        if type(entry['instance']) is not str or not entry['instance'] or entry['table'] not in LEGACY_TABLES:
            raise ValueError('unknown logical instance/table')
        pair = (entry['instance'], entry['table'])
        if pair in expected:
            raise ValueError('duplicate inventory')
        expected.add(pair)
    if {table for _, table in expected} != set(LEGACY_TABLES):
        raise ValueError('all 26 legacy table kinds must be explicitly inventoried')
    if type(snapshot['tables']) is not list:
        raise ValueError('tables must be list')
    output = []
    observed = set()
    for table in snapshot['tables']:
        if type(table) is not dict or set(table) != {'instance', 'table', 'columns', 'primary_key', 'rows'}:
            raise ValueError('invalid table shape')
        pair = (table['instance'], table['table'])
        if pair not in expected or pair in observed:
            raise ValueError('table not declared or duplicate')
        observed.add(pair)
        columns, key = table['columns'], table['primary_key']
        if (type(columns) is not list or not columns or any(type(c) is not str or not c for c in columns)
                or len(set(columns)) != len(columns) or type(key) is not list or not key
                or len(set(key)) != len(key) or not set(key) <= set(columns)):
            raise ValueError('explicit columns and unique primary key required')
        if type(table['rows']) is not list:
            raise ValueError('rows must be list')
        rows = {}
        for row in table['rows']:
            if type(row) is not dict or set(row) != set(columns):
                raise ValueError('every row must contain exactly all declared columns')
            _validate_value(row)
            if any(row[k] is None or type(row[k]) not in (str, int) for k in key):
                raise ValueError('non-null exact text/integer primary key required')
            identity = digest([row[k] for k in key])
            if identity in rows:
                raise ValueError('duplicate row primary key')
            rows[identity] = digest(row)
        output.append({'instance': pair[0], 'table': pair[1], 'columns': sorted(columns),
                       'primary_key': key, 'count': len(rows), 'rows': dict(sorted(rows.items()))})
    if observed != expected:
        raise ValueError('declared table missing (empty table must be explicit)')
    output.sort(key=lambda t: (t['instance'], t['table']))
    return {'version': 1, 'tables': output, 'sha256': digest(output)}


def compare_snapshots(source, target):
    left, right = make_manifest(source), make_manifest(target)
    changes = []
    a = {(t['instance'], t['table']): t for t in left['tables']}
    b = {(t['instance'], t['table']): t for t in right['tables']}
    for pair in sorted(set(a) | set(b)):
        old, new = a.get(pair), b.get(pair)
        if old is None or new is None:
            changes.append({'instance': pair[0], 'table': pair[1], 'kind': 'inventory_mismatch'})
            continue
        if old['columns'] != new['columns'] or old['primary_key'] != new['primary_key']:
            changes.append({'instance': pair[0], 'table': pair[1], 'kind': 'schema_mismatch'})
        for identity in sorted(set(old['rows']) | set(new['rows'])):
            if old['rows'].get(identity) != new['rows'].get(identity):
                changes.append({'instance': pair[0], 'table': pair[1], 'key_sha256': identity,
                                'kind': 'missing' if identity not in new['rows'] else
                                        'extra' if identity not in old['rows'] else 'changed'})
    return {'version': 1, 'equal': not changes, 'source_sha256': left['sha256'],
            'target_sha256': right['sha256'], 'differences': changes,
            'scope': 'supplied logical snapshots only; no database validation',
            'all_26_kinds_present': True, 'instance_inventory_completeness_verified': False,
            'export_completeness_verified': False}


def verify_rollback(baseline, forward, restored):
    """A frozen/no-new-writes rehearsal only; never authorizes production rollback."""
    forward_check = compare_snapshots(baseline, forward)
    restored_check = compare_snapshots(baseline, restored)
    return {'safe_frozen_rehearsal': forward_check['equal'] and restored_check['equal'],
            'forward': forward_check, 'restored': restored_check,
            'production_rollback_authorized': False,
            'freeze_and_no_new_writes_verified': False,
            'meaning': 'equality only under caller-asserted frozen rehearsal; not rollback safety proof'}
