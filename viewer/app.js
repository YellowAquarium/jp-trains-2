// The page round the 3D stage: the list of trains, the switches and the row of cars.
//
// The address holds what is on show, so that it can be sent to someone:
//   #e231-1000                                 the whole consist
//   #e231-1000/car04_saro_e230_1000            one car
//   #e5+e6                                     two trains coupled up, see couples.json
//   #209-500@keihin-tohoku                     another livery than the first one, or @grey for the grey of the files
//   #e233-line-up                              a line-up of the showcase, see showcases.json
//
// The page opens with the list alone, as a menu, and loads no train before one is picked. A train that the address names is on offer at the
// top. Browsers keep a page silent until the first click, so this way even the first train arrives with its sound.
import { coupleUp, layOut, split } from './formation.js';
import { Stage } from './stage.js';
import { Board } from './board.js';
import { pictogram, staff, signsOf } from './icons.js';
import { strip, rows, coming, announcement, groups, coloursOf, together, seriesOf, carName } from './signs.js';
import * as sounds from './sounds.js';
import { bars } from './bars.js';
import { Cube } from './cube.js';
import { backdrop } from './daylight.js';
import { japanese, listed, speak, t, write } from './words.js';

const FIRST = 'e231-1000'; // the train on show when the address names none
const $ = (id) => document.getElementById(id);
const root = new URL('../', import.meta.url); // the main folder of the repo; on the site the page itself is in the main folder, and this stays there
const page = document.documentElement;
const PHONE = '(max-width: 820px), (max-height: 500px) and (pointer: coarse)'; // the second part is a phone held sideways, see style.css
const narrow = matchMedia(PHONE);
const sideways = matchMedia('(max-height: 500px) and (orientation: landscape) and (pointer: coarse)');
const still = matchMedia('(prefers-reduced-motion: reduce)');

let trains = [];
let lines = {}; // the names of the railway lines, see liveries.json
let formations = {}; // the real trains that differ from the sets in the models folder
let couples = []; // the trains that couple up, see couples.json
let stage;
let board; // the lights of the station sign
let now = { train: null, set: null, view: 'consist', car: 0, livery: null, mate: null }; // mate: the train that is coupled to it

const GREY = { id: 'grey', name: 'Grey', about: 'grey, as in the model files', colours: null, lines: [] };
// The last choice in the row of colours. It lies over the livery, which the station sign and the cars go on following
const WIRE = { id: 'wireframe', name: 'Wireframe', about: 'every line of the mesh, over a plain body' };
const MESH = '<svg viewBox="0 0 20 16" preserveAspectRatio="none" aria-hidden="true"><path fill="#6d757b" d="M0 0h20v16H0z"/><path fill="none" stroke="#ffffff" stroke-width="1" d="M0 8H20M6.700 0V16M13.300 0V16M0 8L6.700 0M0 16L13.300 0M6.700 16L20 0M13.300 16L20 8"/></svg>';
const PLAN = '<svg viewBox="0 0 20 16" preserveAspectRatio="none" aria-hidden="true"><path fill="#1d4f91" d="M0 0h20v16H0z"/><path fill="none" stroke="#ffffff" stroke-width="1" d="M2.500 4.500H17.500V10.500H2.500zM4.500 6.500H7V8.500H4.500zM9 10.500V6.500H11V10.500M13 6.500H15.500V8.500H13zM2.500 13.500H17.500M2.500 12.500V14.500M17.500 12.500V14.500"/></svg>'; // a car from the side, with its length under it
let wired = false;
let picked = false; // whether the menu has made way for a train
let left = false; // whether the visitor went back to the start from one, which the browser's way back then leads to
const PLAIN = ['#f3f4f0']; // the boxes that stand in for trains

function make(tag, props = {}, ...children) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children);
  return e;
}

/** The staff sign in the middle of the picture, with a line in Japanese and one in English. */
function say(text, jp = '') {
  $('message').hidden = !text;
  if (text) notice($('message'), jp, text);
}

function notice(box, jp, text) {
  box.innerHTML = staff;
  box.append(make('b', { lang: 'ja', textContent: jp }), make('span', { textContent: text }));
}

/** "10 cars", or whatever else there is of them. `one` and `more` are the phrases for one and for several, see words.js. */
const plural = (n, one = '{0} car', more = '{0} cars', ...rest) => t(n === 1 ? one : more, n, ...rest);
/** What a train is called on the page: in Japanese as on the railway, such as E231系1000番台, where it has such a name. */
const called = (train) => (japanese() && train.kind !== 'placeholder' && seriesOf(train)) || train.name;
/** Whether it is a line-up of several trains, see showcases.json. For most of the page it is one more train in the list. */
const isShow = (train) => train?.kind === 'showcase';
/** The name of a railway line. */
const lineName = (id) => (japanese() && lines[id].find((n) => /[^\x00-\x7f]/.test(n))) || lines[id][0];
const press = (group, key, value) => { for (const b of $(group).querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset[key] === value)); };

// ---------------------------------------------------------------- the list

/** Words to compare: no capitals or accents, and every way to write a long vowel (Tōkaidō, Toukaidou) made short. */
const simple = (s) => s.toLowerCase().replace(/['’]/g, '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9\u3040-\u9fff]+/g, ' ').replace(/o[ou]/g, 'o').replace(/uu/g, 'u').replace(/ヶ/g, 'ケ').trim();
const lineWords = (ids) => simple(ids.flatMap((id) => lines[id] ?? [id]).join(' '));

function drawList() {
  for (const [jp, name, all] of groups(trains)) {
    const fold = make('button', { type: 'button', className: 'fold' }, make('b', { lang: 'ja', textContent: jp }), write(make('span'), () => (japanese() && name.startsWith('Placeholders: ') ? t('Placeholders') : t(name) === jp ? '' : t(name))), make('small'));
    const body = make('section', {}, make('h2', {}, fold));
    fold.setAttribute('aria-expanded', 'true');
    fold.addEventListener('click', () => {
      const shut = body.classList.toggle('shut');
      fold.setAttribute('aria-expanded', String(!shut));
      if ((narrow.matches && !shut) || fold.getBoundingClientRect().top <= $('trains').getBoundingClientRect().top + 1) body.scrollIntoView({ block: 'start' }); // its heading was held at the top, or the group opened at the end of a small screen
    });
    $('trains').append(body);
    for (const t of all) drawTrain(t, body);
  }
  filter();
}

function drawTrain(train, body) {
  const b = make('button', { type: 'button', className: `train ${train.kind}` }, write(make('span', { className: 'name' }), () => called(train)), make('span', { className: 'count' }));
  train.remark = make('span', { className: 'note' });
  train.edge = make('i', { className: 'edge' });
  b.append(train.remark, train.edge);
  colour(train.edge, coloursOf(train, train.liveries[0]));
  b.addEventListener('click', () => take(train, address(train, train.found)));
  body.append(isShow(train) ? make('div', { className: 'show' }, b, aboutShow(train)) : b);
  train.button = b;
  train.words = `${simple([train.name, train.note, train.search, train.id, train.group, train.kind, ...train.services].join(' '))} ${lineWords(train.lines ?? [])}`;
  for (const l of train.liveries) l.words = `${simple([l.name, l.about].join(' '))} ${lineWords(l.lines)}`;
  remark(train);
}

/** The trains of a line-up, [{train, livery}], from side to side: each in the livery that showcases.json names, or else in its first one. */
const standing = (show) => show.trains.map(([id, , wears]) => {
  const train = trains.find((t) => t.id === id);
  return { train, livery: train.liveries.find((l) => l.id === wears) ?? train.liveries[0] ?? null };
});

/** The button beside a line-up in the list, and its note: what the line-up is, with a link to each photo that it follows. It floats beside the button, or under or over it where there is no room. */
function aboutShow(train) {
  const links = train.photos.map(([words, href, credit]) => {
    const link = make('a', { href, target: '_blank', rel: 'noopener', textContent: t(words) });
    return credit ? [link, make('small', { textContent: t(credit) })] : [link];
  });
  const photos = links.length > 1 ? [make('p', { textContent: t('See the original photos:') }), make('ul', { className: 'photos' }, ...links.map((l) => make('li', {}, ...l)))] : [make('p', {}, ...links[0])];
  const title = make('h2', {}, make('b', { lang: 'ja', textContent: '展示' }), japanese() ? '' : ' About this line-up');
  const note = make('div', { className: 'leaflet beside', id: `about-${train.id}`, popover: 'manual', tabIndex: -1, hidden: true }, title, make('p', { textContent: t(train.about) }), ...photos);
  const ask = make('button', { type: 'button', className: 'info', innerHTML: pictogram('ask') }), box = make('div', {}, ask, note);
  ask.setAttribute('aria-label', t('About this line-up'));
  ask.setAttribute('aria-controls', note.id);
  ask.setAttribute('aria-expanded', 'false');
  const show = floats(box, ask, note, (on) => {
    if (!on) { note.hidePopover?.(); return; }
    note.showPopover?.();
    const at = ask.getBoundingClientRect(), { offsetWidth: wide, offsetHeight: high } = note, right = at.right + 6;
    const [x, y] = right + wide + 8 <= innerWidth ? [right, at.top] : [at.right - wide, at.bottom + high + 8 <= innerHeight ? at.bottom : at.top - high];
    note.style.left = `${Math.max(8, x)}px`;
    note.style.top = `${Math.max(8, Math.min(y, innerHeight - high - 8))}px`;
    $('trains').addEventListener('scroll', () => show(false), { once: true });
  });
  return box;
}

/** On phones only the group with the train on show is open at first, so that all the headings are close by. */
function fold(train) {
  for (const s of $('trains').children) {
    const shut = narrow.matches && !s.contains(train?.button ?? null);
    s.classList.toggle('shut', shut);
    s.querySelector('.fold').setAttribute('aria-expanded', String(!shut));
  }
}

/** Shows a train that was picked in the list, or in the menu that the list is at first. */
function take(train, to) {
  if (sheet.on) {
    if (location.hash === `#${to}` && now.train) { sheet.close(); return; }
    sheet.leave();
    if (location.hash === `#${to}`) open();
    else location.replace(`#${to}`); // the sheet has a place of its own among the pages to go back to, and the train takes it
    return;
  }
  const first = !picked;
  leaveMenu();
  if (first && !narrow.matches) train.button.focus({ preventScroll: true });
  if (location.hash === `#${to}`) open(); // the one in the address, or the same one again after it failed to load
  else if (first && !narrow.matches) location.replace(`#${to}`); // there the list stays beside the train, so the menu is no page to go back to
  else location.hash = to;
}

function leaveMenu() {
  picked = true;
  left = false;
  page.classList.remove('menu');
  $('stage').inert = false;
  $('linked').hidden = true;
  stage.controls?.pause(false);
}

/** Back to the menu. The train stays loaded behind it. */
function showMenu() {
  picked = false;
  if (stage.roll) { sounds.hush(); sounds.stop(); stage.arrive(); } // nothing goes on moving behind the menu
  page.classList.add('menu', 'again');
  $('stage').inert = true;
  stage.controls?.pause(true);
  offer();
  now.train?.button.scrollIntoView({ block: 'center' });
  $('close').focus({ preventScroll: true });
}

/** Back to the start, from the title: the menu, as if the page had just been opened. No train is loaded or marked, and nothing sounds or moves. */
function restart() {
  open.turn = {}; // whatever is on its way comes too late
  if (sheet.on) sheet.leave();
  hush();
  sounds.hush();
  sounds.stop();
  stage.leave?.();
  if (location.hash.length > 1) history.pushState(null, '', location.pathname + location.search);
  now.train?.button.removeAttribute('aria-current');
  now = { train: null, set: null, view: 'consist', car: 0, livery: null, mate: null };
  picked = false;
  left = true;
  page.classList.add('menu');
  page.classList.remove('again', 'line-up');
  $('stage').inert = true;
  stage.controls?.pause(true);
  document.title = t('Japanese Trains 2 model viewer');
  say('');
  $('status').textContent = '';
  $('search').value = '';
  press('kinds', 'kind', '');
  filter();
  offer();
  $('trains').scrollTop = 0;
}

