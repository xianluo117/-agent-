import path from 'node:path';
type Config = { dataDirectory: string };
const configuredDataDirectory: string | undefined = process.env.DATA_DIR;
const secretish = "OPEN_API_KEY=do-not-output";
const comment = "path.join('fake','backups')";
const dataDirectory = configuredDataDirectory
  ? path.resolve(serverRoot, configuredDataDirectory)
  : path.join(workspaceRoot, `data`);
const database = path.join(dataDirectory, "database", "temu-analytics.sqlite");
const images = path.join(dataDirectory, "images");
const imports = path.join(dataDirectory, "imports");
const backups = path.join(dataDirectory, "backups");
const dynamic = path.join(dataDirectory, process.env.UNKNOWN_PART!);
const malicious = eval("path.join(dataDirectory, 'security')");
export default { dataDirectory } satisfies Config;
// path.join(dataDirectory, "tokens") must not be extracted.
void database; void images; void imports; void backups; void dynamic; void malicious; void secretish; void comment;
EOF

cat > /dev/null <<'EOF'
EOF