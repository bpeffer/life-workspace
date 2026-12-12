// Charts drawn from a CSV at build time, as inline SVG plus plain HTML text: no iframes, no scripts.
// remark-wiki-embeds.mjs calls renderChart() when a CSV embed has a chart name as its title:
//
//   ![Groceries · Dec 1–7](./data/x.csv "bars")              progress against a target, with a pace marker
//   ![Groceries · Dec 1–7](./data/x.csv "bars large")        the same, one headline bar with a big number
//   ![Spending by month](./data/x.csv "columns")             monthly columns, target ticks, shaded months
//   ![Savings by goal](./data/x.csv "donut")                 a donut with its legend
//   ![](./data/x.csv "tiles")                                stat tiles
//   ![Move · key dates](./data/x.csv "timeline")             dated events in order, with a Today line
//   ![Us vs similar households](./data/x.csv "pairs")        two bars per row: ours against a comparison
//   ![Dining out · visits](./data/x.csv "columns count")     columns of counts instead of dollars
//
// The columns each chart reads are documented in the wiki's _style.md. Colors: a caption whose first word is one of
// the scopes in site.config.mjs (`chartScopes`, for example the people in a household) takes that scope's color,
// and the first scope is the default; orange means over and nothing else; categories get a muted palette of their
// own. Every color is a CSS variable (src/styles/wiki.css), so the charts follow light and dark mode and print.

import config from '../site.config.mjs';

export const CHARTS = new Set(['bars', 'columns', 'donut', 'tiles', 'timeline', 'pairs']);

const esc = (s) =>
	String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

const num = (v) => {
	if (v === undefined || v === null || String(v).trim() === '') return null;
	const n = Number(String(v).replace(/[$,\s]/g, '').replace(/^−/, '-'));
	return Number.isFinite(n) ? n : null;
};

const money = (v) => (v < 0 ? '−$' : '$') + Math.round(Math.abs(v)).toLocaleString('en-US');
const moneyFmt = (v) => (v < 0 ? '−$' : '$') + Math.round(Math.abs(v)).toLocaleString('en-US');
const count = (v) => (v < 0 ? '−' : '') + Math.round(Math.abs(v)).toLocaleString('en-US');
const pct = (v) => `${Math.max(0, Math.min(100, v * 100)).toFixed(2)}%`;
const truthy = (v) => /^(1|y|yes|true)$/i.test(String(v ?? '').trim());

// Scopes from site.config.mjs, in color order: the first takes --hl-s1, the second --hl-s2, the third --hl-s3.
const SCOPES = (config.chartScopes || []).map((s) => String(s).toLowerCase()).slice(0, 3);
const slot = (s) => Math.max(0, SCOPES.indexOf(s)) + 1;
// The scope a chart belongs to comes from its caption's first word ("Household · December spending").
const scopeOf = (caption) => {
	const w = String(caption || '').trim().split(/[\s·,]/)[0].toLowerCase();
	return SCOPES.includes(w) ? w : null;
};
const scopeVar = (s) => `var(--hl-s${slot(s)})`;

// Muted category palette, keyed by the design system's short names (and their usual spellings).
const CATEGORY = [
	['groceries', /^groceries/i],
	['dining', /^dining/i],
	['gas', /^gas/i],
	['pets', /^pets/i],
	['home', /^home/i],
	['subs', /^subs/i],
];
const categoryOf = (label) => (CATEGORY.find(([, re]) => re.test(String(label).trim())) || [null])[0];

function eyebrow(caption, right = '') {
	if (!caption && !right) return '';
	const s = scopeOf(caption);
	const dot = s ? `<span class="hl-dot" style="background:${scopeVar(s)}" aria-hidden="true"></span>` : '';
	return `<div class="hl-eyebrow"><span>${dot}${esc(caption)}</span>${right ? `<span>${right}</span>` : ''}</div>`;
}

