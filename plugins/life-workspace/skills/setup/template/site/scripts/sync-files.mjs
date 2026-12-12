// Copies every non-page file in wiki/ (CSV, PDF, HTML views, downloads) into public/files/
// so the site can serve and embed them. Runs before dev and build.
import fs from 'node:fs';
import path from 'node:path';
import { WIKI_ROOT, FILES_DIR, isHidden } from '../plugins/wiki-paths.mjs';

const PAGE_EXT = new Set(['.md', '.mdx']);

fs.rmSync(FILES_DIR, { recursive: true, force: true });

let count = 0;
function walk(dir) {
	for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
		const abs = path.join(dir, entry.name);
		const rel = path.relative(WIKI_ROOT, abs);
		if (isHidden(rel)) continue;
		if (entry.isDirectory()) walk(abs);
		else if (!PAGE_EXT.has(path.extname(entry.name).toLowerCase())) {
			const dest = path.join(FILES_DIR, rel);
			fs.mkdirSync(path.dirname(dest), { recursive: true });
			fs.copyFileSync(abs, dest);
			count++;
		}
	}
}

walk(WIKI_ROOT);
console.log(`[wiki] copied ${count} file(s) from wiki/ to public/files/`);
