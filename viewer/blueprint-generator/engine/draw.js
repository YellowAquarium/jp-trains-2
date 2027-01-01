// The drawing itself: every line of a car as seen from one side, without the ones that something hides.
// Weights: 3 the outline, 2 deep steps and sharp folds, 1 other edges of the shape and strong borders of colour, 0.5 painted lines, 0.25 grilles.
import { sub, dot, unit, round, at, cut, trace, thin } from './curves.js';
import { soften, paint, fill, march } from './trace.js';

const ROUND = /^(wheel|aerial|coupler_pole|equip2|tank)/;             // turned parts with few sides: their facets are no edges
const INSIDE = /^(ceiling|lining|seat|seatbase|floor|doorfl|lightstrip|desk|toilet|wcpanel|wcsteel|glass_inner|cablin|screen)/; // what is inside the car
const PANE = /^(glass|glass_inner|reveal)$/;
const GAP = 0.0013, DEG = 180 / Math.PI;

/** The way one looks (d), what lies to the right on paper (r) and what is up (u). */
export function view(d, up = [0, 1, 0]) {
  const X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; d = unit(d); const r = unit(X(d, up)); return { d, r, u: X(r, d) };
}
/** From the front and the left, `round` degrees away from square on to the side and `above` degrees up. */
export function oblique(round, above) { const a = round / DEG, e = above / DEG; return view([Math.sin(a) * Math.cos(e), -Math.sin(e), -Math.cos(a) * Math.cos(e)]); }
export const VIEWS = { left: view([0, 0, -1]), right: view([0, 0, 1]), front: view([1, 0, 0]), rear: view([-1, 0, 0]), top: view([0, -1, 0], [0, 0, -1]), oblique: oblique(32, 17) };
const flat = (V, p) => [p[0] * V.r[0] + p[1] * V.r[1] + p[2] * V.r[2], p[0] * V.u[0] + p[1] * V.u[1] + p[2] * V.u[2]];

/** Numbers points that lie within `d` of each other alike. */
function weld(Q, n, d) {
  const up = Int32Array.from({ length: n }, (_, i) => i), root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, box = new Map(), key = (x, y, z) => (x * 73856093) ^ (y * 19349663) ^ (z * 83492791);
  for (let i = 0; i < n; i++) {
    const x = Math.floor(Q[i * 3] / d), y = Math.floor(Q[i * 3 + 1] / d), z = Math.floor(Q[i * 3 + 2] / d); let same = -1;
    for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let c = -1; c < 2; c++) for (const j of box.get(key(x + a, y + b, z + c)) ?? []) if ((Q[i * 3] - Q[j * 3]) ** 2 + (Q[i * 3 + 1] - Q[j * 3 + 1]) ** 2 + (Q[i * 3 + 2] - Q[j * 3 + 2]) ** 2 <= d * d) { up[root(i)] = root(j); if (Math.abs(Q[i * 3] - Q[j * 3]) + Math.abs(Q[i * 3 + 1] - Q[j * 3 + 1]) + Math.abs(Q[i * 3 + 2] - Q[j * 3 + 2]) < 1e-7) same = j; }
    if (same < 0) { const k = key(x, y, z); if (!box.has(k)) box.set(k, []); box.get(k).push(i); }
  }
  const id = new Int32Array(n), name = new Map(), V = [], c = [];
  for (let i = 0; i < n; i++) { const r = root(i); let k = name.get(r); if (k === undefined) { name.set(r, k = V.length); V.push([0, 0, 0]); c.push(0); } id[i] = k; V[k][0] += Q[i * 3]; V[k][1] += Q[i * 3 + 1]; V[k][2] += Q[i * 3 + 2]; c[k]++; }
  V.forEach((v, i) => { v[0] /= c[i]; v[1] /= c[i]; v[2] /= c[i]; }); return { id, V };
}

