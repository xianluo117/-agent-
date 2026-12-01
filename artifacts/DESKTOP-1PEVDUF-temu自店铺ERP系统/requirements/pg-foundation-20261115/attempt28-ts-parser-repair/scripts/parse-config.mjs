import ts from 'typescript';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const ALLOWED = new Set(['database', 'images', 'imports', 'backups']);
const FIELDS = {config: new Set(['dataDirectory']), paths: new Set(['database', 'images', 'imports', 'backups'])};
const MAX_SOURCE = 256 * 1024;
const MAX_NODES = 20000;
const MAX_RECORDS = 32;

function unknownResult(file, reason) { return {file: typeof file === 'string' && file.length < 256 ? file : 'CONFIG_SOURCE', parser: 'typescript-compiler-api', status: 'UNKNOWN', reason, dataDir: 'UNKNOWN', activeRuntimeReference: 'UNKNOWN', paths: []}; }
function literalText(node) { return ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) ? node.text : null; }
function propertyName(node) { return ts.isIdentifier(node) || ts.isStringLiteral(node) ? node.text : null; }
function countNodes(root) { let count = 0; const visit = node => { if (++count > MAX_NODES) throw new Error('NODE_LIMIT'); node.forEachChild(visit); }; visit(root); return count; }
function findPathImport(sf) {
  let binding = null;
  for (const s of sf.statements) {
    if (!ts.isImportDeclaration(s) || s.importClause?.isTypeOnly || !ts.isStringLiteral(s.moduleSpecifier) || s.moduleSpecifier.text !== 'node:path') continue;
    const name = s.importClause.name;
    if (!name || !ts.isIdentifier(name) || binding) return null;
    binding = name.text;
  }
  if (!binding) return null;
  for (const s of sf.statements) if (ts.isVariableStatement(s)) for (const d of s.declarationList.declarations) if (ts.isIdentifier(d.name) && d.name.text === binding) return null;
  return binding;
}
function exportedObjects(sf) {
  const result = new Map();
  for (const s of sf.statements) {
    if (!ts.isVariableStatement(s) || !s.modifiers?.some(m => m.kind === ts.SyntaxKind.ExportKeyword)) continue;
    for (const d of s.declarationList.declarations) if (ts.isIdentifier(d.name) && FIELDS[d.name.text] && ts.isObjectLiteralExpression(d.initializer)) result.set(d.name.text, d.initializer);
  }
  return result;
}
function inspectCall(node, binding) {
  if (!ts.isCallExpression(node) || !ts.isPropertyAccessExpression(node.expression) || !ts.isIdentifier(node.expression.expression) || node.expression.expression.text !== binding || !['join', 'resolve'].includes(node.expression.name.text)) return null;
  const components = []; let dynamic = false;
  for (const arg of node.arguments) { const text = literalText(arg); if (text === null) dynamic = true; else if (ALLOWED.has(text)) components.push(text); }
  if (!components.length) return null;
  return {components: [...new Set(components)], dynamic};
}
function parseSource(source, fileName = 'config.ts') {
  if (typeof source !== 'string') return unknownResult(fileName, 'INVALID_SOURCE');
  if (Buffer.byteLength(source, 'utf8') > MAX_SOURCE) return unknownResult(fileName, 'SOURCE_LIMIT');
  let sf;
  try { sf = ts.createSourceFile(fileName, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS); } catch { return unknownResult(fileName, 'PARSE_EXCEPTION'); }
  if (sf.parseDiagnostics.length) return {...unknownResult(fileName, 'PARSE_ERROR'), diagnostics: sf.parseDiagnostics.slice(0, 3).map(d => d.code)};
  let nodes; try { nodes = countNodes(sf); } catch { return unknownResult(fileName, 'NODE_LIMIT'); }
  const binding = findPathImport(sf); if (!binding) return unknownResult(fileName, 'NODE_PATH_IMPORT_UNPROVEN');
  const objects = exportedObjects(sf); if (!objects.size) return unknownResult(fileName, 'EXPORTED_CONFIG_OBJECT_UNPROVEN');
  const paths = [];
  for (const [exportName, object] of objects) for (const property of object.properties) {
    if (!ts.isPropertyAssignment(property)) continue;
    const field = propertyName(property.name); if (!field || !FIELDS[exportName].has(field)) continue;
    const info = inspectCall(property.initializer, binding); if (!info) continue;
    if (paths.length >= MAX_RECORDS) return unknownResult(fileName, 'RECORD_LIMIT');
    paths.push({exportName, field, line: sf.getLineAndCharacterOfPosition(property.getStart(sf)).line + 1, sourceLiteralEvidence: info.components, evidenceKind: info.dynamic ? 'DYNAMIC_BASE_SUFFIX_ONLY' : 'STATIC_LITERAL'});
  }
  if (!paths.length) return unknownResult(fileName, 'NO_CONFIRMED_PATH_EVIDENCE');
  return {file: fileName, parser: 'typescript-compiler-api', status: 'OK', nodes, dataDir: 'UNKNOWN', activeRuntimeReference: 'UNKNOWN', paths};
}
function packageRoot() { return path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..', '..', '..'); }
function parseActualConfig() { const file = path.join(packageRoot(), 'apps/server/src/config.ts'); const before = fs.lstatSync(file); if (!before.isFile() || before.isSymbolicLink()) return unknownResult('config.ts', 'CONFIG_ENTRY_INVALID'); const source = fs.readFileSync(file, 'utf8'); return parseSource(source, 'apps/server/src/config.ts'); }
export {parseSource, parseActualConfig};
if (process.argv[1] && path.resolve(fileURLToPath(import.meta.url)) === path.resolve(process.argv[1])) { try { process.stdout.write(JSON.stringify(parseActualConfig()) + '\n'); } catch { process.stdout.write(JSON.stringify(unknownResult('CONFIG_SOURCE', 'CONFIG_READ_FAILED')) + '\n'); process.exitCode = 2; } }
