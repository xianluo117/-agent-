"""Offline deterministic package generation only. Run from B project root."""
import ast, base64, hashlib, json, pathlib
b = pathlib.Path('artifacts/requirements/pg-foundation-20261115')
r = b / 'attempt32-db-source-preflight'
source = (b / 'attempt24-journal-repair/scripts/upgrade.py').read_text()
tree = ast.parse(source)
values = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ('PIN', 'PAYLOADS')}
old = base64.b64decode(values['PAYLOADS']['restricted-wrapper.py'])
receipt = base64.b64decode(values['PAYLOADS']['new-receipt.json'])
assert hashlib.sha256(old).hexdigest() == '50a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4'
assert hashlib.sha256(receipt).hexdigest() == '894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a'
text = old.decode()
text = text.replace("('identity', 'probe', 'inventory-discovery')", "('identity', 'probe', 'inventory-discovery', 'db-source-preflight')", 1)
fragment = (r / 'evidence/preflight.fragment.py').read_text()
text = text.replace("command = os.environ.get('SSH_ORIGINAL_COMMAND', '')", fragment + "\ncommand = os.environ.get('SSH_ORIGINAL_COMMAND', '')", 1)
text = text.replace("elif command == 'probe':", "elif command == 'db-source-preflight':\n    sys.exit(_a32_preflight())\nelif command == 'probe':", 1)
new = text.encode()
assert len(new) < 16384, 'Wrapper exceeds unchanged updater read limit; STOP'
obj = json.loads(receipt)
assert set(obj['files']) == {'restricted-wrapper', '.ssh/authorized_keys'}
obj['revision'] = 32
obj['files']['restricted-wrapper']['sha256'] = hashlib.sha256(new).hexdigest()
obj['files']['restricted-wrapper']['bytes'] = len(new)
new_receipt = (json.dumps(obj, sort_keys=True) + '\n').encode()
files = {'old-wrapper.py': old, 'restricted-wrapper.py': new, 'old-receipt.json': receipt, 'new-receipt.json': new_receipt, 'authorized_keys.expected': base64.b64decode(values['PAYLOADS']['authorized_keys.expected'])}
for name, data in files.items(): (r / 'scripts' / name).write_bytes(data)
print(json.dumps({k: {'sha256': hashlib.sha256(v).hexdigest(), 'bytes': len(v)} for k,v in files.items()}, indent=2))
