import path from 'node:path';
const secretish = "OPEN_API_KEY=do-not-output";
function f(path: { join: (...x: unknown[]) => string }) { return path.join("database"); }
if (false) { path.resolve("images"); }
const custompath = { join: (...x: unknown[]) => "database" };
const dynamic = custompath.join(process.env.UNKNOWN!);
const malicious = eval("path.join('backups')");
export const config = { dynamic, malicious, secretish };
export const notConfig = path.join("images");
// path.join("imports") must not become config evidence.
