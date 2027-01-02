// The blueprint generator: takes the files that were dropped, lists the trains in them, draws those that are ticked and offers the sheets as downloads.
// The files of a train are only read here, by this page. With a key, the site stamps the finished sheets, and gets their names and fingerprints for that, see stamp.js.
// Without one they are unofficial: nothing can be filled in, and there is only a PDF of flat pictures with a watermark, see flat.js.
import { show } from '../blueprint.js';
import { find, printOf, kinds, dateOf, halves } from './trains.js';
import { carSheet, setSheet, noseSheet, noses, placed } from './engine/sheet.js';
import { svg } from './engine/svg.js';
import { pdf } from './engine/pdf.js';
import { zip } from './engine/zip.js';
import { spot } from './spots.js';
import { flat } from './flat.js';
import { forget, kept, stamped, unlock } from './key.js';
import { words } from './words.js';

const $ = (id) => document.getElementById(id), ja = () => document.documentElement.lang === 'ja', say = (key, ...v) => { const w = words[key][ja() ? 1 : 0]; return typeof w === 'function' ? w(...v) : w; };
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const get = async (url) => { const r = await fetch(url); if (!r.ok) throw new Error(url); return r.json(); };
const LOCKED = { name: 'UNOFFICIAL JPT2 BLUEPRINT | DO NOT DISTRIBUTE', lines: '', version: '0.A.Q', credit: 'JPT2 viewer site' }, today = () => new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
let who = null, trouble = null, trains = [], busy = false, stop = false, letters = null; const done = [];

/** The words of the page in the language picked, in everything that carries data-say. */
function speak() {
  for (const e of document.querySelectorAll('[data-say]')) e.innerHTML = say(e.dataset.say); // our own words only, from words.js
  document.title = say('title'); $('language').textContent = ja() ? 'English' : '日本語'; $('language').lang = ja() ? 'en' : 'ja'; lock(); list(); for (const d of done) d.speak();
}
$('language').addEventListener('click', () => { document.documentElement.lang = ja() ? 'en-GB' : 'ja'; try { localStorage.setItem('language', ja() ? 'ja' : 'en'); } catch { /* storage switched off */ } speak(); });

// ---------------------------------------------------------------- the key
function lock() {
  $('locked').hidden = !!who; $('unlocked').hidden = !who; $('by').textContent = who ? say('unlocked', who.name) : ''; $('trouble').hidden = !trouble; $('trouble').textContent = trouble ? say(`key_${trouble}`) : '';
  $('date').disabled = !who; if (!who) $('date').value = today();
}
async function enter(key) { if (!key.trim() || busy) return; $('unlock').disabled = true; try { who = await unlock(key); trouble = null; message(null); $('key').value = ''; } catch (e) { who = null; trouble = e.why ?? 'down'; } $('unlock').disabled = false; lock(); list(); }
$('enter').addEventListener('submit', (e) => { e.preventDefault(); enter($('key').value); });
$('forget').addEventListener('click', () => { if (busy) return; forget(); who = trouble = null; lock(); list(); });
/** Whose model it is, as far as one can tell: what its last sheets say, else the holder of the key. */
const credit = (t) => t.credit || (t.known || who.name === 'YellowAquarium' ? 'YellowAquarium' : `${who.name} and YellowAquarium`);