/** The back button on phones. The phone's own way back leads from the first train to the menu as well, and from the menu to the train. */
function back() {
  history.pushState(null, '', location.pathname + location.search);
  showMenu();
}

/** The address has changed: another train, or none, which is the menu. */
function moved() {
  const none = location.hash.length < 2;
  if (picked) { if (!none) open(); else if (narrow.matches) showMenu(); else restart(); return; }
  if (left && !now.train && named().train) { leaveMenu(); open(); return; }
  if (!now.train || !named().train) { offer(); return; }
  leaveMenu();
  if (location.hash !== `#${shown()}`) open(); // the same one is still there, as it was
}

/** Puts the train that the address names at the top of the menu, in its livery. */
function offer() {
  const { train, livery, file, mate } = named();
  $('linked').hidden = !train;
  fold(train ?? now.train);
  drawRecent();
  if (!train) return;
  const [number, name] = file ? told(train, { file }) : [], car = train.cars?.[file] && (number ? t('car {0}, {1}', number, name) : name); // a car that only this livery has stays unnamed
  const pair = mate && pairOf(train, mate, livery), parts = partsOf(train, livery), cars = () => (parts ? plural(pair ? countOf(train, livery, true) : parts.split) : pair ? plural(countOf(train, livery, true) + countOf(mate, null, true)) : countOf(train, livery));
  const about = pair?.about ? t(pair.about) : [train.liveries.length > 1 && livery ? (livery === GREY ? t('in grey') : wears(livery)) : what(train, true), car].filter(Boolean).join(japanese() ? '、' : ', ');
  const edge = make('i', { className: 'edge' });
  colour(edge, coloursOf(train, livery));
  const b = make('button', { type: 'button', className: `train ${train.kind}` }, make('span', { className: 'name', textContent: called(pair ? pair.face : train) }), write(make('span', { className: 'count' }), cars), make('span', { className: 'note', textContent: about, hidden: !about }), edge);
  b.addEventListener('click', () => take(train, address(train, livery, file, mate)));
  $('linked').querySelector('button')?.remove();
  $('linked').append(b);
}

/** The real train that wears a livery, where it differs from the set in the models folder, see formations.json. Grey goes with the first livery. */
const realOf = (train, livery) => {
  const id = (livery && livery !== GREY ? livery : train.liveries[0])?.id;
  return formations[train.id]?.find((f) => !f.liveries || f.liveries.includes(id));
};

/** A livery in words. One that stands for another make-up of the train, such as 8 + 4 cars, has that in its name. */
const wears = (livery) => (livery.sets ? t(livery.name) : t('{0} livery', t(livery.name)));

/** The entries of couples.json for a train. An entry with `liveries` is only for the sets that wear those. Grey goes with the first livery. */
function rulesOf(train, livery = train === now.train ? now.livery : null) {
  const id = (livery && livery !== GREY ? livery : train?.liveries[0])?.id;
  return couples.filter((c) => (c.front === train?.id || c.rear === train?.id) && (!c.liveries || c.liveries.includes(id)));
}

/** The trains that a train couples up with, in the order of couples.json: [{mate, front, rear, gap, to, about}], each with `face`, what the station sign calls the two. */
function pairsOf(train, livery) {
  return rulesOf(train, livery).map((rule) => {
    const [front, rear] = [rule.front, rule.rear].map((id) => trains.find((t) => t.id === id));
    return front && rear && { ...rule, front, rear, mate: front === train ? rear : front, face: together(train, front, rear) };
  }).filter(Boolean);
}

/** The pair of a train with another one: the one that it is coupled to, or else the one that is picked beside the button, or the first. Null if it has none. */
function pairOf(train, mate = train === now.train ? now.mate : null, livery = undefined) {
  const all = pairsOf(train, livery), wanted = mate?.id ?? $('partner').value;
  return all.find((p) => p.mate.id === wanted) ?? (mate ? null : all[0] ?? null);
}

/** The entry of couples.json for a train that is made of two sets, which its formation.json has as one, such as 10 + 5 cars. It starts with both, coupled up. */
const partsOf = (train, livery) => rulesOf(train, livery).find((c) => c.split);

/** The set that a train starts with: all of its cars, or the first of its two sets. The other one couples up with it, see open(). */
const firstOf = (train, livery, formation, real) => { const parts = partsOf(train, livery), all = layOut(formation, real); return parts ? split(all, parts.split)[0] : all; };

/** How many cars a train has, such as "10 or 11 cars" or "8, 10 or 15 cars" when that depends on the livery. */
function countOf(train, livery, bare = false) {
  if (isShow(train)) return plural(train.trains.length, '{0} train', '{0} trains');
  if (bare) return realOf(train, livery)?.cars.length ?? train.count;
  const all = (livery ? [livery] : train.liveries.length ? train.liveries : [null]).map((l) => realOf(train, l)?.cars.length ?? train.count);
  const counts = [...new Set(all)].sort((a, b) => a - b);
  return counts.length > 1 ? t('{0} cars', [counts.slice(0, -1).join(japanese() ? t(' or ') : ', '), counts.at(-1)].join(t(' or '))) : plural(counts[0]);
}

/** Fills a block with colours, one above the other. */
function colour(block, colours = [], behind = false) {
  if (behind) { block.style.background = colours.length > 1 ? `linear-gradient(${colours.map((c, i) => `${c} ${(100 * i) / colours.length}% ${(100 * (i + 1)) / colours.length}%`).join(', ')})` : colours[0] ?? ''; return; }
  block.replaceChildren(...colours.map((c) => { const e = make('i'); e.style.background = c; return e; }));
}

/** What a train is, without its number of cars: in English, for the lights, or in the language of the page. */
function what(train, own = false) {
  const text = (train.note ?? '').replace(/,? ?\b\d+( \+ \d+)? cars\b/, '').replace(/^, /, '') || train.liveries[0]?.about;
  if (text) return own ? t(text) : text;
  return (train.lines ?? []).filter((l) => lines[l]).slice(0, 3).map((l) => (own ? lineName(l) : lines[l][0])).join(own && japanese() ? '、' : ', ');
}

/** The small print under a train in the list: the livery that a search has found, or else what the train is. */
function remark(train) {
  const { liveries, found, remark: line } = train;
  write(line, () => (liveries.length > 1 ? (found ? wears(found) : liveries.map((l) => t(l.name)).join(japanese() ? '、' : ', ')) : what(train, true)));
  line.hidden = !line.textContent;
  write(line.previousElementSibling, () => countOf(train, found));
}

function filter() {
  const words = simple($('search').value).split(' ').filter(Boolean);
  const kind = $('kinds').querySelector('[aria-pressed="true"]').dataset.kind;
  let any = false;
  for (const t of trains) {
    // A word that only a livery has, such as the name of its line, brings up the train in that livery
    const found = t.liveries.find((l) => words.some((w) => l.words.includes(w)) && words.every((w) => l.words.includes(w) || t.words.includes(w)));
    const on = (!kind || t.kind === kind) && (!!found || words.every((w) => t.words.includes(w)));
    if (t.found !== found) { t.found = found; remark(t); colour(t.edge, coloursOf(t, found ?? t.liveries[0])); }
    t.button.hidden = !on;
    any ||= on;
  }
  $('trains').classList.toggle('found', words.length > 0); // a search looks into the folded groups as well
  for (const s of $('trains').children) {
    const n = [...s.querySelectorAll('.train')].filter((b) => !b.hidden).length;
    s.hidden = !n;
    s.querySelector('small').textContent = n;
    s.querySelector('.fold').disabled = words.length > 0;
  }
  $('none').hidden = any;
  $('recent').classList.toggle('found', words.length > 0);
  $('trains').scrollTop = 0;
}

// ---------------------------------------------------------------- what is on show

/** What a car goes by in the address: its file, or its number where a file stands in for a second car. */
const keyOf = (c) => c.key ?? c.file;

/** The single cars of a set: each once, in the order they stand, then the spare ones. */
function singles(train, set) {
  const cars = set.cars.filter((c, i) => set.cars.findIndex((d) => keyOf(d) === keyOf(c)) === i);
  return cars.concat((train.spare ?? []).map((file) => ({ file, length: cars[0].length })));
}

/** A car's number, type and note. The notes on which end is which hold only for the set as the models folder has it. */
function nameOf(train, c) {
  train = c.of ?? train; // a car of the train that is coupled to it
  const [number, name, note] = train.cars?.[c.file] ?? ['', train.kind === 'placeholder' ? train.name : c.file, ''];
  if (!c.number) return [number, name, note];
  return [c.number, ...(c.named ?? [name, c.round ? note.replace(/, (at the end away from car 1|\w+ end)$/, '') : note])];
}
/** The same in the language of the page. */
function told(train, c) {
  const [number, name, note] = nameOf(train, c);
  return japanese() ? [number, carName(name), note && listed(note)] : [number, name, note];
}
const urlOf = (train, c) => new URL(`${(c.of ?? train).path}/${encodeURIComponent(c.file)}.glb`, root).href;

/** The livery of the train that is coupled to the one on show: grey goes with grey. */
const guestLivery = () => (now.mate && (now.livery === GREY ? GREY : now.mate === now.train ? now.livery : now.mate.liveries[0])) ?? null;

/** The colours of a car's number plate. */
const plateOf = (c) => coloursOf(c.of ?? now.train, c.of ? guestLivery() : now.livery);

/** Whether everything but the train and the stick is out of sight, on a phone. */
const bare = () => narrow.matches && page.classList.contains('bare');

/**
 * Where the sign and the buttons at the top of the picture end, in pixels from there. The views have the same place for every train, so this leaves out all that only some of them have: the note
 * on a placeholder, which pushes down what is under it, and how many colours there are to choose from.
 */
function tops() {
  const from = $('stage').getBoundingClientRect().top, end = (e) => e.getBoundingClientRect().bottom - from, board = Math.max(end($('board')), $('hours').hidden ? 0 : end($('hours')));
  const title = $('board').parentElement, note = end(title) - board, beside = $(narrow.matches ? 'quick' : 'tools');
  return { board, buttons: end(beside) - (beside.getBoundingClientRect().top - from >= end(title) ? note : 0) };
}

/** The room that the words and buttons take, as shares of the picture: top, right, bottom, left. */
const edge = () => {
  const h = $('canvas').clientHeight || 1, low = $('stage').getBoundingClientRect().bottom;
  if (bare()) return [64 / h, 0.05, 24 / h, 0.05];
  const top = Math.max(100, Math.max(...Object.values(tops())) + 16 + (narrow.matches ? 0 : 46)); // 46: one row of colours
  const words = low - $('car').getBoundingClientRect().top; // the lines over the cars take more rows in a small window
  const buttons = $('views').getBoundingClientRect();
  const bottom = narrow.matches ? (buttons.height ? low - buttons.top : 236) + 12 : Math.max(130, words), room = Math.min(1, (0.65 * h) / (top + bottom)); // a low window keeps a third of its height for the train
  return [(room * top) / h, 0.05, (room * bottom) / h, 0.05];
};

/** Where the station sign ends, from the left, and what the buttons beside it take at the top, as shares of the picture. */
const sign = () => {
  const all = $('stage').getBoundingClientRect();
  if (!all.width || bare()) return undefined;
  return { right: ($('board').getBoundingClientRect().right + 16 - all.left) / all.width, top: (tops().buttons + 16) / all.height };
};

/** The part of the address after the #. The first livery is the one that a train opens in, so it needs no naming. Nor do the two sets of one train while they are coupled: it says so when they are apart, with `mate` null. */
const address = (train, livery, file, mate) => {
  const other = partsOf(train, livery) ? (mate === null ? '+none' : '') : mate && pairsOf(train, livery).some((p) => p.mate === mate) ? `+${mate.id}` : '';
  return train.id + (livery && livery !== train.liveries[0] ? `@${livery.id}` : '') + other + (file ? `/${file}` : '');
};

/** The address of what is on show. */
const shown = () => address(now.train, now.livery, now.view === 'car' ? keyOf(now.singles[now.car]) : '', now.mate);

