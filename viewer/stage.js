// The 3D part of the viewer: the train, its track, the light and the camera. The page around it is app.js.
import {
  Box3, BoxGeometry, BufferAttribute, BufferGeometry, Color, DataTexture, DirectionalLight, EdgesGeometry, FrontSide, Group,
  HemisphereLight, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NoToneMapping,
  PCFShadowMap, PerspectiveCamera, PlaneGeometry, PMREMGenerator, RepeatWrapping, Scene, ShaderMaterial, ShadowMaterial, SphereGeometry,
  AddEquation, ConstantAlphaFactor, CustomBlending, FramebufferTexture, OneMinusConstantAlphaFactor, OrthographicCamera, Quaternion, Spherical, SRGBColorSpace, Vector3, WebGLRenderer, BackSide, DoubleSide, ShaderChunk,
} from 'three';
import { Controls } from './controls.js';
import { daylight } from './daylight.js';
import { RAIL_FOOT, RAIL_HEAD, bed, bedding, box, bufferStops, lengths, lengthsOn } from './ends.js';
import { GLTFLoader } from './lib/three/loaders/GLTFLoader.js';

// A long train gets few shadow points per metre along its length, and a surface that slopes away from the lamp within the points that
// are read would shade itself in stripes. So each surface looks its shadow up a little in front of itself, by as much as it slopes over
// those points: several centimetres at the ends of a long train, next to nothing on its sides and roof. A lamp's normalBias says how much
// of that it gets.
ShaderChunk.shadowmap_pars_vertex += `
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  float standOff( mat4 toMap, vec3 normal, vec2 points, float softness, float share ) {
    mat4 rows = transpose( toMap ); // 1 / length( row ) is the width or height of the shadow picture in metres
    vec3 slope = ( toMap * vec4( normal, 0.0 ) ).xyz;
    float most = ( softness + 1.0 ) * dot( abs( slope.xy ), 1.0 / ( points * vec2( dot( rows[ 0 ].xyz, rows[ 0 ].xyz ), dot( rows[ 1 ].xyz, rows[ 1 ].xyz ) ) ) );
    return ( slope.z > 0.0 ? -1.0 : 1.0 ) * ( 0.015 + share * most ); // towards the lamp, also where it lights the back of a thin plate
  }
#endif`;
ShaderChunk.shadowmap_vertex = ShaderChunk.shadowmap_vertex.replace('shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias',
  `shadowWorldNormal * standOff( directionalShadowMatrix[ i ], shadowWorldNormal, directionalLightShadows[ i ].shadowMapSize,
    directionalLightShadows[ i ].shadowRadius, directionalLightShadows[ i ].shadowNormalBias )`);

const SUN = new Vector3(-0.38, 0.59, 0.71); // where it stands
const FIELD_OF_VIEW = 28; // degrees, up and down: a long lens, as in a catalogue photo
// The light in each mode. In the dark the train stays well lit, and the page's backdrop is a middle grey, so that shadows still show on it.
const LIGHT = {
  light: { sun: 2.9, overhead: 0.6, sky: 0.42, glow: 0.15, shadow: 0x1d2a33, depth: 0.42 },
  dark: { sun: 2.6, overhead: 0.5, sky: 0.4, glow: 0.14, shadow: 0x05080a, depth: 0.62 },
};
// The wireframe view: one matt colour for the whole train and one for the lines of its mesh.
const WIRE = {
  light: { body: 0xc6cbcf, lines: 0x10151a },
  dark: { body: 0x5a6268, lines: 0xffffff },
};
const CLOSE_BY = 0.25, TOUCHING = 0.002; // metres: what is nearer than the first is drawn by itself, and nothing is nearer than the second, see #shoot()
const OVER = 1; // seconds from one light to another, see setHour()
const INSIDE = /^(ceiling|lining|floor|carpet|curtain|inner|lcd|cabint|cablin|g?seat[a-z]*)$/, DISPLAY = /^(display_.*|disp|dest)$/; // what shines at night, by the names of the materials in the files
const WARM = new Color(1, 0.9, 0.72); // the light of the lamps
const WIDEST = 52; // degrees, up and down: the widest lens for a line-up, in tall pictures
const LOWEST = -0.2; // metres: no lower than this does a press on the view cube put the camera, which is clear of the baseboard of a track on the ground
const LOW = 0.6; // the opening view: how much of the height left over goes under the train
// Every view is set up for one made-up train, never for the one on show, so that only the train changes as another is picked. It stands on the middle of the two rails, where the
// front of every train is, and is as long, wide and tall as the largest of them. In metres:
const SIZE = { long: 104, tall: 60, car: 27, wide: 1.7, high: 4.5, wires: 5.05 }; // how much of its length fills a picture, and one that is taller than it is wide; its longest car; half its width; its roof, and its pantographs, which stand behind the first car
const OPENING = 2, CLOSING = 2.5; // seconds, as in the cars' own clips
const TURN = 6; // how quickly doors that are called back slow down and turn, each second

/**
 * How the parts of a car move: from its doors_open_both clip and every other clip that ends in _open. All take as long as the doors, so that everything opens and shuts together.
 * The clips of the gangway at the end of a train, gangway_doors_out and gangway_out, go at the pace of their sounds: with the coupling where two trains meet, see between(),
 * and with the doors at an end that is free, see reach().
 */
function moves(clips) {
  return clips.filter((c) => /^doors_open_both$|^gangway(_doors)?_out$|_open$/.test(c.name)).flatMap((c) => c.tracks.filter((t) => /\.(position|quaternion|scale)$/.test(t.name)).map((t) => ({
    name: t.name.slice(0, t.name.lastIndexOf('.')), what: t.name.slice(t.name.lastIndexOf('.') + 1), nose: c.name === 'nose_open', gangway: c.name === 'gangway_out', door: c.name === 'gangway_doors_out', times: Array.from(t.times, (s) => (s * OPENING) / c.duration), values: t.values,
  })));
}
const AT = new Vector3(), FACING = new Quaternion();

// Two trains that couple up. The one that waits opens its nose, the other one comes in, brakes to a full stop a short way off, sounds its horn and
// closes up. The poles of the couplers go into the holes at the first knock of the sound, and the faces meet as the lock snaps in at the last one,
// so the pace of the last centimetres depends on which sound was drawn. Then both couplers are pushed back on their dampers, the further the faster the train came in, and ease out again.
// Where the trains have a gangway between them, its doors open once the couplers are at rest, first those of the train that waits, and the bellows of one of the trains come out to the other.
// Every part moves as long as its sound says. In the end the view goes back to where it was.
// Apart: the bellows go in and the doors shut, with the view on them, then the horn sounds, the brakes let go a moment after it, and as their hiss ends the one that leaves draws away for as long as its sound lasts. It fades out on the way, and its track with it.
const RUN = 46, STOP = 2.4; // metres: how far off the train comes into sight and stops
const POLE = 0.19, ROUND = 0.15; // metres: how far the poles of the couplers stand out, the square ones and the round ones of the Shinkansen
const SLOWS = 7.5, CLOSES = 4.2, SHOWS = 1.6; // seconds: until it stops, from there to the poles, and for the track to come up
const OPENED = 0.8, SETTLED = 0.5; // the doors of a gangway: the share of their clip after which they are open, and the seconds in which they come to rest
const AFTER = 1, IN = 0.1; // seconds: how much later the doors of the second train move, and how long after the bellows are in the first ones shut
const LOOKS = 2, NEARS = 2.4, STAYS = 1, GOES = 1.2, BACK = 1; // seconds: from the start of the horn until the view goes to the couplers, for how long it is on its way, how long it stays there once a gangway has folded in, how long it takes to where two trains are about to part, and how long after the last movement it goes back once two trains are coupled
const CLOSE = 11.6, WIDTH = 3.4, JOINT = 0.38; // the view of the couplers: metres from the track, the least that it shows along it, and how far across the picture the joint stands
const GIVES = 0.3, PUSH = 0.15, EASE = 2, STILL = 0.004; // the dampers: how many metres they give for each metre a second that the train comes in at, the most they can give, how briskly they ease out, and how near to rest they count as still: less than a dot of the picture from the couplers' view
const LEAVES = 16, FADES = 9; // seconds of the sound of the one that leaves, and where the fading starts
const GHOST = 0.25, FADE = 0.55; // a line-up with one train picked: how much is left of the others, and how many seconds they take to fade, as long as the view takes to get there
const away = (t) => (t ** 2 + t ** 3 / 24) / 3.6; // metres: how far it gets in t seconds. It sets off at 2 km/h a second, like the E217 of the sound, pulls harder and harder, and does 64 km/h at the end
const AWAY = away(LEAVES);

const easing = (x) => (1 + x) * Math.exp(-x); // how much of a push is left, from 1 to 0
/** The dampers of a train that runs in at `pace` metres a second: a gentle one hardly presses them in, a brisk one does so deeply. push: how far they give. full: after how many seconds. lasts: until they are still again. */
function dampers(pace) {
  const push = Math.min(PUSH, GIVES * pace), full = (1.5 * push) / pace;
  let x = 0;
  while (push * easing(x) > STILL) x += 0.01;
  return { push, full, lasts: full + x / EASE };
}

/**
 * When everything happens, in seconds from the start. horn: how long it sounds. air: how long after the horn the brakes start to let go, and how long after that the train sets off, see release() in sounds.js. shut: for a train that leaves with doors that had to shut first: {calm, wait, rings}, with how long nothing is to be heard between them and the horn, when that is over for the doors of the cars at the earliest, and how long the sounds of the gangway doors last. pole and lock: where the two knocks are in the sound of the couplers.
 * doors and bellows: when those of the gangway are on the move, counted from the start of their sounds, see sounds.js; null where there are none. reach: how far the poles stand out.
 * looks: when the view moves on. moves: when the doors of either train set off and are there, and the bellows.
 */
