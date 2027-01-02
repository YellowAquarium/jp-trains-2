// The sheet of a blueprint in its window, behind the button "Blueprint". Each sheet is an .svg file of its own, fetched when it is first looked at.
//
// It opens with the whole sheet in view, and moves about like the route map, see hold.js. It stays sharp however near one goes, as it is drawn anew each time.
import { hold } from './hold.js';

const NEAREST = 40; // times as large as at first
const kept = {}; // address: the file

/** Shows the file at `url` in `box`, which it fills. `wanted` tells whether it still is the one to show once it has come. `proved`, where it is given,
 * tells from the bytes of the file whether it may be shown at all. `mark`, a place on the sheet ({ x, y, half, near } in its own units), gets a yellow box, and
 * the view goes from the whole sheet to it, `near` times as large as at first. */
export async function show(box, url, name, wanted, proved, mark) {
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
  const went = { at: 0 }; // on the way to a marked place
  const go = (t) => {
    if (!went.at || !svg.isConnected) return;
    const part = Math.min(1, Math.max(0, (t - went.at - 500) / 800)), slow = part * part * (3 - 2 * part), seen = (near) => Math.max(wide / box.clientWidth, high / box.clientHeight) / near;
    view.near = mark.near ** slow;
    const pull = mark.near > 1 ? (1 - 1 / view.near) / (1 - 1 / mark.near) : 1; // so that the place moves in a straight line
    view.x = within(middle.x + (mark.x - middle.x) * pull, left, wide, box.clientWidth * seen(view.near)); view.y = within(middle.y + (mark.y - middle.y) * pull, top, high, box.clientHeight * seen(view.near));
    draw(); if (part < 1) requestAnimationFrame(go); else went.at = 0;
  };
  const render = () => { waiting ||= requestAnimationFrame(draw); };
  /** The middle of the view stays on the sheet, and in its own middle while all of it fits. */
  const within = (at, from, long, seen) => (seen >= long ? from + long / 2 : Math.min(from + long - seen / 2, Math.max(from + seen / 2, at)));

  const sheet = document.createElement('div');
  sheet.className = 'sheet-of';
  sheet.attachShadow({ mode: 'open' }).append(svg); // the styles and ids of the drawing stay its own
  hold(sheet, (e) => { const r = sheet.getBoundingClientRect(); return [e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2]; }, (factor, [px, py], [dx, dy] = [0, 0]) => {
    went.at = 0;
    const was = unit();
    view.near = Math.min(NEAREST, Math.max(1, view.near / factor));
    const is = unit();
    view.x = within(view.x + px * (was - is) - dx * is, left, wide, box.clientWidth * is);
    view.y = within(view.y + py * (was - is) - dy * is, top, high, box.clientHeight * is);
    render();
  }, () => { went.at = 0; view = { ...middle, near: 1 }; render(); });
  box.replaceChildren(sheet);
  if (mark) {
    const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    for (const [key, value] of Object.entries({ x: mark.x - mark.half, y: mark.y - mark.half, width: 2 * mark.half, height: 2 * mark.half, fill: 'none', stroke: '#ffd400', 'stroke-width': 4, 'vector-effect': 'non-scaling-stroke' })) r.setAttribute(key, value);
    svg.append(r);
    went.at = matchMedia('(prefers-reduced-motion: reduce)').matches ? performance.now() - 1300 : performance.now(); requestAnimationFrame(go);
  }
  draw();
  show.sizes?.disconnect();
  show.sizes = new ResizeObserver(render); // a phone that is turned, or a window that changes its size
  show.sizes.observe(box);
}
