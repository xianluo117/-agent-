import ts from 'typescript';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const MAX_SOURCE = 256 * 1024;
const MAX_NODES = 20000;
const MAX_OBSERVATIONS = 32;
const ALLOWED_FIELDS = new Set(['dataDirectory', 'database', 'images', 'imports', 'backups']);
const ALLOWED_LITERALS = new Set(['data', 'database', 'images', 'imports', 'backups']);

function unknown(file, reason, parseStatus='LIMIT') { return {file: safeFile(file), parseStatus, status:'UNKNOWN', dataDir:'UNKNOWN', activeRuntimeReference:'UNKNOWN', paths:[], literalObservations:[], reason}; }
function safeFile(file) { return typeof file === 'string' && file.length < 256 ? file : 'CONFIG_SOURCE'; }
function literal(node) { return ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node) ? node.text : null; }
function propertyName(node) { return ts.isIdentifier(node) || ts.isStringLiteral(node) ? node.text : null; }
function count(root) { let n=0; const visit=x=>{if(++n>MAX_NODES) throw new Error('NODE_LIMIT'); x.forEachChild(visit);}; visit(root); return n; }
function parseSourceObservations(source, fileName='config.ts') {
  if (typeof source !== 'string') return unknown(fileName, 'INVALID_SOURCE');
  if (Buffer.byteLength(source, 'utf8') > MAX_SOURCE) return unknown(fileName, 'SOURCE_LIMIT');
  let sf; try { sf=ts.createSourceFile(fileName, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS); } catch { return unknown(fileName,'PARSE_EXCEPTION','PARSE_ERROR'); }
  if (sf.parseDiagnostics.length) return {...unknown(fileName,'PARSE_ERROR','PARSE_ERROR'), diagnostics:sf.parseDiagnostics.slice(0,3).map(d=>d.code)};
  let nodes; try { nodes=count(sf); } catch { return unknown(fileName,'NODE_LIMIT'); }
  const observations=[];
  for (const statement of sf.statements) {
    if (!ts.isVariableStatement(statement) || !statement.modifiers?.some(m=>m.kind===ts.SyntaxKind.ExportKeyword)) continue;
    for (const declaration of statement.declarationList.declarations) {
      if (!ts.isIdentifier(declaration.name) || !['config','paths'].includes(declaration.name.text) || !ts.isObjectLiteralExpression(declaration.initializer)) continue;
      for (const property of declaration.initializer.properties) {
        if (!ts.isPropertyAssignment(property)) continue;
        const field=propertyName(property.name); if (!field || !ALLOWED_FIELDS.has(field)) continue;
        const literals=[];
        const visit=node=>{const text=literal(node); if(text && ALLOWED_LITERALS.has(text)) literals.push(text); node.forEachChild(visit);};
        visit(property.initializer);
        for(const value of [...new Set(literals)]) {
          if(observations.length>=MAX_OBSERVATIONS) return unknown(fileName,'OBSERVATION_LIMIT');
          observations.push({exportName:declaration.name.text,field,line:sf.getLineAndCharacterOfPosition(property.getStart(sf)).line+1,literal:value,evidence:'SYNTAX_LITERAL_ONLY_NO_BINDING_OR_RUNTIME_INFERENCE'});
        }
      }
    }
  }
  return {file:safeFile(fileName),parseStatus:'PARSED',status:'UNKNOWN',dataDir:'UNKNOWN',activeRuntimeReference:'UNKNOWN',paths:[],literalObservations:observations,nodes};
}
function packageRoot() { return path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..','..','..','..'); }
function fixedConfigPath() { return path.join(packageRoot(),'apps/server/src/config.ts'); }
function sameIdentity(a,b) { return a.dev===b.dev && a.ino===b.ino && a.size===b.size && a.mtimeMs===b.mtimeMs; }
function readFixedConfig(readApi=fs) {
  const file=fixedConfigPath(); let fd;
  let before;
  try {
    before=readApi.lstatSync(file);
    if(!before.isFile() || before.isSymbolicLink()) return {result:unknown('CONFIG_SOURCE','CONFIG_ENTRY_INVALID'),exit:2};
    if(before.size>MAX_SOURCE) return {result:unknown('CONFIG_SOURCE','SOURCE_LIMIT'),exit:2};
    const flags=(readApi.constants?.O_RDONLY??0)|(readApi.constants?.O_NOFOLLOW??0);
    fd=readApi.openSync(file,flags);
    const opened=readApi.fstatSync(fd);
    if(!sameIdentity(before,opened)) return {result:unknown('CONFIG_SOURCE','FILE_RACE'),exit:2};
    const buffer=Buffer.alloc(MAX_SOURCE+1); let offset=0;
    while(offset<buffer.length){const n=readApi.readSync(fd,buffer,offset,buffer.length-offset, null); if(n===0) break; offset+=n;}
    if(offset>MAX_SOURCE) return {result:unknown('CONFIG_SOURCE','SOURCE_LIMIT'),exit:2};
    const after=readApi.fstatSync(fd);
    if(!sameIdentity(before,after)) return {result:unknown('CONFIG_SOURCE','FILE_CHANGED'),exit:2};
    return {result:parseSourceObservations(buffer.subarray(0,offset).toString('utf8'),'apps/server/src/config.ts'),exit:0};
  } catch { return {result:unknown('CONFIG_SOURCE','CONFIG_READ_FAILED'),exit:2}; }
  finally { if(fd!==undefined) try {readApi.closeSync(fd);} catch {} }
}
export {parseSourceObservations,readFixedConfig};
if(process.argv[1] && path.resolve(fileURLToPath(import.meta.url))===path.resolve(process.argv[1])) { const out=readFixedConfig(); process.stdout.write(JSON.stringify(out.result)+'\n'); process.exitCode=out.exit; }
