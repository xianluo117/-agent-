import ts from 'typescript';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const MAX_SOURCE=256*1024, MAX_NODES=20000, MAX_OBSERVATIONS=32;
const ALLOWED_FIELDS=new Set(['dataDirectory','database','images','imports','backups']);
const ALLOWED_LITERALS=new Set(['data','database','images','imports','backups']);
function unknown(reason,parseStatus='LIMIT'){return {file:'CONFIG_SOURCE',parseStatus,status:'UNKNOWN',dataDir:'UNKNOWN',activeRuntimeReference:'UNKNOWN',paths:[],literalObservations:[],reason};}
function literal(node){return ts.isStringLiteral(node)||ts.isNoSubstitutionTemplateLiteral(node)?node.text:null;}
function propertyName(node){return ts.isIdentifier(node)||ts.isStringLiteral(node)?node.text:null;}
function count(root){let n=0;const visit=x=>{if(++n>MAX_NODES)throw Error('NODE_LIMIT');x.forEachChild(visit);};visit(root);return n;}
function parseSourceObservations(source,_hint='config.ts'){
 if(typeof source!=='string')return unknown('INVALID_SOURCE');
 if(Buffer.byteLength(source,'utf8')>MAX_SOURCE)return unknown('SOURCE_LIMIT');
 let sf;try{sf=ts.createSourceFile('CONFIG_SOURCE',source,ts.ScriptTarget.Latest,true,ts.ScriptKind.TS);}catch{return unknown('PARSE_EXCEPTION','PARSE_ERROR');}
 if(sf.parseDiagnostics.length)return {...unknown('PARSE_ERROR','PARSE_ERROR'),diagnostics:sf.parseDiagnostics.slice(0,3).map(d=>d.code)};
 let nodes;try{nodes=count(sf);}catch{return unknown('NODE_LIMIT');}
 const observations=[];
 for(const statement of sf.statements){
  if(!ts.isVariableStatement(statement)||!statement.modifiers?.some(m=>m.kind===ts.SyntaxKind.ExportKeyword))continue;
  for(const declaration of statement.declarationList.declarations){
   if(!ts.isIdentifier(declaration.name)||!['config','paths'].includes(declaration.name.text))continue;
   if(!declaration.initializer){continue;}
   if(!ts.isObjectLiteralExpression(declaration.initializer))continue;
   for(const property of declaration.initializer.properties){
    if(!ts.isPropertyAssignment(property))continue;
    const field=propertyName(property.name);if(!field||!ALLOWED_FIELDS.has(field)||!property.initializer)continue;
    const literals=[];const visit=node=>{const text=literal(node);if(text&&ALLOWED_LITERALS.has(text))literals.push(text);node.forEachChild(visit);};visit(property.initializer);
    for(const value of [...new Set(literals)]){if(observations.length>=MAX_OBSERVATIONS)return unknown('OBSERVATION_LIMIT');observations.push({exportName:declaration.name.text,field,line:sf.getLineAndCharacterOfPosition(property.getStart(sf)).line+1,literal:value,evidence:'SYNTAX_LITERAL_ONLY_NO_BINDING_OR_RUNTIME_INFERENCE'});}
   }
  }
 }
 return {file:'CONFIG_SOURCE',parseStatus:'PARSED',status:'UNKNOWN',dataDir:'UNKNOWN',activeRuntimeReference:'UNKNOWN',paths:[],literalObservations:observations,nodes};
}
function packageRoot(){return path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..','..','..','..','..');}
function fixedConfigPath(){return path.join(packageRoot(),'apps/server/src/config.ts');}
function sameIdentity(a,b){return a.dev===b.dev&&a.ino===b.ino&&a.size===b.size&&a.mtimeMs===b.mtimeMs&&a.mode===b.mode&&Boolean(a.isFile?.())===Boolean(b.isFile?.())&&!Boolean(a.isSymbolicLink?.())&&!Boolean(b.isSymbolicLink?.());}
class ReadFailure extends Error { constructor(code){super(code);this.code=code;} }
function readFixedConfig(readApi=fs){
 const file=fixedConfigPath();let fd;let result=unknown('CONFIG_READ_FAILED');let exit=2;
 try{
  const before=readApi.lstatSync(file);if(!before.isFile()||before.isSymbolicLink())throw new ReadFailure('CONFIG_ENTRY_INVALID');
  if(before.size>MAX_SOURCE)throw new ReadFailure('SOURCE_LIMIT');
  const nofollow=readApi.constants?.O_NOFOLLOW;if(!nofollow)throw new ReadFailure('PLATFORM_UNSUPPORTED');
  fd=readApi.openSync(file,(readApi.constants.O_RDONLY??0)|nofollow);
  const opened=readApi.fstatSync(fd);if(!opened.isFile?.()||opened.isSymbolicLink?.()||!sameIdentity(before,opened))throw new ReadFailure('FILE_RACE');
  const buffer=Buffer.alloc(MAX_SOURCE+1);let offset=0;while(offset<buffer.length){const n=readApi.readSync(fd,buffer,offset,buffer.length-offset,null);if(n===0)break;offset+=n;}
  if(offset>MAX_SOURCE)throw new ReadFailure('SOURCE_LIMIT');
  const after=readApi.fstatSync(fd);if(!after.isFile?.()||after.isSymbolicLink?.()||!sameIdentity(before,after))throw new ReadFailure('FILE_CHANGED');
  result=parseSourceObservations(buffer.subarray(0,offset).toString('utf8'));exit=0;
 }catch(error){result=unknown(error instanceof ReadFailure ? error.code : 'CONFIG_READ_FAILED');exit=2;}
 finally{if(fd!==undefined){try{readApi.closeSync(fd);}catch{result=unknown('CLOSE_FAILED');exit=2;}}}
 return {result,exit};
}
export {parseSourceObservations,readFixedConfig};
if(process.argv[1]&&path.resolve(fileURLToPath(import.meta.url))===path.resolve(process.argv[1])){const out=readFixedConfig();process.stdout.write(JSON.stringify(out.result)+'\n');process.exitCode=out.exit;}
