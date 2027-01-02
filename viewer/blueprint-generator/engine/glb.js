// Reads a .glb file: every triangle of the car where it stands, with its normals, its place on the picture and its material.
// Metres, as in the file: x along the car from its front, y up, z to the car's left.

const KIND = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const srgb = (c) => 255 * (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055);

export function read(buffer) {
  const head = new DataView(buffer);
  if (buffer.byteLength < 20 || head.getUint32(0, true) !== 0x46546c67) throw new Error('not a .glb file');
  const size = head.getUint32(12, true);
  if (head.getUint32(8, true) > buffer.byteLength) throw new Error('the file is incomplete');
  const json = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, size)));
  return { json, bin: 28 + size, buffer };
}

/** One list of numbers of the file, `wide` to an entry. */
function list({ json, bin, buffer }, index) {
  const a = json.accessors[index], v = json.bufferViews?.[a.bufferView], wide = WIDE[a.type], Kind = KIND[a.componentType];
  if (!v) throw new Error('compressed .glb files cannot be read, please export it without compression');
  const at = bin + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), step = v.byteStride ?? wide * Kind.BYTES_PER_ELEMENT;
  const out = new (a.normalized || Kind === Float32Array ? Float64Array : Uint32Array)(a.count * wide), full = a.normalized ? { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 }[a.componentType] : 1;
  const view = new DataView(buffer), get = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }[a.componentType];
  for (let i = 0; i < a.count; i++) for (let k = 0; k < wide; k++) out[i * wide + k] = view[get](at + i * step + k * Kind.BYTES_PER_ELEMENT, true) / full;
  return out;
}

const times = (A, B) => { const M = new Array(16).fill(0); for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) for (let k = 0; k < 4; k++) M[c * 4 + r] += A[k * 4 + r] * B[c * 4 + k]; return M; };
function own(node) {
  if (node.matrix) return node.matrix;
  const [x, y, z, w] = node.rotation ?? [0, 0, 0, 1], [a, b, c] = node.scale ?? [1, 1, 1], [p, q, r] = node.translation ?? [0, 0, 0];
  return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0, 2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0, p, q, r, 1];
}

/**
 * Between two cars of a set, a tongue runs from the face of each gangway 12 cm into the next car, so that no gap shows on curves, see generators/detailed/texkit/gangways.py.
 * It can't be seen on a train that stands straight, so that it is left out: the car ends at the face. P and M as below. Returns which triangles go, or null.
 */
const FRAME = /gangway|bellows|gasket|hood/i, TONGUE = 0.12;
function tongues(P, M, materials) {
  const own = materials.map((m) => FRAME.test(m.name)), flat = new Set(), of = (t) => [P[t * 9], P[t * 9 + 3], P[t * 9 + 6]], mm = (x) => Math.round(x * 1000);
  let from = Infinity, to = -Infinity;
  for (let t = 0; t < M.length; t++) if (own[M[t]]) { const X = of(t), a = Math.min(...X), b = Math.max(...X); if (b - a < 1e-4) flat.add(mm(a)); from = Math.min(from, a); to = Math.max(to, b); }
  const face = (x, s) => { const at = x + s * TONGUE, near = (v) => [-1, 0, 1].some((e) => flat.has(mm(v) + e)); return near(x) && near(at) ? at : null; }, [front, back] = [face(from, 1), face(to, -1)];
  if (front === null && back === null) return null;
  return (t) => { if (!own[M[t]]) return false; const X = of(t), a = Math.min(...X), b = Math.max(...X); return (front !== null && b < front + 1e-3 && a < front - 1e-3) || (back !== null && a > back - 1e-3 && b > back + 1e-3); };
}

