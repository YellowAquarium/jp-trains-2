// The sheets: an A3 page for each car, with the title block, and one for the whole set. Everything is in millimetres on paper, from the top left.
// A sheet is a list of things to draw, which svg.js and pdf.js write down in their own way.
import { VIEWS, view } from './draw.js';
import { round } from './curves.js';

export const COLOURS = { paper: '#0f3f78', ink: '#ffffff', soft: '#a9cdf2' }, WIDTHS = { 3: 0.3, 2: 0.16, 1: 0.12, 0.5: 0.08, 0.25: 0.05 };
export const SITE = 'https://jptrains-viewer.pages.dev/';
const { paper: BG, ink: FG, soft: DIM } = COLOURS, MED = 'Medium', SEMI = 'SemiBold', BOLD = 'Bold', CAP = 0.727;
const mm = (v) => String(Math.round(v * 200) * 5).replace(/\B(?=(\d{3})+$)/g, ',');
const SCALES = [20, 25, 30, 32, 40, 43.5, 45, 50, 55, 60, 64, 72, 76, 80, 87, 90, 95, 100, 105, 110, 115, 120, 125, 130, 140, 150, 160, 180, 200, 220, 250, 280, 300, 320, 350, 400, 450, 500, 600, 700, 800, 1000];

export class Sheet {
  constructor(letters, title, about, prints) { this.w = 420; this.h = 297; this.letters = letters; this.title = title; this.about = about; this.prints = prints; this.b = []; }
  add(t) { this.b.push(t); }
  /** Letters that the sheet's typeface doesn't have become a plain box of space. */
  long(t, h, font = MED) { let s = 0; for (const c of t) s += this.letters[font][c]?.[0] ?? 500; return s * h / CAP / 1000; }
  text(x, y, t, h, font = MED, anchor = 'l', col = FG, matrix = null) { // h: height of a capital, y: the line it stands on
    const wide = this.long(t, h, font); this.add({ kind: 'text', x: x - { l: 0, m: wide / 2, r: wide }[anchor], y, t, em: h / CAP, font, col, matrix }); return wide;
  }
  /** Straight lines: [[x, y], ...] each. */
  lines(L, width, col = FG, more = {}) { this.add({ kind: 'path', d: L, stroke: col, width, ...more }); }
  shape(P, fill, stroke = null, width = 0) { this.add({ kind: 'path', d: [P], close: true, fill, stroke, width }); }
  curves(C, width, col) { this.add({ kind: 'curves', d: C, stroke: col, width }); }
  view(v, scale, x, y, { without = [], thin = 1 } = {}) { this.add({ kind: 'view', v, scale, x, y, without, thin }); }
  /** A measure from a to b, at the given height; `from`: where its thin helper lines start. */
  dim(a, b, at, t, { upright = false, from = null, h = 1.7 } = {}) {
    const e = 0.9, L = [];
    if (upright) { L.push([[at, a], [at, b]]); for (const q of [a, b]) { L.push([[at - e, q + e], [at + e, q - e]]); if (from !== null) L.push([[from, q], [at - 1.2, q]]); } this.lines(L, 0.09, DIM); const x = at - 1.1, y = (a + b) / 2; this.text(0, 0, t, h, MED, 'm', DIM, [0, -1, 1, 0, x, y]); }
    else { L.push([[a, at], [b, at]]); for (const q of [a, b]) { L.push([[q - e, at + e], [q + e, at - e]]); if (from !== null) L.push([[q, from], [q, at + 1.2]]); } this.lines(L, 0.09, DIM); this.text((a + b) / 2, at - 0.9, t, h, MED, 'm', DIM); }
  }
  /** A small cube turned the way the drawing beside it is turned, with the names of the sides that show. The ring lies on the ground and points along the train. */
  cube(V, cx, cy, a, along, label) {
    const T = (p) => [cx + (p[0] * V.r[0] + p[1] * V.r[1] + p[2] * V.r[2]) * a, cy - (p[0] * V.u[0] + p[1] * V.u[1] + p[2] * V.u[2]) * a], g = -0.5, R = 0.86, d = V.d, plus = (...v) => [0, 1, 2].map((k) => v.reduce((s, q) => s + q[k], 0)), by = (v, k) => v.map((q) => q * k);
    const ring = (r) => Array.from({ length: 13 }, (_, i) => { const t = (i % 12) * Math.PI / 6; return [r * Math.cos(t), g, r * Math.sin(t)]; });
    for (const r of [R, R + 0.1]) this.curves(round(ring(r)).map((b) => b.map(T)), 0.12, DIM);
    if (along) { const u = [along, 0, 0], w = Math.abs(d[1]) < 0.1 ? [0, 1, 0] : [0, 0, 1], o = [0, g, 0]; if (Math.abs(d[0]) < 0.9) this.shape([plus(o, by(u, R + 0.5)), plus(o, by(u, R - 0.02), by(w, 0.24)), plus(o, by(u, R - 0.02), by(w, -0.24))].map(T), FG); }
    for (const [n, f, r] of [['FRONT', [-1, 0, 0], [0, 0, 1]], ['REAR', [1, 0, 0], [0, 0, -1]], ['LEFT', [0, 0, 1], [1, 0, 0]], ['RIGHT', [0, 0, -1], [-1, 0, 0]], ['TOP', [0, 1, 0], [1, 0, 0]]]) {
      if (f[0] * d[0] + f[1] * d[1] + f[2] * d[2] > -0.05) continue;
      let u = [f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0]]; if (n !== 'TOP' && u[1] < 0) u = by(u, -1);
      const c = by(f, 0.5), q = (i) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => T(plus(c, by(r, x * i), by(u, y * i))));
      this.shape(q(0.5), BG, FG, 0.22); this.shape(q(0.39), null, DIM, 0.08);
      const m = T(c), x = T(plus(c, r)), y = T(plus(c, by(u, -1))); this.text(0, 0.8, n, 1.6, BOLD, 'm', FG, [(x[0] - m[0]) / 10, (x[1] - m[1]) / 10, (y[0] - m[0]) / 10, (y[1] - m[1]) / 10, m[0], m[1]]);
    }
    if (along) this.text(cx, Math.max(...ring(R + 0.1).map((p) => T(p)[1])) + 3, label, 1.4, MED, 'm', DIM);
  }
  frame() {
    const { w, h } = this, L = []; for (let x = 20; x < w - 8; x += 10) L.push([[x, 8], [x, h - 8]]); for (let y = 18; y < h - 8; y += 10) L.push([[8, y], [w - 8, y]]);
    this.add({ kind: 'path', d: [[[0, 0], [w, 0], [w, h], [0, h]]], close: true, fill: BG }); this.lines(L, 0.1, FG, { faint: 0.07 }); this.add({ kind: 'path', d: [[[8, 8], [w - 8, 8], [w - 8, h - 8], [8, h - 8]]], close: true, stroke: FG, width: 0.35 });
  }
}
/** Text that fits into `wide`: smaller first, then cut short. */
function fitted(s, x, y, t, h, font, wide, col = FG, least = 0.62) { let k = h; while (k > h * least && s.long(t, k, font) > wide) k -= 0.1; while (t.length > 2 && s.long(t, k, font) > wide) t = `${t.slice(0, -2).trimEnd()}\u2026`; s.text(x, y, t, k, font, 'l', col); }
const rights = (set) => (set.unofficial ? 'Unofficial, do not distribute' : `\u00a9 ${set.year} ${set.credit}, CC BY-NC 4.0`);

