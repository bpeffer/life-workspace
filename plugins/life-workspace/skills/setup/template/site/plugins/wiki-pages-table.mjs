// Index tables built from the pages they list, so a folder's index never keeps a second copy of each page's facts.
//
//   ![Project](./ "pages Kind, Area, Focus, Next step, Last reviewed; where Status is Active; by Last reviewed")
//
// The target is a folder (usually "./"). Every page in it, and every subfolder with an index.md, is a row. The alt
// text heads the first column, which links each page by its title. After "pages":
//   - the columns, comma-separated: each is a fact read from the page itself
//   - optional "where <Field> is <A>, <B>" (or "is not"): keeps rows whose fact starts with one of the values
//   - optional "by <Field>": sorts by it, newest first when the values are dates; otherwise rows sort by title
//
// A page states a fact as a bullet, `- **Status:** Active`, or as a row of a two-column table, `| Status | Active |`.
// The first one on the page wins. `When` falls back to the page's date and endDate front matter.
import fs from 'node:fs';
import path from 'node:path';
import { isHidden, WIKI_ROOT } from './wiki-paths.mjs';
import { formatWhen, normalizeDate } from './wiki-dates.mjs';

const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];

export const isPagesTable = (title) => /^pages(\s|$)/i.test(String(title || '').trim());

export function parseSpec(title) {
	const clauses = String(title).trim().replace(/^pages\s*/i, '').split(';').map((c) => c.trim()).filter(Boolean);
	const spec = { columns: [], where: null, by: null };
	for (const c of clauses) {
		let m;
		if ((m = c.match(/^where\s+(.+?)\s+is(\s+not)?\s+(.+)$/i)))
			spec.where = { field: m[1].trim(), not: Boolean(m[2]), values: m[3].split(',').map((v) => v.trim().toLowerCase()).filter(Boolean) };
		else if ((m = c.match(/^by\s+(.+)$/i))) spec.by = m[1].trim();
		else spec.columns = c.split(',').map((v) => v.trim()).filter(Boolean);
	}
	return spec;
}

const frontMatter = (text) => {
	const m = text.match(/^---\n([\s\S]*?)\n---/);
	const fm = {};
	for (const line of (m ? m[1] : '').split('\n')) {
		const r = line.match(/^([A-Za-z][\w-]*):\s*(.*)$/);
		if (r) fm[r[1]] = r[2].trim().replace(/^["']|["']$/g, '');
	}
	return fm;
};

// Facts stated on the page: `- **Field:** value` bullets and two-column table rows. First occurrence wins.
export function pageFacts(text) {
	const facts = {};
	const body = text.replace(/^---\n[\s\S]*?\n---\n?/, '');
	const set = (k, v) => { const key = k.trim().toLowerCase(); if (key && !(key in facts)) facts[key] = v.trim(); };
	for (const line of body.split('\n')) {
		let m;
		if ((m = line.match(/^\s*[-*]\s+\*\*([^*]+?):\*\*\s*(.*)$/))) set(m[1], m[2]);
		else if ((m = line.match(/^\s*\*\*([^*]+?):\*\*\s*(.+)$/))) set(m[1], m[2]);
		else if ((m = line.match(/^\s*\|([^|]+)\|([^|]+)\|\s*$/)) && !/^\s*:?-+:?\s*$/.test(m[1])) set(m[1], m[2]);
	}
	return facts;
}

// "Nov 24, 2026", "2026-11-24", "Dec 2026" -> sortable ISO string, or undefined.
export function dateKey(v) {
	const s = String(v || '').replace(/\*|`/g, '').trim();
	const iso = normalizeDate(s.slice(0, 10));
	if (iso) return iso;
	const m = s.match(/^([A-Za-z]{3})[a-z]*\.?\s+(?:(\d{1,2}),?\s+)?(\d{4})/);
	if (!m || !MONTHS.includes(m[1].toLowerCase())) return undefined;
	const mm = String(MONTHS.indexOf(m[1].toLowerCase()) + 1).padStart(2, '0');
	return m[2] ? `${m[3]}-${mm}-${m[2].padStart(2, '0')}` : `${m[3]}-${mm}`;
}

const cell = (v) => String(v ?? '').replace(/\|/g, '\\|').replace(/\n/g, ' ');

// Relative links in a fact are relative to its own page; rewrite them for the index page.
const rebase = (value, fromDir, toDir) =>
	value.replace(/\]\((?!(?:[a-z][a-z0-9+.-]*:|\/|#))([^)\s]+)\)/gi, (all, url) => {
		const rel = path.relative(toDir, path.resolve(fromDir, url)).replace(/\\/g, '/');
		return `](${rel.startsWith('.') ? rel : './' + rel})`;
	});

export function listPages(dirAbs) {
	const out = [];
	for (const e of fs.readdirSync(dirAbs, { withFileTypes: true })) {
		const rel = path.relative(WIKI_ROOT, path.join(dirAbs, e.name)).replace(/\\/g, '/');
		if (isHidden(rel)) continue;
		let file;
		if (e.isDirectory()) file = path.join(dirAbs, e.name, 'index.md');
		else if (/\.mdx?$/i.test(e.name) && !/^index\.mdx?$/i.test(e.name)) file = path.join(dirAbs, e.name);
		if (!file || !fs.existsSync(file)) continue;
		const text = fs.readFileSync(file, 'utf8');
		const fm = frontMatter(text);
		const facts = pageFacts(text);
		if (!('when' in facts) && fm.date) facts.when = formatWhen(fm.date, fm.endDate) || '';
		out.push({ file, title: fm.title || path.basename(file, path.extname(file)), facts });
	}
	return out;
}

// Returns Markdown: a GFM table (so the site treats it like any other table), or a short "None." line.
export function pagesTableMarkdown(dirAbs, indexDir, nameHeader, title) {
	const spec = parseSpec(title);
	let rows = listPages(dirAbs);
	if (spec.where) {
		const { field, not, values } = spec.where;
		const starts = (v) => values.some((w) => v.toLowerCase() === w || v.toLowerCase().startsWith(w) && !/[a-z]/i.test(v[w.length] || ''));
		rows = rows.filter((r) => starts(String(r.facts[field.toLowerCase()] || '').replace(/\*/g, '').trim()) !== not);
	}
	const byTitle = (a, b) => a.title.localeCompare(b.title, 'en', { numeric: true });
	if (spec.by) {
		const key = spec.by.toLowerCase();
		const dates = rows.map((r) => dateKey(r.facts[key]));
		const datey = dates.some(Boolean);
		rows.sort((a, b) => {
			if (datey) return (dateKey(b.facts[key]) || '').localeCompare(dateKey(a.facts[key]) || '') || byTitle(a, b);
			return String(a.facts[key] || '').localeCompare(String(b.facts[key] || ''), 'en', { numeric: true }) || byTitle(a, b);
		});
	} else rows.sort(byTitle);
	if (!rows.length) return '_None._';
	const head = [nameHeader || 'Page', ...spec.columns];
	const lines = [`| ${head.map(cell).join(' | ')} |`, `|${head.map(() => '---').join('|')}|`];
	for (const r of rows) {
		const link = path.relative(indexDir, r.file).replace(/\\/g, '/');
		const name = `[${r.title.replace(/[[\]]/g, '')}](${link.startsWith('.') ? link : './' + link})`;
		const vals = spec.columns.map((c) => rebase(r.facts[c.toLowerCase()] || '', path.dirname(r.file), indexDir));
		lines.push(`| ${[name, ...vals].map(cell).join(' | ')} |`);
	}
	return lines.join('\n');
}
