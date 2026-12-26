// The sounds of the page: those of the doors, and one for the train that the station sign announces.
//
// All the files are equally loud (-30.8 LUFS), so that none needs a level of its own here.
// Each file in sounds/ is fetched when it is first needed. Two door sounds never play at once, nor do two arrival sounds: one that is asked for
// while another is still playing is dropped, or cuts it short if both are among WITH_DOORS. A door sound and an arrival sound may
// overlap. Browsers keep a page silent until the visitor has clicked or pressed a key; a sound that cannot play is left out without a word.

const FOLDER = new URL('sounds/', import.meta.url);
const FULL = 0.6; // of the level of the files, at full volume: a chime and an arrival sound together stay below full scale
const FADE = 0.004; // seconds: the bell stops dead at its end, just softly enough not to click
const CUT = 0.06; // seconds: the fade of a door sound that the next one cuts short, as a sudden stop would click
const QUIET = 0.0115; // the silence at both ends of a file is anything below this share of its loudest point
const LATE = { doors: 1, arrival: 4 }; // seconds: a sound that takes longer than this to load no longer fits what is on show

// Limited expresses whose names in trains.json do not say so
const LIMITED = new Set(['e257-500', 'e257-2000', 'e259', 'jp-261-hokkaido', 'jp-271-haruka', 'jp-273-yakumo', 'jp-281-haruka', 'jp-285-sunrise',
  'jp-385-shinano', 'jp-683-thunderbird', 'jp-8600-shikoku', 'jrs-2600-dmu', 'osa-nankai-50000-rapit', 'tyo-keisei-ae-skyliner', 'tyo-odakyu-70000-gse',
  'tyo-seibu-001-laview', 'tyo-seibu-10000-new-red-arrow', 'tyo-tobu-100-spacia', 'tyo-tobu-500-revaty', 'tyo-tobu-n100-spacia-x']);
const EAST_SHINKANSEN = /^(jp-)?(200|400|e[1-8]|e956|h5)(-|$)/; // JR East and JR Hokkaido
const TOKAIDO_SHINKANSEN = /^jp-(0|100|300|500|700|800|923)-|^(jp-)?n700/; // Tokaido, Sanyo and Kyushu, whichever railway runs the train
const WEST_SHINKANSEN = /^(jp-)?w7(-|$)/; // the other one of JR West
const EAST = /^(209|e\d{3})(-|$)/; // the detailed sets of JR East, by their series

// The lines of JR East in and round Tokyo that the commuter trains with four doors run on, by their ids in liveries.json
const URBAN = new Set(['yamanote', 'keihin-tohoku', 'negishi', 'chuo-rapid', 'chuo-sobu', 'joban-rapid', 'joban-local', 'saikyo', 'keiyo', 'musashino', 'nambu', 'yokohama', 'tsurumi']);

const SH = ['sh-1', 'sh-1-1', 'sh-2', 'sh-2-1', 'sh-3', 'sh-3-1'].map((name) => [name, 10]);
const COMMUTER = [['station-notification', 40], ...SH];
const COMMUTER_URBAN = [['station-notification', 20], ['pirara', 20], ...SH];
const OSAKA = ['osaka-loop-1', 'osaka-loop-2', 'osaka-loop-3', 'osaka-loop-4'].map((name) => [name, 25]);

const TONES = [['4tone-tokai-1', 50], ['4tone-tokai-2', 50]];
const OTHERS = [['station-notification-3', 40]];

/** The groups of trains whose sound is picked at random, for the page to list: [Japanese, English, the trains, the sounds]. A list in place of the trains names railway lines. */
export const PLAYLISTS = [
  ['JR東日本', 'JR East: urban lines', [...URBAN], COMMUTER_URBAN],
  ['JR東日本', 'JR East: other lines', 'Commuter and regional trains on all its other lines', COMMUTER],
  ['新幹線', 'Tokaido, Sanyo and Kyushu Shinkansen', 'All of their trains, whichever railway runs them', TONES],
  ['JR西日本', 'JR West', 'Commuter and regional trains, and the W7 Shinkansen', OSAKA],
  ['その他', 'All other trains', 'The other JR companies, private railways, subways, trams and freight, but no limited expresses', OTHERS],
];

/** What a sound is called on the page. */
export const titleOf = (name) => (name.startsWith('sh-') ? name.toUpperCase() : name.replaceAll('-', ' ').replace(/\b[a-z]/g, (c) => c.toUpperCase()));

/** The sounds that a train can arrive with, each with its chance out of 100; what is left over is silence. The first group that fits counts.
 * draw() has the last two arrivals in mind as well. */
