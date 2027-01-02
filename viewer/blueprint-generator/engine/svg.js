// Writes a sheet as an .svg file: everything as lines, letters too, so that it looks the same everywhere.
import { WIDTHS } from './sheet.js';
const f2 = (v) => String(+v.toFixed(2)), esc = (t) => t.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

/** Curves as path data in hundredths of a millimetre, straight ones as lines. */
export function data(C, k, x, y, close = false) {
  const T = (q) => [Math.round((x + q[0] * k) * 100), Math.round((y - q[1] * k) * 100)]; let out = '', at = null;
  for (const b of C) {
    const a = T(b[0]); if (!at || Math.max(Math.abs(a[0] - at[0]), Math.abs(a[1] - at[1])) > 1) { out += `M${a[0]} ${a[1]}`; at = a; }
    const p = b.slice(1).map(T), h = [b[3][0] - b[0][0], b[3][1] - b[0][1]], l = Math.max(Math.hypot(...h), 1e-9), off = Math.max(...[1, 2].map((i) => Math.abs(h[0] * (b[i][1] - b[0][1]) - h[1] * (b[i][0] - b[0][0])))) / l;
    if (off * k < 0.004) { if (p[2][0] !== at[0] || p[2][1] !== at[1]) out += `l${p[2][0] - at[0]} ${p[2][1] - at[1]}`; } else out += `c${p.map((q) => `${q[0] - at[0]} ${q[1] - at[1]}`).join(' ')}`; at = p[2];
  }
  return out.replace(/ -/g, '-') + (close ? 'z' : '');
}
export function svg(s) {
  const used = new Map(), body = [], glyph = (font, c) => { const k = font + c; if (!used.has(k)) used.set(k, [`g${used.size}`, s.letters[font][c][1]]); return used.get(k)[0]; };
  for (const o of s.b) {
    const paint = `fill="${o.fill ?? 'none'}"${o.stroke ? ` stroke="${o.stroke}" stroke-width="${o.width}"` : ''}${o.faint ? ` stroke-opacity="${o.faint}"` : ''}`;
    if (o.kind === 'path') body.push(`<path ${paint} d="${o.d.map((L) => `M${L.map((p) => `${f2(p[0])} ${f2(p[1])}`).join('L')}${o.close ? 'z' : ''}`).join('')}"/>`);
    else if (o.kind === 'box') body.push(`<rect x="${f2(o.x)}" y="${f2(o.y)}" width="${f2(o.w)}" height="${f2(o.h)}" rx="${o.r}" ${paint}/>`);
    else if (o.kind === 'curves') body.push(`<path ${paint} d="${o.d.map((b, i) => `${i ? '' : `M${b[0].map(f2).join(' ')}`}C${b.slice(1).map((p) => p.map(f2).join(' ')).join(' ')}`).join('')}"/>`);
    else if (o.kind === 'text') {
      let at = 0; const g = []; for (const c of o.t) { const l = s.letters[o.font][c]; if (l?.[1]) g.push(`<use href="#${glyph(o.font, c)}" x="${at}"/>`); at += l?.[0] ?? 500; }
      const k = o.em / 1000, t = `<g fill="${o.col}"${o.fade ? ` fill-opacity="${o.fade}"` : ''} transform="translate(${f2(o.x)} ${f2(o.y)})scale(${k.toFixed(5)})">${g.join('')}</g>`; body.push(o.matrix ? `<g transform="matrix(${o.matrix.map((v) => +v.toFixed(4)).join(' ')})">${t}</g>` : t);
    } else if (o.kind === 'view') {
      let t = `<g transform="scale(.01)"><g fill="none" stroke="#ffffff" stroke-linecap="round" stroke-linejoin="round">`;
      for (const w of [0.25, 0.5, 1, 2, 3]) { if (o.without.includes(w)) continue; const d = o.v.lines.filter((l) => l[0] === w).map((l) => data(l[1], o.scale, o.x, o.y)).join(''); if (d) t += `<path stroke-width="${(WIDTHS[w] * 100 * o.thin).toFixed(1)}" d="${d}"/>`; }
      const d = o.v.solid.map((q) => q.map((g) => data(g, o.scale, o.x, o.y, true)).join('')).join(''); body.push(`${t}</g>${d ? `<path fill="#ffffff" fill-rule="evenodd" d="${d}"/>` : ''}</g>`);
    } else if (o.kind === 'link') body.push(`<a href="${o.to}" target="_blank" rel="noopener"><rect class="link" x="${f2(o.x)}" y="${f2(o.y)}" width="${f2(o.w)}" height="${o.h}" fill="#000" fill-opacity="0"/>`);
    else if (o.kind === 'unlink') body.push('</a>');
  }
  const defs = [...used.values()].map(([i, d]) => `<path id="${i}" d="${d}" transform="scale(1 -1)"/>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${s.w}mm" height="${s.h}mm" viewBox="0 0 ${s.w} ${s.h}"><title>${esc(s.title)}</title><desc>${esc(s.about)}</desc><metadata>models ${esc(s.prints ?? '')}</metadata><defs>${defs}</defs>${body.join('')}</svg>`;
}