function timesOf(joining, { horn, air = null, shut = null, pole = 0, lock = 1, doors = null, bellows = null }, reach) {
  const from = (at) => (doors ?? []).map((_, i) => at + i * AFTER), on = (at) => (doors ?? []).map((d, i) => [at + i * AFTER + d.from, at + i * AFTER + d.to]), over = (at) => Math.max(at, ...on(at).map(([, to]) => to));
  if (!joining) {
    const leaves = (sounds) => { const lets = sounds + horn + air.after, go = lets + air.go; return { joining, horn: sounds, air: lets, go, end: go + LEAVES }; };
    const wait = shut?.wait ?? 0;
    if (!bellows) return { ...leaves(Math.max(0.1, wait)), looks: Infinity };
    const folded = bellows.to + IN, looks = (doors ? over(folded) : bellows.to) + STAYS; // the view is back from the couplers long before the train sets off
    const last = shut && doors ? Math.max(over(folded), ...from(folded).map((at, i) => at + shut.rings[i])) + shut.calm : 0; // the doors of the gangway are the last to shut
    return { ...leaves(Math.max(looks + 0.5, wait, last)), looks, doors: from(folded), bellows: 0, moves: { doors: on(folded), bellows: [bellows.from, bellows.to] } };
  }
  const sounds = SLOWS + 0.5, close = sounds + horn + 0.3, clip = close + CLOSES - pole, touch = clip + lock, pace = reach / (lock - pole), rest = touch + dampers(pace).lasts;
  const out = (doors ? over(rest) + SETTLED : rest), end = bellows ? out + bellows.to : rest;
  return {
    joining, stop: SLOWS, horn: sounds, close, clip, touch, rest, reach, pace, end, looks: sounds + LOOKS,
    doors: from(rest), bellows: out, moves: bellows && { doors: on(rest), bellows: [out + bellows.from, end] },
  };
}

/**
 * How things stand t seconds into the coupling, or into the parting. gap: metres between the trains. push: how far the couplers are pushed back.
 * open: how far open the noses are, from 0 to 1, of the train that waits and of the one that moves. doors: how far the clips of the gangway doors are, those of the train that waits first. out: how far the bellows between them are out, from 0 to 1. there: how much of the one that moves, and of its track, is to be seen.
 */
function between(t, at) {
  const share = (from, to) => Math.min(1, Math.max(0, (t - from) / (to - from))), moves = at.moves ?? { doors: [], bellows: [0, 1] };
  const doors = [0, 1].map((i) => { // they come to rest with a slight wiggle, which is the last part of their clip
    const [from, to] = moves.doors[i] ?? [0, 1];
    return at.joining ? OPENED * share(from, to) + (1 - OPENED) * share(to, to + SETTLED) : OPENED * (1 - share(from, to));
  });
  if (!at.joining) {
    const { go, end } = at, gone = Math.min(LEAVES, Math.max(0, t - go));
    return { gap: away(gone), push: 0, open: [1 - share(go + 4, go + 7.2), 1 - share(go + 2.4, go + 5.4)], doors, out: 1 - share(...moves.bellows), there: 1 - share(go + FADES, end), over: t >= end };
  }
  const { close, touch, rest, reach, pace, end } = at, k = share(close, close + CLOSES), over = t >= end;
  let gap = STOP + RUN * (1 - share(0, SLOWS)) ** 2, push = 0;
  if (t >= touch) {
    const { push: most, full } = dampers(pace), on = t - touch, m = on / full; // the train runs into them at the pace it has, and is stopped
    push = t >= rest ? 0 : m < 1 ? most * (1.5 * m - 0.5 * m ** 3) : most * easing(EASE * (on - full)) - STILL * share(touch + full, rest);
    gap = -push;
  } else if (k === 1) gap = pace * (touch - t);
  else if (k > 0) gap = STOP - (STOP - reach) * k * k * (3 - 2 * k) - pace * CLOSES * k * k * (k - 1);
  return { gap, push, open: [share(0, 3), share(3.2, 6.8)], doors, out: at.moves ? share(...moves.bellows) : 0, there: share(0, SHOWS), over };
}

/**
 * The contents of a car's file. The site has the cars packed with gzip under the same names (see build_site.py), and the repo has them plain:
 * the first two bytes tell which it is. Asks each time whether a car has changed; one that has not still comes from the browser's cache.
 */
async function unpack(url) {
  const answer = await fetch(url, { cache: 'no-cache' });
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const data = await answer.arrayBuffer(), [a, b] = new Uint8Array(data);
  if (a !== 0x1f || b !== 0x8b) return data;
  return new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

const SMALL = matchMedia('(pointer: coarse)').matches; // a phone or tablet: it allows a page far less memory for pictures than the largest trains take in full

/** Unpacks the pictures of the cars, on phones and tablets at half their width and height, and at half of that again where `less` says so. Takes the place of GLTFLoader's own loader. */
const pictures = (less = false) => ({
  isImageBitmapLoader: true,
  async load(url, done, progress, failed) {
    try {
      const blob = await (await fetch(url)).blob(), options = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' };
      const share = (SMALL ? 2 : 1) * (less ? 2 : 1);
      if (share > 1 && blob.type === 'image/png') {
        const head = new DataView(await blob.slice(16, 24).arrayBuffer()), [w, h] = [head.getUint32(0), head.getUint32(4)];
        if (Math.max(w, h) > 1024) Object.assign(options, { resizeWidth: w / share, resizeHeight: h / share, resizeQuality: 'high' });
      }
      done(await createImageBitmap(blob, options));
    } catch (e) { failed(e); }
  },
});
const reader = (less) => new GLTFLoader().register((parser) => { parser.textureLoader = pictures(less); return { name: 'pictures' }; });

/** A stretch of the made-up train that the views are set up for, see SIZE. */
const standIn = (from, to) => new Box3(new Vector3(from, 0, -SIZE.wide), new Vector3(to, SIZE.wires, SIZE.wide));

/** The same in its cars, of which the one at the end that is looked at has no pantograph. */
function carsOf(b, rear = false) {
  const n = Math.max(1, Math.floor((b.max.x - b.min.x) / 20)), step = (b.max.x - b.min.x) / n, cars = Array.from({ length: n }, (_, i) => standIn(b.min.x + i * step, b.min.x + (i + 1) * step));
  cars[rear ? n - 1 : 0].max.y = SIZE.high;
  return cars;
}

/** Once a picture is on the graphics card, the page's own copy of it can go: a set of 15 cars has 500 MB of them. */
function letGo(texture) {
  texture.image?.close?.();
}

// ---------------------------------------------------------------- liveries

/**
 * The parts of a car that carry its livery: the materials called livery_... in the .glb file, which are flat greys there.
 * A file can hold several of one name (the steps of a fade, for example); nth counts them in the order of the file.
 */
function liveryParts(gltf) {
  const seen = {}, nth = (gltf.parser.json.materials ?? []).map(({ name }) => (seen[name] = (seen[name] ?? -1) + 1));
  const parts = new Map();
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    for (const m of [].concat(o.material)) {
      if (m.name.startsWith('livery_')) parts.set(m, { material: m, name: m.name.slice(7), nth: nth[gltf.parser.associations.get(m)?.materials] ?? 0, grey: m.color.clone() });
    }
  });
  return [...parts.values()];
}

// ---------------------------------------------------------------- wireframe

/** Lines as thin as the screen allows. They get fainter where they crowd together: with the distance, and on faces seen at a flat angle. */
const wireLines = (oneSided) => new ShaderMaterial({
  wireframe: true,
  transparent: true,
  depthWrite: false,
  uniforms: { colour: { value: new Color() }, metre: { value: 1000 }, side: { value: +oneSided } }, // metre: how many pixels a metre takes, one metre away; side: 1 for surfaces that are seen from the front only
  vertexShader: `
    uniform float side;
    varying float far, facing;
    void main() {
      vec4 seen = modelViewMatrix * vec4(position, 1.0);
      far = -seen.z;
      vec3 n = normalMatrix * normal;
      facing = dot(n, n) > 0.0 ? -dot(normalize(n), normalize(seen.xyz)) : 1.0;
      if (side < 0.5) facing = abs(facing);
      gl_Position = projectionMatrix * seen;
    }`,
  fragmentShader: `
    uniform vec3 colour;
    uniform float metre;
    varying float far, facing;
    void main() {
      if (facing < -0.02) discard;
      float near = smoothstep(8.0, 110.0, metre / max(far, 0.01));
      gl_FragColor = vec4(colour, mix(0.1, 0.62, near) * mix(0.25, 1.0, smoothstep(0.0, 0.6, facing)));
      #include <colorspace_fragment>
    }`,
});

/** The body under the lines: solid everywhere, glass included, and a hair further back, so that the lines do not flicker. */
const wireBody = (side) => new MeshStandardMaterial({ roughness: 1, metalness: 0, envMapIntensity: 0.35, side, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });

const untouched = () => {}; // for shapes that the pointer goes through

// ---------------------------------------------------------------- track
// Axes in the .glb files: x along the car from its front end, y up from the rail top, z across.

