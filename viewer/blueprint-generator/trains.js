// Finds the trains in what was dropped: which files belong together, what the cars are called, and whether there are blueprints of them already.
// A file is { path, file }, its path as in the folder that was dropped.

const last = (p) => p.split('/').at(-1), folder = (p) => p.split('/').slice(0, -1).join('/');
const number = (name) => name.match(/^car_?0*(\d+)/i)?.[1] ?? null;
/** The number that a car goes by, and what the letters of a Japanese type say about it. */
const PARTS = { ku: 'Ku', mo: 'Mo', sa: 'Sa', ro: 'Ro', ha: 'Ha', ne: 'Ne', shi: 'Shi', i: 'I', te: 'Te', ki: 'Ki', ni: 'Ni', de: 'De' };
export function typeOf(name) {
  const rest = name.replace(/^car_?\d+_?/i, '') || name, m = rest.match(/^((?:ku|mo|sa|ro|ha|ne|shi|te|ki|ni|de|i)+)(?=[\d_e]|$)/i); if (!m) return rest.toUpperCase().replace(/_/g, '-');
  const word = m[1].toLowerCase().match(/shi|ku|mo|sa|ro|ha|ne|te|ki|ni|de|i/g).map((k) => PARTS[k]).join(''), more = rest.slice(m[1].length).replace(/^_/, '').toUpperCase().replace(/_/g, '-'); return `${word} ${more}`.trim();
}
/** In a few words: cab car, motor car, trailer, Green car, pantograph. */
export function kindOf(type, notes, size) {
  const w = type.match(/^(?:Ku|Mo|Sa|Ro|Ha|Ne|Shi|Te|Ki|Ni|De|I)+(?= |$)/)?.[0] ?? '', green = /Ro/.test(w) || /green/i.test(notes), deck = /double-deck/i.test(notes) ? 'Double-deck ' : '', cab = /Ku/.test(w) || (!w && /\bcab\b/i.test(notes)) || (!w && !notes && size?.cab);
  let k = cab ? (/Mo/.test(w) ? 'Motor cab car' : 'Cab car') : /Mo/.test(w) ? 'Motor car' : /Sa/.test(w) ? 'Trailer' : w ? '' : 'Car';
  if (green) k = `${deck || ''}${deck ? 'Green' : 'Green'} car${cab ? ' with cab' : ''}`; else if (deck) k = `${deck}${k.toLowerCase()}`;
  if (size?.panto || /pantograph/i.test(notes)) k = `${k || 'Car'} with pantograph`.replace('with cab with', 'with cab and'); return k || 'Car';
}
/** The kind of every car once it is measured. A cab in the middle, where two sets meet, is said to be one. */
export function kinds(list) { const told = list.some((c) => /pantograph/i.test(c.notes)); list.forEach((c, i) => { c.kind = kindOf(c.type, c.notes, told ? { ...c.size, panto: false } : c.size); if (/cab/i.test(c.kind) && i && i < list.length - 1 && (c.gap >= 0.3 || list[i + 1].gap >= 0.3)) c.kind += ' at the coupling'; }); }
/** The cars in the table of a train's README: { file: [type, notes, number] }. The number comes from a column called Number, where there is one. */
export function table(text) {
  const out = {}; let plates = -1;
  for (const row of text.split(/\r?\n/)) {
    if (row.trim()[0] !== '|') { plates = -1; continue; } const c = row.split('|').map((v) => v.trim()), head = c.findIndex((v) => /^(car )?numbers?$/i.test(v)); if (head >= 0) plates = head;
    const at = c.findIndex((v) => /^`[\w.-]+`$/.test(v)); if (at < 0) continue; const type = c[at + 1] ?? '', notes = c.find((v, i) => i > at + 1 && i !== plates && /[a-z]/i.test(v)) ?? '', plate = plates > 0 ? c[plates] ?? '' : '';
    out[c[at].slice(1, -1).replace(/\.glb$/, '')] = type.includes(',') && !notes ? [type.split(',')[0], type.slice(type.indexOf(',') + 1).trim(), plate] : [type, notes, plate];
  } return out;
}
const hash = async (b) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 8).map((v) => v.toString(16).padStart(2, '0')).join('');
/** What a sheet remembers of the model that it was drawn from. */
export const printOf = async (baked, bytes) => `${baked ? 'baked' : 'raw'}:${await hash(bytes)}`;

