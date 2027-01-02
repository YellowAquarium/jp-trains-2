// The shape of a nose, as contour lines: the outer skin cut at even steps, the way the hull of a ship is drawn.
// Only the outside counts. Each cut is drawn as the line that one meets first from the front, the sides and above, so nothing inside the car gets in.
import { trace, thin } from './curves.js';
import { soften, fill } from './trace.js';
import { VIEWS } from './draw.js';

const NOT = /^(wheel|bogie|aerial|antenna|coupler|hollow|steel|equip|tank|under|dark|horn|rail|bar$|panto|mast|post|carrier|roll|sticker|flap|step|bellows|rubber|ceiling|lining|seat|floor|doorfl|lightstrip|desk|toilet|wc|cabl?in|cabint|gasket|wiper|gutter)/;
const CELL = 0.006, CLOSE = 0.06, HOLE = 1.6, NONE = -900; // metres: how fine, how narrow a seam is passed over, and how long a hole, such as a window without a pane

/** The triangles of the skin up to `end` metres from the front. */
function skin(car, end) {
  const ok = car.materials.map((m) => !NOT.test(m.name)), out = []; for (let t = 0; t < car.count; t++) if (ok[car.M[t]]) { const P = car.P.subarray(t * 9, t * 9 + 9); if (Math.min(P[0], P[3], P[6]) < end) out.push(P); } return out;
}
/** Where the plane k = v cuts the skin: short straight pieces, each [a, b, a', b'] in the two other directions, i and j. */
function slice(T, k, v, i, j) {
  const out = []; v += 1.7e-5; // never through a corner
  for (const P of T) {
    const d = [P[k] - v, P[k + 3] - v, P[k + 6] - v]; if ((d[0] > 0 && d[1] > 0 && d[2] > 0) || (d[0] < 0 && d[1] < 0 && d[2] < 0)) continue; const q = [];
    for (let a = 0; a < 3; a++) { const b = (a + 1) % 3; if (d[a] > 0 !== d[b] > 0) { const t = d[a] / (d[a] - d[b]); q.push(P[a * 3 + i] + (P[b * 3 + i] - P[a * 3 + i]) * t, P[a * 3 + j] + (P[b * 3 + j] - P[a * 3 + j]) * t); } } if (q.length === 4) out.push(q);
  } return out;
}
/** The edges of all triangles, laid flat: for the outline. */
const shadow = (T, i, j) => T.flatMap((P) => [[P[i], P[j], P[3 + i], P[3 + j]], [P[3 + i], P[3 + j], P[6 + i], P[6 + j]], [P[6 + i], P[6 + j], P[i], P[j]]]);
/** The furthest that the pieces reach in the direction `s` of axis 1 - a, over each cell along axis a. */
function reach(S, a, from, n, s, floor = null, close = CLOSE) {
  const R = new Float32Array(n).fill(-1e3), hole = new Uint8Array(n); for (const q of S) {
    if (floor !== null && Math.min(q[2 - a - 1], q[4 - a - 1]) > floor) continue;
    let u = (q[a] - from) / CELL, w = (q[a + 2] - from) / CELL, p = q[1 - a] * s, r = q[3 - a] * s; if (u > w) { [u, w] = [w, u]; [p, r] = [r, p]; } for (let c = Math.max(0, Math.ceil(u)); c <= Math.min(n - 1, w); c++) { const h = p + (r - p) * (w - u < 1e-9 ? 0 : (c - u) / (w - u)); if (h > R[c]) R[c] = h; }
  }
  for (let c = 0, a = -1; c < n; c++) if (R[c] > NONE) { if (a >= 0 && c - a > 1 && (floor !== null || (c - a) * CELL < HOLE)) for (let i = a + 1; i < c; i++) { hole[i] = floor !== null; R[i] = R[a] + (R[c] - R[a]) * (i - a) / (c - a); } a = c; }
  const k = Math.round(close / CELL / 2), wide = (A, f) => A.map((_, c) => { let m = A[c]; for (let d = Math.max(0, c - k); d <= Math.min(n - 1, c + k); d++) m = f(m, A[d]); return m; }); const out = wide(wide(R, Math.max), Math.min); if (floor !== null) { // the underside goes straight on over whatever is open there, such as between two skirts
    const top = []; for (let c = 0; c < n; c++) if (out[c] > NONE) { while (top.length > 1) { const [a, b] = top.slice(-2); if ((out[b] - out[a]) * (c - a) <= (out[c] - out[a]) * (b - a)) top.pop(); else break; } top.push(c); }
    for (let i = 1; i < top.length; i++) for (let c = top[i - 1] + 1; c < top[i]; c++) { const v = out[top[i - 1]] + (out[top[i]] - out[top[i - 1]]) * (c - top[i - 1]) / (top[i] - top[i - 1]); if (v - out[c] > 0.05) { hole[c] = 1; out[c] = v; } }
    const least = S.reduce((m, q) => Math.min(m, q[2 - a - 1], q[4 - a - 1]), 1e3); out.forEach((v, c) => { if (v < NONE) { out[c] = -least; hole[c] = 1; } }); } out.hole = hole; return out; // slits closed
}
/** The line round what lies inside of every limit. Each limit is [axis, direction], and for the underside also the height above which a surface is no longer one. On a flat cab a fourth part changes what was found, (found, place) => better, and `room` is how far the whole body goes, [[low, low], [high, high]]. Places where the line would only run along `open`, a limit that is no surface, are left out. */
function round(S, limits, open, close, room) {
  if (!S.length) return []; let lo = [1e3, 1e3], hi = [-1e3, -1e3]; for (const q of S) for (const e of [0, 2]) for (const a of [0, 1]) { lo[a] = Math.min(lo[a], q[e + a]); hi[a] = Math.max(hi[a], q[e + a]); }
  if (room) [lo, hi] = room; const pad = room ? 6 : 3, from = lo.map((v) => v - pad * CELL), n = [0, 1].map((a) => Math.ceil((hi[a] - lo[a]) / CELL) + 2 * pad + 1), R = limits.map(([a, s, floor, better]) => { const L = reach(S, 1 - a, from[1 - a], n[1 - a], s, floor, close); if (better) { for (let c = 0; c < L.length; c++) L[c] = better(L[c], from[1 - a] + c * CELL); const first = L.findIndex((v) => v > NONE), last = L.findLastIndex((v) => v > NONE); if (first >= 0) { L.fill(L[first], 0, first); L.fill(L[last], last + 1); } L.forEach((v, c) => { if (v < NONE) L[c] = -50; }); } return [a, s, L]; }), [w, h] = n;
  const value = (c, r) => { let m = 1e3; for (const [a, s, L] of R) m = Math.min(m, L[a ? c : r] - s * (from[a] + (a ? r : c) * CELL)); for (const [a, s, v] of open) m = Math.min(m, s * v - s * (from[a] + (a ? r : c) * CELL)); return m; };
  const F = new Float32Array(w * h); for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) F[r * w + c] = value(c, r);
  const bare = (c, r) => R.some(([a, s, L]) => { const i = a ? c : r; if (L[i] < NONE || L[i - 1] < NONE || L[i + 1] < NONE) return true; const at = (a ? r : c); return !!L.hole[i] && Math.abs(from[a] + at * CELL - s * L[i]) < 2 * CELL; }); // where the skin has ended, there is no line
  const on = ([x, y]) => open.some(([a, , v]) => Math.abs((a ? y : x) * CELL + from[a] - v) < CELL * 0.8) || bare(Math.round(x), Math.round(y)), out = [];
  for (const ring of outline(F, w, h)) {
    if (ring.length < 20) continue; const s = ring.findIndex((p, i) => on(ring[(i + ring.length - 1) % ring.length]) && !on(p)), Q = s < 0 ? [...ring, ring[0]] : [...ring.slice(s), ...ring.slice(0, s)]; let now = [];
    for (const p of Q) { if (on(p)) { if (now.length > 8) out.push(now); now = []; } else now.push([from[0] + p[0] * CELL, from[1] + p[1] * CELL]); } if (now.length > 8) out.push(now);
  } return out;
}
/** The closed lines on which a field is nought, its inside above. */
function outline(F, w, h) {
  const next = new Map(), cut = (i, j) => F[i] / (F[i] - F[j]);
  const ends = { 1: [[0, 3]], 2: [[1, 0]], 3: [[1, 3]], 4: [[2, 1]], 5: [[0, 3], [2, 1]], 6: [[2, 0]], 7: [[2, 3]], 8: [[3, 2]], 9: [[0, 2]], 10: [[1, 0], [3, 2]], 11: [[1, 2]], 12: [[3, 1]], 13: [[0, 1]], 14: [[3, 0]] };
  for (let y = 0; y + 1 < h; y++) for (let x = 0; x + 1 < w; x++) { const i = y * w + x, k = (F[i] > 0) + 2 * (F[i + 1] > 0) + 4 * (F[i + w + 1] > 0) + 8 * (F[i + w] > 0); if (!k || k === 15) continue; const side = [2 * i, 2 * (i + 1) + 1, 2 * (i + w), 2 * i + 1]; for (const [a, b] of ends[k]) next.set(side[a], side[b]); }
  const out = []; while (next.size) { const [s] = next.keys(), r = []; let e = s; while (next.has(e)) { const i = e >> 1, x = i % w, y = (i - x) / w; r.push(e & 1 ? [x, y + cut(i, i + w)] : [x + cut(i, i + 1), y]); const f = next.get(e); next.delete(e); e = f; } out.push(r); } return out;
}
const fitted = (P) => trace(soften(P, 0.012, 60, 2 * CELL), CELL, 0.002), curves = (L) => L.map(fitted).filter((c) => c.length);

