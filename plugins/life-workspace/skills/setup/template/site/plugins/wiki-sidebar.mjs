// Builds the Starlight sidebar from the wiki/ folder.
// Starlight's `autogenerate` only finds pages under src/content/docs, and the
// wiki lives outside the app, so we walk the folder ourselves.
import fs from 'node:fs';
import path from 'node:path';
import { WIKI_ROOT, isHidden } from './wiki-paths.mjs';
import { normalizeDate, shortWhen } from './wiki-dates.mjs';

const frontMatter = (file) => {
	const text = fs.readFileSync(file, 'utf8');
	const m = text.match(/^---\n([\s\S]*?)\n---/);
	const fm = m ? m[1] : '';
	const get = (key) => {
		const r = fm.match(new RegExp(`^${key}:\\s*(.*)$`, 'm'));
		return r ? r[1].trim().replace(/^["']|["']$/g, '') : undefined;
	};
	return { title: get('title'), order: Number(get('sidebarOrder')) || undefined, pinned: get('pinned') === 'true', date: normalizeDate(get('date')), endDate: normalizeDate(get('endDate')) };
};

const slugFor = (rel) =>
	'/' +
	rel
		.replace(/\.mdx?$/, '')
		.replace(/(^|\/)index$/, '')
		.toLowerCase()
		.replace(/\s+/g, '-') +
	'/';

const byLabel = (a, b) => (a.order ?? 999) - (b.order ?? 999) || a.label.localeCompare(b.label, 'en', { numeric: true });
// Dated items newest first, then undated ones by label.
const byDateThenLabel = (a, b) =>
	(a.date && b.date ? b.date.localeCompare(a.date) : a.date ? -1 : b.date ? 1 : 0) || byLabel(a, b);
const badgeFor = (fm) => {
	const text = shortWhen(fm.date, fm.endDate);
	return text ? { text, variant: 'note' } : undefined;
};

// `extra`: other top-level folders shown as groups inside this one (a generated folder kept at the top level, say).
// `order`: folder or file names to list first, in that order, after the Overview.
function itemsFor(dirRel, { extra = [], order = [] } = {}) {
	const dirAbs = path.join(WIKI_ROOT, dirRel);
	const entries = fs.readdirSync(dirAbs, { withFileTypes: true });
	const pages = [];
	const groups = [];
	for (const e of entries) {
		const rel = path.posix.join(dirRel, e.name);
		if (isHidden(rel)) continue;
		if (e.isDirectory()) {
			const index = path.join(WIKI_ROOT, rel, 'index.md');
			const children = itemsFor(rel);
			if (!fs.existsSync(index) && children.length === 0) continue;
			const label = fs.existsSync(index) ? frontMatter(index).title ?? e.name : e.name;
			const ifm = fs.existsSync(index) ? frontMatter(index) : {};
			groups.push({ key: e.name, label, collapsed: true, items: children, order: ifm.order, date: ifm.date, ...(badgeFor(ifm) ? { badge: badgeFor(ifm) } : {}) });
		} else if (/\.mdx?$/.test(e.name) && !/^index\.mdx?$/.test(e.name)) {
			const fm = frontMatter(path.join(dirAbs, e.name));
			pages.push({ key: e.name, label: fm.title ?? e.name, link: slugFor(rel), order: fm.order, date: fm.date, ...(badgeFor(fm) ? { badge: badgeFor(fm) } : {}) });
		}
	}
	for (const dir of extra) {
		const index = path.join(WIKI_ROOT, dir, 'index.md');
		const ifm = fs.existsSync(index) ? frontMatter(index) : {};
		groups.push({ key: dir, label: ifm.title ?? dir, collapsed: true, items: itemsFor(dir) });
	}
	const own = path.join(dirAbs, 'index.md');
	const overview = fs.existsSync(own) ? [{ label: 'Overview', link: slugFor(path.posix.join(dirRel, 'index.md')) }] : [];
	const strip = ({ key, order, date, ...rest }) => rest;
	const listed = [...pages, ...groups].filter((i) => order.includes(i.key)).sort((a, b) => order.indexOf(a.key) - order.indexOf(b.key));
	const rest = (list) => list.filter((i) => !order.includes(i.key)).sort(byDateThenLabel);
	return [...overview, ...listed, ...rest(pages), ...rest(groups)].map(strip);
}

export function sectionSidebar(sections) {
	return sections
		.filter(([, directory]) => fs.existsSync(path.join(WIKI_ROOT, directory)))
		.map(([label, directory, options]) => ({ label, collapsed: true, items: itemsFor(directory, options) }));
}

// Pages with `pinned: true` in front matter, for the Pinned group at the top of the sidebar.
export function pinnedSidebar() {
	const found = [];
	const walk = (dirRel) => {
		for (const e of fs.readdirSync(path.join(WIKI_ROOT, dirRel), { withFileTypes: true })) {
			const rel = path.posix.join(dirRel, e.name);
			if (isHidden(rel)) continue;
			if (e.isDirectory()) walk(rel);
			else if (/\.mdx?$/.test(e.name)) {
				const fm = frontMatter(path.join(WIKI_ROOT, rel));
				if (fm.pinned) found.push({ label: fm.title ?? e.name, link: slugFor(rel), ...(badgeFor(fm) ? { badge: badgeFor(fm) } : {}) });
			}
		}
	};
	walk('');
	found.sort((a, b) => a.label.localeCompare(b.label, 'en', { numeric: true }));
	return found.length ? [{ label: 'Pinned', collapsed: false, items: found }] : [];
}