// ---------------------------------------------------------------- bars
// label, spent, target, pace (0–1 of the period gone; blank = no marker), state (words, optional), note (optional)
function barState(spent, target, pace, large) {
	if (target === null || target <= 0) return { text: spent ? `${money(spent)} so far` : 'Nothing yet', cls: '' };
	if (spent > target) return { text: `▲ Over by ${money(spent - target)}`, cls: 'hl-over' };
	if (pace !== null && pace < 1) {
		const expected = target * pace;
		if (large) {
			return spent <= expected
				? { text: `${money(expected - spent)} under pace`, cls: 'hl-good' }
				: { text: `▲ ${money(spent - expected)} ahead of pace`, cls: 'hl-strong' };
		}
		if (spent - expected > Math.max(25, 0.1 * target)) return { text: `▲ Ahead of pace · ${Math.round((spent / target) * 100)}% used`, cls: 'hl-strong' };
		return { text: `On pace · ${money(target - spent)} left`, cls: '' };
	}
	return { text: `Under by ${money(target - spent)}`, cls: '' };
}

function barSvg(spent, target, pace, scope, height) {
	const over = target !== null && spent > target;
	const share = target ? Math.min(1, Math.max(0, spent / target)) : 0;
	const fill = over ? 'var(--hl-over)' : scopeVar(scope);
	const r = height / 2;
	const mark = pace !== null && pace > 0 && pace <= 1
		? `<rect x="${pct(pace)}" y="0" width="2" height="${height + 6}" rx="1" transform="translate(-1 0)" style="fill:var(--hl-mark)"/>`
		: '';
	const label = target ? `${money(spent)} of ${money(target)}${pace !== null && pace < 1 ? `; pace marker at ${Math.round(pace * 100)}%` : ''}` : money(spent);
	return `<svg class="hl-bar" width="100%" height="${height + 6}" role="img" aria-label="${esc(label)}">
<rect x="0" y="3" width="100%" height="${height}" rx="${r}" style="fill:var(--hl-track)"/>
${share > 0 ? `<rect x="0" y="3" width="${pct(share)}" height="${height}" rx="${r}" style="fill:${fill}"/>` : ''}
${mark}</svg>`;
}

function bars(rows, caption, flags) {
	const scope = scopeOf(caption);
	if (flags.has('large')) {
		const r = rows[0] || {};
		const spent = num(r.spent) ?? 0, target = num(r.target), pace = num(r.pace);
		const st = r.state ? { text: r.state, cls: target !== null && spent > target ? 'hl-over' : '' } : barState(spent, target, pace, true);
		const mid = pace !== null && pace < 1 ? (r.note || 'Pace today') : (r.note || '');
		return `<figure class="hl-chart hl-card hl-bars-large not-content">
${eyebrow(caption || r.label, `<span class="${st.cls}">${esc(st.text)}</span>`)}
<div class="hl-big"><span class="hl-num">${money(spent)}</span>${target !== null ? `<span class="hl-of">of ${money(target)}</span>` : ''}</div>
${barSvg(spent, target, pace, scope, 12)}
<div class="hl-axis"><span>$0</span><span>${esc(mid)}</span><span>${target !== null ? money(target) : ''}</span></div>
</figure>`;
	}
	const items = rows.map((r) => {
		const spent = num(r.spent) ?? 0, target = num(r.target), pace = num(r.pace);
		const over = target !== null && spent > target;
		const st = r.state ? { text: r.state, cls: over ? 'hl-over' : '' } : barState(spent, target, pace, false);
		const cat = categoryOf(r.label);
		const swatch = cat ? `<span class="hl-swatch" style="background:var(--hl-cat-${cat})" aria-hidden="true"></span>` : '';
		return `<li>
<div class="hl-row"><span class="hl-label">${swatch}${esc(r.label)}</span><span class="hl-num${over ? ' hl-over' : ''}">${money(spent)}${target !== null ? ` <span class="hl-of">/ ${money(target)}</span>` : ''}</span></div>
${barSvg(spent, target, pace, scope, 8)}
<div class="hl-row hl-small"><span class="hl-state ${st.cls}">${esc(st.text)}</span>${r.note ? `<span class="hl-note">${esc(r.note)}</span>` : ''}</div>
</li>`;
	});
	return `<figure class="hl-chart hl-card hl-bars not-content">
${eyebrow(caption)}
<ul>${items.join('')}</ul>
</figure>`;
}

