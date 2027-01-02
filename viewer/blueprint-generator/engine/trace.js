// The lines that are only painted on a car: finds them in its picture (texture), sharper than its pixels, as rows of points.
// All places here are in pixels of the picture; a pixel covers about 5 mm of the car.

const FAINT = 13;      // colours (0 to 255) closer than this count as one
const SLIM = 0.0258;    // metres: a line up to this wide is drawn as one line, a wider one by its two sides
const SMALL = 0.15;    // metres: letters, dots and holes are smaller than this both ways

/** Which pixels any of the triangles use, and how many metres one covers there, across and down (a panel may be stretched one way). */
function used(tris, U, P, w, h) {
  const cover = new Uint8Array(w * h), cell = 32, cw = Math.ceil(w / cell), n = cw * Math.ceil(h / cell), across = new Float32Array(n), down = new Float32Array(n), got = new Float32Array(n);
  for (const t of tris) {
    const x = [0, 1, 2].map((k) => U[t * 6 + k * 2] * w), y = [0, 1, 2].map((k) => U[t * 6 + k * 2 + 1] * h), a = x[1] - x[0], b = x[2] - x[0], c = y[1] - y[0], d = y[2] - y[0], area = a * d - b * c;
    if (Math.abs(area) < 0.05) continue;
    const p = t * 9, e = [P[p + 3] - P[p], P[p + 4] - P[p + 1], P[p + 5] - P[p + 2]], f = [P[p + 6] - P[p], P[p + 7] - P[p + 1], P[p + 8] - P[p + 2]], g = Math.abs(area), sx = Math.hypot(...e.map((v, k) => v * d - f[k] * c)), sy = Math.hypot(...e.map((v, k) => f[k] * a - v * b));
    for (let j = Math.max(0, Math.floor(Math.min(...y) / cell)); j <= Math.min(h - 1, Math.max(...y)) / cell; j++) for (let i = Math.max(0, Math.floor(Math.min(...x) / cell)); i <= Math.min(w - 1, Math.max(...x)) / cell; i++) { const k = j * cw + i; across[k] += sx; down[k] += sy; got[k] += g; }
    fill(x, y, w, h, (at, n) => cover.fill(1, at, at + n));
  }
  /** Metres to a pixel at (x, y), in the direction (dx, dy). */
  const size = (x, y, dx = 0.7071, dy = 0.7071) => { const k = Math.floor(y / cell) * cw + Math.floor(x / cell); return got[k] ? Math.hypot(dx * across[k], dy * down[k]) / got[k] : 0.005; };
  return { cover, size };
}
/** Calls row(first pixel, how many) for the pixels whose middle lies in the triangle, and those within half a pixel of it. */
export function fill(x, y, w, h, row, slack = 0.5) {
  const top = Math.max(0, Math.floor(Math.min(...y) - slack)), low = Math.min(h - 1, Math.ceil(Math.max(...y) + slack));
  for (let j = top; j <= low; j++) {
    let a = Infinity, b = -Infinity; const y0 = j + 0.5 - slack, y1 = j + 0.5 + slack;
    for (let k = 0; k < 3; k++) {
      let xa = x[k], ya = y[k], xb = x[(k + 1) % 3], yb = y[(k + 1) % 3]; if (ya > yb) [xa, ya, xb, yb] = [xb, yb, xa, ya];
      if (yb < y0 || ya > y1) continue;
      const m = yb - ya > 1e-9 ? (xb - xa) / (yb - ya) : 0, p = ya < y0 ? xa + m * (y0 - ya) : xa, q = yb > y1 ? xa + m * (y1 - ya) : xb; a = Math.min(a, p, q); b = Math.max(b, p, q);
    }
    const i0 = Math.max(0, Math.ceil(a - 0.5 - slack)), i1 = Math.min(w - 1, Math.floor(b - 0.5 + slack)); if (i1 >= i0) row(j * w + i0, i1 - i0 + 1);
  }
}

/** Past the edge of a panel its last colour goes on, so that no line runs along the edge. */
function spread(C, cover, w, h, n) {
  let edge = []; const own = cover.slice();
  for (let i = 0; i < own.length; i++) if (own[i] && ((i % w && !own[i - 1]) || ((i + 1) % w && !own[i + 1]) || (i >= w && !own[i - w]) || (i < own.length - w && !own[i + w]))) edge.push(i);
  for (; n && edge.length; n--) { const next = []; for (const i of edge) for (const j of [i % w ? i - 1 : -1, (i + 1) % w ? i + 1 : -1, i - w, i + w]) if (j >= 0 && j < own.length && !own[j]) { own[j] = 1; C[j * 4] = C[i * 4]; C[j * 4 + 1] = C[i * 4 + 1]; C[j * 4 + 2] = C[i * 4 + 2]; next.push(j); } edge = next; }
  return own;
}

/** Connected areas of about one colour; pixels that only mix two colours belong to none. Of a large one only its box counts. */
function areas(C, cover, w, h) {
  const lab = new Int32Array(w * h).fill(-1), stack = [], near = (i, j, d) => Math.abs(C[i * 4] - C[j * 4]) <= d && Math.abs(C[i * 4 + 1] - C[j * 4 + 1]) <= d && Math.abs(C[i * 4 + 2] - C[j * 4 + 2]) <= d, out = [], large = new Map();
  let n = 0;
  for (let s = 0; s < lab.length; s++) {
    if (lab[s] >= 0 || !cover[s]) continue;
    let x0 = w, x1 = 0, y0 = h, y1 = 0, c = 0; stack.push(s); lab[s] = n; const mine = [];
    while (stack.length) {
      const i = stack.pop(), x = i % w, y = (i - x) / w; c++; if (c < 2500) mine.push(i);
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      if (x && lab[i - 1] < 0 && cover[i - 1] && near(i - 1, s, FAINT)) { lab[i - 1] = n; stack.push(i - 1); }
      if (x + 1 < w && lab[i + 1] < 0 && cover[i + 1] && near(i + 1, s, FAINT)) { lab[i + 1] = n; stack.push(i + 1); }
      if (y && lab[i - w] < 0 && cover[i - w] && near(i - w, s, FAINT)) { lab[i - w] = n; stack.push(i - w); }
      if (y + 1 < h && lab[i + w] < 0 && cover[i + w] && near(i + w, s, FAINT)) { lab[i + w] = n; stack.push(i + w); }
    }
    n++; if (c >= 4 && c < 2500) out.push({ s, x0, x1, y0, y1, c, mine }); if (c >= 400 && x1 - x0 > 19 && y1 - y0 > 19) large.set(n - 1, s + 1);
  }
  return { list: out, big: lab.map((v) => large.get(v) ?? 0) }; // big: for a pixel of a large area the number of that area's first pixel, and one more
}

