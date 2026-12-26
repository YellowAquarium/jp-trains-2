// The map of Japan with the lines of a train, behind the button "Route map". Its data, routes.json, is fetched when the map is first opened, and
// routes-close.json, with the stations and every bend of the lines, when somebody zooms in.
//
// It opens on a view that fits the lines, with a small drawing of the whole country that shows where that is. The wheel zooms towards the cursor, a drag
// moves the map, two fingers do both, and a double click or double tap goes back to the first view. The stations appear once there is room for them.
import { t } from './words.js';

const SQUEEZE = 0.81; // how much shorter a degree of longitude is than one of latitude, in the middle of Japan
const COUNTRY = [128.6, 30.9, 146, 45.7]; // west, south, east, north, without the far islands
const WIDE = 459, HIGH = 330; // of the drawing, in its own units
const CREDIT = [130, HIGH - 18, WIDE, HIGH]; // the corner where the page puts the sources of the map
const PLACES = { // [longitude, latitude, how early its name is left out where it gets crowded]
  Sapporo: [141.35, 43.07, 1], Hakodate: [140.73, 41.77, 2], Asahikawa: [142.36, 43.76, 3], Kushiro: [144.38, 42.99, 3], Aomori: [140.74, 40.83, 2], Morioka: [141.14, 39.70, 2], Akita: [140.13, 39.72, 2],
  Sendai: [140.88, 38.26, 1], Yamagata: [140.33, 38.25, 3], Shinjo: [140.31, 38.76, 4], Fukushima: [140.46, 37.75, 3], Niigata: [139.06, 37.91, 2], Nagano: [138.19, 36.64, 2], Matsumoto: [137.96, 36.23, 4], Toyama: [137.21, 36.70, 3],
  Kanazawa: [136.65, 36.58, 2], Tsuruga: [136.08, 35.65, 4], Tokyo: [139.767, 35.681, 0], Shinjuku: [139.70, 35.69, 5], Ikebukuro: [139.711, 35.729, 6], Ueno: [139.777, 35.713, 6], Shibuya: [139.701, 35.658, 6], Shinagawa: [139.739, 35.629, 6],
  Yokohama: [139.622, 35.466, 3], Kawasaki: [139.697, 35.531, 6], Omiya: [139.624, 35.906, 4], Chiba: [140.113, 35.613, 3], Hachioji: [139.339, 35.656, 5], Tachikawa: [139.414, 35.698, 6], Kawagoe: [139.483, 35.907, 5],
  Odawara: [139.155, 35.256, 5], Atami: [139.078, 35.104, 5], Ito: [139.093, 34.975, 6], Kamakura: [139.55, 35.319, 6], Kurihama: [139.70, 35.232, 6], Narita: [140.315, 35.777, 5], Choshi: [140.827, 35.729, 6], Kisarazu: [139.927, 35.381, 6], Tateyama: [139.862, 34.997, 6], Katsuura: [140.312, 35.152, 6],
  Takasaki: [139.013, 36.322, 4], Utsunomiya: [139.899, 36.559, 4], Mito: [140.476, 36.371, 4], Iwaki: [140.89, 37.057, 4], Toride: [140.063, 35.896, 6], Kofu: [138.569, 35.667, 4], Shizuoka: [138.389, 34.972, 3], Hamamatsu: [137.735, 34.704, 4],
  Nagoya: [136.882, 35.171, 1], Maibara: [136.29, 35.315, 5], Kyoto: [135.759, 34.985, 2], Osaka: [135.495, 34.702, 1], Kobe: [135.195, 34.691, 3], Himeji: [134.69, 34.827, 4], Wakayama: [135.191, 34.232, 4], 'Kansai Airport': [135.244, 34.436, 5], Fukuchiyama: [135.118, 35.296, 5], Maizuru: [135.394, 35.469, 6],
  Okayama: [133.918, 34.666, 2], Yonago: [133.337, 35.425, 4], Izumo: [132.757, 35.361, 4], Hiroshima: [132.475, 34.397, 1], Takamatsu: [134.047, 34.351, 3], Matsuyama: [132.751, 33.841, 3], Fukuoka: [130.42, 33.59, 1], Karatsu: [129.969, 33.447, 5], Omuta: [130.445, 33.03, 5],
  Kumamoto: [130.689, 32.79, 3], Nagasaki: [129.87, 32.752, 3], Kagoshima: [130.542, 31.584, 2], Naha: [127.68, 26.212, 1],
};

const NEAREST = 0.045; // degrees of latitude from the top to the bottom, zoomed in all the way
const STEP = 0.0016; // how much of the size one unit of the wheel takes away
const ROOM = 7; // units between two stations, on average, before they are drawn

let data = null; // promise of routes.json
let close = null; // promise of routes-close.json