// ---------------------------------------------------------------- columns
// label, value, target (blank = no tick), shade (text; marks the month and names the band), partial (1 = in progress)
function niceMax(v) {
	if (v <= 0) return 1;
	const p = 10 ** Math.floor(Math.log10(v));
	return [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].map((m) => m * p).find((m) => m >= v);
}

function columns(rows, caption, flags = new Set()) {
	const money = flags.has('count') ? count : moneyFmt;
	const scope = scopeOf(caption);
	const H = 150, top = 8;
	const vals = rows.map((r) => Math.max(0, num(r.value) ?? 0));
	const tgts = rows.map((r) => num(r.target));
	const max = niceMax(Math.max(...vals, ...tgts.filter((t) => t !== null), 1));
	const n = rows.length || 1;
	const plot = 88;   // percent of the width for the columns; the rest holds the gridline labels
	const slot = plot / n, gap = Math.min(slot * 0.28, 3);
	const y = (v) => top + H - (v / max) * H;
	const shaded = rows.map((r) => String(r.shade || '').trim());
	const firstShade = shaded.findIndex(Boolean);
	let band = '';
	if (firstShade >= 0) {
		let last = firstShade;
		while (last + 1 < n && shaded[last + 1]) last++;
		band = `<rect x="${pct((firstShade * slot) / 100)}" y="0" width="${pct(((last - firstShade + 1) * slot) / 100)}" height="${top + H}" rx="8" style="fill:var(--hl-shade)"/>`;
	}
	const grid = [0.5, 1].map((f) => `<line x1="0" x2="${plot}%" y1="${y(max * f)}" y2="${y(max * f)}" style="stroke:var(--hl-grid)" stroke-dasharray="2 4"/>
<text x="100%" y="${y(max * f) + 4}" text-anchor="end" class="hl-gridlabel">${money(max * f)}</text>`).join('');
	const cols = rows.map((r, i) => {
		const v = vals[i], t = tgts[i];
		const x = (i * slot + gap / 2) / 100, w = (slot - gap) / 100;
		const over = t !== null && v > t;
		const fill = shaded[i] ? 'var(--hl-pre)' : over ? 'var(--hl-over)' : scopeVar(scope);
		const op = truthy(r.partial) ? ' opacity="0.55"' : '';
		const h = Math.max(v > 0 ? 3 : 0, (v / max) * H);
		const tip = `${r.label}: ${money(v)}${t !== null ? `, target ${money(t)}` : ''}${shaded[i] ? ` (${shaded[i].toLowerCase()})` : ''}${truthy(r.partial) ? ' so far' : ''}`;
		const tick = t !== null ? `<line x1="${pct(x - 0.004)}" x2="${pct(x + w + 0.004)}" y1="${y(t)}" y2="${y(t)}" stroke-width="2.5" stroke-linecap="round" style="stroke:var(--hl-mark)"/>` : '';
		return `<g><title>${esc(tip)}</title><rect x="${pct(x)}" y="${top + H - h}" width="${pct(w)}" height="${h}" rx="3" style="fill:${fill}"${op}/>${tick}</g>`;
	}).join('');
	const labels = rows.map((r, i) => `<text x="${pct((i * slot + slot / 2) / 100)}" y="${top + H + 16}" text-anchor="middle" class="hl-collabel">${esc(r.label)}</text>`).join('');
	const legend = [];
	if (tgts.some((t) => t !== null)) legend.push('<span><span class="hl-key-tick" aria-hidden="true"></span>Target in force that month</span>');
	if (firstShade >= 0) legend.push(`<span><span class="hl-key-band" aria-hidden="true"></span>${esc(shaded[firstShade])}</span>`);
	if (rows.some((r) => truthy(r.partial))) legend.push(`<span><span class="hl-key-partial" style="background:${scopeVar(scope)}" aria-hidden="true"></span>So far</span>`);
	const table = `<table class="hl-sr"><caption>${esc(caption)}</caption><thead><tr><th>Month</th><th>${flags.has('count') ? 'Count' : 'Amount'}</th><th>Target</th></tr></thead><tbody>${rows.map((r, i) => `<tr><td>${esc(r.label)}${shaded[i] ? ` (${esc(shaded[i])})` : ''}</td><td>${money(vals[i])}</td><td>${tgts[i] !== null ? money(tgts[i]) : 'none'}</td></tr>`).join('')}</tbody></table>`;
	return `<figure class="hl-chart hl-card hl-columns not-content">
${eyebrow(caption)}
<svg width="100%" height="${top + H + 22}" aria-hidden="true">${band}${grid}${cols}${labels}</svg>
${table}
${legend.length ? `<div class="hl-legend">${legend.join('')}</div>` : ''}
</figure>`;
}

