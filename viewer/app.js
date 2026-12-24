// The page round the 3D stage: the list of trains, the switches and the row of cars.
//
// The address holds what is on show, so that it can be sent to someone:
//   #e231-1000                                 the whole consist
//   #e231-1000/car04_saro_e230_1000            one car
import { layOut } from './formation.js';
import { Stage } from './stage.js';

const FIRST = 'e231-1000'; // the train on show when the address names none
const $ = (id) => document.getElementById(id);
const root = new URL('../', import.meta.url);
const narrow = matchMedia('(max-width: 820px)');
const still = matchMedia('(prefers-reduced-motion: reduce)');

let trains = [];
let stage;
let now = { train: null, set: null, view: 'consist', car: 0 };

function make(tag, props = {}, ...children) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children);
  return e;
}

function say(text) {
  $('message').hidden = !text;
  $('message').textContent = text || '';
}

const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
const press = (group, key, value) => { for (const b of $(group).querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset[key] === value)); };

// ---------------------------------------------------------------- the list

const simple = (s) => s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9\u3040-\u9fff]+/g, ' ').trim();

function drawList() {
  let group = null, body = null;
  for (const t of trains) {
    if (t.group !== group) {
      group = t.group;
      body = make('section', {}, make('h2', { textContent: t.kind === 'placeholder' ? `Placeholders: ${group}` : group }));
      $('trains').append(body);
    }
    const b = make('button', { type: 'button', className: `train ${t.kind}` }, make('span', { className: 'name', textContent: t.name }), make('span', { className: 'count', textContent: plural(t.count, 'car') }));
    if (t.note) b.append(make('span', { className: 'note', textContent: t.note.replace(/,? ?\b\d+( \+ \d+)? cars\b/, '').replace(/^, /, '') }));
    b.addEventListener('click', () => {
      showList(false);
      if (location.hash === `#${t.id}`) open(); // the same one again, after it failed to load
      else location.hash = t.id;
    });
    body.append(b);
    t.button = b;
    t.words = simple([t.name, t.note, t.search, t.id, t.group, t.kind].join(' '));
  }
}

function filter() {
  const words = simple($('search').value).split(' ').filter(Boolean);
  const kind = $('kinds').querySelector('[aria-pressed="true"]').dataset.kind;
  let any = false;
  for (const t of trains) {
    const on = (!kind || t.kind === kind) && words.every((w) => t.words.includes(w));
    t.button.hidden = !on;
    any ||= on;
  }
  for (const s of $('trains').children) s.hidden = ![...s.querySelectorAll('button')].some((b) => !b.hidden);
  $('none').hidden = any;
  $('trains').scrollTop = 0;
}

function showList(on) {
  if (!narrow.matches && on) return;
  $('list').classList.toggle('shown', on);
  $('open').setAttribute('aria-expanded', String(on));
  if (narrow.matches) (on ? $('close') : $('open')).focus();
}

// ---------------------------------------------------------------- what is on show

/** The single cars of a set: each file once, in the order they stand, then the spare ones. */
function singles(train, set) {
  const files = [...new Set(set.cars.map((c) => c.file))].map((file) => ({ file, length: set.cars.find((c) => c.file === file).length }));
  return files.concat((train.spare ?? []).map((file) => ({ file, length: files[0].length })));
}

const nameOf = (train, file) => train.cars?.[file] ?? ['', train.kind === 'placeholder' ? train.name : file, ''];
const urlOf = (train, file) => new URL(`${train.path}/${encodeURIComponent(file)}.glb`, root).href;

/** The room that the words and buttons take, as shares of the picture: top, right, bottom, left. */
const edge = () => {
  const h = $('canvas').clientHeight || 1;
  return narrow.matches ? [100 / h, 0.05, 210 / h, 0.05] : [100 / h, 0.05, 130 / h, 0.05];
};

async function open() {
  const [id, file] = decodeURIComponent(location.hash.slice(1)).split('/');
  const train = trains.find((t) => t.id === id) ?? trains.find((t) => t.id === FIRST) ?? trains[0];
  const turn = (open.turn = {});

  if (train !== now.train) {
    for (const t of trains) t.button.removeAttribute('aria-current');
    train.button.setAttribute('aria-current', 'true');
    const r = train.button.getBoundingClientRect(), box = $('trains').getBoundingClientRect();
    if (r.top < box.top + 36 || r.bottom > box.bottom) train.button.scrollIntoView({ block: 'center' });
    $('name').textContent = train.name;
    $('about').textContent = train.note || plural(train.count, 'car');
    $('badge').hidden = train.kind !== 'placeholder';
    document.title = `${train.name}, Japanese Trains 2 model viewer`;
    $('cars').replaceChildren();
    $('car').textContent = '';
    now = { train: null };
    let set;
    try {
      const answer = await fetch(new URL(`${train.path}/formation.json`, root));
      if (!answer.ok) throw new Error(answer.status);
      set = layOut(await answer.json());
    } catch {
      if (open.turn === turn) { stage.clear(); say(`${train.name} could not be loaded. Check the connection and pick it again.`); }
      return;
    }
    if (open.turn !== turn) return;
    now = { train, set, singles: singles(train, set) };
  }

  const { set } = now;
  const car = file ? now.singles.findIndex((c) => c.file === file) : -1;
  now.view = car >= 0 ? 'car' : 'consist';
  now.car = Math.max(0, car);
  press('views', 'view', now.view);
  drawCars();

  const cars = now.view === 'consist' ? set.cars : [{ ...now.singles[now.car], x: 0, flip: false }];
  const all = now.singles.map((c) => urlOf(train, c.file));
  let shown = true;
  try {
    shown = await stage.show(cars.map((c) => ({ ...c, url: urlOf(train, c.file) })), train.track, {
      hold: all,
      outline: train.kind === 'placeholder',
      onProgress: (done, of) => say(done < of ? (of > 1 ? `Loading car ${done + 1} of ${of}` : 'Loading') : ''),
    });
    if (shown) say('');
  } catch (e) {
    if (!e.failed) throw e;
    say(e.failed.length === new Set(cars.map((c) => c.file)).size
      ? `${train.name} could not be loaded. Check the connection and pick it again.`
      : `${plural(e.failed.length, 'car')} could not be loaded: ${e.failed.map((u) => decodeURIComponent(u.split('/').pop().replace('.glb', ''))).join(', ')}`);
  }
  if (shown) stage.home({ consist: now.view === 'consist', edge: edge() });
}

