import path from 'node:path';
import type { PathLike } from 'node:fs';
type Config = { dataDirectory: string };
const configuredDataDirectory: string | undefined = process.env.DATA_DIR;
const dataDirectory = configuredDataDirectory
  ? path.resolve(serverRoot, configuredDataDirectory)
  : path.join(workspaceRoot, `data`);
export const config: Config = { dataDirectory } as Config;
export const paths = {
  database: path.join(config.dataDirectory!, "database", "temu-analytics.sqlite"),
  images: path.join(config.dataDirectory!, "images"),
  imports: path.join(config.dataDirectory!, "imports"),
  backups: path.join(config.dataDirectory!, "backups"),
};
const secretish = "OPEN_API_KEY=do-not-output";
// path.join(config.dataDirectory, "tokens") is only a comment.
void secretish;
export type { Config };