/** A car with all of its lines, ready to be drawn from any side. pictures: { number: { data, width, height } } */
export class Lines {
  constructor(car, pictures) {
    this.car = car; this.pictures = pictures; const { P, count: n } = car, F = this.F = new Float64Array(n * 3);
    for (let t = 0; t < n; t++) { const p = t * 9, e = [P[p + 3] - P[p], P[p + 4] - P[p + 1], P[p + 5] - P[p + 2]], f = [P[p + 6] - P[p], P[p + 7] - P[p + 1], P[p + 8] - P[p + 2]], g = unit([e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]); F.set(g, t * 3); }
    this.name = car.materials.map((m) => m.name); this.turned = this.name.map((m) => ROUND.test(m)); this.pane = this.name.map((m) => PANE.test(m)); this.within = this.name.map((m) => INSIDE.test(m)); this.pole = this.name.map((m) => /^coupler_pole/.test(m));
    this.edges(); this.meet(); this.painted();
  }
  edges() {
    const { car, F } = this, n = car.count, { id, V } = weld(car.P, n * 3, 4e-4), own = new Map(), E = [], L = [];
    for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) { let a = t * 3 + k, b = t * 3 + (k + 1) % 3; if (id[a] === id[b]) continue; if (id[a] > id[b]) [a, b] = [b, a]; const key = id[a] * V.length + id[b]; let e = own.get(key); if (e === undefined) { own.set(key, e = E.length); E.push([id[a], id[b]]); L.push([]); } L[e].push(t, a, b); }
    const N = car.N, turn = (a, b) => Math.acos(Math.min(1, Math.abs(N[a * 3] * N[b * 3] + N[a * 3 + 1] * N[b * 3 + 1] + N[a * 3 + 2] * N[b * 3 + 2]))) * DEG;
    this.V = V; this.id = id; this.E = E; this.pair = []; this.hard = [];
    E.forEach((_, i) => {
      const l = L[i]; if (l.length !== 6) { this.pair.push(null); this.hard.push(true); return; }
      const [p, a, b, q, c, d] = l; this.pair.push([p, q]); if (car.M[p] !== car.M[q]) { this.hard.push(true); return; }
      const f = Math.acos(Math.min(1, Math.max(-1, F[p * 3] * F[q * 3] + F[p * 3 + 1] * F[q * 3 + 1] + F[p * 3 + 2] * F[q * 3 + 2]))) * DEG;
      this.hard.push(Math.min(turn(a, c), turn(b, d)) > 14 && f > (this.turned[car.M[p]] ? 50 : 27));
    });
  }
  /** Where one part runs into another, such as an air conditioner let into the roof: no edge of the model marks these lines. */
  meet() {
    const { car, id } = this, { P, M } = car, up = Int32Array.from({ length: this.V.length }, (_, i) => i), root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
    for (let t = 0; t < car.count; t++) { up[root(id[t * 3])] = root(id[t * 3 + 1]); up[root(id[t * 3 + 1])] = root(id[t * 3 + 2]); }
    const T = []; for (let t = 0; t < car.count; t++) if (!this.within[M[t]] && !/^wheel/.test(this.name[M[t]])) { const p = t * 9, b = [t, root(id[t * 3])]; for (let k = 0; k < 3; k++) b.push(Math.min(P[p + k], P[p + 3 + k], P[p + 6 + k]) - 1e-5, Math.max(P[p + k], P[p + 3 + k], P[p + 6 + k]) + 1e-5); T.push(b); }
    T.sort((a, b) => a[2] - b[2]); const got = []; let live = [];
    const cross = (A, B, out) => { // each side of A against the face of B
      const a = A * 9, b = B * 9, e1 = [P[b + 3] - P[b], P[b + 4] - P[b + 1], P[b + 5] - P[b + 2]], e2 = [P[b + 6] - P[b], P[b + 7] - P[b + 1], P[b + 8] - P[b + 2]];
      for (let k = 0; k < 3; k++) {
        const o = a + k * 3, q = a + ((k + 1) % 3) * 3, d0 = P[q] - P[o], d1 = P[q + 1] - P[o + 1], d2 = P[q + 2] - P[o + 2], h0 = d1 * e2[2] - d2 * e2[1], h1 = d2 * e2[0] - d0 * e2[2], h2 = d0 * e2[1] - d1 * e2[0], det = e1[0] * h0 + e1[1] * h1 + e1[2] * h2; if (Math.abs(det) < 1e-12) continue;
        const w0 = P[o] - P[b], w1 = P[o + 1] - P[b + 1], w2 = P[o + 2] - P[b + 2], u = (w0 * h0 + w1 * h1 + w2 * h2) / det; if (u < -1e-6 || u > 1 + 1e-6) continue;
        const g0 = w1 * e1[2] - w2 * e1[1], g1 = w2 * e1[0] - w0 * e1[2], g2 = w0 * e1[1] - w1 * e1[0], v = (d0 * g0 + d1 * g1 + d2 * g2) / det; if (v < -1e-6 || u + v > 1 + 1e-6) continue;
        const t = (e2[0] * g0 + e2[1] * g1 + e2[2] * g2) / det; if (t > -1e-6 && t < 1 + 1e-6) out.push([P[o] + d0 * t, P[o + 1] + d1 * t, P[o + 2] + d2 * t]);
      }
    };
    for (const a of T) {
      live = live.filter((b) => b[3] > a[2]);
      for (const b of live) { if (b[1] === a[1] || b[4] > a[5] || b[5] < a[4] || b[6] > a[7] || b[7] < a[6]) continue; const o = []; cross(a[0], b[0], o); cross(b[0], a[0], o); let far = 0.002, p, q; for (let i = 0; i < o.length; i++) for (let j = i + 1; j < o.length; j++) { const d = Math.hypot(...sub(o[i], o[j])); if (d > far) { far = d; p = o[i]; q = o[j]; } } if (p) got.push(p, q); }
      live.push(a);
    }
    this.join(got, () => { this.hard.push(true); this.pair.push(null); });
  }
  join(got, each) {
    if (!got.length) return []; const m = this.V.length, w = weld(got.flat(), got.length, 5e-4), seen = new Set(), made = []; this.V.push(...w.V);
    for (let i = 0; i < got.length; i += 2) { const a = Math.min(w.id[i], w.id[i + 1]), b = Math.max(w.id[i], w.id[i + 1]), k = a * w.V.length + b; if (a === b || seen.has(k)) continue; seen.add(k); made.push(this.E.length); this.E.push([a + m, b + m]); each(i >> 1); } return made;
  }
  /** The lines of the pictures, laid back on the car as rows of points: { P, F the face under each point, w weight, solid } */
  painted() {
    const { car } = this, { U, P, M } = car, users = new Map(); this.ink = []; this.solid = []; this.shades = [];
    for (let t = 0; t < car.count; t++) { const k = car.materials[M[t]].picture; if (k === undefined || isNaN(U[t * 6]) || !this.pictures[k]) continue; if (!users.has(k)) users.set(k, []); users.get(k).push(t); }
    for (const [k, tris] of users) {
      const im = this.pictures[k], { width: w, height: h } = im, { shapes, bars, lines, size } = paint(im, tris, car), cell = 16, cw = Math.ceil(w / cell), grid = new Map(), inv = new Map(), slits = [];
      for (const t of tris) {
        const u = [0, 1, 2, 3, 4, 5].map((i) => U[t * 6 + i] * (i & 1 ? h : w)), d = (u[2] - u[0]) * (u[5] - u[1]) - (u[4] - u[0]) * (u[3] - u[1]); if (Math.abs(d) < 0.02) { slits.push([t, u]); continue; }
        inv.set(t, [u[0], u[1], (u[5] - u[1]) / d, -(u[4] - u[0]) / d, -(u[3] - u[1]) / d, (u[2] - u[0]) / d]);
        for (let y = Math.floor(Math.min(u[1], u[3], u[5]) / cell); y <= Math.max(u[1], u[3], u[5]) / cell; y++) for (let x = Math.floor(Math.min(u[0], u[2], u[4]) / cell); x <= Math.max(u[0], u[2], u[4]) / cell; x++) { const c = y * cw + x; if (!grid.has(c)) grid.set(c, []); grid.get(c).push(t); }
      }
      /** The places on the car that show this place of the picture. */
      const places = (x, y) => { const out = []; for (const t of grid.get(Math.floor(y / cell) * cw + Math.floor(x / cell)) ?? []) { const i = inv.get(t), a = (x - i[0]) * i[2] + (y - i[1]) * i[3], b = (x - i[0]) * i[4] + (y - i[1]) * i[5], e = 1e-4; if (a < -e || b < -e || a + b > 1 + e) continue; const p = t * 9, q = [0, 1, 2].map((k) => P[p + k] * (1 - a - b) + P[p + 3 + k] * a + P[p + 6 + k] * b); const twin = out.find((o) => Math.abs(o.q[0] - q[0]) + Math.abs(o.q[1] - q[1]) + Math.abs(o.q[2] - q[2]) < 1e-3); if (!twin) out.push({ q, t }); else if (this.F[t * 3] * this.F[twin.t * 3] + this.F[t * 3 + 1] * this.F[twin.t * 3 + 1] + this.F[t * 3 + 2] * this.F[twin.t * 3 + 2] < -0.5) twin.both = true; } return out; };
      /** The same for a line that runs along the very edge of a panel, a hair beyond it, as the middle one of a roof does. */
      const rim = (x, y) => { let best = 0.6, at = null; for (const t of grid.get(Math.floor(y / cell) * cw + Math.floor(x / cell)) ?? []) { const i = [0, 1, 2, 3, 4, 5].map((k) => U[t * 6 + k] * (k & 1 ? h : w)); for (let k = 0; k < 3; k++) { const a = [i[k * 2], i[k * 2 + 1]], b = [i[(k * 2 + 2) % 6], i[(k * 2 + 3) % 6]], dx = b[0] - a[0], dy = b[1] - a[1], f = Math.min(1, Math.max(0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1))), u = a[0] + dx * f, v = a[1] + dy * f, d = Math.hypot(u - x, v - y); if (d < best) { best = d; at = [u, v]; } } } return at ? places(at[0], at[1]) : []; };
      const lay = (R, done, line = false) => { // follows a row of points over every part of the car that shows it
        let live = [];
        R.forEach((p, i) => {
          const step = i ? size(p[0], p[1], p[0] - R[i - 1][0], p[1] - R[i - 1][1]) * 2.2 + 0.004 : 0, got = places(p[0], p[1]), now = got.length || !line ? got : rim(p[0], p[1]), next = [];
          for (const { q, t, both } of now) { let best = step, from = null; for (const r of live) { const d = Math.hypot(...sub(r.P.at(-1), q)); if (d < best && !r.used) { best = d; from = r; } } if (from) from.used = true; else from = { P: [], F: [], used: true }; from.P.push(q); from.F.push(both ? -1 - t : t); next.push(from); }
          for (const r of live) if (!r.used && r.P.length > 1) done(r);
          live = next; for (const r of live) r.used = false;
        });
        for (const r of live) if (r.P.length > 1) done(r);
      };
      const even = (R) => { const o = [R[0]]; for (let i = 1; i < R.length; i++) { const a = R[i - 1], b = R[i], m = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 1.0)); for (let k = 1; k <= m; k++) o.push([a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m]); } return o; };
      // many long lines side by side, such as the ribs of a roof, get the finest line
      const long = lines.filter((L) => L.wide && L.P.length > 100).map((L) => { const a = L.P[0], b = L.P.at(-1), u = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, v = [(b[0] - a[0]) / u, (b[1] - a[1]) / u]; return { L, a, v, m: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], u }; }).filter((q) => q.u * size(q.m[0], q.m[1], ...q.v) > 2.5);
      const beside = (q) => long.filter((o) => Math.abs(o.v[0] * q.v[0] + o.v[1] * q.v[1]) > 0.999 && Math.abs((o.m[0] - q.m[0]) * q.v[1] - (o.m[1] - q.m[1]) * q.v[0]) * size(q.m[0], q.m[1], -q.v[1], q.v[0]) < 0.2), ribs = new Set(long.filter((q) => beside(q).length > 5).map((q) => q.L));
      for (const q of long) if (!ribs.has(q.L) && beside(q).filter((o) => ribs.has(o.L) && Math.abs(o.u - q.u) < 0.02 * q.u && Math.abs(o.L.c - q.L.c) < 8).length > 1) ribs.add(q.L); // the outer ones of a row are like the rest
      for (const L of lines) lay(even(L.P), (r) => this.ink.push({ ...r, w: !L.wide && L.c > 90 ? 1 : ribs.has(L) ? 0.25 : 0.5, c: L.c, thin: L.wide > 0 }), true);
      for (const b of bars) lay(even(b.P), (r) => this.ink.push({ ...r, w: b.fine ? 0.25 : 0.5, c: 50, small: true }));
      for (const s of shapes) {
        const rings = s.rings.map((r) => even([...r, r[0]]));
        if (s.kind === 'letter') { const got = new Map(); rings.forEach((r, i) => lay(r, (l) => { if (l.P.length > r.length * 0.97) { const c = [0, 1, 2].map((k) => Math.round(l.P.reduce((a, p) => a + p[k], 0) / l.P.length * 4)).join(); if (!got.has(i)) got.set(i, []); got.get(i).push(l); } })); for (const l of got.get(0) ?? []) { const c = l.P[0]; this.solid.push([l, ...[...got].filter(([i]) => i).flatMap(([, q]) => q.filter((o) => Math.hypot(...sub(o.P[0], c)) < 0.15))]); } }
        else for (const r of rings) lay(r, (l) => this.ink.push({ ...l, w: s.kind === 'mesh' ? 0.25 : 0.5, c: s.contrast, small: true }));
      }
      this.slits(slits, im);
    }
  }
  /** Panels that use one row or column of the picture for their whole length: a border there runs all the way along them. */
  slits(list, { data, width: w, height: h }) {
    const kept = new Map(), got = [], P = this.car.P;
    for (const [t, u] of list) {
      const dx = Math.max(u[0], u[2], u[4]) - Math.min(u[0], u[2], u[4]), dy = Math.max(u[1], u[3], u[5]) - Math.min(u[1], u[3], u[5]), k = dx > dy ? 0 : 1; if (Math.max(dx, dy) < 1.5) continue;
      const fix = Math.min((k ? w : h) - 1, Math.max(0, Math.floor(u[1 - k]))), key = k * 1e6 + fix;
      if (!kept.has(key)) { // the borders along that row: where the colour is half way between its two sides, both sides of a thin line as one
        const n = k ? h : w, c = (i, j) => data[(k ? i * w + fix : fix * w + i) * 4 + j], B = [], out = []; let i = 1;
        const step = (i) => { let d = 0; for (let j = 0; j < 3; j++) { const e = c(i, j) - c(i - 1, j); if (Math.abs(e) > Math.abs(d)) d = e; } return d; };
        while (i < n) { const d = step(i); if (Math.abs(d) < 9) { i++; continue; } let e = i, s = 0, m = 0; while (e < n && e - i < 3) { const q = step(e); if (Math.abs(q) < 9 || q * d < 0) break; s += Math.abs(q) * e; m += Math.abs(q); e++; } B.push([s / m, m * Math.sign(d)]); i = e; }
        // a stripe lies between two borders that go opposite ways; of two stripes side by side the fainter one goes
        const S = B.map((a, j) => { const q = B[j + 1]; return q && q[0] - a[0] < 5.5 && q[1] * a[1] < 0 ? Math.min(Math.abs(a[1]), Math.abs(q[1])) : 0; }), keep = S.map((v, j) => v > 0 && v >= (S[j - 1] ?? 0) && v > (S[j + 1] ?? 0));
        B.forEach((a, j) => { if (keep[j]) out.push([(a[0] + B[j + 1][0]) / 2, 0]); else if (!S[j] && !S[j - 1]) out.push(a); }); kept.set(key, out);
      }
      const v = [u[k], u[2 + k], u[4 + k]], lo = Math.min(...v), hi = Math.max(...v);
      for (const [b] of kept.get(key)) { if (b <= lo || b >= hi) continue; const o = []; for (let i = 0; i < 3; i++) { const j = (i + 1) % 3; if ((v[i] - b) * (v[j] - b) >= 0) continue; const f = (b - v[i]) / (v[j] - v[i]); o.push([0, 1, 2].map((r) => P[t * 9 + i * 3 + r] + (P[t * 9 + j * 3 + r] - P[t * 9 + i * 3 + r]) * f)); } if (o.length === 2) got.push(...o); }
    }
    this.slit ??= []; this.slit.push(...this.join(got, () => { this.hard.push(false); this.pair.push(null); }));
  }
  /** The colour one sees at a place of a triangle. */
  colour(t, a, b, out) {
    const { car } = this, m = car.materials[car.M[t]], im = this.pictures[m.picture]; if (!im || isNaN(car.U[t * 6])) { out[0] = m.colour[0]; out[1] = m.colour[1]; out[2] = m.colour[2]; return out; }
    const U = car.U, u = U[t * 6] * (1 - a - b) + U[t * 6 + 2] * a + U[t * 6 + 4] * b, v = U[t * 6 + 1] * (1 - a - b) + U[t * 6 + 3] * a + U[t * 6 + 5] * b, x = Math.min(im.width - 1, Math.max(0, Math.floor(u * im.width))), y = Math.min(im.height - 1, Math.max(0, Math.floor(v * im.height))), i = (y * im.width + x) * 4;
    for (let k = 0; k < 3; k++) out[k] = im.data[i + k] * m.colour[k] / 255; return out;
  }
  /** The chosen edges joined into long lines. Where several meet, the two that run on straightest belong together. */
  chains(chosen) {
    const { V, E } = this, at = new Map(), D = chosen.map((e) => unit(sub(V[E[e][1]], V[E[e][0]]))), next = new Int32Array(chosen.length * 2).fill(-1);
    chosen.forEach((e, i) => { for (const q of [0, 1]) { const v = E[e][q]; if (!at.has(v)) at.set(v, []); at.get(v).push(i * 2 + q); } });
    for (const L of at.values()) {
      if (L.length < 2) continue; const O = L.map((s) => (s & 1 ? D[s >> 1].map((v) => -v) : D[s >> 1])), c = []; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const g = -dot(O[i], O[j]); if (g >= 0.64) c.push([g, i, j]); }
      c.sort((a, b) => b[0] - a[0]); const used = new Set(); for (const [, i, j] of c) if (!used.has(i) && !used.has(j)) { used.add(i).add(j); next[L[i]] = L[j]; next[L[j]] = L[i]; }
    }
    const done = new Uint8Array(chosen.length), out = [];
    const walk = (s) => { const r = []; while (next[s] >= 0) { const n = next[s], i = n >> 1; if (done[i]) break; done[i] = 1; s = n ^ 1; r.push(E[chosen[i]][s & 1], i); } return r; };
    for (let i = 0; i < chosen.length; i++) { if (done[i]) continue; done[i] = 1; const f = walk(i * 2 + 1), b = walk(i * 2), pts = [], es = []; for (let k = b.length - 2; k >= 0; k -= 2) { pts.push(b[k]); es.push(b[k + 1]); } pts.push(E[chosen[i]][0], E[chosen[i]][1]); es.push(i); for (let k = 0; k < f.length; k += 2) { pts.push(f[k]); es.push(f[k + 1]); } out.push({ pts, hard: es.filter((k) => this.hard[chosen[k]]).length > es.length / 2, slit: es.some((k) => this.isSlit?.has(chosen[k])) }); }
    return out;
  }
}

