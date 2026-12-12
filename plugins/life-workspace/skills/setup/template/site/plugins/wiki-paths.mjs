// Shared paths for the wiki build. The pages live in the wiki folder (site.config.mjs `wikiDir`); this app only renders them.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import config from '../site.config.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));

export const SITE_ROOT = path.resolve(here, '..');
export const WIKI_ROOT = path.resolve(SITE_ROOT, config.wikiDir);
// Non-page files (CSV, PDF, HTML views, downloads) are copied here and served under /files/.
export const FILES_DIR = path.join(SITE_ROOT, 'public', 'files');
export const FILES_URL = '/files';

// Files and folders starting with "_" or "." are never published.
export function isHidden(relPath) {
	return relPath.split(/[\\/]/).some((part) => part.startsWith('_') || part.startsWith('.'));
}
