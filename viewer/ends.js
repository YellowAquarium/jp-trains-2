// The ends of the track: the bed of stones that slopes away all round, and the buffer stops.
// Axes as in stage.js: x along the track, y up from the rail top, z across. A buffer stop is drawn for the end towards +x, with the face
// that a train would meet at x = 0, and turned round for the other end.
//
// On rails it is the common Japanese kind for sidings and terminal tracks (type 2): old rails, bent and bolted to the running rails,
// with a steel head between them at the height of the couplers, and the black and white sign for the end of the line behind it.
import { BoxGeometry, BufferAttribute, BufferGeometry, Group, Mesh, MeshStandardMaterial, ShapeUtils, Vector2, Vector3 } from 'three';

export const RAIL_HEAD = 0.065; // metres
export const RAIL_FOOT = -0.15; // metres: the underside of the rails

/** Marks what lies under and round the rails and can be taken away from them: the stones, the sleepers and the buffer stops. See setBed() in stage.js. */
export function bedding(part) {
  part.traverse((o) => { if (o.isMesh) o.userData.bedding = true; });
  return part;
}
export const ROOM = 14; // metres between the train and the face of the buffer stop
const LIGHTER = 2.5; // the stones from below, where no lamp shines: how much lighter they are, or they would be lost against the dark backdrop
const BEHIND = { rails: 1.5, stones: 2.3 }; // metres of rail and of level stones behind that face

/** Where rails, sleepers and guideways end, and where the level stones do, for a train from x0 to x1. */
export const lengths = (x0, x1) => ({
  rails: [x0 - ROOM - BEHIND.rails, x1 + ROOM + BEHIND.rails],
  stones: [x0 - ROOM - BEHIND.stones, x1 + ROOM + BEHIND.stones],
});

export const box = (x0, x1, y0, y1, z0, z1, material) => {
  const m = new Mesh(new BoxGeometry(x1 - x0, y1 - y0, z1 - z0), material);
  m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  return m;
};

function shape(points, faces, material, uv) {
  const p = [], t = [];
  for (const f of faces) for (const i of f) { p.push(...points[i]); if (uv) t.push(...uv(points[i])); }
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(new Float32Array(p), 3));
  if (uv) g.setAttribute('uv', new BufferAttribute(new Float32Array(t), 2));
  g.computeVertexNormals();
  return new Mesh(g, material);
}

/** The same for a piece of track that carries on from x, where another one ends, to a train at `to`. */
export const lengthsOn = (x, to) => (to > x
  ? { rails: [x + ROOM + BEHIND.rails, to + ROOM + BEHIND.rails], stones: [x + ROOM + BEHIND.stones, to + ROOM + BEHIND.stones] }
  : { rails: [to - ROOM - BEHIND.rails, x - ROOM - BEHIND.rails], stones: [to - ROOM - BEHIND.stones, x - ROOM - BEHIND.stones] });

/** The bed of stones: level on top from x0 to x1, with a slope all round that runs out at the baseboard, rounded at the corners, and closed from below. */
export function bed(x0, x1, half, top, ground, run, material, texel) {
  const points = [], faces = [], corners = [[x1, half, 0], [x0, half, 1], [x0, -half, 2], [x1, -half, 3]], turns = 6;
  for (const [x, z] of corners) points.push([x, top, z]);
  corners.forEach(([x, z, quarter], c) => {
    const foot = [];
    for (let i = 0; i <= turns; i++) {
      const a = ((quarter + i / turns) * Math.PI) / 2;
      foot.push([x + run * Math.cos(a), ground, z + run * Math.sin(a)]);
    }
    const n = points.push(...foot) - foot.length;
    for (let i = 0; i < turns; i++) faces.push([c, n + i + 1, n + i]);
  });
  const foot = (c, i) => 4 + c * (turns + 1) + i;
  for (let c = 0; c < 4; c++) {
    const d = (c + 1) % 4;
    faces.push([c, d, foot(d, 0)], [c, foot(d, 0), foot(c, turns)]);
  }
  faces.push([0, 2, 1], [0, 3, 2]);
  const uv = ([x, , z]) => [x * texel, z * texel], stones = shape(points, faces, material, uv), rim = points.slice(4), dim = material.clone();
  dim.color.setScalar(LIGHTER);
  stones.add(shape(rim, rim.slice(2).map((_, i) => [0, i + 1, i + 2]), dim, uv));
  return stones;
}

// The section of an old 40 kg rail, left to right and up from its foot, with the middle of its head at 0, 0
const RAIL = [[-0.06, -0.14], [0.06, -0.14], [0.06, -0.128], [0.009, -0.112], [0.009, -0.036], [0.032, -0.03], [0.032, 0], [-0.032, 0], [-0.032, -0.03], [-0.009, -0.036], [-0.009, -0.112], [-0.06, -0.128]];