/** What one sees first at any place of a view: the triangles in small squares, each with its plane. */
class Sight {
  constructor(lines, V) {
    const { car, F } = lines, n = car.count, P = car.P, cell = this.cell = 0.025; this.lines = lines; this.V = V;
    const A = this.A = new Float64Array(n * 6), Z = this.Z = new Float64Array(n * 3); let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; const { r, u, d } = V;
    const box = new Float64Array(n * 4), near = new Float64Array(n);
    for (let t = 0; t < n; t++) {
      const p = t * 9, X = [0, 0, 0], Y = [0, 0, 0]; for (let k = 0; k < 3; k++) { const a = P[p + k * 3], b = P[p + k * 3 + 1], c = P[p + k * 3 + 2]; X[k] = a * r[0] + b * r[1] + c * r[2]; Y[k] = a * u[0] + b * u[1] + c * u[2]; Z[t * 3 + k] = a * d[0] + b * d[1] + c * d[2]; }
      box.set([Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y)], t * 4); near[t] = Math.min(Z[t * 3], Z[t * 3 + 1], Z[t * 3 + 2]);
      if (box[t * 4] < x0) x0 = box[t * 4]; if (box[t * 4 + 1] > x1) x1 = box[t * 4 + 1]; if (box[t * 4 + 2] < y0) y0 = box[t * 4 + 2]; if (box[t * 4 + 3] > y1) y1 = box[t * 4 + 3];
      const D = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0]); if (Math.abs(D) < 1e-9) { A[t * 6] = NaN; continue; }
      A.set([X[0], Y[0], (Y[2] - Y[0]) / D, -(X[2] - X[0]) / D, -(Y[1] - Y[0]) / D, (X[1] - X[0]) / D], t * 6);
    }
    this.box = [x0, y0, x1, y1]; const w = this.w = Math.ceil((x1 - x0) / cell) + 1, h = this.h = Math.ceil((y1 - y0) / cell) + 1, start = this.start = new Int32Array(w * h + 1), xs = [0, 0, 0], ys = [0, 0, 0];
    const each = (f) => { for (let t = 0; t < n; t++) { if (isNaN(A[t * 6])) continue; for (let k = 0; k < 3; k++) { const p = t * 9 + k * 3; xs[k] = (P[p] * r[0] + P[p + 1] * r[1] + P[p + 2] * r[2] - x0) / cell; ys[k] = (P[p] * u[0] + P[p + 1] * u[1] + P[p + 2] * u[2] - y0) / cell; } fill(xs, ys, w, h, (i, m) => { for (let k = 0; k < m; k++) f(i + k, t); }, 0.502); } };
    each((c) => start[c + 1]++); for (let i = 0; i < w * h; i++) start[i + 1] += start[i]; const put = start.slice(), list = this.list = new Int32Array(start[w * h]); each((c, t) => { list[put[c]++] = t; });
    for (let c = 0; c < w * h; c++) if (start[c + 1] - start[c] > 1) list.subarray(start[c], start[c + 1]).sort((a, b) => near[a] - near[b]);
    this.near = near; this.a = this.b = 0;
  }
  /** The first triangle at (x, y) or -1; its depth in .z, the place on it in .a and .b */
  look(x, y) {
    const { cell, box, w, h, A, Z, near, start, list } = this, i = Math.floor((x - box[0]) / cell), j = Math.floor((y - box[1]) / cell); this.z = Infinity; if (i < 0 || j < 0 || i >= w || j >= h) return -1;
    let best = Infinity, hit = -1; const c = j * w + i;
    for (let k = start[c]; k < start[c + 1]; k++) {
      const t = list[k]; if (near[t] > best) break; const q = t * 6, p = x - A[q], r = y - A[q + 1], a = p * A[q + 2] + r * A[q + 3], b = p * A[q + 4] + r * A[q + 5]; if (a < -1e-9 || b < -1e-9 || a + b > 1 + 1e-9) continue;
      const z = Z[t * 3] * (1 - a - b) + Z[t * 3 + 1] * a + Z[t * 3 + 2] * b; if (z < best) { best = z; hit = t; this.a = a; this.b = b; }
    }
    this.z = best; return hit;
  }
  /** The direction of the surface there, turned towards the one who looks. */
  normal(t, out) {
    const N = this.lines.car.N, a = this.a, b = this.b, d = this.V.d; for (let k = 0; k < 3; k++) out[k] = N[t * 9 + k] * (1 - a - b) + N[t * 9 + 3 + k] * a + N[t * 9 + 6 + k] * b;
    const l = Math.hypot(...out) * (out[0] * d[0] + out[1] * d[1] + out[2] * d[2] > 0 ? -1 : 1) || 1; out[0] /= l; out[1] /= l; out[2] /= l; return out;
  }
}

