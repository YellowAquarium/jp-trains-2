// Smooth curves from corner points. A curve is a cubic Bezier: four points of two or three numbers each.
export const sub = (a, b) => a.map((v, i) => v - b[i]);
export const dot = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; };
export const unit = (a) => { const l = Math.max(Math.hypot(...a), 1e-12); return a.map((v) => v / l); };
const add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), angle = (a, b) => Math.acos(Math.min(1, Math.max(-1, dot(a, b)))), DEG = 180 / Math.PI;
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** One curve for each side of a many-sided line: true arcs where its points lie on one, straight where they are straight. Closed when the first point is the last. sharp: numbers of points that stay corners. */
export function round(P, corner = 48, bulge = 0.022, sharp = null) {
  const n = P.length - 1, closed = n > 2 && Math.hypot(...sub(P[0], P[n])) < 1e-6, E = [], L = [], d = [];
  for (let i = 0; i < n; i++) { E.push(sub(P[i + 1], P[i])); L.push(Math.hypot(...E[i])); d.push(unit(E[i])); }
  if (closed && n >= 8 && !sharp?.size) { // a full circle
    const c = P[0].map((_, k) => { let s = 0; for (let i = 0; i < n; i++) s += P[i][k]; return s / n; }), r = P.slice(0, n).map((p) => Math.hypot(...sub(p, c))), mean = r.reduce((a, b) => a + b) / n;
    if (Math.max(...r) - Math.min(...r) < 0.02 * mean && Math.max(...L) < mean) {
      const Q = P.map((p) => sub(p, c)); let t;
      if (c.length === 3) { const u = unit(cross(Q[0], Q[1])); t = Q.map((q) => unit(cross(u, q))); } else { const s = Math.sign(Q[0][0] * Q[1][1] - Q[0][1] * Q[1][0]); t = Q.map((q) => unit([-q[1] * s, q[0] * s])); }
      return arcs(P, t.slice(0, n), t.slice(1), L);
    }
  }
  const from = d.slice(), to = d.slice();
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const j = (i + 1) % n, a = angle(d[i], d[j]) * DEG;
    if (a < 0.5 || a > corner || sharp?.has(j)) continue;
    if (Math.min(L[i], L[j]) * Math.tan(a / 2 / DEG) / 4 > bulge) continue;
    const t = L[i] > 2.2 * L[j] ? d[i] : L[j] > 2.2 * L[i] ? d[j] : unit(add(d[i].map((v) => v * L[j]), d[j], L[i]));
    to[i] = from[j] = t;
  }
  return arcs(P, from, to, L);
}
function arcs(P, from, to, L) {
  return L.map((l, i) => { const a = angle(from[i], to[i]), h = a < 1e-3 ? l / 3 : 4 / 3 * Math.tan(a / 4) * l / (2 * Math.sin(a / 2)); return [P[i], add(P[i], from[i], h), add(P[i + 1], to[i], -h), P[i + 1]]; });
}
export const at = (b, t) => { const s = 1 - t, w = [s * s * s, 3 * t * s * s, 3 * t * t * s, t * t * t]; return b[0].map((_, k) => w[0] * b[0][k] + w[1] * b[1][k] + w[2] * b[2][k] + w[3] * b[3][k]); };
/** The stretch from t0 to t1 of one curve. */
export function cut(b, t0, t1) {
  const split = (c, t) => { const mix = (p, q) => p.map((v, i) => v * (1 - t) + q[i] * t), a = mix(c[0], c[1]), m = mix(c[1], c[2]), e = mix(c[2], c[3]), f = mix(a, m), g = mix(m, e), h = mix(f, g); return [[c[0], a, f, h], [h, g, e, c[3]]]; };
  if (t1 < 1) b = split(b, t1)[0];
  if (t0 > 0) b = split(b, t0 / t1)[1];
  return b;
}
export const line = (a, b) => [a, add(a, sub(b, a), 1 / 3), add(b, sub(b, a), -1 / 3), b];