// ---------------------------------------------------------------- donut
// label, value, color (optional: groceries, dining, gas, pets, home, subs, other, or a scope name;
// a scope named more than once is drawn in shades of that scope)
function donut(rows, caption) {
	const items = rows.map((r) => ({ label: r.label, value: Math.max(0, num(r.value) ?? 0), color: String(r.color || '').trim().toLowerCase() }))
		.filter((x) => x.value > 0);
	const total = items.reduce((a, x) => a + x.value, 0);
	const shadeIx = {};
	items.forEach((x, i) => {
		if (SCOPES.includes(x.color)) {
			shadeIx[x.color] = (shadeIx[x.color] ?? 0) + 1;
			x.css = `var(--hl-s${slot(x.color)}-${Math.min(4, shadeIx[x.color])})`;
		} else {
			const cat = x.color || categoryOf(x.label) || 'other';
			x.css = `var(--hl-cat-${cat})`;
		}
	});
	const R = 46, C = 2 * Math.PI * R;
	let at = 0;
	const arcs = items.map((x) => {
		const len = (x.value / total) * C;
		const gapLen = items.length > 1 ? Math.min(1.5, len / 3) : 0;
		const s = `<circle cx="60" cy="60" r="${R}" fill="none" stroke-width="16" style="stroke:${x.css}" stroke-dasharray="${Math.max(0, len - gapLen).toFixed(2)} ${C.toFixed(2)}" stroke-dashoffset="${(-at).toFixed(2)}" transform="rotate(-90 60 60)"/>`;
		at += len;
		return s;
	}).join('');
	const label = items.map((x) => `${x.label} ${money(x.value)}`).join(', ');
	const legend = items.map((x) => `<li><span class="hl-swatch" style="background:${x.css}" aria-hidden="true"></span><span class="hl-label">${esc(x.label)}</span><span class="hl-num">${money(x.value)}</span><span class="hl-pct">${Math.round((x.value / total) * 100)}%</span></li>`).join('');
	return `<figure class="hl-chart hl-card hl-donut not-content">
${eyebrow(caption)}
<div class="hl-donut-body">
<svg viewBox="0 0 120 120" width="132" height="132" role="img" aria-label="${esc(`${caption ? caption + ': ' : ''}${label}; total ${money(total)}`)}">
<circle cx="60" cy="60" r="${R}" fill="none" stroke-width="16" style="stroke:var(--hl-track)"/>${arcs}
<text x="60" y="62" text-anchor="middle" class="hl-donut-total">${money(total)}</text>
<text x="60" y="77" text-anchor="middle" class="hl-donut-sub">total</text>
</svg>
<ul class="hl-donut-legend">${legend}</ul>
</div>
</figure>`;
}

