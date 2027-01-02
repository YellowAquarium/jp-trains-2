// A line-up of the showcase: several full trains side by side, each on its own track, under overhead wires. The page fetches this file only
// when one is opened. showcases.json says which trains stand where, app.js puts them together, and stage.js shows them as it shows one train.
//
// Six or eight full trains come to 60 or 80 cars, so here they take far less of the graphics card than a train by itself:
// - each car is melted into a few pieces: the body, the doors that slide each way and the steps that swing each way, every piece once in solid and once in glass. The colour,
//   finish and glow of its materials go into the corners of its triangles, so one car takes about 6 steps to draw instead of 100
// - the pictures on the cars have their full size only on the leading car of each train, and half of it behind that. Phones and tablets have
//   half of either again
// - the files are read a few at a time, and each picture goes to the graphics card at once
import {
  BoxGeometry, Box3, BufferAttribute, BufferGeometry, Color, DoubleSide, FrontSide, Group, InstancedMesh, Matrix3, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, Vector3,
} from 'three';
import { RAIL_FOOT, bed, bedding, box } from './ends.js';
import { buildTrack, speckle } from './stage.js';

const FRONT = 26; // metres of track in front of the trains, besides what every track has behind its end
const WIRE = 5.008, ABOVE = 0.34, DROPS = 5.45; // metres: the contact wire, just on the pantographs; the wire that carries it; from one dropper to the next
const POLES = { first: 27.7, every: 50, top: 8.15, deep: 1.2, beside: 2.6 }; // the frames that the wires hang from, and how far their posts stand from the outer tracks
const GLOW = 8; // the strongest glow that a corner can have
const LAST = ['glass', 'cabgl']; // the glass that is drawn after the rest of it, so that the numbers on a windscreen stay clear of what lies behind

// ---------------------------------------------------------------- melting