/** Grilles and meshes: many holes of one colour with thin bars between them. One draws the bars, each as one line down its middle; the holes go from the picture. */
function grilles(C, cover, real, size, w, h, list, gone) {
  const zones = [], own = new Int32Array(w * h).fill(-1), cells = list.filter((a) => { const W = (a.x1 - a.x0 + 1) * size(a.x0, a.y0, 1, 0), H = (a.y1 - a.y0 + 1) * size(a.x0, a.y0, 0, 1); return a.c >= 8 && a.x1 > a.x0 && a.y1 > a.y0 && Math.max(W, H) < 0.3 && Math.min(W, H) > 0.01; }), dist = new Uint8Array(w * h), out = [];
  const tone = (i) => [C[i * 4], C[i * 4 + 1], C[i * 4 + 2]], apart = (a, b) => Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]));
  let edge = []; cells.forEach((a, k) => { a.tone = tone(a.s); a.next = new Map(); for (const i of a.mine) { own[i] = k; edge.push(i); } });
  for (let d = 1; d <= 8; d++) { // every hole grows; where two meet within a few pixels, they are neighbours
    const grown = []; for (const i of edge) for (const j of [i - 1, i + 1, i - w, i + w]) {
      if (j < 0 || j >= own.length || !cover[j]) continue; if (own[j] < 0) { own[j] = own[i]; dist[j] = d; grown.push(j); continue; } if (own[j] === own[i] || d > 5) continue;
      const a = cells[own[i]], b = cells[own[j]]; if (apart(a.tone, b.tone) > 20) continue; const m = dist[i] > dist[j] ? i : j; if (!dist[m]) continue;
      const k = own[j], q = a.next.get(k) ?? { at: [], tone: tone(m), far: dist[m] }; if (dist[m] > q.far || !q.at.length) { q.far = dist[m]; q.tone = tone(m); } q.at.push([(i % w + j % w) / 2 + 0.5, (Math.floor(i / w) + Math.floor(j / w)) / 2 + 0.5]); a.next.set(k, q); if (!b.next.has(own[i])) b.next.set(own[i], { at: [], tone: q.tone, far: q.far });
    } edge = grown;
  }
  cells.forEach((a) => { for (const [k, q] of a.next) if (apart(a.tone, q.tone) < 26 || apart(cells[k].tone, q.tone) < 26) a.next.delete(k); });
  const group = new Int32Array(cells.length).fill(-1); let g = 0;
  for (let s = 0; s < cells.length; s++) {
    if (group[s] >= 0) continue; const G = [s], A = cells[s]; group[s] = g; for (let i = 0; i < G.length; i++) for (const k of cells[G[i]].next.keys()) if (group[k] < 0 && apart(cells[k].tone, A.tone) < 20) { group[k] = g; G.push(k); } g++;
    if (G.length < 10) continue; const links = G.reduce((a, k) => a + cells[k].next.size, 0) / G.length; if (links < 2.4) continue;
    const mix = [0, 1, 2].map((k) => { const v = G.flatMap((i) => [...cells[i].next.values()].map((q) => q.tone[k])).sort((a, b) => a - b); return v[v.length >> 1]; }), d = A.tone.map((v, i) => v - mix[i]), dd = d[0] ** 2 + d[1] ** 2 + d[2] ** 2; if (dd < 30 ** 2) continue;
    const much = (x, y) => { const i = Math.floor(y) * w + Math.floor(x); return ((C[i * 4] - mix[0]) * d[0] + (C[i * 4 + 1] - mix[1]) * d[1] + (C[i * 4 + 2] - mix[2]) * d[2]) / dd; };
    let round = 0, rough = 0; for (const k of G) { const a = cells[k], on = new Set(a.mine.flatMap((i) => [i, i - 1, i + 1, i - w, i + w])); a.ring = contours((x, y) => (on.has(y * w + x) ? much(x, y) : 0), a.x0 - 2, a.y0 - 2, a.x1 + 2, a.y1 + 2, 0.5).sort((p, q) => Math.abs(turn(q)) - Math.abs(turn(p)))[0]; if (!a.ring) { rough++; continue; } const area = Math.abs(turn(a.ring)); if (ball(a.ring)) round++; if (area < 0.78 * Math.abs(turn(convex(a.ring)))) rough++; }
    if (round > 0.5 * G.length || rough > 0.35 * G.length) continue; // round holes are drawn as such, and a word is no grille
    // the middle of each bar, from hole to hole
    const near = (R, p) => { let best = 1e9, x = 0, y = 0; for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i + 1) % R.length], dx = b[0] - a[0], dy = b[1] - a[1], t = Math.min(1, Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1))), u = a[0] + dx * t, v = a[1] + dy * t, e = (u - p[0]) ** 2 + (v - p[1]) ** 2; if (e < best) { best = e; x = u; y = v; } } return [x, y, Math.sqrt(best)]; };
    let bars = []; for (const k of G) for (const [n] of cells[k].next) { if (n < k || !cells[k].ring || !cells[n].ring) continue; const a = cells[k].ring, b = cells[n].ring, at = [...cells[k].next.get(n).at, ...(cells[n].next.get(k)?.at ?? [])], pts = []; for (let p of at) { let u, v; for (let i = 0; i < 4; i++) { u = near(a, p); v = near(b, p); p = [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2]; } pts.push([...p, Math.hypot(u[0] - v[0], u[1] - v[1])]); } if (pts.length > 1) bars.push(pts); }
    const wide = bars.flatMap((b) => [Math.min(...b.map((p) => p[2]))]).sort((a, b) => a - b), gap = wide[wide.length >> 1];
    bars = bars.map((b) => { const m = Math.max(gap * 0.5, Math.min(...b.map((p) => p[2]))), P = b.filter((p) => p[2] < Math.min(gap * 1.45 + 0.4, m * 1.15 + 0.5) && p[2] > gap * 0.5); if (P.length < 2) return null; const mx = P.reduce((a, p) => a + p[0], 0) / P.length, my = P.reduce((a, p) => a + p[1], 0) / P.length; let xx = 0, xy = 0, yy = 0; for (const p of P) { xx += (p[0] - mx) ** 2; xy += (p[0] - mx) * (p[1] - my); yy += (p[1] - my) ** 2; } const f = Math.atan2(2 * xy, xx - yy) / 2, ux = Math.cos(f), uy = Math.sin(f); P.sort((p, q) => p[0] * ux + p[1] * uy - q[0] * ux - q[1] * uy); const o = [P[0]]; for (const p of P) if (Math.hypot(p[0] - o.at(-1)[0], p[1] - o.at(-1)[1]) > 0.7) o.push(p); return o.length > 1 ? o.map((p) => [p[0], p[1]]) : null; }).filter(Boolean);
    // bars that carry on straight across a crossing are one line
    const ends = bars.flatMap((b, i) => [{ i, e: 0, p: b[0], q: b[Math.min(3, b.length - 1)] }, { i, e: 1, p: b.at(-1), q: b.at(-Math.min(4, b.length)) }]), pairs = []; for (const s of ends) s.d = dir2(s.q, s.p);
    for (let i = 0; i < ends.length; i++) for (let j = i + 1; j < ends.length; j++) { const a = ends[i], b = ends[j], x = b.p[0] - a.p[0], y = b.p[1] - a.p[1], l = Math.hypot(x, y); if (a.i === b.i || l > gap * 2.2 + 3) continue; const on = -(a.d[0] * b.d[0] + a.d[1] * b.d[1]), to = l > 1.5 ? (a.d[0] * x + a.d[1] * y) / l : 1; if (on > 0.72 && to > 0.72) pairs.push([2 - on - to + l * 0.01, i, j]); }
    pairs.sort((a, b) => a[0] - b[0]); const mate = new Map(); for (const [, i, j] of pairs) if (!mate.has(i) && !mate.has(j)) { mate.set(i, j); mate.set(j, i); }
    const done = new Set(), walk = (e) => { const r = []; while (true) { const i = e >> 1; if (done.has(i)) return [r, true]; done.add(i); r.push(...(e & 1 ? bars[i].slice().reverse() : bars[i])); const n = mate.get(e ^ 1); if (n === undefined) return [r, false]; e = n; } };
    const rows = []; for (let e = 0; e < ends.length; e++) if (!mate.has(e) && !done.has(e >> 1)) rows.push({ P: walk(e)[0], ring: false }); for (let i = 0; i < bars.length; i++) if (!done.has(i)) { const [P, ring] = walk(i * 2); rows.push({ P: ring ? [...P, P[0]] : P, ring }); }
    const span = Math.max(...G.map((k) => Math.max(cells[k].x1 - cells[k].x0, cells[k].y1 - cells[k].y0))), same = G.filter((k) => Math.abs(cells[k].c - A.c) < 0.4 * A.c).length > 0.75 * G.length;
    for (const { P, ring } of rows) {
      let R = P; if (!ring) { // on to where the bar ends, past the holes that are cut off
        const on = (p, q) => {
          let u = dir2(q, p), x = p[0], y = p[1]; const o = [], side = (s) => { for (let d = 0.5; d < gap * 1.2 + 1; d += 0.25) if (much(x - u[1] * d * s, y + u[0] * d * s) > 0.5) return d; return 0; };
          for (let k = 0; k < span * 1.3 + gap; k += 0.5) {
            const X = x + u[0] * 0.5, Y = y + u[1] * 0.5, i = Math.floor(Y) * w + Math.floor(X); if (X < 1 || Y < 1 || X >= w - 1 || Y >= h - 1 || !real[i]) break; const other = Math.max(...mix.map((v, j) => Math.abs(C[i * 4 + j] - v)));
            if (other > FAINT && !(much(X, Y) > 0 && much(X, Y) < 0.45 && side(1) && side(-1))) break;
            x = X; y = Y; const l = side(1), m = side(-1); if (l && m) { const v = (l - m) / 2 * 0.3; x -= u[1] * v; y += u[0] * v; } o.push([x, y]); if (o.length > 5) u = dir2(o[Math.max(0, o.length - 12)], o.at(-1));
          } return o;
        };
        const a = on(R[0], R[Math.min(R.length - 1, 12)]), b = on(R.at(-1), R[Math.max(0, R.length - 13)]); R = [...a.reverse(), ...R, ...b];
      }
      const u = dir2(R[0], R.at(-1)), off = Math.max(...R.map((p) => Math.abs((p[0] - R[0][0]) * u[1] - (p[1] - R[0][1]) * u[0]))); if (!ring && off < 0.9) R = [R[0], R.at(-1)]; else for (let n = 0; n < 2; n++) R = R.map((p, i) => (i && i < R.length - 1 ? [(R[i - 1][0] + 2 * p[0] + R[i + 1][0]) / 4, (R[i - 1][1] + 2 * p[1] + R[i + 1][1]) / 4] : p));
      if (R.reduce((a, p, i) => a + (i ? Math.hypot(p[0] - R[i - 1][0], p[1] - R[i - 1][1]) : 0), 0) > gap) out.push({ P: R, fine: same });
    }
    // a bar that the panel's own edge runs along, as where two halves of a fan meet
    const box = [Math.min(...G.map((k) => cells[k].x0)) - 4, Math.min(...G.map((k) => cells[k].y0)) - 4, Math.max(...G.map((k) => cells[k].x1)) + 4, Math.max(...G.map((k) => cells[k].y1)) + 4], bar = (i) => Math.max(...mix.map((v, j) => Math.abs(C[i * 4 + j] - v))) <= FAINT;
    zones.push(box);
    for (const e of [1, -1, w, -w]) { const across = Math.abs(e) === 1, rim = new Map(); for (let y = Math.max(1, box[1]); y <= Math.min(h - 2, box[3]); y++) for (let x = Math.max(1, box[0]); x <= Math.min(w - 2, box[2]); x++) { const i = y * w + x; if (real[i] && !real[i - e] && bar(i)) { const a = across ? x : y; if (!rim.has(a)) rim.set(a, []); rim.get(a).push(across ? y : x); } }
      for (const [a, L] of rim) { let from = L[0], was = L[0]; for (const v of [...L.slice(1), 1e9]) { if (v > was + 1) { let beside = 0; for (let q = from; q <= was; q++) { const i = across ? q * w + a : a * w + q; if ([1, 2, 3, 4].some((n) => own[i + e * n] >= 0 && group[own[i + e * n]] === group[s] && dist[i + e * n] === 0)) beside++; } if (was - from > span && beside > 0.5 * (was - from)) { const o = a + (e > 0 ? 0.3 : 0.7); out.push({ P: across ? [[o, from], [o, was + 1]] : [[from, o], [was + 1, o]], fine: same }); } from = v; } was = v; } } }
    for (const k of G) for (let y = Math.max(0, cells[k].y0 - span); y <= Math.min(h - 1, cells[k].y1 + span); y++) for (let x = Math.max(0, cells[k].x0 - span); x <= Math.min(w - 1, cells[k].x1 + span); x++) { const i = y * w + x; if (own[i] >= 0 && group[own[i]] === group[k] && much(x, y) > 0.45) gone[i] = 1; }
    // holes cut off at the frame are too small to be found as such
    const queue = []; for (let i = 0; i < gone.length; i++) if (gone[i] === 1) queue.push(i);
    // the pixels round a hole are half of it; they take the colour of what lies behind them, the bar or the frame
    const soft = new Map(); for (const i of queue) for (const e of [1, -1, w, -w]) { const j = i + e, q = j + e; if (j < 0 || j >= gone.length || gone[j] || much(j % w, Math.floor(j / w)) <= 0.08) continue; const from = q >= 0 && q < gone.length && !gone[q] && cover[q] && much(q % w, Math.floor(q / w)) > 0.2 ? tone(q) : mix; soft.set(j, from); }
    for (const i of queue) { for (let k = 0; k < 3; k++) C[i * 4 + k] = mix[k]; gone[i] = 3; } for (const [i, c] of soft) { for (let k = 0; k < 3; k++) C[i * 4 + k] = c[k]; gone[i] = 3; }
  }
  return { bars: out, zones };
}
const dir2 = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [x / l, y / l]; };
/** Whether a closed row of points is a circle. */
const ball = (r) => { const x = r.map((p) => p[0]), y = r.map((p) => p[1]), W = Math.max(...x) - Math.min(...x), H = Math.max(...y) - Math.min(...y), R = Math.sqrt(Math.abs(turn(r)) / Math.PI), a = (Math.max(...x) + Math.min(...x)) / 2, b = (Math.max(...y) + Math.min(...y)) / 2; return Math.abs(W - H) < 0.2 * Math.max(W, H) && Math.abs(turn(r)) / (W * H) > 0.7 && Math.abs(turn(r)) / (W * H) < 0.87 && r.every((p) => Math.abs(Math.hypot(p[0] - a, p[1] - b) - R) < 0.1 * R + 0.45); };