const SHORT = 3, SMALL = 0.45; // metres: below this length a nose is that of a flat cab, and below this size a part on it, such as a handrail, doesn't count
/** What is left of each triangle beyond a plane: where s times the direction k is at least v. */
function beyond(T, k, v, s = 1) {
  const out = []; for (const P of T) {
    const q = [0, 3, 6].map((i) => [P[i], P[i + 1], P[i + 2]]), on = q.map((p) => p[k] * s >= v), up = on.filter(Boolean).length; if (up === 3) out.push(P); if (!up || up === 3) continue; const c = [];
    for (let i = 0; i < 3; i++) { const a = q[i], n = (i + 1) % 3, b = q[n]; if (on[i]) c.push(a); if (on[i] !== on[n]) { const t = (v * s - a[k]) / (b[k] - a[k]), p = a.map((w, m) => w + (b[m] - w) * t); p[k] = v * s; c.push(p); } }
    for (let i = 2; i < c.length; i++) out.push(Float32Array.from([...c[0], ...c[i - 1], ...c[i]]));
  } return out;
}
/** The triangles without the small parts that stand by themselves. */
function plain(T) {
  const at = new Map(), up = T.map((_, i) => i), root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  T.forEach((P, i) => { for (let k = 0; k < 9; k += 3) { const key = `${Math.round(P[k] * 500)},${Math.round(P[k + 1] * 500)},${Math.round(P[k + 2] * 500)}`; if (at.has(key)) up[root(i)] = root(at.get(key)); else at.set(key, i); } });
  const box = new Map(); T.forEach((P, i) => { const r = root(i), b = box.get(r) ?? box.set(r, [1e3, 1e3, 1e3, -1e3, -1e3, -1e3]).get(r); for (let k = 0; k < 9; k++) { b[k % 3] = Math.min(b[k % 3], P[k]); b[k % 3 + 3] = Math.max(b[k % 3 + 3], P[k]); } });
  return T.filter((_, i) => { const b = box.get(root(i)); return Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) > SMALL; });
}
const section = (T, x, floor, roof = 9) => { const S = slice(T, 0, x, 2, 1).filter((q) => q[1] > floor || q[3] > floor); return S.length ? reach(S, 0, -2.1, 700, 1).reduce((s, v) => s + Math.max(0, Math.min(v, roof) - floor), 0) * CELL : 0; };