export function speckle(low, high, size = 128) {
  const px = new Uint8Array(size * size * 4);
  let seed = 7;
  for (let i = 0; i < size * size; i++) {
    seed = (seed * 16807) % 2147483647; // the same stones every time
    const v = low + (high - low) * (seed / 2147483647);
    px.set([v, v * 0.985, v * 0.96, 255], i * 4);
  }
  const t = new DataTexture(px, size, size);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.colorSpace = SRGBColorSpace;
  t.generateMipmaps = true;
  t.minFilter = 1008; // LinearMipmapLinearFilter
  t.magFilter = 1006; // LinearFilter
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

/**
 * What a train from `from` to `to` stands on. Returns {group, ground, reach, stops}: the height of the baseboard, where the track ends, and its buffer stops.
 * on: instead, the piece that carries on from the end of such a track at `from`, for a train that ends at `to`, with one buffer stop.
 * stony: whether it has a bed of stones of its own.
 */
export function buildTrack(track, from, to, on = false, stony = true) {
  const g = new Group(), { rails: [x0, x1], stones: level } = on ? lengthsOn(from, to) : lengths(from, to);
  const concrete = new MeshStandardMaterial({ color: 0xc9c7c1, roughness: 0.95 });
  const steel = new MeshStandardMaterial({ color: 0x8d857c, roughness: 0.4, metalness: 0.7 });
  let ground = -0.5;

  if (track.kind === 'beam') { // straddle monorail
    ground = -3.4;
    g.add(box(x0, x1, -1.5, 0, -0.4, 0.4, concrete));
    for (let x = x0 + 4; x < x1; x += 15) {
      g.add(box(x - 0.45, x + 0.45, ground, -1.9, -0.45, 0.45, concrete), box(x - 0.45, x + 0.45, -1.9, -1.5, -0.8, 0.8, concrete));
    }
  } else if (track.kind === 'girder') { // suspended monorail: the tyres run in a girder over the roof
    ground = -1.6;
    const low = track.tyreBottom, high = low + 1.15;
    // closed at the back only, so that the wheels can be seen
    g.add(box(x0, x1, high, high + 0.06, -0.66, 0.62, concrete), box(x0, x1, low - 0.05, high, -0.72, -0.62, concrete));
    for (const s of [-1, 1]) g.add(box(x0, x1, low - 0.05, low, s * 0.38 - 0.24, s * 0.38 + 0.24, concrete));
    for (let x = x0 + 4; x < x1; x += 18) {
      g.add(box(x - 0.3, x + 0.3, high + 0.06, high + 0.6, -3.2, 0.7, concrete), box(x - 0.3, x + 0.3, ground, high + 0.06, -3.2, -2.6, concrete));
    }
  } else if (track.kind === 'slab') { // rubber tyres or maglev
    g.add(box(x0, x1, -0.5, -0.12, -1.75, 1.75, concrete));
    for (const s of [-1, 1]) g.add(box(x0, x1, -0.12, 0, s * track.half - 0.28, s * track.half + 0.28, concrete));
  } else {
    const half = track.gauge / 2;
    if (stony) g.add(bedding(bed(level[0], level[1], half + 0.82, -0.19, ground, 0.6, new MeshStandardMaterial({ map: speckle(104, 158), roughness: 1 }), 0.42)));
    for (const s of [-1, 1]) {
      const z = s * (half + RAIL_HEAD / 2);
      g.add(
        box(x0, x1, -0.045, 0, z - RAIL_HEAD / 2, z + RAIL_HEAD / 2, steel),
        box(x0, x1, -0.13, -0.045, z - 0.009, z + 0.009, steel),
        box(x0, x1, RAIL_FOOT, -0.13, z - 0.06, z + 0.06, steel),
      );
    }
    const pitch = 0.62, n = Math.floor((x1 - x0) / pitch);
    const sleepers = new InstancedMesh(new BoxGeometry(0.22, 0.1, 2 * half + 0.93), new MeshStandardMaterial({ color: 0xb4b0a7, roughness: 0.9 }), n);
    const m = new Matrix4();
    for (let i = 0; i < n; i++) sleepers.setMatrixAt(i, m.makeTranslation(x0 + (i + 0.5) * pitch, -0.2, 0));
    g.add(bedding(sleepers));
  }
  let stops = bufferStops(track, Math.min(from, to), Math.max(from, to), concrete);
  if (on) stops = [stops[+(to > from)]];
  g.add(...(track.kind === 'rail' ? stops.map(bedding) : stops)); // a guideway is all there is under its train, and stays whole
  g.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true;
    Object.assign(o.material, { side: DoubleSide, shadowSide: BackSide }); // nothing to see through, even with the camera inside it; the shadows stay as they are
  });
  return { group: g, ground, reach: level, stops };
}

function dispose(root) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.geometry.dispose();
    o.geometry.userData.edges?.dispose();
    for (const m of [].concat(o.material)) {
      for (const v of Object.values(m)) if (v && v.isTexture) { v.dispose(); letGo(v); }
      m.dispose();
    }
    if (o.isInstancedMesh) o.dispose();
  });
}

// ---------------------------------------------------------------- stage