export function arrivalsOf({ id, name, search = '', lines = [] }, livery = null) {
  const names = `${name} ${search}`, on = livery?.lines?.length ? livery.lines : lines ?? [];
  if (LIMITED.has(id) || /limited express/i.test(names)) return [['tr1', 100]];
  if (EAST_SHINKANSEN.test(id)) return [['bell-a', 100]];
  if (TOKAIDO_SHINKANSEN.test(id)) return TONES;
  if (/^JRE /.test(name) || EAST.test(id)) return URBAN.has(on[0]) || /\burban\b/i.test(names) ? COMMUTER_URBAN : COMMUTER; // the first line is the main one
  if (/^(JRW|JR West) /.test(name) || WEST_SHINKANSEN.test(id)) return OSAKA;
  return OTHERS;
}

/** The sounds of a train's doors: as they open, and as they close. */
export function doorsOf({ id, name, search = '' }) {
  const names = `${name} ${search}`;
  if (LIMITED.has(id) || /limited express|shinkansen/i.test(names) || [EAST_SHINKANSEN, TOKAIDO_SHINKANSEN, WEST_SHINKANSEN].some((s) => s.test(id))) return ['ltd-door-open', 'ltd-door-close'];
  return /^JRE /.test(name) || EAST.test(id) ? ['door-open', 'door-close'] : ['door-chime', 'door-chime'];
}

const WITH_DOORS = new Set(['ltd-door-open', 'ltd-door-close']); // start together with the doors and ring on after them, unless the next one cuts them short; the other door sounds end with them
const LONGEST = { 'bell-a': 3.5 }; // seconds: a bell that would ring on

let context = null;
let out = null; // every sound goes through this gain
let level = 0; // the volume, from 0 to 1
const files = new Map(); // name: promise of the sound
const ready = new Map(); // name: the sound, once it is here
const playing = new Map(); // 'doors' or 'arrival': what plays, and when it starts

/** Starts the sound of the browser, or wakes it up again. Safari allows that only during a click or key press. */
function wake() {
  try {
    if (!context) {
      context = new AudioContext();
      out = new GainNode(context, { gain: FULL * level });
      out.connect(context.destination);
    }
    if (context.state !== 'running') context.resume().catch(() => {});
  } catch { /* a browser without sound */ }
}

/** Sets the volume, from 0 to 1, also of what is playing: in a moment, as a jump would crackle. */
export function setVolume(to) {
  level = to;
  out?.gain.setTargetAtTime(FULL * level, context.currentTime, 0.015);
}

/** Has every click and key press wake the sound, before anything else hears of them. */
export function listen() {
  for (const type of ['click', 'touchend', 'keydown']) addEventListener(type, wake, { capture: true, passive: true });
}

/** A file from sounds/, with the places where it starts and ends to be heard. */
function load(name) {
  if (!files.has(name)) {
    files.set(name, (async () => {
      const answer = await fetch(new URL(`${name}.mp3`, FOLDER));
      if (!answer.ok) throw new Error(answer.status);
      const buffer = await context.decodeAudioData(await answer.arrayBuffer()), wave = buffer.getChannelData(0);
      let from = 0, to = wave.length, quiet = 0;
      for (const v of wave) if (Math.abs(v) > quiet) quiet = Math.abs(v);
      quiet *= QUIET;
      while (from < to && Math.abs(wave[from]) < quiet) from++;
      while (to > from && Math.abs(wave[to - 1]) < quiet) to--;
      const sound = { buffer, from: from / buffer.sampleRate, length: Math.min((to - from) / buffer.sampleRate, LONGEST[name] ?? Infinity), cut: name in LONGEST };
      ready.set(name, sound);
      return sound;
    })());
    files.get(name).catch(() => files.delete(name)); // another try the next time
  }
  return files.get(name);
}

/** Plays a sound from where it can be heard, at once or after some seconds. */
function begin(kind, name, { buffer, from, length, cut }, after = 0, ended = null) {
  const source = new AudioBufferSourceNode(context, { buffer }), fade = new GainNode(context), starts = context.currentTime + after;
  source.connect(fade).connect(out);
  source.onended = () => {
    if (playing.get(kind)?.source !== source) return; // stopped before
    playing.delete(kind);
    ended?.();
  };
  playing.set(kind, { name, source, starts, fade });
  if (cut) fade.gain.setValueAtTime(1, starts + length - FADE).linearRampToValueAtTime(0, starts + length);
  source.start(starts, from, length);
}

async function play(kind, name, ended = null) {
  if (playing.has(kind)) return;
  const mine = { name };
  playing.set(kind, mine); // from now on, not only once the file is here
  try {
    const asked = performance.now();
    wake();
    const sound = await load(name);
    while (context.state !== 'running' && performance.now() - asked < 500) await new Promise((r) => setTimeout(r, 20));
    if (context.state !== 'running' || performance.now() - asked > 1000 * LATE[kind]) throw new Error('too late');
    if (playing.get(kind) === mine) begin(kind, name, sound, 0, ended);
  } catch {
    if (playing.get(kind) !== mine) return;
    playing.delete(kind);
    ended?.();
  }
}

/** Plays one sound from the list on the page, in place of whatever arrival sound is on. It does not count as an arrival. `ended` hears when it is over, unless stop() was first. */
export function sample(name, ended) {
  stop();
  play('arrival', name, ended);
}