/** A length of rail along a path of [x, y, z], bent sharply where the path turns. */
function rail(path, material) {
  const at = path.map((p) => new Vector3(...p)), points = [], faces = [], n = RAIL.length;
  at.forEach((p, i) => {
    const into = at[Math.max(1, i)].clone().sub(at[Math.max(1, i) - 1]).normalize();
    const out = at[Math.min(at.length - 1, i + 1)].clone().sub(at[Math.min(at.length - 1, i + 1) - 1]).normalize();
    const cut = into.clone().add(out).normalize(); // the bend is mitred: each corner runs on along the rail to this plane
    const side = new Vector3().crossVectors(into, new Vector3(0, 1, 0)).normalize(), up = new Vector3().crossVectors(side, into);
    for (const [s, h] of RAIL) {
      const q = side.clone().multiplyScalar(s).addScaledVector(up, h);
      points.push(q.addScaledVector(into, -q.dot(cut) / into.dot(cut)).add(p).toArray());
    }
  });
  for (let i = 0; i + 1 < at.length; i++) for (let k = 0; k < n; k++) {
    const a = i * n + k, b = i * n + ((k + 1) % n);
    faces.push([a, a + n, b], [b, a + n, b + n]);
  }
  const end = ShapeUtils.triangulateShape(RAIL.map((p) => new Vector2(...p)), []), last = (at.length - 1) * n;
  for (const [a, b, c] of end) faces.push([a, b, c], [last + a, last + c, last + b]);
  return shape(points, faces, material);
}

/** The sign for the end of the line on its post, facing the train. */
function sign(x, foot, middle, paint) {
  const g = new Group(), s = 0.14, w = 0.128, e = 0.052;
  g.add(box(x, x + 0.035, foot, middle + s + 0.01, -0.018, 0.018, paint.white), box(x - 0.012, x, middle - s, middle + s, -s, s, paint.black));
  for (const a of [-1, 1]) for (const b of [-1, 1]) {
    const f = x - 0.0145, p = [[f, middle, 0], [f, middle + a * w, b * e], [f, middle + a * w, b * w], [f, middle + a * e, b * w]];
    g.add(shape(p, a * b < 0 ? [[0, 1, 2], [0, 2, 3]] : [[0, 2, 1], [0, 3, 2]], paint.white));
  }
  return g;
}

/** Steel built up from old rails: gauge in metres. */
function onRails(gauge, paint) {
  const g = new Group(), beside = gauge / 2 + RAIL_HEAD / 2 - 0.125, { steel, timber } = paint;
  for (const s of [-1, 1]) {
    g.add(
      rail([[-1.9, 0, s * beside], [-1.05, 0, s * beside], [0.33, 0.92, s * 0.26]], steel),
      rail([[1.4, 0, s * beside], [1, 0, s * beside], [0.2, 0.74, s * 0.15]], steel),
    );
    for (const x of [-1.62, -1.3]) g.add(box(x, x + 0.16, -0.12, -0.035, s > 0 ? beside + 0.01 : -beside - 0.115, s > 0 ? beside + 0.115 : -beside - 0.01, timber));
    g.add(box(0.13, 0.19, 0.75, 0.81, s * 0.35 - 0.03, s * 0.35 + 0.03, steel)); // the nut on the bolt through both legs
  }
  g.add(
    box(0, 0.12, 0.65, 0.96, -0.155, 0.155, paint.head),
    box(0.12, 0.34, 0.69, 0.92, -0.11, 0.11, steel),
    box(0.04, 0.4, 0.6, 0.65, -0.21, 0.21, steel),
    box(0.145, 0.175, 0.765, 0.795, -0.36, 0.36, steel), // the bolt
    box(-1.08, -1.05, -0.09, -0.06, -beside, beside, steel), // the tie between their feet
    sign(0.92, -0.2, 1.39, paint),
  );
  return g;
}

/** A plain block for the guideways of the placeholders, from side to side and down to `low`. */
function onGuideway(half, low, high, paint) {
  const g = new Group();
  g.add(box(0.1, 1, low, high, -half, half, paint.concrete), box(0, 0.1, high - 0.42, high - 0.08, -half * 0.55, half * 0.55, paint.steel), sign(0.55, high, high + 0.42, paint));
  return g;
}

/** The buffer stops for a train from x0 to x1: [the one in front, the one behind]. */
export function bufferStops(track, x0, x1, concrete) {
  const paint = {
    concrete,
    steel: new MeshStandardMaterial({ color: 0x34383c, roughness: 0.62, metalness: 0.35 }),
    head: new MeshStandardMaterial({ color: 0x5d6367, roughness: 0.55, metalness: 0.35 }),
    timber: new MeshStandardMaterial({ color: 0xc08a3e, roughness: 0.9 }),
    white: new MeshStandardMaterial({ color: 0xf1f1ec, roughness: 0.7 }),
    black: new MeshStandardMaterial({ color: 0x17191b, roughness: 0.7 }),
  };
  const one = () => {
    if (track.kind === 'beam') return onGuideway(0.4, 0, 0.75, paint);
    if (track.kind === 'slab') return onGuideway(track.half + 0.28, -0.12, 1, paint);
    if (track.kind === 'girder') { // inside the girder, in the way of the tyres
      const g = new Group(), low = track.tyreBottom;
      g.add(box(0, 0.3, low, low + 1.15, -0.62, 0.62, paint.steel));
      return g;
    }
    return onRails(track.gauge, paint);
  };
  const near = one(), far = one();
  far.position.x = x1 + ROOM;
  near.position.x = x0 - ROOM;
  near.rotation.y = Math.PI;
  return [near, far];
}
