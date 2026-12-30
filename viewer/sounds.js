// The sounds of the page: those of the doors, one for the train that the station sign announces, and those of trains that couple up or part.
//
// The arrival and door sounds are equally loud (-30.8 LUFS), but short chimes sound softer than that beside a melody, see LOUDER. For the brakes,
// the horns and the couplers it is the loudest point that counts: it lies at 80% of where it usually is in the others (-20.4 dBFS). e217a is as it came.
// Each file in sounds/ is fetched when it is first needed. Two door sounds never play at once, nor do two arrival sounds: one that is asked for
// while another is still playing is dropped, or cuts it short if both are among WITH_DOORS. A door sound and an arrival sound may
// overlap. Browsers keep a page silent until the visitor has clicked or pressed a key; a sound that cannot play is left out without a word.

const FOLDER = new URL('sounds/', import.meta.url);
const FULL = 0.6; // of the level of the files, at full volume: a chime and an arrival sound together stay below full scale
const FADE = 0.004; // seconds: the bell stops dead at its end, just softly enough not to click
const CUT = 0.06; // seconds: the fade of a door sound that the next one cuts short, as a sudden stop would click
const QUIET = 0.0115; // the silence at both ends of a file is anything below this share of its loudest point
const LATE = { doors: 1, arrival: 4, horn: 2 }; // seconds: a sound that takes longer than this to load no longer fits what is on show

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

const TONES = ['4tone-tokai-1', '4tone-tokai-2', 'nozomi-1', 'nozomi-2', 'nozomi-3', 'nozomi-4', 'nozomi-5'].map((name) => [name, 100 / 7]);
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
 * draw() has the last two picks in mind as well. */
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
  if (express({ id, name, search }) || shinkansen({ id, name, search })) return ['ltd-door-open', 'ltd-door-close'];
  if (/^JRE /.test(name) || EAST.test(id)) return ['door-open', 'door-close'];
  return west({ name, search }) ? ['223-door-open', '223-door-close'] : ['door-chime', 'door-chime'];
}

// The horns: of the train that moves as two couple up or part, and of the one on show at a press of a key. The first line that fits counts
const express = ({ id, name, search = '' }) => LIMITED.has(id) || /limited express/i.test(`${name} ${search}`);
const shinkansen = ({ id, name, search = '' }) => /shinkansen/i.test(`${name} ${search}`) || [EAST_SHINKANSEN, TOKAIDO_SHINKANSEN, WEST_SHINKANSEN].some((s) => s.test(id));
const west = ({ name, search = '' }) => /\b(JRW|JR West) /.test(`${name} ${search}`); // JR West, most of whose trains run round Osaka, Kobe and Kyoto
const freight = ({ name }) => /^JRF /.test(name);
const national = ({ id, name, search = '' }) => /\bJNR /.test(`${name} ${search}`) || ['jrk-103-1500-emu', 'tyo-205-tsurumi'].includes(id); // from the days of the JNR. Those two have the name of today's railway
const classic = (train) => (express(train) && (west(train) || national(train))) || /\bJNR .*\bExpress\b/.test(train.name) || train.id === 'jp-285-sunrise'; // expresses in the manner of the JNR
const north = ({ id, name }) => /^JRH /.test(name) || /^spk-73[15]-emu$/.test(id) || ['jre-701-emu', 'jre-kiha110-dmu', 'jre-gv-e400-demu'].includes(id); // JR Hokkaido, and trains of JR East for snow or without wires: a whistle stands snow better than a horn
const HORNS = [
  ['horn-shinkansen', ({ train }) => shinkansen(train)],
  ['horn-e257', ({ train, east }) => east && express(train)], // limited expresses of JR East
  ['horn-e231', ({ train }) => train.id === 'jnr-381'], // it keeps its own
  ['horn-681', ({ train }) => classic(train)],
  ['whistle-high', ({ train }) => freight(train) || national(train)],
  ['whistle-low', ({ train }) => north(train)],
  ['den-e231', ({ east }) => east], // the other trains of JR East
  ['horn-223', ({ train }) => west(train)],
  ['horn-e231', () => true],
];
export const LEAVING = 'e217a'; // for every train
export const RELEASE = 'brake-release'; // its brakes let go after its horn, for every train too
const HISS = 4.61, HEARD = 0.04, OVERLAP = 0.5; // seconds: how long they hiss, from where in the file that is to be heard, and how long before the end of it the train sets off
/** How long after the horn of a train that leaves its brakes start to let go: 0.5 to 1 second after the last that is heard of it, never the same. And how long after that it sets off. */
export const release = () => ({ after: 0.5 + 0.5 * Math.random() - HEARD, go: HISS - OVERLAP });
/** How many seconds pass from the last of doors that had to shut for that, their sound included, until the horn: 2 to 2.5, never the same. */
export const calm = () => 2 + 0.5 * Math.random();
// The brakes of every train that comes in to couple up: a low squeal from the moment it is there, and a high one over the last metres. Both files are loops, with a
// little more than one round in them, so that the padding of an .mp3 makes no gap
const SQUEALS = [{ name: 'brake-1', round: 2.4148 }, { name: 'brake-2', round: 1.58 }];
const SQUEAL = 0.8; // how loud both are, of what is in their files
const RISES = 3, TURNS = 4, CROSSES = 2.8, STOPS = 0.85; // seconds: the low one fades in; that long before the stop it starts to give way to the high one, and takes so long for it; the high one fades out up to the stop
export const BRAKES = SQUEALS.map(({ name }) => name);