/** Words so small that their letters run into each other: the whole word is one shape. */
function words(C, cover, size, w, h, big, taken) {
  const seen = new Uint8Array(w * h), out = [], bits = [], stack = [], tone = (i) => [C[i * 4], C[i * 4 + 1], C[i * 4 + 2]], most = (i, b) => Math.max(Math.abs(C[i * 4] - b[0]), Math.abs(C[i * 4 + 1] - b[1]), Math.abs(C[i * 4 + 2] - b[2]));
  // the soft pixels between two large areas belong to no word
  for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) { const i = y * w + x; if (big[i] || !cover[i]) continue; let a = null; for (let v = -2; v <= 2 && !seen[i]; v++) for (let u = -2; u <= 2; u++) { const j = i + v * w + u; if (!big[j] || Math.abs(u) + Math.abs(v) > 2) continue; a ??= tone(big[j] - 1); if (most(big[j] - 1, a) > 12) { seen[i] = 1; break; } } }
  const again = []; for (let at = 0; at < seen.length || again.length;) {
    const s = again.length ? again.pop() : at++; if (seen[s] || big[s] || !cover[s]) continue; let x0 = w, x1 = 0, y0 = h, y1 = 0; const mine = [], sides = []; stack.push(s); seen[s] = 1;
    while (stack.length) { const i = stack.pop(), x = i % w, y = (i - x) / w; if (mine.length < 6000) mine.push(i); if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; for (const j of [x ? i - 1 : -1, x + 1 < w ? i + 1 : -1, i - w, i + w]) { if (j < 0 || j >= seen.length || !cover[j]) continue; if (big[j]) { const q = sides.find((q) => most(big[j] - 1, q.c) <= 12); if (q) { q.n++; q.at.push(i); } else if (sides.length < 6) sides.push({ c: tone(big[j] - 1), n: 1, at: [i] }); } else if (!seen[j]) { seen[j] = 1; stack.push(j); } } }
    sides.sort((a, b) => b.n - a.n); const back = sides[0]?.c, mixed = sides.length > 1;
    if (mixed && mine.length < 6000) { const off = new Set(sides.slice(1).flatMap((q) => q.at)); for (const i of mine) if (!off.has(i)) { seen[i] = 0; again.push(i); } continue; } // what touches another colour goes, and the rest is looked at again
    const W = x1 - x0 + 1, H = y1 - y0 + 1; if (mixed || !back || H > 20 || W > 12 * Math.max(H, 4) || mine.length >= 1500 || mine.length < 4) continue;
    let fore = null, far = 0; for (const i of mine) { const d = most(i, back); if (d > far) { far = d; fore = [C[i * 4], C[i * 4 + 1], C[i * 4 + 2]]; } } if (far >= 45) bits.push({ x0, x1, y0, y1, mine, back, fore, far });
  }
  bits.sort((a, b) => a.x0 - b.x0); const used = new Set();
  for (const first of bits) {
    if (used.has(first) || first.y1 - first.y0 < 3) continue; const row = [first]; for (const b of bits) { const a = row.at(-1), H = Math.max(a.y1 - a.y0, b.y1 - b.y0) + 1; if (b === first || used.has(b) || b.x0 < a.x0 || b.x0 - a.x1 > 1.2 * H || Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) + 1 < 0.6 * H || Math.max(...a.back.map((v, k) => Math.abs(v - b.back[k]))) > 12 || Math.max(...a.fore.map((v, k) => Math.abs(v - b.fore[k]))) > 90) continue; row.push(b); }
    const x0 = row[0].x0, x1 = Math.max(...row.map((b) => b.x1)), y0 = Math.min(...row.map((b) => b.y0)), y1 = Math.max(...row.map((b) => b.y1)), W = x1 - x0 + 1, H = y1 - y0 + 1; if (W < 1.8 * H || H < 5 || H > 20) continue;
    for (const b of bits) if (!used.has(b) && !row.includes(b) && b.x0 > x0 && b.x1 < x1 && b.y0 >= y0 && b.y1 <= y1) row.push(b); // dashes and dots
    const { back, fore, far } = row.reduce((a, b) => (b.far > a.far ? b : a)), d = fore.map((v, k) => v - back[k]), dd = d[0] ** 2 + d[1] ** 2 + d[2] ** 2, on = new Set(row.flatMap((b) => b.mine)), much = (x, y) => { const i = y * w + x; return on.has(i) ? ((C[i * 4] - back[0]) * d[0] + (C[i * 4 + 1] - back[1]) * d[1] + (C[i * 4 + 2] - back[2]) * d[2]) / dd : 0; };
    let runs = 0, strong = 0, change = 0; for (let y = y0; y <= y1; y++) { let was = false; for (let x = x0; x <= x1; x++) { const o = much(x, y) > 0.45; if (o) strong++; if (o && !was) runs++; was = o; if (y > y0 && o !== much(x, y - 1) > 0.45) change++; } }
    if (runs / H < 0.8 * W / H || strong < 0.15 * W * H || strong > 0.72 * W * H || change < 0.11 * W * (H - 1)) continue; // slats look the same in every row, letters don't
    let rings = null, most = Infinity; for (const level of H < 14 ? [0.42, 0.36, 0.3, 0.25] : [0.42]) { const r = contours(much, x0 - 1, y0 - 1, x1 + 1, y1 + 1, level).filter((q) => Math.abs(turn(q)) > 0.8), n = r.filter((q) => turn(q) * turn(r[0]) > 0).length; if (n && n < most * 0.8) { most = n; rings = r; } } rings ??= []; // thin strokes fall to pieces at the usual level
    if (!rings.length || rings.filter(ball).length > 0.5 * rings.length) continue; for (const b of row) { used.add(b); for (const i of b.mine) for (const j of [i, i - 1, i + 1, i - w, i + w]) taken[j] = 1; }
    for (const o of rings) o.area = turn(o); const sign = Math.sign(rings.reduce((a, r) => (Math.abs(r.area) > Math.abs(a) ? r.area : a), 0)), inside = (p, r) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > p[1] !== r[j][1] > p[1] && p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
    for (const r of rings) if (r.area * sign > 0) out.push({ kind: 'letter', rings: [r, ...rings.filter((q) => q.area * sign < 0 && inside(q[0], r))], x0, x1, y0, y1, contrast: far });
  }
  return out;
}

