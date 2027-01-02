// The page that tells whether a blueprint is official: it looks at the stamp in the file, see stamp.js.
import { check } from './stamp.js';
import { ask } from './key.js';
import { words } from './words.js';

const $ = (id) => document.getElementById(id), ja = () => document.documentElement.lang === 'ja', say = (key, ...v) => { const w = words[key][ja() ? 1 : 0]; return typeof w === 'function' ? w(...v) : w; };
const done = []; let known = null;
function speak() {
  for (const e of document.querySelectorAll('[data-say]')) e.innerHTML = say(e.dataset.say); // our own words only, from words.js
  document.title = `${say('check_title')}, Japanese Trains 2`; $('language').textContent = ja() ? 'English' : '日本語'; $('language').lang = ja() ? 'en' : 'ja'; list();
}
function list() {
  $('states').replaceChildren(...done.map(({ name, state, says }) => {
    const li = document.createElement('li'), b = document.createElement('b'), p = document.createElement('p'); li.className = state; b.textContent = name;
    p.textContent = state === 'off' ? say('check_off') : state === 'official' ? say('is_official', says, new Date(says.at).toLocaleDateString(ja() ? 'ja-JP' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' })) : say(`is_${state}`, says); li.append(b, p); return li;
  }));
}
$('language').addEventListener('click', () => { document.documentElement.lang = ja() ? 'en-GB' : 'ja'; try { localStorage.setItem('language', ja() ? 'ja' : 'en'); } catch { /* storage switched off */ } speak(); });
/** The public keys of the site. Before the first stamped sheets are in the project they come from the server. */
async function keys() { const k = await (await fetch('./stamps.json', { cache: 'no-cache' })).json(); if (!k.keys.length) k.keys = await ask('public').then((a) => [a.key], () => []); return k; }
async function take(files) {
  known ??= await keys(); done.length = 0;
  for (const f of files) done.push({ name: f.name, ...(known.keys.length ? await check(new Uint8Array(await f.arrayBuffer()), known) : { state: 'off' }) });
  if (!known.keys.length) known = null; list();
}
const drop = $('drop'); let over = 0;
addEventListener('dragover', (e) => e.preventDefault()); addEventListener('dragenter', (e) => { e.preventDefault(); over++; drop.classList.add('over'); }); addEventListener('dragleave', () => { if (!--over) drop.classList.remove('over'); });
addEventListener('drop', (e) => { e.preventDefault(); over = 0; drop.classList.remove('over'); take([...e.dataTransfer.files]); });
$('files').addEventListener('change', (e) => { take([...e.target.files]); e.target.value = ''; }); $('pick-files').addEventListener('click', () => $('files').click());
speak();