/** Whether a .glb is the baked version, from its first few kilobytes. */
async function baked(f) {
  if (/(^|\/)baked\//i.test(f.path)) return true; if (/(^|\/)detailed\//i.test(f.path)) return false;
  const head = new DataView(await f.file.slice(0, 20).arrayBuffer()); if (head.byteLength < 20) return false;
  const text = await f.file.slice(20, 20 + head.getUint32(12, true)).text(); return /"generator"\s*:\s*"[^"]*bake/i.test(text);
}
/** All trains in the files, by name. known: the list of the site, trains.json. */
export async function find(files, known) {
  const sets = new Map(), notes = [], glbs = files.filter((f) => /\.glb$/i.test(f.path)), own = glbs.filter((f) => !/(^|\/)placeholders\//i.test(f.path)); if (own.length < glbs.length) notes.push('placeholders');
  const byCar = new Map(known.filter((t) => t.kind === 'detailed').flatMap((t) => Object.keys(t.cars ?? {}).map((c) => [c, t])));
  for (const f of own) {
    const name = last(f.path).replace(/\.glb$/i, ''), dir = folder(f.path), id = last(dir) || byCar.get(name)?.id || ''; if (!sets.has(id)) sets.set(id, { id, cars: new Map(), dirs: new Set(), sheets: [] });
    const s = sets.get(id); s.dirs.add(dir); if (!s.cars.has(name)) s.cars.set(name, { file: name }); const c = s.cars.get(name), b = await baked(f); c[b ? 'baked' : 'raw'] ??= f.file;
  }
  const out = [];
  for (const s of sets.values()) {
    const in_ = (n) => files.find((f) => s.dirs.has(folder(f.path)) && last(f.path).toLowerCase() === n), at = in_('formation.json'), readme = in_('readme.md'); let order = null;
    if (at) try { order = JSON.parse(await at.file.text()); if (!Array.isArray(order) || order.some((c) => typeof c.file !== 'string')) order = null; } catch { order = null; } // sorted by number instead
    const site = known.find((t) => t.id === s.id && t.kind === 'detailed') ?? byCar.get([...s.cars.keys()][0]), text = readme ? table(await readme.file.text()) : {};
    let list = order ? order.filter((c) => s.cars.has(c.file)).map((c) => ({ ...c })) : [...s.cars.keys()].sort((a, b) => (number(a) ?? 999) - (number(b) ?? 999) || a.localeCompare(b)).map((file) => ({ file, flip: false, gap: 0 }));
    if (!order && list.length > 1 && site) { const f = list.at(-1); f.flip = true; }
    s.missing = order ? order.filter((c) => !s.cars.has(c.file)).map((c) => c.file) : []; s.extra = order ? [...s.cars.keys()].filter((c) => !order.some((o) => o.file === c)) : []; s.order = !!order; if (!list.length) list = [...s.cars.keys()].map((file) => ({ file, flip: false, gap: 0 }));
    const back = order && number(list.at(-1).file) === '1' && number(list[0].file) !== '1'; // car 1 leads on the sheets
    const gaps = list.map((c) => c.gap ?? 0); if (back) { list.reverse(); gaps.push(0); gaps.reverse(); gaps.pop(); }
    s.list = list.map((c, i) => { const car = s.cars.get(c.file), t = text[c.file] ?? site?.cars?.[c.file]?.slice(1) ?? [typeOf(c.file), '']; return { file: c.file, source: car.raw ?? car.baked, isBaked: !car.raw, number: number(c.file) ?? String(i + 1), type: t[0] || typeOf(c.file), notes: t[1] ?? '', plate: text[c.file]?.[2] ?? '', ahead: back ? !!c.flip : !c.flip, gap: gaps[i] || 0, length: c.length }; });
    const rail = site?.search?.match(/JPT2 name ((?:\([^)]*\)|[^()])+)\)/)?.[1] ?? null, by = site?.search?.match(/^JR[EWC]\b/)?.[0]; s.name = site ? firm(rail ?? (by && !/^JR/.test(site.name) ? `${by} ${site.name}` : site.name)) : s.id && !/^(models?|raw|baked|new folder|downloads?|desktop)$/i.test(s.id) ? s.id.toUpperCase() : s.list.length === 1 ? s.list[0].type : '';
    s.lines = site?.note?.replace(/,? *\d+( \+ \d+)* cars?$/, '').replace(/ lines?$/, '') ?? ''; s.known = !!site; s.id ||= (s.name || 'train').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'train';
    s.sheets = files.filter((f) => /\.svg$/i.test(f.path) && last(folder(f.path)) === s.id && /(^|\/)blueprints\//i.test(f.path)); await compare(s); out.push(s);
  }
  return { trains: out.sort((a, b) => a.id.localeCompare(b.id, 'en', { numeric: true })), notes };
}
/** The name of a train with its company in front, in short, as on every sheet. */
const firm = (name) => name.replace(/^JR West /, 'JRW ').replace(/^(?=E\d)/, 'JRE ').replace(/^(?=N700)/, 'JRC ');
/** Whether the sheets that came along still show the model: s.state is none, current, changed or unknown. */
async function compare(s) {
  s.version = '0.1.0'; s.state = 'none'; if (!s.sheets.length) return; const heads = new Map(); let version = null;
  for (const f of s.sheets) { const t = await f.file.slice(0, 6000).text(); heads.set(last(f.path).replace(/\.svg$/i, ''), t.match(/<metadata>models ([^<]*)</)?.[1] ?? ''); s.credit ||= t.match(/<desc>[^<]*\u00a9 \d+ ([^<]*), CC BY-NC/)?.[1] ?? ''; const v = t.match(/<desc>v(\d+)\.(\d+)\.(\d+)/)?.slice(1).map(Number); if (v && (!version || v[0] - version[0] || v[1] - version[1] || v[2] - version[2]) && (!version || v[0] * 1e6 + v[1] * 1e3 + v[2] > version[0] * 1e6 + version[1] * 1e3 + version[2])) version = v; }
  s.had = version ? version.join('.') : null; if (version) s.version = [version[0], version[1], version[2] + 1].join('.');
  if (s.list.some((c) => !heads.has(c.file))) { s.state = 'changed'; return; } if (s.list.some((c) => !heads.get(c.file))) { s.state = 'unknown'; return; }
  for (const c of s.list) { const car = s.cars.get(c.file), kept = heads.get(c.file), file = kept.startsWith('baked') ? car.baked : car.raw; if (!file) { s.state = 'unknown'; continue; } if (await printOf(kept.startsWith('baked'), await file.arrayBuffer()) !== kept) { s.state = 'changed'; return; } }
  if (s.state === 'none') s.state = 'current';
}
export const dateOf = (iso) => new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
/** Two sets that run coupled, from the cabs and the gap between them: "10-car set (cars 1 to 10) and 5-car set (cars 11 to 15)" */
export function halves(list) { const i = list.findIndex((c, k) => k && c.gap >= 0.3); if (i < 0) return ''; const of = (a, b) => `${b - a}-car set (car${b - a > 1 ? `s ${list[a].number} to ${list[b - 1].number}` : ` ${list[a].number}`})`; return `${of(0, i)} and ${of(i, list.length)}`; }