/** Small shapes of one colour in another: letters, dots, holes. Gives each its outlines, exact to a part of a pixel, and marks its pixels in `taken`. */
function small(C, cover, size, w, h, taken, list) {
  let out = [];
  for (const { s, x0, x1, y0, y1, c, mine } of list) {
    if (taken[s]) continue;
    const m = size(x0, y0), W = (x1 - x0 + 1) * size(x0, y0, 1, 0), H = (y1 - y0 + 1) * size(x0, y0, 0, 1);
    if (c < 4 || x1 - x0 < 1 || y1 - y0 < 1 || c >= 2500 || W > SMALL || H > SMALL || x0 < 3 || y0 < 3 || x1 > w - 4 || y1 > h - 4) continue;
    // the colour around it: the commonest one two pixels away
    const votes = new Map(); let rim = 0, touches = false;
    const ask = (x, y) => { const j = y * w + x; if (!cover[j]) { touches = true; return; } rim++; const k = `${C[j * 4] >> 3},${C[j * 4 + 1] >> 3},${C[j * 4 + 2] >> 3}`, v = votes.get(k); if (v) v[0]++; else votes.set(k, [1, j]); };
    for (let x = x0 - 2; x <= x1 + 2; x++) { ask(x, y0 - 2); ask(x, y1 + 2); } for (let y = y0 - 1; y <= y1 + 1; y++) { ask(x0 - 2, y); ask(x1 + 2, y); }
    if (touches) continue;
    const heads = [...votes.values()].sort((a, b) => b[0] - a[0]), [k, j] = heads[0], fore = [C[s * 4], C[s * 4 + 1], C[s * 4 + 2]], back = [C[j * 4], C[j * 4 + 1], C[j * 4 + 2]], d = fore.map((v, i) => v - back[i]), dd = d[0] ** 2 + d[1] ** 2 + d[2] ** 2;
    if (k < rim * 0.45 || dd < 26 ** 2) continue;
    // where a border runs askew over the pixels, a few of them mix its two colours alike: those are no shape
    if (heads.slice(1, 4).some(([n, q]) => { if (n < 2) return false; const e = [0, 1, 2].map((i) => C[q * 4 + i] - back[i]), ee = e[0] ** 2 + e[1] ** 2 + e[2] ** 2, t = (d[0] * e[0] + d[1] * e[1] + d[2] * e[2]) / Math.max(ee, 1); return ee > dd && t > 0.05 && t < 0.95 && Math.max(...d.map((v, i) => Math.abs(v - e[i] * t))) < 14; })) continue;
    const solid = new Uint8Array((x1 - x0 + 5) * (y1 - y0 + 5)), bw = x1 - x0 + 5; for (const i of mine) { const x = i % w, y = (i - x) / w; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) solid[(y - y0 + 2 + a) * bw + x - x0 + 2 + b] = 1; }
    const field = (x, y) => { if (x < x0 - 2 || y < y0 - 2 || x > x1 + 2 || y > y1 + 2 || !solid[(y - y0 + 2) * bw + x - x0 + 2]) return 0; const i = (y * w + x) * 4; return ((C[i] - back[0]) * d[0] + (C[i + 1] - back[1]) * d[1] + (C[i + 2] - back[2]) * d[2]) / dd; };
    const rings = contours(field, x0 - 2, y0 - 2, x1 + 2, y1 + 2, 0.5); if (!rings.length) continue;
    let area = 0; for (const r of rings) area += turn(r);
    const hull = Math.abs(turn(convex(rings.flat()))), full = Math.abs(area) / Math.max(hull, 1e-9);
    out.push({ rings, x0, x1, y0, y1, m, W, H, count: c, full, holes: rings.length - 1, round: Math.max(...rings.map((r) => Math.abs(turn(r)))) > 0.94 * hull && Math.abs(W - H) < 0.12 * W, clear: k / rim, back, fore, contrast: Math.sqrt(dd / 3), solid, bw });
  }
  sort(out); const all = out;
  // a ring that touches something on two sides falls into two halves: it is a ring all the same
  const halves = out.filter((s) => s.kind === 'letter' && !s.holes && s.full < 0.83); for (const a of halves) for (const b of a.near) {
    if (!halves.includes(b) || a.gone || b.gone || Math.max(...a.fore.map((v, i) => Math.abs(v - b.fore[i]))) > 20) continue; const P = [...a.rings[0], ...b.rings[0]], hull = convex(P); if (!ball(hull)) continue;
    const cx = (Math.max(...hull.map((p) => p[0])) + Math.min(...hull.map((p) => p[0]))) / 2, cy = (Math.max(...hull.map((p) => p[1])) + Math.min(...hull.map((p) => p[1]))) / 2, D = P.map((p) => Math.hypot(p[0] - cx, p[1] - cy)).sort((p, q) => p - q), wide = D.at(-1 - (D.length >> 3)), thin = D[D.length >> 3]; if (thin < 0.4 * wide) continue;
    a.rings = [wide, thin].map((r) => Array.from({ length: 24 }, (_, i) => [cx + r * Math.cos(i * Math.PI / 12), cy + r * Math.sin(i * Math.PI / 12)])); a.kind = 'dot'; a.ringed = b.gone = true; b.kind = 'dot'; a.W = a.H = Math.max(a.W, a.H);
  }
  out = out.filter((s) => !s.gone);
  // a speck with something else beside it is only a rough spot of a slanting line
  out = out.filter((s) => s.kind !== 'dot' || Math.max(s.W, s.H) > 0.045 || s.clear > 0.93);
  for (const s of all) for (let y = s.y0 - 2; y <= s.y1 + 2; y++) for (let x = s.x0 - 2; x <= s.x1 + 2; x++) if (s.solid[(y - s.y0 + 2) * s.bw + x - s.x0 + 2]) taken[y * w + x] = 1;
  for (const s of out) if (!s.holes && !s.ringed && ((s.kind === 'dot' && s.full > 0.8 && Math.max(s.W, s.H) < 0.032 && Math.abs(s.W - s.H) < 0.4 * Math.max(s.W, s.H)) || (s.kind !== 'letter' && ball(s.rings[0])))) { // a bolt is round, however few pixels it has
    const cx = s.rings[0].reduce((a, p) => a + p[0], 0) / s.rings[0].length, cy = s.rings[0].reduce((a, p) => a + p[1], 0) / s.rings[0].length, r = Math.sqrt(Math.abs(turn(s.rings[0])) / Math.PI);
    s.rings = [Array.from({ length: 24 }, (_, i) => [cx + r * Math.cos(i * Math.PI / 12), cy + r * Math.sin(i * Math.PI / 12)])];
  }
  return out;
}
const turn = (r) => { let s = 0; for (let i = 0; i < r.length; i++) { const [a, b] = r[i], [c, d] = r[(i + 1) % r.length]; s += a * d - c * b; } return s / 2; };
function convex(P) {
  const S = P.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), half = (L) => { const o = []; for (const p of L) { while (o.length > 1 && (o.at(-1)[0] - o.at(-2)[0]) * (p[1] - o.at(-2)[1]) - (o.at(-1)[1] - o.at(-2)[1]) * (p[0] - o.at(-2)[0]) <= 0) o.pop(); o.push(p); } o.pop(); return o; };
  return [...half(S), ...half(S.reverse())];
}
/** Letters are filled in, the holes of a grille get the finest lines, and everything else small its outline. */
function sort(L) {
  const cell = 24, grid = new Map(), key = (x, y) => Math.floor(x / cell) + Math.floor(y / cell) * 1e5;
  L.forEach((s) => { s.cx = (s.x0 + s.x1) / 2; s.cy = (s.y0 + s.y1) / 2; const k = key(s.cx, s.cy); if (!grid.has(k)) grid.set(k, []); grid.get(k).push(s); });
  const about = (s) => { const o = []; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const t of grid.get(key(s.cx + a * cell, s.cy + b * cell)) ?? []) if (t !== s && Math.max(...t.fore.map((v, i) => Math.abs(v - s.fore[i]))) < 40) o.push(t); return o; };
  const odd = (s) => !s.round && (s.full < 0.83 || s.holes > 0) && Math.max(s.W, s.H) > 0.02;
  for (const s of L) {
    const near = about(s), alike = near.filter((t) => Math.abs(t.W - s.W) < 0.35 * s.W + 0.004 && Math.abs(t.H - s.H) < 0.35 * s.H + 0.004), h = Math.max(s.x1 - s.x0, s.y1 - s.y0) + 1;
    const outer = Math.max(...s.rings.map((r) => Math.abs(turn(r)))), net = Math.abs(s.rings.reduce((a, r) => a + turn(r), 0));
    if (s.holes && outer > 0.86 * (s.x1 - s.x0 + 1) * (s.y1 - s.y0 + 1) && net > 0.5 * outer) { s.rings = s.rings.filter((r) => Math.abs(turn(r)) === outer); s.holes = 0; s.full = 1; } // a plate with a number on it: the number is a shape of its own
    s.kind = alike.length >= 5 && !(s.full < 0.7) ? 'mesh' : (odd(s) && s.contrast > 40 && s.clear > (s.contrast > 150 ? 0.55 : 0.72)) || (s.contrast > 150 && s.clear > 0.85 && s.full < 0.93 && s.H > 0.03 && !ball(s.rings[0])) ? 'letter' : 'dot'; s.near = near; s.h = h;
  }
  // a plain stroke, such as a 1 or a dash, is a letter when it stands beside one
  for (let round = 0; round < 2; round++) for (const s of L) if (s.kind !== 'letter' && s.near.some((t) => t.kind === 'letter' && Math.abs(t.cx - s.cx) < 1.5 * t.h && Math.abs(t.cy - s.cy) < 0.7 * t.h + 1 && s.h < 1.4 * t.h)) s.kind = 'letter';
}
/** The lines where `field` passes `level`, closed, with sub-pixel places. The field is read at the middle of each pixel. */
export function contours(field, x0, y0, x1, y1, level) {
  const w = x1 - x0 + 1, h = y1 - y0 + 1, F = new Float32Array(w * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) F[y * w + x] = field(x0 + x, y0 + y) - level;
  return march(F, w, h).map((r) => r.map(([x, y]) => [x + x0 + 0.5, y + y0 + 0.5]));
}
export function march(F, w, h) {
  // edges of the grid: 2 * i goes from pixel i to the right, 2 * i + 1 down
  const next = new Map(), on = (i, j) => { const a = F[i], b = F[j]; return a / (a - b); };
  const add = (a, b) => next.set(a, b);
  for (let y = 0; y + 1 < h; y++) for (let x = 0; x + 1 < w; x++) {
    const i = y * w + x, a = F[i] > 0, b = F[i + 1] > 0, c = F[i + w + 1] > 0, d = F[i + w] > 0, k = a + 2 * b + 4 * c + 8 * d; if (!k || k === 15) continue;
    const T = 2 * i, R = 2 * (i + 1) + 1, B = 2 * (i + w), L = 2 * i + 1; // with the inside on the right hand
    switch (k) { case 1: add(T, L); break; case 2: add(R, T); break; case 3: add(R, L); break; case 4: add(B, R); break; case 5: add(T, L); add(B, R); break; case 6: add(B, T); break; case 7: add(B, L); break; case 8: add(L, B); break; case 9: add(T, B); break; case 10: add(R, T); add(L, B); break; case 11: add(R, B); break; case 12: add(L, R); break; case 13: add(T, R); break; case 14: add(L, T); break; }
  }
  const place = (e) => { const i = e >> 1, x = i % w, y = (i - x) / w; return e & 1 ? [x, y + on(i, i + w)] : [x + on(i, i + 1), y]; }, out = [];
  while (next.size) { const [s] = next.keys(), r = []; let e = s; while (next.has(e)) { r.push(place(e)); const f = next.get(e); next.delete(e); e = f; } if (r.length > 2) out.push(r); }
  return out;
}

