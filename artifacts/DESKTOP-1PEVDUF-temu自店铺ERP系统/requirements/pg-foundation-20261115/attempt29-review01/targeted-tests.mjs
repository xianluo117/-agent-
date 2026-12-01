// Offline reviewer harness. No target source evaluation; all IO adversaries mocked.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseSourceObservations as parse,readFixedConfig} from '../attempt29-literal-observation-repair/scripts/literal-observation.mjs';
const here=path.dirname(fileURLToPath(import.meta.url)); const results=[];
const cases={
 noInitializer:'export declare const config: any;',
 sideEffect:'import "node:path"; export const paths={images:"images"};',
 typeOnly:'import type path from "node:path"; export const paths={images:"images"};',
 dynamic:'export const paths={images:path.join(base,"images")};',
 reassigned:'import path from "node:path"; path.join=()=>0; export const paths={images:path.join("images")};',
 memberOverwrite:'export const paths={images:"images"}; paths.images="other";',
 spread:'export const paths={images:"images",...other};',
 functionCollision:'import path from "node:path"; function path(){} export const paths={images:path.join("images")};',
 classCollision:'import path from "node:path"; class path{} export const paths={images:path.join("images")};',
 letExport:'export let paths={images:"images"}; paths={images:"other"};',
 dead:'if(false){path.join("images");}',
 logical:'export const paths={images: unknown || "images", imports: unknown ?? "imports"};',
 multi:'export const paths={images:"images"}, config={dataDirectory:"data"};',
 asObject:'export const config={dataDirectory:"data"} as any;',
 wrappers:'export const paths={images:("images" as string)!, imports:`imports`};',
 parseError:'export const paths={ images: [ };',
 sourceLimit:'x'.repeat(256*1024+1),
 nodeLimit:Array.from({length:12000},(_,i)=>`let a${i};`).join('\n'),
 depth:'export const paths={images:'+ '('.repeat(3000)+'"images"'+')'.repeat(3000)+'};',
 observationLimit:'export const paths={'+Array.from({length:33},()=> 'images:"images"').join(',')+'};'
};
for(const [name,source] of Object.entries(cases)){try{results.push({name,result:parse(source,'review.ts')});}catch(e){results.push({name,thrown:{name:e.name,message:e.message}});}}
results.push({name:'filenameEcho',result:parse('export const paths={images:"images"};','SYNTHETIC_SECRET_DO_NOT_ECHO')});
function ioCase(name,opt={}){
 const text='export const paths={images:"images"};', bytes=Buffer.from(text); let reads=0, closes=0,opens=0, fstats=0,pos=0;const requested=[];
 const base={dev:1,ino:2,size:opt.oversize?256*1024+1:bytes.length,mtimeMs:3,isFile:()=>true,isSymbolicLink:()=>false};
 const api={constants:{O_RDONLY:0,O_NOFOLLOW:opt.noFlag?undefined:2},lstatSync:()=>base,
 openSync:()=>{opens++;if(opt.openError)throw Error('OPEN');return 9;},
 fstatSync:()=>{fstats++;const s={...base};if(opt.openedNonRegular){s.isFile=()=>false;s.isSymbolicLink=()=>true;}if(opt.openRace&&fstats===1)s.ino=3;if(opt.finalRace&&fstats>1)s.mtimeMs=4;return s;},
 readSync:(fd,b,o,len)=>{reads++;requested.push(len);if(opt.readError)throw Error('READ');if(opt.grow){b.fill(120,o,o+len);return len;}const n=Math.min(len,bytes.length-pos,7);if(n<=0)return 0;b.set(bytes.subarray(pos,pos+n),o);pos+=n;return n;},
 closeSync:()=>{closes++;if(opt.closeError)throw Error('CLOSE');}};
 let result;try{result=readFixedConfig(api);}catch(e){result={thrown:e.message};}
 results.push({name,result,opens,reads,closes,fstats,requested,totalRead:opt.grow?requested.reduce((a,b)=>a+b,0):pos});
}
ioCase('ioNormalEOF');ioCase('ioPreOversize',{oversize:true});ioCase('ioGrowthMaxPlusOne',{grow:true});ioCase('ioOpenedNonRegularSameIdentity',{openedNonRegular:true});ioCase('ioOpenedNonRegularNoNoFollow',{openedNonRegular:true,noFlag:true});ioCase('ioOpenRace',{openRace:true});ioCase('ioFinalRace',{finalRace:true});ioCase('ioOpenError',{openError:true});ioCase('ioReadError',{readError:true});ioCase('ioCloseError',{closeError:true});
fs.writeFileSync(path.join(here,'targeted-results.json'),JSON.stringify({method:'real TS parse; no source evaluation; fake IO only',results},null,2)+'\n');
for(const r of results) console.log(JSON.stringify(r));