// The order of the sheets: the cars, then the nose, and the whole set at the end
function block(s, set, big, mid, small, rows, sheet, now) {
  const w = 118, h = 62, x = 412 - w, y = 289 - h, n = set.cars.length, total = (n > 1 ? n + 1 : 1) + (set.noses?.length ?? 0);
  s.shape([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], BG, FG, 0.25);
  const at = x + 4 + s.text(x + 4, y + 6.4, 'JP Trains 2', 2.1, MED, 'l', DIM) + 4, t = SITE.split('//')[1].replace(/\/$/, ''), wide = s.long(t, 2.1);
  s.add({ kind: 'link', to: SITE, x: at, y: y + 3.3, w: wide, h: 4.7 }); s.text(at, y + 6.4, t, 2.1, MED, 'l', DIM); s.lines([[[at, y + 7.6], [at + wide, y + 7.6]]], 0.1, DIM); s.add({ kind: 'unlink' });
  s.text(x + w - 4, y + 6.4, `Sheet ${sheet} of ${total}`, 2.1, MED, 'r', DIM); s.text(x + w - 4, y + 12.6, `v${set.version}`, 2.1, SEMI, 'r'); s.text(x + w - 4, y + 16.4, set.date, 1.75, MED, 'r');
  fitted(s, x + 4, y + 15.2, big, 5.4, BOLD, w - 8 - Math.max(s.long(set.date, 1.75), 14) - 4, FG, set.unofficial ? 0.3 : 0.62); fitted(s, x + 4, y + 22.4, mid, 3.4, SEMI, w - 8); fitted(s, x + 4, y + 27.4, small, 2.1, MED, w - 8, DIM);
  const k = (w - 8) / Math.max(n, 6), yy = y + 31.5, size = Math.min(1.8, k * 0.3);
  set.cars.forEach((c, i) => { const on = i === now || !!now?.includes?.(i), a = x + 4 + i * k + 0.3, b = a + k - 0.6; s.add({ kind: 'box', x: a, y: yy, w: b - a, h: 5, r: 0.7, fill: on ? FG : null, stroke: FG, width: 0.14 }); s.text((a + b) / 2, yy + 2.5 + size / 2, c.number, size, on ? SEMI : MED, 'm', on ? BG : FG); });
  rows.forEach(([a, b], i) => { s.text(x + 4, yy + 10.2 + i * 4, a, 1.75, MED, 'l', DIM); fitted(s, x + 27, yy + 10.2 + i * 4, b, 1.75, MED, w - 31); });
  s.lines([[[x, y + h - 7], [x + w, y + h - 7]]], 0.12); const r = rights(set), left = `Drawn by ${set.credit}`, room = w - 12, k2 = Math.min(1.75, 1.75 * room / (s.long(r, 1.75) + s.long(left, 1.75))); s.text(x + 4, y + h - 2.6, left, k2); s.text(x + w - 4, y + h - 2.6, r, k2, MED, 'r');
}
const lengthOf = (c) => c.length ?? Math.ceil((Math.max(c.size.long[1], c.size.body[1]) - Math.min(c.size.long[0], c.size.body[0], 0)) * 10 - 0.2) / 10;
/** The scale of the car sheets: the largest usual one at which the longest car fits. */
export function scaleOf(set) { const l = Math.max(...set.cars.map(lengthOf)); return { l, one: SCALES.find((s) => l * 1000 / s <= 250.3) ?? 1000 }; }