// ---------------------------------------------------------------- tiles
// label (eyebrow; a first word that names a scope adds the scope dot), value (shown as written),
// note (optional), state (optional: over, muted, wide)
function tiles(rows, caption) {
	const t = rows.map((r) => {
		const state = String(r.state || '').toLowerCase();
		const cls = [state.includes('wide') ? 'hl-wide' : '', String(r.value || '').length > 14 ? 'hl-long' : '', state.includes('over') ? 'hl-over' : '', state.includes('muted') ? 'hl-muted' : ''].filter(Boolean).join(' ');
		return `<div class="hl-tile hl-card ${cls}">${eyebrow(r.label)}<div class="hl-tile-value hl-num">${esc(r.value)}</div>${r.note ? `<div class="hl-tile-note">${esc(r.note)}</div>` : ''}</div>`;
	});
	return `<figure class="hl-chart hl-tiles not-content">${caption ? eyebrow(caption) : ''}<div class="hl-tile-grid">${t.join('')}</div></figure>`;
}

// ---------------------------------------------------------------- timeline
// date (YYYY-MM-DD), label, note (optional), state (optional: done), when (optional: shown instead of the date, "~Jan 5")
// Sorted by date. The build draws it against the build date, in the site's time zone (WIKI_TODAY=YYYY-MM-DD overrides it
// for testing), and public/wiki.js redraws it against the viewer's date on load, so it never goes stale between
// builds. Keep the two in step: each item carries data-date for that script. The first item from today on that isn't done is
// marked next; an earlier one that isn't done is overdue (orange, since orange means over). Done items before today,
// except the last two, fold into "N earlier".
const MONTH = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const buildToday = () =>
	process.env.WIKI_TODAY || new Intl.DateTimeFormat('en-CA', { timeZone: config.timeZone }).format(new Date());
const dayNum = (iso) => Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10)) / 864e5;
const shortDate = (iso) => `${MONTH[+iso.slice(5, 7) - 1]} ${+iso.slice(8, 10)}`;

function timeline(rows, caption) {
	const today = buildToday();
	const items = rows
		.map((r) => ({ ...r, date: String(r.date || '').trim() }))
		.filter((r) => /^\d{4}-\d{2}-\d{2}$/.test(r.date))
		.sort((a, b) => a.date.localeCompare(b.date));
	let nextFound = false;
	for (const it of items) {
		const done = /^done$/i.test(String(it.state || '').trim());
		if (done) it.kind = 'done';
		else if (it.date < today) it.kind = 'overdue';
		else if (!nextFound) { it.kind = 'next'; nextFound = true; }
		else it.kind = 'upcoming';
		const away = dayNum(it.date) - dayNum(today);
		it.away = done ? '' : away < 0 ? 'overdue' : away === 0 ? 'today' : away === 1 ? 'tomorrow' : away <= 45 ? `in ${away} days` : '';
	}
	const year = today.slice(0, 4);
	const li = (it) => `<li class="hl-tl-item is-${it.kind}" data-date="${it.date}">
<span class="hl-tl-date">${esc(it.when || shortDate(it.date))}</span><span class="hl-tl-dot" aria-hidden="true"></span>
<div class="hl-tl-body"><div class="hl-tl-label">${esc(it.label)}${it.away ? ` <span class="hl-tl-away">${esc(it.away)}</span>` : ''}</div>${it.note ? `<div class="hl-tl-note">${esc(it.note)}</div>` : ''}</div>
</li>`;
	const past = items.filter((it) => it.date < today && it.kind === 'done');
	const folded = past.slice(0, Math.max(0, past.length - 2));
	const shown = items.filter((it) => !folded.includes(it));
	let html = '', todayDone = false, lastYear = year;
	for (const it of shown) {
		if (!todayDone && it.date > today) { html += `<li class="hl-tl-mark hl-tl-today"><span>Today · ${shortDate(today)}</span></li>`; todayDone = true; }
		const y = it.date.slice(0, 4);
		if (y !== lastYear) { html += `<li class="hl-tl-mark hl-tl-year"><span>${y}</span></li>`; lastYear = y; }
		html += li(it);
	}
	if (!todayDone) html += `<li class="hl-tl-mark hl-tl-today"><span>Today · ${shortDate(today)}</span></li>`;
	const earlier = folded.length
		? `<details class="hl-tl-earlier"><summary>${folded.length} earlier</summary><ol class="hl-tl">${folded.map(li).join('')}</ol></details>`
		: '';
	return `<figure class="hl-chart hl-card hl-timeline not-content">
${eyebrow(caption)}
${earlier}<ol class="hl-tl">${html}</ol>
</figure>`;
}