/** What the address names: a train, its livery, the file of a car, and the train that is coupled to it. */
function named(otherwise) {
  let text = '';
  try { text = decodeURIComponent(location.hash.slice(1)); } catch { /* a broken address */ }
  const [which, file] = text.split('/'), [alone, other] = which.split('+'), [id, colours] = alone.split('@');
  const known = trains.find((t) => t.id === id), set = !known && id && trains.find((t) => t.kind === 'detailed' && t.search.includes(`(${id})`));
  if (set) { history.replaceState(history.state, '', `#${set.id}`); return named(otherwise); } // an old link to the placeholder that this set has taken the place of
  const train = known ?? otherwise;
  const livery = train?.liveries.length ? [...train.liveries, GREY].find((l) => l.id === colours) ?? train.liveries[0] : null;
  const mate = partsOf(train, livery) ? other !== 'none' && train : other && pairsOf(train, livery).find((p) => p.mate.id === other)?.mate;
  return { train, livery, file, mate: mate || null };
}

async function open() {
  const { train, livery, file, mate } = named(trains.find((t) => t.id === FIRST) ?? trains[0]);
  const real = realOf(train, livery);
  if (train === now.train && mate === now.mate && livery !== now.livery && real === now.real && (file ?? '') === (now.view === 'car' ? keyOf(now.singles[now.car]) : '')) {
    // Nothing but the livery changes: keep the view as it is
    now.livery = livery;
    route.set();
    blueprint.set();
    drawLiveries();
    lights();
    remember(train, livery);
    const row = now.view === 'consist' ? now.set.cars : now.singles;
    [...$('cars').querySelectorAll('.plate')].forEach((p, i) => colour(p, plateOf(row[i]), true));
    stage.paint(livery?.colours ?? null, guestLivery()?.colours ?? null);
    stage.setWire(wired);
    sounds.hush();
    stage.swing(false, false);
    doorButton();
    return;
  }
  const turn = (open.turn = {});
  if (stage.roll) { sounds.hush(); sounds.stop(); } // whatever was on the move makes way
  // Another train couples up with the one on show, or draws away from it: both move, unless they are on the move already
  const change = train === now.train && real === now.real && !file && now.view === 'consist' && !mate !== !now.mate && !stage.roll;
  if (!change) sounds.hush(); // also that of a gangway on its own
  const joins = change && !!mate, parts = change && !mate, moves = change && !still.matches;
  let shutting = parts && moves && (!stage.shut || sounds.doorsRing()) ? quiet(turn) : null; // doors that are open, or still on the move, as the trains are to part
  if (parts && moves) { // the view goes to the place where they part, before anything else moves
    $('couple').disabled = true;
    await stage.meet({ edge: edge(), leaves: true });
    if (open.turn !== turn) return;
  }
  if (moves && !stage.shut) { // the doors shut first, and the gangways fold in
    if (parts) shutting ??= quiet(turn); // opened while the view was on its way
    if (stage.doors.open) doors();
    $('couple').disabled = true;
    folding = true;
    while (!stage.shut) await new Promise(requestAnimationFrame);
    folding = false;
    if (open.turn !== turn) return;
  }
  if (parts && moves) {
    $('couple').disabled = true;
    if (!await roll(false, turn, await shutting)) return;
  }

  if (train !== now.train) {
    for (const t of trains) t.button.removeAttribute('aria-current');
    train.button.setAttribute('aria-current', 'true');
    const r = train.button.getBoundingClientRect(), box = $('trains').getBoundingClientRect();
    if (r.top < box.top + 36 || r.bottom > box.bottom) train.button.scrollIntoView({ block: 'center' });
    board?.clear();
    $('badge').hidden = train.kind !== 'placeholder';
    document.title = t('{0}, Japanese Trains 2 model viewer', called(train));
    $('cars').replaceChildren();
    $('car').textContent = '';
    drawLiveries(train, livery);
    now = { train: null };
    if (isShow(train)) sounds.stop(); // of the train before
    let formation, set, yard;
    try {
      if (isShow(train)) [set, yard] = await gather(train);
      else {
        const answer = await fetch(new URL(`${train.path}/formation.json`, root), { cache: 'no-cache' });
        if (!answer.ok) throw new Error(answer.status);
        formation = await answer.json();
        set = firstOf(train, livery, formation, real);
      }
    } catch {
      if (open.turn === turn) { stage.clear(); say(t('{0} could not be loaded. Check the connection and pick it again.', called(train)), 'ただいま車両を表示できません'); }
      return;
    }
    if (open.turn !== turn) return;
    now = { train, formation, real, set, yard, base: set, singles: yard ? [] : singles(train, set), mate: null };
  } else if (real !== now.real || mate !== now.mate) { // the same train on another line, with other cars, or by itself again
    const set = firstOf(train, livery, now.formation, real);
    now = { ...now, real, set, base: set, singles: singles(train, set), mate: null };
  }
  now.livery = livery;
  if (mate && !now.mate) {
    try {
      const answer = mate === train ? null : await fetch(new URL(`${mate.path}/formation.json`, root), { cache: 'no-cache' });
      if (answer && !answer.ok) throw new Error(answer.status);
      const pair = pairOf(train, mate), other = answer ? layOut(await answer.json(), realOf(mate)) : pair.split ? split(layOut(now.formation, real), pair.split)[1] : layOut(now.formation, pair.second ?? real);
      if (open.turn !== turn) return;
      other.cars = other.cars.map((c) => ({ ...c, of: mate, guest: mate !== train }));
      const set = pair.front === train ? coupleUp(now.base, other, pair.gap, now.base) : coupleUp(other, now.base, pair.gap, now.base);
      now = { ...now, mate, set, singles: singles(train, set) };
    } catch {
      if (open.turn !== turn) return; // else the train goes on alone
    }
  }
  page.classList.toggle('line-up', isShow(train));
  if (!isShow(train)) sounds.meet(train, livery);
  $('again').disabled = isShow(train); // a line-up stands there: it has no arrival sound
  route.set();
  blueprint.set();
  drawLiveries();

  const { set } = now;
  const car = file ? now.singles.findIndex((c) => keyOf(c) === file) : -1;
  now.view = car >= 0 ? 'car' : 'consist';
  now.car = Math.max(0, car);
  press('views', 'view', now.view);
  drawCars();

  const cars = now.view === 'consist' ? set.cars : [{ ...now.singles[now.car], x: 0, flip: false }];
  const all = [...new Set(now.singles.map((c) => urlOf(train, c)))], comes = joins && now.mate; // the train that is about to couple up
  let shown = true;
  // Files that are here already need no announcement
  if (comes) {
    sounds.expect(comes, guestLivery());
    board?.arrive(announcement(comes, guestLivery(), pairOf(train).to));
  }
  const wait = change || now.yard ? null : setTimeout(() => {
    if (open.turn !== turn) return;
    board?.arrive(announcement(train, now.livery, now.mate && pairOf(train).to));
    sounds.arrive();
    $('status').textContent = t('Loading {0}', called(train));
  }, 80);
  if (now.yard) $('status').textContent = t('Loading {0}', called(train));
  stage.wire = wired; // from the new cars on: those still on show keep their looks until then
  try {
    shown = await stage.show(cars.map((c) => ({ ...c, url: urlOf(train, c) })), train.track, {
      hold: all,
      colours: livery?.colours ?? null,
      guest: guestLivery()?.colours ?? null,
      joint: now.view === 'consist' && set.joint ? { ...set.joint, bellows: pairOf(train).bellows, apart: !!comes && moves } : null,
      outline: train.kind === 'placeholder',
      yard: now.yard,
      onProgress: (done, all) => { if (now.yard && open.turn === turn) board?.show(coming(train, done, all)); },
    });
    if (shown) say('');
  } catch (e) {
    if (!e.failed) throw e;
    say(e.failed.length === new Set(cars.map((c) => c.file)).size
      ? t('{0} could not be loaded. Check the connection and pick it again.', called(train))
      : plural(e.failed.length, '{0} car could not be loaded: {1}', '{0} cars could not be loaded: {1}', e.failed.map((u) => decodeURIComponent(u.split('/').pop().replace('.glb', ''))).join(', ')));
  }
  clearTimeout(wait);
  if (!shown || open.turn !== turn) return; // something else has been picked meanwhile
  coupleButton();
  $('status').textContent = '';
  remember(train, livery);
  if (stage.hasDoors) sounds.prepare(train, stage.hasEnds);
  doorButton();
  bedButton();
  if (comes && moves) {
    $('couple').disabled = true;
    stage.meet({ edge: edge() });
    if (!await roll(true, turn)) return;
    lights();
    coupleButton();
    sounds.fetched([sounds.RELEASE, sounds.LEAVING]); // for when they part
    return;
  }
  if (comes) sounds.join();
  lights();
  if (parts && moves) return; // the view stays where it is
  stage.home({ consist: now.view === 'consist', edge: edge(), sign: sign() });
}

/** Puts a line-up together: [its cars, as layOut() gives those of a train, and what the stage needs besides]. */
async function gather(show) {
  const [{ lineUp, scene }, ...sets] = await Promise.all([import('./lineup.js'), ...standing(show).map(async ({ train, livery }) => {
    const answer = await fetch(new URL(`${train.path}/formation.json`, root), { cache: 'no-cache' });
    if (!answer.ok) throw new Error(answer.status);
    return { train, livery, set: layOut(await answer.json(), realOf(train, livery)) };
  })]);
  return [lineUp(show, sets), scene(show)];
}

/** Waits until all doors are shut. Returns when the last of them, and of their sound, is over, by the clock of the page. */
async function quiet(turn) {
  while (!stage.shut && open.turn === turn) await new Promise(requestAnimationFrame);
  return performance.now() + 1000 * sounds.doorsRing();
}

/** The other train comes in and couples up, or leaves, with its sounds: they are fetched first, as the movement goes by them. False when something else was picked meanwhile.
 * shut: when the doors that had to shut first are over, see quiet(). */
async function roll(joining, turn, shut = null) {
  const horn = sounds.hornOf(now.mate), loud = sounds.hornLevel(now.mate), met = sounds.contact(), has = stage.gangway();
  const doors = has?.doors ? sounds.gangwayDoors(joining) : null, bellows = has ? sounds.bellows(joining) : null;
  await sounds.fetched([horn, ...(joining ? [...sounds.BRAKES, ...met.clips.map(([name]) => name)] : [sounds.RELEASE, sounds.LEAVING]), ...(doors ?? []).map(({ name }) => name), ...(bellows ? [bellows.name] : [])], 3);
  if (open.turn !== turn) return false;
  if (joining) sounds.join(); // its arrival sound, as it sets off, unless one is still on
  const calm = sounds.calm(), waits = shut === null ? null : { calm, wait: (shut - performance.now()) / 1000 + calm, rings: (doors ?? []).map(({ name }) => sounds.lasts(name)) };
  await new Promise((ended) => {
    const at = stage.couple(joining, { horn: sounds.lasts(horn), air: sounds.release(), shut: waits, pole: met.pole, lock: met.lock, doors, bellows }, ended, edge());
    if (at) sounds.cue([
      [horn, at.horn, loud], ...(doors ?? []).map(({ name }, i) => [name, at.doors[i], sounds.vary()]), ...(bellows ? [[bellows.name, at.bellows, sounds.vary()]] : []),
      ...(joining ? [...sounds.brakes(at.stop), ...met.clips.map(([name, after]) => [name, at.clip + after])] : [[sounds.RELEASE, at.air, sounds.vary()], [sounds.LEAVING, at.go]]),
    ]);
  });
  return open.turn === turn;
}