export function carSheet(set, i, letters) {
  const car = set.cars[i], m = car.size, r = car.views, n = set.cars.length, { l, one } = scaleOf(set), sc = 1000 / one, s = new Sheet(letters, `${set.name}, car ${car.number}, ${car.type}`, `v${set.version}, ${set.date}. Top, front, both sides, rear and oblique view. ${rights(set)}`, car.print);
  s.frame(); const X0 = 90, FX = 50, RX = 371, half = m.width / 2 * sc, ahead = car.ahead, front = set.cars[i + (ahead ? -1 : 1)], rear = set.cars[i + (ahead ? 1 : -1)]; // ahead: the car's front points to the first car
  const towards = (c) => (c ? `towards car ${c.number}` : '');
  const yt = 19.06 + half; s.view(r.top, sc, X0, yt); s.text(X0, 15.5, 'Top', 2.1, SEMI);
  const top = Math.max(m.all, 4) * sc, rail = yt + half + 8.56 + top; s.lines([[[FX - 22, rail], [RX + 22, rail]]], 0.09, DIM);
  s.view(r.left, sc, X0, rail); s.view(r.front, sc, FX, rail); s.view(r.rear, sc, RX, rail); const ly = rail - Math.max(m.solid, 3.97) * sc - 2.6, py = m.all > 4.5 ? rail - m.all * sc - 2.6 : ly; s.text(X0, ly, 'Left side', 2.1, SEMI);
  const over = (x, a, b) => { s.text(x, b ? py - 3.2 : py, a, 2.1, SEMI, 'm'); if (b) s.text(x, py, b, 1.75, MED, 'm', DIM); }; over(FX, 'Front', towards(front)); over(RX, 'Rear', towards(rear));
  const px = (x) => X0 + x * sc, y1 = rail + 4.6, g = m.bogies.map((b) => (b[0] + b.at(-1)) / 2);
  for (const b of m.bogies) if (b.length > 1) s.dim(px(b[0]), px(b.at(-1)), y1, mm(b.at(-1) - b[0]), { from: rail + 0.6 });
  if (g.length > 1) s.dim(px(g[0]), px(g.at(-1)), y1 + 4.6, mm(g.at(-1) - g[0]), { from: y1 + 0.6 });
  s.dim(px(m.body[0]), px(m.body[1]), y1 + 9.2, mm(m.body[1] - m.body[0]), { from: rail + 0.6 }); s.dim(FX - half, FX + half, y1, mm(m.width), { from: rail + 0.6 });
  const hs = [m.roof]; if (m.solid > m.roof + 0.06) hs.push(m.solid); if (m.all > m.solid + 0.1) hs.push(m.all); hs.forEach((v, k) => s.dim(rail, rail - v * sc, FX - Math.max(half, 18.4) - 4.6 - k * 5.4, mm(v), { upright: true, from: k ? FX - Math.max(half, 18.4) - 4.6 : FX - half - 0.8 }));
  const rail2 = y1 + 15.7 + top, X2 = X0 + l * sc; s.lines([[[X0 - 4, rail2], [X2 + 6, rail2]]], 0.09, DIM); s.view(r.right, sc, X2, rail2); s.text(X0, rail2 - Math.max(m.solid, 3.97) * sc - 2.6, 'Right side', 2.1, SEMI);
  const q = m.doors.right.map((v) => X2 - v * sc).sort((a, b) => a - b), e = m.body.map((v) => X2 - v * sc).sort((a, b) => a - b), pts = [e[0], ...q, e[1]]; if (q.length) { for (let k = 1; k < pts.length; k++) s.dim(pts[k - 1], pts[k], rail2 + 4.6, mm((pts[k] - pts[k - 1]) / sc), { from: rail2 + 0.6 }); s.text(X2 + (car.size.cab ? 8 : 4), rail2 + 4.9, 'door centres', 1.5, MED, 'l', DIM); }
  // the pointer at each cube: the way to car 1, or from car 1 to the other end
  const first = i === 0, to = n > 1 ? set.cars[first ? n - 1 : 0].number : null, way = to === null ? 0 : (ahead ? -1 : 1) * (first ? -1 : 1), label = to === null ? '' : `to car ${to}`, high = Math.min(2.75 * sc, 34.4);
  s.cube(VIEWS.top, 69, yt, 9, way, label); s.cube(VIEWS.left, 76.6, rail - high, 7.4, way, label); s.cube(VIEWS.right, 76.6, rail2 - high, 7.4, way, label); s.cube(VIEWS.front, FX, py - 12, 9); s.cube(VIEWS.rear, RX, py - 12, 9);
  const y0 = rail2 + 8.5, [a0, z0, a1, z1] = r.oblique.box, W = 404 - 118 - 12, H = 286 - y0, k = Math.min(W / (a1 - a0), H / (z1 - z0), 13.5); s.view(r.oblique, k, 12 + (W - k * (a1 - a0)) / 2 - a0 * k, 286 - (H - k * (z1 - z0)) / 2 + z0 * k, { thin: Math.min(1, k / 12.5) });
  s.text(14, y0 + 3.2, 'Oblique', 2.1, SEMI); s.text(14, y0 + 6.6, 'not to scale', 1.75, MED, 'l', DIM); s.cube(VIEWS.oblique, 27, y0 + 22, 12, way, label);
  block(s, set, set.name, n > 1 || car.number !== '1' ? `Car ${car.number}: ${car.type}` : car.type, [car.kind, car.plate && `number ${car.plate}`].filter(Boolean).join(', '), [['Lines', set.lines || '\u2013'], ['Scale', `1:${one} when printed on A3`], ['Dimensions', 'in mm, measured from the 3D model']], i + 1, i); return s;
}