/** Remembers where lines were drawn, and which way they ran, so that nothing is drawn twice. */
class Drawn {
  constructor([x0, y0, x1, y1]) { this.c = 0.0035; this.x = x0 - 0.2; this.y = y0 - 0.2; this.w = Math.ceil((x1 - x0 + 0.4) / this.c); this.h = Math.ceil((y1 - y0 + 0.4) / this.c); this.B = new Uint16Array(this.w * this.h); }
  way(dx, dy) { return (Math.round(Math.atan2(dy, dx) * DEG / 20) + 18) % 9; }
  free(x, y, dx, dy, R) {
    const i = Math.round((x - this.x) / this.c), j = Math.round((y - this.y) / this.c), a = this.way(dx, dy), m = 1 << a | 1 << (a + 1) % 9 | 1 << (a + 8) % 9;
    for (let v = -R; v <= R; v++) { const y = j + v; if (y < 0 || y >= this.h) continue; for (let u = -R + Math.abs(v); u <= R - Math.abs(v); u++) if (this.B[y * this.w + i + u] & m) return false; } return true;
  }
  /** Whether any line lies within a few millimetres, whichever way it runs. */
  hit(x, y) { const i = Math.round((x - this.x) / this.c), j = Math.round((y - this.y) / this.c); return j >= 0 && j < this.h && this.B[j * this.w + i] > 0; }
  put(x, y, dx, dy) { const i = Math.round((x - this.x) / this.c), j = Math.round((y - this.y) / this.c); if (i >= 0 && j >= 0 && i < this.w && j < this.h) this.B[j * this.w + i] |= 1 << this.way(dx, dy); }
}
const stretches = (w, f) => { const o = []; for (let i = 0, a = -1; i <= w.length; i++) { const k = i < w.length && f(w[i], i); if (k && a < 0) a = i; if (!k && a >= 0) { o.push([a, i]); a = -1; } } return o; };