/** Fades out what plays, or what is still on its way, and makes room for the next sound at once. */
function cutShort(kind) {
  const { source, fade } = playing.get(kind);
  playing.delete(kind);
  if (!source) return;
  const now = context.currentTime;
  fade.gain.setValueAtTime(1, now).linearRampToValueAtTime(0, now + CUT);
  source.stop(now + CUT);
}

/** Stops the arrival sound that plays, or that is still on its way. */
export function stop() {
  const { source } = playing.get('arrival') ?? {};
  playing.delete('arrival');
  source?.stop();
}

let heard = []; // the last two arrivals, whichever trains they were of: the names of their sounds, or null for silence

/** What is left of a list after the last two arrivals, and the sum of its chances. */
function remaining(chances, last) {
  if (chances.length < 2) return [chances, 100];
  let from = chances.filter(([name]) => !last.includes(name));
  if (!from.length) from = chances.filter(([name]) => name !== last[0]);
  return [from, from.reduce((sum, [, chance]) => sum + chance, 0)];
}

/** How often each sound of a list comes up in the long run, in per cent, when only trains with that list arrive: [[name, share]]. Silence is null. */
export function shares(chances) {
  let now = new Map([['|', [[null, null], 1]]]), sum = new Map();
  for (let turn = 0; turn < 90; turn++) { // it settles long before
    const next = new Map();
    sum = new Map();
    for (const [last, share] of now.values()) {
      const [from, all] = remaining(chances, last), rest = all - from.reduce((s, [, chance]) => s + chance, 0);
      for (const [name, chance] of rest > 0 ? [...from, [null, rest]] : from) {
        const part = (share * chance) / all, key = `${name}|${last[0]}`;
        sum.set(name, (sum.get(name) ?? 0) + 100 * part);
        if (next.has(key)) next.get(key)[1] += part; else next.set(key, [[name, last[0]], part]);
      }
    }
    now = next;
  }
  return [...chances.map(([name]) => name), null].filter((name) => sum.has(name)).map((name) => [name, sum.get(name)]);
}

/**
 * One of the sounds of a list like those above, by their chances, but none that one of the last two arrivals had. Where that leaves none, as with
 * only two to choose from, it is the one that is longer ago. A sound that is alone in its list has its chance every time.
 */
function draw(chances) {
  const [from, all] = remaining(chances, heard);
  let left = all * Math.random(), name = null;
  for (const [one, chance] of from) if ((left -= chance) < 0) { name = one; break; }
  heard = [name, heard[0] ?? null];
  return name;
}

/** One of the sounds of a list by their chances, never silence, and if possible none of the last two. */
function oneOf(chances) {
  const [from] = remaining(chances, heard);
  let left = from.reduce((sum, [, chance]) => sum + chance, 0) * Math.random();
  return (from.find(([, chance]) => (left -= chance) < 0) ?? from[0])[0];
}

let latest = null; // the sound of the train on show, for again()
let met = ''; // which train and livery that is

/** Another train or livery is on show: it gets a sound of its own for again(), also when it is here too soon to come in with one. */
export function meet(train, livery) {
  const key = `${train.id} ${livery?.id}`;
  if (key === met) return;
  met = key;
  latest = oneOf(arrivalsOf(train, livery));
}

/** The sound of a train that comes in, after meet(). */
export function arrive(train, livery) {
  if (playing.has('arrival')) return; // left out, and not counted among the last two
  const name = draw(arrivalsOf(train, livery));
  if (!name) return;
  play('arrival', name);
  latest = name;
}

/** Plays the sound of the train on show, from its start: the very one that it came in with, if it had one. It does not count as an arrival. */
export function again() {
  if (latest) sample(latest);
}

/** Fetches the door sounds of a train, so that they are here when its doors move. */
export function prepare(train) {
  if (context) for (const name of doorsOf(train)) load(name).catch(() => {});
}

/**
 * The sound of doors that open or close, which ends as they come to rest, or starts with them, see WITH_DOORS. `takes` is how many seconds
 * they are on the move.
 * Returns how many seconds they have to wait before they set off: a sound shorter than that starts after them instead.
 */
export function doors(train, open, takes) {
  const name = doorsOf(train)[open ? 0 : 1], sound = ready.get(name), before = playing.get('doors');
  if (before?.source && context.currentTime < before.starts) { // called back before it was heard
    before.source.stop();
    playing.delete('doors');
  }
  if (WITH_DOORS.has(name) && WITH_DOORS.has(playing.get('doors')?.name)) cutShort('doors');
  if (!sound || context.state !== 'running') { play('doors', name); return 0; }
  if (playing.has('doors')) return 0;
  if (WITH_DOORS.has(name)) { begin('doors', name, sound); return 0; }
  const ahead = sound.length + (context.outputLatency || context.baseLatency || 0) - takes;
  begin('doors', name, sound, Math.max(0, -ahead));
  return Math.max(0, ahead);
}