/** The noses of a set that are to be drawn, one for each that looks different: [{ nose, cars }], cars by their place in the set. */
export function noses(cars) {
  const out = []; cars.forEach((c, i) => {
    const n = c.nose; if (!n) return; const same = out.find((o) => { const a = o.nose.area, b = n.area; return Math.abs(a.length - b.length) < 2 && a.every((v, k) => Math.abs(v - (b[k] ?? v)) < (n.flat ? 0.12 : 0.06)); });
    if (same) same.cars.push(i); else out.push({ nose: n, cars: [i] });
  }); return out;
}
/** The nose as contour lines: every cut in the view that shows its shape, and as a thin straight line with its number in the other two. */
export function noseSheet(set, k, letters) {
  const { nose: o, cars } = set.noses[k], names = cars.map((i) => set.cars[i].number), which = `${names.length > 1 ? 'cars' : 'car'} ${names.join(', ').replace(/, ([^,]*)$/, ' and $1')}`, n = set.cars.length;
  const s = new Sheet(letters, `${set.name}, nose of ${which}`, `v${set.version}, ${set.date}. Contour lines of the nose every ${mm(o.step)} mm, from the side, above, the front and at an angle. ${rights(set)}`, cars.map((i) => set.cars[i].print).join(' ')); s.frame();
  const fit = (w, h, W, H) => SCALES.find((v) => w * 1000 / v <= W && h * 1000 / v <= H) ?? 1000, one = fit(o.end, o.high - (o.flat ? o.low : 0) + 2 * o.wide, 246, o.flat ? 236 : 176), two = fit(2 * o.wide, o.high - o.low, 106, 122), a = 1000 / one, b = 1000 / two, floor = o.flat ? o.low : Math.min(0, o.low), rail = 27 + o.high * a;
  const lines = (L, sx = 1) => ({ solid: [], lines: L.flatMap((l) => l.curves.map((c) => [l.main ? 1 : 0.5, sx === 1 ? c : c.map((q) => q.map(([x, y]) => [x * sx, y]))])) }), rim = (C) => ({ solid: [], lines: C.map((c) => [3, c]) });
  const X = 24, mid = rail - floor * a + 12 + o.wide * a, right = X + o.end * a, fx = 346, base = 30 + o.high * b;
  const thin = (L) => s.lines(L, 0.06, DIM, { faint: 0.55 }), tag = (x, y, t, strong, anchor = 'l', box = false) => { const h = strong ? 1.5 : 1.25, w = s.long(t, h, strong ? SEMI : MED), x0 = x - { l: 0, m: w / 2, r: w }[anchor]; if (box) s.shape([[x0 - 0.5, y - h - 0.45], [x0 + w + 0.5, y - h - 0.45], [x0 + w + 0.5, y + 0.45], [x0 - 0.5, y + 0.45]], BG); s.text(x, y, t, h, strong ? SEMI : MED, anchor, strong ? FG : DIM); };
  /** A row of numbers, as many as have room. */
  const row = (L, place, room, draw) => { const at = []; for (const l of [...L].sort((p, q) => q.main - p.main)) { const p = place(l); if (p === null || at.some((q) => Math.abs(q - p) < room)) continue; at.push(p); draw(p, l); } };
  // the cuts that are straight lines here
  const far = mid + o.wide * a + 2, sides = o.along.flatMap((l) => (l.at ? [l, { ...l, at: -l.at }] : [l])).map((l) => ({ at: l.at, main: l.main }));
  thin(o.cross.map((l) => [[X + l.at * a, 25], [X + l.at * a, far]])); thin(o.level.map((l) => [[X - 3, rail - l.at * a], [right + 1.5, rail - l.at * a]])); thin(sides.map((l) => [[X - 3, mid + l.at * a], [right + 1.5, mid + l.at * a]]));
  thin(o.level.map((l) => [[fx - o.wide * b - 1.5, base - l.at * b], [fx + o.wide * b + 1.5, base - l.at * b]])); thin(sides.map((l) => [[fx + l.at * b, base - o.high * b - 1.5], [fx + l.at * b, base - o.low * b + 1.5]]));
  row(o.cross, (l) => X + l.at * a, 5.6, (p, l) => tag(p, 24, mm(l.at), l.main, 'm')); row(o.level, (l) => rail - l.at * a, 2.4, (p, l) => tag(right + 2.2, p + 0.6, mm(l.at), l.main)); row(sides, (l) => mid + l.at * a, 2.4, (p, l) => tag(right + 2.2, p + 0.6, mm(Math.abs(l.at)), l.main));
  row(o.level, (l) => base - l.at * b, 2.4, (p, l) => tag(fx + o.wide * b + 2.2, p + 0.6, mm(l.at), l.main)); row(sides, (l) => fx + l.at * b, 6, (p, l) => tag(p, base - o.low * b + 4, mm(Math.abs(l.at)), l.main, 'm'));
  // the cuts as they are, and the outlines
  s.view(lines(o.along), a, X, rail); s.view(rim(o.side), a, X, rail); s.view(lines(o.level), a, X, mid); s.view(rim(o.top), a, X, mid); s.view(lines(o.cross), b, fx, base); s.view(rim(o.front), b, fx, base);
  const on = (l, axis, near) => { let best = null; for (const c of l.curves) for (const q of c) for (const p of [q[0], q[3]]) if (Math.abs(p[axis]) < near && (best === null || (axis ? p[0] < best : p[1 - axis] > best))) best = p[1 - axis]; return best; }; // where a cut passes the middle
  row(o.cross.filter((l) => l.main), (l) => { const y = on(l, 0, 0.12); return y === null ? null : base - y * b; }, 2.6, (p, l) => tag(fx, p + 0.75, mm(l.at), true, 'm', true)); row(o.level, (l) => { const x = on(l, 1, 0.12); return x === null ? null : X + x * a; }, 6.5, (p, l) => tag(p, mid + 0.6, mm(l.at), l.main, 'm', true));
  for (const [t, x, y] of [['Side', X, 17], ['Top', X, mid - o.wide * a - 3.4], ['Front', fx - o.wide * b, 17]]) s.text(x, y, t, 2.1, SEMI);
  s.text(X + s.long('Side', 2.1, SEMI) + 3, 17, 'distance from the tip', 1.5, MED, 'l', DIM); const foot = o.flat ? rail - o.low * a + 2 : rail + 5; s.text(right + 2.2, foot, 'over', 1.3, MED, 'l', DIM); s.text(right + 2.2, foot + 2, 'the rails', 1.3, MED, 'l', DIM); s.text(right + 2.2, far + 2, 'from the', 1.3, MED, 'l', DIM); s.text(right + 2.2, far + 4, 'middle', 1.3, MED, 'l', DIM);
  const v = o.oblique, [a0, z0, a1, z1] = v.box, beside = right < 150, top = beside ? 26 : far + 5, H = (beside ? 275 : 285) - top, W = beside ? 248 - right : 226, left = beside ? right + 36 : 58, q = Math.min(W / (a1 - a0), H / (z1 - z0)), ox = left + (W - q * (a1 - a0)) / 2 - a0 * q, oy = top + (H + q * (z1 - z0)) / 2 + z0 * q; s.view({ solid: [], lines: v.lines.map(([t, c]) => [t ? 1 : 0.5, c]) }, q, ox, oy, { thin: 0.9 }); s.view(rim(v.rim), q, ox, oy);
  const tx = beside ? right + 18 : 14, ty = beside ? 12 : top; s.text(tx, ty + 5, 'Oblique', 2.1, SEMI); s.text(tx, ty + 8.4, 'not to scale', 1.75, MED, 'l', DIM); s.cube(VIEWS.oblique, tx + 16, ty + 27, beside ? 9 : 11, 0, '');
  const y = base - o.low * b + 14; if (y < 205) { s.text(fx - 53, y, 'How to read it', 2.1, SEMI); (o.flat
    ? [`The front is cut every ${mm(o.step)} mm, up to ${mm(o.last)} mm from the tip.`, `The side and top views are cut every ${mm(o.grid)} mm.`, 'Lines that lie close together show a steep part, lines far apart a flat one.', 'The same cut has the same number in every view.', `The line is heavier every ${mm(o.big.cross)} mm in the front view, and every ${mm(o.big.rest)} mm in the others.`, 'Only the body is drawn, without the skirt, the coupler and small parts.']
    : [`The nose is cut every ${mm(o.step)} mm, and each cut is drawn as a line.`, 'Lines that lie close together show a steep part, lines far apart a flat one.', 'The same cut has the same number in every view.', `Every ${mm(o.big.rest)} mm the line is heavier.`]).forEach((t, i) => fitted(s, fx - 53, y + 4.6 + i * 3.4, t, 1.75, MED, 112, DIM)); }
  const first = set.cars[cars[0]], types = [...new Set(cars.map((i) => set.cars[i].type))].join(', ');
  block(s, set, set.name, `Nose, ${which}`, types || first.type, [['Lines', set.lines || '\u2013'], ['Scale', `1:${one}, front view 1:${two}, when printed on A3`], ['Dimensions', 'in mm, measured from the 3D model']], n + 1 + k, cars); return s;
}