/** All other borders between colours: rows of [x, y, contrast, width of the line or 0]. */
function edges(C, own, real, size, w, h, taken) {
  const G = new Float32Array(w * h), gx = new Int16Array(w * h), gy = new Int16Array(w * h), a = 0.30, b = 0.115; // a slight blur, weights 1 : 2.6 : 1
  const B = new Float32Array(w * h * 3), T = new Float32Array(w * 3);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; if (!own[i]) continue; const l = x ? i - 1 : i, r = x + 1 < w ? i + 1 : i, u = y ? i - w : i, d = y + 1 < h ? i + w : i; for (let k = 0; k < 3; k++) B[i * 3 + k] = C[i * 4 + k] * 0.4 + ((own[l] ? C[l * 4 + k] : C[i * 4 + k]) + (own[r] ? C[r * 4 + k] : C[i * 4 + k]) + (own[u] ? C[u * 4 + k] : C[i * 4 + k]) + (own[d] ? C[d * 4 + k] : C[i * 4 + k])) * 0.15; }
  const Q = []; // the pixels on a border
  for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) {
    const i = y * w + x; if (!own[i] || !own[i - 1] || !own[i + 1] || !own[i - w] || !own[i + w]) continue; let best = 0, X = 0, Y = 0;
    for (let k = 0; k < 3; k++) { const p = (B[(i + 1) * 3 + k] - B[(i - 1) * 3 + k]) / 2, q = (B[(i + w) * 3 + k] - B[(i - w) * 3 + k]) / 2, m = p * p + q * q; if (m > best) { best = m; X = p; Y = q; } }
    if (best < 6) continue; G[i] = Math.sqrt(best); gx[i] = Math.round(X * 100); gy[i] = Math.round(Y * 100);
  }
  const id = new Int32Array(w * h).fill(-1), EX = [], EY = [], NX = [], NY = [];
  for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) {
    const i = y * w + x, g = G[i]; if (g < 2.5 || taken[i]) continue; const X = Math.abs(gx[i]), Y = Math.abs(gy[i]); let px, py;
    if (X >= Y) { const l = G[i - 1], r = G[i + 1]; if (!(g >= l && g > r)) continue; const s = (l - r) / (l + r - 2 * g) / 2; px = x + s; py = y; } else { const l = G[i - w], r = G[i + w]; if (!(g >= l && g > r)) continue; const s = (l - r) / (l + r - 2 * g) / 2; px = x; py = y + s; }
    const m = Math.hypot(gx[i], gy[i]); id[i] = EX.length; EX.push(px + 0.5); EY.push(py + 0.5); NX.push(gx[i] / m); NY.push(gy[i] / m); Q.push(i);
  }
  // each point looks for the next one along the line and the one before it
  const n = Q.length, fore = new Int32Array(n).fill(-1), back = new Int32Array(n).fill(-1), far = (p, q) => (EX[p] - EX[q]) ** 2 + (EY[p] - EY[q]) ** 2;
  const look = (p, s) => { const i = Q[p]; let best = 9, q = -1; for (let y = -2; y < 3; y++) for (let x = -2; x < 3; x++) { const e = id[i + y * w + x]; if (e < 0 || e === p || NX[p] * NX[e] + NY[p] * NY[e] <= 0.3) continue; const dx = EX[e] - EX[p], dy = EY[e] - EY[p], along = (-NY[p] * dx + NX[p] * dy) * s, side = Math.abs(NX[p] * dx + NY[p] * dy); if (along <= 0.05 || side > along * 1.6) continue; const d = dx * dx + dy * dy + side * side; if (d < best) { best = d; q = e; } } return q; };
  for (let p = 0; p < n; p++) {
    const f = look(p, 1); if (f >= 0 && look(f, -1) === p) { if (fore[p] < 0 && back[f] < 0) { fore[p] = f; back[f] = p; } }
  }
  for (let p = 0; p < n; p++) if (fore[p] < 0) { const f = look(p, 1); if (f >= 0 && back[f] < 0) { let q = f, loop = false; for (let k = 0; k < 6 && q >= 0; k++) { if (q === p) loop = true; q = fore[q]; } if (!loop) { fore[p] = f; back[f] = p; } } }
  // the two sides of a thin line lead to its middle. What lies beside a point: the colour before and behind it
  const colour = (x, y, k) => { const X = Math.min(w - 1, Math.max(0, Math.floor(x))), Y = Math.min(h - 1, Math.max(0, Math.floor(y))); return C[(Y * w + X) * 4 + k]; };
  const hem = new Float32Array(n), mate = new Int32Array(n).fill(-1), broad = new Float32Array(n), contrast = new Float32Array(n);
  for (let p = 0; p < n; p++) {
    const most = Math.min(9, Math.max(2.6, SLIM / size(EX[p], EY[p], NX[p], NY[p]))); let best = most;
    for (const s of [1, -1]) for (let d = 0.8; d < best + 0.7; d += 0.5) { // across the line, to the other side
      const X = Math.floor(EX[p] + NX[p] * s * d), Y = Math.floor(EY[p] + NY[p] * s * d); let hit = false;
      for (const j of [Y * w + X, Y * w + X + (Math.abs(NX[p]) > Math.abs(NY[p]) ? w : 1), Y * w + X - (Math.abs(NX[p]) > Math.abs(NY[p]) ? w : 1)]) { const q = id[j]; if (q < 0 || q === p || NX[p] * NX[q] + NY[p] * NY[q] > -0.75) continue; const dx = EX[q] - EX[p], dy = EY[q] - EY[p], across = (dx * NX[p] + dy * NY[p]) * s, side = Math.abs(-dx * NY[p] + dy * NX[p]); if (across > 0.6 && across < best && side < 1.2) { best = across; mate[p] = q; broad[p] = across * s; hit = true; } }
      if (hit) break;
    }
    // a stripe along the edge of a panel goes on over the edge, on the other half of the car: its middle is that edge
    if (mate[p] < 0 && Math.max(Math.abs(NX[p]), Math.abs(NY[p])) > 0.97) { const far = 0.021 / size(EX[p], EY[p], NX[p], NY[p]), a = Math.abs(NX[p]) > 0.5 ? Math.sign(NX[p]) : 0, b = a ? 0 : Math.sign(NY[p]); for (const s of [1, -1]) for (let d = 1; d < Math.min(7, far + 1); d++) { const x = Math.floor(EX[p]) + a * s * d, y = Math.floor(EY[p]) + b * s * d; if (x < 0 || y < 0 || x >= w || y >= h || !real[y * w + x]) { const at = a ? (a * s > 0 ? x : x + 1) - EX[p] : (b * s > 0 ? y : y + 1) - EY[p]; if (Math.abs(at) > 1 && Math.abs(at) <= far) hem[p] = at * (a || b); break; } } }
    const r = mate[p] >= 0 ? Math.max(0.5, Math.abs(broad[p]) / 2) : 2; let c = 0; for (let k = 0; k < 3; k++) c = Math.max(c, Math.abs(colour(EX[p] + NX[p] * r, EY[p] + NY[p] * r, k) - colour(EX[p] - NX[p] * r, EY[p] - NY[p] * r, k))); contrast[p] = c;
  }
  const done = new Uint8Array(n), rows = [];
  const chain = (s) => { const r = []; let p = s; while (p >= 0 && !done[p]) { done[p] = 1; r.push(p); p = fore[p]; } if (p === s && r.length > 5) r.push(s); return r; };
  for (let p = 0; p < n; p++) if (!done[p] && back[p] < 0) rows.push(chain(p));
  for (let p = 0; p < n; p++) if (!done[p]) rows.push(chain(p));
  const out = [];
  /** Where a row runs along one rib and straight back along the next, those are two lines, without the bit between them. */
  const back_and_forth = (r) => {
    const parts = [], way = (a, b) => { const x = EX[r[b]] - EX[r[a]], y = EY[r[b]] - EY[r[a]], q = Math.hypot(x, y) || 1; return [x / q, y / q]; }; let from = 0;
    for (let i = 30; i + 30 < r.length; i++) {
      const a = way(i - 30, i - 8), b = way(i + 8, i + 30); const near = (u, v) => Math.hypot(EX[r[u]] - EX[r[v]], EY[r[u]] - EY[r[v]]); if (a[0] * b[0] + a[1] * b[1] > -0.98 || near(i - 8, i + 8) > 13 || near(i - 30, i + 30) > 15) continue; let j = Math.max(from + 1, i - 12), k = Math.min(r.length - 2, i + 20);
      const along = (q, v) => { const u = way(q - 1, q + 1); return u[0] * v[0] + u[1] * v[1] > 0.85; }; while (j < i + 20 && j + 2 < r.length && along(j, a)) j++; while (k > j + 1 && along(k, b)) k--;
      parts.push(r.slice(from, j + 1)); from = k; i = k + 24;
    }
    parts.push(r.slice(from)); return parts;
  };
  /** Takes the stripes along the edge of a panel out of a row. */
  const hemmed = (r) => {
    const runs = stretch(r.map((p) => hem[p] !== 0)).filter(([a, b]) => b - a > 30); if (!runs.length) return [r]; const rest = []; let from = 0;
    for (const [a, b] of [...runs, [r.length, r.length]]) { rest.push(r.slice(from, a)); from = b; if (b === a) break; const q = r.slice(a, b), c = q.map((p) => contrast[p]).sort((x, y) => x - y)[q.length >> 1]; if (c >= FAINT) out.push({ c, wide: 2 * Math.abs(hem[q[q.length >> 1]]), P: q.map((p) => [EX[p] + NX[p] * hem[p], EY[p] + NY[p] * hem[p]]) }); } return rest;
  };
  for (const r of rows) {
    if (r.length < 4) continue;
    // where a point has no partner, at a corner or a crossing, it goes with its neighbours, in stretches of thin and wide
    const pair = r.map((p) => mate[p] >= 0), share = pair.filter(Boolean).length / r.length; let part = [], state = null;
    const flush = () => { for (const q of state ? back_and_forth(part) : hemmed(part)) if (q.length > 3) { const c = q.map((p) => contrast[p]).sort((a, b) => a - b)[q.length >> 1]; if (c >= FAINT) out.push(middle(q, state, c)); } part = []; };
    const smooth = pair.map((_, i) => { let s = 0, m = 0; for (let k = Math.max(0, i - 6); k <= Math.min(r.length - 1, i + 6); k++) { s += pair[k]; m++; } return s / m > 0.5; });
    const turns = smooth.reduce((a, v, i) => a + (i && v !== smooth[i - 1] ? 1 : 0), 0); // one that keeps changing its mind is the same all along
    r.forEach((p, i) => { const thin = share > 0.8 ? true : share < 0.15 ? false : turns > 3 || (turns > 1 && Math.abs(share - 0.5) > 0.15) ? share > 0.55 : smooth[i]; if (state !== thin) { const last = part.at(-1); flush(); if (last !== undefined) part.push(last); state = thin; } part.push(p); }); flush();
  }
  function middle(r, thin, c) {
    if (!thin) return { c, wide: 0, P: r.map((p) => [EX[p], EY[p]]) };
    // along one row the line lies always on the same side, the lighter or the darker one; how far off, as most of the points nearby have it
    const B = r.map((p) => broad[p]), all = B.map(Math.abs).filter((v) => v).sort((a, b) => a - b), side = B.reduce((a, v) => a + Math.sign(v), 0) < 0 ? -1 : 1, near = (i) => { for (const m of [5, 15, 40, r.length]) { const s = B.slice(Math.max(0, i - m), i + m + 1).filter((v) => v * side > 0).sort((a, b) => a - b); if (s.length >= 3) return s[s.length >> 1]; } return 0; };
    const faint = r.map((p) => (mate[p] >= 0 ? Math.min(contrast[p], contrast[mate[p]]) : contrast[p])).sort((a, b) => a - b); // of its two sides the fainter one counts, whichever side the row came from
    return { c: faint[faint.length >> 1], wide: all[all.length >> 1] ?? 0, P: r.map((p, i) => { const v = near(i); return [EX[p] + NX[p] * v / 2, EY[p] + NY[p] * v / 2]; }) };
  }
  // both sides of a thin line gave the same middle: one of them is enough
  out.sort((p, q) => (q.wide > 0) - (p.wide > 0) || q.P.length - p.P.length);
  const seen = new Uint16Array(w * h), dir = (P, i) => { const a = P[Math.max(0, i - 2)], b = P[Math.min(P.length - 1, i + 2)]; return Math.round(Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI / 22.5 + 16) % 8; }, keep = [];
  for (const L of out) {
    // the row also meets itself where it goes round the end of a line and back
    const R = L.wide ? 1 : 2, n = L.P.length, ring = Math.hypot(L.P[0][0] - L.P[n - 1][0], L.P[0][1] - L.P[n - 1][1]) < 1, mark = (i) => { const x = Math.floor(L.P[i][0]), y = Math.floor(L.P[i][1]); if (x >= 0 && y >= 0 && x < w && y < h) seen[y * w + x] |= 1 << dir(L.P, i); }, free = [];
    for (let i = 0; i < n; i++) {
      const p = L.P[i], x = Math.floor(p[0]), y = Math.floor(p[1]), d = dir(L.P, i), bits = 1 << d | 1 << (d + 1) % 8 | 1 << (d + 7) % 8; let ok = true;
      for (let v = -R; ok && v <= R; v++) for (let u = -R; u <= R; u++) if (x + u >= 0 && y + v >= 0 && x + u < w && y + v < h && seen[(y + v) * w + x + u] & bits) { ok = false; break; }
      free.push(ok || (ring && !L.wide && i > n - 8)); if (L.wide && i >= 10 && free[i - 10]) mark(i - 10);
    }
    const all = free.filter(Boolean).length / n; if (all < 0.12) continue;
    const parts = []; if (all > 0.85) parts.push([0, n]); else for (const [a, b] of stretch(free)) if (b - a > 5) parts.push([a, b]);
    for (const [a, b] of parts) { for (let i = a; i < b; i++) mark(i); keep.push({ ...L, P: L.P.slice(a, b) }); }
  }
  // the short hooks round the end of a thin line go
  return on_and_on(single(keep, w, h).map(tidy)).map(steady).flatMap((l) => {
    if (!l.wide) return [l]; const P = l.P, n = P.length, cuts = [0], way = (a, b) => { const x = P[b][0] - P[a][0], y = P[b][1] - P[a][1], q = Math.hypot(x, y) || 1; return [x / q, y / q]; };
    for (let i = 3; i < n - 3; i++) { const a = way(i - 3, i), b = way(i, i + 3); if (a[0] * b[0] + a[1] * b[1] < 0.55 && i - cuts.at(-1) > 2) cuts.push(i); } if (cuts.length === 1) return [l]; cuts.push(n - 1);
    // a bend between two longer pieces belongs to the line; only where it turns back beside itself it is in two
    const parts = []; for (let k = 1; k < cuts.length; k++) { const [a, b] = [cuts[k - 1], cuts[k]]; if (b - a + 1 <= l.wide * 1.5 + 5) continue; const was = parts.at(-1); if (was) { const u = way(Math.max(was[0], was[1] - 6), was[1]), v = way(a, Math.min(b, a + 6)); if (u[0] * v[0] + u[1] * v[1] > -0.5 && a - was[1] < l.wide * 3 + 14) { was[1] = b; continue; } } parts.push([a, b]); }
    return parts.map(([a, b]) => ({ ...l, P: P.slice(a, b + 1) }));
  });
}
/** Rows that go on straight after a small gap, where another line crosses them, are one. */
function on_and_on(L) {
  const ends = L.flatMap((l, i) => { const P = l.P, n = P.length, m = Math.min(n - 1, 9); return n < 5 ? [] : [{ i, e: 0, p: P[0], d: dir2(P[m], P[0]) }, { i, e: 1, p: P[n - 1], d: dir2(P[n - 1 - m], P[n - 1]) }]; }), pairs = [], grid = new Map(), cell = 12;
  ends.forEach((a, k) => { a.k = k; const q = Math.floor(a.p[0] / cell) + Math.floor(a.p[1] / cell) * 1e5; if (!grid.has(q)) grid.set(q, []); grid.get(q).push(a); });
  for (const a of ends) for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) for (const b of grid.get(Math.floor(a.p[0] / cell) + u + (Math.floor(a.p[1] / cell) + v) * 1e5) ?? []) {
    if (b.k <= a.k || a.i === b.i || ((L[a.i].wide > 0) !== (L[b.i].wide > 0) && L[L[a.i].wide ? b.i : a.i].P.length > 45)) continue; const x = b.p[0] - a.p[0], y = b.p[1] - a.p[1], l = Math.hypot(x, y), on = -(a.d[0] * b.d[0] + a.d[1] * b.d[1]), side = Math.abs(x * a.d[1] - y * a.d[0]); const bend = l > 2.5 && l < 12 && on > 0.72 && (x * a.d[0] + y * a.d[1]) / l > 0.88 && -(x * b.d[0] + y * b.d[1]) / l > 0.88; if (!bend && (l > 9 || on < 0.94 || side > 1.3 || x * a.d[0] + y * a.d[1] < -1)) continue; pairs.push([l + side * 3, a.k, b.k]);
  }
  pairs.sort((a, b) => a[0] - b[0]); const mate = new Map(), done = new Set(), out = []; for (const [, a, b] of pairs) if (!mate.has(a) && !mate.has(b)) { mate.set(a, b); mate.set(b, a); } if (!mate.size) return L;
  const walk = (k) => { const P = []; while (!done.has(ends[k].i)) { const { i, e } = ends[k], Q = L[i].P; done.add(i); P.push(...(e ? Q.slice().reverse() : Q)); const next = mate.get(k ^ 1); if (next === undefined) break; k = next; } return P; }; // k: the end by which one comes in
  ends.forEach((a) => { if (!mate.has(a.k) && !done.has(a.i)) out.push({ ...L[a.i], P: walk(a.k) }); }); ends.forEach((a) => { if (!done.has(a.i)) out.push({ ...L[a.i], P: walk(a.k) }); }); L.forEach((l, i) => { if (!done.has(i)) out.push(l); }); return out;
}
/** Small dents in a straight line, where something else touches it, go. */
function steady(l) {
  const P = l.P, n = P.length, r = 20, pairs = [[0, 2 * r], [0, r], [r, 2 * r], [3, 2 * r - 3], [6, 2 * r - 6], [0, 2 * r - 7], [7, 2 * r], [3, 2 * r - 10], [10, 2 * r - 3]]; if (n <= 2 * r) return l;
  const fit = (a) => { // the line through two of the points from a on that most others lie on
    let best = null; for (const [j, k] of pairs) { const o = P[a + j], u = dir2(o, P[a + k]); let on = 0, most = 0; for (let i = a; i <= a + 2 * r; i++) { const v = Math.abs((P[i][0] - o[0]) * -u[1] + (P[i][1] - o[1]) * u[0]); if (v < 0.22) on++; if (v > most) most = v; } if (!best || on > best.on) best = { on, most, u, o }; if (on === 2 * r + 1) break; }
    return best.on < 0.6 * (2 * r + 1) || best.most > 1.9 ? null : best;
  }, fits = Array.from({ length: n - 2 * r }, (_, a) => fit(a));
  const off = (f, p) => (p[0] - f.o[0]) * -f.u[1] + (p[1] - f.o[1]) * f.u[0], on = (f, i) => Math.abs(off(f, P[i])) < 0.3;
  const way = P.map((p, i) => { // a dent has the line on both sides of it, the beginning of a curve hasn't
    let best = null; for (const q of [i - r, i - r + 6, i - r - 6, i - 2 * r, i]) { const a = Math.min(n - 1 - 2 * r, Math.max(0, q)), f = fits[a]; if (!f || a + 2 * r < i || (best && f.on <= best.on + 2)) continue; if (!on(f, i)) { let x = 0, y = 0; for (let k = a; k < i; k++) x += on(f, k); for (let k = i + 1; k <= a + 2 * r; k++) y += on(f, k); if (x < 4 || y < 4) continue; } best = f; }
    if (!best) return null; const v = off(best, p); return Math.abs(v) > 1.9 || Math.abs(v) < 0.3 ? null : [best.u[1] * v, -best.u[0] * v];
  });
  return { ...l, P: P.map((p, i) => { let v = way[i], f = 1; for (let k = 1; !v && k < 9; k++) { v = way[i - k] ?? way[i + k]; f = 1 - k / 9; } return v ? [p[0] + v[0] * f, p[1] + v[1] * f] : p; }).map((p, i, Q) => (way[i] || !i || i === n - 1 ? p : [(Q[i - 1][0] + 2 * p[0] + Q[i + 1][0]) / 4, (Q[i - 1][1] + 2 * p[1] + Q[i + 1][1]) / 4])) };
}
/** The last few points of a thin line turn round its end: they go. */
function tidy(l) {
  const n = l.P.length, m = Math.ceil(l.wide / 2) + 2; if (!l.wide || n < 6 * m) return l; if (Math.hypot(l.P[0][0] - l.P[n - 1][0], l.P[0][1] - l.P[n - 1][1]) < 3) return l;
  const trim = (P) => { const u = dir2(P[3 * m], P[m]); for (let i = m; i > 0; i--) { const v = dir2(P[i], P[i - 1]); if (u[0] * v[0] + u[1] * v[1] < 0.94) { const q = P[i], e = P[0], k = Math.max(0, (e[0] - q[0]) * u[0] + (e[1] - q[1]) * u[1]); return [[q[0] + u[0] * k, q[1] + u[1] * k], ...P.slice(i)]; } } return P; };
  return { ...l, P: trim(trim(l.P).reverse()).reverse() };
}
const stretch = (f) => { const o = []; for (let i = 0, a = -1; i <= f.length; i++) { if (f[i] && a < 0) a = i; if (!f[i] && a >= 0) { o.push([a, i]); a = -1; } } return o; };
/** A dark line with a light one right beside it, as grooves are painted, is one line: the fainter one goes. With one on both sides it is a bar, which keeps its two outer ones. */
function single(L, w, h) {
  const map = new Int32Array(w * h).fill(-1), way = new Float32Array(w * h), turned = (P, k) => { const a = P[Math.max(0, k - 3)], b = P[Math.min(P.length - 1, k + 3)]; return Math.atan2(b[1] - a[1], b[0] - a[0]); };
  const put = (l, k, i) => { const x = Math.floor(l.P[k][0]), y = Math.floor(l.P[k][1]); if (x >= 0 && y >= 0 && x < w && y < h) { map[y * w + x] = i; way[y * w + x] = turned(l.P, k); } };
  L.forEach((l, i) => { if (l.wide) l.P.forEach((_, k) => put(l, k, i)); });
  const beside = (l, i, k) => { // how many sides have a fainter line right there, and how many a stronger one
    const P = l.P, n = P.length, a = P[Math.max(0, k - 3)], b = P[Math.min(n - 1, k + 3)], dx = b[0] - a[0], dy = b[1] - a[1], q = Math.hypot(dx, dy) || 1, nx = -dy / q, ny = dx / q, f = Math.atan2(dy, dx); let faint = 0, strong = 0;
    for (const s of [1, -1]) for (let d = 1.5; d < 9; d += 0.7) { const x = Math.floor(P[k][0] + nx * d * s), y = Math.floor(P[k][1] + ny * d * s); if (x < 0 || y < 0 || x >= w || y >= h) break; const j = map[y * w + x]; if (j < 0 || j === i || Math.abs(Math.cos(way[y * w + x] - f)) < 0.85) continue; if (!l.wide) { if (d < 5.5 && L[j].c > l.c * 1.5) strong++; } else if (d < (l.wide + L[j].wide) / 2 + 1.3) { if (L[j].c > l.c + 2 || (Math.abs(L[j].c - l.c) <= 2 && j < i)) strong++; else faint++; } break; }
    return [faint, strong];
  };
  const bars = L.map((l, i) => (l.wide ? l.P.map((_, k) => beside(l, i, k)[0] === 2) : []));
  L.forEach((l, i) => bars[i].forEach((b, k) => { if (b) put(l, k, -1); }));
  return L.flatMap((l, i) => {
    if (!l.wide && l.c > 40) return [l]; const P = l.P, n = P.length, go = new Float32Array(n); for (let k = 0; k < n; k++) go[k] = bars[i][k] || beside(l, i, k)[1] ? 1 : 0;
    if (l.wide && n < 18) { const k = n >> 1, d = [P[Math.min(n - 1, k + 3)][0] - P[Math.max(0, k - 3)][0], P[Math.min(n - 1, k + 3)][1] - P[Math.max(0, k - 3)][1]], q = Math.hypot(...d) || 1, f = Math.atan2(d[1], d[0]); let long = false; for (const s of [1, -1]) for (let e = 1.5; e < 7; e += 0.7) { const x = Math.floor(P[k][0] - d[1] / q * e * s), y = Math.floor(P[k][1] + d[0] / q * e * s), j = x >= 0 && y >= 0 && x < w && y < h ? map[y * w + x] : -1; if (j >= 0 && j !== i && L[j].P.length > 4 * n && Math.abs(Math.cos(way[y * w + x] - f)) > 0.85) long = true; } if (long) return []; } // a scrap beside a long line
    const share = go.reduce((a, b) => a + b, 0) / n; if (share < 0.1) return [l]; if (share > 0.9) return []; if (!l.wide) return share > 0.6 ? [] : [l];
    const smooth = Array.from(go, (_, k) => { let s = 0, m = 0; for (let j = Math.max(0, k - 5); j <= Math.min(n - 1, k + 5); j++) { s += go[j]; m++; } return s / m < 0.5; });
    return stretch(smooth).filter(([a, b]) => b - a > (share > 0.6 ? 30 : 5)).map(([a, b]) => ({ ...l, P: P.slice(a, b) }));
  });
}

