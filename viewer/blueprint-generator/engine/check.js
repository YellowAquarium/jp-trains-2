// Looks over the finished drawing of a car, the way one would with a magnifying glass. finish() puts right what can be put right, check() lists what still looks wrong:
//   gap      a line, or the outline, is open: two ends face each other with nothing between them
//   short    a line stops just before another one
//   over     a line goes on a little past another one
//   loose    a short bit that belongs to nothing
//   letters  lettering so small that it falls to pieces
// Everything is in metres on the car. What is smaller than a tenth of a millimetre on paper doesn't count.

const LEAST = 0.01, AHEAD = 0.035, WIDEST = 0.12, CELL = 0.03;
const len = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]), way = (a, b) => { const l = len(a, b) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
const at = (c, t) => { const u = 1 - t; return [0, 1].map((k) => u * u * u * c[0][k] + 3 * u * u * t * c[1][k] + 3 * u * t * t * c[2][k] + t * t * t * c[3][k]); };
const flat = (C) => { const P = [C[0][0]]; for (const c of C) { const straight = Math.abs((c[1][0] - c[0][0]) * (c[3][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[3][0] - c[0][0])) < 1e-7 && Math.abs((c[2][0] - c[0][0]) * (c[3][1] - c[0][1]) - (c[2][1] - c[0][1]) * (c[3][0] - c[0][0])) < 1e-7, m = straight ? 1 : Math.min(40, Math.max(2, Math.ceil(len(c[0], c[3]) / 0.008))); for (let k = 1; k <= m; k++) P.push(at(c, k / m)); } return P; };
const box = (P) => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (const [x, y] of P) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } return [a, b, c, d]; };

