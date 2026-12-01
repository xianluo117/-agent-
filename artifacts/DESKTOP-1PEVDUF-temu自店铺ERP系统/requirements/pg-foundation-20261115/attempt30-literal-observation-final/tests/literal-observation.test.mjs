import assert from 'node:assert/strict';
import {parseSourceObservations as parse,readFixedConfig} from '../scripts/literal-observation.mjs';
let passed=0;
function invariant(r){assert.equal(r.file,'CONFIG_SOURCE');assert.equal(r.status,'UNKNOWN');assert.equal(r.dataDir,'UNKNOWN');assert.equal(r.activeRuntimeReference,'UNKNOWN');assert.deepEqual(r.paths,[]);}
function test(name,fn){fn();passed++;console.log('PASS '+name);}
const samples={
 noInitializer:'export declare const config: any;', nonObject:'export const config = undefined;',
 sideEffect:'import "x"; export const paths={images:"images"};', typeOnly:'import type P from "node:path";export const paths={images:"images"};',
 dynamic:'export const paths={images:f(process.env.X,"images")};', reassign:'let p; p=evil; export const paths={images:p("images")};',
 member:'p.join=evil;export const paths={images:p.join("images")};', spread:'export const paths={images:"images",...unknown};',
 functionShadow:'function p(){} export const paths={images:p("images")};', classShadow:'class p{} export const paths={images:new p("images")};',
 letExport:'export let paths={images:"images"}; paths=other;', dead:'if(false){const paths={images:"images"};}',
 logicalOr:'export const paths={images:x||"images"};', logicalNullish:'export const paths={images:x??"images"};',
 multi:'export const config={dataDirectory:"data"},paths={images:"images"};', as:'export const paths={images:"images" as string};',
 nonNull:'export const paths={images:fn("images")!};', template:'export const paths={images:`images`};',
 comment:'// export const paths={images:"images"};\nexport const config:unknown;',
 secret:'export const paths={images:"SECRET_VALUE"};eval("globalThis.SHOULD_NOT_RUN=1");'
};
for(const [name,source] of Object.entries(samples))test('syntax.'+name,()=>{const r=parse(source,'SECRET_FILENAME');invariant(r);assert.equal(r.parseStatus,'PARSED');assert.ok(!JSON.stringify(r).includes('SECRET'));if(['sideEffect','typeOnly','template'].includes(name))assert.equal(r.literalObservations[0].literal,'images');if(['noInitializer','nonObject','dead','comment','secret'].includes(name))assert.equal(r.literalObservations.length,0);});
test('parseDiagnostic',()=>{const r=parse('export const x = [ }');invariant(r);assert.equal(r.parseStatus,'PARSE_ERROR');});
test('sourceLimit',()=>{const r=parse('x'.repeat(262145));invariant(r);assert.equal(r.reason,'SOURCE_LIMIT');});
test('nodeLimit',()=>{const r=parse('const x=['+'1,'.repeat(25000)+'];');invariant(r);assert.equal(r.reason,'NODE_LIMIT');});
test('observationLimit',()=>{const r=parse('export const paths={'+ 'images:"images",'.repeat(33)+'};');invariant(r);assert.equal(r.reason,'OBSERVATION_LIMIT');});
test('depthLimit',()=>{const r=parse('const x='+'('.repeat(12000)+'1'+')'.repeat(12000)+';');invariant(r);assert.ok(['LIMIT','PARSE_ERROR'].includes(r.parseStatus));});
function mock(o={}){
 const content=Buffer.from('export const paths={images:"images"};');const calls={open:0,read:0,fstat:0,close:0};
 const base={dev:1,ino:2,size:content.length,mtimeMs:3,mode:0o100644,isFile:()=>true,isSymbolicLink:()=>false};
 const api={constants:{O_RDONLY:0,...(o.noFollow===false?{}:{O_NOFOLLOW:131072})},
 lstatSync:()=>{if(o.lstatThrow)throw Error('SECRET');return {...base,...o.before};},
 openSync:()=>{calls.open++;if(o.openThrow)throw Error('SECRET');return 9;},
 fstatSync:()=>{calls.fstat++;if((calls.fstat===1&&o.fstatThrow)||(calls.fstat===2&&o.finalThrow))throw Error('SECRET');return {...base,...(calls.fstat===1?o.opened:o.final)};},
 readSync:(fd,b,off,len)=>{calls.read++;if(o.readThrow)throw Error('SECRET');if(o.growth){b.fill(65,off,off+len);return len;}if(calls.read>1)return 0;content.copy(b,off);return content.length;},
 closeSync:()=>{calls.close++;if(o.closeThrow)throw Error('SECRET');}};
 return {api,calls};
}
function ioCase(name,options,reason,opened=true){test('io.'+name,()=>{const m=mock(options);const out=readFixedConfig(m.api);invariant(out.result);assert.equal(out.exit,2);assert.equal(out.result.reason,reason);assert.equal(m.calls.close,opened?1:0);assert.ok(!JSON.stringify(out).includes('SECRET'));});}
test('io.normalEOF',()=>{const m=mock();const out=readFixedConfig(m.api);invariant(out.result);assert.equal(out.exit,0);assert.equal(m.calls.read,2);assert.equal(m.calls.fstat,2);assert.equal(m.calls.close,1);});
test('io.noFollowAbsentNoOpen',()=>{const m=mock({noFollow:false});const out=readFixedConfig(m.api);assert.equal(out.result.reason,'PLATFORM_UNSUPPORTED');assert.equal(out.exit,2);assert.equal(m.calls.open,0);assert.equal(m.calls.read,0);});
test('io.oversizeNoOpen',()=>{const m=mock({before:{size:262145}});assert.equal(readFixedConfig(m.api).result.reason,'SOURCE_LIMIT');assert.equal(m.calls.open,0);assert.equal(m.calls.read,0);});
ioCase('openedType',{opened:{mode:0o020600,isFile:()=>false}},'FILE_RACE');
ioCase('openedSymlink',{opened:{isSymbolicLink:()=>true}},'FILE_RACE');
ioCase('openedIdentity',{opened:{ino:99}},'FILE_RACE');
ioCase('finalType',{final:{mode:0o020600,isFile:()=>false}},'FILE_CHANGED');
ioCase('finalSymlink',{final:{isSymbolicLink:()=>true}},'FILE_CHANGED');
ioCase('finalIdentity',{final:{mtimeMs:4}},'FILE_CHANGED');
ioCase('openThrow',{openThrow:true},'CONFIG_READ_FAILED',false);
ioCase('fstatThrow',{fstatThrow:true},'CONFIG_READ_FAILED');
ioCase('readThrow',{readThrow:true},'CONFIG_READ_FAILED');
ioCase('finalFstatThrow',{finalThrow:true},'CONFIG_READ_FAILED');
ioCase('closeThrow',{closeThrow:true},'CLOSE_FAILED');
ioCase('closeOverridesEarlierFailure',{readThrow:true,closeThrow:true},'CLOSE_FAILED');
ioCase('MAXplus1',{growth:true},'SOURCE_LIMIT');
test('io.growthStillClosesOnCloseFailure',()=>{const m=mock({growth:true,closeThrow:true});assert.equal(readFixedConfig(m.api).result.reason,'CLOSE_FAILED');assert.equal(m.calls.close,1);});
console.log(JSON.stringify({namedCases:passed,status:'PASS',runtime:'UNKNOWN',realTargetIO:'NOT_RUN_BY_TESTS'}));
