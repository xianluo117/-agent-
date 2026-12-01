// Read-only implementation fingerprint probe. Does not execute project modules or write files.
import {execFileSync,spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const hash=b=>createHash('sha256').update(b).digest('hex');
const git=a=>execFileSync('git',a,{encoding:'utf8'}).trim();
const manifest=JSON.parse(readFileSync('artifacts/requirements/pg-foundation-20261115/evidence/implementation-manifest-repair-round2.json','utf8'));
const added=git(['ls-files','--others','--exclude-standard','apps/server/src/pg-foundation']).split('\n').filter(Boolean).sort();
const paths=[...new Set([...git(['diff','--name-only','HEAD']).split('\n').filter(Boolean),...added])].sort();
if(JSON.stringify(paths)!==JSON.stringify(manifest.files.map(f=>f.path).sort()))throw Error('file set changed');
for(const f of manifest.files)if(hash(readFileSync(f.path))!==f.sha256)throw Error(`changed ${f.path}`);
const chunks=[execFileSync('git',['diff','--binary','HEAD'])];
for(const p of added){const r=spawnSync('git',['diff','--no-index','--binary','--','/dev/null',p]);if(r.status!==1)throw Error('unexpected diff status');chunks.push(r.stdout);}
const diff=hash(Buffer.concat(chunks));if(diff!=='b1faf3f0b4c58aa5a49d1dd22baa95e9f9778a9986f3accc2643ca2e552282c7')throw Error('diff changed');
console.log(JSON.stringify({head:git(['rev-parse','HEAD']),branch:git(['branch','--show-current']),files:paths.length,all_file_hashes_match:true,diff_sha256:diff}));