/** Everything one sees from one side: { lines: [[weight, curves]], solid: [[curves of a contour]], box } in metres. */
export function draw(L, V) {
  const { car, F, E, pair, hard } = L, n = car.count, face = new Int8Array(n), sight = new Sight(L, V), drawn = new Drawn(sight.box), edge = new Drawn(sight.box), inked = new Drawn(sight.box), lines = [];
  for (let t = 0; t < n; t++) { const f = F[t * 3] * V.d[0] + F[t * 3 + 1] * V.d[1] + F[t * 3 + 2] * V.d[2]; face[t] = f < -2e-3 ? -1 : f > 2e-3 ? 1 : 0; }
  L.isSlit ??= new Set(L.slit ?? []);
  const chosen = []; for (let e = 0; e < E.length; e++) if (hard[e] || L.isSlit.has(e) || (pair[e] && face[pair[e][0]] !== face[pair[e][1]])) chosen.push(e);
  for (const { curves, P } of contour(L, V, sight, chosen)) { lines.push([3, curves]); for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], dx = b[0] - a[0], dy = b[1] - a[1], m = Math.ceil(Math.hypot(dx, dy) / 0.002); for (let k = 0; k <= m; k++) { const x = a[0] + dx * k / (m || 1), y = a[1] + dy * k / (m || 1); edge.put(x, y, dx, dy); drawn.put(x, y, dx, dy); } } }
  const z = V.d, na = [0, 0, 0], nb = [0, 0, 0], ca = [0, 0, 0], cb = [0, 0, 0], work = [];
  /** How far behind the edge the face beside it lies, carried on to the edge itself. */
  const lean = (t, s, nx, ny) => { const f = t * 3, dn = F[f] * z[0] + F[f + 1] * z[1] + F[f + 2] * z[2], r = F[f] * V.r[0] + F[f + 1] * V.r[1] + F[f + 2] * V.r[2], u = F[f] * V.u[0] + F[f + 1] * V.u[1] + F[f + 2] * V.u[2], g = Math.abs(dn) < 0.004 ? 0 : -(r * nx + u * ny) / dn; lean.g = Math.min(Math.abs(g), 200) * GAP; return s * GAP * Math.max(-200, Math.min(200, g)); };
  for (const c of L.chains(chosen)) {
    let P = c.pts.map((i) => L.V[i]);
    if (P.length > 2) { const keep = P.filter((p, i) => !i || i === P.length - 1 || dot(unit(sub(p, P[i - 1])), unit(sub(P[i + 1], p))) < 0.99999); P = keep; } // points in the middle of a straight side only disturb the curve
    const curves = round(P).map((b) => b.map((p) => flat(V, p))), s = { bez: [], bi: [], t: [], w: [], x: [], y: [], dx: [], dy: [], paint: [], pane: [], rim: [], open: [], seen0: [] }; let any = false, tint = false, panes = false;
    for (let i = 0; i + 1 < P.length; i++) {
      const a = flat(V, P[i]), b = flat(V, P[i + 1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l <= 1e-3) continue;
      const m = Math.min(5000, Math.max(3, Math.ceil(l / 0.004))), dx = (b[0] - a[0]) / l, dy = (b[1] - a[1]) / l, nx = -dy, ny = dx, z0 = dot(P[i], z), z1 = dot(P[i + 1], z), j = s.bez.length; s.bez.push(curves[i]);
      for (let k = 0; k < m; k++) {
        const t = (k + 0.5) / m, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t, dep = z0 + (z1 - z0) * t; let w = 0, tinted = 0, pane = 0, rim = 0, open = 0;
        s.bi.push(j); s.t.push(t); s.x.push(x); s.y.push(y); s.dx.push(dx); s.dy.push(dy);
        sight.look(x, y); const first = sight.z;
        if (dep <= first + 0.35) {
          const p = sight.look(x + nx * GAP, y + ny * GAP); let y1 = 1e6, g1 = 0, y2 = 1e6, g2 = 0; if (p >= 0) { y1 = sight.z - lean(p, 1, nx, ny); g1 = lean.g; sight.normal(p, na); L.colour(p, sight.a, sight.b, ca); }
          const q = sight.look(x - nx * GAP, y - ny * GAP); if (q >= 0) { y2 = sight.z - lean(q, -1, nx, ny); g2 = lean.g; sight.normal(q, nb); L.colour(q, sight.a, sight.b, cb); }
          const e1 = Math.abs(y1 - dep), e2 = Math.abs(y2 - dep), slack = 0.4 * (e1 < e2 ? g1 : g2), seen = dep <= first + 0.0035 || (Math.min(e1, e2) < 0.0035 + slack && dep <= Math.max(y1, y2) + 0.0035 + slack);
          if (seen && Math.min(e1, e2) < 0.006 + slack && (p >= 0 || q >= 0)) {
            const miss = p < 0 || q < 0, jump = Math.abs(y1 - y2);
            open = 1;
            if (miss) rim = 1; // the outline is drawn on its own, as one line
            else {
              const turn = Math.acos(Math.min(1, Math.max(-1, dot(na, nb)))) * DEG, mp = car.M[p], mq = car.M[q], hue = Math.max(Math.abs(ca[0] - cb[0]), Math.abs(ca[1] - cb[1]), Math.abs(ca[2] - cb[2])), shape = jump > 0.006 || turn > (L.turned[mp] ? 40 : 24), step = mp !== mq ? 6 : 12;
              if ((L.pane[mp] || L.pane[mq]) && jump < 0.06) { if (shape || hue > 12) pane = 1; if (hue > 12) tinted = hue; } // a window: its rubbers are drawn from the paint
              else if (shape) w = jump > 0.03 || turn > 40 ? 2 : 1;
              else if (hue > step) tinted = hue;
              else if (c.slit) tinted = 40; // a thin line has the same colour on both sides
            }
          }
        }
        s.w.push(w); s.paint.push(tinted); s.pane.push(pane); s.rim.push(rim); s.open.push(open); s.seen0.push(dep <= first + 0.0035); any ||= w > 0; tint ||= tinted > 0; panes ||= pane > 0;
      }
    }
    if (any || tint || panes) work.push({ ...s, any, tint, panes, hard: c.hard, slit: c.slit, pole: c.pts.every((i) => L.poles?.has(i)), rank: s.w.reduce((a, v) => a + (v ? 1 : 0), 0) });
  }

  /** The rounded corner of a painted frame whose straight sides the model has drawn already: from side to side, or nothing. */
  const corner = (s, a, b, x, y) => {
    if (!s.l?.thin || s.l.small || y - x < 4 || y - x > 60) return null; const i = Math.max(a, a + x - 7), j = Math.min(b - 1, a + y + 6), l = Math.hypot(s.dx[i], s.dy[i]) * Math.hypot(s.dx[j], s.dy[j]) || 1; if ((s.dx[i] * s.dx[j] + s.dy[i] * s.dy[j]) / l > 0.75) return null;
    const near = (k) => !drawn.free(s.x[k], s.y[k], s.dx[k], s.dy[k], 1), by = (k) => [-4, -2, 0, 2, 4].some((u) => [-4, -2, 0, 2, 4].some((v) => drawn.hit(s.x[k] + u * 0.0035, s.y[k] + v * 0.0035))); if ((!x && !by(a)) || (y >= b - a && !by(b - 1))) return null;
    const z = a + ((x + y) >> 1); for (let u = -6; u < 7; u += 1) for (let v = -6; v < 7; v += 1) if (u * u + v * v < 37 && drawn.hit(s.x[z] + u * 0.0035, s.y[z] + v * 0.0035)) return null; // beside another line all the way
    while (x > 0 && !near(a + x)) x--; while (y < b - a && !near(a + y - 1)) y++; return [x, y];
  };
  /** Keeps what isn't drawn yet of a row of points, and turns it into lines. make(a, b): the curves from point a to b. */
  const emit = (s, w, R, { short = 0, gap = 0, least = 2, rest = 0 } = {}, make) => {
    if (gap) for (const [a, b] of stretches(w, (v) => !v)) if (a && b < w.length && b - a <= gap) w.fill(Math.min(w[a - 1], w[b]), a, b); // soft contours flicker from facet to facet
    const seen = stretches(w, (v) => v > 0); if (!seen.length) return; const was = w.slice();
    for (const [a, b] of seen) { // a line that mostly follows one already drawn goes, one that only touches it stays whole
      const free = []; let n = 0; for (let i = a; i < b; i++) { const f = drawn.free(s.x[i], s.y[i], s.dx[i], s.dy[i], R) && inked.free(s.x[i], s.y[i], s.dx[i], s.dy[i], s.l ? Math.min(R, 2) : R) && edge.free(s.x[i], s.y[i], s.dx[i], s.dy[i], 3); free.push(f); n += f; }
      if (n > 0.6 * (b - a)) continue;
      const long = stretches(free, (f) => f).map(([x, y]) => (y - x >= Math.max(12, Math.min(rest * (b - a), 60)) ? [x, y] : corner(s, a, b, x, y))).filter(Boolean); for (let i = a; i < b; i++) if (!long.some(([x, y]) => i - a >= x && i - a < y)) w[i] = 0;
    }
    for (const [a, b] of stretches(w, (v) => !v)) if (a && b < w.length && b - a <= 2 && was[a] && was[b - 1]) w.fill(w[a - 1], a, b);
    for (const v of [1, 2, 3]) for (const [a, b] of stretches(w, (q) => q === v)) if (b - a < 6) w.fill(Math.max(a ? w[a - 1] : 0, b < w.length ? w[b] : 0) || v, a, b);
    for (const [a, b] of stretches(w, (v) => v === 1 || v === 2)) { let two = 0; for (let i = a; i < b; i++) two += w[i] === 2; w.fill(two > 0.4 * (b - a) ? 2 : 1, a, b); }
    // a line that runs into the outline goes all the way, and doesn't stop a little before it
    for (const [a, b] of stretches(w, (v) => v > 0)) for (const [from, by] of [[a, -1], [b - 1, 1]]) { let i = from + by, n = 0; for (; n < 60 && i >= 0 && i < w.length && !w[i] && (s.open ? s.open[i] : was[i]); i += by, n++) if (edge.hit(s.x[i], s.y[i])) { for (let k = from + by; k !== i + by; k += by) w[k] = w[from]; break; } }
    for (const v of [3, 2, 1, 0.5, 0.25]) for (const [a, b] of stretches(w, (q) => q === v)) {
      if (b - a < least) continue; if (short) { let l = 0; for (let i = a + 1; i < b; i++) l += Math.hypot(s.x[i] - s.x[i - 1], s.y[i] - s.y[i - 1]); if (l < short) continue; }
      for (let i = a; i < b; i++) (s.l ? inked : drawn).put(s.x[i], s.y[i], s.dx[i], s.dy[i]); const c = make(a, b); if (c.length) lines.push([v, c, s.l ? [s.l.P[a], s.l.P[b - 1]] : null, (b - a) / w.length, s.l && !s.l.small]);
    }
  };
  const along = (s) => (a, b) => { // the curves of an edge between two of its points
    const out = [], count = new Map(); for (const j of s.bi) count.set(j, (count.get(j) ?? 0) + 1);
    for (let j = s.bi[a]; j <= s.bi[b - 1]; j++) { const half = 0.5 / count.get(j); let t0 = 0, t1 = 1; if (j === s.bi[a] && s.t[a] > 1.6 * half) t0 = s.t[a] - half; if (j === s.bi[b - 1] && s.t[b - 1] < 1 - 1.6 * half) t1 = s.t[b - 1] + half; if (t1 - t0 > 1e-4) out.push(cut(s.bez[j], t0, t1)); } return out;
  };
  work.sort((a, b) => b.rank - a.rank);
  for (const s of work) if (s.any && s.hard) for (const [i, j] of stretches(s.w, (v) => !v)) { // an edge that flattens out in the middle and comes up again goes all the way
    if (!i || j === s.w.length || j - i > 400) continue; const u = [s.dx[i - 1], s.dy[i - 1]]; let on = true; for (let k = i; on && k <= j; k++) on = s.dx[k] * u[0] + s.dy[k] * u[1] > 0.995 && (k === j || s.open[k] || !s.seen0[k]); if (!on) continue; for (let k = i; k < j; k++) if (s.open[k]) s.w[k] = 1; if (s.w.filter((v) => v === 2).length < 0.7 * s.w.length) s.w.forEach((v, k) => { if (v) s.w[k] = 1; });
  }
  for (const s of work) if (s.any && s.hard) emit(s, s.w, 2, { short: 0.012 }, along(s));
  for (const s of work) if (s.any && !s.hard) emit(s, s.w, 3, { short: 0.012, gap: 14 }, along(s));

  // ---------------- what is painted, or only a border between two colours of the model
  const shape = lines.length, tints = [];
  for (const s of work) if (s.tint) { const w = s.paint.map((v) => (v ? 1 : 0)), c = s.paint.filter((v) => v).sort((a, b) => a - b); tints.push({ s, w, c: c[c.length >> 1], n: c.length }); }
  const ink = L.ink.map((l) => see(L, V, sight, l)).filter(Boolean);
  ink.sort((a, b) => b.l.w - a.l.w || (b.l.thin ? 1 : 0) - (a.l.thin ? 1 : 0) || (b.l.thin ? Math.round((b.l.c - a.l.c) / 6) : 0) || b.seen - a.seen);
  const ribs = []; // long parallel lines, such as the ribs of a roof, never stand closer than one can tell them apart
  const crowded = (s) => {
    const n = s.x.length - 1; if (!s.l.thin || s.l.small || Math.hypot(...sub(s.l.P[0], s.l.P[n])) < 2.5) return false; const h = unit([s.x[n] - s.x[0], s.y[n] - s.y[0]]); if (h[0] < 0) { h[0] = -h[0]; h[1] = -h[1]; } const o = s.y[0] * h[0] - s.x[0] * h[1], at = (i) => s.x[i] * h[0] + s.y[i] * h[1];
    for (let i = 0; i <= n; i++) if (s.w[i] && ribs.some((r) => Math.abs(r[3] - h[1]) < 0.01 && Math.abs(o - r[0]) < 0.026 && at(i) > r[1] - 0.01 && at(i) < r[2] + 0.01)) s.w[i] = 0; // only where the two run side by side
    for (const [a, b] of stretches(s.w, (v) => v > 0)) { if (b - a < 8) { s.w.fill(0, a, b); continue; } ribs.push([o, Math.min(at(a), at(b - 1)), Math.max(at(a), at(b - 1)), h[1]]); }
    return false;
  };
  const drawInk = (s) => crowded(s) || emit(s, s.w, s.l.small ? 1 : 4, { short: s.l.small ? 0.004 : 0.03, gap: 3, rest: 0.25 }, (a, b) => { const R = []; for (let i = a; i < b; i++) R.push([s.x[i], s.y[i]]); if (s.closed && b - a === s.w.length) R.push(R[0]); return trace(s.bulge ? soften(R, 0.022, 130) : R, 0.005, s.l.small ? 0.0009 : 0.0013); });
  const drawTint = ({ s, w, c }) => emit(s, w.map((v) => (v ? (c > 90 ? 1 : 0.5) : 0)), 4, { short: 0.02, gap: 2 }, along(s));
  tints.sort((a, b) => b.n - a.n);
  for (const s of ink) if (s.l.w === 1) drawInk(s);
  for (const t of tints) if (t.c > 90) drawTint(t);
  for (const s of ink) if (s.l.w !== 1 && !s.l.small) drawInk(s);
  for (const t of tints) if (t.c <= 90) drawTint(t);
  for (const s of ink) if (s.l.small) drawInk(s);
  const seen = lines.length; for (const s of work) if (s.panes) emit(s, s.pane, 7, { short: 0.15 }, along(s)); for (let i = seen; i < lines.length; i++) lines[i][4] = true; // window edges that the paint left without a line
  mend(lines, shape); loose(lines);

  const solid = [];
  for (const rings of L.solid) { const s = rings.map((l) => see(L, V, sight, { ...l, w: 1 }, -0.25, 0.006)); if (s[0] && s[0].seen > 0.95 * s[0].w.length) solid.push(s.filter(Boolean).map((q) => trace([...q.x.map((x, i) => [x, q.y[i]]), [q.x[0], q.y[0]]], 0.004, 0.0006))); }
  return { lines, solid, box: sight.box };
}
/** A painted line in this view: its points on paper and which of them one sees. */
function see(L, V, sight, l, least = -0.15, slack = 0.0045) {
  const n = l.P.length, s = { l, x: [], y: [], dx: [], dy: [], w: [], seen: 0 }, F = L.F, d = V.d; let any = false;
  const facing = (i) => { const t = l.F[i], f = (t < 0 ? -1 - t : t) * 3, v = F[f] * d[0] + F[f + 1] * d[1] + F[f + 2] * d[2]; return t < 0 ? -Math.abs(v) : v; }; // the front of a face points to the outside; a pane may have two fronts
  for (let i = 0; i < n; i++) if (facing(i) < least) { any = true; break; }
  if (!any) return null;
  for (let i = 0; i < n; i++) {
    const p = l.P[i], [x, y] = flat(V, p), front = facing(i); let w = 0;
    if (front < least) { sight.look(x, y); if (dot(p, d) <= sight.z + slack) { w = l.w; s.seen++; } } s.x.push(x); s.y.push(y); s.w.push(w);
  }
  if (!s.seen) return null; s.closed = n > 8 && Math.hypot(...sub(l.P[0], l.P[n - 1])) < 0.008;
  // a long line over a nose changes its way a little from facet to facet of the model, which the real one doesn't
  if (l.thin && !l.small && n > 60) { let most = 1, far = 0; const g = (i) => { const t = l.F[i], f = (t < 0 ? -1 - t : t) * 3; return [F[f], F[f + 1], F[f + 2]]; }, at = [0, n >> 1, n - 1].map(g); for (let i = 0; i < n; i += 4) for (const k of at) most = Math.min(most, dot(k, g(i))); for (let i = 4; i < n; i += 4) far += Math.hypot(...sub(l.P[i], l.P[i - 4])); s.bulge = most < 0.87 && far > 0.8 && Math.hypot(...sub(l.P[0], l.P[n - 1])) > 0.55 * far; }
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 2), b = Math.min(n - 1, i + 2); s.dx.push(s.x[b] - s.x[a]); s.dy.push(s.y[b] - s.y[a]); }
  return s;
}
/** The outline of the car and of the gaps one can see through: round each of them in one go on a fine raster, then exactly along the edges of the model. */
function contour(L, V, sight, chosen) {
  const [x0, y0, x1, y1] = sight.box, c = 0.004, w = Math.ceil((x1 - x0) / c) + 5, h = Math.ceil((y1 - y0) / c) + 5, F = new Float32Array(w * h).fill(-1), P = L.car.P, xs = [0, 0, 0], ys = [0, 0, 0], out = [];
  for (let t = 0; t < L.car.count; t++) { for (let k = 0; k < 3; k++) { const q = flat(V, [P[t * 9 + k * 3], P[t * 9 + k * 3 + 1], P[t * 9 + k * 3 + 2]]); xs[k] = (q[0] - x0) / c + 2; ys[k] = (q[1] - y0) / c + 2; } fill(xs, ys, w, h, (i, m) => F.fill(1, i, i + m), 0.02); }
  const cell = 0.05, grid = new Map(), E = chosen.map((e) => [flat(V, L.V[L.E[e][0]]), flat(V, L.V[L.E[e][1]])]); // the edges, by where they are
  E.forEach(([a, b], i) => { const m = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / cell * 2) + 1; let was = null; for (let k = 0; k <= m; k++) { const q = `${Math.floor((a[0] + (b[0] - a[0]) * k / m) / cell)},${Math.floor((a[1] + (b[1] - a[1]) * k / m) / cell)}`; if (q === was) continue; was = q; if (!grid.has(q)) grid.set(q, []); grid.get(q).push(i); } });
  const off = (i, x, y) => { const [a, b] = E[i], dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy; if (l < 1e-10) return 1; const t = Math.min(1, Math.max(0, ((x - a[0]) * dx + (y - a[1]) * dy) / l)); return Math.hypot(a[0] + dx * t - x, a[1] + dy * t - y); };
  for (const r of march(F, w, h)) {
    let area = 0; for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length]; area += a[0] * b[1] - a[1] * b[0]; } if (Math.abs(area) / 2 * c * c < 3e-4) continue;
    const n = r.length, Q = r.map(([x, y]) => [x0 + (x - 1.5) * c, y0 + (y - 1.5) * c]), R = Q.map((p, i) => { // along the normal, to where the car ends
      const a = Q[(i + n - 2) % n], b = Q[(i + 2) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (b[1] - a[1]) / l, ny = -(b[0] - a[0]) / l, on = (k) => sight.look(p[0] + nx * k, p[1] + ny * k) >= 0; let lo = -0.006, hi = 0.006; const A = on(lo); if (A === on(hi)) return null;
      for (let j = 0; j < 12; j++) { const m = (lo + hi) / 2; if (on(m) === A) lo = m; else hi = m; } const k = (lo + hi) / 2; return [p[0] + nx * k, p[1] + ny * k, b[0] - a[0], b[1] - a[1], l];
    });
    // which edge each place lies on; the same one as the place before, if it can be
    const own = []; let now = -1; for (const p of R) {
      if (!p) { own.push(-2); continue; } if (now >= 0 && off(now, p[0], p[1]) < 3e-4) { own.push(now); continue; }
      let best = 4e-4, hit = -1; for (const i of grid.get(`${Math.floor(p[0] / cell)},${Math.floor(p[1] / cell)}`) ?? []) { const d = off(i, p[0], p[1]); if (d >= 4e-4) continue; const [a, b] = E[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), turn = 1 - Math.abs((b[0] - a[0]) * p[2] + (b[1] - a[1]) * p[3]) / (l * p[4] || 1), score = d + turn * 3e-4; if (turn < 0.5 && score < best) { best = score; hit = i; } }
      own.push(now = hit);
    }
    const runs = []; own.forEach((e, i) => { if (e === -2) return; const last = runs.at(-1); if (last && e >= 0 && last.e === e) last.b = i; else runs.push({ e, a: i, b: i }); });
    if (runs.length > 2 && runs[0].e >= 0 && runs[0].e === runs.at(-1).e) { runs[0].a = runs.pop().a; }
    if (runs.length < 2) continue; const C = [], sharp = new Set(), m = runs.length, corner = (p, s) => { const q = C.at(-1); if (q && Math.hypot(p[0] - q[0], p[1] - q[1]) < 4e-4) { if (s) sharp.add(C.length - 1); return; } if (s) sharp.add(C.length); C.push(p); };
    for (let k = 0; k < m; k++) { // where one edge gives way to the next
      const f = runs[k], g = runs[(k + 1) % m], p = R[f.b], q = R[g.a]; if (f.e < 0) { corner([p[0], p[1]]); continue; } if (g.e < 0) { corner([p[0], p[1]]); continue; }
      const [a, b] = E[f.e], [d, e] = E[g.e], ends = [[a, d], [a, e], [b, d], [b, e]].map(([u, v]) => [Math.hypot(u[0] - v[0], u[1] - v[1]), u]).filter(([l, u]) => l < 5e-4 && Math.hypot(u[0] - p[0], u[1] - p[1]) < 0.02).sort((u, v) => u[0] - v[0])[0]; if (ends) { corner(ends[1]); continue; }
      const u = [b[0] - a[0], b[1] - a[1]], v = [e[0] - d[0], e[1] - d[1]], x = u[0] * v[1] - u[1] * v[0], t = x ? ((d[0] - a[0]) * v[1] - (d[1] - a[1]) * v[0]) / x : 0, at = [a[0] + u[0] * t, a[1] + u[1] * t], mid = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; if (Math.abs(x) < 0.02 * Math.hypot(...u) * Math.hypot(...v)) { if (off(g.e, p[0], p[1]) > 6e-4) { corner([p[0], p[1]], true); corner([q[0], q[1]], true); } continue; }
      if (Math.hypot(at[0] - mid[0], at[1] - mid[1]) < 0.016) corner(at, true); else { corner([p[0], p[1]], true); corner([q[0], q[1]], true); }
    }
    for (let i = 0; C.length > 8 && i < C.length; i++) { // a burr of a few millimetres on a side that goes on straight, as where two panels meet
      const g = (k) => C[(i + k + C.length) % C.length], [a, b, p, d, e] = [-2, -1, 0, 1, 2].map(g), l = Math.hypot(d[0] - b[0], d[1] - b[1]); if (l < 1e-4 || l > 0.03 || Math.abs((p[0] - b[0]) * (d[1] - b[1]) - (p[1] - b[1]) * (d[0] - b[0])) / l > 0.008) continue;
      const u = unit([b[0] - a[0], b[1] - a[1]]), v = unit([e[0] - d[0], e[1] - d[1]]), x = unit([p[0] - b[0], p[1] - b[1]]), y = unit([d[0] - p[0], d[1] - p[1]]); if (x[0] * y[0] + x[1] * y[1] > 0.3 || (u[0] * v[0] + u[1] * v[1] < 0.9 && !(Math.hypot(b[0] - a[0], b[1] - a[1]) < 0.003))) continue;
      const keep = new Set([...sharp].filter((k) => k !== i).map((k) => (k > i ? k - 1 : k))); sharp.clear(); for (const k of keep) sharp.add(k); C.splice(i, 1); i--;
    }
    if (C.length < 3) continue; let K = C, S = sharp; const same = K.map((p, i) => { const a = K[(i + K.length - 1) % K.length], b = K[(i + 1) % K.length], u = unit([p[0] - a[0], p[1] - a[1]]), v = unit([b[0] - p[0], b[1] - p[1]]); return u[0] * v[0] + u[1] * v[1] > 0.99999; }); // no points in the middle of a straight side
    if (same.some(Boolean)) { const keep = K.map((_, i) => i).filter((i) => !same[i]); S = new Set(keep.map((i, k) => (sharp.has(i) ? k : -1)).filter((k) => k >= 0)); K = keep.map((i) => K[i]); } if (K.length < 3) continue; K.push(K[0]); out.push({ P: K, curves: round(K, 48, 0.022, S) });
  }
  return out;
}
/** Closes the short breaks where a painted line passes from one facet of a curved side to the next. */
function mend(lines, from, gap = 0.05) {
  const ends = [], box = new Map(), key = (x, y) => Math.floor(x / gap) * 1e5 + Math.floor(y / gap), pairs = [];
  for (let i = from; i < lines.length; i++) { const [w, c] = lines[i]; if (w !== 0.5 && w !== 1) continue; const a = c[0], b = c.at(-1), space = lines[i][2]; if (!space) continue; if (Math.hypot(a[0][0] - b[3][0], a[0][1] - b[3][1]) < 0.004) continue; ends.push({ i, p: a[0], d: unit(sub(a[0], a[1])), s: space[0] }, { i, p: b[3], d: unit(sub(b[3], b[2])), s: space[1] }); }
  ends.forEach((e, k) => { const q = key(...e.p); if (!box.has(q)) box.set(q, []); box.get(q).push(k); });
  ends.forEach((e, k) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const j of box.get(key(e.p[0] + a * gap, e.p[1] + b * gap)) ?? []) if (j > k) { const c = sub(ends[j].p, e.p), l = Math.hypot(...c); if (l < gap && l > 0.0025 && Math.hypot(...sub(ends[j].s, e.s)) < 2.5 * l + 0.004) pairs.push([l, k, j, c]); } });
  const met = (k) => { const e = ends[k]; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const j of box.get(key(e.p[0] + a * gap, e.p[1] + b * gap)) ?? []) if (ends[j].i !== e.i && Math.hypot(ends[j].p[0] - e.p[0], ends[j].p[1] - e.p[1]) < 0.007 && Math.abs(dot(ends[j].d, e.d)) < 0.6) return true; return false; }; // the corner of a frame is no break
  const used = new Set(), X = (a, b) => a[0] * b[1] - a[1] * b[0];
  for (const [l, k, j, c] of pairs.sort((a, b) => a[0] - b[0])) {
    const a = ends[k], b = ends[j], h = c.map((v) => v / l); if (used.has(k) || used.has(j) || met(k) || met(j) || (a.i === b.i && lines[a.i][1].length < 4) || lines[a.i][0] !== lines[b.i][0]) continue;
    if (Math.abs(X(a.d, h) - X(h, b.d.map((v) => -v))) > 0.4 || dot(a.d, h) < 0.8 || -dot(b.d, h) < 0.8) continue; // one bend, not a step to a neighbour
    used.add(k).add(j); lines.push([lines[a.i][0], [[a.p, a.p.map((v, i) => v + a.d[i] * l / 3), b.p.map((v, i) => v + b.d[i] * l / 3), b.p]]]);
  }
}