const unpack = (packed) => {
  const points = [];
  for (let i = 0, x = 0, y = 0; i < packed.length; i += 2) points.push([(x += packed[i]) / 1e4, (y += packed[i + 1]) / 1e4]);
  return shape(points);
};

/** Points with the box round them, so that a close view can skip what lies outside. */
function shape(points) {
  let [w, s, e, n] = [Infinity, Infinity, -Infinity, -Infinity];
  for (const [x, y] of points) { w = Math.min(w, x); e = Math.max(e, x); s = Math.min(s, y); n = Math.max(n, y); }
  return { points, box: [w, s, e, n] };
}

const json = async (name) => {
  const answer = await fetch(new URL(name, import.meta.url));
  if (!answer.ok) throw new Error(answer.status);
  return answer.json();
};

function fetchData() {
  data ??= json('routes.json').then((all) => {
    all.land = all.land.map(unpack);
    all.borders = all.borders.map(unpack);
    for (const line of Object.values(all.lines)) line[1] = line[1].map(unpack);
    for (const own of Object.values(all.trains)) for (const id in own) own[id] = own[id].map(unpack);
    return all;
  });
  data.catch(() => { data = null; }); // another try the next time
  return data;
}

function fetchClose() {
  close ??= json('routes-close.json').then((all) => {
    all.stations = all.stations.map(([x, y, japanese, name]) => ({ at: [x / 1e4, y / 1e4], japanese, name }));
    for (const lines of [all.lines, ...Object.values(all.trains)]) for (const id in lines) lines[id][0] = lines[id][0].map(unpack);
    return all;
  });
  close.catch(() => { close = null; });
  return close;
}

/** The part of the map to show for these points: with some room round them, no smaller than a town, and in the shape of the drawing. */
function around([w, s, e, n]) {
  let wide = Math.max((e - w) * SQUEEZE * 1.22, 0.1), high = Math.max((n - s) * 1.22, 0.1);
  if (wide / high < WIDE / HIGH) wide = (high * WIDE) / HIGH; else high = (wide * HIGH) / WIDE;
  return { x: (w + e) / 2, y: (s + n) / 2, high };
}

const edges = ({ x, y, high }, shape = WIDE / HIGH) => { const wide = (high * shape) / SQUEEZE; return [x - wide / 2, y - high / 2, x + wide / 2, y + high / 2]; };
const inside = ([w, s, e, n], [x, y]) => x > w && x < e && y > s && y < n;