/** The button that couples another train up, or lets it go: only for whole trains that run coupled, see couples.json. */
function coupleButton() {
  const pair = pairOf(now.train), b = $('couple');
  b.hidden = !pair || now.view !== 'consist';
  b.disabled = !!stage.roll;
  const all = pair && !now.mate ? pairsOf(now.train) : [], pick = $('partner'); // with several partners, one of them is picked first
  pick.hidden = b.hidden || all.length < 2;
  pick.disabled = b.disabled;
  if (!pick.hidden) {
    pick.replaceChildren(...all.map(({ mate }) => new Option(called(mate).replace(/^JR West /, ''), mate.id, false, mate === pair.mate)));
    b.lastElementChild.textContent = t('Couple with');
  } else if (pair) b.lastElementChild.textContent = now.mate ? t('Uncouple') : pair.split ? t('Couple the {0}-car set', countOf(now.train, now.livery, true) - pair.split) : pair.mate === now.train ? t('Couple a second set') : t('Couple with {0}', called(pair.mate).replace(/^JR West /, ''));
}

/** What the station sign shows: the train, or the two under one name. */
const faceOf = (train) => (now.mate && train === now.train ? pairOf(train).face : train);

/** The strip of the station sign. */
function drawSign(train, livery) {
  const sign = strip(faceOf(train), livery, lines), [jp, name] = sign.train;
  $('line').hidden = !sign.line;
  $('line').children[0].textContent = sign.line?.[0] ?? '';
  $('line').children[1].textContent = sign.line?.[1] ?? '';
  $('series').textContent = jp;
  $('series').hidden = !jp;
  $('name').textContent = $('name').title = name;
  $('name').className = name.length > 22 ? 'long' : '';
  colour($('edge'), coloursOf(train, livery) ?? ['#ff9900']);
  $('pick').setAttribute('aria-label', t('{0}, pick another train', jp && japanese() ? jp : name));
  $('before').disabled = $('after').disabled = train.button.parentElement.querySelectorAll('.train').length < 2;
}

/** The lights of the station sign: what is on show. */
function lights() {
  const { train, livery, set, view, singles } = now, car = view === 'car' ? singles[now.car] : null;
  board?.show(rows(faceOf(train), livery, lines, aboutOf(train, livery), { trains: set.trains?.length, to: now.mate && pairOf(train)?.to, cars: set.cars.length, length: car?.length ?? set.length, car: car && (car.of ?? train).cars?.[car.file] && nameOf(train, car) }));
}

// The light: 0 as in a studio, 1 by the time of the visitor's clock, 2 by a time picked with the slider, in minutes
const time = { step: 0, picked: 720 };
const TIMES = ['Light the train by the time of your clock', 'Set the time of day by hand', 'Back to the normal light']; // what the next click on the clock does

/** Sets the clock to the time of the visitor's device, or to that of the slider, and the light with it. */
function tick() {
  const now = new Date(), all = time.step === 2 ? time.picked : 60 * now.getHours() + now.getMinutes(), h = Math.floor(all / 60), m = all % 60, text = `${h}:${String(m).padStart(2, '0')}`;
  $('hour').setAttribute('transform', `rotate(${(h % 12) * 30 + m / 2} 50 50)`);
  $('minute').setAttribute('transform', `rotate(${m * 6} 50 50)`);
  $('time').textContent = t('The time is {0}', text);
  $('then').textContent = text;
  $('when').setAttribute('aria-valuetext', text);
  $('clock').title = t(TIMES[time.step]);
  $('clock').setAttribute('aria-label', $('clock').title);
  board.setTime($('board').classList.contains('wide') ? '' : text);
  if (time.step) shine(all / 60);
}

/** Lights the train and the backdrop as at an hour, or as in a studio: null. */
function shine(hour, once = still.matches || time.held) {
  stage.setHour(hour, once);
  $('stage').classList.toggle('timed', hour !== null);
  if (hour === null) return;
  const { sky, ground, bright } = backdrop(hour, page.dataset.mode === 'dark');
  $('sky').style.background = sky;
  $('stage').style.setProperty('--ground', ground);
  $('stage').style.setProperty('--letters', bright ? '#0b0d0f' : '#ffffff');
}

/** The clock: a click lights the train by the visitor's own time, a second one brings a slider for any other, and a third one leads back. The choice is remembered on the device, like the mode. */
function clockwork() {
  const keep = () => { try { localStorage.setItem('time', time.step === 2 ? `at ${time.picked}` : String(time.step)); } catch { /* storage switched off: it lasts until the page closes */ } };
  const set = (step) => {
    time.step = step;
    $('clock').classList.toggle('on', step > 0);
    $('hours').hidden = step !== 2;
    $('when').value = time.picked;
    if (!step) shine(null);
    tick();
  };
  $('clock').addEventListener('click', () => {
    if (time.step === 1) { const now = new Date(); time.picked = 60 * now.getHours() + now.getMinutes(); }
    set((time.step + 1) % 3);
    keep();
  });
  $('when').addEventListener('input', () => { time.picked = $('when').valueAsNumber; time.held = true; tick(); time.held = false; });
  $('when').addEventListener('change', keep);
  let kept = null;
  try { kept = localStorage.getItem('time'); } catch { /* storage switched off */ }
  const [, at] = /^at (\d{1,4})$/.exec(kept) ?? [];
  if (at && at <= 1440) time.picked = Number(at);
  set(at ? 2 : kept === '1' ? 1 : 0);
}

/** A choice in the row of colours: the wireframe, or a livery, which leaves the wireframe. */
function choose(l) {
  if (!now.train) return;
  wired = l === WIRE;
  if (wired || l === now.livery) {
    drawLiveries();
    stage.setWire(wired);
  } else { // open() does the rest. A train that is made of two sets in this livery only starts with both
    const mate = partsOf(now.train, l) && !partsOf(now.train) ? undefined : now.mate;
    location.hash = address(now.train, l, now.view === 'car' ? carIn(l) : '', mate);
  }
}

/** The car on show, for a link to the train in another livery: car 1 where that train does not have it. */
function carIn(livery) {
  const key = keyOf(now.singles[now.car]), real = realOf(now.train, livery);
  if (real === now.real) return key;
  const all = singles(now.train, layOut(now.formation, real)).map(keyOf);
  return all.includes(key) ? key : all[0];
}

/** A line of text on the train, for its lights. It is in English there, whatever the language of the page. */
const aboutOf = (train, livery) => (now.mate && train === now.train && pairOf(train).about) || (train.liveries.length > 1 || livery === GREY ? livery.about : what(train)) || `${countOf(train, livery, true)} cars`;

/** The line under the train's name, and the liveries to choose from. */
function drawLiveries(train = now.train, livery = now.livery) {
  drawSign(train, livery);
  const about = aboutOf(train, livery);
  $('about').textContent = about === what(train) ? what(train, true) : t(about);
  const all = [...(train.liveries.length ? [...train.liveries, GREY] : [null]), WIRE], picked = wired ? WIRE : livery; // null: the one look of a train without liveries
  $('liveries').hidden = false;
  if (drawLiveries.train === train) { // the same buttons, so that the keyboard keeps its place
    [...$('liveries').children].slice(0, all.length).forEach((b, i) => b.setAttribute('aria-pressed', String(all[i] === picked)));
    return;
  }
  drawLiveries.train = train;
  $('liveries').replaceChildren(...all.map((l) => {
    const swatch = make('i', { className: 'swatch' });
    if (l === WIRE) swatch.innerHTML = MESH;
    else colour(swatch, coloursOf(train, l) ?? PLAIN);
    const only = l === null || (train.liveries.length === 1 && l !== GREY && l !== WIRE);
    const b = make('button', { type: 'button', title: l?.about ? t(l.about) : '' }, swatch, only ? t(train.kind === 'placeholder' ? 'Plain' : 'Colour') : t(l.name));
    b.setAttribute('aria-pressed', String(l === picked));
    b.addEventListener('click', () => choose(l));
    return b;
  }));
  if (blueprint.of(train)) {
    blueprint.button.lastChild.textContent = t('Blueprint');
    $('liveries').append(blueprint.button);
  }
  $('liveries').children[all.indexOf(picked)].scrollIntoView({ block: 'nearest', inline: 'nearest' }); // on phones the row can be wider than the screen
}

function drawCars() {
  const { train, set, view } = now;
  $('cars').setAttribute('aria-label', t(set.trains ? 'Trains' : 'Cars'));
  if (set.trains) { drawTrains(); return; }
  const row = view === 'consist' ? set.cars : now.singles;
  const plain = train.kind === 'placeholder';
  $('cars').replaceChildren(...row.map((c, i) => {
    const [number, name, note] = told(train, c), english = nameOf(train, c);
    const plate = make('i', { className: 'plate' }, make('b', { textContent: plain ? (view === 'consist' ? i + 1 : 1) : number || '予備' }));
    colour(plate, plateOf(c), true);
    const about = make('span', { className: 'what' }, make('span', { textContent: plain ? t('Car') : name }));
    const signs = plain ? '' : signsOf(c.of ?? train, [c.named?.[1] ? '' : (c.of ?? train).cars?.[c.file]?.[0], english[1], english[2]]);
    if (signs) about.append(Object.assign(make('span', { className: 'signs' }), { innerHTML: signs }));
    const b = make('button', { type: 'button', title: note }, plate, about);
    b.setAttribute('aria-pressed', String(view === 'car' && i === now.car));
    b.addEventListener('click', () => pick(i));
    return b;
  }));
  $('cars').classList.toggle('lone', row.length < 2); // its room stays, see style.css
  $('cars').children[view === 'car' ? now.car : 0]?.scrollIntoView({ block: 'nearest', inline: 'center' });
  tell(view === 'car' ? row[now.car] : null);
  coupleButton();
}

/** What a train of a line-up is: one that does not stand there in its first livery goes by the one that it wears. */
const worn = ({ train, livery }) => (livery && livery !== train.liveries[0] ? t(livery.about) : what(train, true));

/** In a line-up the row has a button for each train, in the order they stand. */
function drawTrains() {
  $('cars').replaceChildren(...now.set.trains.map((one, i) => {
    const { train, livery } = one;
    const plate = make('i', { className: 'plate' }, make('b', { textContent: i + 1 }));
    colour(plate, coloursOf(train, livery), true);
    const b = make('button', { type: 'button', title: worn(one) }, plate, make('span', { className: 'what' }, make('span', { textContent: called(train) })));
    b.setAttribute('aria-pressed', 'false');
    b.addEventListener('click', () => pick(i));
    return b;
  }));
  $('cars').classList.remove('lone');
  tell(null);
  coupleButton();
}

/** Names one car above the row, or the set when there is none. In a line-up: one of its trains, or all of them. */
function tell(c) {
  const { train, set } = now;
  if (set.trains) {
    $('car').textContent = c ? [called(c.train), worn(c), plural(c.count)].filter(Boolean).join(japanese() ? '、' : ', ') : t('{0} trains, {1} cars', set.trains.length, set.cars.length);
    return;
  }
  if (!c) { $('car').textContent = plural(set.cars.length, '{0} car, {1} m', '{0} cars, {1} m', Math.round(set.length)); return; }
  const [number, name, note] = told(train, c);
  $('car').textContent = [number ? t('Car {0}: {1}', number, name) : name, note].filter(Boolean).join(japanese() ? '、' : ', ');
}

/** The wheel over the row of cars moves the row: down is towards the later cars. */
function wheelCars(e) {
  if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return; // a pinch, or a sideways swipe that the browser scrolls by itself
  e.preventDefault();
  const row = e.currentTarget, unit = [1, 34, row.clientWidth][e.deltaMode]; // some browsers count in lines or pages, not in pixels
  row.scrollLeft += e.deltaY * unit;
}

function pick(i) {
  if (now.view === 'car') { location.hash = address(now.train, now.livery, keyOf(now.singles[i]), now.mate); return; }
  if ($('cars').children[i].getAttribute('aria-pressed') === 'true') { reset(); return; } // a second press goes back to the whole train
  [...$('cars').children].forEach((b, k) => b.setAttribute('aria-pressed', String(k === i)));
  const one = now.set.trains?.[i];
  tell(one ?? now.set.cars[i]);
  if (one) {
    stage.face(one.first, { edge: edge(), smooth: !still.matches });
    stage.pickOut(i, !still.matches); // the others fade
  } else stage.visit(i, { edge: edge(), smooth: !still.matches });
}

