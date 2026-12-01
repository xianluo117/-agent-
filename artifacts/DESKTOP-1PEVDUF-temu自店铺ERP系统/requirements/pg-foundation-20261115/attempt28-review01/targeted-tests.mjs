// Independent review: real TS compiler parse only; never evaluate target source.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseSource,parseActualConfig} from '../attempt28-ts-parser-repair/scripts/parse-config.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const out=[];
const cases={
  dynamic:`import path from 'node:path'; export const paths={images:path.join(base,'images')};`,
  noInitializer:`export declare const config: {dataDirectory:string}; import path from 'node:path';`,
  sideEffectImport:`import 'node:path'; export const paths={images:path.join('images')};`,
  typeOnly:`import type path from 'node:path'; export const paths={images:path.join('images')};`,
  reassigned:`import path from 'node:path'; path.join=()=> 'custom'; export const paths={images:path.join('images')};`,
  functionCollision:`import path from 'node:path'; function path(){} export const paths={images:path.join('images')};`,
  classCollision:`import path from 'node:path'; class path {} export const paths={images:path.join('images')};`,
  exportLet:`import path from 'node:path'; export let paths={images:path.join('images')}; paths={images:'other'};`,
  fieldOverwrite:`import path from 'node:path'; export const paths={images:path.join('images')}; paths.images='other';`,
  spreadOverwrite:`import path from 'node:path'; export const paths={images:path.join('images'), ...other};`,
  dead:`import path from 'node:path'; if(false){path.join('images');}`,
  functionShadow:`import path from 'node:path'; function f(path){return path.join('images');}`,
  customVariable:`import path from 'node:path'; const path={join:()=>0}; export const paths={images:path.join('images')};`,
  parseError:`import path from 'node:path'; export const config={paths:[};`,
  sourceLimit:'x'.repeat(256*1024+1),
  nodeLimit:Array.from({length:12000},(_,i)=>`let a${i};`).join('\n')
};
for(const [name,source] of Object.entries(cases)){
 try{out.push({name,result:parseSource(source,'review.ts')});}
 catch(e){out.push({name,thrown:{name:e.name,message:e.message}});}
}
// Pure IO mocks: no source read. Prove metadata size ignored before readFileSync.
const saved={lstatSync:fs.lstatSync,readFileSync:fs.readFileSync};
let reads=0;
try{
 fs.lstatSync=()=>({size:1024*1024*1024,isFile:()=>true,isSymbolicLink:()=>false});
 fs.readFileSync=()=>{reads++; throw new Error('MOCK_FULL_READ_REACHED');};
 try{parseActualConfig();}catch(e){out.push({name:'oversizeFileBeforeRead',reads,thrown:e.message});}
}finally{fs.lstatSync=saved.lstatSync;fs.readFileSync=saved.readFileSync;}
fs.writeFileSync(path.join(here,'targeted-results.json'),JSON.stringify({method:'real compiler API; source strings never executed; oversize read uses fake IO',results:out},null,2)+'\n');
for(const x of out) console.log(JSON.stringify(x));