/** What is nearly a circle becomes one, and what is nearly level or upright becomes just that: pictures are drawn with rulers and compasses. L: rows of points, { P }. */
function ideal(L, real, size, w, h, dabs) {
  for (const l of L) { const P = level(l.P); l.P = l.wide && P === l.P || l.wide && P.every((p, i) => p[0] === l.P[i][0] && p[1] === l.P[i][1]) ? soften(l.P) : P; }
  const rings = L.map((l) => { const [x, y] = l.P[l.P.length >> 1], k = size(x, y, 0, 1) / size(x, y, 1, 0); return circle(l.P, k); }), todo = new Set(rings.flatMap((r, i) => (r ? [i] : [])).sort((i, j) => rings[j].r * rings[j].span - rings[i].r * rings[i].span));
  const hole = (x, y) => x < 0 || y < 0 || x >= w || y >= h || !real[Math.floor(y) * w + Math.floor(x)], beside = (p) => [[3, 0], [-3, 0], [0, 3], [0, -3]].filter(([a, b]) => hole(p[0] + a, p[1] + b));
  for (const i of todo) { // those round one middle, the largest first
    const G = [...todo].filter((j) => Math.abs(rings[j].k - rings[i].k) < 1e-6 && Math.hypot(rings[j].x - rings[i].x, rings[j].y - rings[i].y) < 2.5); for (const j of G) todo.delete(j);
    let n = 0, x = 0, y = 0; for (const j of G) { const m = rings[j].span ** 2 * L[j].P.length; n += m; x += rings[j].x * m; y += rings[j].y * m; } x /= n; y /= n; const k = rings[i].k;
    for (const j of G) {
      const P = L[j].P, D = P.map((p) => Math.hypot(p[0] - x, p[1] * k - y)).sort((a, b) => a - b), r = D[D.length >> 1]; rings[j].r = r; const ring = Math.hypot(P[0][0] - P.at(-1)[0], P[0][1] - P.at(-1)[1]) < 1.5 && rings[j].span > 6;
      const turned = (p) => Math.atan2(p[1] * k - y, p[0] - x), put = (a) => [x + r * Math.cos(a), (y + r * Math.sin(a)) / k]; let way = 0, a0 = turned(P[0]), a = a0; for (const p of P) { let d = turned(p) - a; d -= Math.round(d / 2 / Math.PI) * 2 * Math.PI; way += d; a += d; }
      let from = a0, to = a0 + way; if (ring) to = from + Math.sign(way) * 2 * Math.PI; else { const s = Math.sign(way) * 0.5 / r; for (let n = 0; n < 10 && !hole(...put(from - s)) && beside(put(from)).length; n++) from -= s; for (let n = 0; n < 10 && !hole(...put(to + s)) && beside(put(to)).length; n++) to += s; }
      const m = Math.max(12, Math.round(Math.abs(to - from) * r)); L[j].P = Array.from({ length: m + 1 }, (_, i) => put(from + (to - from) * i / m)); if (ring) L[j].P[m] = L[j].P[0];
    }
    if (G.length > 2) { // spokes point at the middle, and end on a ring
      const R = G.map((j) => rings[j].r), last = Math.max(...R); for (const l of L) { if (l.P.length !== 2) continue; const [a, b] = l.P.map((p) => [p[0] - x, p[1] * k - y]), d = Math.hypot(b[0] - a[0], b[1] - a[1]), off = Math.abs(a[0] * b[1] - a[1] * b[0]) / d; if (off > 2.2 || d < 4 || Math.hypot(...a) > last + 4 || Math.hypot(...b) > last + 4 || a[0] * b[0] + a[1] * b[1] < 0) continue;
        const f = Math.atan2(a[1] + b[1], a[0] + b[0]); l.P = [a, b].map((p) => { let q = Math.hypot(...p); const near = R.reduce((u, v) => (Math.abs(v - q) < Math.abs(u - q) ? v : u)); if (Math.abs(near - q) < 4) q = near; return [x + q * Math.cos(f), (y + q * Math.sin(f)) / k]; }); } }
  }
  meet(L, hole); return knit(L, dabs);
}
/** The circle that a row of points lies on, if it goes round it for a sixth or more. k: how much longer a pixel is down than across. */
function circle(P, k) {
  const n = P.length; if (n < 12) return null; const ring = Math.hypot(P[0][0] - P[n - 1][0], P[0][1] - P[n - 1][1]) < 1.5, off = ring ? 0 : Math.floor(n / 8), M = P.slice(off, n - off).map((p) => [p[0], p[1] * k]); let Q = M, x = 0, y = 0, r = 0;
  for (let round = 0; round < 3; round++) {
    const m = Q.length, mx = Q.reduce((a, p) => a + p[0], 0) / m, my = Q.reduce((a, p) => a + p[1], 0) / m; let uu = 0, uv = 0, vv = 0, a = 0, b = 0; for (const p of Q) { const u = p[0] - mx, v = p[1] - my, s = u * u + v * v; uu += u * u; uv += u * v; vv += v * v; a += u * s / 2; b += v * s / 2; }
    const d = uu * vv - uv * uv; if (Math.abs(d) < 1e-6 * (uu + vv) ** 2) return null; const u = (a * vv - b * uv) / d, v = (b * uu - a * uv) / d; x = mx + u; y = my + v; r = Math.sqrt(u * u + v * v + (uu + vv) / m); if (r < 8 || r > 160) return null;
    Q = M.filter((p) => Math.abs(Math.hypot(p[0] - x, p[1] - y) - r) < (round ? 0.6 : 1.2)); if (Q.length < 0.7 * M.length) return null; // the ends of an open row bend into what it meets
  }
  if (P.some((p) => Math.abs(Math.hypot(p[0] - x, p[1] * k - y) - r) > 3) || Q.length < 0.7 * M.length) return null;
  let span = 0; for (let i = 1; i < n; i++) { let d = Math.atan2(P[i][1] * k - y, P[i][0] - x) - Math.atan2(P[i - 1][1] * k - y, P[i - 1][0] - x); d -= Math.round(d / 2 / Math.PI) * 2 * Math.PI; span += d; } span = Math.abs(span);
  return span > 1.05 && span < 6.6 ? { x, y, r, k, span } : null;
}
/** A thin line in a wide curve wavers with the pixels that it crosses: it is smoothed over as long a stretch as keeps it within half a pixel of where it was, so that corners stay. */
export function soften(P, most = 0.5, widest = 48, near = 1.5) {
  const n = P.length; if (n < 24) return P; const ring = Math.hypot(P[0][0] - P[n - 1][0], P[0][1] - P[n - 1][1]) < near, at = (i) => (ring ? P[((i % (n - 1)) + n - 1) % (n - 1)] : P[i]);
  const mean = (i, r) => { let x = 0, y = 0, m = 0; for (let k = -r; k <= r; k++) { const q = at(i + k), g = Math.exp(-3 * (k / r) ** 2); x += q[0] * g; y += q[1] * g; m += g; } return [x / m, y / m]; };
  const room = P.map((p, i) => { for (const r of [130, 95, 68, 48, 34, 24, 17, 12, 8, 5, 3]) { if (r > widest || r > n / 3 || (!ring && r > Math.min(i, n - 1 - i))) continue; const q = mean(i, r); if (Math.hypot(q[0] - p[0], q[1] - p[1]) < most) return r; } return 0; });
  const even = room.slice(); for (let i = 1; i < n; i++) even[i] = Math.min(even[i], even[i - 1] + 1); for (let i = n - 2; i >= 0; i--) even[i] = Math.min(even[i], even[i + 1] + 1);
  return P.map((p, i) => (even[i] > 1 ? mean(i, even[i]) : p));
}
/** A line that ends a little before another one, or a little past it, ends on it. */
function meet(L, hole) {
  const cell = 8, grid = new Map(), key = (x, y) => Math.floor(x / cell) + Math.floor(y / cell) * 1e5; L.forEach((l, i) => l.P.forEach((p, k) => { const q = key(p[0], p[1]); if (!grid.has(q)) grid.set(q, []); grid.get(q).push([i, k]); }));
  const moves = []; L.forEach((l, i) => {
    const P = l.P, n = P.length; if (n < 12 || Math.hypot(P[0][0] - P[n - 1][0], P[0][1] - P[n - 1][1]) < 2) return;
    for (const e of [0, 1]) {
      const q = (k) => P[e ? n - 1 - k : k], from = q(Math.min(n - 1, 12)), u = dir2(from, q(3)), p = q(0); let best = null;
      for (let d = -6; d <= 15; d += 0.5) { const x = p[0] + u[0] * d, y = p[1] + u[1] * d; if (best && d > best.d + 1) break;
        for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const [j, k] of grid.get(key(x + a * cell, y + b * cell)) ?? []) { if (j === i) continue; const o = L[j].P, r = o[k], h = Math.hypot(r[0] - x, r[1] - y); if (h > 0.8) continue; const m = o.length, v = dir2(o[Math.max(0, k - 4)], o[Math.min(m - 1, k + 4)]); if (Math.abs(u[0] * v[1] - u[1] * v[0]) < 0.8) continue; if (d > 8 && Math.min(k, m - 1 - k) > 15) continue; if (!best || h < best.h) best = { d, h, x, y }; } }
      if (best && Math.abs(best.d) < 2 && n > 60) for (const o of L) if (o !== l && o.P.length > 60) for (const r of [o.P[0], o.P.at(-1)]) { const x = r[0] - p[0], y = r[1] - p[1], d = x * u[0] + y * u[1]; if (d > 6 && d < 18 && Math.abs(x * u[1] - y * u[0]) < 1.6) best = { d, x: p[0] + u[0] * d, y: p[1] + u[1] * d }; } // the last of a row of ribs ends right ahead: this line ends there too
      if (best && best.d > 3 && n < 250 && L.filter((o) => { if (o === l || Math.abs(o.P.length - n) > 0.1 * n) return false; return [o.P[0], o.P.at(-1)].some((r) => { const x = r[0] - p[0], y = r[1] - p[1]; return Math.abs(x * u[0] + y * u[1]) < 3 && Math.abs(x * u[1] - y * u[0]) < 40 && Math.abs(x * u[1] - y * u[0]) > 3; }); }).length > 1) best = null; // the slats of a grille end side by side
      let edge = 0; if (n > 30 && Math.max(Math.abs(u[0]), Math.abs(u[1])) > 0.97) for (let d = 1; !edge && d < 11; d += 0.5) if (hole(p[0] + u[0] * d, p[1] + u[1] * d)) edge = d - 0.5;
      if (edge) moves.push([l, e, { d: edge, x: p[0] + u[0] * edge, y: p[1] + u[1] * edge }, u]); else if (best && Math.abs(best.d) > 0.3) moves.push([l, e, best, u]); // at the seam of two panels it goes on to the edge
    }
  });
  for (const [l, e, { d, x, y }, u] of moves) { const P = e ? l.P.slice() : l.P.slice().reverse(); if (d < 0) { while (P.length > 4 && (P.at(-1)[0] - x) * u[0] + (P.at(-1)[1] - y) * u[1] > 0) P.pop(); } P.push([x, y]); l.P = e ? P : P.reverse(); }
}
/** The corner of a frame that is open by a few pixels is closed, with a round one. */
function knit(L, dabs) {
  const ends = L.flatMap((l, i) => { const P = l.P, n = P.length; return !l.wide || n < 14 || l.P.length === 2 || Math.hypot(P[0][0] - P[n - 1][0], P[0][1] - P[n - 1][1]) < 2 ? [] : [{ i, p: P[0], d: dir2(P[4], P[0]) }, { i, p: P[n - 1], d: dir2(P[n - 5], P[n - 1]) }]; }), pairs = [], used = new Set(), made = [];
  ends.sort((a, b) => a.p[0] - b.p[0]); ends.forEach((a, k) => { for (let j = k + 1; j < ends.length && ends[j].p[0] - a.p[0] < 24; j++) { const b = ends[j], x = b.p[0] - a.p[0], y = b.p[1] - a.p[1], l = Math.hypot(x, y); if (l > 24 || l < 1 || (l > 12 && (Math.min(L[a.i].P.length, L[b.i].P.length) < 40 || (l > 16 && Math.abs(L[a.i].c - L[b.i].c) > 0.3 * L[a.i].c))) || a.d[0] * b.d[0] + a.d[1] * b.d[1] > 0.35 || (x * a.d[0] + y * a.d[1]) / l < 0.3 || -(x * b.d[0] + y * b.d[1]) / l < 0.3) continue; if (l > 6 && a.d[0] * b.d[0] + a.d[1] * b.d[1] < -0.85 && !dabs.some(([u, v]) => { const t = ((u - a.p[0]) * x + (v - a.p[1]) * y) / l / l; return t > 0.1 && t < 0.9 && Math.hypot(a.p[0] + x * t - u, a.p[1] + y * t - v) < 3; })) continue; // two lines in a row with nothing between them are two
    pairs.push([l, a, b]); } });
  for (const [l, a, b] of pairs.sort((u, v) => u[0] - v[0])) { if (used.has(a) || used.has(b)) continue; used.add(a).add(b); const c = a.p.map((v, k) => v + a.d[k] * l * 0.4), e = b.p.map((v, k) => v + b.d[k] * l * 0.4), m = Math.ceil(l), more = Array.from({ length: m }, (_, k) => { const t = (k + 1) / m, u = 1 - t; return [0, 1].map((q) => u * u * u * a.p[q] + 3 * u * u * t * c[q] + 3 * u * t * t * e[q] + t * t * t * b.p[q]); }); made.push(more); L[a.i].P = tail(L[a.i].P, a.p, more); }
  return made;
}
const tail = (P, p, more) => (P[0] === p ? [...more.slice().reverse(), ...P] : [...P, ...more]);
/** Stretches of a row that run level or upright but for small dents lose these. */
function level(P) {
  const n = P.length; if (n < 24) return P; const O = P.map((p) => p.slice());
  for (const a of [0, 1]) {
    const b = 1 - a, on = P.map((_, i) => { const p = P[Math.max(0, i - 9)], q = P[Math.min(n - 1, i + 9)]; return Math.abs(q[a] - p[a]) < 0.24 * Math.abs(q[b] - p[b]); });
    for (const [s, e] of stretch(on)) {
      if (e - s < 24) continue; let V = []; const mid = (x, y) => { const v = []; for (let i = x; i < y; i++) v.push(P[i][a]); v.sort((p, q) => p - q); return v[v.length >> 1]; }, m = mid(s, e); for (let i = s; i < e; i++) V.push(Math.abs(P[i][a] - m));
      if (V.some((v) => v > 2.2) || V.filter((v) => v < 0.7).length < 0.6 * V.length) continue; const t = Math.floor((e - s) / 4), [p, q, r, u] = [0, 1, 2, 3].map((k) => mid(s + k * t, s + k * t + t)); if (Math.max(p, q, r, u) - Math.min(p, q, r, u) > 0.45) continue;
      let i = s, j = e - 1; while (V[i - s] > 0.6) i++; while (V[j - s] > 0.6) j--;
      const bend = (k, z) => { if (k < 14 || k > n - 15) return false; const t = Math.min(n - 1, Math.max(0, k + 60 * z)), v = dir2(P[k], P[t]); return Math.abs(v[a]) < 0.35 && Math.abs(P[t][a] - m) > 0.9; }; if (bend(i, -1) || bend(j, 1)) continue; // part of a wide curve
      for (let k = i; k <= j; k++) O[k][a] = m; for (let d = 1; d < 9; d++) for (const [k, q] of [[i - d, i], [j + d, j]]) if (k >= 0 && k < n && (k < i || k > j)) O[k][a] = P[k][a] + (m - P[q][a]) * (1 - d / 9);
    }
  }
  return O;
}

