// Date labels for time-bound pages (trips, events, projects, snapshots).
// Front matter: `date` (start: YYYY, YYYY-MM or YYYY-MM-DD) and optional `endDate`.
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function normalizeDate(v) {
	if (v === undefined || v === null || v === '') return undefined;
	if (v instanceof Date) return v.toISOString().slice(0, 10);
	const s = String(v).trim().replace(/^["']|["']$/g, '');
	return /^\d{4}(-\d{2}(-\d{2})?)?$/.test(s) ? s : undefined;
}

const parts = (s) => {
	const [y, m, d] = s.split('-').map(Number);
	return { y, m, d };
};

export function formatWhen(start, end) {
	const a = normalizeDate(start);
	if (!a) return undefined;
	const b = normalizeDate(end);
	const A = parts(a);
	const one = ({ y, m, d }, withYear = true) =>
		[m ? MONTHS[m - 1] : '', d ? String(d) : ''].filter(Boolean).join(' ') + (withYear ? (m ? (d ? ', ' : ' ') : '') + y : '');
	if (!b || b === a) return one(A);
	const B = parts(b);
	if (A.y === B.y && A.m && B.m) {
		if (A.m === B.m && A.d && B.d) return `${MONTHS[A.m - 1]} ${A.d}–${B.d}, ${A.y}`;
		if (A.d && B.d) return `${MONTHS[A.m - 1]} ${A.d} – ${MONTHS[B.m - 1]} ${B.d}, ${A.y}`;
		return `${MONTHS[A.m - 1]}–${MONTHS[B.m - 1]} ${A.y}`;
	}
	return `${one(A)} – ${one(B)}`;
}

// Short label for the sidebar badge: "Jun 2026", "2026", or "Oct 2026–Jan 2027".
export function shortWhen(start, end) {
	const a = normalizeDate(start);
	if (!a) return undefined;
	const b = normalizeDate(end);
	const s = ({ y, m }) => (m ? `${MONTHS[m - 1]} ${y}` : `${y}`);
	const A = parts(a);
	if (!b) return s(A);
	const B = parts(b);
	if (A.y === B.y && A.m === B.m) return s(A);
	if (A.y === B.y && A.m && B.m) return `${MONTHS[A.m - 1]}–${MONTHS[B.m - 1]} ${A.y}`;
	return `${s(A)}–${s(B)}`;
}
