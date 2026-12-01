import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseSource, parseActualConfig} from '../scripts/parse-config.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const bundle = path.resolve(here, '..');
const root = path.resolve(bundle, '..', '..', '..', '..');
const read = name => fs.readFileSync(path.join(bundle, 'fixtures', name), 'utf8');

const valid = parseSource(read('valid-config.ts'), 'valid-config.ts');
assert.equal(valid.status, 'OK');
assert.equal(valid.dataDir, 'UNKNOWN');
assert.equal(valid.activeRuntimeReference, 'UNKNOWN');
assert.deepEqual(valid.paths.map(x => x.sourceLiteralEvidence).sort((a,b)=>a[0].localeCompare(b[0])), [['backups'], ['database'], ['images'], ['imports']]);
assert.ok(valid.paths.every(x => x.exportName === 'paths' && x.evidenceKind === 'DYNAMIC_BASE_SUFFIX_ONLY'));
assert.ok(!JSON.stringify(valid).includes('OPEN_API_KEY'));
assert.ok(!JSON.stringify(valid).includes('tokens'));

const rejected = parseSource(read('rejections.ts'), 'rejections.ts');
assert.equal(rejected.status, 'UNKNOWN');
assert.equal(rejected.reason, 'NO_CONFIRMED_PATH_EVIDENCE');
assert.equal(rejected.paths.length, 0);
assert.equal(rejected.activeRuntimeReference, 'UNKNOWN');
assert.ok(!JSON.stringify(rejected).includes('OPEN_API_KEY'));

const invalid = parseSource(read('parse-error.ts'), 'parse-error.ts');
assert.equal(invalid.status, 'UNKNOWN');
assert.equal(invalid.reason, 'PARSE_ERROR');
assert.ok(Array.isArray(invalid.diagnostics));

const actual = parseActualConfig(root);
assert.equal(actual.status, 'OK');
assert.equal(actual.dataDir, 'UNKNOWN');
assert.equal(actual.activeRuntimeReference, 'UNKNOWN');
assert.deepEqual(actual.paths.map(x => x.sourceLiteralEvidence).sort((a,b)=>a[0].localeCompare(b[0])), [['backups'], ['database'], ['images'], ['imports']]);
console.log(JSON.stringify({valid:'PASS',rejections:'PASS',parseDiagnostics:'PASS',actualConfig:'PASS',runtime:'UNKNOWN',secretOutput:'ABSENT'}));