// ---------------------------------------------------------------- a dense row of points, as traced from a picture
/** The points of P that it needs so that none of the others lies further than `tol` from the line. */
export function thin(P, tol, first = 0, last = P.length - 1) {
  const keep = new Uint8Array(P.length), todo = [[first, last]]; keep[first] = keep[last] = 1;
  while (todo.length) {
    const [a, b] = todo.pop(), [x0, y0] = P[a], dx = P[b][0] - x0, dy = P[b][1] - y0, l = Math.hypot(dx, dy); let far = tol, k = -1;
    for (let i = a + 1; i < b; i++) { const x = P[i][0] - x0, y = P[i][1] - y0, d = l > 1e-9 ? Math.abs(x * dy - y * dx) / l : Math.hypot(x, y); if (d > far) { far = d; k = i; } }
    if (k > 0) { keep[k] = 1; todo.push([a, k], [k, b]); }
  }
  const out = []; for (let i = first; i <= last; i++) if (keep[i]) out.push(i); return out;
}
/** Curves through a dense row of 2D points: its straight stretches become lines, two that meet get a sharp corner, and the bends between them are fitted. `step`: about how far apart the points are. */
export function trace(P, step, tol) {
  const n = P.length, closed = n > 6 && Math.hypot(P[0][0] - P[n - 1][0], P[0][1] - P[n - 1][1]) < step * 0.01;
  if (n < 3) return n === 2 ? [line(P[0], P[1])] : [];
  let Q = P;
  if (closed) { // start in the middle of the longest straight stretch
    const k = thin(P, tol, 0, n - 1), m = k.map((a, i) => [i ? Math.hypot(P[a][0] - P[k[i - 1]][0], P[a][1] - P[k[i - 1]][1]) : 0, i]).reduce((a, b) => (b[0] > a[0] ? b : a))[1], s = (k[m - 1] + k[m]) >> 1;
    Q = [...P.slice(s, n - 1), ...P.slice(0, s + 1)];
  }
  const keep = thin(Q, tol), straight = [];
  for (let i = 1; i < keep.length; i++) {
    const a = keep[i - 1], b = keep[i], l = Math.hypot(Q[b][0] - Q[a][0], Q[b][1] - Q[a][1]);
    if (l < step * 7 && keep.length > 2) continue;
    if (l < step * 60 && keep.length > 2 && b - a > 5) { // a piece of a bend bulges to one side, however little
      let mid = 0, out = 0, m = 0, o = 0; const third = (b - a) / 3; for (let k = a; k <= b; k++) { const d = ((Q[k][0] - Q[a][0]) * (Q[b][1] - Q[a][1]) - (Q[k][1] - Q[a][1]) * (Q[b][0] - Q[a][0])) / l; if (k > a + third && k < b - third) { mid += d; m++; } else { out += d; o++; } }
      if (m && Math.abs(mid / m - out / o) > tol * 0.3) continue;
    }
    const c = b - a > 8 ? Math.min(3, (b - a) >> 2) : 0; let sx = 0, sy = 0, xx = 0, xy = 0, yy = 0, m = 0; // the best line, without the ends, which bend into the corners
    for (let k = a + c; k <= b - c; k++) { sx += Q[k][0]; sy += Q[k][1]; m++; }
    sx /= m; sy /= m;
    for (let k = a + c; k <= b - c; k++) { const x = Q[k][0] - sx, y = Q[k][1] - sy; xx += x * x; xy += x * y; yy += y * y; }
    const w = Math.atan2(2 * xy, xx - yy) / 2; let d = [Math.cos(w), Math.sin(w)];
    if (d[0] * (Q[b][0] - Q[a][0]) + d[1] * (Q[b][1] - Q[a][1]) < 0) d = [-d[0], -d[1]];
    const on = (p) => { const t = (p[0] - sx) * d[0] + (p[1] - sy) * d[1]; return [sx + d[0] * t, sy + d[1] * t]; };
    straight.push({ a: a + c, b: b - c, d, p: on(Q[a + c]), q: on(Q[b - c]), l });
  }
  // neighbours that run on in the same direction belong to one gentle bend, not to two lines
  for (let i = 1; i < straight.length; i++) { const s = straight[i - 1], t = straight[i], a = Math.abs(angle(s.d, t.d)) * DEG; if (a > 0.6 && a < 14 && t.a - s.b < 12 && Math.max(s.l, t.l) < step * 60) s.soft = t.soft = true; }
  const S = straight.filter((s) => !s.soft), out = [], bend = (a, b, from, to, p, q) => { const R = Q.slice(a, b + 1); if (p) R[0] = p; if (q) R[R.length - 1] = q; if (R.length > 1) out.push(...fit(R, from, to, tol)); };
  if (!S.length) { bend(0, Q.length - 1, closed && null, closed && null); return out; }
  let open = null; // where the line that is being drawn begins
  for (let i = 0; i < S.length; i++) {
    const s = S[i], t = S[i + 1];
    if (!i) { if (s.a > 4) { bend(0, s.a, null, s.d, null, s.p); open = s.p; } else open = add(s.p, s.d, dot(sub(Q[0], s.p), s.d)); }
    if (!t) { const n1 = Q.length - 1; if (n1 - s.b > 4) { out.push(line(open, s.q)); bend(s.b, n1, s.d, null, s.q); } else out.push(line(open, add(s.q, s.d, dot(sub(Q[n1], s.q), s.d)))); break; }
    const x = s.d[0] * t.d[1] - s.d[1] * t.d[0], r = sub(t.p, s.q), k = Math.abs(x) > 1e-4 ? (r[0] * t.d[1] - r[1] * t.d[0]) / x : NaN, j = Math.abs(x) > 1e-4 ? (r[0] * s.d[1] - r[1] * s.d[0]) / x : NaN, near = step * 7.5;
    let gap = 0; for (let m = s.b; m < t.a; m++) gap += Math.hypot(Q[m + 1][0] - Q[m][0], Q[m + 1][1] - Q[m][1]);
    if (k >= -near / 2 && k < near && -j >= -near / 2 && -j < near && gap < near * 1.35 && Math.abs(x) > 0.15) { const c = add(s.q, s.d, k); let miss = 9; for (let m = s.b; m <= t.a; m++) miss = Math.min(miss, Math.hypot(Q[m][0] - c[0], Q[m][1] - c[1])); if (miss < step * 1.25) { out.push(line(open, c)); open = c; continue; } }
    out.push(line(open, s.q)); bend(s.b, t.a, s.d, t.d, s.q, t.p); open = t.p;
  }
  return out;
}
/** Schneider's fit of curves to a row of points, with the directions at both ends where they are known. */
export function fit(P, from, to, tol) {
  const n = P.length - 1, far = Math.min(n, 4);
  if (n < 1) return [];
  from ||= unit(sub(P[far], P[0])); to ||= unit(sub(P[n], P[n - far]));
  if (n === 1) { const l = Math.hypot(...sub(P[1], P[0])) / 3; return [[P[0], add(P[0], from, l), add(P[1], to, -l), P[1]]]; }
  const u = [0]; for (let i = 1; i <= n; i++) u.push(u[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const long = u[n]; if (long < 1e-9) return []; for (let i = 1; i <= n; i++) u[i] /= long;
  let b, worst, where;
  for (let round = 0; round < 5; round++) {
    let c00 = 0, c01 = 0, c11 = 0, x0 = 0, x1 = 0;
    for (let i = 0; i <= n; i++) {
      const t = u[i], s = 1 - t, b0 = s * s * s, b1 = 3 * t * s * s, b2 = 3 * t * t * s, b3 = t * t * t, k = dot(from, to);
      c00 += b1 * b1; c01 -= b1 * b2 * k; c11 += b2 * b2;
      const rx = P[i][0] - P[0][0] * (b0 + b1) - P[n][0] * (b2 + b3), ry = P[i][1] - P[0][1] * (b0 + b1) - P[n][1] * (b2 + b3);
      x0 += b1 * (from[0] * rx + from[1] * ry); x1 -= b2 * (to[0] * rx + to[1] * ry);
    }
    const D = c00 * c11 - c01 * c01, chord = Math.hypot(...sub(P[n], P[0])); let a0 = (x0 * c11 - x1 * c01) / D, a1 = (c00 * x1 - c01 * x0) / D;
    if (!(a0 > chord * 0.02 && a1 > chord * 0.02 && a0 < long * 1.5 && a1 < long * 1.5)) a0 = a1 = Math.max(chord, long * 0.5) / 3;
    b = [P[0], add(P[0], from, a0), add(P[n], to, -a1), P[n]]; worst = 0; where = n >> 1;
    for (let i = 1; i < n; i++) { const q = at(b, u[i]), d = Math.hypot(q[0] - P[i][0], q[1] - P[i][1]); if (d > worst) { worst = d; where = i; } }
    if (worst < tol || worst > tol * 12) break;
    for (let i = 1; i < n; i++) { // each point goes to the nearest place on the curve
      const t = u[i], s = 1 - t, q = at(b, t), d1 = [0, 1].map((k) => 3 * (s * s * (b[1][k] - b[0][k]) + 2 * s * t * (b[2][k] - b[1][k]) + t * t * (b[3][k] - b[2][k]))), d2 = [0, 1].map((k) => 6 * (s * (b[2][k] - 2 * b[1][k] + b[0][k]) + t * (b[3][k] - 2 * b[2][k] + b[1][k]))), r = [q[0] - P[i][0], q[1] - P[i][1]], g = dot(d1, d1) + dot(r, d2);
      if (Math.abs(g) > 1e-12) u[i] = Math.min(1, Math.max(0, t - dot(r, d1) / g));
    }
  }
  if (worst < tol || n < 4) return [b];
  where = Math.min(n - 2, Math.max(2, where)); const w = Math.min(4, where, n - where), before = unit(sub(P[where], P[where - w])), after = unit(sub(P[where + w], P[where]));
  if (angle(before, after) * DEG > 50) return [...fit(P.slice(0, where + 1), from, before, tol), ...fit(P.slice(where), after, to, tol)];
  const m = unit(sub(P[where + w], P[where - w])); return [...fit(P.slice(0, where + 1), from, m, tol), ...fit(P.slice(where), m, to, tol)];
}
