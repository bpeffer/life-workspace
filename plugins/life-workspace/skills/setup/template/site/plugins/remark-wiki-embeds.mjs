// Remark plugin for the wiki. Lets pages stay plain Markdown (readable on GitHub and by any agent)
// while the site renders richer embeds:
//
//   ![Caption](./data/table.csv)         -> sortable table + download link
//   ![](../reference/some-page.md)       -> the other page's content shown inline
//   ![Caption](./files/report.pdf)       -> inline PDF viewer + open link
//   ![Caption](./views/tool.html "700")  -> sandboxed live HTML view (optional height in px)
//   ![Caption](./data/x.csv "bars")      -> a chart drawn at build time (bars, columns, donut, tiles; see wiki-charts.mjs)
//
// It also rewrites relative links: page links (./other.md) become site URLs, and links or images
// pointing at other files become /files/... URLs (scripts/sync-files.mjs copies them there).
import fs from 'node:fs';
import path from 'node:path';
import { visit, SKIP } from 'unist-util-visit';
import { fromMarkdown } from 'mdast-util-from-markdown';
import { gfm } from 'micromark-extension-gfm';
import { gfmFromMarkdown } from 'mdast-util-gfm';
import { frontmatter } from 'micromark-extension-frontmatter';
import { frontmatterFromMarkdown } from 'mdast-util-frontmatter';
import { WIKI_ROOT, FILES_URL } from './wiki-paths.mjs';
import { CHARTS, renderChart } from './wiki-charts.mjs';

const EMBED_EXT = new Set(['.csv', '.md', '.pdf', '.html', '.htm']);