export class Stage {
  constructor(canvas) {
    this.canvas = canvas;
    const r = (this.renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true })); // see-through, so that the page's own backdrop shows behind the train
    r.shadowMap.enabled = true;
    r.shadowMap.type = PCFShadowMap;
    r.shadowMap.autoUpdate = false;
    r.toneMapping = NoToneMapping; // the colours as they are in the files

    this.scene = new Scene();
    this.scene.environment = this.#sky();
    this.scene.add((this.glow = new HemisphereLight(0xf4f8ff, 0x77746f)));
    // The sun, and the open sky above, which makes it dark under the cars and in the gaps. The second pair lights the train that stays, while another one fades, see draw()
    this.lamps = [0, 1].map(() => [this.#lamp(0xfffaf2, 1), this.#lamp(0xf1f6ff, 0.15)]);
    this.from = SUN.clone(); // where the sun stands
    this.sunny = []; // for either pair: the box that it lights, and the part of it that the sun's shadows cover, see #follow()
    this.stale = [true, true]; // whether the shadows of either pair have to be drawn afresh

    this.ground = new Mesh(new PlaneGeometry(6000, 6000), new ShadowMaterial()); // shows nothing but the shadows
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.receiveShadow = true;
    this.scene.add(this.ground);
    this.wire = false;
    this.bedded = true; // see setBed()
    this.onRails = false;
    this.level = 0; // the height of the baseboard under the track on show
    this.lines = [wireLines(true), wireLines(false)];
    this.bodies = [wireBody(FrontSide), wireBody(DoubleSide)];
    this.hour = null; // the hour of the light, or null for that of a studio, see setHour()
    this.setMode('light');

    this.camera = new PerspectiveCamera(FIELD_OF_VIEW, 1, 0.1, 5000);
    this.controls = new Controls(this.camera, canvas, {
      scene: () => ({ box: this.box, solid: [this.train, this.track, this.more].filter(Boolean), rows: this.yard?.rows }),
      onChange: () => { this.dirty = true; },
      onStart: () => { this.flight = null; }, // the visitor ends the movement that is on, but not those that are still to come, see #lead()
      onReset: () => this.onReset?.(), // the page puts its own buttons back as well, see app.js
      onDoors: () => this.onDoors?.(),
      onHorn: () => this.onHorn?.(),
      onBed: () => this.onBed?.(),
      onAgain: () => this.onAgain?.(),
    });

    this.pencil = new LineBasicMaterial({ color: 0x8d979b });
    this.loaders = [reader(false), reader(true)]; // the second one for the cars at the back of a line-up
    this.files = new Map(); // url: promise of the loaded car, for the set on show
    this.train = null;
    this.places = [];
    this.doors = { open: false, at: 0, pace: 0, last: null, timed: false }; // at: seconds into the opening
    this.ends = { doors: 0, out: 0, plan: null }; // the gangways at the free ends: how far the clip of their doors is, from 0 to 1, how far their bellows are out, and how they go on
    this.clips = new WeakMap(); // loaded car: how its doors open, and whatever else moves, see load()
    this.leaves = new WeakMap(); // car on show: its door leaves
    this.joint = null; // where two trains are coupled, see show()
    this.more = null; // the track that the second of them needs beyond that of the first
    this.there = 1; // how much of the second one is to be seen, and of its track: in between, it fades
    this.roll = null; // the trains that are on the move: {at, start, ended}, see timesOf()
    this.yard = null; // what a line-up of several trains has in place of one track, see scene() in lineup.js
    this.shares = new Map([[null, 1]]); // the pictures that a line-up is laid together from, and how much there is of each: the one with a train by itself, by its number, and the one with all of them: null
    this.fade = null; // how those shares go on: {from, to, start}, see pickOut()
    this.picked = null; // the train of a line-up that stays solid, by its number
    this.alone = null; // the train that the second pair of lamps has its shadows of
    this.guests = new Set(); // those of the loaded files that belong to a second train
    this.shown = []; // the loaded files that the train on show is made of
    this.old = new Set(); // those of them that are to go with it
    this.dirty = true;
    this.life = 0; // how often the graphics memory was lost, see #renew()
    canvas.addEventListener('webglcontextrestored', () => this.#renew()); // after the renderer's own, which comes first
    this.frame = this.frame.bind(this);
  }

  /**
   * Phones take the graphics memory away from a page that is out of sight. The renderer puts most of it back by itself, but neither the light
   * of the sky, which was drawn there, nor always the pictures on the cars, which can have been kept there too: without them a train is black.
   */
  async #renew() {
    this.life++;
    this.onRenew?.();
    this.scene.environment = this.#sky();
    this.files.clear(); // to be fetched afresh, from the browser's cache
    this.#shade();
    this.dirty = true;
    if (this.loading || !this.train) return; // show() is at it, and starts again by itself
    const { picked } = this, doors = { ...this.doors, last: null, timed: false }, ends = { doors: +this.doors.open, out: +this.doors.open, plan: null }, ended = this.roll?.ended;
    this.train.visible = false;
    const [cars, track, options] = this.asked;
    if (options.joint) options.joint = { ...options.joint, apart: false };
    try {
      if (!await this.show(cars, track, { ...options, colours: this.colours, guest: this.guest })) return;
    } catch { /* without the cars that did not load */ }
    Object.assign(this.doors, doors);
    this.ends = ends;
    this.pickOut(picked, false);
    this.#pose();
    ended?.(); // trains that were on the move have got there meanwhile
  }

  /** 'light' or 'dark' */
  setMode(mode) {
    this.mode = mode;
    this.change = null;
    this.#shine(this.#look());
    for (const l of this.lines) l.uniforms.colour.value.set(WIRE[mode].lines);
    for (const b of this.bodies) b.color.set(WIRE[mode].body);
    this.dirty = true;
  }

  /** Lights the train as at an hour of the day, 0 to 24, or as in a studio again: null. It goes over smoothly, or at once. */
  setHour(hour, once = false) {
    if (hour === this.hour) return;
    this.hour = hour;
    const to = this.#look();
    if (once) { this.change = null; this.#shine(to); } else this.change = { from: this.look, to, start: performance.now() };
    this.dirty = true;
  }

  /** The light as it is to be: `from` is where the sun stands; the colours are [red, green, blue, strength]. */
  #look() {
    if (this.hour !== null) return daylight(this.hour);
    const l = LIGHT[this.mode];
    return { from: (this.yard?.sun ?? SUN).toArray(), sun: [255, 250, 242, l.sun], above: [241, 246, 255, l.overhead], sky: l.sky, air: [244, 248, 255, l.glow], depth: l.depth, lamps: 0 };
  }

  /** Lights the scene. */
  #shine(l) {
    const moved = l.from.some((v, i) => Math.abs(v - this.from.getComponent(i)) > 1e-4), m = this.ground.material;
    const tint = (lamp, [red, green, blue, strength]) => { lamp.color.setRGB(red / 255, green / 255, blue / 255, SRGBColorSpace); lamp.intensity = strength; };
    this.look = l;
    for (const [sun, overhead] of this.lamps) {
      tint(sun, l.sun);
      tint(overhead, l.above);
      sun.shadow.intensity = Math.min(1, l.sun[3]); // the shadows go with the light that throws them
    }
    tint(this.glow, l.air);
    this.scene.environmentIntensity = l.sky;
    m.color.set(LIGHT[this.mode].shadow);
    m.opacity = l.depth;
    this.from.fromArray(l.from);
    if (moved) this.sunny.forEach((part, pair) => { if (part) this.#sunlight(pair, part); });
    this.#lamplight();
    this.dirty = true;
  }

  /** Goes over from one light to the next. */
  #dawn(now) {
    const { from, to, start } = this.change, k = Math.min(1, Math.max(0, (now - start) / 1000 / OVER)), share = k * k * (3 - 2 * k);
    const mix = (a, b) => (Array.isArray(a) ? a.map((v, i) => mix(v, b[i])) : a + (b - a) * share);
    if (k === 1) this.change = null;
    this.#shine(k === 1 ? to : Object.fromEntries(Object.keys(to).map((key) => [key, mix(from[key], to[key])])));
  }

  /** The lamps in the cars: in the dark, what is inside shines in its own colours, and so do the displays. */
  #lamplight() {
    const on = this.look.lamps;
    for (const car of this.shown ?? []) {
      if (!on && !car.userData.lit) continue;
      if (!car.userData.lit) {
        const lit = (car.userData.lit = new Set());
        car.traverse((o) => { for (const m of [].concat(o.material ?? [])) if (INSIDE.test(m.name) || DISPLAY.test(m.name)) lit.add(m); });
      }
      for (const m of car.userData.lit) {
        if (m.map && !m.emissiveMap) { m.emissiveMap = m.map; m.needsUpdate = true; }
        m.emissive.copy(m.color);
        if (!DISPLAY.test(m.name)) m.emissive.multiply(WARM);
        m.emissiveIntensity = on * (DISPLAY.test(m.name) ? 1 : 1.5);
      }
    }
  }

  /** Whether the track on show has a bed that can be taken away: one on rails does, a guideway does not. */
  get hasBed() { return this.onRails; }

  /** Shows the track with its stones, sleepers and buffer stops, or nothing of it but the rails. It stays like that when another train comes on. */
  setBed(on) {
    this.bedded = on;
    this.#settle();
    this.#shade();
  }

  #settle() {
    for (const track of [this.track, this.more]) track?.traverse((o) => {
      if (!o.userData.bedding) return;
      o.visible = this.bedded;
      if (this.bedded) delete o.raycast;
      else o.raycast = untouched; // the pointer goes through what is not there
    });
    this.ground.position.y = this.bedded || !this.hasBed ? this.level : RAIL_FOOT; // so that the shadows lie where the rails do
  }

  /** Switches the wireframe view on or off. It stays as it is when another train comes on. The cars' own materials are never touched. */
  setWire(on) {
    this.wire = on;
    this.#dress();
    this.dirty = true;
  }

  /** Shows each car on the track as it is, or its double for the wireframe view, which is made when it is first needed. */
  #dress() {
    for (const car of this.train?.children ?? []) {
      const [own] = car.children;
      if (this.wire && !car.children[1]) car.add(this.#wired(car.userData.file));
      own.visible = !this.wire;
      if (car.children[1]) car.children[1].visible = this.wire;
    }
    this.#pose();
  }

  /** A double of a loaded car: the same shapes, in one matt colour and with their mesh drawn over them. */
  #wired(file) {
    const double = file.clone(), meshes = [];
    double.traverse((o) => { if (o.isMesh) meshes.push(o); });
    for (const o of meshes) {
      const both = [].concat(o.material).some((m) => m.side === DoubleSide) ? 1 : 0;
      o.material = this.bodies[both];
      o.receiveShadow = true;
      o.raycast = untouched; // the pointer takes hold of the car itself, which is still there, only not drawn
      const lines = new Mesh(o.geometry, this.lines[both]);
      lines.raycast = untouched;
      o.add(lines);
    }
    return double;
  }

  /** A soft, pale studio sky for the metal parts to reflect. */
  #sky() {
    const s = new Scene(), g = new SphereGeometry(50, 32, 24), n = g.attributes.position.count;
    const c = new Float32Array(n * 3), up = new Color(0xffffff), side = new Color(0xc9d6df), down = new Color(0x8a8883), k = new Color();
    for (let i = 0; i < n; i++) {
      const h = g.attributes.position.getY(i) / 50;
      k.copy(side).lerp(h > 0 ? up : down, Math.min(1, Math.abs(h) * 1.6)).toArray(c, i * 3);
    }
    g.setAttribute('color', new BufferAttribute(c, 3));
    s.add(new Mesh(g, new MeshBasicMaterial({ vertexColors: true, side: BackSide })));
    const p = new PMREMGenerator(this.renderer), t = p.fromScene(s, 0.02).texture;
    p.dispose();
    return t;
  }

  #lamp(colour, share) {
    const l = new DirectionalLight(colour);
    l.castShadow = true;
    l.shadow.normalBias = share;
    this.scene.add(l, l.target);
    return l;
  }

  /** Points a lamp at the box and fits its shadow picture tightly round it, with the long side along the train. */
  #aim(lamp, from, b, softness) {
    const mid = b.getCenter(new Vector3()), d = from.clone().normalize();
    const along = new Vector3(1, 0, 0).addScaledVector(d, -d.x).normalize(), across = new Vector3().crossVectors(d, along);
    let w = 0, h = 0, deep = 0;
    for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) {
      const v = new Vector3(x, y, z).sub(mid);
      w = Math.max(w, Math.abs(v.dot(along))); h = Math.max(h, Math.abs(v.dot(across))); deep = Math.max(deep, Math.abs(v.dot(d)));
    }
    const s = lamp.shadow, c = s.camera, most = Math.min(8192, this.renderer.capabilities.maxTextureSize) / (SMALL && this.yard && this.lamps[1].includes(lamp) ? 2 : 1); // a phone has less room for the second pair of a line-up
    lamp.target.position.copy(mid);
    lamp.position.copy(mid).addScaledVector(d, deep + 5);
    lamp.target.updateMatrixWorld();
    lamp.updateMatrixWorld();
    c.up.copy(across);
    Object.assign(c, { left: -w - 0.5, right: w + 0.5, top: h + 0.5, bottom: -h - 0.5, near: 1, far: 2 * deep + 60 });
    c.updateProjectionMatrix();
    s.bias = -0.03 / (c.far - c.near); // 3 cm, at any length
    const density = Math.min(110, most / (2 * w + 1)); // shadow points per metre
    s.mapSize.set(Math.round((2 * w + 1) * density), Math.round((2 * h + 1) * Math.min(110, density * 2)));
    s.radius = softness;
    if (s.map) { s.map.dispose(); s.map = null; }
  }

  /** Loads a car. For a line-up it is melted into a few pieces, in its colours; `leads`: whether it is the first car of its train there, which keeps its pictures at full size. */
  load(url, yard = null, { colours, leads } = {}) {
    const key = yard ? `${url} ${yard.name}` : url;
    if (!this.files.has(key)) {
      const read = async () => this.loaders[+(!!yard && !leads)].parseAsync(await unpack(url), '');
      const fetched = read().catch(read); // a dropped connection gets a second go
      const p = fetched.then((g) => {
        g.scene.traverse((o) => {
          if (!o.isMesh) return;
          const clear = [].concat(o.material).every((m) => m.transparent);
          o.castShadow = !clear;
          o.receiveShadow = !clear;
          for (const m of [].concat(o.material)) if (m.map) Object.assign(m.map, { anisotropy: 8, onUpdate: letGo });
        });
        Object.defineProperty(g.scene.userData, 'livery', { value: liveryParts(g) }); // hidden from copies of the car, which would try to write its pictures out as text
        const slides = moves(g.animations);
        if (yard) {
          this.#colour(g.scene, colours);
          const { car, moves } = yard.melt(g.scene, slides);
          car.userData.livery = [];
          this.clips.set(car, moves);
          car.traverse((o) => { if (o.isMesh && o.material.map) this.renderer.initTexture(o.material.map); }); // so that its picture need not wait in the page's own memory
          return car;
        }
        this.clips.set(g.scene, slides);
        return g.scene;
      });
      p.catch(() => this.files.delete(key)); // so that a second try fetches it again
      this.files.set(key, p);
    }
    return this.files.get(key);
  }

  /** Paints one loaded car. Without colours it gets back the grey of its file. */
  #colour(car, colours) {
    for (const { material, name, nth, grey } of car.userData.livery) {
      const c = [].concat(colours?.[name] ?? []);
      if (c.length) material.color.set(c[Math.min(nth, c.length - 1)]);
      else material.color.copy(grey);
    }
  }

  /** Puts a livery on the cars on show, or takes it off again: null is the grey of the files. See liveries.json for the colours.
   * guest: the colours of another train that is coupled to it, see `guest` in show(). */
  paint(colours, guest = null) {
    this.colours = colours;
    this.guest = guest;
    if (this.loading) return; // the cars on show are still the train before; show() paints the new ones
    for (const car of this.shown) this.#colour(car, this.guests.has(car) ? guest : colours);
    this.dirty = true;
  }

  /** Forgets every loaded car that is not among these. Those on show are let go of once they are off the track, see clear(). */
  keep(urls) {
    for (const [url, p] of this.files) {
      if (urls.has(url)) continue;
      this.files.delete(url);
      p.then((car) => { if (this.shown.includes(car)) this.old.add(car); else dispose(car); }, () => {});
    }
  }

  /**
   * Puts cars on the track. cars: [{url, x, flip, length, guest}], guest for those of a second train with colours of its own; track: {kind, gauge, half, tyreBottom}.
   * colours: the livery, see paint(). outline: draw the edges, for plain boxes that would otherwise run into one another.
   * hold: urls to keep loaded besides these, the other cars of the set. onProgress(done, all) counts the files.
   * joint: where two trains are coupled: {x, second, side}, with the place of the joint, the number of the first car behind it, counted from 0,
   * on which side the train is that comes and goes: -1 in front, 1 behind, `apart` if it is not to be seen yet, and `bellows`, see gangway(). The track runs on far enough for it. See also couple().
   * yard: for a line-up of several trains, each car with its track (z) and colours: its tracks, light and opening view, see scene() in lineup.js.
   * Returns false when a later call has overtaken this one.
   */
  async show(cars, track, { hold = [], colours = null, guest = null, outline = false, joint = null, yard = null, onProgress = () => {} } = {}) {
    const turn = (this.turn = {});
    this.loading = true;
    this.colours = colours;
    this.guest = guest;
    this.asked = [cars, track, { hold, outline, joint, yard }];
    const urls = [...new Set(cars.map((c) => c.url))];
    this.keep(new Set([...urls.map((u) => (yard ? `${u} ${yard.name}` : u)), ...hold]));
    if (yard && SMALL) this.clear(); // the train before goes first, as a phone has no room for both
    const loaded = new Map(), failed = [];
    let life;
    do {
      life = this.life;
      loaded.clear();
      failed.length = 0;
      let done = 0;
      onProgress(0, urls.length);
      const get = (u) => this.load(u, yard, cars.find((c) => c.url === u)).then((s) => loaded.set(u, s), () => failed.push(u)).then(() => {
        if (this.turn === turn && this.life === life) onProgress(++done, urls.length);
      });
      const queue = [...urls], line = async () => { while (queue.length && this.turn === turn) await get(queue.shift()); }; // the many cars of a line-up come a few at a time
      await Promise.all(yard ? Array.from({ length: SMALL ? 2 : 6 }, line) : urls.map(get));
      if (this.turn !== turn) return false;
    } while (life !== this.life); // the graphics memory was lost meanwhile

    this.clear();
    this.yard = yard;
    this.#lens();
    this.shown = [...loaded.values()];
    this.loading = false;
    this.guests = new Set(cars.filter((c) => c.guest).map((c) => loaded.get(c.url)));
    this.paint(this.colours, this.guest);
    this.#lamplight();
    const train = (this.train = new Group());
    const edges = [];
    this.places = cars.map((c, i) => {
      const src = loaded.get(c.url);
      if (!src) return null;
      const car = new Group();
      car.add(src.clone());
      car.userData.file = src;
      if (outline) {
        car.traverse((o) => {
          if (!o.isMesh) return;
          Object.assign(o.material, { polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }); // or the lines sink into the faces
          edges.push(o);
        });
      }
      for (const o of edges.splice(0)) o.add(this.#edges(o.geometry));
      car.position.x = c.flip ? c.x + c.length : c.x;
      car.position.z = c.z ?? 0;
      car.rotation.y = c.flip ? Math.PI : 0;
      car.userData.x = car.position.x;
      car.userData.at = i;
      car.userData.row = yard?.rows.indexOf(c.z);
      train.add(car);
      car.updateMatrixWorld(true);
      return new Box3().setFromObject(car);
    });
    this.middles = cars.map((c) => c.x + c.length / 2);
    this.reaches = [Math.min(...cars.map((c) => c.x)), Math.max(...cars.map((c) => c.x + c.length))]; // from end to end, by the lengths in the lists: a coupler or a skirt may stand out further
    const b = (this.box = new Box3());
    for (const p of this.places) if (p) b.union(p);
    if (b.isEmpty()) b.set(new Vector3(0, 0, -1.4), new Vector3(20, 3.6, 1.4));
    Object.assign(this.doors, { open: false, at: 0, pace: 0 });
    this.ends = { doors: 0, out: 0, plan: null };
    this.joint = joint && { ...joint, open: joint.apart ? [0, 0] : [1, 1], doors: joint.apart ? [0, 0] : [1, 1], out: joint.apart ? 0 : 1, push: 0 };
    this.there = joint?.apart ? 0 : 1;
    // The track of the train that stays is the one it has by itself. The other one stands on a piece that carries on from there, long enough for it to leave on
    const own = b.clone();
    if (joint) {
      own.makeEmpty();
      this.places.forEach((p, i) => { if (p && !this.#moves(i)) own.union(p); });
      if (own.isEmpty()) own.copy(b);
    }
    const t = yard ? yard.track(track, b.max.x) : buildTrack(track, own.min.x, own.max.x);
    this.track = t.group;
    this.level = t.ground;
    this.onRails = track.kind === 'rail';
    if (joint) {
      const [end, far] = joint.side > 0 ? [own.max.x, b.max.x + AWAY] : [own.min.x, b.min.x - AWAY], on = buildTrack(track, end, far, true);
      this.more = on.group;
      this.stop = t.stops[+(joint.side > 0)];
      on.reach = [Math.min(on.reach[0], t.reach[0]), Math.max(on.reach[1], t.reach[1])];
      this.#light(1, own, t, track);
      this.#light(0, b, on, track);
      this.scene.add(this.more);
    } else {
      this.#light(0, b, t, track);
      if (yard) this.#light(1, b, t, track); // for a train that is picked out, see pickOut()
    }
    this.#settle();
    this.#dress();
    this.scene.add(train, this.track);
    this.bed = t.bed ?? new Box3().setFromObject(this.track);
    if (this.more) this.bed.union(new Box3().setFromObject(this.more));
    this.#cast(this.there > 0);
    this.#shade();
    this.dirty = true;
    if (failed.length) throw Object.assign(new Error('Some cars did not load'), { failed });
    return true;
  }

  /** Points a pair of lamps at a train and its track. */
  #light(pair, train, { ground, reach }, track) {
    const lit = train.clone(), [, overhead] = this.lamps[pair];
    [lit.min.x, lit.max.x] = reach;
    lit.min.y = ground;
    lit.min.z = Math.min(lit.min.z, -3.3);
    lit.max.z = Math.max(lit.max.z, 3.3);
    lit.max.y += track.kind === 'girder' ? 2 : 0;
    if (this.hour === null && !this.change) this.from.fromArray((this.look = this.#look()).from); // a line-up has a sun of its own
    this.#aim(overhead, new Vector3(0, 1, 0.12), lit, 9);
    this.#sunlight(pair, (this.sunny[pair] = { lit, from: lit.min.x, to: lit.max.x }));
  }

  /** Points the sun of a pair at the part of the train that its shadows cover. */
  #sunlight(pair, { lit, from, to }) {
    const part = lit.clone();
    part.min.x = from;
    part.max.x = to;
    this.#aim(this.lamps[pair][0], this.from, part, 2.5);
    this.stale[pair] = true;
  }

  /**
   * Has the sun's shadows cover the part of a long train that is in the picture. Over all of it there are so few points per metre that a shadow edge on a nose close by
   * falls apart into stripes. They are drawn afresh only when the view leaves that part, or comes a good deal closer.
   */
  #follow(pair) {
    const now = this.sunny[pair];
    if (!now || this.yard) return;
    const { lit } = now, c = this.camera, wide = Math.tan((c.fov * Math.PI) / 360) * c.aspect, all = lit.max.x - lit.min.x, step = Math.max(1, all / 200), v = new Vector3();
    let from = Infinity, to = -Infinity;
    c.updateMatrixWorld();
    for (let x = lit.min.x; x <= lit.max.x; x += step) for (const y of [lit.min.y, lit.max.y]) for (const z of [lit.min.z - 5, lit.max.z]) {
      v.set(x, y, z).applyMatrix4(c.matrixWorldInverse);
      if (v.z < 0 && Math.abs(v.x) <= -v.z * wide) { from = Math.min(from, x); to = Math.max(to, x); }
    }
    if (from > to) from = to = Math.max(lit.min.x, Math.min(lit.max.x, this.controls.target.x)); // so close that the picture falls between two of the places looked at, or the train is out of it
    const far = step + Math.max(5, (5 * Math.abs(this.from.x)) / this.from.y); // what stands beside the picture throws its shadow into it
    from = Math.max(lit.min.x, from - far);
    to = Math.min(lit.max.x, to + far);
    const need = to - from, inside = now.from <= from && now.to >= to;
    if (inside && (this.flight || now.to - now.from <= 2.5 * need)) return;
    from = Math.max(lit.min.x, from - need / 4);
    to = Math.min(lit.max.x, to + need / 4);
    if (to - from > 0.8 * all) { from = lit.min.x; to = lit.max.x; }
    if (from === now.from && to === now.to) return;
    now.from = from;
    now.to = to;
    this.#sunlight(pair, now);
  }

  /** Has the shadows drawn afresh with the next picture. */
  #shade() {
    this.stale = [true, true];
    this.dirty = true;
  }

  #edges(geometry) {
    geometry.userData.edges ??= new EdgesGeometry(geometry, 50); // let go with the car, see keep()
    const l = new LineSegments(geometry.userData.edges, this.pencil);
    l.raycast = untouched; // the pointer takes hold of the box, not of its outline
    return l;
  }

  /** Takes the train away, also one that is still being loaded. */
  leave() {
    this.turn = {};
    this.loading = false;
    this.clear();
  }

  clear() {
    if (this.train) this.scene.remove(this.train); // the cars themselves stay in this.files
    for (const t of [this.track, this.more]) if (t) { this.scene.remove(t); dispose(t); }
    this.train = this.track = this.more = this.joint = this.roll = this.yard = this.back = null;
    this.there = 1;
    this.shares = new Map([[null, 1]]);
    this.fade = this.picked = this.alone = null;
    this.#single();
    this.shown = [];
    for (const car of this.old) dispose(car);
    this.old.clear();
    this.places = [];
    this.dirty = true;
  }

  // -------------------------------------------------------------- doors

  /** Whether anything on show has doors or other parts that open: a placeholder has none. */
  get hasDoors() { return !!this.train && this.shown.some((file) => this.clips.get(file)?.length); }

  /** How many seconds the doors take to open from where they are. */
  get opening() { return OPENING - this.doors.at; }

  /** How many seconds they take to close from there. */
  get closing() { return (this.doors.at * CLOSING) / OPENING; }

  /**
   * Opens the doors of all the cars on show, on both sides, and with them everything else that opens, such as the cover on a nose, or closes them. They turn back from where they are if they are moving.
   * They can wait some seconds before they set off.
   */
  swing(open = !this.doors.open, smooth = true, wait = 0) {
    if (!this.hasDoors) return;
    const d = this.doors;
    d.open = open;
    d.last = wait ? performance.now() + 1000 * wait : null;
    d.timed = wait > 0;
    if (smooth) return;
    d.at = open ? OPENING : 0;
    this.ends = { doors: +open, out: +open, plan: null };
    this.#doorsStop();
  }

  #doorsStop() {
    this.doors.pace = 0;
    this.#pose();
    this.#shade();
  }

  /** The next step of doors that are on the move. They close by the same way as they open, a little slower, as in the cars' own clips. */
  #slide(now) {
    const d = this.doors, end = d.open ? OPENING : 0, pace = d.open ? 1 : -OPENING / CLOSING;
    if (now < d.last) return; // they wait for their sound
    const gap = Math.max(0, now - (d.last ?? now)) / 1000, time = Math.min(d.timed ? 1 : 0.1, gap); // with the sound they keep to the clock, also where the pictures come slowly
    d.last = now;
    if (!d.pace) d.pace = pace; // the clips start and end gently by themselves
    d.pace += Math.min(TURN * time, Math.max(-TURN * time, pace - d.pace)); // turning back on the way
    d.at = Math.min(OPENING, Math.max(0, d.at + d.pace * time));
    if (d.at === end) { this.#doorsStop(); return; }
    this.#pose();
    if (gap < 0.03) this.#shade(); // a slow graphics card gets the new shadows at the end
    this.dirty = true;
  }

  /** Whether a train on show has a gangway at an end that is not joined to another one. */
  get hasEnds() { return this.#ends((m) => m.door || m.gangway); }

  #ends(fits) { return !!this.train && this.train.children.some(({ userData: { at, file } }) => !this.#meets(at) && this.clips.get(file)?.some(fits)); }

  /** Whether everything is shut, or folded in. */
  get shut() { return !this.doors.at && !this.ends.doors && !this.ends.out; }

  /**
   * Opens the gangways at the free ends of the train, or shuts them: first the doors and then the bellows, and back the other way round. With the seconds in which their sounds have them on
   * the move, see gangwayDoors() and bellows() in sounds.js. From halfway they go on from where they are, and take as long. A car with a door but no bellows moves its door only. Returns when each sound is due, or null for one that is not.
   */
  reach(open, doors, bellows) {
    const e = this.ends, folds = this.#ends((m) => m.gangway);
    if (!folds) e.out = 0;
    const from = { doors: Math.min(OPENED, e.doors), out: e.out }, plan = (e.plan = { open, from, start: performance.now(), doors: null, bellows: null });
    if (open) {
      if (from.doors < OPENED) plan.doors = [doors.from, doors.to];
      const due = plan.doors ? doors.to + SETTLED : 0;
      if (folds && from.out < 1) plan.bellows = [due + bellows.from, due + bellows.to];
      return { doors: plan.doors && 0, bellows: plan.bellows && due };
    }
    if (from.out) plan.bellows = [bellows.from, bellows.to];
    const due = from.out ? bellows.to + IN : 0;
    if (from.doors) plan.doors = [due + doors.from, due + doors.to];
    return { doors: plan.doors && due, bellows: plan.bellows && 0 };
  }

  /** The next step of those gangways. They keep to the clock, as their sounds do. */
  #reach(now) {
    const e = this.ends, { open, from, start, doors, bellows } = e.plan, t = Math.max(0, now - start) / 1000, share = ([a, b]) => Math.min(1, Math.max(0, (t - a) / (b - a)));
    if (doors) e.doors = open ? from.doors + (OPENED - from.doors) * share(doors) + (1 - OPENED) * share([doors[1], doors[1] + SETTLED]) : from.doors * (1 - share(doors));
    if (bellows) e.out = open ? from.out + (1 - from.out) * share(bellows) : from.out * (1 - share(bellows));
    const quick = now - (e.plan.last ?? now) < 30;
    e.plan.last = now;
    if (t >= Math.max(doors ? doors[1] + (open ? SETTLED : 0) : 0, bellows?.[1] ?? 0)) e.plan = null;
    this.#pose();
    if (quick || !e.plan) this.#shade(); // a slow graphics card gets the new shadows at the end
    this.dirty = true;
  }

  /** Puts every door leaf, and every other part that moves, where it is at this moment of the opening. */
  #pose() {
    const { second, side, open, doors, out, push } = this.joint ?? {}, bellows = this.gangway()?.car;
    for (const car of this.train?.children ?? []) for (const body of car.children) {
      const met = this.#meets(car.userData.at); // its nose is at the joint, and does not follow the doors
      if (!this.leaves.has(body)) this.leaves.set(body, (this.clips.get(car.userData.file) ?? []).map((m) => ({ ...m, node: body.getObjectByName(m.name) })).filter((l) => l.node));
      for (const { node, what, nose, gangway, door, times, values } of this.leaves.get(body)) {
        const comes = +(car.userData.at < second === side < 0); // 1 for the train that comes and goes
        const at = gangway ? (!met ? this.ends.out * OPENING : car.userData.at === bellows ? out * OPENING : 0) : door ? (met ? doors[comes] : this.ends.doors) * OPENING : nose && met ? open[comes] * OPENING : this.doors.at;
        let i = 1;
        while (i < times.length - 1 && times[i] < at) i++;
        const k = Math.min(1, Math.max(0, (at - times[i - 1]) / (times[i] - times[i - 1])));
        if (what === 'quaternion') node.quaternion.fromArray(values, 4 * i - 4).slerp(FACING.fromArray(values, 4 * i), k);
        else node[what].fromArray(values, 3 * i - 3).lerp(AT.fromArray(values, 3 * i), k);
      }
      if (!met) continue;
      const coupler = body.getObjectByName('coupler'); // pushed back into its own car. Where no clip moves it, it is at home at 0
      if (coupler) coupler.position.x = (this.leaves.get(body).some((l) => l.node === coupler) ? coupler.position.x : 0) + push / 2;
    }
  }

  // -------------------------------------------------------------- coupling

  /** Whether a car is one of the two that meet where trains are coupled. */
  #meets(at) { return !!this.joint && (at === this.joint.second || at === this.joint.second - 1); }

  /** Whether a car belongs to the train that comes and goes. */
  #moves(at) { return at < this.joint.second === this.joint.side < 0; }

  /** Whether one of the two cars that meet has a moving part of that kind: 'nose', 'gangway' or 'door', of a gangway. */
  #has(part, only) { return this.train.children.some(({ userData: { at, file } }) => (at === this.joint.second || at === this.joint.second - 1) && (only === undefined || at === only) && this.clips.get(file)?.some((m) => m[part])); }

  /**
   * The gangway between two coupled trains, or null: {car, doors}, with the car whose bellows reach over to the other one, and whether it has doors that move. That is the car of the train
   * that waits, if it has bellows, unless `bellows` of the joint says otherwise: 'front' or 'rear'.
   */
  gangway() {
    if (!this.joint || !this.train) return null;
    const { second, side, bellows } = this.joint, ends = [second - 1, second], stays = side > 0 ? 0 : 1, first = bellows ? +(bellows === 'rear') : stays;
    const car = [ends[first], ends[1 - first]].find((at) => this.#has('gangway', at));
    return car === undefined ? null : { car, doors: this.#has('door') };
  }

  /**
   * Lets the second train come in and couple up, or draw away again when joining is false. Both are on show already, see show(). Calls ended() when
   * they stand still. Returns when each sound is due, in seconds from now, see timesOf() for these and for what it needs to know of the sounds.
   * edge: the free edges for the view, which goes to the couplers after the horn, or back from them when they part, unless the visitor has moved it by then.
   */
  couple(joining, sounds, ended = () => {}, edge = null) {
    if (!this.joint) { ended(); return null; }
    const at = timesOf(joining, sounds, this.#has('nose') ? ROUND : POLE);
    this.back = null;
    this.roll = { at, start: performance.now(), ended, edge };
    this.#roll(this.roll.start);
    return at;
  }

  /** Has the trains on the move get there at once. */
  arrive() { if (this.roll) this.#roll(Infinity); }

  /** The next step of trains that are on the move. They keep to the clock, as the sound does. */
  #roll(now) {
    const { joint, roll } = this, { edge, at: { joining } } = roll, t = (now - roll.start) / 1000, { gap, push, open, doors, out, there, over } = between(Math.max(0, t), roll.at);
    if (over && joining && now < Infinity) this.back = { at: now + 1000 * BACK, edge }; // from the couplers to the whole of the place where they met
    if (edge && !over && !roll.looked && t >= roll.at.looks) {
      roll.looked = true;
      this.#lead(joining ? this.#closer(edge) : this.#along(edge, true), NEARS);
    }
    const moved = String([open, doors, out, push]) !== String([joint.open, joint.doors, joint.out, joint.push]);
    for (const car of this.train.children) if (this.#moves(car.userData.at)) car.position.x = car.userData.x + joint.side * gap;
    if (moved) { Object.assign(joint, { open, doors, out, push }); this.#pose(); }
    if (over || now - (roll.last ?? 0) < 40) { this.stale[0] = true; this.stale[1] ||= moved; } // a slow graphics card gets the new shadows at the end
    roll.last = now;
    this.there = there;
    this.dirty = true;
    if (over) { this.roll = null; this.#shade(); roll.ended(); }
  }

  /**
   * Moves to the place where two trains couple up or part. Where a gangway has to fold in first, it goes to the couplers. Done once the view is there, or as soon as the
   * visitor moves it, so that the trains never wait for a view that does not come.
   */
  async meet({ edge = [0.12, 0.05, 0.16, 0.05], leaves = false } = {}) {
    const to = leaves && this.#has('gangway') ? this.#closer(edge) : this.#along(edge, leaves), there = to.eye.distanceTo(this.camera.position) + to.target.distanceTo(this.controls.target) < 0.1;
    this.back = null;
    if (there) return;
    this.#lead(to, leaves ? GOES : undefined);
    const mine = this.flight;
    while (mine && this.flight === mine) await new Promise(requestAnimationFrame);
  }

  /**
   * The view of the place where two trains meet: over the end of the one that stays, looking along the track that the other one comes and goes on. From the side that
   * the camera is on. The one that leaves is soon a long way off, so that the view for it is further back, and closer to the line of the track.
   */
  #along(edge, leaves) {
    const { x, side } = this.joint, b = standIn(0, 0), near = this.camera.position.z < 0 ? -1 : 1;
    const tall = this.camera.aspect < 0.9, [here, on] = leaves ? [7, away(FADES + 3.5)] : tall ? [6, 30] : [7, 34]; // metres of either train, or until it is half gone
    b.min.x = x - (side > 0 ? here : on);
    b.max.x = x + (side > 0 ? on : here);
    const [along, up, across] = leaves ? (tall ? [0.93, 0.3, 0.22] : [0.86, 0.25, 0.45]) : tall ? [0.85, 0.35, 0.4] : [0.66, 0.24, 0.68];
    return this.#fit(b, new Vector3(-along * side, up, across * near).normalize(), edge);
  }

  /**
   * The view of the couplers, square on to the side of the trains and level with them: from right across the joint, turned a little to the train that comes in, so that
   * the joint stands left of the middle and more of that train is in the picture. It goes further back where the page leaves little room for the trains.
   */
  #closer(edge) {
    const { x, side } = this.joint, { fov, aspect } = this.camera, near = this.camera.position.z < 0 ? -1 : 1;
    const [top, , bottom] = edge, high = 2 * Math.tan((fov * Math.PI) / 360), [low, up, level] = this.#has('nose') ? [0.4, 2.6, 1.6] : [0.4, 3.3, 2]; // metres above the rail: what has to be free, and the height of the view
    const far = Math.max(CLOSE, WIDTH / (high * aspect), (up - low) / (high * (1 - top - bottom))), all = high * far;
    const eye = new Vector3(x, Math.max(up - all * (0.5 - top), Math.min(low + all * (0.5 - bottom), level)), near * far);
    return { eye, target: new Vector3(x + side * (0.5 - JOINT) * all * aspect, eye.y, 0) };
  }

  // -------------------------------------------------------------- camera

  resize(width, height, ratio) {
    if (!width || !height) return;
    this.renderer.setPixelRatio(Math.min(ratio || 1, 2));
    this.renderer.setSize(width, height, false);
    this.camera.aspect = width / height;
    this.height = height;
    this.#lens();
    this.dirty = true;
  }

  /** The lens: the usual one, or for a line-up the one that takes in as much as its opening view asks for, whatever the shape of the picture. */
  #lens() {
    const { camera, yard } = this, half = (angle) => Math.tan((angle * Math.PI) / 360);
    camera.fov = yard ? Math.min(yard.view.widest ?? WIDEST, (360 / Math.PI) * Math.atan(half(yard.view.fov) * Math.max(1, yard.view.frame / camera.aspect))) : FIELD_OF_VIEW;
    for (const l of this.lines) l.uniforms.metre.value = this.height / (2 * half(camera.fov));
    camera.updateProjectionMatrix();
  }

  /**
   * Where the camera has to be, looking along dir, for the box to fill the picture. edge: the free share at top, right, bottom, left.
   * With `sign`, the space beside the station sign counts as well: {right, top}, where the sign ends, from the left, and the share to keep
   * free at the top beyond it. `low` is the part of the height left over that goes under the train. `cars` are the boxes of the cars,
   * which follow the outline of the train more closely than b does. `size` keeps the train as small as it would be under the sign.
   */
  #fit(b, dir, edge, { sign = null, low = 0.5, cars, size = false } = {}) {
    cars ??= [b];
    const cam = this.camera.clone(), middle = b.getCenter(new Vector3());
    cam.position.copy(dir);
    cam.lookAt(0, 0, 0);
    const side = new Vector3(1, 0, 0).applyQuaternion(cam.quaternion), up = new Vector3(0, 1, 0).applyQuaternion(cam.quaternion);
    // The corners of the cars as the camera sees them: across, up and deep, in metres from the middle of the box
    const corners = [], v = new Vector3();
    for (const c of cars) for (const k of [0, 0.25, 0.5, 0.75, 1]) for (const y of [Math.min(b.min.y, c.min.y), c.max.y]) for (const z of [c.min.z, c.max.z]) {
      v.set(c.min.x + k * (c.max.x - c.min.x), y, z);
      if (v.x <= b.max.x) corners.push([v.sub(middle).dot(side), v.dot(up), -v.dot(dir)]);
    }
    const [top, right, bottom, left] = edge, high = Math.tan((cam.fov * Math.PI) / 360), wide = high * cam.aspect;
    // Moves the camera along one axis until the space left over at the low end is the wanted share of all that is left over
    const settle = (room, share) => {
      let from = -1e4, to = 1e4, at = 0, low, all;
      for (let i = 0; i < 50; i++) {
        at = (from + to) / 2;
        const [below, above] = room(at);
        low = Math.min(below, above); all = below + above;
        if (below > share * all) from = at; else to = at;
      }
      return { at, fits: low >= -1e-4 };
    };
    // Where the camera goes when it stands `far` back
    const place = (far, sign) => {
      const x = settle((at) => {
        let l = Infinity, r = -Infinity;
        for (const c of corners) { const q = 0.5 + (c[0] - at) / (2 * wide * (c[2] + far)); l = Math.min(l, q); r = Math.max(r, q); }
        return [l - left, 1 - right - r];
      }, 0.5);
      const y = settle((at) => {
        let below = Infinity, above = Infinity;
        for (const c of corners) {
          const q = 0.5 + (c[1] - at) / (2 * high * (c[2] + far)), across = 0.5 + (c[0] - x.at) / (2 * wide * (c[2] + far));
          below = Math.min(below, q - bottom); above = Math.min(above, 1 - (sign && across > sign.right ? sign.top : top) - q);
        }
        return [below, above];
      }, low);
      return { x: x.at, y: y.at, fits: x.fits && y.fits };
    };
    const nearest = 1 - Math.min(...corners.map((c) => c[2])); // no part of the train closer than a metre
    let far = 5000, close = nearest;
    for (let i = 0; i < 40; i++) {
      const mid = (far + close) / 2;
      if (place(mid, size ? null : sign).fits) far = mid; else close = mid;
    }
    const at = place(far, sign);
    cam.position.copy(middle).addScaledVector(dir, far).addScaledVector(side, at.x).addScaledVector(up, at.y);
    const target = cam.position.clone().addScaledVector(dir, -far);
    // Turn round a point on the train's centre line, not one floating beside it
    const look = target.clone().sub(cam.position).normalize();
    if (Math.abs(look.z) > 0.05) {
      const p = cam.position.clone().addScaledVector(look, -cam.position.z / look.z);
      if (!this.yard && p.x > b.min.x && p.x < b.max.x) target.copy(p);
    }
    return { eye: cam.position.clone(), target };
  }

  /** Moves the view, or puts it there at once. With `round` it goes round the train on the way, not through it, as it always does from upside down. */
  #go(to, smooth, time = 0.55, round = false) {
    this.flight = null;
    if (new Vector3(0, 1, 0).applyQuaternion(this.camera.quaternion).y < -1e-6) round = true;
    if (smooth) {
      this.flight = { from: { eye: this.camera.position.clone(), target: this.controls.target.clone() }, to, time, round, start: null };
    } else {
      this.camera.position.copy(to.eye);
      this.controls.target.copy(to.target);
      this.camera.lookAt(to.target);
    }
    this.dirty = true;
  }

  /**
   * Goes to exactly the view from one side, edge or corner of the view cube: `from` is where it looks from, [x, y, z] of -1, 0 and 1, see cube.js. `cars` are the numbers of
   * the first car and the one after the last, where one car or one train of a line-up is picked. `single`: whether one car stands there by itself. Each of these views has one place for all trains, measured from the middle of the
   * two rails: the front and the rear from that end of the train, the sides and the top from the front, or from the middle of what is shorter than the picture. Only who looks at a part of the
   * train further back stays there.
   */
  turnTo(from, { cars = null, single = false, edge = [0.12, 0.05, 0.16, 0.05], smooth = true } = {}) {
    if (!this.box) return;
    const [x, y, z] = from, { aspect } = this.camera, tall = aspect < 0.9, end = x && !y && !z, near = (this.camera.position.z < 0 ? -1 : 1) * 1e-3;
    // Straight down, the train lies across the picture, or along one that is taller than it is wide, with its front below
    const dir = (x || z ? new Vector3(x, y, z) : tall ? new Vector3(-1e-3, 1, 0) : new Vector3(0, 1, near)).normalize();
    const most = x ? (tall ? SIZE.tall : SIZE.long) : y && !z && tall ? 40 : Math.max(22, Math.min(SIZE.long, 36 * aspect)); // metres
    const at = this.flight?.round ? this.flight.to.target.x : this.controls.along;
    let b, parts;
    if (this.yard) { // a line-up is a scene of its own
      const own = cars && this.places.slice(...cars).filter(Boolean);
      b = this.box.clone();
      if (own?.length) { b.makeEmpty(); for (const c of own) b.union(c); }
      b.min.y = Math.min(0, b.min.y);
      if (b.max.x - b.min.x > most) {
        b.min.x = x < 0 ? b.min.x : x > 0 ? b.max.x - most : Math.max(b.min.x, Math.min(b.max.x - most, at - most / 2));
        b.max.x = b.min.x + most;
      }
    } else {
      const [first, last] = this.reaches, picked = cars && !end; // the end of a car within a train cannot be seen
      const long = picked || single ? SIZE.car : most, back = last - long;
      const start = picked ? this.middles[cars[0]] - long / 2 : x < 0 ? first : x > 0 ? back : back < first ? (first + back) / 2 : at > first + long ? Math.min(back, at - long / 2) : first;
      b = standIn(start, start + long);
      if (x && !picked) parts = carsOf(b, x > 0);
      if (end) { b.min.y = -0.35; b.max.y = SIZE.high; parts = [b]; } // the middle of it is that of a train of usual height
    }
    const to = this.#fit(b, dir, edge, { cars: parts }), up = LOWEST - to.eye.y;
    if (up > 0) { to.eye.y += up; to.target.y += up; } // over the baseboard
    this.#go(to, smooth, 0.7, true);
  }

  /**
   * A movement of the view that comes by itself, as part of a sequence such as that of two trains that couple up. It starts from wherever the view is. One that the visitor cuts short
   * ends there, and the next one of the sequence comes all the same. It is left out if the visitor is moving the view just as it is due.
   */
  #lead(to, time) {
    if (this.controls.busy) this.flight = null;
    else this.#go(to, true, time);
  }

  /** The opening view of what is on show: a three-quarter view from the front, car 1 nearest. The camera stands in the same place for every train, seen from the middle of the two rails at its front. */
  home({ consist = false, edge = [0.12, 0.05, 0.16, 0.05], sign, smooth = false } = {}) {
    if (this.yard) { this.#go(this.#scene(), smooth); return; }
    const tall = this.camera.aspect < 0.9, [front] = this.reaches, b = standIn(front, front + (consist ? SIZE.long : SIZE.car)); // the first five cars fill the picture, the rest run on behind them
    const dir = consist
      ? (tall ? new Vector3(-0.9, 0.3, 0.36) : new Vector3(-0.86, 0.2, 0.47))
      : (tall ? new Vector3(-0.88, 0.3, 0.45) : new Vector3(-0.8, 0.22, 0.56));
    // A little above the middle, with the track running on in front of car 1
    const [top, , bottom] = edge;
    this.#go(this.#fit(b, dir.normalize(), consist && !tall ? [top, 0.055, bottom, 0.091] : edge, { sign, low: LOW, cars: carsOf(b), size: !consist }), smooth);
  }

  /** The opening view of a line-up. Where the picture is too narrow for all its fronts, the camera stands further back in the same direction. */
  #scene() {
    const { eye, yaw, pitch, fov, frame } = this.yard.view, level = new Vector3(Math.sin(yaw), 0, Math.cos(yaw)), at = new Vector3(...eye);
    const look = level.clone().multiplyScalar(Math.cos(pitch)).setY(Math.sin(pitch)), side = new Vector3(-level.z, 0, level.x);
    const wide = Math.tan((fov * Math.PI) / 360) * frame, room = Math.tan((this.camera.fov * Math.PI) / 360) * this.camera.aspect;
    if (room < wide) {
      const fronts = this.yard.rows.flatMap((z, k) => [-1.4, 1.4].map((s) => new Vector3(this.yard.fronts[k], 1, z + s).sub(at)));
      const share = (back, v) => v.dot(side) / (v.dot(level) + back); // how far a front is from the middle of the picture, as `wide` and `room` are
      let back = 0;
      while (back < 60 && Math.max(...fronts.map((v) => Math.abs(share(back, v)))) > room * 0.96) back += 0.25;
      at.addScaledVector(level, -back);
    }
    return { eye: at, target: at.clone().addScaledVector(look, 30) };
  }

  /** Moves to the front of one train of a line-up, `i` the number of its first car. */
  face(i, { edge = [0.12, 0.05, 0.16, 0.05], smooth = true } = {}) {
    const b = this.places[i]?.clone();
    if (!b) return;
    b.max.x = b.min.x + 3;
    this.#go(this.#fit(b, new Vector3(-0.92, 0.14, 0.36 * Math.sign(this.yard.sun.z)).normalize(), edge), smooth); // from the side that the line-up opens on
  }

  /** Has the other trains of a line-up fade until they can be seen through, so that train `k` stands out, or brings them back: null. */
  pickOut(k = null, smooth = true) {
    if (!this.yard || k === this.picked) return;
    this.picked = k;
    const to = new Map(k === null ? [[null, 1]] : [[k, 1 - GHOST], [null, GHOST]]);
    if (smooth) this.fade = { from: this.shares, to, start: null };
    else { this.fade = null; this.shares = to; }
    this.dirty = true;
  }

  /** The next step of that. From one train to another, the first one fades as the other comes up. */
  #fade(now) {
    const f = this.fade;
    f.start ??= now;
    const t = Math.min(1, (now - f.start) / (1000 * FADE)), e = t * t * (3 - 2 * t), all = new Set([...f.from.keys(), ...f.to.keys()]);
    all.delete(null);
    this.shares = t === 1 ? f.to : new Map([...all, null].map((k) => [k, (f.from.get(k) ?? 0) * (1 - e) + (f.to.get(k) ?? 0) * e])); // the picture with all of them comes last, and leaves them all in place
    if (t === 1) this.fade = null;
    this.dirty = true;
  }

  /** Moves along to one car of the set, from the same side as now. */
  visit(i, { edge = [0.12, 0.05, 0.16, 0.05], smooth = true } = {}) {
    if (!this.places[i]) return;
    const d = this.camera.position.clone().sub(this.controls.target).normalize();
    d.set(Math.max(-0.5, Math.min(0.5, d.x)), Math.max(0.16, Math.min(0.5, d.y)), d.z < 0 ? -0.8 : 0.8).normalize();
    this.#go(this.#fit(standIn(this.middles[i] - SIZE.car / 2, this.middles[i] + SIZE.car / 2), d, edge), smooth);
  }

  // -------------------------------------------------------------- drawing

  #fly(now) {
    const f = this.flight, soft = (k) => k * k * (3 - 2 * k);
    f.start ??= now;
    const k = Math.min(1, (now - f.start) / (1000 * f.time)), e = soft(k);
    if (f.round && k < 1) this.#orbit(f, e, soft(Math.min(1, Math.max(0, (k - 0.2) / 0.6))));
    else {
      this.camera.position.lerpVectors(f.from.eye, f.to.eye, e);
      this.controls.target.lerpVectors(f.from.target, f.to.target, e);
      this.camera.lookAt(this.controls.target);
    }
    if (k === 1) this.flight = null;
    this.dirty = true;
  }

  /**
   * One step round the train: the direction turns by `e` of the way, the shorter way round, and what it turns round moves by `on`, while the camera is clear of the train.
   * phi is the angle from straight above, less than 0 where the camera has gone over the top and is upside down: it comes back the same way, and the horizon stays level.
   */
  #orbit(f, e, on) {
    const { camera, controls } = this, turned = (theta, phi) => new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), theta).multiply(new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), phi - Math.PI / 2));
    if (!f.arc) {
      const [right, back] = [new Vector3(1, 0, 0), new Vector3(0, 0, 1)].map((v) => v.applyQuaternion(camera.quaternion)), far = Math.max(1, f.from.eye.distanceTo(f.from.target));
      const theta = Math.atan2(-right.z, right.x), phi = Math.atan2(back.x * Math.sin(theta) + back.z * Math.cos(theta), back.y), b = new Spherical().setFromVector3(f.to.eye.clone().sub(f.to.target));
      f.arc = { phi: [phi, b.phi], theta: [theta, theta + Math.atan2(Math.sin(b.theta - theta), Math.cos(b.theta - theta))], far: [far, b.radius], centre: f.from.eye.clone().addScaledVector(back, -far) };
    }
    const { phi, theta, far, centre } = f.arc, between = ([a, b]) => a + (b - a) * e;
    controls.target.lerpVectors(centre, f.to.target, on);
    camera.quaternion.copy(turned(between(theta), between(phi)));
    camera.position.set(0, 0, far[0] * (far[1] / far[0]) ** e).applyQuaternion(camera.quaternion).add(controls.target);
  }

  draw() {
    const b = this.box, c = this.camera;
    if (b) {
      // Keep the camera's depth range tight, so that thin parts do not flicker far away
      const near = Math.min(this.bed.distanceToPoint(c.position), ...(this.yard ? this.places.filter(Boolean) : [b]).map((p) => p.distanceToPoint(c.position))), size = b.max.x - b.min.x;
      c.near = Math.max(CLOSE_BY, near * 0.4);
      this.touching = near < 2 * CLOSE_BY;
      c.far = near + size + 2500;
      c.updateProjectionMatrix();
    }
    if (this.there > 0 && this.there < 1) { this.#lay([[true, this.there], [false, 1 - this.there]]); return; }
    if (this.shares.size > 1) { this.#lay([...this.shares].map(([k, share]) => [k === null, share, k])); return; }
    this.#picture(this.there > 0);
    this.#single();
  }

  /** Puts the second of two trains and its track in the picture, or takes them out of it: then the first one is as it is by itself, with its own buffer stop. In a line-up: all of its trains, or only train `k`. */
  #cast(both, k = null) {
    const { joint, train, more, stop, lamps } = this;
    lamps.forEach((pair, i) => { for (const lamp of pair) lamp.visible = !both === !!i; });
    if (this.yard) for (const car of train.children) car.visible = both || car.userData.row === k;
    if (!joint) return;
    for (const car of train.children) if (this.#moves(car.userData.at)) car.visible = both;
    more.visible = both;
    stop.visible = !both;
  }

  #picture(both, k) {
    this.#cast(both, k);
    if (this.yard && !both && this.alone !== k) { this.alone = k; this.stale[1] = true; }
    this.#follow(+!both);
    this.renderer.shadowMap.needsUpdate = this.stale[+!both];
    this.stale[+!both] = false;
    this.#shoot();
  }

  /**
   * One picture. Where the camera is right at the train, or in it, it is drawn in two goes, first all that is further off and then, over it, what is close by. A single one would either cut
   * open what is in front of the lens, or have too few steps of depth left for the thin parts further off, which would flicker.
   */
  #shoot() {
    const { renderer: r, scene, camera: c, touching } = this, { near, far } = c;
    r.render(scene, c);
    if (!touching) return;
    Object.assign(c, { near: TOUCHING, far: near * 1.0005 }).updateProjectionMatrix();
    r.autoClear = false;
    r.clearDepth();
    r.render(scene, c);
    r.autoClear = true;
    Object.assign(c, { near, far }).updateProjectionMatrix();
  }

  /**
   * A train that fades: one picture with both trains and one with the first alone, laid over one another, so that nothing shines through anything
   * and the shadows fade as well. The same goes for a line-up with one train picked out: one picture with all of them, and one with that train alone.
   * pictures: [[both, share, k]], with how much there is of each, and `both` and `k` as in #cast().
   */
  #lay(pictures) {
    const r = this.renderer, { width, height } = r.domElement;
    if (this.veil?.map.image.width !== width || this.veil.map.image.height !== height) {
      this.#single();
      const map = new FramebufferTexture(width, height), sheet = new ShaderMaterial({
        uniforms: { map: { value: map } },
        vertexShader: 'varying vec2 at; void main() { at = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
        fragmentShader: 'uniform sampler2D map; varying vec2 at; void main() { gl_FragColor = texture2D( map, at ); }', // the colours are ready for the screen
        depthTest: false, depthWrite: false, transparent: true,
        blending: CustomBlending, blendEquation: AddEquation, blendSrc: ConstantAlphaFactor, blendDst: OneMinusConstantAlphaFactor,
      }), scene = new Scene(), all = new Mesh(new PlaneGeometry(2, 2), sheet);
      all.frustumCulled = false;
      scene.add(all);
      this.veil = { map, sheet, scene, all, eye: new OrthographicCamera() };
    }
    const { map, sheet, scene, eye } = this.veil;
    let sum = 0;
    pictures.forEach(([both, share, k], i) => {
      if (i) r.copyFramebufferToTexture(map); // those so far, to be laid over this one
      this.#picture(both, k);
      if (i) {
        sheet.blendAlpha = sum / (sum + share);
        r.autoClear = false;
        r.render(scene, eye);
        r.autoClear = true;
      }
      sum += share;
    });
  }

  /** Lets go of what only a fading train needs. */
  #single() {
    if (!this.veil) return;
    const { map, sheet, all } = this.veil;
    map.dispose(); sheet.dispose(); all.geometry.dispose();
    this.veil = null;
    for (const { shadow } of this.lamps[this.there > 0 ? 1 : 0]) if (shadow.map) { shadow.map.dispose(); shadow.map = null; }
    this.stale[this.there > 0 ? 1 : 0] = true;
  }

  frame(now = 0) {
    requestAnimationFrame(this.frame);
    this.controls.step(now, !!this.flight);
    if (this.change) this.#dawn(now);
    if (this.flight) this.#fly(now);
    if (this.fade) this.#fade(now);
    if (this.roll) this.#roll(now);
    if (this.back && now >= this.back.at) {
      const { edge } = this.back;
      this.back = null;
      this.#lead(this.#along(edge), NEARS);
    }
    if (this.doors.pace || this.doors.at !== (this.doors.open ? OPENING : 0)) this.#slide(now);
    if (this.ends.plan) this.#reach(now);
    if (!this.dirty) return;
    this.dirty = false;
    this.draw();
    this.onLook?.(this.camera);
  }
}