function drawCars() {
  const { train, set, view } = now;
  const row = view === 'consist' ? set.cars : now.singles;
  const plain = train.kind === 'placeholder';
  $('cars').replaceChildren(...row.map((c, i) => {
    const [number, name, note] = nameOf(train, c.file);
    const b = make('button', { type: 'button', title: note }, make('b', { textContent: plain ? `Car ${view === 'consist' ? i + 1 : ''}`.trim() : number || 'Spare' }));
    if (!plain) b.append(make('span', { textContent: name }));
    b.setAttribute('aria-pressed', String(view === 'car' && i === now.car));
    b.addEventListener('click', () => pick(i));
    return b;
  }));
  $('cars').hidden = row.length < 2;
  $('cars').children[view === 'car' ? now.car : 0]?.scrollIntoView({ block: 'nearest', inline: 'center' });
  tell(view === 'car' ? row[now.car] : null);
}

/** Names one car above the row, or the set when there is none. */
function tell(c) {
  const { train, set } = now;
  if (!c) { $('car').textContent = `${plural(set.cars.length, 'car')}, ${Math.round(set.length)} m`; return; }
  const [number, name, note] = nameOf(train, c.file);
  $('car').textContent = [number ? `Car ${number}: ${name}` : name, note].filter(Boolean).join(', ');
}

/** The wheel over the row of cars moves the row: down is towards the later cars. */
function wheelCars(e) {
  if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return; // a pinch, or a sideways swipe that the browser scrolls by itself
  e.preventDefault();
  const row = $('cars'), unit = [1, 34, row.clientWidth][e.deltaMode]; // some browsers count in lines or pages, not in pixels
  row.scrollLeft += e.deltaY * unit;
}

function pick(i) {
  if (now.view === 'car') { location.hash = `${now.train.id}/${now.singles[i].file}`; return; }
  [...$('cars').children].forEach((b, k) => b.setAttribute('aria-pressed', String(k === i)));
  tell(now.set.cars[i]);
  stage.visit(i, { edge: edge(), smooth: !still.matches });
}

function change(view) {
  if (!now.train || view === now.view) return;
  // From the consist, go to the car that was picked there, or to the leading one
  const k = [...$('cars').children].findIndex((b) => b.getAttribute('aria-pressed') === 'true');
  const file = (now.set.cars[k] ?? now.set.cars[0]).file;
  location.hash = view === 'car' ? `${now.train.id}/${file}` : now.train.id;
}

/** Back to the view that this train or car opened with. */
function reset() {
  if (!now.train || !stage.box) return;
  if (now.view === 'consist') { press('cars', 'none', ''); tell(null); }
  stage.home({ consist: now.view === 'consist', edge: edge(), smooth: !still.matches });
}

// ---------------------------------------------------------------- light and dark

const page = document.documentElement;

function setMode(mode) { // the script at the top of index.html has picked the first one
  page.dataset.mode = mode;
  $('mode').setAttribute('aria-pressed', String(mode === 'dark'));
  $('mode').title = mode === 'dark' ? 'Switch to light mode' : 'Switch to dark mode';
  stage?.setMode(mode);
}

function swapMode() {
  const mode = page.dataset.mode === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('look', mode); } catch { /* storage switched off: it lasts until the page closes */ }
  setMode(mode);
}

// ---------------------------------------------------------------- start

async function start() {
  $('mode').addEventListener('click', swapMode);
  try {
    stage = new Stage($('canvas'));
    setMode(page.dataset.mode === 'dark' ? 'dark' : 'light');
  } catch {
    say('This browser could not start 3D graphics (WebGL 2), which the viewer needs.');
    return;
  }
  const size = () => stage.resize($('canvas').clientWidth, $('canvas').clientHeight, devicePixelRatio);
  new ResizeObserver(size).observe($('canvas'));
  size();
  try {
    const answer = await fetch(new URL('trains.json', import.meta.url), { cache: 'no-cache' });
    if (!answer.ok) throw new Error(answer.status);
    trains = await answer.json();
  } catch {
    say('The list of trains could not be loaded. Check the connection and reload the page.');
    return;
  }
  drawList();
  $('search').addEventListener('input', filter);
  for (const b of $('kinds').children) b.addEventListener('click', () => { press('kinds', 'kind', b.dataset.kind); filter(); });
  for (const b of $('views').children) b.addEventListener('click', () => change(b.dataset.view));
  $('reset').addEventListener('click', reset);
  $('cars').addEventListener('wheel', wheelCars, { passive: false });
  stage.onReset = reset;
  $('open').addEventListener('click', () => showList(true));
  $('close').addEventListener('click', () => showList(false));
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && $('list').classList.contains('shown')) showList(false); });
  addEventListener('hashchange', open);
  requestAnimationFrame(stage.frame);
  await open();
}

export const ready = start();
export const peek = () => ({ now, stage, trains }); // for the checks