/** The left and right arrow keys go from car to car, and round at the ends; from the whole train to the first car. */
function stepCars(e) {
  const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key], row = [...$('cars').children];
  if (!by || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey || !picked || sheet.on || row.length < 2 || e.target?.closest?.('input, .leaflet, dialog')) return;
  e.preventDefault(); // the row would scroll by itself
  if (e.repeat) return;
  const k = row.findIndex((b) => b.getAttribute('aria-pressed') === 'true'), to = k < 0 ? 0 : (k + by + row.length) % row.length;
  pick(to);
  $('cars').children[to]?.scrollIntoView({ block: 'nearest', inline: 'center' });
}

function change(view) {
  if (!now.train || view === now.view || now.yard) return;
  // From the consist, go to the car that was picked there, or to the leading one
  const k = [...$('cars').children].findIndex((b) => b.getAttribute('aria-pressed') === 'true');
  const file = keyOf(now.set.cars[k] ?? now.set.cars[0]);
  location.hash = address(now.train, now.livery, view === 'car' ? file : '', now.mate);
}

let folding = false; // whether everything shuts because two trains are about to couple up or part

/** Opens or closes the doors, with their sound: the two end together, or start together, see sounds.js. Doors that the visitor wants without movement do not wait for it. */
function doors() {
  if (!stage.hasDoors || stage.roll || folding) return; // not while the trains are on the move, or about to be
  const open = !stage.doors.open, wait = sounds.doors(now.train, open, still.matches ? 0 : open ? stage.opening : stage.closing);
  stage.swing(open, !still.matches, wait);
  if (stage.hasEnds && !still.matches) { // the gangways too, one sound for both ends
    const [door] = sounds.gangwayDoors(open), bellows = sounds.bellows(open), at = stage.reach(open, door, bellows);
    sounds.cue([[door.name, at.doors], [bellows.name, at.bellows]].filter(([, due]) => due !== null).map(([name, due]) => [name, due, sounds.vary()]));
  }
  doorButton();
}

/** Sounds the horn of the train on show. As two couple up or part it waits until theirs has sounded. */
function horn() {
  const { roll } = stage;
  if (!picked || !now.train || sheet.on || (roll && performance.now() - roll.start < 1000 * (roll.at.horn + sounds.lasts(sounds.hornOf(now.mate ?? now.train))))) return;
  sounds.horn(now.train);
}

/** The button for the doors: only for trains that have some, and lit while they are open. */
function doorButton() {
  $('doors').hidden = !stage.hasDoors;
  $('doors').setAttribute('aria-pressed', String(!!stage.doors?.open));
}

/** Shows or hides everything of the track but the rails, for every train until it is pressed again. */
function trackBed() {
  if (!picked || !now.train || sheet.on || !stage.hasBed) return;
  const on = !stage.bedded;
  stage.setBed(on);
  try { localStorage.setItem('bed', on ? 'on' : 'off'); } catch { /* storage switched off: it lasts until the page closes */ }
  bedButton();
}

/** Its button under the view cube: not for a guideway, which has nothing to take away. */
function bedButton() {
  $('bed').hidden = !stage.hasBed;
  $('bed').setAttribute('aria-pressed', String(stage.bedded));
}

/** Back to the view that this train or car opened with. */
function reset() {
  if (!now.train || !stage.box) return;
  if (now.view === 'consist') { press('cars', 'none', ''); tell(null); }
  stage.controls.setFirstPerson(false);
  stage.pickOut(null, !still.matches);
  stage.home({ consist: now.view === 'consist', edge: edge(), sign: sign(), smooth: !still.matches });
}

// ---------------------------------------------------------------- view cube

/** The cube that shows and picks the side that the train is seen from, see cube.js, with the house for the opening view. */
function viewCube() {
  viewCube.cube = new Cube($('cube').querySelector('svg'), {
    go: (from) => {
      if (!now.train || !picked) return;
      const k = now.view === 'consist' ? [...$('cars').children].findIndex((b) => b.getAttribute('aria-pressed') === 'true') : -1, one = now.set.trains?.[k];
      stage.turnTo(from, { cars: k < 0 ? null : one ? [one.first, one.first + one.count] : [k, k + 1], single: now.view === 'car', edge: edge(), smooth: !still.matches });
    },
    turn: { start: () => stage.controls?.turnStart(), by: (x, y) => stage.controls?.turnBy(x, y), end: () => stage.controls?.turnEnd() },
  });
  $('house').addEventListener('click', reset);
  $('bed').addEventListener('click', trackBed);
}

// ---------------------------------------------------------------- phones

/** On phones the colours, the volume and the look are in the settings, and everything but the train and the stick can be put out of sight. */
function phones() {
  const panel = $('settings'), gear = $('gear'), hide = $('hide');
  const open = (on) => { panel.hidden = !on; gear.setAttribute('aria-expanded', String(on)); };
  const clear = (on) => {
    page.classList.toggle('bare', on);
    hide.innerHTML = pictogram(on ? 'show' : 'hide');
    hide.append(write(make('span'), () => t(on ? 'Show controls' : 'Hide controls')));
    open(false);
  };
  phones.speak = () => clear(page.classList.contains('bare'));
  const arrange = () => {
    const phone = narrow.matches;
    for (const id of ['liveries', 'sound', 'mode']) if (phone) $(`for-${id}`).append($(id));
    if (!phone) { $('top').append($('liveries')); $('reset').after($('mode')); $('pair').after($('sound')); }
    clear(false);
    if (sheet.on) sheet.close();
    fold(now.train ?? named().train);
  };
  hide.dataset.pict = ''; // for the space between the sign and the words
  hide.addEventListener('click', () => clear(!page.classList.contains('bare')));
  gear.addEventListener('click', () => open(panel.hidden));
  addEventListener('pointerdown', (e) => { if (!panel.hidden && !panel.contains(e.target) && !gear.contains(e.target) && !blueprint.box.contains(e.target)) open(false); }, true);
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !panel.hidden) { open(false); gear.focus(); } });
  narrow.addEventListener('change', arrange);
  arrange();
}

/** The list as a sheet over the lower part of the picture, or beside it on a phone held sideways, so that the train stays in view. */
const sheet = {
  on: false,

  open() {
    if (this.on || !picked || !narrow.matches) return;
    this.on = true;
    $('search').value = '';
    filter();
    fold(named().train);
    drawRecent();
    history.pushState(null, '', location.href); // so that the phone's own way back closes the sheet, and nothing else
    page.classList.remove('leaving', 'tall');
    page.classList.add('sheet');
    $('list').style.removeProperty('--pull');
    $('list').setAttribute('role', 'dialog');
    $('list').setAttribute('aria-modal', 'true');
    $('pick').setAttribute('aria-expanded', 'true');
    $('stage').inert = true;
    stage.controls?.pause(true);
    this.place();
    named().train?.button.scrollIntoView({ block: 'center' });
    $('close').focus({ preventScroll: true });
  },

  /** Closes the sheet and takes its place among the pages to go back to away again. */
  close() {
    this.leave();
    history.back();
  },

  leave() {
    if (!this.on) return;
    this.on = false;
    page.classList.remove('sheet');
    page.classList.add('leaving');
    setTimeout(() => { if (!this.on) { page.classList.remove('leaving', 'tall'); $('list').style.removeProperty('--pull'); } }, 200); // as long as it slides, see style.css
    $('list').removeAttribute('role');
    $('list').removeAttribute('aria-modal');
    $('pick').setAttribute('aria-expanded', 'false');
    $('stage').inert = false;
    $('canvas').style.transform = '';
    stage.controls?.pause(false);
    $('pick').focus({ preventScroll: true });
  },

  /** Moves the picture to the middle of what the sheet leaves free. */
  place() {
    const all = $('stage').getBoundingClientRect(), box = $('list');
    if (sideways.matches) { $('canvas').style.transform = `translateX(${-box.offsetWidth / 2}px)`; return; }
    const [top, , bottom] = edge(), middle = (all.height * (1 + top - bottom)) / 2;
    const free = ($('board').getBoundingClientRect().bottom + all.height - box.offsetHeight) / 2;
    $('canvas').style.transform = `translateY(${Math.min(0, Math.round(free - middle))}px)`;
  },

  start() {
    const box = $('list'), head = box.querySelector('header');
    $('pick').addEventListener('click', () => this.open());
    $('scrim').addEventListener('click', () => { if (this.on) this.close(); });
    addEventListener('popstate', () => this.leave());
    addEventListener('resize', () => { if (this.on) this.place(); });
    $('search').addEventListener('focus', () => page.classList.toggle('tall', this.on)); // the keyboard takes the lower half
    // A pull on its top closes it: down, or to the side where it stands beside the picture
    let from = null, far = 0;
    const along = (e) => (sideways.matches ? e.clientX : e.clientY);
    const end = (e) => {
      if (from === null) return;
      from = null;
      box.classList.remove('pulled');
      if (far > 70 && e.type === 'pointerup') this.close();
      else box.style.removeProperty('--pull');
    };
    head.addEventListener('pointerdown', (e) => {
      if (!this.on || e.target.closest('button, input')) return;
      from = along(e);
      far = 0;
      head.setPointerCapture(e.pointerId);
      box.classList.add('pulled');
    });
    head.addEventListener('pointermove', (e) => {
      if (from === null) return;
      far = Math.max(0, along(e) - from);
      box.style.setProperty('--pull', `${far}px`);
    });
    head.addEventListener('pointerup', end);
    head.addEventListener('pointercancel', end);
  },
};

/** The arrows beside the name on phones: the train before or after in the same group, and round at the ends. */
function step(by) {
  const { train } = named(); // not the one on show: the next one may still be on its way
  if (!train) return;
  const row = [...train.button.parentElement.querySelectorAll('.train')], to = row[(row.indexOf(train.button) + by + row.length) % row.length];
  if (to !== train.button) location.replace(`#${trains.find((t) => t.button === to).id}`);
}

/** The trains looked at last on this phone, the latest first: [train, livery]. */
function recent() {
  let kept = [];
  try { kept = JSON.parse(localStorage.getItem('recent')); } catch { /* storage switched off */ }
  return (Array.isArray(kept) ? kept : []).map((to) => {
    const [id, colours] = String(to).split('@'), train = trains.find((t) => t.id === id);
    return train && [train, [...train.liveries, GREY].find((l) => l.id === colours) ?? train.liveries[0] ?? null];
  }).filter(Boolean);
}

function remember(train, livery) {
  if (!narrow.matches) return;
  const all = [[train, livery], ...recent().filter(([t]) => t !== train)].slice(0, 6); // the one on show, and five to go back to
  try { localStorage.setItem('recent', JSON.stringify(all.map(([t, l]) => address(t, l)))); } catch { /* storage switched off */ }
}

function drawRecent() {
  const all = recent().filter(([t]) => t !== (named().train ?? now.train)).slice(0, 5);
  $('recent').hidden = !all.length;
  $('recent').querySelector('div').replaceChildren(...all.map(([train, l]) => {
    const block = make('i', { className: 'edge' }), about = train.liveries.length > 1 || l === GREY ? t(l.name) : '';
    colour(block, coloursOf(train, l));
    const b = make('button', { type: 'button' }, block, make('span', { textContent: called(train) }), make('small', { textContent: about, hidden: !about }));
    b.addEventListener('click', () => take(train, address(train, l)));
    return b;
  }));
}

// ---------------------------------------------------------------- touch screens

