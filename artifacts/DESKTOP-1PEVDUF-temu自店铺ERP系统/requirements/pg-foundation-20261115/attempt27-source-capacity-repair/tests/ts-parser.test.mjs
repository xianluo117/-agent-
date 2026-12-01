import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseSource, parseActualConfig} from '../scripts/parse-config.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const bundle = path.resolve(here, '..');
const root = path.resolve(bundle, '..', '..', '..', '..');
const fixture = fs.readFileSync(path.join(bundle, 'fixtures', 'config-traps.ts'), 'utf8');
const result = parseSource(fixture, 'config-traps.ts');
assert.equal(result.parser, 'typescript-compiler-api');
assert.equal(result.status, 'OK');
assert.equal(result.activeRuntimeReference, 'UNKNOWN');
const components = result.paths.flatMap(x => x.components);
for (const allowed of ['database','images','imports','backups']) assert.ok(components.includes(allowed));
assert.equal(result.dataDir, 'SYMBOLIC_CONFIGURED_DATA_DIR_OR_LOCAL_DEFAULT');
for (const forbidden of ['tokens','security','OPEN_API_KEY=do-not-output']) assert.ok(!JSON.stringify(result).includes(forbidden));
assert.ok(result.rejectedDynamic >= 2);
assert.equal(parseSource('const x: = ;', 'bad.ts').status, 'PARSE_ERROR');
const actual = parseActualConfig(root);
assert.equal(actual.status, 'OK');
assert.equal(actual.activeRuntimeReference, 'UNKNOWN');
for (const allowed of ['database','images','imports','backups']) assert.ok(actual.paths.some(x => x.components.includes(allowed)));
console.log(JSON.stringify({fixture:'PASS',actualConfig:'PASS',runtime:'UNKNOWN',secretOutput:'ABSENT'}));

// No module import/evaluation of the target config and no environment expansion occur.
