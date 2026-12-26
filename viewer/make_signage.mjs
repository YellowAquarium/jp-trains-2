// Writes the signs and icons of the page as .svg files into signage/, so that anyone can use them on their own:
//
//   node viewer/make_signage.mjs
//
// The page itself does not load these files: it draws the same shapes from icons.js, style.css, index.html, dots.js and signs.js.
// Run this after a change to one of them, and commit signage/ with it. It needs only Node.js, version 22 or later.
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { DOTS } from './dots.js';
import { pictogram, staff } from './icons.js';

const HERE = dirname(fileURLToPath(import.meta.url)), OUT = join(HERE, 'signage');
const read = (name) => readFileSync(join(HERE, name), 'utf8').replaceAll('\r\n', '\n');
const only = (text, pattern, what) => { const m = text.match(pattern); if (!m) throw new Error(`${what} was not found`); return m[1]; };
const svg = (box, inside, size = '') => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${box}"${size}>${inside}</svg>\n`;
const inside = (markup) => only(markup, /^<svg[^>]*>([\s\S]*)<\/svg>$/, 'a drawing');
const files = {};

// The pictograms on their plates, as style.css frames them: a border of 1 and corners of 4 on 24
const PICTOGRAMS = { car: 'single-car', set: 'consist', meet: 'meeting-point', doors: 'doors', gear: 'settings', show: 'show', hide: 'hide', play: 'play', stop: 'stop', again: 'play-again', ask: 'information', sound: 'loudspeaker', locker: 'lockers', green: 'green-car', toilet: 'toilet', chair: 'wheelchair-space' };
for (const [id, name] of Object.entries(PICTOGRAMS)) {
  const plate = `<rect x=".5" y=".5" width="23" height="23" rx="3.5" fill="${id === 'green' ? '#1c9a4e' : '#ffffff'}" stroke="#16181a"/>`;
  files[`pictograms/${name}.svg`] = svg('0 0 24 24', `${plate}<svg x="1" y="1" width="22" height="22" viewBox="0 0 24 24">${inside(pictogram(id))}</svg>`);
}
files['pictograms/station-staff.svg'] = svg('320 156 1030 980', inside(staff));

const page = read('index.html');
for (const [id, name] of [['moon', 'dark-mode'], ['sun', 'light-mode']]) {
  files[`buttons/${name}.svg`] = svg('0 0 24 24', only(page, new RegExp(`<svg class="${id}"[^>]*>(.*?)</svg>`), id), ' fill="none" stroke="#16181a" stroke-width="1.7"');
}
files['site-icon.svg'] = `${decodeURIComponent(only(page, /<link rel="icon" href="data:image\/svg\+xml,([^"]*)"/, 'the icon of the page')).replaceAll("'", '"')}\n`;

// The clock, at eight minutes past ten
const clock = only(page, /<svg class="clock"[^>]*>([\s\S]*?)<\/svg>/, 'the clock').replace(/\s*\n\s*/g, '')
  .replace('id="hour"', 'transform="rotate(304 57.5 50)"').replace('id="minute"', 'transform="rotate(48 57.5 50)"');
files['platform-clock.svg'] = svg('0 0 115 100', clock);

// The trains of the scroll bars: from the side and from above, and brighter for while they are held
const style = read('style.css');
for (const [id, name] of [['side', 'e231-1000-side'], ['side-lit', 'e231-1000-side-bright'], ['above', 'e231-1000-above'], ['above-lit', 'e231-1000-above-bright']]) {
  files[`scroll-bars/${name}.svg`] = `${decodeURIComponent(only(style, new RegExp(`--${id}: url\\("data:image/svg\\+xml,([^"]*)"\\)`), id)).replaceAll("'", '"')}\n`;
}

// The sign for the end of the line, seen from the front, in millimetres: the measures of sign() in ends.js
const S = 140, W = 128, E = 52;
const kites = [-1, 1].flatMap((a) => [-1, 1].map((b) => `M0 0L${b * E} ${a * W}L${b * W} ${a * W}L${b * W} ${a * E}z`)).join('');
files['end-of-line.svg'] = svg('-150 -150 300 300', `<path fill="#17191b" d="M${-S} ${-S}H${S}V${S}H${-S}z"/><path fill="#f1f1ec" d="${kites}"/>`);

// The lights: every letter, and one example of the whole sign
const COLOURS = { green: '#a4f02c', orange: '#ff9a1f' }, TALL = 16;
const wide = (ch) => DOTS[ch].length / TALL * 4;
function lit(text, x, y) {
  let d = '';
  for (const ch of text) {
    const w = wide(ch), n = w / 4;
    for (let r = 0; r < TALL; r++) {
      const bits = parseInt(DOTS[ch].slice(r * n, (r + 1) * n), 16);
      for (let c = 0; c < w; c++) if (bits >> (w - 1 - c) & 1) d += `M${x + c} ${y + r}h.85v.85h-.85z`;
    }
    x += w;
  }
  return d;
}
const letters = Object.keys(DOTS).filter((ch) => ch !== ' '), rows = [[]];
for (const ch of letters) {
  if (rows.at(-1).reduce((n, c) => n + wide(c) + 4, 0) + wide(ch) > 400) rows.push([]);
  rows.at(-1).push(ch);
}
files['departure-board/letters.svg'] = svg(`0 0 408 ${rows.length * 20 + 4}`, `<path fill="#070605" d="M0 0H408V${rows.length * 20 + 4}H0z"/>` + rows.map((row, i) => {
  let x = 4;
  return `<path fill="${COLOURS.orange}" d="${row.map((ch) => { const d = lit(ch, x, 4 + i * 20); x += wide(ch) + 4; return d; }).join('')}"/>`;
}).join(''));
const right = (text, edge) => edge - [...text].reduce((n, ch) => n + wide(ch), 0);
const FONT = 'font-family="Noto Sans JP, Hiragino Sans, Yu Gothic, Meiryo, sans-serif" fill="#ffffff"';
files['departure-board/station-sign.svg'] = svg('0 0 420 118', `<path fill="#17181a" d="M0 0H420V118H0z"/><path fill="#55565a" d="M0 0H420V46H0z"/>`
  + `<path fill="#16a85a" d="M100 0H118V23H100z"/><path fill="#f59626" d="M100 23H118V46H100z"/>`
  + `<text x="12" y="22" font-size="18" font-weight="700" ${FONT}>東海道線</text><text x="12" y="38" font-size="12" ${FONT}>Tokaido Line</text>`
  + `<text x="130" y="22" font-size="18" font-weight="700" ${FONT}>E231系1000番台</text><text x="130" y="38" font-size="12" ${FONT}>E231-1000</text>`
  + `<g transform="translate(6 51) scale(1.6)"><path fill="#070605" d="M0 0H255V39H0z"/><path fill="${COLOURS.orange}" d="${lit('LOCAL', 4, 2)}${lit('10:08', right('10:08', 251), 21)}"/>`
  + `<path fill="${COLOURS.green}" d="${lit('15 CARS', right('15 CARS', 251), 2)}${lit('300 m', 4, 21)}"/></g>`);

mkdirSync(OUT, { recursive: true });
for (const name of readdirSync(OUT)) if (name !== 'README.md') rmSync(join(OUT, name), { recursive: true });
for (const [name, text] of Object.entries(files)) {
  mkdirSync(dirname(join(OUT, name)), { recursive: true });
  writeFileSync(join(OUT, name), text);
}
console.log(`signage/: ${Object.keys(files).length} files`);