/** How long a nose is, and how its cross-section grows: by that two noses can be told apart. For a flat cab also the lower edge of the body, `floor`, and the depth over which the front turns into the sides and the roof, `face`. */
export function length(car) {
  const T = skin(car, 18), area = []; for (let x = 0.05; x < 17.5; x += 0.1) { const S = slice(T, 0, x, 2, 1).filter((q) => q[1] > 0.9 || q[3] > 0.9); if (!S.length) { area.push(0); continue; } area.push(reach(S, 0, -2.1, 700, 1)); }
  const height = area.filter(Boolean).map((t) => t[350]).sort((a, b) => a - b), roof = height[height.length >> 1]; area.forEach((t, i) => { area[i] = t ? t.reduce((s, v) => s + Math.max(0, Math.min(v, roof) - 1), 0) * CELL : 0; }); // what stands on the roof doesn't count
  // A cab that is done after 3 m is a flat one, whatever the roof does further back, such as under a pantograph
  const level = area[30] > 0 && Math.abs(area[50] / area[30] - 1) < 0.015 && Math.abs(area[40] / area[30] - 1) < 0.015, full = level ? area[40] : [...area].sort((a, b) => a - b)[Math.floor(area.length * 0.9)], at = area.findIndex((a, i) => a > 0.985 * full && area[i + 1] > 0.985 * full), long = +(Math.max(0, at) * 0.1 + 0.05).toFixed(2); if (long >= SHORT) return { long, area: area.slice(0, at + 1).map((a) => +a.toFixed(2)) };
  const side = reach(slice(T, 0, 4, 2, 1), 1, 0, 700, 1), wide = Math.max(...side), floor = side.findIndex((v) => v > 0.8 * wide) * CELL, N = plain(skin(car, 4)), whole = section(N, 3, floor, roof), small = []; let face = 0;
  for (let k = 1; k <= 250; k++) { const a = section(N, k / 100, floor, roof); if (k % 2 && k < 100) small.push(+a.toFixed(2)); if (!face && a > 0.95 * whole) face = k / 100; } return { long, area: small, face: face || long, floor: +floor.toFixed(3) };
}
/** The body of a flat cab without its slits, recesses and small steps, as four height maps: how far it reaches to the front, to both sides and up. Every view draws from these, so that all of them agree and no line breaks off at a step. */
function body(T, floor, high, wide, end) {
  const ROW = 0.01, x0 = -0.1, nx = Math.ceil((end - x0) / CELL) + 1, z0 = -wide - 0.03, nz = Math.ceil(-2 * z0 / CELL) + 1, ny = Math.ceil((high - floor) / ROW) + 1, nr = Math.ceil(-2 * z0 / ROW) + 1, maps = [];
  const map = (rows, cols, r0, c0, make) => { const raw = []; for (let r = 0; r < rows; r++) raw.push(make(r0 + r * ROW)); const m = { rows, cols, r0, c0, raw, good: raw.map((R) => R.slice()) }; maps.push(m); return m; };
  const flat = []; for (let r = 0; r < ny; r++) flat.push(slice(T, 1, Math.min(high - 0.002, floor + r * ROW + 0.001), 0, 2)); const at = (r) => flat[Math.round((r - floor) / ROW)];
  const front = map(ny, nz, floor, z0, (y) => reach(at(y), 1, z0, nz, -1, null, 0.16)), left = map(ny, nx, floor, x0, (y) => reach(at(y), 0, x0, nx, 1, null, 0.16)), right = map(ny, nx, floor, x0, (y) => reach(at(y), 0, x0, nx, -1, null, 0.16));
  const top = map(nr, nx, z0, x0, (z) => reach(slice(T, 2, z, 0, 1), 0, x0, nx, 1, null, 0.16));
  const rows = (m, f) => m.good.forEach(f), columns = (m, f) => { const A = new Float32Array(m.rows); for (let c = 0; c < m.cols; c++) { for (let r = 0; r < m.rows; r++) A[r] = m.good[r][c]; f(A, c); for (let r = 0; r < m.rows; r++) m.good[r][c] = A[r]; } };
  const widest = front.raw.map((_, r) => Math.max(...left.raw[r], ...right.raw[r]));
  columns(front, (A, c) => { const z = Math.abs(z0 + c * CELL), e = A.findIndex((v) => v > NONE); for (let r = Math.min(e, 40) - 1; r >= 0 && z < widest[r]; r--) A[r] = A[r + 1]; pits(A, 99, 1e9); peaks(A, 12); }); // straight down from the lowest edge, and without steps and bumpers
  rows(front, (A, r) => { pits(A, r < 35 ? 0 : 0.1, 9); bridge(A, CELL, 1); bridge(A.reverse(), CELL, 1); A.reverse(); }); // the opening for the coupler
  columns(front, (A) => { A.reverse(); bridge(A, ROW, 1); A.reverse(); }); // the steps between the panels
  const reached = (A, s, ok = () => true) => { const z = Array.from(A, (_, i) => i).filter((i) => A[i] > NONE && ok(i)).sort((a, b) => A[b] - A[a]); let best = -1e3, k = 0; return Float32Array.from({ length: nx }, (_, c) => { while (k < z.length && -A[z[k]] <= x0 + c * CELL) best = Math.max(best, s * (z0 + z[k++] * CELL)); return best; }); };
  rows(front, (A, r) => { const F = front.raw[r]; for (const [m, s] of [[left, 1], [right, -1]]) { const W = m.good[r], was = reached(F, s), now = reached(A, s), more = reached(A, s, (i) => A[i] - F[i] > 0.002); for (let c = 0; c < nx; c++) if (was[c] - now[c] > 0.01 && Math.abs(W[c] - was[c]) < 0.06) W[c] = now[c]; else if (more[c] > W[c] + 0.01) W[c] = more[c]; } }); // the sides of what was mended in the front
  for (const m of [left, right]) { columns(m, (A) => { pits(A, 99, 1e9); peaks(A, 6); pits(A, 0, 0.12); }); rows(m, (A) => { for (let c = 1; c < A.length; c++) if (A[c - 1] > NONE) A[c] = Math.max(A[c], A[c - 1]); }); } // side windows and doors; further back a body doesn't get narrower
  rows(top, (A) => bridge(A, CELL, 0.5, 0.2, true)); return { front, left, right, top };
}
/** Takes off what stands out over less than 2 n + 1 places, such as a rain gutter. */
function peaks(A, n) {
  const over = (A, f) => A.map((_, c) => { let m = A[c]; for (let d = Math.max(0, c - n); d <= Math.min(A.length - 1, c + n); d++) m = f(m, A[d]); return m; }), B = over(over(A, Math.min), Math.max); for (let c = 0; c < A.length; c++) if (B[c] > NONE && A[c] - B[c] < 0.12) A[c] = B[c];
}
/** Fills what lies deeper than both its sides, when it is between `least` and `most` metres deep. */
function pits(A, least, most) {
  const n = A.length, up = new Float32Array(n), down = new Float32Array(n); for (let c = 0, m = -1e3; c < n; c++) up[c] = m = Math.max(m, A[c]); for (let c = n - 1, m = -1e3; c >= 0; c--) down[c] = m = Math.max(m, A[c]);
  for (let c = 0; c < n; c++) { const level = Math.min(up[c], down[c]); if (level - A[c] < 1e-6 || level < NONE) continue; let e = c, deep = 0; while (e < n && Math.min(up[e], down[e]) - A[e] > 1e-6) { deep = Math.max(deep, Math.min(up[e], down[e]) - A[e]); e++; } if (deep >= least && (deep <= most || deep > 99)) for (let i = c; i < e; i++) A[i] = Math.min(up[i], down[i]); c = e; }
}
/** Makes a slope of each step down that the surface goes on behind. */
function bridge(A, cell, slope, most = 0.06, out = false) {
  for (let c = 0; c + 1 < A.length; c++) { if (A[c] < NONE || A[c] - A[c + 1] <= slope * cell + 1e-4) continue; let e = c + 1, deep = 0; const line = (i) => A[c] - slope * cell * (i - c); while (e < A.length && A[e] < line(e) && (e - c) * cell < 0.9) { deep = Math.max(deep, line(e) - A[e]); e++; } if ((e < A.length ? A[e] >= line(e) : out) && deep < most) { for (let i = c + 1; i < e; i++) A[i] = line(i); c = e - 1; } }
}
/** A line without needles: where it runs out and comes back beside itself; `loose`: for a cut that only grazes the side. */
function plainly(P, loose) {
  const out = []; for (let i = 0; i < P.length; i++) { out.push(P[i]); let on = i, way = 0; for (let j = i + 1; j < P.length && way < (loose ? 2.4 : 1.5); j++) { way += Math.hypot(P[j][0] - P[j - 1][0], P[j][1] - P[j - 1][1]); const d = Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]); if (d > 0.9 * way + 0.02 && way > 0.3) break; if (d < (way > 0.4 ? (loose ? 0.14 : 0.04) : 0.022) && way > 0.07) on = j; } i = on; } return out;
}
/** A line whose ends do not turn away: the last bit of one that goes round an edge. */
function trimmed(P) {
  for (let side = 0; side < 2; side++) { P = P.slice().reverse(); for (let n = 0; n < 4 && P.length > 8; n++) { const k = thin(P, 0.004); if (k.length < 3) break; const [a, b, c] = k.slice(-3).map((i) => P[i]), u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]], l = Math.hypot(...u), m = Math.hypot(...v); if (m > 0.07 || (u[0] * v[0] + u[1] * v[1]) / (l * m) > 0.8) break; P = P.slice(0, k.at(-2) + 1); } } return P;
}
/** What a map says at a place, between its points. */
function look(m, which, r, c) {
  r = Math.max(0, Math.min(m.rows - 1.001, (r - m.r0) / 0.01)); c = Math.max(0, Math.min(m.cols - 1.001, (c - m.c0) / CELL)); const i = Math.floor(r), k = Math.floor(c), u = r - i, v = c - k, A = m[which][i], B = m[which][i + 1]; let s = 0, n = 0;
  for (const [h, w] of [[A[k], (1 - u) * (1 - v)], [A[k + 1], (1 - u) * v], [B[k], u * (1 - v)], [B[k + 1], u * v]]) if (h > NONE) { s += h * w; n += w; } return n > 1e-6 ? s / n : -1e3;
}
/** Carries what was mended in a map over to a cut. */
const mend = (m, place) => (h, p) => { const [r, c] = place(p), raw = look(m, 'raw', r, c), good = look(m, 'good', r, c); return h < NONE || raw < NONE || good - raw > 0.002 ? Math.max(h, good) : raw - good > 0.004 ? Math.min(h, good) : h; };