/** The faults of one view, { lines, solid }: [{ kind, p, size, ... }], with the ends of the lines that they are about. */
function faults({ lines, solid }) {
  const L = lines.map(([w, C]) => { const P = flat(C); let l = 0; for (let i = 1; i < P.length; i++) l += len(P[i - 1], P[i]); return { w, P, l, closed: len(P[0], P.at(-1)) < 0.004 }; }), grid = new Map(), out = [], key = (x, y) => Math.floor(x / CELL) * 1e5 + Math.floor(y / CELL);
  const enter = (x, y, s) => { const k = key(x, y); if (!grid.has(k)) grid.set(k, new Set()); grid.get(k).add(s); };
  const add = (i, P) => { for (let j = 1; j < P.length; j++) { const a = P[j - 1], b = P[j], s = { i, j, a, b }, m = Math.ceil(len(a, b) / CELL * 2); for (let k = 0; k <= m; k++) enter(a[0] + (b[0] - a[0]) * (m ? k / m : 0), a[1] + (b[1] - a[1]) * (m ? k / m : 0), s); } };
  L.forEach((l, i) => add(i, l.P)); solid.forEach((s, k) => add(-1 - k, flat(s[0])));
  const around = (p, r) => { const S = new Set(), n = Math.ceil(r / CELL); for (let a = -n; a <= n; a++) for (let b = -n; b <= n; b++) for (const s of grid.get(key(p[0] + a * CELL, p[1] + b * CELL)) ?? []) S.add(s); return S; };
  const off = (p, { a, b }) => { const x = b[0] - a[0], y = b[1] - a[1], q = x * x + y * y, t = q ? Math.min(1, Math.max(0, ((p[0] - a[0]) * x + (p[1] - a[1]) * y) / q)) : 0; return Math.hypot(a[0] + x * t - p[0], a[1] + y * t - p[1]); };
  const cross = (p, u, { a, b }) => { const x = b[0] - a[0], y = b[1] - a[1], d = u[0] * y - u[1] * x; if (Math.abs(d) < 0.3 * Math.hypot(x, y)) return null; const t = ((a[0] - p[0]) * y - (a[1] - p[1]) * x) / d, f = ((a[0] - p[0]) * u[1] - (a[1] - p[1]) * u[0]) / d; return f > -0.02 && f < 1.02 ? t : null; };
  const nearest = (p, i, e) => { let best = 1; for (const s of around(p, CELL)) { if (s.i === i && (e ? L[i].P.length - 1 - s.j < 6 : s.j < 7)) continue; best = Math.min(best, off(p, s)); } return best; };

  /** Whether a line is one of a row of its like, such as the slats of a grille. */
  const inRow = (q) => { const a = q.P[0], u = way(a, q.P.at(-1)); return L.filter((l) => { if (l === q || l.closed || Math.abs(l.l - q.l) > 0.35 * q.l || len(l.P[0], a) > 0.3) return false; const v = way(l.P[0], l.P.at(-1)); return Math.abs(v[0] * u[0] + v[1] * u[1]) > 0.97 && Math.abs((l.P[0][0] - a[0]) * u[1] - (l.P[0][1] - a[1]) * u[0]) > 0.01; }).length > 1; };
  const ends = []; L.forEach((l, i) => {
    if (l.closed) return; if (l.w === 3) { out.push({ kind: 'gap', p: l.P[0], size: len(l.P[0], l.P.at(-1)) }); return; }
    for (const e of [0, 1]) { const P = e ? l.P : l.P.slice().reverse(), p = P.at(-1); let k = P.length - 2; while (k > 0 && len(P[k], p) < 0.02) k--; ends.push({ i, e, p, d: way(P[k], p), P, free: nearest(p, i, e) > 0.006 + l.w * 0.003 }); }
  });
  const open = ends.filter((e) => e.free && L[e.i].w !== 0.25), taken = new Set();
  // two ends that face each other
  const pairs = []; open.sort((a, b) => a.p[0] - b.p[0]); open.forEach((a, k) => { for (let j = k + 1; j < open.length && open[j].p[0] - a.p[0] < WIDEST; j++) { const b = open[j], l = len(a.p, b.p); if (l > WIDEST || l < LEAST || (a.i === b.i && L[a.i].l < 3 * l) || L[a.i].l < l || L[b.i].l < l) continue; const u = way(a.p, b.p), on = a.d[0] * u[0] + a.d[1] * u[1], no = -b.d[0] * u[0] - b.d[1] * u[1], turn = a.d[0] * b.d[0] + a.d[1] * b.d[1]; if (on < 0.5 || no < 0.5 || turn > 0.3) continue; const mid = [(a.p[0] + b.p[0]) / 2, (a.p[1] + b.p[1]) / 2]; if ([...around(mid, l)].some((s) => s.i !== a.i && s.i !== b.i && cross(a.p, u, s) > 0 && cross(a.p, u, s) < l)) continue; pairs.push([l, a, b, mid]); } });
  for (const [l, a, b, mid] of pairs.sort((u, v) => u[0] - v[0])) if (!taken.has(a) && !taken.has(b)) { taken.add(a).add(b); out.push({ kind: 'gap', p: mid, size: l, a, b }); }
  // the two ends of a line whose middle is missing
  const stubs = open.filter((e) => !taken.has(e) && L[e.i].l > 0.03 && L[e.i].l < 0.25); stubs.forEach((a, k) => { for (const b of stubs.slice(k + 1)) { const l = len(a.p, b.p), u = way(a.p, b.p); if (a.i === b.i || l < WIDEST || l > 0.6 || a.d[0] * u[0] + a.d[1] * u[1] < 0.999 || b.d[0] * u[0] + b.d[1] * u[1] > -0.999 || L[a.i].w !== L[b.i].w) continue; if (stubs.some((c) => c !== a && c !== b && len(c.p, a.p) < 0.08)) continue; out.push({ kind: 'gap', p: [(a.p[0] + b.p[0]) / 2, (a.p[1] + b.p[1]) / 2], size: l }); } });
  // ends just short of a line, or just past one
  for (const e of ends) {
    if (taken.has(e) || !e.free || L[e.i].l < 0.06) continue; let t = AHEAD; for (const s of around(e.p, AHEAD)) { if (s.i === e.i || s.i < 0) continue; const d = cross(e.p, e.d, s); if (d !== null && d > 0 && d < t) t = d; }
    if (t < AHEAD && t > LEAST && !(L[e.i].l < 0.8 && inRow(L[e.i]))) { out.push({ kind: 'short', p: e.p, size: t, a: e }); taken.add(e); continue; }
    let past = AHEAD; for (const s of around(e.p, AHEAD)) { if (s.i === e.i || s.i < 0 || L[s.i].closed && L[s.i].w < 1) continue; const d = cross(e.p, e.d, s); if (d !== null && d < 0 && -d < past) past = -d; }
    if (past < 0.025 && past > LEAST) { out.push({ kind: 'over', p: e.p, size: past, a: e }); taken.add(e); }
  }
  // bits on their own, cut from longer lines (one that is drawn whole, or a row of them such as the slats of a grille, is meant to be there)
  const bits = L.map((l, i) => ({ l, i, a: l.P[0], b: l.P.at(-1) })).filter(({ l, i }) => (lines[i][3] ?? 0) < 0.9 && !l.closed && l.w >= 0.5 && l.w < 3 && l.l < 0.25).filter(({ i }) => ends.filter((e) => e.i === i).every((e) => e.free));
  for (const q of bits) if (!inRow(q.l)) out.push({ kind: 'loose', p: [(q.a[0] + q.b[0]) / 2, (q.a[1] + q.b[1]) / 2], size: q.l.l, i: q.i });
  // lettering in pieces: many specks close together
  const specks = solid.map((s) => box(flat(s[0]))).filter(([a, b, c, d]) => Math.max(c - a, d - b) < 0.05 && Math.min(c - a, d - b) < 0.02).map(([a, b, c, d]) => [(a + c) / 2, (b + d) / 2]), seen = new Set();
  specks.forEach((p, k) => { if (seen.has(k)) return; const mine = [k]; seen.add(k); for (const a of mine) specks.forEach((q, j) => { if (!seen.has(j) && len(specks[a], q) < 0.07) { seen.add(j); mine.push(j); } }); if (mine.length > 3) { const b = box(mine.map((j) => specks[j])); out.push({ kind: 'letters', p: [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2], size: b[2] - b[0] }); } });
  return out;
}
/** Puts right what can be put right in a view: small gaps are closed, lines that stop short or go too far end where they should, and tiny odd bits go. */
export function finish(view) {
  for (let turn = 0; turn < 3; turn++) {
    const F = faults(view).filter((f) => (f.kind === 'loose' ? f.size < 0.07 : f.a)), gone = new Set(), { lines } = view; if (!F.length) break;
    const put = ({ i, e }, c) => { lines[i] = [lines[i][0], e ? [...lines[i][1], c] : [c.slice().reverse(), ...lines[i][1]], ...lines[i].slice(2)]; }, straight = (p, q) => [p, [(2 * p[0] + q[0]) / 3, (2 * p[1] + q[1]) / 3], [(p[0] + 2 * q[0]) / 3, (p[1] + 2 * q[1]) / 3], q];
    for (const { kind, size, a, b, i } of F) {
      if (kind === 'loose') gone.add(i);
      else if (kind === 'short') put(a, straight(a.p, [a.p[0] + a.d[0] * size, a.p[1] + a.d[1] * size]));
      else if (kind === 'gap') { const k = size * 0.38; put(a, [a.p, [a.p[0] + a.d[0] * k, a.p[1] + a.d[1] * k], [b.p[0] + b.d[0] * k, b.p[1] + b.d[1] * k], b.p]); }
      else { const C = lines[a.i][1].slice(); if (!a.e) { C.reverse(); C.forEach((c, k) => { C[k] = c.slice().reverse(); }); } let left = size; while (C.length) { const c = C.at(-1), l = len(c[0], c[3]); if (l > left + 1e-4) { const t = 1 - left / l, m = (p, q) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t], x = m(c[0], c[1]), y = m(c[1], c[2]), z = m(c[2], c[3]), u = m(x, y), v = m(y, z); C[C.length - 1] = [c[0], x, u, m(u, v)]; break; } left -= l; C.pop(); } if (C.length) lines[a.i] = [lines[a.i][0], a.e ? C : C.reverse().map((c) => c.slice().reverse()), ...lines[a.i].slice(2)]; else gone.add(a.i); }
    }
    view.lines = lines.filter((_, k) => !gone.has(k));
  }
  return view;
}
/** What looks wrong in a car's views: [{ view, kind, x, y, size }], the worst of each place only. */
export const check = (views) => Object.entries(views).flatMap(([view, v]) => { const kept = []; for (const f of faults(v).sort((a, b) => b.size - a.size)) if (!kept.some((g) => g.kind === f.kind && len(g.p, f.p) < 0.12)) kept.push(f); return kept.map(({ kind, p, size }) => ({ view, kind, x: p[0], y: p[1], size })); });