/** Where the views of a car are on its sheet: { top: [x, y, scale], ... }. A place [u, v] of a view, in metres, is at x + u * scale and y - v * scale. */
export const placed = (sheet, views) => Object.fromEntries(Object.entries(views).flatMap(([name, v]) => sheet.b.filter((i) => i.kind === 'view' && i.v === v).map((i) => [name, [i.x, i.y, i.scale]])));

/** What is written all over a sheet that was made without a key. It is part of the picture, see flat.js. */
export const MARK = 'UNOFFICIAL | DO NOT DISTRIBUTE';
export function mark(s) {
  const h = 7, a = -28 * Math.PI / 180, [c, d] = [Math.cos(a), Math.sin(a)], wide = s.long(MARK, h, BOLD) + 16;
  for (let j = -9; j < 10; j++) for (let i = -3; i < 4; i++) { const x = (i + (j % 2) / 2) * wide, y = j * 27; s.add({ kind: 'text', x: 0, y: 0, t: MARK, em: h / CAP, font: BOLD, col: '#ff9900', fade: 0.5, matrix: [c, d, -d, c, 210 + x * c - y * d, 148.5 + x * d + y * c] }); }
  return s;
}

/** A view for a small scale: without the fine lines, but for the outer ones of windows and doors. */
function plain(v) {
  const loops = v.lines.flatMap((l) => { const c = l[1], a = c[0][0], b = c.at(-1)[3]; if (l[0] >= 0.5 && c.length > 2 && Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.02) { const x = c.flatMap((q) => [q[0][0], q[3][0]]), y = c.flatMap((q) => [q[0][1], q[3][1]]), o = { l, x0: Math.min(...x), x1: Math.max(...x), y0: Math.min(...y), y1: Math.max(...y) }; return [o]; } return []; });
  const keep = new Set(loops.filter((a) => a.l[0] === 0.5 && a.x1 - a.x0 > 0.3 && a.y1 - a.y0 > 0.3 && !loops.some((b) => b !== a && b.x0 < a.x0 + 1e-3 && b.x1 > a.x1 - 1e-3 && b.y0 < a.y0 + 1e-3 && b.y1 > a.y1 - 1e-3 && b.x1 - b.x0 < a.x1 - a.x0 + 0.4 && b.y1 - b.y0 < a.y1 - a.y0 + 0.4)).filter((a) => !loops.some((b) => b.l[0] > 0.5 && Math.abs(b.x0 - a.x0) < 0.15 && Math.abs(b.x1 - a.x1) < 0.15 && Math.abs(b.y0 - a.y0) < 0.15 && Math.abs(b.y1 - a.y1) < 0.15)).map((a) => a.l));
  return { ...v, lines: v.lines.filter((l) => l[0] >= 1 || keep.has(l)) };
}
/** The whole set, car 1 leading, and a list of its cars. */
export function setSheet(set, letters) {
  const n = set.cars.length, s = new Sheet(letters, `${set.name}, whole set`, `v${set.version}, ${set.date}. All ${n} cars from the side, car ${set.cars[0].number} leading. ${rights(set)}`, set.cars.map((c) => c.print).join(' ')), x0 = 24;
  s.frame(); s.text(x0, 19, `The whole set, car ${set.cars[0].number} leading`, 2.6, SEMI);
  const L = set.cars.map(lengthOf), size = Math.max(...L); let per, one, rows; // as few rows as leave the cars large enough
  for (rows = 1; rows < 9; rows++) { per = Math.ceil(n / rows); let long = 0; for (let i = 0; i < n; i += per) long = Math.max(long, L.slice(i, i + per).reduce((a, b) => a + b, 0) + set.cars.slice(i + 1, i + per).reduce((a, c) => a + c.gap, 0) + 0.45); one = SCALES.find((v) => v >= 150 && long * 1000 / v <= 368) ?? 1000; if (one <= 285) break; }
  const high = Math.max(...set.cars.map((c) => c.size.all)), down = (k) => 27.4 + Math.max(high * k, 18.57 * k / 3.571) + (rows - 1) * (high * k + 16.4 - 1.8); let k = 1000 / one;
  if (rows > 3) while (down(k) + 22 + 13 + n * 6 > 283 && one < 400) { one = SCALES.find((v) => v > one); k = 1000 / one; }
  const step = Math.max(5.2 * k + 14.4 - (rows > 3 ? 2 : 0), 20), first = 27.4 + 5.2 * k;
  let widest = 0; for (let i = 0; i < n; i += per) widest = Math.max(widest, x0 + (L.slice(i, i + per).reduce((a, b) => a + b, 0) + set.cars.slice(i + 1, i + per).reduce((a, c) => a + c.gap, 0) + 0.45) * k);
  for (let i = 0; i < n; i += per) {
    const rail = first + i / per * step; let x = x0 + (i === 0 || set.cars[i].size.cab ? 0.45 * k : 0);
    for (let j = i; j < Math.min(n, i + per); j++) {
      const c = set.cars[j]; if (j > i) x += c.gap * k; const w = L[j] * k;
      if (c.ahead) s.view(plain(c.views.left), k, x, rail, { thin: 0.5 }); else s.view(plain(c.views.right), k, x + w, rail, { thin: 0.5 });
      const mid = x + w / 2; s.text(mid, rail + 5.2, `Car ${c.number}`, 2.1, SEMI, 'm'); s.text(mid, rail + 8.6, c.type, Math.min(1.75, 1.75 * (w - 2) / s.long(c.type, 1.75)), MED, 'm', DIM); x += w;
    }
    s.lines([[[x0 - 3, rail], [Math.min(408, Math.max(x, widest) + 3), rail]]], 0.09, DIM);
  }
  const last = first + (rows - 1) * step, y = rows > 3 ? last + 21 : Math.max(last + 31, 110), row = Math.min(7.6, (283 - y - 8) / n), h = Math.min(1.9, row * 0.3), plates = set.cars.some((c) => c.plate), X = plates ? [x0, x0 + 14, x0 + 54, x0 + 92, x0 + 158] : [x0, x0 + 14, x0 + 58, x0 + 158];
  s.text(x0, y, 'Carriages', 2.6, SEMI); ['Car', 'Type', ...(plates ? ['Number'] : []), 'Kind', 'Sheet'].forEach((t, i) => s.text(X[i], y + 7, t, 1.75, MED, 'l', DIM)); const y0 = y + 7.8;
  set.cars.forEach((c, i) => { const at = y0 + i * row; s.lines([[[x0, at], [x0 + 168, at]]], 0.08, DIM); const b = at + row / 2 + h / 2 + 0.1; s.text(X[0], b, c.number, h, SEMI); fitted(s, X[1], b, c.type, h, MED, plates ? 38 : 42); if (plates) fitted(s, X[2], b, c.plate ?? '', h, MED, 36); fitted(s, X.at(-2), b, c.kind, h, MED, plates ? 62 : 96); s.text(X.at(-1), b, String(i + 1), h); }); s.lines([[[x0, y0 + n * row], [x0 + 168, y0 + n * row]]], 0.08, DIM);
  const v = set.cars[0].views.oblique, [a0, z0, a1, z1] = v.box, q = Math.min(196 / (a1 - a0), (219 - y - 2) / (z1 - z0)); s.view(v, q, 208 + (196 - q * (a1 - a0)) / 2 - a0 * q, 219 + z0 * q, { thin: Math.min(1, 0.09 * q) }); s.text(208, y, `Car ${set.cars[0].number}`, 2.1, SEMI); s.text(208, y + 3.4, 'not to scale', 1.75, MED, 'l', DIM);
  block(s, set, set.name, `${n}-car set`, set.note ?? '', [['Lines', set.lines || '\u2013'], ['Scale', `1:${one} when printed on A3`], ['Dimensions', 'on the carriage sheets, in mm']], n + 1 + (set.noses?.length ?? 0), -1); return s;
}