/** The nose cut in three directions. Each slice is { at, main, curves }, `at` in metres: from the tip, over the rails, from the middle. The ones with `main`, mostly every fifth, are drawn heavier. A flat cab is cut closer together, as far as its front goes, and ends at the lower edge of the body. */
export function nose(car, size = length(car)) {
  const { long, area, face, floor } = size, flat = long < SHORT, step = flat ? [0.1, 0.05, 0.02].find((s) => face / s >= 7) ?? 0.01 : 0.25, end = flat ? Math.ceil(Math.max(0.8, Math.min(2, face * 1.6)) * 10 - 1e-6) / 10 : Math.ceil((long + step) / step) * step;
  const last = flat ? Math.min(end, Math.ceil(face * 1.15 / step) * step + step) : end, T = flat ? beyond(plain(skin(car, end)), 1, floor) : skin(car, end), out = { long, area, step, end, last: +(last - step).toFixed(3), flat, grid: Math.max(step, 0.1), cross: [], level: [], along: [] }, { grid } = out;
  let low = 1e3, high = 0, wide = 0, tip = 1e3; for (const P of T) for (let k = 0; k < 9; k += 3) { if (P[k] > end) continue; low = Math.min(low, P[k + 1]); high = Math.max(high, P[k + 1]); wide = Math.max(wide, Math.abs(P[k + 2])); tip = Math.min(tip, P[k]); } Object.assign(out, { low, high, wide, tip });
  const B = flat ? body(T, low, high, wide, end) : null, all = [], every = (d) => (d === 0.25 ? 1 : 5 * d), big = { cross: every(step), rest: every(grid) }, close = flat ? 0.16 : CLOSE, room = (i, j) => { const q = [[tip, end], [low, high], [-wide, wide]]; return B ? [[q[i][0], q[j][0]], [q[i][1], q[j][1]]] : null; }; out.big = big; // wider on a flat cab, for the slits of its doors
  const cut = (at, L, to3, into, d = big.rest) => { if (B) L = L.map((P) => plainly(P, (!into || into === out.along) && at > wide - 0.12)).filter((P) => P.length > 8); const main = Math.abs(at / d - Math.round(at / d)) < 1e-3; into?.push({ at: +at.toFixed(3), main, curves: curves(L) }); if (to3) for (const P of L) all.push({ main, P: P.map(to3) }); };
  const sides = (place) => (B ? [[0, 1, , mend(B.left, place)], [0, -1, , mend(B.right, place)]] : [[0, 1], [0, -1]]), walls = (y) => (B ? [[1, 1, , mend(B.left, (x) => [y, x])], [1, -1, , mend(B.right, (x) => [y, x])]] : [[1, 1], [1, -1]]);
  for (let x = step; x < last - 1e-6; x += step) cut(x, round(slice(T, 0, x, 2, 1), [B ? [1, 1, , roof(B, x)] : [1, 1], ...sides((y) => [y, x]), ...(flat ? [] : [[1, -1, 1.1]])], flat ? [[1, -1, low + 0.008]] : [], close, room(2, 1)), ([z, y]) => [x, y, z], out.cross, big.cross); // from above, from both sides and from below
  for (let y = Math.ceil((low + 0.05) / grid) * grid; y < high - 0.02; y += grid) cut(y, round(slice(T, 1, y, 0, 2), [B ? [0, -1, , mend(B.front, (z) => [y, z])] : [0, -1], ...walls(y)], [[0, 1, end]], close, room(0, 2)), flat ? ([x, z]) => [x, y, z] : null, out.level);
  for (let z = 0; z < wide - 0.02; z += grid) for (const s of z ? [1, -1] : [1]) { const L = round(slice(T, 2, s * (z + 0.004), 0, 1), B ? [[1, 1, , mend(B.top, (x) => [s * z, x])], [0, -1, , mend(B.front, (y) => [y, s * z])]] : [[1, 1], [0, -1]], [[0, 1, end], [1, -1, low + (flat ? 0.008 : 0.02)]], close, room(0, 1)); cut(z, L, ([x, y]) => [x, y, s * z], s > 0 ? out.along : null); }
  if (B) { const most = (m, by) => { const R = new Float32Array(by ? m.cols : m.rows).fill(-1e3); m.good.forEach((A, r) => A.forEach((v, c) => { const i = by ? c : r; if ((by ? m.c0 + c * CELL : 0) <= end && v > R[i]) R[i] = v; })); return (_, p) => { const q = Math.max(0, Math.min(R.length - 1.001, by ? (p - m.c0) / CELL : (p - m.r0) / 0.01)), i = Math.floor(q); return R[i] < NONE || R[i + 1] < NONE ? Math.max(R[i], R[i + 1]) : R[i] + (R[i + 1] - R[i]) * (q - i); }; }, under = [1, -1, , () => -low], up = most(B.top, true), over = most(B.top, false), fore = most(B.front, false), plan = most(B.front, true), l = [most(B.left, false), most(B.right, false)], e = [most(B.left, true), most(B.right, true)], box = (i, j) => shadow(T, i, j);
    out.front = curves(round(box(2, 1), [[1, 1, , over], [0, 1, , l[0]], [0, -1, , l[1]], under], [], CLOSE, room(2, 1))); out.side = curves(round(box(0, 1), [[1, 1, , up], [0, -1, , fore], under], [[0, 1, end]], CLOSE, room(0, 1))); out.top = curves(round(box(0, 2), [[0, -1, , plan], [1, 1, , e[0]], [1, -1, , e[1]]], [[0, 1, end]], CLOSE, room(0, 2))); out.oblique = seen(beyond(T, 0, -end, -1), all, { B, low, end }); return out; }
  out.oblique = seen(beyond(T, 0, -end, -1), all);
  out.side = curves(round(shadow(T, 0, 1), [[1, 1], [0, -1], [1, -1]], [[0, 1, end]])); out.top = curves(round(shadow(T, 0, 2), [[0, -1], [1, 1], [1, -1]], [[0, 1, end]])); out.front = curves(round(shadow(T, 2, 1), [[1, 1], [0, 1], [0, -1], [1, -1]], []));
  return out;
}
/** For a cut across: how high the mended front and roof reach at x. */
function roof(B, x) {
  const { front } = B, up = mend(B.top, (z) => [z, x]), high = (M, c) => { for (let r = front.rows - 1; r >= 0; r--) { const v = M[r][c]; if (v < -x || v < NONE) continue; const o = r + 1 < front.rows ? M[r + 1][c] : -1e3; return front.r0 + 0.01 * (r + (o > NONE && v > o ? (v + x) / (v - o) : 0)); } return -1e3; }, all = (M) => Array.from({ length: front.cols }, (_, c) => high(M, c)), good = all(front.good), raw = all(front.raw);
  const at = (R, z) => { const c = Math.max(0, Math.min(front.cols - 1.001, (z - front.c0) / CELL)), i = Math.floor(c), a = R[i], b = R[i + 1]; return a < NONE || b < NONE || Math.abs(a - b) > 0.1 ? Math.min(a, b) : a + (b - a) * (c - i); };
  return (h, z) => { const g = at(good, z), f = at(raw, z); return f - g > 0.01 && Math.abs(h - f) < 0.06 ? g : Math.max(up(h, z), g); }; // lower where a bumper or a step was taken off
}