// ---------------------------------------------------------------- taking the files
async function inside(entry, path, out) { // a folder gives its files in lots of a hundred
  if (entry.isFile) { if (/\.(glb|svg|json|md)$/i.test(entry.name)) out.push({ path: path + entry.name, file: await new Promise((yes, no) => { entry.file(yes, no); }) }); return; }
  const reader = entry.createReader(); for (;;) { const lot = await new Promise((yes, no) => { reader.readEntries(yes, no); }); if (!lot.length) break; for (const e of lot) if (!/^(\.git|node_modules)$/.test(e.name)) await inside(e, `${path}${entry.name}/`, out); }
}
async function take(files) {
  if (busy) return; message('looking'); try {
    const [known, liveries] = await Promise.all([get('../trains.json').catch(() => []), get('../liveries.json').catch(() => null)]), got = await find(files, known); trains = got.trains;
    const names = (id) => [...(liveries?.trains?.[id] ?? []).flatMap((l) => l.lines ?? []), ...(liveries?.others?.[id] ?? [])].map((l) => liveries.lines?.[l]?.[0]).filter(Boolean);
    for (const t of trains) { t.on = t.state === 'none' || t.state === 'changed'; if (t.known && !/line|shinkansen|and|,/i.test(t.lines)) { const n = [...new Set(names(t.id))]; if (n.length) t.lines = n.join(', ').replace(/, ([^,]*)$/, ' and $1'); } }
    message(trains.length ? null : 'nothing', got.notes.includes('placeholders') ? say('placeholders') : ''); list(); if (trains.length) $('found').scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (e) { message('failed', e.message); }
}
function message(key, more = '') { $('message').textContent = [key ? say(key) : '', more].filter(Boolean).join(' '); $('message').hidden = !$('message').textContent; }
const drop = $('drop'); let over = 0;
addEventListener('dragover', (e) => e.preventDefault()); addEventListener('dragenter', (e) => { e.preventDefault(); over++; drop.classList.add('over'); }); addEventListener('dragleave', () => { if (!--over) drop.classList.remove('over'); });
addEventListener('drop', async (e) => {
  e.preventDefault(); over = 0; drop.classList.remove('over'); const items = [...e.dataTransfer.items].map((i) => i.webkitGetAsEntry?.()).filter(Boolean), out = [];
  if (!items.length) { take([...e.dataTransfer.files].map((file) => ({ path: file.name, file }))); return; }
  message('looking'); for (const i of items) await inside(i, '', out).catch(() => {}); take(out);
});
for (const id of ['files', 'folder']) $(id).addEventListener('change', (e) => { take([...e.target.files].map((file) => ({ path: file.webkitRelativePath || file.name, file }))); e.target.value = ''; });
$('pick-files').addEventListener('click', () => $('files').click()); $('pick-folder').addEventListener('click', () => $('folder').click()); if (!('webkitdirectory' in $('folder'))) $('pick-folder').hidden = true;

// ---------------------------------------------------------------- the list of trains
function list() {
  if (who) for (const t of trains) t.credit = credit(t); $('found').hidden = !trains.length; const box = $('trains'); box.replaceChildren(...trains.map((t, i) => {
    const tick = el('input', { type: 'checkbox', checked: t.on, id: `t${i}` }); tick.addEventListener('change', () => { t.on = tick.checked; count(); });
    const n = t.list.length, bare = t.list.filter((c) => c.isBaked).length, about = [say('cars', n), bare === n ? say('onlyBaked') : bare ? say('someBaked', bare) : '', say(`state_${t.state}`, t.had), t.missing.length ? say('missing', t.missing.join(', ')) : '', t.extra.length ? say('extra', t.extra.join(', ')) : '', !t.order && n > 1 ? say('noOrder') : ''].filter(Boolean);
    const field = (key, wide, pattern) => { const input = el('input', { type: 'text', value: (who ? t : LOCKED)[key] ?? '', spellcheck: false, disabled: !who }); if (pattern) input.pattern = pattern; input.addEventListener('input', () => { t[key] = input.value.trim(); }); return el('label', { className: wide }, el('span', { textContent: say(`field_${key}`) }), input); };
    return el('li', {}, el('div', { className: 'head' }, tick, el('label', { htmlFor: `t${i}` }, el('b', { textContent: t.name || t.id }), el('small', { textContent: about.join(' ') }))), el('div', { className: 'fields' }, field('name', 'wide'), field('lines', 'wide'), field('version', 'short', '\\d+\\.\\d+\\.\\d+'), field('credit', 'mid')));
  })); count();
}
function count() { const n = trains.filter((t) => t.on).length; $('draw').disabled = busy || !n; $('draw').textContent = say('draw', n); $('all').hidden = trains.length < 3; $('all').textContent = say(n === trains.length ? 'none' : 'all'); }
$('all').addEventListener('click', () => { const on = trains.some((t) => !t.on); for (const t of trains) t.on = on; list(); });

// ---------------------------------------------------------------- drawing
/** Several cars at once, each in a worker of its own. */
class Crew {
  constructor(n) { this.free = []; this.wait = []; this.jobs = new Map(); this.id = 0; for (let i = 0; i < n; i++) this.hire(); }
  hire() { const w = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' }); w.onmessage = ({ data }) => { const j = this.jobs.get(data.id); this.jobs.delete(data.id); this.free.push(w); if (data.version !== globalThis.version) { globalThis.stale?.(); data.error = 'old'; } if (data.error) j.no(new Error(data.error)); else j.yes(data); this.next(); }; w.onerror = (e) => { e.preventDefault(); const mine = [...this.jobs].find(([, j]) => j.w === w); w.terminate(); if (mine) { this.jobs.delete(mine[0]); mine[1].no(new Error(e.message || 'the browser stopped it')); } this.broken = (this.broken ?? 0) + 1; if (this.broken < 12) this.hire(); }; this.free.push(w); this.next(); }
  draw(read) { return new Promise((yes, no) => { this.wait.push({ read, yes, no }); this.next(); }); }
  async next() { if (!this.free.length || !this.wait.length) return; const w = this.free.pop(), j = this.wait.shift(), id = this.id++; j.w = w; this.jobs.set(id, j); try { const bytes = await j.read(); w.postMessage({ id, bytes, version: globalThis.version }, [bytes]); } catch (e) { this.jobs.delete(id); this.free.push(w); j.no(e); this.next(); } }
  end() { for (const w of [...this.free, ...[...this.jobs.values()].map((j) => j.w)]) w.terminate(); }
}
$('draw').addEventListener('click', async () => {
  const todo = trains.filter((t) => t.on), me = who, wrong = me && todo.find((t) => !/^\d+\.\d+\.\d+$/.test(t.version) || !t.name || !t.credit); if (wrong) { message(null, say('fill', wrong.name || wrong.id)); $('message').scrollIntoView({ block: 'center' }); return; }
  for (const d of done) d.quit?.(); busy = true; stop = false; message(null); count(); $('work').hidden = false; $('stop').disabled = false; const total = todo.reduce((a, t) => a + t.list.length, 0); let n = 0; const step = (t) => { $('bar').max = total; $('bar').value = n; $('now').textContent = say('now', t.name, n, total); };
  const crew = new Crew(Math.max(1, Math.min(4, (navigator.hardwareConcurrency ?? 4) - 1, navigator.deviceMemory ? Math.max(1, Math.floor(navigator.deviceMemory / 2)) : 4)));
  try {
    letters ??= await get('./engine/inter/letters.json');
    for (const t of todo) {
      if (stop) break; step(t);
      try {
        const cars = await Promise.all(t.list.map(async (c) => { const print = { v: '' }; const r = await crew.draw(async () => { if (stop) throw new Error('stopped'); const b = await c.source.arrayBuffer(); print.v = await printOf(c.isBaked, b.slice(0)); return b; }).catch((e) => { throw new Error(stop ? 'stopped' : `${c.file}: ${e.message}`); }); n++; step(t); return { ...c, ...r, print: print.v }; })); kinds(cars);
        const date = me && $('date').value ? $('date').value : today(), set = { name: t.name, lines: t.lines, version: t.version, credit: t.credit, date: dateOf(date), year: date.slice(0, 4), note: halves(t.list), cars, noses: noses(cars) };
        let made = null; if (me) try { made = await official(t, set); } catch (e) { if (!e.why) throw e; message(`stamp_${e.why}`); if (e.why === 'wrong' || e.why === 'cancelled') { forget(); who = null; trouble = e.why; lock(); list(); } }
        if (stop) break; result(t, made ?? await unofficial(t, set), cars, !!made);
      } catch (e) { if (stop) break; n = todo.slice(0, todo.indexOf(t) + 1).reduce((a, q) => a + q.list.length, 0); done.unshift(fault(t, e.message)); results(); }
    }
  } catch (e) { message('failed', e.message); }
  crew.end(); busy = false; $('work').hidden = true; count(); if (done.length) $('results').scrollIntoView({ behavior: 'smooth', block: 'start' });
});
const layout = (t, set) => { const sheets = set.cars.map((c, i) => { const s = carSheet(set, i, letters); s.at = placed(s, c.views); return [`${c.file}.svg`, s]; }); set.noses.forEach((n, k) => sheets.push([noseFile(t, set, n), noseSheet(set, k, letters)])); if (set.cars.length > 1) sheets.push([`${t.id}_whole_set.svg`, setSheet(set, letters)]); return sheets; };
/** <set>_nose.svg, and with the number of its first car where the noses of a set differ. */
const noseFile = (t, set, n) => `${t.id}_nose${set.noses.length > 1 ? `_car${set.cars[n.cars[0]].number.padStart(2, '0')}` : ''}.svg`;
const book = (sheets, set, subject) => pdf(sheets.map(([, s]) => s), { title: set.unofficial ? set.name : `${set.name} blueprints, v${set.version}, ${set.date}`, author: set.credit, subject, marks: sheets.map((_, i) => { const c = set.cars[i], n = set.noses[i - set.cars.length]; return c ? `Car ${c.number}` : n ? `Nose of car ${set.cars[n.cars[0]].number}` : 'The whole set'; }) });
/** With a key: every sheet as lines, each file with the stamp of the site. */
async function official(t, set) {
  const sheets = layout(t, set), names = [...sheets.map(([name]) => name), `${t.id}.pdf`], bytes = [...sheets.map(([, s]) => new TextEncoder().encode(svg(s))), await book(sheets, set, `\u00a9 ${set.year} ${set.credit}, CC BY-NC 4.0`)];
  const done = await stamped({ set: t.id, train: set.name, version: set.version, date: set.date }, names.map((file, i) => ({ file, bytes: bytes[i] })));
  return done.map((b, i) => ({ name: names[i], title: sheets[i]?.[1].title, at: sheets[i]?.[1].at, blob: new Blob([b], { type: i < sheets.length ? 'image/svg+xml' : 'application/pdf' }) }));
}
/** Without one: flat pictures, and only a PDF to save. */
async function unofficial(t, set) {
  const plain = { ...set, ...LOCKED, date: dateOf(today()), year: today().slice(0, 4), unofficial: true }, sheets = layout(t, plain), files = [];
  for (const [name, s] of sheets) { s.photo = await flat(s); files.push({ name, title: s.title, at: s.at, photo: s.photo.blob }); }
  files.push({ name: `unofficial_${t.id}.pdf`, blob: new Blob([await book(sheets, plain, 'Unofficial, do not distribute')], { type: 'application/pdf' }) }); return files;
}
$('stop').addEventListener('click', () => { stop = true; $('stop').disabled = true; });

// ---------------------------------------------------------------- the results
function save(blob, name) { const a = el('a', { href: URL.createObjectURL(blob), download: name }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 6e4); }
async function pack(sets) { const files = []; for (const s of sets) for (const f of s.files) files.push({ name: `blueprints/${s.id}/${f.name}`, bytes: new Uint8Array(await f.blob.arrayBuffer()) }); return zip(files); }
const button = (key, act, main) => { const b = el('button', { type: 'button', className: main ? 'main' : '' }); b.dataset.word = key; b.addEventListener('click', async () => { b.disabled = true; try { await act(); } finally { b.disabled = false; } }); return b; };
/** The places of a train that someone has ticked off, kept in this browser as [car, view, kind, x, y]. One that is no longer found is forgotten once its car is drawn. */
function passed(id, cars, all) {
  const load = () => { try { return JSON.parse(localStorage.getItem('ignored')) ?? {}; } catch { return {}; } }, row = ({ c, f }) => [c.file, f.view, f.kind, +f.x.toFixed(3), +f.y.toFixed(3)], skips = new Set(), here = new Set(cars.map((c) => c.file));
  const others = (load()[id] ?? []).filter((r) => { if (!here.has(r[0])) return true; let best = null, near = 0.1; for (const a of all) { const q = row(a), d = Math.hypot(q[3] - r[3], q[4] - r[4]); if (!skips.has(a) && q.slice(0, 3).join() === r.slice(0, 3).join() && d < near) { best = a; near = d; } } if (best) skips.add(best); return false; });
  const keep = () => { const k = load(), rows = [...others, ...[...skips].map(row)]; if (rows.length) k[id] = rows; else delete k[id]; try { localStorage.setItem('ignored', JSON.stringify(k)); } catch { /* for this visit only */ } }; keep();
  return { has: (a) => skips.has(a), get size() { return skips.size; }, turn(a, on) { if (on) skips.add(a); else skips.delete(a); keep(); } };
}
/** What the check found, car by car. A press on a spot goes to its sheet, and to the place on it, and the spot stays lit in the list until `quit`. */
function checked(id, cars, look) {
  const all = cars.flatMap((c, i) => c.faults.map((f) => ({ c, f, at: i }))), most = 60, box = el('div', { className: 'check' }), skips = passed(id, cars, all); let lit = null;
  const light = (a) => { lit = a; for (const b of box.querySelectorAll('li button')) { if (a && b.spot === a) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); } };
  const item = (a) => { const { c, f, at } = a, b = el('button', { type: 'button' }, el('img', { src: spot(c.views[f.view], f), alt: '', width: 120, height: 120 }), el('span', {}, el('b', { textContent: say('place', c.number, say(`view_${f.view}`)) }), el('br'), say(`fault_${f.kind}`))); b.spot = a; b.addEventListener('click', () => { light(a); look(at, f); });
    const tick = el('input', { type: 'checkbox', checked: skips.has(a) }), li = el('li', { className: skips.has(a) ? 'ignored' : '' }, b, el('label', {}, tick, say('ignore'))); tick.setAttribute('aria-label', `${say('ignore')}: ${say('place', c.number, say(`view_${f.view}`))}`);
    tick.addEventListener('change', () => { skips.turn(a, tick.checked); li.classList.toggle('ignored', tick.checked); box.querySelector('summary').textContent = head(); }); return li; };
  const head = () => (skips.size ? say('check_left', all.length - skips.size, skips.size) : say('check', all.length, new Set(all.map((a) => a.c)).size));
  const speak = () => { const open = box.querySelector('details')?.open ?? false; if (!all.length) box.replaceChildren(el('p', { textContent: say('clean') })); else box.replaceChildren(el('details', { open }, el('summary', { textContent: head() }), el('p', { innerHTML: say('check_what') }), el('ul', {}, ...all.slice(0, most).map(item)), ...(all.length > most ? [el('p', { textContent: say('check_more', all.length - most) })] : []))); light(lit); };
  return { box, speak, quit: () => light(null) };
}
/** The place of a fault on its sheet: a box of at least a metre round it, and about seven metres of the car in view. */
const spotOn = ([x, y, scale], f) => ({ x: x + f.x * scale, y: y - f.y * scale, half: Math.max(0.5, (f.size ?? 0) * 0.6 + 0.15) * scale, near: Math.max(3, Math.min(14, 420 / (7 * scale))) });
function result(t, files, cars, real) {
  const sheets = files.filter((f) => f.title), old = done.findIndex((d) => d.id === t.id); if (old >= 0) done.splice(old, 1); const d = { id: t.id, files, real, quit: () => notes.quit() };
  const view = el('div', { className: 'sheet' }), pick = el('select'); let now = 0, url = null; sheets.forEach((f, i) => pick.append(el('option', { value: i, textContent: f.title })));
  const look = async (i, f) => { now = (i + sheets.length) % sheets.length; pick.value = now; if (url) URL.revokeObjectURL(url); const s = sheets[now], u = url = URL.createObjectURL(s.blob ?? new Blob([`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297"><image href="${s.seen ??= URL.createObjectURL(s.photo)}" width="420" height="297"/></svg>`], { type: 'image/svg+xml' })); await show(view, u, sheets[now].title, () => url === u, null, f && spotOn(s.at[f.view], f)); }, turn = (i) => { notes.quit(); look(i); }; pick.addEventListener('change', () => turn(+pick.value));
  const buttons = !real ? [button('pdf', () => save(files.at(-1).blob, files.at(-1).name), true)] : [button('zip', async () => save(await pack([d]), `${t.id}_blueprints_v${t.version}.zip`), true), button('pdf', () => save(files.at(-1).blob, files.at(-1).name)), button('svg', () => save(sheets[now].blob, sheets[now].name))], before = el('button', { type: 'button', textContent: '\u2039' }), after = el('button', { type: 'button', textContent: '\u203a' }); before.addEventListener('click', () => turn(now - 1)); after.addEventListener('click', () => turn(now + 1));
  const state = el('p', { className: real ? '' : 'unofficial' }), notes = checked(t.id, cars, (i, f) => { look(i, f); view.scrollIntoView({ behavior: 'smooth', block: 'center' }); });
  d.box = el('article', {}, el('h3', { textContent: real ? `${t.name} v${t.version}` : t.name }), state, el('div', { className: 'row' }, before, pick, after), view, el('div', { className: 'row' }, ...buttons), notes.box); if (sheets.length < 2) before.hidden = after.hidden = true;
  d.speak = () => { notes.speak(); state.textContent = say(real ? 'official' : 'unofficial'); for (const b of buttons) b.textContent = say(b.dataset.word); before.ariaLabel = say('before'); after.ariaLabel = say('after'); pick.ariaLabel = say('sheet'); }; d.speak(); done.unshift(d); results(); requestAnimationFrame(() => look(0));
}
function fault(t, text) { const p = el('p'), d = { id: t.id, files: [], box: el('article', { className: 'fault' }, el('h3', { textContent: t.name }), p) }; d.speak = () => { p.textContent = say('fault', text); }; d.speak(); return d; }
function results() { $('results').hidden = !done.length; $('sets').replaceChildren(...done.map((d) => d.box)); $('everything').hidden = done.filter((d) => d.real).length < 2; }
$('everything').addEventListener('click', async (e) => { e.target.disabled = true; try { save(await pack(done.filter((d) => d.real)), 'blueprints.zip'); } finally { e.target.disabled = false; } });
addEventListener('beforeunload', (e) => { if (busy) e.preventDefault(); });
speak(); enter(kept() ?? '');
