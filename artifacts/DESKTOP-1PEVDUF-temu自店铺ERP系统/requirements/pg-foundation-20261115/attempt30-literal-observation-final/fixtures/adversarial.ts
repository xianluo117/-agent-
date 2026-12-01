import path from 'node:path';
import type { PathLike } from 'node:fs';
import 'side-effect-only';
type C = { dataDirectory: string };
const a: string = "database";
const b = path.join("images");
const c = path.resolve(`imports`);
const d = path.join("backups") as string;
const e = path.join("database")!;
const f = a || path.join("images");
const g = a ?? path.join("imports");
const h = path.join("database"), i = path.join("images");
export const config: C = { dataDirectory: path.join("data") } as C;
export const paths = { database: path.join("database"), images: path.resolve("images"), imports: `imports`, backups: path.join("backups") };
export const noInitializer: C;
export const nonObject: C = a as unknown as C;
function shadow(path: {join: Function}) { return path.join("database"); }
if (false) { path.join("images"); }
class Path { join() { return "backups"; } }
let mutable = path.join("imports"); mutable = path.join("database");
const custom = { join: () => "imports" };
const spread = { ...custom, value: "database" };
const dynamic = path.join(process.env.DATA_DIR!);
const malicious = eval("path.join('backups')");
export const other = path.join("imports");
// path.join("database") in comments is not evidence.
void a; void f; void g; void h; void i; void mutable; void spread; void dynamic; void malicious;