/** The brakes of a train that stops after so many seconds, for cue(). As one squeal gives way to the other, they add up to an even loudness. Both are a little louder or softer each time. */
export function brakes(stop) {
  const share = (t, from, takes) => Math.min(1, Math.max(0, (t - from) / takes)), cross = Math.max(0, stop - TURNS), [low, high] = SQUEALS, loud = SQUEAL * vary();
  return [
    [low.name, 0, (t) => loud * share(t, 0, RISES) * Math.cos((share(t, cross, CROSSES) * Math.PI) / 2), low.round, cross + CROSSES],
    [high.name, cross, (t) => loud * Math.sin((share(t, 0, CROSSES) * Math.PI) / 2) * (1 - share(t, stop - cross - STOPS, STOPS)), high.round, stop - cross],
  ];
}
const WHOLE = 0.5; // how often the couplers have a sound in one piece, and not one of two halves
// Each with the seconds to its knock: the poles that go into the holes, and the lock that snaps in. `long`: where the second half joins on
const COUPLERS = [{ name: 'couple-full-1', pole: 0.24, lock: 0.603 }, { name: 'couple-full-3', pole: 0.125, lock: 0.682 },
  { name: 'couple-yoko-1', pole: 0.024, lock: 0.69 }, { name: 'couple-yoko-2', pole: 0.017, lock: 0.763 }, { name: 'couple-yoko-3', pole: 0.189, lock: 1.203 }]; // these have more knocks: the first and the last one count
const POLES = [{ name: 'pole-insert-1', pole: 0.1, long: 0.485 }, { name: 'pole-insert-2', pole: 0.12, long: 0.392 }, { name: 'pole-insert-3', pole: 0.007, long: 0.417 }];
const LOCKS = [{ name: 'latch-1', lock: 0.059 }, { name: 'latch-2', lock: 0.291 }, { name: 'couple-full-2', lock: 0.446 }]; // the last one whole: its first knock goes with the poles

// The gangway between two trains, each with the seconds in which it is on the move: the doors in front of it as they open and shut, and the bellows as they come out and go in
const OPENS = [{ name: 'gangway-door-open-1', from: 0, to: 2.1 }, { name: 'gangway-door-open-2', from: 0, to: 2 }, { name: 'gangway-door-open-3', from: 0, to: 2.05 }];
const SHUTS = [{ name: 'gangway-door-close-1', from: 0.1, to: 1.06 }, { name: 'gangway-door-close-2', from: 0, to: 3 }]; // the first one squeaks as the door sets off, and thuds as it shuts
const BELLOWS = [{ name: 'gangway-out', from: 0.08, to: 1.335 }, { name: 'gangway-in', from: 0.17, to: 1.24 }]; // out, and back in: each sets off at the first peak, and is there at the second
let last = null; // the sound that doors opened with last