/** Takes out the odd bits that are left of lines seen at a flat angle: short, and either joined to nothing or right beside the outline. */
function loose(lines) {
  const cell = 0.05, grid = new Map(), key = (x, y) => Math.floor(x / cell) * 1e5 + Math.floor(y / cell), at = (c, t) => { const u = 1 - t, [p, q, r, s] = c; return [0, 1].map((k) => u * u * u * p[k] + 3 * u * u * t * q[k] + 3 * u * t * t * r[k] + t * t * t * s[k]); };
  const rows = lines.map(([, C], i) => { const P = []; let l = 0; for (const c of C) { const d = Math.hypot(c[3][0] - c[0][0], c[3][1] - c[0][1]), m = Math.max(1, Math.ceil(d / 0.01)); l += d; for (let k = P.length ? 1 : 0; k <= m; k++) P.push(at(c, k / m)); } for (const p of P) { const q = key(...p); if (!grid.has(q)) grid.set(q, []); grid.get(q).push([i, p]); } return { P, l }; });
  const weight = lines.map((l) => l[0]), near = (p, i, r, only) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const [j, q] of grid.get(key(p[0] + a * cell, p[1] + b * cell)) ?? []) if (j !== i && (!only || only(j)) && Math.hypot(q[0] - p[0], q[1] - p[1]) < r) return true; return false; };
  for (let i = lines.length - 1; i >= 0; i--) {
    const { P, l } = rows[i], [w, , , share = 1, ink] = lines[i]; if (w === 3 || w === 0.25 || l > 0.5 || (share > 0.7 && !ink)) continue;
    const outline = (j) => weight[j] === 3, ends = [P[0], P.at(-1)].map((p) => near(p, i, 0.009)), along = (r) => P.filter((p) => near(p, i, r, outline)).length / P.length, free = !ends[0] || !ends[1];
    const odd = share < 0.7 && ((l < 0.25 && !ends[0] && !ends[1]) || (free && along(0.05) > 0.8) || along(ink || (share < 0.1 && ![P[0], P.at(-1)].some((p) => near(p, i, 0.014, (j) => weight[j] !== 3))) ? 0.032 : 0.018) > 0.9), twice = ink && l < 0.4 && free && P.every((p) => near(p, i, 0.032, (j) => weight[j] > w)); if (odd || twice) lines.splice(i, 1);
  }
}
