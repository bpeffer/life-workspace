// Copies the browser libraries the site loads on demand into public/vendor/ (generated, not committed). Runs before
// dev and build. Mermaid draws ```mermaid diagrams; public/wiki.js loads it only on pages that have one.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.join(root, 'public/vendor');
fs.mkdirSync(out, { recursive: true });
fs.copyFileSync(path.join(root, 'node_modules/mermaid/dist/mermaid.min.js'), path.join(out, 'mermaid.min.js'));
console.log('[wiki] copied mermaid.min.js to public/vendor/');
