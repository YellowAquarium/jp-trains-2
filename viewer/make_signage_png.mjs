// Writes a .png version of every sign and icon in signage/, into a folder png/ beside the .svg files:
//
//   node viewer/make_signage_png.mjs [path of Chrome or Chromium]
//
// Run it after make_signage.mjs, which clears the folder. It needs Node.js and, installed with npm, playwright-core. The longer side is
// 1024 pixels, and 2048 for the wide or finely detailed ones. What is not drawn stays see-through.
import { mkdirSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { dirname, join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const OUT = join(dirname(fileURLToPath(import.meta.url)), 'signage');
const LARGE = /^(departure-board|scroll-bars)\//;
const names = readdirSync(OUT, { recursive: true }).map((n) => n.split(sep).join('/')).filter((n) => n.endsWith('.svg'));
const browser = await chromium.launch(process.argv[2] ? { executablePath: process.argv[2] } : { channel: 'chrome' });
const page = await browser.newPage();
for (const folder of new Set(names.map((n) => dirname(join(OUT, n))))) rmSync(join(folder, 'png'), { recursive: true, force: true });
for (const name of names) {
  const text = readFileSync(join(OUT, name), 'utf8'), [w, h] = text.match(/viewBox="\S+ \S+ (\S+) (\S+)"/).slice(1).map(Number);
  const scale = (LARGE.test(name) ? 2048 : 1024) / Math.max(w, h), width = Math.round(w * scale), height = Math.round(h * scale);
  await page.setViewportSize({ width, height });
  await page.setContent(`<style>body { margin: 0; } svg { display: block; } body > svg { width: ${width}px; height: ${height}px; }</style>${text}`);
  const folder = join(dirname(join(OUT, name)), 'png');
  mkdirSync(folder, { recursive: true });
  await page.screenshot({ path: join(folder, name.split('/').at(-1).replace('.svg', '.png')), omitBackground: true });
}
await browser.close();
console.log(`${names.length} .png files in ${relative(process.cwd(), OUT)}`);