// ---------------------------------------------------------------- pairs
// label, then two value columns whose header names are the legend ("Ours a month", "Similar households");
// optional note. The first bar takes the caption's scope color, the second is muted. A "count" flag drops the $.
function pairs(rows, caption, flags = new Set(), names = ['Ours', 'Compared with']) {
	const fmt = flags.has('count') ? count : money;
	const scope = scopeOf(caption);
	const items = rows.map((r) => ({ label: r.label, a: Math.max(0, num(r.value) ?? 0), b: num(r.compare), note: r.note || '' }));
	const max = Math.max(1, ...items.map((x) => Math.max(x.a, x.b ?? 0)));
	const bar = (v, css) => `<rect x="0" y="0" width="${pct(v / max)}" height="7" rx="3.5" style="fill:${css}"/>`;
	const li = items.map((x) => `<li><div class="hl-row"><span class="hl-label">${esc(x.label)}</span><span class="hl-num">${fmt(x.a)}${x.b !== null ? ` <span class="hl-of">/ ${fmt(x.b)}</span>` : ''}</span></div>
<svg class="hl-bar" width="100%" height="7" aria-hidden="true"><rect x="0" y="0" width="100%" height="7" rx="3.5" style="fill:var(--hl-track)"/>${bar(x.a, scopeVar(scope))}</svg>
${x.b !== null ? `<svg class="hl-bar hl-pair2" width="100%" height="7" aria-hidden="true"><rect x="0" y="0" width="100%" height="7" rx="3.5" style="fill:var(--hl-track)"/>${bar(x.b, 'var(--hl-pre)')}</svg>` : ''}
${x.note ? `<div class="hl-note">${esc(x.note)}</div>` : ''}</li>`).join('');
	const table = `<table class="hl-sr"><caption>${esc(caption)}</caption><thead><tr><th></th><th>${esc(names[0])}</th><th>${esc(names[1])}</th></tr></thead><tbody>${items.map((x) => `<tr><td>${esc(x.label)}</td><td>${fmt(x.a)}</td><td>${x.b !== null ? fmt(x.b) : 'none'}</td></tr>`).join('')}</tbody></table>`;
	const legend = `<div class="hl-legend"><span><span class="hl-swatch" style="background:${scopeVar(scope)}" aria-hidden="true"></span>${esc(names[0])}</span><span><span class="hl-swatch" style="background:var(--hl-pre)" aria-hidden="true"></span>${esc(names[1])}</span></div>`;
	return `<figure class="hl-chart hl-card hl-bars hl-pairs not-content">
${eyebrow(caption)}
<ul>${li}</ul>
${table}
${legend}
</figure>`;
}

// rows: CSV rows as arrays, the header first. title: the embed's title ("bars large").
export function renderChart(rows, caption, title) {
	const [kind, ...rest] = String(title).trim().toLowerCase().split(/\s+/);
	const [head = [], ...body] = rows;
	let keys = head.map((h) => h.trim().toLowerCase());
	const names = head.slice(1, 3).map((h) => h.trim());
	if (kind === 'pairs') keys = keys.map((k, i) => (i === 1 ? 'value' : i === 2 ? 'compare' : k));
	const objs = body.map((r) => Object.fromEntries(keys.map((k, i) => [k, (r[i] ?? '').trim()])));
	const flags = new Set(rest);
	if (kind === 'bars') return bars(objs, caption, flags);
	if (kind === 'columns') return columns(objs, caption, flags);
	if (kind === 'donut') return donut(objs, caption, flags);
	if (kind === 'tiles') return tiles(objs, caption, flags);
	if (kind === 'timeline') return timeline(objs, caption, flags);
	if (kind === 'pairs') return pairs(objs, caption, flags, names);
	return null;
}
