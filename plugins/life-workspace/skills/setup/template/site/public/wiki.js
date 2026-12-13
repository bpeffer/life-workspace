// The site's time zone (site.config.mjs `timeZone`, written into a meta tag by astro.config.mjs).
const WIKI_TZ = document.querySelector('meta[name="wiki-time-zone"]')?.content || undefined;

// Click a column header in an embedded CSV table to sort it.
document.addEventListener('click', (e) => {
	const th = e.target.closest('table[data-sortable] th');
	if (!th) return;
	const table = th.closest('table');
	const col = [...th.parentNode.children].indexOf(th);
	const dir = th.getAttribute('aria-sort') === 'ascending' ? 'descending' : 'ascending';
	table.querySelectorAll('th').forEach((h) => h.removeAttribute('aria-sort'));
	th.setAttribute('aria-sort', dir);
	const num = (s) => parseFloat(s.replace(/[$,%()+\s]/g, ''));
	const rows = [...table.tBodies[0].rows];
	rows.sort((a, b) => {
		const x = a.cells[col]?.textContent.trim() ?? '';
		const y = b.cells[col]?.textContent.trim() ?? '';
		const nx = num(x), ny = num(y);
		const cmp = !isNaN(nx) && !isNaN(ny) ? nx - ny : x.localeCompare(y, undefined, { numeric: true });
		return dir === 'ascending' ? cmp : -cmp;
	});
	rows.forEach((r) => table.tBodies[0].appendChild(r));
});

// On phones, tables with three or more columns and long text stack into one card per row (styles in wiki.css,
// .wiki-stack). Each cell gets its column name as a label. A three-column table with only one wordy column
// (a list of names, a description, a checkmark) still fits a phone, so it stays a table.
document.querySelectorAll('.sl-markdown-content table').forEach((table) => {
	const heads = [...table.querySelectorAll('thead th')].map((th) => th.textContent.trim());
	if (heads.length < 3) return;
	const widest = heads.map((_, i) => Math.max(0, ...[...table.querySelectorAll(`tbody td:nth-child(${i + 1})`)].map((td) => td.textContent.trim().length)));
	if (!widest.some((w) => w > 60)) return;
	if (heads.length === 3 && widest.filter((w) => w > 45).length < 2) return;
	table.classList.add('wiki-stack');
	table.querySelectorAll('tbody tr').forEach((tr) => [...tr.children].forEach((td, i) => { if (heads[i]) td.dataset.label = heads[i]; }));
});

// Tasks: an open task whose "Due …" date has passed shows the date in orange.
(() => {
	const today = new Date(new Date().toLocaleDateString('en-US', { timeZone: WIKI_TZ }));
	document.querySelectorAll('.sl-markdown-content li > strong:first-of-type').forEach((el) => {
		const m = el.textContent.match(/^Due (\w{3} \d{1,2}, \d{4})$/);
		if (!m) return;
		const box = el.parentElement.querySelector(':scope > input[type="checkbox"]');
		if (box && box.checked) return;
		if (new Date(m[1]) < today) el.classList.add('wiki-overdue');
	});
})();

// Timelines (wiki-charts.mjs "timeline"): the build draws them against the build date; redraw against today, in the
// site's time zone, so the Today line, the next step, the countdowns and overdue items stay right between builds. Mirrors
// timeline() in wiki-charts.mjs. The "N earlier" fold stays as built.
(() => {
	const today = new Intl.DateTimeFormat('en-CA', { timeZone: WIKI_TZ }).format(new Date());
	const MONTH = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
	const dayNum = (iso) => Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10)) / 864e5;
	const mark = (cls, text) => {
		const li = document.createElement('li');
		li.className = `hl-tl-mark ${cls}`;
		li.innerHTML = '<span></span>';
		li.firstChild.textContent = text;
		return li;
	};
	document.querySelectorAll('.hl-timeline').forEach((fig) => {
		const items = [...fig.querySelectorAll('.hl-tl-item[data-date]')];
		if (!items.length) return;
		let nextFound = false;
		for (const el of items) {
			const date = el.dataset.date;
			const done = el.classList.contains('is-done');
			let kind = 'done';
			if (!done) kind = date < today ? 'overdue' : nextFound ? 'upcoming' : ((nextFound = true), 'next');
			el.classList.remove('is-overdue', 'is-next', 'is-upcoming');
			el.classList.add(`is-${kind}`);
			const away = dayNum(date) - dayNum(today);
			const text = done ? '' : away < 0 ? 'overdue' : away === 0 ? 'today' : away === 1 ? 'tomorrow' : away <= 45 ? `in ${away} days` : '';
			const label = el.querySelector('.hl-tl-label');
			let tag = label && label.querySelector('.hl-tl-away');
			if (!text) { if (tag) tag.remove(); continue; }
			if (!tag && label) { tag = document.createElement('span'); tag.className = 'hl-tl-away'; label.append(' ', tag); }
			if (tag) tag.textContent = text;
		}
		// Re-place the Today and year marks in the main list.
		const list = fig.querySelector(':scope > ol.hl-tl');
		if (!list) return;
		list.querySelectorAll(':scope > .hl-tl-mark').forEach((m) => m.remove());
		const todayText = `Today · ${MONTH[+today.slice(5, 7) - 1]} ${+today.slice(8, 10)}`;
		let placed = false, lastYear = today.slice(0, 4);
		for (const el of [...list.querySelectorAll(':scope > .hl-tl-item')]) {
			const date = el.dataset.date || '';
			if (!placed && date > today) { el.before(mark('hl-tl-today', todayText)); placed = true; }
			const y = date.slice(0, 4);
			if (y && y !== lastYear) { el.before(mark('hl-tl-year', y)); lastYear = y; }
		}
		if (!placed) list.append(mark('hl-tl-today', todayText));
	});
})();