/** The cuts at an angle, without what the nose itself hides: { lines: [[main, curves]], rim, box }. A flat cab is seen by its maps. */
function seen(T, all, cab) {
  const V = VIEWS.oblique, flat = ([x, y, z]) => [x * V.r[0] + y * V.r[1] + z * V.r[2], x * V.u[0] + y * V.u[1] + z * V.u[2], x * V.d[0] + y * V.d[1] + z * V.d[2]], c = 0.008, box = [1e3, 1e3, -1e3, -1e3], tris = [], M = 3; let near = 1e3, far = -1e3;
  for (const P of T) { const q = [0, 3, 6].map((k) => flat([P[k], P[k + 1], P[k + 2]])); tris.push(q); for (const p of q) { box[0] = Math.min(box[0], p[0]); box[1] = Math.min(box[1], p[1]); box[2] = Math.max(box[2], p[0]); box[3] = Math.max(box[3], p[1]); near = Math.min(near, p[2]); far = Math.max(far, p[2]); } }
  const w = Math.ceil((box[2] - box[0]) / c) + 2 * M + 1, h = Math.ceil((box[3] - box[1]) / c) + 2 * M + 1, Z = new Float32Array(w * h).fill(1e3), X = (p) => (p[0] - box[0]) / c + M, Y = (p) => (p[1] - box[1]) / c + M;
  if (cab) { // along each line of sight until it meets the body
    const { B, low, end } = cab, { front, left, right, top } = B, get = (m, r, k) => { const i = Math.round((r - m.r0) / 0.01), j = Math.round((k - m.c0) / CELL); return i < 0 || j < 0 || i >= m.rows || j >= m.cols ? -1e3 : m.good[i][j]; };
    const inside = (x, y, z) => x <= end && y >= low && get(front, y, z) >= -x && get(left, y, x) >= z && get(right, y, x) >= -z && get(top, z, x) >= y;
    for (let r = 0; r < h; r++) for (let k = 0; k < w; k++) { const u = box[0] + (k + 0.5 - M) * c, v = box[1] + (r + 0.5 - M) * c, o = [0, 1, 2].map((i) => u * V.r[i] + v * V.u[i]), is = (t) => inside(o[0] + t * V.d[0], o[1] + t * V.d[1], o[2] + t * V.d[2]); for (let t = near - 0.03; t < far + 0.03; t += 0.03) if (is(t)) { let a = t - 0.03, b = t; for (let n = 0; n < 4; n++) { const m = (a + b) / 2; if (is(m)) b = m; else a = m; } Z[r * w + k] = b; break; } }
  } else for (const q of tris) { // how far away the nearest surface is
    const xs = q.map(X), ys = q.map(Y), D = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0]), least = Math.min(q[0][2], q[1][2], q[2][2]); if (Math.abs(D) < 1e-9) continue; const a = ((q[1][2] - q[0][2]) * (ys[2] - ys[0]) - (q[2][2] - q[0][2]) * (ys[1] - ys[0])) / D, b = ((q[2][2] - q[0][2]) * (xs[1] - xs[0]) - (q[1][2] - q[0][2]) * (xs[2] - xs[0])) / D;
    fill(xs, ys, w, h, (i, m) => { for (let k = i; k < i + m; k++) { const x = k % w + 0.5, y = Math.floor(k / w) + 0.5, z = Math.max(least, q[0][2] + a * (x - xs[0]) + b * (y - ys[0])); if (z < Z[k]) Z[k] = z; } }, 0.02);
  }
  const F = Float32Array.from(Z, (z) => (z < 900 ? 1 : -1));
  const lines = []; for (const { main, P } of all) {
    const runs = []; let now = [], gap = []; const shown = (q) => { const i = Math.floor(Y(q)) * w + Math.floor(X(q)); return (!cab || (F[i] > 0 && F[i - 1] > 0 && F[i + 1] > 0 && F[i - w] > 0 && F[i + w] > 0)) && q[2] <= Z[i] + (cab ? 0.05 : 0.035); };
    for (const p of P) { const q = flat(p); if (shown(q)) { if (gap.length && gap.length * CELL < 0.06 && cab) now.push(...gap); else if (gap.length) { runs.push(now); now = []; } gap = []; now.push([q[0], q[1]]); } else if (now.length) gap.push([q[0], q[1]]); } runs.push(now);
    for (const r of runs) { const q = cab && r.length > 20 ? trimmed(r) : r; if (q.length > (cab ? 20 : 12)) lines.push([main, fitted(q)]); }
  }
  const rings = outline(F, w, h).filter((r) => r.length > 300).map((r) => { if (!cab) return r; let s = 0; r.forEach((p, i) => { if (p[0] - p[1] > r[s][0] - r[s][1]) s = i; }); return [...r.slice(s), ...r.slice(0, s)]; }); // a flat cab from its lower corner at the back
  const rim = rings.map((r) => trace(soften([...r, r[0]].map(([x, y]) => [box[0] + (x - M + 0.5) * c, box[1] + (y - M + 0.5) * c]), 0.014, 60, 2 * c), c, 0.003)); return { lines, rim, box };
}