function plotter([w, s, e, n], wide, high) {
  const at = ([x, y]) => [((x - w) / (e - w)) * wide, ((n - y) / (n - s)) * high];
  const path = (points) => {
    let d = '', lastX = NaN, lastY = NaN;
    for (const p of points) { // steps too small to see are left out
      const [x, y] = at(p);
      if (Math.abs(x - lastX) < 0.35 && Math.abs(y - lastY) < 0.35 && p !== points.at(-1)) continue;
      d += `${d ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
      lastX = x; lastY = y;
    }
    return d;
  };
  const near = ({ box: [a, b, c, d] }) => a < e && c > w && b < n && d > s;
  return { at, all: (list, end = '') => list.filter(near).map((l) => path(l.points) + end).join('') };
}

const width = (text) => [...text].reduce((sum, c) => sum + (c > '\u2e80' ? 11 : 5.9), 0);

/** Dots with their names, those that come first in the list first. A name that would lie on another one is left out, its dot is not. */
function label(list, at, taken, most) {
  const placed = [...taken], marks = [], texts = [];
  let count = 0;
  for (const { at: point, name, japanese, only } of list) {
    const [px, py] = at(point), long = width(name) + (japanese ? width(japanese) + 5 : 0);
    if (px < -2 || px > WIDE + 2 || py < -2 || py > HIGH + 2) continue;
    const left = px + long + 9 > WIDE; // the name goes on the other side of its dot at the edge
    const spot = left ? [px - long - 7, py - 6.5, px + 4, py + 6.5] : [px - 4, py - 6.5, px + long + 7, py + 6.5];
    const free = count < most && py > 8 && py < HIGH - 8 && !(left && spot[0] < 2) && !placed.some((p) => p[0] < spot[2] && p[2] > spot[0] && p[1] < spot[3] && p[3] > spot[1]);
    if (!free && !only) continue;
    marks.push(`<circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="2.6"/>`);
    if (!free) continue;
    placed.push(spot);
    count++;
    texts.push(`<text x="${(left ? px - 7 : px + 7).toFixed(1)}" y="${(py + 3.8).toFixed(1)}"${left ? ' text-anchor="end"' : ''}>${name}${japanese ? `<tspan dx="5" lang="ja">${japanese}</tspan>` : ''}</text>`);
  }
  return marks.join('') + texts.join('');
}

const CITIES = Object.entries(PLACES).sort((a, b) => a[1][2] - b[1][2]).map(([name, [x, y]]) => ({ name, at: [x, y] }));

/** The map for a train and the ids of its lines: `box` gets the drawing and hears the mouse. Returns the lines, for the list under it. */
export async function show(box, train, ids, credit) {
  const all = await fetchData();
  const mine = ids.filter((id) => all.lines[id]).map((id) => ({ id, colour: all.lines[id][0], planned: all.lines[id][2], tracks: all.trains[train.id]?.[id] ?? all.lines[id][1] }));
  const whole = mine.flatMap((l) => l.tracks.map((t) => t.box)).reduce((a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])]);
  const first = around(whole), length = (l) => l.tracks.reduce((sum, t) => sum + Math.hypot(t.box[2] - t.box[0], t.box[3] - t.box[1]), 0);
  // The longest first and widest, so that one that shares its tracks still shows
  const sorted = [...mine].sort((a, b) => length(b) - length(a)), step = Math.min(1.1, 3.4 / sorted.length);
  let others = Object.entries(all.lines).filter(([id, l]) => !ids.includes(id) && !l[2]).flatMap(([, l]) => l[1]);
  let view = { ...first }, stops = null, waiting = 0, corner = null;

  /** From now on with every bend and the stations. */
  const sharpen = () => {
    if (stops) return;
    stops = []; // asked for
    fetchClose().then((near) => {
      const lines = new Map(); // station: how many of the lines call there
      for (const l of mine) {
        const own = near.trains[train.id]?.[l.id] ?? near.lines[l.id];
        if (!own) continue;
        l.tracks = own[0];
        own[1].forEach((i, k) => lines.set(i, (lines.get(i) ?? 0) + 1 + (k === 0 || k === own[1].length - 1 ? 1 : 0)));
      }
      others = Object.entries(near.lines).filter(([id]) => !ids.includes(id)).flatMap(([, l]) => l[0]);
      const used = {}; // how many lines of any train call at each
      for (const [, list] of Object.values(near.lines)) for (const i of list) used[i] = (used[i] ?? 0) + 1;
      stops = [...lines].map(([i, n]) => ({ ...near.stations[i], weight: n * 2 + used[i], only: true })).sort((a, b) => b.weight - a.weight);
      render();
    }, () => { stops = null; });
  };

  const draw = () => {
    waiting = 0;
    const { at, all: plot } = plotter(edges(view), WIDE, HIGH), unit = HIGH / view.high, taken = [CREDIT];
    const own = sorted.map((l, i) => ({ d: plot(l.tracks), colour: l.colour, planned: l.planned, width: 3 + step * (sorted.length - 1 - i) }));
    let small = '';
    if (view.high < (COUNTRY[3] - COUNTRY[1]) * 0.62) {
      const wide = 96, high = 100, main = inside(COUNTRY, [view.x, view.y]) ? COUNTRY : [122.9, 24, 146, 45.7];
      const s = plotter(main, wide, high), here = edges(view), [x0, y0] = s.at([here[0], here[3]]), [x1, y1] = s.at([here[2], here[1]]);
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, rw = Math.max(7, x1 - x0), rh = Math.max(5, y1 - y0);
      // In the corner with the fewest points of the lines; it stays there
      const corners = [[6, 6], [WIDE - wide - 6, 6], [6, HIGH - high - 6], [WIDE - wide - 6, HIGH - high - 24]]; // above the credit
      const seen = corner ? [] : mine.flatMap((l) => l.tracks.flatMap((t) => t.points.map(at))), busy = ([x, y]) => seen.filter(([px, py]) => px > x - 4 && px < x + wide + 4 && py > y - 4 && py < y + high + 4).length;
      corner ??= corners.reduce((best, c) => (busy(c) < busy(best) ? c : best));
      const [x, y] = corner;
      taken.push([x - 4, y - 4, x + wide + 4, y + high + 4]);
      small = `<svg class="country" x="${x}" y="${y}" width="${wide}" height="${high}" viewBox="0 0 ${wide} ${high}"><rect class="sea" x=".5" y=".5" width="${wide - 1}" height="${high - 1}"/><path class="land" d="${s.all(all.land, 'z')}"/><rect class="here" x="${(cx - rw / 2).toFixed(1)}" y="${(cy - rh / 2).toFixed(1)}" width="${rw.toFixed(1)}" height="${rh.toFixed(1)}"/></svg>`;
    }
    // The stations in view, once they do not run into one another; before that, and off the lines, the cities
    const shown = stops?.length ? stops.filter((p) => inside(edges(view), p.at)) : [];
    const long = shown.length ? mine.reduce((sum, l) => sum + l.tracks.reduce((s, t) => s + reach(t.points, edges(view)), 0), 0) * unit : 0;
    const named = shown.length > 0 && long / shown.length > ROOM, both = view.high < 0.16;
    const cities = named ? CITIES.filter((c) => !stops.some((p) => Math.abs(p.at[0] - c.at[0]) < 0.02 && Math.abs(p.at[1] - c.at[1]) < 0.02)) : CITIES;
    const places = (named ? label(shown.map((p) => (both ? p : { ...p, japanese: '' })), at, taken, 60) : '') + (named && view.high < 0.5 ? '' : label(cities, at, named ? [...taken, ...shown.map((p) => { const [x, y] = at(p.at); return [x - 8, y - 9, x + 60, y + 9]; })] : taken, named ? 6 : 17));
    svg.innerHTML = `<path class="land" d="${plot(all.land, 'z')}"/><path class="borders" d="${plot(all.borders)}"/><path class="rails" d="${plot(others)}"/>`
      + `<path class="under" d="${own.map((l) => l.d).join('')}" stroke-width="${(5 + step * (own.length - 1)).toFixed(1)}"/>${own.map((l) => `<path class="own" d="${l.d}" stroke="${l.colour}" stroke-width="${l.width.toFixed(1)}"${l.planned ? ' stroke-dasharray="5 4"' : ''}/>`).join('')}`
      + `<g class="places">${places}</g>${small}`;
  };
  const render = () => { waiting ||= requestAnimationFrame(draw); };

  /** Zooms by a factor and keeps the point under the cursor where it is; then moves the map by some units. */
  const change = (factor, [px, py], [dx, dy] = [0, 0]) => {
    const high = Math.min(COUNTRY[3] - COUNTRY[1], Math.max(NEAREST, view.high * factor)), was = view.high / HIGH, is = high / HIGH;
    const x = view.x + ((px - WIDE / 2) * (was - is) - dx * is) / SQUEEZE, y = view.y - (py - HIGH / 2) * (was - is) + dy * is;
    view = { x: Math.min(COUNTRY[2], Math.max(123, x)), y: Math.min(COUNTRY[3], Math.max(24, y)), high };
    if (view.high < first.high * 0.8 || view.high < 0.6) sharpen();
    render();
  };

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', 'map');
  svg.setAttribute('viewBox', `0 0 ${WIDE} ${HIGH}`);
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', t('Map with the lines of the {0}', train.name));
  box.replaceChildren(svg);
  box.insertAdjacentHTML('beforeend', credit);
  const spot = (e) => { const r = svg.getBoundingClientRect(); return [((e.clientX - r.left) / r.width) * WIDE, ((e.clientY - r.top) / r.height) * HIGH]; };
  const fingers = new Map();
  let tapped = 0;
  svg.addEventListener('wheel', (e) => {
    e.preventDefault();
    change(Math.exp(Math.max(-240, Math.min(240, e.deltaY * [1, 34, 300][e.deltaMode])) * STEP), spot(e));
  }, { passive: false });
  svg.addEventListener('pointerdown', (e) => {
    if (e.button) return;
    fingers.set(e.pointerId, spot(e));
    svg.setPointerCapture(e.pointerId);
    svg.classList.add('held');
  });
  svg.addEventListener('pointermove', (e) => {
    const before = fingers.get(e.pointerId);
    if (!before) return;
    const now = spot(e);
    if (fingers.size > 1) {
      const other = [...fingers].find(([id]) => id !== e.pointerId)[1], apart = (p) => Math.max(8, Math.hypot(p[0] - other[0], p[1] - other[1]));
      change(apart(before) / apart(now), [(before[0] + other[0]) / 2, (before[1] + other[1]) / 2], [(now[0] - before[0]) / 2, (now[1] - before[1]) / 2]);
    } else change(1, now, [now[0] - before[0], now[1] - before[1]]);
    fingers.set(e.pointerId, now);
  });
  const release = (e) => { fingers.delete(e.pointerId); if (!fingers.size) svg.classList.remove('held'); };
  svg.addEventListener('pointerup', release);
  svg.addEventListener('pointercancel', release);
  svg.addEventListener('click', (e) => { // twice in a row: back to the first view
    if (e.timeStamp - tapped < 350) { view = { ...first }; render(); tapped = 0; } else tapped = e.timeStamp;
  });
  draw();
  return mine;
}

/** How long a line is within the view, in degrees of latitude. */
function reach(points, view) {
  let sum = 0;
  for (let i = 1; i < points.length; i++) if (inside(view, points[i])) sum += Math.hypot((points[i][0] - points[i - 1][0]) * SQUEEZE, points[i][1] - points[i - 1][1]);
  return sum;
}
