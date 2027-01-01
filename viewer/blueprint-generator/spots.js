// The list of what the check found in the drawings of a train, each with its spot enlarged.
const WIDTH = { 3: 0.3, 2: 0.16, 1: 0.12, 0.5: 0.08, 0.25: 0.05 }, HALF = 0.3; // half the side of a picture, in metres on the car
const n = (v) => +v.toFixed(4), path = (C) => `M${n(C[0][0][0])} ${n(-C[0][0][1])}${C.map((c) => `C${c.slice(1).map((p) => `${n(p[0])} ${n(-p[1])}`).join(' ')}`).join('')}`;
const near = (C, x, y) => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (const q of C) for (const p of q) { a = Math.min(a, p[0]); b = Math.min(b, p[1]); c = Math.max(c, p[0]); d = Math.max(d, p[1]); } return c > x - HALF && a < x + HALF && d > y - HALF && b < y + HALF; };

/** The spot of a fault in its view, with a ring round it, as the address of a picture. */
export function spot(view, { x, y }, thick = 0.09) {
  const lines = view.lines.filter(([, C]) => near(C, x, y)).map(([w, C]) => `<path d="${path(C)}" stroke-width="${n(WIDTH[w] * thick)}"/>`), solid = view.solid.filter((s) => near(s[0], x, y)).map((s) => `<path d="${s.map(path).join('')}" fill="#fff" fill-rule="evenodd" stroke="none"/>`);
  return `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${n(x - HALF)} ${n(-y - HALF)} ${2 * HALF} ${2 * HALF}"><rect x="${n(x - HALF)}" y="${n(-y - HALF)}" width="1" height="1" fill="#0f3f78"/><g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">${lines.join('')}${solid.join('')}</g><circle cx="${n(x)}" cy="${n(-y)}" r="0.07" fill="none" stroke="#f90" stroke-width="0.008"/></svg>`)}`;
}