/** The thumb stick, the button for the horn and that for the doors: on phones and tablets, and on any other screen from the first touch on. */
function touch() {
  const show = () => page.classList.add('touch'), stick = $('stick'), knob = $('knob');
  if (matchMedia('(hover: none) and (pointer: coarse)').matches) show();
  addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch') show(); }, true);
  let thumb = null;
  const lean = (e) => {
    const r = stick.getBoundingClientRect(), most = r.width / 2 - 22; // as far as the middle of the knob goes
    const x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2, far = Math.hypot(x, y) || 1;
    const out = Math.min(1, far / most), pull = Math.max(0, (out - 0.12) / 0.88); // a thumb is never quite still in the middle
    knob.style.transform = `translate(${(x / far) * out * most}px, ${(y / far) * out * most}px)`;
    stage.controls?.lean((-y / far) * pull, (x / far) * pull);
  };
  const letGo = (e) => {
    if (e.pointerId !== thumb) return;
    thumb = null;
    knob.style.transform = '';
    stage.controls?.lean(0, 0);
  };
  stick.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    if (thumb !== null) return;
    thumb = e.pointerId;
    stick.setPointerCapture(thumb);
    lean(e);
  });
  stick.addEventListener('pointermove', (e) => { if (e.pointerId === thumb) lean(e); });
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) stick.addEventListener(type, letGo);
  // The horn sounds as it is touched: with a thumb on the stick, the browser makes no click of a tap
  let pressed = false;
  $('horn').addEventListener('pointerdown', () => { pressed = true; horn(); });
  $('horn').addEventListener('click', () => { if (!pressed) horn(); }); // the keyboard, or a screen reader
  for (const type of ['pointerup', 'pointercancel']) $('horn').addEventListener(type, () => setTimeout(() => { pressed = false; }, 50));
  for (const e of [stick, $('horn')]) e.addEventListener('contextmenu', (e) => e.preventDefault()); // a long press
}

// ---------------------------------------------------------------- light and dark

function setMode(mode) { // the script at the top of index.html has picked the first one
  page.dataset.mode = mode;
  $('mode').setAttribute('aria-checked', String(mode === 'dark'));
  $('mode').classList.toggle('dark', mode === 'dark');
  $('mode').title = t(mode === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
  stage?.setMode(mode);
  if (board) tick(); // the backdrop of the time of day has both modes
}

function pickMode(mode) {
  try { localStorage.setItem('look', mode); } catch { /* storage switched off: it lasts until the page closes */ }
  setMode(mode);
}

/** The switch: light on the left, dark on the right. It can be dragged, and a click anywhere on it changes sides. */
function modeSwitch() {
  const slot = $('mode'), knob = slot.querySelector('.knob');
  const isDark = () => page.dataset.mode === 'dark';
  let from = null, at = 0, dragged = false;
  knob.append(...[...slot.querySelectorAll('svg')].map((e) => e.cloneNode(true)));
  slot.addEventListener('pointerdown', (e) => {
    if (e.button || !e.isPrimary) return;
    from = { x: e.clientX, at: isDark() ? 1 : 0 };
    dragged = false;
    slot.setPointerCapture(e.pointerId);
  });
  slot.addEventListener('pointermove', (e) => {
    if (!from) return;
    const by = e.clientX - from.x;
    if (!dragged && Math.abs(by) < 4) return; // still a click
    dragged = true;
    at = Math.min(1, Math.max(0, from.at + by / (slot.clientWidth - knob.offsetWidth)));
    slot.classList.add('held');
    slot.classList.toggle('dark', at > 0.5);
    slot.style.setProperty('--at', at);
  });
  const drop = (keep) => {
    if (!from) return;
    from = null;
    slot.classList.remove('held');
    slot.style.removeProperty('--at');
    if (keep && dragged && at > 0.5 !== isDark()) pickMode(at > 0.5 ? 'dark' : 'light');
    slot.classList.toggle('dark', isDark());
  };
  slot.addEventListener('pointerup', () => drop(true));
  slot.addEventListener('pointercancel', () => drop(false));
  slot.addEventListener('click', (e) => {
    if (dragged && e.detail) return; // the end of a drag, not a click
    pickMode(isDark() ? 'light' : 'dark');
  });
  setMode(page.dataset.mode);
}

// ---------------------------------------------------------------- route map

/** Every line that a train serves, in any of its liveries: those of the livery on show first. */
const linesOf = (train, livery) => [...new Set([...(livery?.lines ?? []), ...train.liveries.flatMap((l) => l.lines), ...(train.lines ?? [])])];

const CREDIT = '<p class="credit">Map data: <a href="https://github.com/Seo-4d696b75/station_database" target="_blank" rel="noopener">station_database</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>), MLIT and <a href="https://github.com/dataofjapan/land" target="_blank" rel="noopener">GSI</a>, simplified</p>';

/**
 * What grows out of a button and shrinks back into it, over a page that goes dark: the route map and the blueprint. Each has its `button`, its `box`, the
 * `dim` behind it, `all` the elements that the mouse may move between, and draw(), which fills the box.
 */
const growing = {
  open: false,
  byHover: false, // whether the mouse has opened it, without a click

  show(on) {
    if (on === this.open || (on && this.button.disabled)) return;
    this.open = on;
    this.rests = !on;
    this.button.setAttribute('aria-expanded', String(on));
    this.dim.classList.toggle('on', on);
    if (on) this.draw();
    this.grow(on);
  },

  grow(on) {
    const { box } = this, was = box.hidden ? null : getComputedStyle(box).clipPath; // from wherever the last one had got to
    this.moving?.cancel();
    box.hidden = false;
    const button = this.button.getClientRects().length ? this.button : $('gear'); // on phones the settings may have shut behind it
    const from = button.getBoundingClientRect(), to = box.getBoundingClientRect(), all = 'inset(0px)';
    const small = `inset(${[from.top - to.top, to.right - from.right, to.bottom - from.bottom, from.left - to.left].map((v) => `${Math.max(0, v)}px`).join(' ')})`;
    const start = was && was !== 'none' ? was : on ? small : all;
    this.moving = box.animate({ clipPath: [start, on ? all : small] }, { duration: matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : on ? 260 : 180, easing: on ? 'cubic-bezier(0.2, 0.8, 0.2, 1)' : 'ease-in', fill: 'both' });
    this.moving.onfinish = () => { this.moving.cancel(); this.moving = null; if (!this.open) box.hidden = true; };
  },

  /** Under a mouse it opens and closes by itself; a tap, a click or a key does both as well. */
  start() {
    let later = 0;
    for (const part of this.all) {
      part.addEventListener('pointerenter', (e) => {
        if (e.pointerType !== 'mouse') return;
        clearTimeout(later);
        if (!this.open && !this.rests) later = setTimeout(() => { this.byHover = true; this.show(true); }, 500); // not when the mouse only passes over it
      });
      part.addEventListener('pointerleave', (e) => {
        if (e.pointerType !== 'mouse') return;
        clearTimeout(later);
        if (this.byHover) later = setTimeout(() => { this.byHover = false; this.show(false); this.rests = false; }, 220);
      });
    }
    // once shut, it stays shut under a mouse that still lies where it was, until that mouse has been somewhere else
    addEventListener('pointermove', (e) => { if (this.rests && !this.all.some((part) => part.contains(e.target))) this.rests = false; }, true);
    const press = () => {
      clearTimeout(later);
      const stays = this.byHover; // a click on what the mouse has opened keeps it open
      this.byHover = false;
      this.show(stays || !this.open);
    };
    this.button.addEventListener('click', press);
    this.box.addEventListener('click', (e) => { if (e.target.closest('h2')) press(); else this.byHover = false; }); // its head lies where the button was
    this.dim.addEventListener('click', () => { this.byHover = false; this.show(false); }); // where the dark page hears clicks, see #dark: nothing behind it does
    addEventListener('pointerdown', (e) => { if (this.open && e.target !== this.dim && !this.all.some((part) => part.contains(e.target))) { this.byHover = false; this.show(false); } }, true);
    addEventListener('keydown', (e) => { if (e.key === 'Escape' && this.open) { this.byHover = false; this.show(false); } });
  },
};

const route = {
  ...growing,
  button: $('routes'),
  box: $('map'),
  dim: $('dim'),
  all: [$('route')],
  drawn: null, // the train that the map shows

  /** Another train or livery is on show. */
  set() {
    const none = !now.train || !linesOf(now.train, now.livery).length;
    $('routes').disabled = none;
    $('routes').title = none ? t('No lines are listed for this train yet') : '';
    if (none) this.show(false); else if (this.open) this.draw();
  },

  async draw() {
    const { train, livery } = now, key = `${train.id} ${livery?.id}`;
    if (this.drawn === key) return;
    this.drawn = key;
    const box = $('map'), head = make('h2', { innerHTML: `${japanese() ? '' : 'Route map '}<b lang="ja">路線図</b>` }, make('span', { textContent: called(train) }));
    head.prepend($('routes').querySelector('.lines-sign').cloneNode(true));
    if (!box.firstChild) box.append(head, make('div', { className: 'map' }));
    try {
      const { show } = await import('./routes.js');
      const map = make('div', { className: 'drawing' }), served = await show(map, train, linesOf(train, livery), CREDIT);
      if (this.drawn !== key) return; // another train by now
      box.replaceChildren(head, map, make('ul', {}, ...served.map(({ id, colour }) => {
        const [english, name] = [lines[id][0], lines[id].find((n) => /[^\x00-\x7f]/.test(n)) ?? ''], sign = make('i');
        sign.style.background = colour;
        return make('li', {}, sign, make('b', { lang: 'ja', textContent: name }), make('span', { textContent: english }));
      })));
      bars(box.querySelector('ul'));
    } catch {
      if (this.drawn !== key) return;
      this.drawn = null;
      box.replaceChildren(head, make('p', { textContent: t('The map could not be loaded.') }));
    }
  },

  /** Moves the map up as far as it has to, so that its end is in the window. On phones style.css puts it over the buttons. */
  place() {
    const box = $('map');
    if (box.hidden) return;
    const top = $('tools').getBoundingClientRect().top;
    box.style.top = narrow.matches ? '' : `${Math.max(12 - top, Math.min(50, innerHeight - 12 - box.offsetHeight - top))}px`;
  },

  start() {
    new ResizeObserver(() => this.place()).observe($('map'));
    addEventListener('resize', () => this.place());
    growing.start.call(this);
  },
};

// ---------------------------------------------------------------- blueprint

const LICENCE = '© 2026 YellowAquarium, <a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="noopener">CC BY-NC 4.0</a>';

const BLANK = 'placeholder'; // the one sheet of all trains that have no drawings of their own yet

/** Whether a sheet carries a good stamp, see blueprint-generator/stamp.js. While there is no public key in stamps.json, all of them pass. */
async function official(bytes) {
  const { check } = await import('./blueprint-generator/stamp.js');
  stamps ??= await (await fetch(new URL('blueprint-generator/stamps.json', import.meta.url), { cache: 'no-cache' })).json();
  return !stamps.keys.length || (await check(bytes, stamps)).state === 'official';
}
let stamps = null;

/** The drawings of the train on show, a sheet for each car, or the blank one; while it is coupled to another train, those of both. Its button stands after "Wireframe", see drawLiveries(); only the line-ups of the showcase have none. */
const blueprint = {
  ...growing,
  button: make('button', { type: 'button', id: 'prints', innerHTML: '<i class="swatch"></i><span></span>' }),
  box: $('blueprint'),
  dim: $('dark'),
  drawn: null, // the train, the one coupled to it and the language that the window is in
  file: '', // the car on the sheet, with its train
  held: false, // whether it has a place among the pages to go back to

  /** Another train or livery is on show. */
  set() {
    if (!this.of(now.train)) this.show(false); else if (this.open) this.draw();
  },

  of: (train) => !!train && !isShow(train),

  show(on) {
    if (on === this.open) return;
    if (on) route.show(false);
    growing.show.call(this, on);
    stage.controls?.pause(on || !picked || sheet.on);
    if (on) { // the phone's own way back closes it
      this.held = narrow.matches;
      if (this.held) history.pushState(null, '', location.href);
    } else if (this.held) { this.held = false; history.back(); }
  },

  grow(on) {
    if (on) { this.box.hidden = false; this.place(); }
    growing.grow.call(this, on);
  },

  /** As large as a whole sheet can be, and no larger. It lies in the middle, but always over its button, where the mouse is that has opened it. On phones style.css fills the screen with it. */
  place() {
    const { box } = this, { style } = box, sheet = box.querySelector('.sheet'), edge = 24;
    if (box.hidden || !sheet) return;
    if (narrow.matches) { style.width = style.left = style.top = ''; return; }
    const rest = [...box.children].reduce((sum, e) => sum + (e === sheet ? 2 : e.offsetHeight), 2); // 2: the lines round it
    const wide = Math.max(320, Math.min(innerWidth - 2 * edge, (innerHeight - 2 * edge - rest) * 420 / 297)), high = wide * 297 / 420 + rest;
    const button = (this.button.getClientRects().length ? this.button : $('gear')).getBoundingClientRect();
    const at = (all, size, from, to) => Math.max(edge, Math.min(all - edge - size, Math.max(to + 8 - size, Math.min(from - 8, (all - size) / 2))));
    style.width = `${wide}px`;
    style.left = `${at(innerWidth, wide, button.left, button.right)}px`;
    style.top = `${at(innerHeight, high, button.top, button.bottom)}px`;
  },

  /** The window round the sheet: what it is, the cars to choose from, and the file with all of them. */
  draw() {
    const { train, mate } = now, { box } = this, both = !!mate && mate !== train, key = [train.id, now.livery?.id, both && mate.id, japanese()].join(' ');
    const sheetOf = (c) => `${(c.of ?? train).id}/${c.file}`, seen = now.view === 'car' && sheetOf(now.singles[now.car]), on = (cars) => cars.find((c) => c.dataset.file === seen)?.dataset.file;
    if (this.drawn === key) { const file = on([...box.querySelectorAll('.cars button')]); if (file && file !== this.file) this.pick(file); return; }
    this.drawn = key;
    const head = make('h2', { innerHTML: `${japanese() ? '' : 'Blueprint '}<span></span><b lang="ja">形式図</b>` });
    const pair = both && pairOf(train), trainsOn = pair ? [pair.front, pair.rear] : [train]; // in the order they stand, as on the station sign
    head.querySelector('span').textContent = trainsOn.map(called).join(' + ');
    head.prepend(this.button.querySelector('.swatch').cloneNode(true));
    const shut = make('button', { type: 'button', className: 'plain', textContent: t('Close') });
    shut.addEventListener('click', () => this.show(false));
    const pick = (file, from, name, parts, more) => {
      const b = make('button', { type: 'button', ...more }, ...parts);
      Object.assign(b.dataset, { file, from, name: `${t('Blueprint')}, ${name}` });
      b.addEventListener('click', () => this.pick(file));
      return b;
    };
    // every car of the set on show, those without a sheet of their own with the blank one, and of the spare cars only those with a sheet. A train by itself without any drawings has just the blank sheet, and no row
    const own = (of) => of.blueprints ?? [], onShow = new Set(now.set.cars.map(keyOf)), listed = now.singles.filter((c) => { const of = c.of ?? train; return trainsOn.includes(of) && (own(of).includes(c.file) || (onShow.has(keyOf(c)) && (both || own(of).length > 0))); });
    const cars = listed.map((c) => {
      const [number, name, note] = told(train, c), plate = make('i', { className: 'plate' }, make('b', { textContent: number || '予備' })), blank = !own(c.of ?? train).includes(c.file);
      colour(plate, plateOf(c), true);
      return pick(sheetOf(c), blank ? BLANK : sheetOf(c), number ? t('Car {0}: {1}', number, name) : name, [plate, make('span', { className: 'what' }, make('span', { textContent: name }))], { title: note });
    });
    const noses = trainsOn.flatMap((of) => (of.noses ?? []).map((file) => { // the nose in contour lines, after the cars
      const at = file.match(/_car0*(\d+)$/)?.[1], car = at && listed.find((c) => (c.of ?? train) === of && Number(c.file.match(/^car0*(\d+)/)?.[1]) === Number(at)), number = both && car ? told(train, car)[0] : at;
      const name = number ? t('Nose, car {0}', number) : t('Nose');
      return pick(`${of.id}/${file}`, `${of.id}/${file}`, name, [make('span', { className: 'what' }, make('span', { textContent: name }))], { className: 'nose' });
    }));
    const files = trainsOn.filter((of) => own(of).length).map((of) => make('a', { className: 'plain', href: new URL(`blueprints/${of.id}/${of.id}.pdf`, root).href, download: `${of.id}-blueprint.pdf` }, both ? t('Download PDF: {0}', called(of)) : t('Download PDF')));
    const sheet = make('div', { className: 'sheet' });
    if (!cars.length) { box.replaceChildren(make('header', {}, head, shut), sheet); this.place(); this.pick(BLANK); return; }
    const row = make('div', { className: 'cars' }, ...cars, ...noses);
    row.setAttribute('role', 'group');
    row.setAttribute('aria-label', t('Cars'));
    row.addEventListener('wheel', wheelCars, { passive: false });
    box.replaceChildren(make('header', {}, head, shut), row, sheet, ...(files.length ? [make('footer', {}, make('p', { innerHTML: LICENCE }), make('div', { className: 'files' }, ...files))] : []));
    bars(row);
    this.place();
    this.place(); // the last line may have wrapped in the width that it has now
    const first = listed.reduce((a, c) => (Number(told(train, c)[0]) < Number(told(train, a)[0]) ? c : a));
    this.pick(on(cars) ?? [...cars, ...noses].find((b) => b.dataset.file === this.file)?.dataset.file ?? sheetOf(first));
  },

  /** Puts the sheet of one car in the window. */
  async pick(file) {
    const { box, drawn } = this, here = box.querySelector('.sheet'), buttons = [...box.querySelectorAll('.cars button')];
    const own = buttons.find((b) => b.dataset.file === file), { from = BLANK, name = `${t('Blueprint')}, ${called(now.train)}` } = own?.dataset ?? {};
    this.file = file;
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.file === file));
    own?.scrollIntoView({ block: 'nearest', inline: 'center' });
    const wanted = () => this.file === file && this.drawn === drawn;
    try {
      const { show } = await import('./blueprint.js');
      await show(here, new URL(`blueprints/${from}.svg`, root).href, name, wanted, from === BLANK ? null : official);
    } catch {
      if (wanted()) here.replaceChildren(make('p', { textContent: t('The blueprint could not be loaded.') }));
    }
  },

  start() {
    this.all = [this.button, this.box];
    this.button.setAttribute('aria-controls', 'blueprint');
    this.button.setAttribute('aria-expanded', 'false');
    this.button.querySelector('.swatch').innerHTML = PLAN;
    growing.start.call(this);
    addEventListener('keydown', (e) => { // the arrows go from sheet to sheet, not from car to car behind it
      const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (!by || !this.open || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey) return;
      e.preventDefault();
      const files = [...this.box.querySelectorAll('.cars button')].map((b) => b.dataset.file);
      if (files.length) this.pick(files[(files.indexOf(this.file) + by + files.length) % files.length]);
    });
    addEventListener('resize', () => this.place());
    addEventListener('popstate', () => { if (this.held) { this.held = false; this.show(false); } });
  },
};