/** Whether a faint border of two colours is only where the paint of the texture stops a little before the edge of its panel: on a curved part of the car it
 * follows that edge all the way, and bends into it. The real car has no line there. A seam next to an edge runs dead straight, and stays. */
function ragged(l, real, w, h, tris, car) {
  if (l.wide || l.c >= 50) return false; const A = l.P[0], B = l.P.at(-1), L = Math.hypot(B[0] - A[0], B[1] - A[1]); if (L && l.P.every(([x, y]) => Math.abs((x - A[0]) * (B[1] - A[1]) - (y - A[1]) * (B[0] - A[0])) < L)) return false;
  let n = 0; for (const [x, y] of l.P) { let bare = false; for (let v = -5; v < 6 && !bare; v++) for (let u = -5; u < 6; u++) { const X = Math.floor(x) + u, Y = Math.floor(y) + v; if (X < 0 || Y < 0 || X >= w || Y >= h || !real[Y * w + X]) { bare = true; break; } } n += bare; } if (n < 0.85 * l.P.length) return false;
  const [x, y] = l.P[l.P.length >> 1], { U, P } = car; let near = 1e9, turn = 0; for (const t of tris) { // how the car is turned there
    const u = (U[t * 6] + U[t * 6 + 2] + U[t * 6 + 4]) / 3 * w - x, v = (U[t * 6 + 1] + U[t * 6 + 3] + U[t * 6 + 5]) / 3 * h - y, d = u * u + v * v; if (d >= near) continue; near = d; const p = t * 9, a = [P[p + 3] - P[p], P[p + 4] - P[p + 1], P[p + 5] - P[p + 2]], b = [P[p + 6] - P[p], P[p + 7] - P[p + 1], P[p + 8] - P[p + 2]], c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; turn = Math.abs(c[0]) / (Math.hypot(...c) || 1); }
  return turn > 0.1;
}
/** The painted lines of one picture. tris: numbers of the triangles that use it. */
export function paint(picture, tris, car) {
  const { data, width: w, height: h } = picture, C = data.slice(), { cover, size } = used(tris, car.U, car.P, w, h), own = spread(C, cover, w, h, 4), taken = new Uint8Array(w * h);
  const { list, big } = areas(C, own, w, h), gone = new Uint8Array(w * h), { bars, zones } = grilles(C, own, cover, size, w, h, list, gone); for (const a of list) if (gone[a.s]) taken[a.s] = 1;
  const inside = (P) => zones.some(([a, b, c, d]) => P.every(([x, y]) => x >= a && y >= b && x <= c && y <= d)); // what is left of cut off holes
  const tiny = words(C, own, size, w, h, big, taken), shapes = small(C, own, size, w, h, taken, list).filter((s) => !inside([[s.x0, s.y0], [s.x1, s.y1]])); for (let i = 0; i < gone.length; i++) if (gone[i]) taken[i] = 0;
  let lines = edges(C, own, cover, size, w, h, taken).filter((l) => l.P.length > 16 || !inside(l.P)); const torn = lines.filter((l) => ragged(l, cover, w, h, tris, car));
  if (torn.reduce((n, l) => n + l.P.length, 0) > 600) lines = lines.filter((l) => !torn.includes(l)); // only where it goes on for a good part of a cab: a single short one may be real
  const made = ideal([...bars, ...lines], cover, size, w, h, shapes.map((s) => [(s.x0 + s.x1 + 1) / 2, (s.y0 + s.y1 + 1) / 2]));
  return { shapes: [...tiny, ...shapes.filter((s) => s.kind === 'letter' || s.holes || !made.some((P) => P.some(([x, y]) => Math.hypot(x - (s.x0 + s.x1 + 1) / 2, y - (s.y0 + s.y1 + 1) / 2) < 2.5)))], bars, lines, size };
}
