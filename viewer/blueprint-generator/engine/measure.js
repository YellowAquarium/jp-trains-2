// The sizes on the sheets, all read from the model: axles, body, roof, doors. Metres.
const OUTSIDE = /coupler|gangway|bellows|jumper|hose|aerial|mirror|ladder|step|wiper/i, WIRE = /panto/i;

export function measure(car) {
  const { P, M, D, count: n, materials, nodes } = car, name = materials.map((m) => m.name), wheels = [], cells = new Map();
  let all = 0, solid = 0, x0 = Infinity, x1 = -Infinity, w0 = Infinity, w1 = -Infinity, v0 = Infinity, v1 = -Infinity, wide = 0, l0 = Infinity, l1 = -Infinity; const walls = new Map(), far = new Map(), doors = new Map(), found = { panto: false, cab: false };
  for (let t = 0; t < n; t++) {
    const p = t * 9, k = name[M[t]], X = [P[p], P[p + 3], P[p + 6]], Y = [P[p + 1], P[p + 4], P[p + 7]], Z = [P[p + 2], P[p + 5], P[p + 8]], hi = Math.max(...Y), lo = Math.min(...Y), a = Math.min(...X), b = Math.max(...X), side = Math.max(...Z.map(Math.abs));
    if (/^wheel/.test(k)) wheels.push(a, b); if (WIRE.test(k)) found.panto = true; if (/^(cabgl|cabin|cablin|desk|wiper)/.test(k)) found.cab = true;
    all = Math.max(all, hi); if (!WIRE.test(k)) solid = Math.max(solid, hi);
    if (hi > 1.1) { l0 = Math.min(l0, a); l1 = Math.max(l1, b); }
    if (!OUTSIDE.test(k) && !WIRE.test(k) && hi > 0.7) { x0 = Math.min(x0, a); x1 = Math.max(x1, b); }
    if (!OUTSIDE.test(k) && lo > 1 && hi < 3.6 && side > 1.1) { w0 = Math.min(w0, a); w1 = Math.max(w1, b); const h = Math.round(side * 100); walls.set(h, (walls.get(h) ?? 0) + Math.hypot((P[p + 4] - P[p + 1]) * (P[p + 6] - P[p]) - (P[p + 7] - P[p + 1]) * (P[p + 3] - P[p])) / 2); far.set(h, Math.max(side, far.get(h) ?? 0)); }
    if (!OUTSIDE.test(k) && lo > 1 && hi < 3.6 && side > 0.8) { v0 = Math.min(v0, a); v1 = Math.max(v1, b); }
    const d = nodes[D[t]].door; if (d) { const q = `${d.side} ${d.number}`; const g = doors.get(q) ?? [d.side, Infinity, -Infinity]; g[1] = Math.min(g[1], a); g[2] = Math.max(g[2], b); doors.set(q, g); }
    if (!WIRE.test(k) && hi > 2.6) for (let i = Math.max(-400, Math.ceil(a / 0.1)); i <= Math.min(800, b / 0.1); i++) { // how high the middle of the car is, every 10 cm
      const h = top(X, Y, Z, i * 0.1); if (h > (cells.get(i) ?? 0)) cells.set(i, h);
    }
  }
  if (!Number.isFinite(w0)) { w0 = x0; w1 = x1; }
  let area = 0; for (const h of [...walls.keys()].sort((a, b) => b - a)) { area += walls.get(h); if (area > 1.5) { wide = far.get(h); break; } } // the walls, not a rail or a step on them
  // what stands out a little in the middle of an end is no part of the body; a nose, which gets wider bit by bit, is
  const end = (a, v, w) => (Math.abs(a - w) > 0.06 && Math.abs(a - w) < 0.6 && Math.abs(v - w) < 0.06 ? w : a), body = [end(x0, v0, w0), end(x1, v1, w1)];
  const often = new Map(); for (const h of cells.values()) { const k = Math.round(h / 0.02); often.set(k, [(often.get(k)?.[0] ?? 0) + 1, Math.max(h, often.get(k)?.[1] ?? 0)]); }
  const roof = [...often.values()].sort((a, b) => b[0] - a[0])[0]?.[1] ?? solid;
  wheels.sort((a, b) => a - b); const axles = []; for (let i = 0, a = 0; i < wheels.length; i++) if (i === wheels.length - 1 || wheels[i + 1] - wheels[i] > 0.3) { axles.push((wheels[a] + wheels[i]) / 2); a = i + 1; }
  const bogies = []; for (const x of axles) if (bogies.length && x - bogies.at(-1).at(-1) < 3.6) bogies.at(-1).push(x); else bogies.push([x]);
  const of = (s) => [...doors.values()].filter((d) => d[0] === s).map((d) => (d[1] + d[2]) / 2).sort((a, b) => a - b);
  return { all, solid, roof, body, width: wide * 2, long: [l0, l1], bogies, doors: { left: of('left'), right: of('right') }, ...found };
}
/** The height of a triangle over the middle of the car at x, or 0. */
function top(X, Y, Z, x) {
  const d = (X[1] - X[0]) * (Z[2] - Z[0]) - (X[2] - X[0]) * (Z[1] - Z[0]); if (Math.abs(d) < 1e-9) return 0;
  const z = 0.013, a = ((x - X[0]) * (Z[2] - Z[0]) - (X[2] - X[0]) * (z - Z[0])) / d, b = ((X[1] - X[0]) * (z - Z[0]) - (x - X[0]) * (Z[1] - Z[0])) / d; return a < 0 || b < 0 || a + b > 1 ? 0 : Y[0] + (Y[1] - Y[0]) * a + (Y[2] - Y[0]) * b;
}