// ---------------------------------------------------------------- volume

/** Sets the volume of all sounds, in per cent, and the slider with it. */
function setVolume(to) {
  $('volume').value = to;
  $('volume').setAttribute('aria-valuetext', `${to}%`);
  $('level').textContent = `${to}%`;
  sounds.setVolume(to / 100);
}

/** Starts at the volume picked last time on this device, or else at the 25% that the slider has in index.html. */
function volume() {
  const slider = $('volume');
  let kept = null;
  try { kept = localStorage.getItem('volume'); } catch { /* storage switched off */ }
  setVolume(/^(\d\d?|100)$/.test(kept) ? Number(kept) : slider.valueAsNumber);
  slider.addEventListener('input', () => {
    setVolume(slider.valueAsNumber);
    try { localStorage.setItem('volume', slider.value); } catch { /* it lasts until the page closes */ }
  });
  $('again').addEventListener('click', sounds.again);
}

// ---------------------------------------------------------------- windows of their own, opened from the note about the site or from under the list

/** The playlists, the changes to the site and the places to leave a tip. Close, Escape, a tap beside them and the phone's own way back close them, and lead back to the button that opened them, in the note or under the list. */
function popups(note) {
  let held = false; // whether the open one has a place among the pages to go back to
  let from = null; // the button that opened it
  for (const button of document.querySelectorAll('[data-popup]')) button.addEventListener('click', () => {
    const box = $(button.dataset.popup);
    from = button;
    if (box.id === 'playlists' && !$('groups').children.length) drawPlaylists();
    if (box.id === 'changes') drawChanges();
    note(false);
    box.showModal();
    box.querySelector('.inside').scrollTop = 0;
    stage.controls?.pause(true);
    held = narrow.matches;
    if (held) history.pushState(null, '', location.href);
  });
  for (const box of document.querySelectorAll('.popup')) {
    box.querySelector('[data-shut]').addEventListener('click', () => box.close());
    let beside = false; // a press that starts in the text and ends beside it is a selection
    box.addEventListener('pointerdown', (e) => { beside = e.target === box; });
    box.addEventListener('click', (e) => { if (beside && e.target === box) box.close(); });
    box.addEventListener('close', () => {
      hush();
      stage.controls?.pause(!picked || sheet.on);
      if ($('note').contains(from)) note(true);
      from.focus({ preventScroll: true });
      if (held) { held = false; history.back(); }
    });
  }
  addEventListener('popstate', () => { held = false; document.querySelector('dialog[open]')?.close(); });
}

/**
 * The changes to the site, by the visitor's own clock: a fold for each day with the major things on top, see #major in index.html, and all the
 * changes to the site in a fold of their own under them. The newest day is open.
 */
function drawChanges() {
  const box = $('changes').querySelector('.inside'), read = (id) => [...$(id).children].map((li) => ({ at: new Date(li.querySelector('time').dateTime), text: li.querySelector('span').textContent }));
  if (!drawChanges.all) { drawChanges.all = [read('major'), read('log')]; $('major').remove(); $('log').remove(); }
  const where = japanese() ? 'ja-JP' : 'en-GB', day = new Intl.DateTimeFormat(where, { day: 'numeric', month: 'long', year: 'numeric' }), date = new Intl.DateTimeFormat(where, { day: 'numeric', month: 'long' }), clock = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit' });
  const [major, log] = drawChanges.all, days = [...new Set([...major, ...log].sort((a, b) => b.at - a.at).map(({ at }) => day.format(at)))];
  box.replaceChildren(...days.map((on, i) => {
    const [first, every] = [major, log].map((list) => list.filter(({ at }) => day.format(at) === on)), n = every.length;
    const lines = (list) => make('ul', {}, ...list.map(({ at, text }) => make('li', {}, make('time', { dateTime: at.toISOString(), textContent: clock.format(at) }), make('span', { textContent: text }))));
    const fold = make('details', { className: 'day', open: !i }, make('summary', {}, make('b', { textContent: on, lang: page.lang }), make('small', { textContent: n ? plural(n, '{0} change', '{0} changes') : '', lang: page.lang })));
    if (first.length) fold.append(make('ul', { className: 'major' }, ...first.map(({ text }) => make('li', { textContent: text }))));
    if (n && first.length) fold.append(make('details', { className: 'every' }, make('summary', { textContent: t(n > 1 ? 'All {0} changes on {1}' : 'The change on {1}', n, date.format(every[0].at)), lang: page.lang }), lines(every)));
    else if (n) fold.append(lines(every));
    return fold;
  }));
}

let sampled = null; // the button in the playlists whose sound plays

/** Stops the sound that one of those buttons plays. */
function hush() {
  if (!sampled) return;
  sounds.stop();
  face(sampled, false);
  sampled = null;
}

/** What such a button shows and says. */
function face(button, on) {
  button.classList.toggle('on', on);
  button.setAttribute('aria-label', t(on ? 'Stop {0}' : 'Play {0}', button.title));
  button.innerHTML = pictogram(on ? 'stop' : 'play');
}

/** A button that plays a sound of the playlists, and stops it when pressed again. Another one takes over from it. */
function player(sound) {
  const button = make('button', { type: 'button', className: 'player', title: sounds.titleOf(sound) });
  face(button, false);
  button.addEventListener('click', () => {
    const again = sampled === button;
    hush();
    if (again) return;
    sampled = button;
    face(button, true);
    sounds.sample(sound, () => { if (sampled === button) { face(button, false); sampled = null; } });
  });
  return button;
}