/** Adds what the corners know to a material: x: how rough, y: how much like metal, z: whether the picture counts there, w: whether it is seen from the front only; and the glow. */
function cornered(options) {
  const m = new MeshStandardMaterial({ vertexColors: true, side: DoubleSide, roughness: 1, metalness: 1, ...options });
  m.forceSinglePass = true;
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = `attribute vec4 finish;\nattribute vec4 glow;\nvarying vec4 vFinish;\nvarying vec4 vGlow;\n${shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvFinish = finish;\nvGlow = glow;')}`;
    shader.fragmentShader = `varying vec4 vFinish;\nvarying vec4 vGlow;\n${shader.fragmentShader
      .replace('#include <map_fragment>', 'if ( vFinish.w > 0.5 && ! gl_FrontFacing ) discard;\n#ifdef USE_MAP\ndiffuseColor *= mix( vec4( 1.0 ), texture2D( map, vMapUv ), vFinish.z );\n#endif')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFinish.x;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vFinish.y;')
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance = vGlow.rgb * vGlow.a * ${GLOW.toFixed(1)};`)}`;
  };
  return m;
}

/** One shape out of many meshes, where they stand. */
function join(meshes) {
  let corners = 0, count = 0;
  for (const { geometry: g } of meshes) { corners += g.attributes.position.count; count += (g.index ?? g.attributes.position).count; }
  const place = new Float32Array(3 * corners), normal = new Float32Array(3 * corners), uv = new Float32Array(2 * corners), index = new Uint32Array(count);
  const colour = new Uint16Array(4 * corners), finish = new Uint8Array(4 * corners), glow = new Uint8Array(4 * corners);
  const v = new Vector3(), n = new Matrix3();
  let at = 0, to = 0;
  for (const { geometry: { attributes: a, index: order }, material: m, matrixWorld } of meshes) {
    n.getNormalMatrix(matrixWorld);
    const c = [m.color.r, m.color.g, m.color.b, m.opacity].map((s) => Math.round(65535 * s)), light = m.emissiveIntensity, e = m.emissive;
    const f = [m.roughness, m.metalness, m.map ? 1 : 0, m.side === FrontSide ? 1 : 0].map((s) => Math.round(255 * s)), g = [e.r, e.g, e.b, light / GLOW].map((s) => Math.round(255 * Math.min(1, s)));
    for (let i = 0; i < a.position.count; i++) {
      v.fromBufferAttribute(a.position, i).applyMatrix4(matrixWorld).toArray(place, 3 * (at + i));
      v.fromBufferAttribute(a.normal, i).applyMatrix3(n).normalize().toArray(normal, 3 * (at + i));
      if (a.uv) { uv[2 * (at + i)] = a.uv.getX(i); uv[2 * (at + i) + 1] = a.uv.getY(i); }
      colour.set(c, 4 * (at + i)); finish.set(f, 4 * (at + i)); glow.set(g, 4 * (at + i));
    }
    const all = (order ?? a.position).count;
    for (let i = 0; i < all; i++) index[to + i] = at + (order ? order.getX(i) : i);
    at += a.position.count; to += all;
  }
  const g = new BufferGeometry();
  for (const [name, values, size, shares] of [['position', place, 3], ['normal', normal, 3], ['uv', uv, 2], ['color', colour, 4, true], ['finish', finish, 4, true], ['glow', glow, 4, true]]) g.setAttribute(name, new BufferAttribute(values, size, shares));
  g.setIndex(new BufferAttribute(index, 1));
  return g;
}

/**
 * A car in a few pieces, from its file as stage.js reads it: {car, moves}. `slides` are its doors and other moving parts, see moves() in stage.js. Doors that slide alike become one piece, and so do
 * steps that swing alike: those whose hinges lie on one line along the car, on the same side.
 */
function melt(car, slides) {
  car.updateMatrixWorld(true);
  const ways = new Map(), wayOf = new Map(), pieces = new Map(), track = (what, times, values) => ({ what, nose: false, times, values: new Float32Array(values) });
  let map = null;
  for (const name of new Set(slides.map((m) => m.name))) {
    const [slide, turn] = ['position', 'quaternion'].map((what) => slides.find((m) => m.name === name && m.what === what)), home = new Vector3(), tracks = [];
    if (!slide && !turn) continue; // it only stretches, which is not for a line-up
    if (turn) { // it keeps its own pivot
      home.copy(car.getObjectByName(name).position);
      if (!slide && turn.values.every((v, i) => i % 4 === 0 || i % 4 === 3 || Math.abs(v) < 1e-4)) home.x = 0; // a hinge along the car: where on it does not matter
      tracks.push(track('quaternion', turn.times, turn.values));
      if (slide) tracks.push(track('position', slide.times, slide.values));
    } else tracks.push(track('position', slide.times, slide.values.map((x, i) => x - slide.values[i % 3])));
    const key = String([...home, ...tracks.flatMap((t) => [...t.times, ...t.values])].map((x) => Math.round(1000 * x)));
    if (!ways.has(key)) ways.set(key, { name: `way${ways.size}`, home, tracks });
    wayOf.set(name, ways.get(key));
  }
  car.traverse((o) => {
    if (!o.isMesh) return;
    let up = o;
    while (up && !wayOf.has(up.name)) up = up.parent;
    const key = `${up ? wayOf.get(up.name).name : 'body'} ${o.material.transparent ? 'clear' : 'solid'}`;
    pieces.set(key, [...(pieces.get(key) ?? []), o]);
    map ??= o.material.map;
  });
  const whole = new Group(), homes = new Map([...ways.values()].map(({ name, home }) => [name, home])), solid = cornered({ map }), clear = cornered({ map, transparent: true, depthWrite: false }), parts = new Map();
  for (const [key, meshes] of pieces) {
    const [way, kind] = key.split(' ');
    if (!parts.has(way)) parts.set(way, Object.assign(new Group(), { name: way }));
    if (kind === 'clear') meshes.sort((a, b) => LAST.indexOf(a.material.name) - LAST.indexOf(b.material.name));
    const home = homes.get(way), mesh = new Mesh(join(meshes), kind === 'solid' ? solid : clear);
    if (home) { mesh.geometry.translate(-home.x, -home.y, -home.z); parts.get(way).position.copy(home); }
    mesh.castShadow = mesh.receiveShadow = kind === 'solid';
    parts.get(way).add(mesh);
  }
  whole.add(...parts.values());
  return { car: whole, moves: [...ways.values()].flatMap(({ name, tracks }) => tracks.map((t) => ({ name, ...t }))) };
}

// ---------------------------------------------------------------- tracks and wires

/** A straight bar from one point to another. */
function bar(from, to, thick, material) {
  const a = new Vector3(...from), along = new Vector3(...to).sub(a), m = new Mesh(new BoxGeometry(thick, thick, along.length()), material);
  m.position.copy(a).addScaledVector(along, 0.5);
  m.quaternion.setFromUnitVectors(new Vector3(0, 0, 1), along.normalize());
  return m;
}

/** The tracks at `rows`, from side to side, for trains up to `far`, with stones all over and the wires above: {group, ground, reach, bed}. */
function yard(track, rows, far) {
  const all = new Group(), loose = new Group(), low = Math.min(...rows), high = Math.max(...rows), at = new Matrix4();
  let sleepers = null, ground, reach;
  rows.forEach((z, k) => {
    const one = buildTrack(track, -FRONT, far, false, false);
    ({ ground, reach } = one);
    one.group.position.z = z;
    one.group.updateMatrixWorld(true);
    const wood = one.group.children.find((o) => o.isInstancedMesh);
    sleepers ??= new InstancedMesh(wood.geometry, wood.material, rows.length * wood.count);
    for (let i = 0; i < wood.count; i++) { wood.getMatrixAt(i, at); at.elements[14] += z; sleepers.setMatrixAt(k * wood.count + i, at); }
    one.group.remove(wood);
    if (k) { wood.geometry.dispose(); wood.material.dispose(); }
    loose.add(one.group);
  });
  const middle = (low + high) / 2, stones = bed(...reach, (high - low) / 2 + track.gauge / 2 + 0.82, -0.19, ground, 0.6, new MeshStandardMaterial({ map: speckle(104, 158, 512), roughness: 1 }), 0.105);
  stones.position.z = middle;

  const steel = new MeshStandardMaterial({ color: 0x9da1a4, roughness: 0.6, metalness: 0.3 }), dark = new MeshStandardMaterial({ color: 0x2c2e31, roughness: 0.6, metalness: 0.3 });
  const { first, every, top, deep, beside } = POLES, [from, to] = [low - beside, high + beside], wires = new Group(), [x0, x1] = reach;
  for (let x = first; x < x1; x += every) {
    for (const z of [from, to]) loose.add(box(x - 0.15, x + 0.15, RAIL_FOOT, top + 0.1, z - 0.15, z + 0.15, steel), bedding(box(x - 0.15, x + 0.15, ground, RAIL_FOOT, z - 0.15, z + 0.15, steel))); // without the stones they stand as high as the rails
    const n = Math.round((to - from) / 1.1), z = (i) => from + (i * (to - from)) / n;
    for (const s of [-0.25, 0.25]) {
      for (const y of [top, top - deep]) loose.add(bar([x + s, y, from], [x + s, y, to], 0.08, steel));
      for (let i = 0; i < n; i++) loose.add(bar([x + s, i % 2 ? top : top - deep, z(i)], [x + s, i % 2 ? top - deep : top, z(i + 1)], 0.045, steel));
    }
    for (const row of rows) wires.add(bar([x, WIRE + ABOVE, row], [x, top - deep, row], 0.04, dark));
  }
  for (const row of rows) {
    wires.add(bar([x0, WIRE, row], [x1, WIRE, row], 0.016, dark), bar([x0, WIRE + ABOVE, row], [x1, WIRE + ABOVE, row], 0.016, dark));
    for (let x = 7.2 - DROPS * Math.floor((7.2 - x0) / DROPS); x < x1; x += DROPS) wires.add(bar([x, WIRE, row], [x, WIRE + ABOVE, row], 0.012, dark));
  }
  // The wires are one plain grey that shows against the light backdrop as well as the dark one
  const joined = [[loose, cornered({})], [loose, cornered({}), true], [wires, new MeshBasicMaterial({ color: 0x7f878c })]].map(([group, material, under = false]) => {
    group.updateMatrixWorld(true);
    const parts = [];
    group.traverse((o) => { if (o.isMesh && !!o.userData.bedding === under) parts.push(o); });
    const mesh = new Mesh(join(parts), material);
    for (const m of new Set(parts.map((o) => o.material))) m.dispose();
    return mesh;
  });
  for (const o of [stones, sleepers, joined[1]]) bedding(o); // the buffer stops and the lowest part of the posts
  for (const o of [stones, sleepers, joined[0], joined[1]]) o.castShadow = o.receiveShadow = true;
  all.add(stones, sleepers, ...joined); // the wires cast no shadow: it would lie across every train
  return { group: all, ground, reach, bed: new Box3(new Vector3(x0, ground, from), new Vector3(x1, 0, to)) };
}

// ---------------------------------------------------------------- the line-up

/**
 * Where the cars of a line-up stand. show: its entry in showcases.json. sets: for each of its trains {train, livery, set}, with the set as layOut()
 * gives it. Returns {cars, trains, length}: the cars with their track (z) and colours, and for each train the number of its first car.
 */
export function lineUp({ trains, spacing }, sets) {
  const cars = [];
  const all = sets.map(({ train, livery, set }, k) => {
    const first = cars.length, x = trains[k][1];
    cars.push(...set.cars.map((c, i) => ({ ...c, of: train, x: c.x + x, z: k * spacing, colours: livery?.colours ?? null, leads: i === 0 })));
    return { train, livery, first, count: set.cars.length };
  });
  return { cars, trains: all, length: Math.max(...sets.map(({ set }, k) => set.length + trains[k][1])) };
}

/** Whether the opening view stands on the side of the last train, and not of the first. */
const mirrored = ({ trains, spacing, view }) => view.eye[2] > ((trains.length - 1) * spacing) / 2;

/** What stage.js needs to show a line-up in place of a train, see show() there. */
export const scene = (show, { id, trains, spacing, empty = 0, view } = show) => ({
  name: id,
  melt,
  view,
  sun: new Vector3(-0.6, 0.55, mirrored(show) ? 0.45 : -0.45), // from the front, on the side that the view opens on
  rows: trains.map((_, k) => k * spacing), // the tracks, from side to side
  fronts: trains.map(([, x]) => x), // where each train starts
  track: (track, far) => yard(track, [...trains, ...Array(empty)].map((_, k) => (mirrored(show) ? k : k - empty) * spacing), far), // the empty ones lie on that side too
});