/** Draws the sounds of the gangway doors of two trains, the one that stays first. They never open with the same one twice running, and shut with any. */
export function gangwayDoors(open) {
  return [0, 1].map(() => (open ? (last = any(OPENS.filter((s) => s !== last))) : any(SHUTS)));
}
export const bellows = (open) => BELLOWS[open ? 0 : 1];

/** The horn of a train. */
export function hornOf(train) {
  const names = `${train.name} ${train.search ?? ''}`;
  return HORNS.find(([, fits]) => fits({ train, names, east: /\bJRE /.test(names) || EAST.test(train.id) }))[0];
}

/** How much louder than its file the horn of a train is: a fifth, but for Shinkansen and expresses. */
export const hornLevel = (train) => (shinkansen(train) || express(train) || classic(train) ? 1 : 1.2);

/** A sound that comes again and again is up to 5% louder or softer each time. */
export const vary = () => 0.95 + 0.1 * Math.random();
const any = (list) => list[Math.floor(Math.random() * list.length)];

/** Draws the sound of couplers that meet: [[name, seconds from its start]], and where its two knocks are. Any of them can come twice in a row. */
export function contact() {
  if (Math.random() < WHOLE) { const { name, pole, lock } = any(COUPLERS); return { clips: [[name, 0]], pole, lock }; }
  const first = any(POLES), second = any(LOCKS);
  return { clips: [[first.name, 0], [second.name, first.long]], pole: first.pole, lock: first.long + second.lock };
}

// These start with the doors and ring on after them, unless the next one cuts them short; the other door sounds end with them. Where one has the knock of the leaves in it, that is
// where the doors come to rest: its seconds from the start of the sound. So a sound whose knock comes sooner than that waits for a moment
const WITH_DOORS = new Map([['ltd-door-open', null], ['ltd-door-close', null], ['223-door-open', 1.91], ['223-door-close', 2.27]]);
const LOUDER = { 'door-chime': 1.4, 'door-open': 1.4, 'door-close': 1.4, '223-door-open': 1.4, '223-door-close': 1.4 }; // 3 dB up, for the doors of commuter trains
const LONGEST = { 'bell-a': 3.5 }; // seconds: a bell that would ring on

let context = null;
let out = null; // every sound goes through this gain
let level = 0; // the volume, from 0 to 1
const files = new Map(); // name: promise of the sound
const ready = new Map(); // name: the sound, once it is here
const playing = new Map(); // 'doors', 'arrival' or 'horn': what plays, and when it starts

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
function begin(kind, name, { buffer, from, length, cut }, after = 0, ended = null, full = LOUDER[name] ?? 1) {
  const source = new AudioBufferSourceNode(context, { buffer }), fade = new GainNode(context, { gain: full }), starts = context.currentTime + after;
  source.connect(fade).connect(out);
  source.onended = () => {
    if (playing.get(kind)?.source !== source) return; // stopped before
    playing.delete(kind);
    ended?.();
  };
  playing.set(kind, { name, source, starts, length, fade, full });
  if (cut) fade.gain.setValueAtTime(full, starts + length - FADE).linearRampToValueAtTime(0, starts + length);
  source.start(starts, from, length);
}

async function play(kind, name, ended = null, level) {
  if (playing.has(kind)) return;
  const mine = { name };
  playing.set(kind, mine); // from now on, not only once the file is here
  try {
    const asked = performance.now();
    wake();
    const sound = await load(name);
    while (context.state !== 'running' && performance.now() - asked < 500) await new Promise((r) => setTimeout(r, 20));
    if (context.state !== 'running' || performance.now() - asked > 1000 * LATE[kind]) throw new Error('too late');
    if (playing.get(kind) === mine) begin(kind, name, sound, 0, ended, level);
  } catch {
    if (playing.get(kind) !== mine) return;
    playing.delete(kind);
    ended?.();
  }
}

