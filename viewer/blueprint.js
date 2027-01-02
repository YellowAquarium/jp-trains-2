// The sheet of a blueprint in its window, behind the button "Blueprint". Each sheet is an .svg file of its own, fetched when it is first looked at.
//
// It opens with the whole sheet in view, and moves about like the route map, see hold.js. It stays sharp however near one goes, as it is drawn anew each time.
import { hold } from './hold.js';

const NEAREST = 40; // times as large as at first
const kept = {}; // address: the file

/** Shows the file at `url` in `box`, which it fills. `wanted` tells whether it still is the one to show once it has come. `proved`, where it is given,
 * tells from the bytes of the file whether it may be shown at all. */
export async function show(box, url, name, wanted, proved) {
  kept[url] ??= fetch(url, { cache: 'no-cache' }).then(async (answer) => {
    if (!answer.ok) throw new Error(answer.status);
    const bytes = new Uint8Array(await answer.arrayBuffer());
    if (proved && !await proved(bytes)) throw new Error('not official');
    return new TextDecoder().decode(bytes);
  });
  kept[url].catch(() => { delete kept[url]; }); // another try the next time
  const text = await kept[url];
  if (!wanted()) return;
  const svg = document.importNode(new DOMParser().parseFromString(text, 'image/svg+xml').documentElement, true);
  if (svg.localName !== 'svg') throw new Error('not a drawing');
  const [left, top, wide, high] = svg.getAttribute('viewBox')?.trim().split(/[\s,]+/).map(Number) ?? [0, 0, parseFloat(svg.getAttribute('width')), parseFloat(svg.getAttribute('height'))];
  for (const [key, value] of [['width', '100%'], ['height', '100%'], ['role', 'img'], ['aria-label', name], ['preserveAspectRatio', 'xMidYMid meet']]) svg.setAttribute(key, value);
  svg.style.display = 'block';

  const middle = { x: left + wide / 2, y: top + high / 2 };
  let view = { ...middle, near: 1 }, waiting = 0;
  /** Units of the drawing in one pixel of the window: at first the whole sheet fits. */
  const unit = () => Math.max(wide / box.clientWidth, high / box.clientHeight) / view.near;
  const draw = () => {
    waiting = 0;
    if (!box.clientWidth || !box.clientHeight) return;
    const w = box.clientWidth * unit(), h = box.clientHeight * unit();
    svg.setAttribute('viewBox', [view.x - w / 2, view.y - h / 2, w, h].map((v) => +v.toFixed(3)).join(' '));
  };
  const render = () => { waiting ||= requestAnimationFrame(draw); };
  /** The middle of the view stays on the sheet, and in its own middle while all of it fits. */
  const within = (at, from, long, seen) => (seen >= long ? from + long / 2 : Math.min(from + long - seen / 2, Math.max(from + seen / 2, at)));

  const sheet = document.createElement('div');
  sheet.className = 'sheet-of';
  sheet.attachShadow({ mode: 'open' }).append(svg); // the styles and ids of the drawing stay its own
  hold(sheet, (e) => { const r = sheet.getBoundingClientRect(); return [e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2]; }, (factor, [px, py], [dx, dy] = [0, 0]) => {
    const was = unit();
    view.near = Math.min(NEAREST, Math.max(1, view.near / factor));
    const is = unit();
    view.x = within(view.x + px * (was - is) - dx * is, left, wide, box.clientWidth * is);
    view.y = within(view.y + py * (was - is) - dy * is, top, high, box.clientHeight * is);
    render();
  }, () => { view = { ...middle, near: 1 }; render(); });
  box.replaceChildren(sheet);
  draw();
  show.sizes?.disconnect();
  show.sizes = new ResizeObserver(render); // a phone that is turned, or a window that changes its size
  show.sizes.observe(box);
}
