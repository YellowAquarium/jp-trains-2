// Writes sheets as one .pdf file, a page each, as lines all through. The address in the title block is a link there too.
// A sheet with a `photo`, { bytes, w, h } of a .jpg file, becomes that picture and nothing else.
import { WIDTHS } from './sheet.js';
const PT = 72 / 25.4, n3 = (v) => String(+v.toFixed(3)), rgb = (c) => [1, 3, 5].map((i) => n3(parseInt(c.slice(i, i + 2), 16) / 255)).join(' ');
const bytes = (t) => Uint8Array.from(t, (c) => c.charCodeAt(0) & 255);
async function pack(t) { const s = new Blob([bytes(t)]).stream().pipeThrough(new CompressionStream('deflate')); return new Uint8Array(await new Response(s).arrayBuffer()); }
/** Text of a document's properties, in any script. */
const words = (t) => `<FEFF${[...t].flatMap((c) => (c.codePointAt(0) > 0xffff ? [c.charCodeAt(0), c.charCodeAt(1)] : [c.charCodeAt(0)])).map((v) => v.toString(16).padStart(4, '0')).join('').toUpperCase()}>`;

function page(s) {
  const out = [`${n3(PT)} 0 0 ${n3(-PT)} 0 ${n3(s.h * PT)} cm 1 J 1 j`], links = [];
  const curves = (C, T) => { let d = '', at = null; for (const b of C) { const p = b.map(T); if (!at || Math.abs(at[0] - p[0][0]) + Math.abs(at[1] - p[0][1]) > 0.02) d += `${n3(p[0][0])} ${n3(p[0][1])} m `; d += `${p.slice(1).map((q) => `${n3(q[0])} ${n3(q[1])}`).join(' ')} c `; at = p[3]; } return d; };
  const rows = (L, close) => L.map((P) => `${P.map((p, i) => `${n3(p[0])} ${n3(p[1])} ${i ? 'l' : 'm'}`).join(' ')}${close ? ' h' : ''}`).join(' ');
  const paint = (o, d) => { if (o.faint) out.push('q /F gs'); if (o.fill) out.push(`${rgb(o.fill)} rg`); if (o.stroke) out.push(`${rgb(o.stroke)} RG ${o.width} w`); out.push(`${d} ${o.fill ? (o.stroke ? 'B' : 'f') : 'S'}`); if (o.faint) out.push('Q'); };
  for (const o of s.b) {
    if (o.kind === 'path') paint(o, rows(o.d, o.close));
    else if (o.kind === 'box') { const { x, y, w, h, r } = o, k = r * 0.4477; paint(o, `${n3(x + r)} ${n3(y)} m ${n3(x + w - r)} ${n3(y)} l ${n3(x + w - k)} ${n3(y)} ${n3(x + w)} ${n3(y + k)} ${n3(x + w)} ${n3(y + r)} c ${n3(x + w)} ${n3(y + h - r)} l ${n3(x + w)} ${n3(y + h - k)} ${n3(x + w - k)} ${n3(y + h)} ${n3(x + w - r)} ${n3(y + h)} c ${n3(x + r)} ${n3(y + h)} l ${n3(x + k)} ${n3(y + h)} ${n3(x)} ${n3(y + h - k)} ${n3(x)} ${n3(y + h - r)} c ${n3(x)} ${n3(y + r)} l ${n3(x)} ${n3(y + k)} ${n3(x + k)} ${n3(y)} ${n3(x + r)} ${n3(y)} c h`); }
    else if (o.kind === 'curves') paint(o, curves(o.d, (p) => p));
    else if (o.kind === 'text') {
      const k = o.em / 1000; let at = 0; out.push(`q ${rgb(o.col)} rg${o.matrix ? ` ${o.matrix.map((v) => +v.toFixed(5)).join(' ')} cm` : ''} ${+k.toFixed(6)} 0 0 ${-(+k.toFixed(6))} ${n3(o.x)} ${n3(o.y)} cm`);
      for (const c of o.t) { const l = s.letters[o.font][c]; if (l?.[1]) out.push(`${letter(l[1], at)} f`); at += l?.[0] ?? 500; } out.push('Q');
    } else if (o.kind === 'view') {
      const T = (q) => [o.x + q[0] * o.scale, o.y - q[1] * o.scale]; out.push('1 1 1 RG 1 1 1 rg');
      for (const w of [0.25, 0.5, 1, 2, 3]) { if (o.without.includes(w)) continue; out.push(`${n3(WIDTHS[w] * o.thin)} w`); for (const l of o.v.lines) if (l[0] === w) out.push(`${curves(l[1], T)}S`); }
      for (const q of o.v.solid) out.push(`${q.map((g) => `${curves(g, T)}h`).join(' ')} f*`);
    } else if (o.kind === 'link') links.push(o);
  }
  return { text: out.join('\n'), links };
}
/** The outline of a letter, from path data with relative lines and curves. */
function letter(d, at) {
  let x = 0, y = 0, out = ''; for (const [, op, rest] of d.matchAll(/([MlcZz])([^MlcZz]*)/g)) {
    const v = (rest.match(/-?\d+/g) ?? []).map(Number); if (op === 'M') { x = v[0] + at; y = v[1]; out += `${x} ${y} m `; }
    if (op === 'l') { x += v[0]; y += v[1]; out += `${x} ${y} l `; } if (op === 'c') { out += `${x + v[0]} ${y + v[1]} ${x + v[2]} ${y + v[3]} ${x + v[4]} ${y + v[5]} c `; x += v[4]; y += v[5]; } if (op === 'z') out += 'h ';
  } return out;
}
export async function pdf(sheets, { title, author, subject, marks }) {
  const parts = [], place = []; let long = 0; const add = (b) => { b = typeof b === 'string' ? bytes(b) : b; parts.push(b); long += b.length; }, object = (id, t) => { place[id] = long; add(`${id} 0 obj\n${t}\nendobj\n`); };
  add('%PDF-1.5\n%\xe2\xe3\xcf\xd3\n'); const n = sheets.length, first = 6; // 1 catalogue, 2 pages, 3 properties, 4 the faint grid, 5 bookmarks; then page, drawing, bookmark and link of each sheet
  const kids = []; for (let i = 0; i < n; i++) {
    const photo = sheets[i].photo, { text, links } = photo ? { text: `q ${n3(sheets[i].w * PT)} 0 0 ${n3(sheets[i].h * PT)} 0 0 cm /P Do Q`, links: [] } : page(sheets[i]), z = await pack(text), id = first + i * 4, s = sheets[i]; kids.push(`${id} 0 R`);
    object(id, `<</Type/Page/Parent 2 0 R/MediaBox[0 0 ${n3(s.w * PT)} ${n3(s.h * PT)}]/Contents ${id + 1} 0 R/Resources<</ExtGState<</F 4 0 R>>${photo ? `/XObject<</P ${id + 3} 0 R>>` : ''}>>${links.length ? `/Annots[${id + 3} 0 R]` : ''}>>`);
    place[id + 1] = long; add(`${id + 1} 0 obj\n<</Length ${z.length}/Filter/FlateDecode>>\nstream\n`); add(z); add('\nendstream\nendobj\n');
    object(id + 2, `<</Title ${words(marks[i])}/Parent 5 0 R/Dest[${id} 0 R/Fit]${i ? `/Prev ${id - 2} 0 R` : ''}${i < n - 1 ? `/Next ${id + 6} 0 R` : ''}>>`);
    if (photo) { place[id + 3] = long; add(`${id + 3} 0 obj\n<</Type/XObject/Subtype/Image/Width ${photo.w}/Height ${photo.h}/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length ${photo.bytes.length}>>\nstream\n`); add(photo.bytes); add('\nendstream\nendobj\n'); continue; }
    const l = links[0]; object(id + 3, l ? `<</Type/Annot/Subtype/Link/Border[0 0 0]/Rect[${[l.x, s.h - l.y - l.h, l.x + l.w, s.h - l.y].map((v) => n3(v * PT)).join(' ')}]/A<</S/URI/URI(${l.to})>>>>` : 'null');
  }
  object(1, `<</Type/Catalog/Pages 2 0 R/Outlines 5 0 R>>`); object(2, `<</Type/Pages/Count ${n}/Kids[${kids.join(' ')}]>>`); object(3, `<</Title ${words(title)}/Author ${words(author)}/Subject ${words(subject)}>>`); object(4, '<</CA .07>>'); object(5, `<</Type/Outlines/First ${first + 2} 0 R/Last ${first + (n - 1) * 4 + 2} 0 R/Count ${n}>>`);
  const from = long; add(`xref\n0 ${place.length}\n0000000000 65535 f \n${place.slice(1).map((v) => `${String(v).padStart(10, '0')} 00000 n \n`).join('')}trailer\n<</Size ${place.length}/Root 1 0 R/Info 3 0 R>>\nstartxref\n${from}\n%%EOF\n`);
  const all = new Uint8Array(long); let at = 0; for (const p of parts) { all.set(p, at); at += p.length; } return all;
}