const isRelative = (url) => url && !/^([a-z][a-z0-9+.-]*:|\/|#)/i.test(url);

const escapeHtml = (s) =>
	String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function splitUrl(url) {
	const m = url.match(/^([^?#]*)([?#].*)?$/);
	return [decodeURI(m[1]), m[2] || ''];
}

function slugFor(absPage) {
	let rel = path.relative(WIKI_ROOT, absPage).replace(/\\/g, '/').replace(/\.mdx?$/i, '');
	rel = rel.replace(/(^|\/)index$/i, '');
	return '/' + rel.split('/').filter(Boolean).map((p) => p.toLowerCase().replace(/\s+/g, '-')).join('/') + (rel ? '/' : '');
}

function fileUrl(absFile) {
	const rel = path.relative(WIKI_ROOT, absFile).replace(/\\/g, '/');
	return FILES_URL + '/' + rel.split('/').map(encodeURIComponent).join('/');
}

function parseCsv(text) {
	const rows = [];
	let row = [];
	let field = '';
	let quoted = false;
	text = text.replace(/^﻿/, '');
	for (let i = 0; i < text.length; i++) {
		const c = text[i];
		if (quoted) {
			if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
			else if (c === '"') quoted = false;
			else field += c;
		} else if (c === '"') quoted = true;
		else if (c === ',') { row.push(field); field = ''; }
		else if (c === '\n' || c === '\r') {
			if (c === '\r' && text[i + 1] === '\n') i++;
			row.push(field); rows.push(row); row = []; field = '';
		} else field += c;
	}
	if (field !== '' || row.length) { row.push(field); rows.push(row); }
	return rows.filter((r) => r.some((cell) => cell.trim() !== ''));
}

function csvHtml(abs, caption) {
	const rows = parseCsv(fs.readFileSync(abs, 'utf8'));
	const [head = [], ...body] = rows;
	const numeric = (v) => /^[-+$(]*[\d,.]+%?\)?$/.test(v.trim());
	const th = head.map((h) => `<th scope="col">${escapeHtml(h)}</th>`).join('');
	const tr = body
		.map((r) => '<tr>' + head.map((_, i) => {
			const v = r[i] ?? '';
			return `<td${numeric(v) ? ' class="num"' : ''}>${escapeHtml(v)}</td>`;
		}).join('') + '</tr>')
		.join('');
	const name = path.basename(abs);
	return `<figure class="wiki-embed wiki-csv not-content">
<div class="wiki-csv-scroll"><table data-sortable><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table></div>
<figcaption>${caption ? escapeHtml(caption) + ' · ' : ''}${body.length} rows · <a href="${fileUrl(abs)}" download>Download ${escapeHtml(name)}</a></figcaption>
</figure>`;
}

function pdfHtml(abs, caption) {
	const url = fileUrl(abs);
	return `<figure class="wiki-embed wiki-pdf not-content">
<iframe src="${url}" title="${escapeHtml(caption || path.basename(abs))}" loading="lazy"></iframe>
<figcaption>${caption ? escapeHtml(caption) + ' · ' : ''}<a href="${url}" target="_blank" rel="noopener">Open PDF</a></figcaption>
</figure>`;
}

function htmlViewHtml(abs, caption, title) {
	const url = fileUrl(abs);
	const height = /^\d+$/.test(title || '') ? Number(title) : 600;
	return `<figure class="wiki-embed wiki-view not-content">
<iframe src="${url}" title="${escapeHtml(caption || path.basename(abs))}" loading="lazy" sandbox="allow-scripts allow-forms allow-popups allow-downloads" style="height:${height}px"></iframe>
<figcaption>${caption ? escapeHtml(caption) + ' · ' : ''}<a href="${url}" target="_blank" rel="noopener">Open full screen</a></figcaption>
</figure>`;
}

function includeMarkdown(abs, depth) {
	const tree = fromMarkdown(fs.readFileSync(abs, 'utf8'), {
		extensions: [gfm(), frontmatter(['yaml'])],
		mdastExtensions: [gfmFromMarkdown(), frontmatterFromMarkdown(['yaml'])],
	});
	tree.children = tree.children.filter((n) => n.type !== 'yaml');
	transform(tree, path.dirname(abs), depth + 1);
	return tree.children;
}

function missing(rel) {
	return { type: 'html', value: `<p class="wiki-missing">Missing embed: <code>${escapeHtml(rel)}</code></p>` };
}

function transform(tree, baseDir, depth = 0) {
	// 1. Block embeds: a paragraph holding only an image whose target is an embeddable file.
	visit(tree, 'paragraph', (node, index, parent) => {
		const kids = node.children.filter((c) => !(c.type === 'text' && c.value.trim() === ''));
		if (kids.length !== 1 || kids[0].type !== 'image' || !isRelative(kids[0].url)) return;
		const img = kids[0];
		const [rel] = splitUrl(img.url);
		const ext = path.extname(rel).toLowerCase();
		if (!EMBED_EXT.has(ext)) return;
		const abs = path.resolve(baseDir, rel);
		let replacement;
		if (!fs.existsSync(abs)) replacement = [missing(rel)];
		else if (ext === '.csv' && CHARTS.has(String(img.title || '').trim().split(/\s+/)[0].toLowerCase()))
			replacement = [{ type: 'html', value: renderChart(parseCsv(fs.readFileSync(abs, 'utf8')), img.alt, img.title) }];
		else if (ext === '.csv') replacement = [{ type: 'html', value: csvHtml(abs, img.alt) }];
		else if (ext === '.pdf') replacement = [{ type: 'html', value: pdfHtml(abs, img.alt) }];
		else if (ext === '.md') {
			replacement = depth > 3
				? [missing(rel + ' (nested too deep)')]
				: [{ type: 'html', value: `<div class="wiki-include" data-source="${escapeHtml(slugFor(abs))}">` },
					...includeMarkdown(abs, depth),
					{ type: 'html', value: `<p class="wiki-include-source"><a href="${slugFor(abs)}">From ${escapeHtml(path.basename(abs, ext))}</a></p></div>` }];
		} else replacement = [{ type: 'html', value: htmlViewHtml(abs, img.alt, img.title) }];
		parent.children.splice(index, 1, ...replacement);
		return [SKIP, index + replacement.length];
	});

	// 2. Relative links and images.
	visit(tree, ['link', 'image', 'definition'], (node) => {
		if (!isRelative(node.url)) return;
		const [rel, rest] = splitUrl(node.url);
		if (!rel) return;
		const abs = path.resolve(baseDir, rel);
		if (/\.mdx?$/i.test(rel)) node.url = slugFor(abs) + rest;
		else if (fs.existsSync(abs) && fs.statSync(abs).isFile()) node.url = fileUrl(abs) + rest;
	});
}

export default function remarkWikiEmbeds() {
	return (tree, file) => {
		const filePath = file.path || file.history?.[0];
		if (!filePath || !path.resolve(filePath).startsWith(WIKI_ROOT)) return;
		transform(tree, path.dirname(path.resolve(filePath)));
	};
}