/** Plays one sound from the list on the page, in place of whatever arrival sound is on. It does not count as a pick. `ended` hears when it is over, unless stop() was first. */
export function sample(name, ended) {
  stop();
  play('arrival', name, ended);
}

/** Fades out what plays, or what is still on its way, and makes room for the next sound at once. */
function cutShort(kind) {
  const { source, fade, full } = playing.get(kind);
  playing.delete(kind);
  if (!source) return;
  const now = context.currentTime;
  fade.gain.setValueAtTime(full, now).linearRampToValueAtTime(0, now + CUT);
  source.stop(now + CUT);
}

/** Stops the arrival sound that plays, or that is still on its way. */
export function stop() {
  const { source } = playing.get('arrival') ?? {};
  playing.delete('arrival');
  source?.stop();
}

let heard = []; // the last two picks that were played, whichever trains they were of: the names of their sounds, or null for silence

/**
 * What is left of a list after the last two picks, and the sum of its chances with that of silence. A sound that is all a train ever has stays,
 * and of two that take turns the one that is longer ago.
 */
function remaining(chances, last) {
  const silence = 100 - chances.reduce((sum, [, chance]) => sum + chance, 0);
  let from = chances.filter(([name]) => !last.includes(name));
  if (!from.length && !silence) from = chances.length > 1 ? chances.filter(([name]) => name !== last[0]) : chances;
  return [from, from.reduce((sum, [, chance]) => sum + chance, silence)];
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

/** One of the sounds of a list like those above, by their chances, but none of the last two picks, whichever trains they were of. Null is silence. */
function draw(chances) {
  const [from, all] = remaining(chances, heard);
  let left = all * Math.random();
  for (const [name, chance] of from) if ((left -= chance) < 0) return name;
  return null;
}

let met = ''; // which train and livery is on show
let list = []; // the sounds that it can have
let pick = null; // the one that it has
let counted = false; // whether that pick is among the last two: only once it was played, so that one nobody heard is no hindrance

function count() {
  if (!counted) heard = [pick, heard[0] ?? null];
  counted = true;
}

function choose() {
  pick = draw(list);
  counted = false;
}

/** Another train or livery is on show: it gets a sound of its own, for arrive() and again() alike. */
export function meet(train, livery) {
  const key = `${train.id} ${livery?.id}`;
  if (key === met) return;
  met = key;
  list = arrivalsOf(train, livery);
  choose();
}

/** The sound of a train that comes in, after meet(). */
export function arrive() {
  if (playing.has('arrival')) return; // left out, and not counted
  if (counted) choose(); // the same train once more
  count();
  if (pick) play('arrival', pick);
}

/** Makes sure that the train has a sound: one that would be silent gets one from its list. */
function certain() {
  if (!pick) {
    const [from] = remaining(list.map(([name, chance]) => [name, (100 * chance) / list.reduce((sum, [, c]) => sum + c, 0)]), heard); // no silence
    let left = from.reduce((sum, [, chance]) => sum + chance, 0) * Math.random();
    pick = (from.find(([, chance]) => (left -= chance) < 0) ?? from[0])[0];
    counted = false;
  }
}

/** Plays the sound of the train on show, from its start: the very one that it came in with. If it came in silently, it gets one now. */
export function again() {
  certain();
  count();
  sample(pick);
}

let taken = false; // whether an arrival sound was on as the visitor had the trains couple up

/** Another train is about to couple up with the one on show: picks its sound, never silence, and fetches it. join() plays it as the train sets off. */
export function expect(train, livery) {
  taken = playing.has('arrival');
  list = arrivalsOf(train, livery);
  choose();
  certain();
  if (context) load(pick).catch(() => {});
}

/** The sound of the train that couples up, after expect(). It is left out if another was still on: that one plays to its end. again() has it all the same. */
export function join() {
  if (taken || playing.has('arrival')) return;
  count();
  play('arrival', pick);
}

/** Sounds the horn of a train. One that still sounds makes way, so that it starts afresh. */
export function horn(train) {
  if (playing.has('horn')) cutShort('horn');
  play('horn', hornOf(train), null, hornLevel(train));
}

/** Fetches the door sounds of a train, so that they are here when its doors move. gangway: whether it has one that opens with them. */
export function prepare(train, gangway = false) {
  if (context) for (const name of [...doorsOf(train), ...(gangway ? [...OPENS, ...SHUTS, ...BELLOWS].map((s) => s.name) : [])]) load(name).catch(() => {});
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
  const late = context.outputLatency || context.baseLatency || 0;
  if (WITH_DOORS.has(name)) { begin('doors', name, sound, Math.max(0, takes - (WITH_DOORS.get(name) ?? takes) - late)); return 0; }
  const ahead = sound.length + late - takes;
  begin('doors', name, sound, Math.max(0, -ahead));
  return Math.max(0, ahead);
}

/** How many seconds the sound of the doors goes on to be heard, or 0 when there is none. */
export function doorsRing() {
  const { source, starts, length } = playing.get('doors') ?? {};
  return source ? Math.max(0, starts + length + (context.outputLatency || context.baseLatency || 0) - context.currentTime) : 0;
}

// ---------------------------------------------------------------- trains that couple up or part

let scene = null; // what plays with the movement: {gain, sources}

/** Fetches sounds that are about to be needed. Waits for them, but no longer than `most` seconds. */
export function fetched(names, most = 0) {
  if (!context) return null;
  const all = Promise.all(names.map((name) => load(name).catch(() => {})));
  return Promise.race([all, new Promise((r) => setTimeout(r, 1000 * most))]);
}

/** How many seconds a sound is heard for. */
export const lasts = (name) => { const s = ready.get(name); return s ? s.from + s.length : 1.5; };

/**
 * Plays sounds at their times: [[name, seconds from now, how loud]], 1 if left out. One that is still on its way joins in late, so that all keep to the movement.
 * A loop has how loud it is as a function of the seconds since its start, and then the seconds of a round and of the whole.
 */
export function cue(list) {
  hush();
  if (!context) return;
  const gain = new GainNode(context), sources = new Set(), mine = (scene = { gain, sources }), asked = performance.now();
  const awake = Promise.resolve(context.state === 'running' || context.resume()).then(() => context.currentTime - (performance.now() - asked) / 1000 - (context.outputLatency || context.baseLatency || 0)); // when it all starts, in its time
  gain.connect(out);
  for (const [name, at, level = 1, round, takes] of list) {
    Promise.all([load(name), awake]).then(([{ buffer }, start]) => {
      const late = Math.max(0, context.currentTime - start - at);
      if (scene !== mine || late >= (takes ?? buffer.duration) - 0.05) return;
      const source = new AudioBufferSourceNode(context, { buffer }), loud = new GainNode(context, { gain: round ? 0 : level }), from = Math.max(context.currentTime, start + at);
      source.connect(loud).connect(gain);
      if (round) {
        const lead = (buffer.duration - round) / 2, left = takes - late, steps = Math.ceil(50 * left);
        Object.assign(source, { loop: true, loopStart: lead, loopEnd: lead + round });
        loud.gain.setValueCurveAtTime(Float32Array.from({ length: steps + 1 }, (_, k) => level(late + (k / steps) * left)), from, left);
        source.start(from, lead + (late % round));
        source.stop(from + left);
      } else source.start(from, late);
      sources.add(source);
    }).catch(() => {});
  }
}

/** Fades those sounds out, and drops the ones still to come. */
export function hush() {
  if (!scene) return;
  const { gain, sources } = scene, now = context.currentTime;
  scene = null;
  gain.gain.setValueAtTime(1, now).linearRampToValueAtTime(0, now + CUT);
  for (const source of sources) source.stop(now + CUT);
}
