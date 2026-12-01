import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseSourceObservations, readFixedConfig} from '../scripts/literal-observation.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'..','..','..','..');
const fixture=fs.readFileSync(path.join(path.resolve(here,'..'),'fixtures','adversarial.ts'),'utf8');
let tests=0;
function ok(v){assert.ok(v);tests++;}
function eq(a,b){assert.deepEqual(a,b);tests++;}
let r=parseSourceObservations(fixture,'adversarial.ts'); eq(r.status,'UNKNOWN'); eq(r.parseStatus,'PARSED'); eq(r.paths,[]); eq(r.dataDir,'UNKNOWN'); eq(r.activeRuntimeReference,'UNKNOWN'); ok(r.literalObservations.length>0); ok(r.literalObservations.every(x=>x.evidence==='SYNTAX_LITERAL_ONLY_NO_BINDING_OR_RUNTIME_INFERENCE')); ok(!JSON.stringify(r).includes('eval')); ok(!JSON.stringify(r).includes('process.env')); ok(!JSON.stringify(r).includes('OPEN_API_KEY'));
r=parseSourceObservations('import type path from "node:path"; export const paths={database:"database"};'); eq(r.parseStatus,'PARSED'); eq(r.literalObservations[0].literal,'database');
r=parseSourceObservations('import path from "node:path"; export const paths={database:"database"}; const path=1;'); eq(r.parseStatus,'PARSED'); eq(r.paths,[]);
r=parseSourceObservations('import path from "node:path"; export const paths={database:"database"};'); eq(r.paths,[]); eq(r.status,'UNKNOWN');
r=parseSourceObservations('import path from "node:path"; export const paths={database:"database"};', 'x.ts'); eq(r.literalObservations[0].field,'database');
r=parseSourceObservations('import path from "node:path"; export const paths={database:"database"};\nexport const x=1;'); ok(r.literalObservations.length===1);
r=parseSourceObservations('import path from "node:path"; export const paths = { database: [ ...x ] };'); eq(r.status,'UNKNOWN');
r=parseSourceObservations('import path from "node:path"; export const paths = { database: undefined };'); eq(r.literalObservations.length,0);
r=parseSourceObservations('import path from "node:path"; export const paths = { database: "database" };', 'x.ts'); eq(r.dataDir,'UNKNOWN');
r=parseSourceObservations('import path from "node:path"; export const paths = { database: "database" };\nconst z = "OPEN_API_KEY";'); ok(!JSON.stringify(r).includes('OPEN_API_KEY'));
r=parseSourceObservations('import path from "node:path"; export const paths = { database: `database` };'); eq(r.literalObservations[0].literal,'database');
r=parseSourceObservations('import path from "node:path"; export const paths = { database: "database" };\nexport const paths2={images:"images"};'); ok(r.literalObservations.every(x=>x.exportName==='paths'));
r=parseSourceObservations('const x: = ;','bad.ts'); eq(r.parseStatus,'PARSE_ERROR'); eq(r.status,'UNKNOWN');
r=parseSourceObservations('x'.repeat(256*1024+1),'large.ts'); eq(r.reason,'SOURCE_LIMIT');
r=parseSourceObservations('const x=1;','small.ts'); eq(r.paths,[]);
const actual=readFixedConfig(); eq(actual.exit,0); eq(actual.result.status,'UNKNOWN'); eq(actual.result.parseStatus,'PARSED'); eq(actual.result.paths,[]); ok(actual.result.literalObservations.some(x=>x.literal==='database')); ok(actual.result.literalObservations.some(x=>x.literal==='images'));
function mock(content,{statGrowth=false,tooLarge=false,openError=false}={}){let closed=false;let consumed=false;const s={dev:1,ino:2,size:tooLarge?256*1024+1:content.length,mtimeMs:3,isFile:()=>true,isSymbolicLink:()=>false};return {constants:{O_RDONLY:1,O_NOFOLLOW:2},lstatSync:()=>s,openSync:()=>{if(openError)throw Error();return 9},fstatSync:()=>statGrowth?{...s,mtimeMs:4}:s,readSync:(fd,b,o,l)=>{if(tooLarge){b.fill(1,0,l);return l;}if(consumed)return 0;consumed=true;b.set(Buffer.from(content),o);return Buffer.byteLength(content);},closeSync:()=>{closed=true},get closed(){return closed}};}
let io=readFixedConfig(mock('import path from "node:path"; export const paths={database:"database"};')); eq(io.exit,0); io=readFixedConfig(mock('x',{statGrowth:true})); eq(io.result.reason,'FILE_RACE'); io=readFixedConfig(mock('x',{tooLarge:true})); eq(io.result.reason,'SOURCE_LIMIT'); io=readFixedConfig(mock('x',{openError:true})); eq(io.result.reason,'CONFIG_READ_FAILED');
console.log(JSON.stringify({tests,parser:'PASS',ioMocks:'PASS',status:'UNKNOWN',paths:[]}));
