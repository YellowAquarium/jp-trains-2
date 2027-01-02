// Draws one car, away from the page so that the page stays quick. Gets the bytes of its .glb file, gives back its views and sizes, what the check found in them,
// and the contour lines of its nose, if it has a cab.
import { car } from './engine/glb.js';
import { Lines, draw, VIEWS } from './engine/draw.js';
import { measure } from './engine/measure.js';
import { finish, check } from './engine/check.js';
import { nose } from './engine/nose.js';

async function picture({ type, bytes }) {
  const image = await createImageBitmap(new Blob([bytes], { type }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), { width, height } = image, c = new OffscreenCanvas(width, height).getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' });
  c.drawImage(image, 0, 0); image.close(); const all = c.getImageData(0, 0, width, height); return { data: all.data, width, height };
}
const versions = new Set(Object.values(globalThis.parts ?? {})), mine = versions.size === 1 ? [...versions][0] : undefined; // see one_version.py

self.onmessage = async ({ data: { id, bytes, version } }) => {
  if (version !== mine) return self.postMessage({ id, version: mine, error: 'old' });
  try {
    const model = car(bytes), size = measure(model), pictures = {}; for (const [k, p] of Object.entries(model.pictures)) pictures[k] = await picture(p);
    const lines = new Lines(model, pictures), views = Object.fromEntries(Object.entries(VIEWS).map(([k, v]) => [k, finish(draw(lines, v))])), faults = check(views);
    for (const v of Object.values(views)) v.lines = v.lines.map(([w, c]) => [w, c]); self.postMessage({ id, version, size, views, faults, nose: size.cab ? nose(model) : null });
  } catch (e) { self.postMessage({ id, version, error: String(e?.message ?? e) }); }
};
