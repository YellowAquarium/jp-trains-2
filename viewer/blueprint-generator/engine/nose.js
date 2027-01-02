// The shape of a nose, as contour lines: the outer skin cut at even steps, the way the hull of a ship is drawn.
// Only the outside counts. Each cut is drawn as the line that one meets first from the front, the sides and above, so nothing inside the car gets in.
import { trace } from './curves.js';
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
function reach(S, a, from, n, s, floor = null) {
  const R = new Float32Array(n).fill(-1e3), hole = new Uint8Array(n); for (const q of S) {
    if (floor !== null && Math.min(q[2 - a - 1], q[4 - a - 1]) > floor) continue;
    let u = (q[a] - from) / CELL, w = (q[a + 2] - from) / CELL, p = q[1 - a] * s, r = q[3 - a] * s; if (u > w) { [u, w] = [w, u]; [p, r] = [r, p]; } for (let c = Math.max(0, Math.ceil(u)); c <= Math.min(n - 1, w); c++) { const h = p + (r - p) * (w - u < 1e-9 ? 0 : (c - u) / (w - u)); if (h > R[c]) R[c] = h; }
  }
  for (let c = 0, a = -1; c < n; c++) if (R[c] > NONE) { if (a >= 0 && c - a > 1 && (floor !== null || (c - a) * CELL < HOLE)) for (let i = a + 1; i < c; i++) { hole[i] = floor !== null; R[i] = R[a] + (R[c] - R[a]) * (i - a) / (c - a); } a = c; }
  const k = Math.round(CLOSE / CELL / 2), wide = (A, f) => A.map((_, c) => { let m = A[c]; for (let d = Math.max(0, c - k); d <= Math.min(n - 1, c + k); d++) m = f(m, A[d]); return m; }); const out = wide(wide(R, Math.max), Math.min); if (floor !== null) { // the underside goes straight on over whatever is open there, such as between two skirts
    const top = []; for (let c = 0; c < n; c++) if (out[c] > NONE) { while (top.length > 1) { const [a, b] = top.slice(-2); if ((out[b] - out[a]) * (c - a) <= (out[c] - out[a]) * (b - a)) top.pop(); else break; } top.push(c); }
    for (let i = 1; i < top.length; i++) for (let c = top[i - 1] + 1; c < top[i]; c++) { const v = out[top[i - 1]] + (out[top[i]] - out[top[i - 1]]) * (c - top[i - 1]) / (top[i] - top[i - 1]); if (v - out[c] > 0.05) { hole[c] = 1; out[c] = v; } }
    const least = S.reduce((m, q) => Math.min(m, q[2 - a - 1], q[4 - a - 1]), 1e3); out.forEach((v, c) => { if (v < NONE) { out[c] = -least; hole[c] = 1; } }); } out.hole = hole; return out; // slits closed
}
/** The line round what lies inside of every limit. Each limit is [axis, direction], and for the underside also the height above which a surface is no longer one. Places where the line would only run along `open`, a limit that is no surface, are left out. */
function round(S, limits, open) {
  if (!S.length) return []; let lo = [1e3, 1e3], hi = [-1e3, -1e3]; for (const q of S) for (const e of [0, 2]) for (const a of [0, 1]) { lo[a] = Math.min(lo[a], q[e + a]); hi[a] = Math.max(hi[a], q[e + a]); }
  const pad = 3, from = lo.map((v) => v - pad * CELL), n = [0, 1].map((a) => Math.ceil((hi[a] - lo[a]) / CELL) + 2 * pad + 1), R = limits.map(([a, s, floor]) => [a, s, reach(S, 1 - a, from[1 - a], n[1 - a], s, floor)]), [w, h] = n;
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
const fitted = (P) => trace(soften(P, 0.012, 60), CELL, 0.002), curves = (L) => L.map(fitted).filter((c) => c.length);

/** How long a nose is, and how its cross-section grows, every 10 cm: by that two noses can be told apart. */
export function length(car) {
  const T = skin(car, 18), area = []; for (let x = 0.05; x < 17.5; x += 0.1) { const S = slice(T, 0, x, 2, 1).filter((q) => q[1] > 0.9 || q[3] > 0.9); if (!S.length) { area.push(0); continue; } area.push(reach(S, 0, -2.1, 700, 1)); }
  const height = area.filter(Boolean).map((t) => t[350]).sort((a, b) => a - b), roof = height[height.length >> 1]; area.forEach((t, i) => { area[i] = t ? t.reduce((s, v) => s + Math.max(0, Math.min(v, roof) - 1), 0) * CELL : 0; }); // what stands on the roof doesn't count
  const full = [...area].sort((a, b) => a - b)[Math.floor(area.length * 0.9)], at = area.findIndex((a, i) => a > 0.985 * full && area[i + 1] > 0.985 * full); return { long: +(Math.max(0, at) * 0.1 + 0.05).toFixed(2), area: area.slice(0, at + 1).map((a) => +a.toFixed(2)) };
}
/** The nose cut in three directions. Each slice is { at, curves }, `at` in metres: from the tip, over the rails, from the middle. */
export function nose(car, size = length(car)) {
  const { long, area } = size, step = long >= 3 ? 0.25 : long >= 1.2 ? 0.1 : 0.05, end = Math.ceil((long + step) / step) * step, T = skin(car, end), out = { long, area, step, end, cross: [], level: [], along: [] };
  let low = 1e3, high = 0, wide = 0, tip = 1e3; for (const P of T) for (let k = 0; k < 9; k += 3) { low = Math.min(low, P[k + 1]); high = Math.max(high, P[k + 1]); wide = Math.max(wide, Math.abs(P[k + 2])); tip = Math.min(tip, P[k]); } Object.assign(out, { low, high, wide, tip });
  const under = [1, -1, 1.1], near = [[1, 1], [0, 1], [0, -1], under], all = [], cut = (at, L, to3, into) => { into.push({ at: +at.toFixed(3), curves: curves(L) }); if (to3) for (const P of L) all.push({ at, P: P.map(to3) }); }; // from above, from both sides and from below
  for (let x = step; x < end - 1e-6; x += step) cut(x, round(slice(T, 0, x, 2, 1), near, []), ([z, y]) => [x, y, z], out.cross);
  const grid = Math.max(step, 0.1); for (let y = Math.ceil((low + 0.05) / grid) * grid; y < high - 0.02; y += grid) cut(y, round(slice(T, 1, y, 0, 2), [[0, -1], [1, 1], [1, -1]], [[0, 1, end]]), null, out.level);
  for (let z = 0; z < wide - 0.02; z += grid) { const L = round(slice(T, 2, z + 0.004, 0, 1), [[1, 1], [0, -1]], [[0, 1, end], [1, -1, low + 0.02]]); cut(z, L, ([x, y]) => [x, y, z], out.along); if (z) cut(z, L, ([x, y]) => [x, y, -z], []); }
  out.oblique = seen(T, end, all);
  out.side = curves(round(shadow(T, 0, 1), [[1, 1], [0, -1], [1, -1]], [[0, 1, end]])); out.top = curves(round(shadow(T, 0, 2), [[0, -1], [1, 1], [1, -1]], [[0, 1, end]])); out.front = curves(round(shadow(T, 2, 1), [[1, 1], [0, 1], [0, -1], [1, -1]], []));
  return out;
}

/** The cuts at an angle, without what the nose itself hides: { lines: [[at, curves]], rim, box } */
function seen(T, end, all) {
  const V = VIEWS.oblique, flat = ([x, y, z]) => [x * V.r[0] + y * V.r[1] + z * V.r[2], x * V.u[0] + y * V.u[1] + z * V.u[2], x * V.d[0] + y * V.d[1] + z * V.d[2]], c = 0.008, box = [1e3, 1e3, -1e3, -1e3], tris = [];
  for (const P of T) { const q = [0, 3, 6].map((k) => flat([Math.min(P[k], end), P[k + 1], P[k + 2]])); tris.push(q); for (const p of q) { box[0] = Math.min(box[0], p[0]); box[1] = Math.min(box[1], p[1]); box[2] = Math.max(box[2], p[0]); box[3] = Math.max(box[3], p[1]); } }
  const w = Math.ceil((box[2] - box[0]) / c) + 7, h = Math.ceil((box[3] - box[1]) / c) + 7, Z = new Float32Array(w * h).fill(1e3), X = (p) => (p[0] - box[0]) / c + 3, Y = (p) => (p[1] - box[1]) / c + 3;
  for (const q of tris) { // how far away the nearest surface is
    const xs = q.map(X), ys = q.map(Y), D = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0]), least = Math.min(q[0][2], q[1][2], q[2][2]); if (Math.abs(D) < 1e-9) continue; const a = ((q[1][2] - q[0][2]) * (ys[2] - ys[0]) - (q[2][2] - q[0][2]) * (ys[1] - ys[0])) / D, b = ((q[2][2] - q[0][2]) * (xs[1] - xs[0]) - (q[1][2] - q[0][2]) * (xs[2] - xs[0])) / D;
    fill(xs, ys, w, h, (i, m) => { for (let k = i; k < i + m; k++) { const x = k % w + 0.5, y = Math.floor(k / w) + 0.5, z = Math.max(least, q[0][2] + a * (x - xs[0]) + b * (y - ys[0])); if (z < Z[k]) Z[k] = z; } }, 0.02);
  }
  const lines = []; for (const { at, P } of all) { let now = []; const done = () => { if (now.length > 12) lines.push([at, fitted(now)]); now = []; }; for (const p of P) { const q = flat(p); if (q[2] <= Z[Math.floor(Y(q)) * w + Math.floor(X(q))] + 0.035) now.push([q[0], q[1]]); else done(); } done(); }
  const F = Float32Array.from(Z, (z) => (z < 900 ? 1 : -1)), rim = outline(F, w, h).filter((r) => r.length > 300).map((r) => trace(soften([...r, r[0]].map(([x, y]) => [box[0] + (x - 2.5) * c, box[1] + (y - 2.5) * c]), 0.014, 60), c, 0.003)); return { lines, rim, box };
}