/** The car as flat lists, three corners to a triangle: P points, N normals, U places on the picture (NaN without one), M number of the material, D number of the node. */
export function car(buffer) {
  const file = read(buffer), { json } = file, P = [], N = [], U = [], M = [], D = [];
  if (json.extensionsRequired?.some((e) => /draco|meshopt/i.test(e))) throw new Error('compressed .glb files cannot be read, please export it without compression');
  const materials = (json.materials ?? [{}]).map((m, i) => {
    const p = m.pbrMetallicRoughness ?? {}, f = p.baseColorFactor ?? [1, 1, 1, 1], name = m.name ?? `material_${i}`;
    // A destination display stays blank: what its picture shows is not drawn
    return { name, factor: f, colour: f.slice(0, 3).map(srgb), picture: name.startsWith('display') ? undefined : json.textures?.[p.baseColorTexture?.index]?.source };
  });
  const walk = (i, above) => {
    const node = json.nodes[i], W = times(above, own(node));
    for (const q of json.meshes?.[node.mesh]?.primitives ?? []) {
      if ((q.mode ?? 4) !== 4) continue;
      const p = list(file, q.attributes.POSITION), n = q.attributes.NORMAL === undefined ? null : list(file, q.attributes.NORMAL), u = q.attributes.TEXCOORD_0 === undefined ? null : list(file, q.attributes.TEXCOORD_0);
      const index = q.indices === undefined ? Uint32Array.from({ length: p.length / 3 }, (_, k) => k) : list(file, q.indices), textured = materials[q.material ?? 0].picture !== undefined && u;
      for (let t = 0; t + 2 < index.length; t += 3) {
        const c = [0, 1, 2].map((k) => { const j = index[t + k] * 3; return [0, 1, 2].map((r) => W[r] * p[j] + W[4 + r] * p[j + 1] + W[8 + r] * p[j + 2] + W[12 + r]); });
        const [a, b, d] = c, e = b.map((v, k) => v - a[k]), f = d.map((v, k) => v - a[k]);
        const g = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(...g);
        if (!(l > 1e-10)) continue;
        for (let k = 0; k < 3; k++) {
          P.push(...c[k]);
          let m = g;
          if (n) { const j = index[t + k] * 3; m = [0, 1, 2].map((r) => W[r] * n[j] + W[4 + r] * n[j + 1] + W[8 + r] * n[j + 2]); if (Math.hypot(...m) < 0.1) m = g; }
          const s = Math.hypot(...m); N.push(m[0] / s, m[1] / s, m[2] / s);
          if (textured) U.push(u[index[t + k] * 2], u[index[t + k] * 2 + 1]); else U.push(NaN, NaN);
        }
        M.push(q.material ?? 0); D.push(i);
      }
    }
    for (const k of node.children ?? []) walk(k, W);
  };
  for (const i of json.scenes?.[json.scene ?? 0]?.nodes ?? []) walk(i, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  if (!M.length) throw new Error('there is no shape in this file');
  const goes = tongues(P, M, materials);
  if (goes) {
    const stays = M.map((_, t) => !goes(t)), cut = (list, wide) => { const all = list.filter((_, i) => stays[Math.floor(i / wide)]); list.length = 0; for (const v of all) list.push(v); };
    for (const [list, wide] of [[P, 9], [N, 9], [U, 6], [M, 1], [D, 1]]) cut(list, wide);
  }
  const pictures = {};
  for (const m of materials) {
    if (m.picture === undefined || pictures[m.picture]) continue;
    const image = json.images[m.picture], v = json.bufferViews[image.bufferView];
    if (v) pictures[m.picture] = { type: image.mimeType ?? 'image/png', bytes: new Uint8Array(buffer, file.bin + (v.byteOffset ?? 0), v.byteLength) };
    else m.picture = undefined;
  }
  return { P: Float64Array.from(P), N: Float32Array.from(N), U: Float64Array.from(U), M: Int32Array.from(M), D: Int32Array.from(D), count: M.length, materials, pictures, nodes: json.nodes.map((n) => ({ name: n.name ?? '', door: n.extras?.door })) };
}