/** The groups of trains whose arrival sound is picked at random, straight from what sounds.js picks from. */
function drawPlaylists() {
  const per = (share) => `${Math.round(share * 10) / 10}%`;
  $('groups').append(...sounds.PLAYLISTS.map(([jp, name, who, chances]) => make('section', {},
    make('h3', {}, make('b', { lang: 'ja', textContent: jp }), ` ${t(name)}`),
    make('p', { textContent: Array.isArray(who) ? who.map(lineName).join(japanese() ? '、' : ', ') : t(who) }),
    make('ul', {}, ...sounds.shares(chances).map(([sound, share]) => {
      const row = make('li', {}, sound ? player(sound) : '', make('span', { textContent: sound ? sounds.titleOf(sound) : t('No sound') }), make('b', { textContent: per(share) }));
      row.style.setProperty('--share', `${share}%`);
      return row;
    })))));
}

// ---------------------------------------------------------------- start

/** The note about the site: opens under a mouse, with the keyboard's focus or on a tap. */
function aboutNote() {
  const ask = $('ask');
  // On a first visit the button pulses, until the note has been opened
  let known = null;
  try { known = localStorage.getItem('note'); } catch { /* storage switched off */ }
  if (!known) ask.classList.add('new');
  $('built').textContent = trains.filter((t) => t.kind === 'detailed').length;
  popups(floats($('guide'), ask, $('note'), (on) => {
    if (on && ask.classList.replace('new', 'known')) try { localStorage.setItem('note', 'seen'); } catch { /* it pulses again the next time */ }
  }));
}

/**
 * A note that floats over the page. It is open while the mouse is over its button or over the note itself, and opens with the keyboard or on a tap as well; Esc or a tap
 * elsewhere closes it. box holds the button and the note, turned(on) is told each time. Returns what opens it, or closes it with false.
 */
function floats(box, ask, note, turned) {
  let wait, finger = false;
  const elsewhere = (e) => { if (!box.contains(e.target)) show(false); };
  const escape = (e) => {
    if (e.key !== 'Escape') return;
    if (note.contains(document.activeElement)) ask.focus();
    show(false);
    e.stopImmediatePropagation();
  };
  const show = (on) => {
    clearTimeout(wait);
    if (on !== note.hidden) return;
    note.hidden = !on;
    ask.setAttribute('aria-expanded', String(on));
    const listen = on ? addEventListener : removeEventListener;
    listen('pointerdown', elsewhere);
    listen('keydown', escape, true);
    turned(on);
  };
  box.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') show(true); });
  box.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') wait = setTimeout(show, 200, false); });
  ask.addEventListener('pointerdown', (e) => { finger = e.pointerType !== 'mouse'; });
  ask.addEventListener('focus', () => { if (ask.matches(':focus-visible')) show(true); });
  box.addEventListener('focusout', (e) => { if (!box.contains(e.relatedTarget)) show(false); });
  ask.addEventListener('click', (e) => show(finger || !e.detail ? note.hidden : true)); // a mouse has opened it already
  return show;
}

/** The count at the end of the note: visits in all and this month, kept by functions/visits.js. Without an answer the line stays hidden. */
async function visits() {
  let counted = null; // one visit for each tab, however often the page is reloaded in it
  try { counted = sessionStorage.getItem('counted'); } catch { /* storage switched off */ }
  try {
    const answer = await fetch(new URL('visits', root), { method: counted ? 'GET' : 'POST', cache: 'no-store' });
    if (!answer.ok) return;
    const { total, month } = await answer.json(), say = (n) => n.toLocaleString('en-GB');
    if (!(total > 0 && month >= 0)) return;
    visits.speak = () => { $('visits').textContent = t(total === 1 ? '{0} visit, {1} this month' : '{0} visits, {1} this month', say(total), say(month)); };
    visits.speak();
    $('visits').hidden = false;
    sessionStorage.setItem('counted', 'yes');
  } catch { /* the viewer does without */ }
}

// ---------------------------------------------------------------- Japanese and English

/** Puts the page in the language picked last time on this device, or else in English, before anything is drawn. */
async function language() {
  let kept = null;
  try { kept = localStorage.getItem('language'); } catch { /* storage switched off */ }
  try { await speak(kept); } catch { /* it stays English */ }
  page.classList.remove('waiting');
  notice($('none'), '該当する車両はありません', t('No train matches that search.'));
  $('languages').addEventListener('click', () => pickLanguage(japanese() ? 'en' : 'ja'));
  languageSwitch();
}

/** The switch: a click anywhere on it changes to the other language, and it says so in that one. */
function languageSwitch() {
  $('languages').setAttribute('aria-checked', String(japanese()));
  $('languages').title = japanese() ? 'Switch to English' : '日本語に切り替え';
}

/** Switches the language, with everything on the page as it was. */
async function pickLanguage(to) {
  try { await speak(to); } catch { return; } // the words did not come
  try { localStorage.setItem('language', to); } catch { /* it lasts until the page closes */ }
  languageSwitch();
  const list = $('trains'), top = list.scrollTop, shut = [...list.children].map((s) => s.classList.contains('shut'));
  notice($('none'), '該当する車両はありません', t('No train matches that search.'));
  list.replaceChildren();
  drawList();
  if (!picked) offer();
  [...list.children].forEach((s, i) => { s.classList.toggle('shut', shut[i]); s.querySelector('.fold').setAttribute('aria-expanded', String(!shut[i])); });
  list.scrollTop = top;
  setMode(page.dataset.mode);
  phones.speak();
  viewCube.cube.speak();
  visits.speak?.();
  tick();
  $('groups').replaceChildren(); // drawn afresh when it opens
  route.drawn = null;
  document.title = t('Japanese Trains 2 model viewer');
  if (!now.train) return;
  now.train.button.setAttribute('aria-current', 'true');
  document.title = t('{0}, Japanese Trains 2 model viewer', called(now.train));
  const row = $('cars'), left = row.scrollLeft, k = [...row.children].findIndex((b) => b.getAttribute('aria-pressed') === 'true');
  drawLiveries.train = null;
  drawLiveries();
  drawCars();
  if (now.view === 'consist' && k >= 0) { row.children[k].setAttribute('aria-pressed', 'true'); tell((now.set.trains ?? now.set.cars)[k]); }
  row.scrollLeft = left;
  route.set();
  blueprint.set();
}

async function start() {
  await language();
  sounds.listen();
  volume();
  sheet.start();
  $('stage').inert = true; // under the menu
  for (const e of document.querySelectorAll('[data-pict]')) e.insertAdjacentHTML('afterbegin', pictogram(e.dataset.pict));
  modeSwitch();
  viewCube();
  route.start();
  blueprint.start();
  phones();
  try {
    stage = new Stage($('canvas'));
    setMode(page.dataset.mode === 'dark' ? 'dark' : 'light');
  } catch {
    // The list and the names still work, with an empty stage
    const no = t('This browser could not start 3D graphics (WebGL 2), which the viewer needs.');
    stage = { setMode() {}, setHour() {}, setWire() {}, setBed() {}, resize() {}, frame() {}, clear() {}, paint() {}, home() {}, visit() {}, face() {}, turnTo() {}, pickOut() {}, swing() {}, couple(joining, at, ended) { ended(); }, meet() {}, show: async () => { setTimeout(say, 0, no, '3D表示をご利用になれません'); return true; } };
    say(no, '3D表示をご利用になれません');
  }
  const size = () => stage.resize($('canvas').clientWidth, $('canvas').clientHeight, devicePixelRatio);
  new ResizeObserver(size).observe($('canvas'));
  size();
  board = new Board($('lights'), still);
  stage.onRenew = () => { board.renew(); if (stage.roll) sounds.hush(); };
  const title = $('top').querySelector('.title'), frame = 14; // the frame round the lights, see .board and #lights
  const fit = () => {
    const { paddingLeft, paddingRight } = getComputedStyle(title);
    const room = title.clientWidth - (parseFloat(paddingLeft) || 0) - (parseFloat(paddingRight) || 0);
    const wide = board.resize(room - frame) + frame, tall = parseFloat($('lights').style.height) + frame + 46; // 46: the strip, see .sign
    const beside = wide + tall <= room && !narrow.matches;
    $('board').classList.toggle('wide', beside);
    $('board').style.width = $('hours').style.width = `${beside ? wide + tall : wide}px`;
    $('clock').style.width = $('board').querySelector('.sign').style.marginRight = beside ? `${tall}px` : '';
    tick();
  };
  new ResizeObserver(fit).observe(title);
  const foot = document.querySelector('.foot');
  new ResizeObserver(() => foot.parentElement.style.setProperty('--foot-height', `${foot.offsetHeight}px`)).observe(foot); // the thumb stick stands on it
  fit();
  // The minute hand steps with the minute. A tab in the background may sleep through some, so look again on the way back
  const next = () => { tick(); setTimeout(next, 60000 - (Date.now() % 60000) + 20); };
  clockwork();
  next();
  document.addEventListener('visibilitychange', tick);
  try {
    let liveries, shows;
    [trains, liveries, formations, couples, shows] = await Promise.all(['trains.json', 'liveries.json', 'formations.json', 'couples.json', 'showcases.json'].map(async (file) => {
      const answer = await fetch(new URL(file, import.meta.url), { cache: 'no-cache' });
      if (!answer.ok) throw new Error(answer.status);
      return answer.json();
    }));
    lines = liveries.lines;
    for (const t of trains) t.services = [];
    for (const [names, ids] of liveries.services) for (const t of trains) if (ids.includes(t.id)) t.services.push(...names);
    for (const t of trains) { t.liveries = liveries.trains[t.id] ?? []; t.lines ??= liveries.others[t.id]; }
    // The line-ups of the showcase, as further trains of the list: with the lines and colours of the trains that stand there
    trains.push(...shows.map((show) => {
      const all = standing(show);
      return { ...show, kind: 'showcase', group: 'Showcase', search: `${show.series} 展示`, services: [], liveries: [], track: all[0].train.track, lines: [...new Set(all.map(({ livery }) => livery?.lines[0]).filter(Boolean))], swatch: all.map(({ train, livery }) => coloursOf(train, livery)?.[0] ?? PLAIN[0]) };
    }));
  } catch {
    page.classList.remove('menu');
    say(t('The list of trains could not be loaded. Check the connection and reload the page.'), 'ただいま車両一覧を表示できません');
    return;
  }
  drawList();
  $('search').addEventListener('input', filter);
  for (const b of $('kinds').children) b.addEventListener('click', () => { press('kinds', 'kind', b.dataset.kind); filter(); });
  for (const b of $('views').children) b.addEventListener('click', () => change(b.dataset.view));
  $('reset').addEventListener('click', reset);
  $('cars').addEventListener('wheel', wheelCars, { passive: false });
  stage.onReset = reset;
  stage.onLook = (camera) => viewCube.cube.show(camera);
  stage.onDoors = doors;
  stage.onHorn = horn;
  stage.onBed = trackBed;
  try { if (localStorage.getItem('bed') === 'off') stage.setBed(false); } catch { /* storage switched off */ }
  stage.onAgain = () => $('again').click(); // nothing for a line-up, whose button is off
  $('open').addEventListener('click', back);
  $('before').addEventListener('click', () => step(-1));
  $('after').addEventListener('click', () => step(1));
  const close = () => { if (sheet.on) sheet.close(); else location.hash = shown(); }; // moved() does the rest
  $('close').addEventListener('click', close);
  $('home').addEventListener('click', restart);
  $('doors').addEventListener('click', doors);
  $('couple').addEventListener('click', () => { location.hash = address(now.train, now.livery, '', now.mate ? null : pairOf(now.train).mate); });
  $('partner').addEventListener('change', coupleButton);
  touch();
  aboutNote();
  document.querySelectorAll('.trains, .inside, .leaflet, .settings, .cars').forEach(bars);
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !document.querySelector('dialog[open]') && (sheet.on || (!picked && now.train))) close(); });
  addEventListener('keydown', stepCars);
  addEventListener('hashchange', moved);
  requestAnimationFrame(stage.frame);
  visits(); // by itself: nothing waits for it
  offer();
}

export const ready = start();
export const peek = () => ({ now, stage, trains, sounds }); // for the checks
