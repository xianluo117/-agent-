import ts from 'typescript';
import fs from 'node:fs';
import path from 'node:path';

const ALLOWED = new Set(['database','images','imports','backups']);
const MAX_SOURCE = 256 * 1024;
const MAX_NODES = 20000;

function literal(node) {
  return ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) ? node.text : null;
}
function safeOperator(node) {
  return ts.isPropertyAccessExpression(node) && ts.isIdentifier(node.expression) &&
    node.expression.text === 'path' && (node.name.text === 'join' || node.name.text === 'resolve')
    ? node.name.text : null;
}
function walk(node, state, visit) {
  if (++state.nodes > MAX_NODES) throw new Error('NODE_LIMIT');
  visit(node);
  node.forEachChild(child => walk(child, state, visit));
}
function parseSource(source, fileName = 'config.ts') {
  if (typeof source !== 'string' || Buffer.byteLength(source, 'utf8') > MAX_SOURCE) throw new Error('SOURCE_LIMIT');
  const sf = ts.createSourceFile(fileName, source, ts.ScriptTarget.Latest, true, fileName.endsWith('.tsx') ? ts.ScriptKind.TSX : ts.ScriptKind.TS);
  const diagnostics = sf.parseDiagnostics;
  if (diagnostics.length) return {file: fileName, parser: 'typescript-compiler-api', status: 'PARSE_ERROR', paths: [], dataDir: 'UNKNOWN', diagnostics: diagnostics.slice(0, 3).map(d => d.code)};
  const result = {file: fileName, parser: 'typescript-compiler-api', status: 'OK', dataDir: 'UNKNOWN', paths: [], rejectedDynamic: 0};
  const state = {nodes: 0};
  walk(sf, state, node => {
    if (!ts.isCallExpression(node)) return;
    const operator = safeOperator(node.expression);
    if (!operator) return;
    const literals = node.arguments.map(literal);
    const allowed = literals.filter(x => ALLOWED.has(x));
    const hasData = literals.includes('data');
    const hasDynamic = literals.some(x => x === null);
    if (hasDynamic) result.rejectedDynamic++;
    if (allowed.length) {
      result.paths.push({line: sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1, operator, components: allowed});
    } else if (hasData && !hasDynamic) {
      result.paths.push({line: sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1, operator, components: ['data']});
    }
    if (hasDynamic && (hasData || allowed.length)) result.dataDir = 'SYMBOLIC_CONFIGURED_DATA_DIR_OR_LOCAL_DEFAULT';
  });
  result.paths = result.paths.filter((v, i, a) => a.findIndex(x => JSON.stringify(x) === JSON.stringify(v)) === i);
  if (result.dataDir === 'UNKNOWN' && result.paths.some(x => x.components.includes('data'))) result.dataDir = 'SYMBOLIC_LOCAL_DEFAULT_CANDIDATE_ONLY';
  result.activeRuntimeReference = 'UNKNOWN';
  return result;
}
function parseActualConfig(root) {
  const file = path.join(root, 'apps/server/src/config.ts');
  return parseSource(fs.readFileSync(file, 'utf8'), file);
}
export {parseSource, parseActualConfig};
if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname)) {
  process.stdout.write(JSON.stringify(parseActualConfig(process.cwd())) + '\n');
}