// Diagrams (```mermaid blocks, drawn by remark-wiki-embeds.mjs as .wiki-mermaid-draw with the source in data-mermaid).
// Mermaid is large, so it's loaded only on pages that have a diagram, from public/vendor/ (scripts/copy-vendor.mjs).
// Colors come from the site's own chart variables (wiki.css), so diagrams match the charts and redraw when the reader
// switches between light and dark.
(() => {
	const boxes = [...document.querySelectorAll('.wiki-mermaid-draw[data-mermaid]')];
	if (!boxes.length) return;
	const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
	const vars = () => {
		const text = css('--hl-text'), card = css('--hl-card'), line = css('--hl-muted'), track = css('--hl-track');
		const bg = css('--sl-color-bg') || card;
		const v = {
			darkMode: document.documentElement.dataset.theme !== 'light',
			background: bg, fontFamily: getComputedStyle(document.body).fontFamily, fontSize: '15px',
			primaryColor: card, primaryTextColor: text, primaryBorderColor: line, lineColor: line, textColor: text,
			secondaryColor: track, secondaryTextColor: text, secondaryBorderColor: line,
			tertiaryColor: bg, tertiaryTextColor: text, tertiaryBorderColor: track,
			mainBkg: card, nodeBorder: line, clusterBkg: bg, clusterBorder: track, titleColor: text,
			edgeLabelBackground: bg, noteBkgColor: track, noteTextColor: text, noteBorderColor: line,
			actorBkg: card, actorBorder: line, actorTextColor: text, signalColor: text, signalTextColor: text, labelTextColor: text,
			sectionBkgColor: card, altSectionBkgColor: bg, taskBkgColor: css('--hl-pre'), taskTextColor: text, taskTextDarkColor: text,
			activeTaskBkgColor: css('--hl-ink'), activeTaskBorderColor: css('--hl-ink'), doneTaskBkgColor: track, doneTaskBorderColor: line, critBkgColor: css('--hl-over'), critBorderColor: css('--hl-over'), todayLineColor: css('--hl-mark'), taskBorderColor: line,
			gridColor: track, pieStrokeColor: bg, pieOuterStrokeColor: bg, pieTitleTextColor: text, pieSectionTextColor: bg, pieLegendTextColor: text,
			quadrant1Fill: card, quadrant2Fill: bg, quadrant3Fill: card, quadrant4Fill: bg, quadrantPointFill: text,
		};
		// Mind maps, timelines and journeys color their branches from cScale, and pies from pie1…: keep them ink and gray,
		// since blue, teal and purple belong to the chart scopes and orange means over.
		for (let i = 0; i < 12; i++) {
			v[`cScale${i}`] = i % 2 ? css('--hl-pre2') : css('--hl-pre');
			v[`cScaleLabel${i}`] = i % 2 ? css('--hl-card') : text;
			v[`cScalePeer${i}`] = line;
			v[`pie${i + 1}`] = [css('--hl-ink'), css('--hl-pre'), css('--hl-pre2'), track][i % 4];
		}
		return v;
	};
	let lib;
	const load = () => lib || (lib = new Promise((ok, fail) => {
		const s = document.createElement('script');
		s.src = '/vendor/mermaid.min.js';
		s.onload = () => ok(window.mermaid);
		s.onerror = fail;
		document.head.append(s);
	}));
	let n = 0;
	const draw = async () => {
		let mermaid;
		try { mermaid = await load(); } catch { boxes.forEach((b) => b.classList.add('is-failed')); return; }
		mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: 'base', themeVariables: vars(), flowchart: { curve: 'basis', htmlLabels: true }, mindmap: { padding: 12 } });
		for (const box of boxes) {
			try {
				const { svg } = await mermaid.render(`wiki-mermaid-${++n}`, box.dataset.mermaid);
				box.innerHTML = svg;
				box.classList.add('is-ready');
			} catch (e) {
				box.classList.add('is-failed');
				box.title = String(e?.message || e);
			}
		}
	};
	draw();
	new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();
