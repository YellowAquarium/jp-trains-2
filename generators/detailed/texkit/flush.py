"""Finishing step: sets thin layers (stripes, displays, window rubbers, lamps) flush with the panel behind them and cuts away
the part of the panel they hide. Two surfaces a few millimetres apart flicker when a car is seen from far away.
usage: python flush.py CAR.glb [...]   (rewrites in place; shape seen from outside, texture and door clips stay the same)"""
import sys, os, json, struct
import numpy as np, shapely
from shapely.geometry import Polygon
LIM, LIFT, UNDER = 0.0125, 0.0003, 0.0002         # deepest gap treated, height left over the panel per layer, overlap kept under the edge (m)
BACK = 0.022                                     # how far behind its painted front the inner face of a door leaf is kept (m)
SKIP = {"glass", "glass_inner", "cabgl", "lining", "ceiling", "floor", "seat", "seatbase", "desk", "lightstrip"}
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)

def load(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def acc(js, bb, i):
    a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]; t = CT[a["componentType"]]; k = NC[a["type"]]
    return np.frombuffer(bb, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
def comps(T):
    """connected pieces (shared corners)"""
    _, ix = np.unique(np.round(T.reshape(-1, 3), 5), axis=0, return_inverse=True); ix = ix.reshape(-1, 3); p = np.arange(ix.max() + 1)
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b, c in ix: p[f(a)] = f(b); p[f(b)] = f(c)
    return np.array([f(a) for a in ix[:, 0]])
def outward(T):
    """unit normals turned away from the middle line of the car, whatever the winding"""
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-12)[:, None]
    c = T.mean(1); m = np.c_[np.clip(c[:, 0], LO + 1.5, HI - 1.5), np.full(len(c), 2.2), np.zeros(len(c))]
    return N * np.where(((c - m) * N).sum(1) < 0, -1, 1)[:, None], A / 2

def work(parts, shift):
    """parts: {key: (material, V)} with V (n, 3, k) corner rows, first three columns the position. Returns new V per key and the counts."""
    keys = [k for k in parts if parts[k][0] not in SKIP and not parts[k][0].startswith("sticker")]
    if not keys: return {}, (0, 0)
    T = np.concatenate([parts[k][1][:, :, :3] for k in keys]).astype(float) + shift; own = np.concatenate([[i] * len(parts[k][1]) for i, k in enumerate(keys)])
    N, A = outward(T); cid = np.zeros(len(T), int); off = 0
    for i in range(len(keys)):
        m = np.where(own == i)[0]
        if len(m): cid[m] = np.unique(comps(T[m]), return_inverse=True)[1] + off; off = cid.max() + 1
    lo, hi = T.min(1), T.max(1); good = A > 1e-8; pairs = []
    for b in np.where(good)[0]:
        n = N[b]; c = np.where(good & (N @ n > 0.995) & (lo <= hi[b] + LIM).all(1) & (hi >= lo[b] - LIM).all(1) & (cid != cid[b]))[0]
        if not len(c): continue
        ax = np.eye(3)[np.argmin(np.abs(n))]; u = np.cross(n, ax); u /= np.linalg.norm(u); w = np.cross(n, u); o = T[b, 0]
        pb = Polygon(np.c_[(T[b] - o) @ u, (T[b] - o) @ w])
        for t in c:
            h = (T[t] - o) @ n
            if h.max() < 1e-4 or h.min() > LIM: continue
            pt = Polygon(np.c_[(T[t] - o) @ u, (T[t] - o) @ w]); x = pb.intersection(pt)
            if x.area < 1e-6: continue
            q = np.array(x.representative_point().coords[0]); p = o + u * q[0] + w * q[1]; d = ((T[t, 0] - p) @ N[t]) / (n @ N[t])
            if 1e-4 < d < LIM: pairs.append((b, t, d, x.area, pt, (o, u, w, n, pb)))
    # only a piece that lies over panels with most of its area is a layer; a body side that passes a few mm in front of a car end is not
    over = {}; own_a = np.bincount(cid, A)
    for b, t, d, a, *_ in pairs: over.setdefault(cid[t], {}).setdefault(t, []).append(a)
    layer = {c for c, v in over.items() if sum(min(sum(x), A[t]) for t, x in v.items()) > 0.5 * own_a[c]}
    pairs = [q for q in pairs if cid[q[1]] in layer]
    if not pairs: return {}, (0, 0)
    # how far each piece stands off the lowest surface behind it, and how many layers lie under it
    back = {}
    for b, t, d, a, *_ in pairs: back.setdefault(cid[t], {}).setdefault(cid[b], []).append((d, a))
    near = {}                                    # the panel right behind each layer, and the gap to it
    for c, v in back.items():
        L = [(sum(a for _, a in q), sorted(q)) for q in v.values()]; top = max(a for a, _ in L); best = None
        for (area, q), b in zip(L, v):
            if area < 0.4 * top: continue
            k = np.cumsum([a for _, a in q]); d = q[int(np.searchsorted(k, k[-1] / 2))][0]
            if best is None or d < best[0]: best = (d, b)
        near[c] = best
    def sink(c, seen=()):
        if c not in near or c in seen: return 0.0
        d, b = near[c]; return d - LIFT + sink(b, seen + (c,))
    down = {c: sink(c) for c in near}
    out = {}; first = np.cumsum([0] + [len(parts[k][1]) for k in keys]); cut = {}
    for b, t, d, a, pt, fr in pairs: cut.setdefault(b, [fr, []])[1].append(pt)
    # direction in which a piece moves: the main axis of the faces that lie over the panel (sides and fronts were lifted along it)
    way = {}
    for b, t, d, a, *_ in pairs: way.setdefault(cid[t], np.zeros(3)); way[cid[t]] += N[t] * a
    n0 = n1 = 0
    for i, k in enumerate(keys):
        V = parts[k][1].astype(float); idx = np.arange(first[i], first[i + 1]); new = []; same = True; groups = {}
        def drop(rows, c):
            """moves a layer back onto its panel"""
            if c not in down: return rows
            v = way[c]; ax = np.argmax(np.abs(v)); f = abs(v[ax]) / np.linalg.norm(v); rows = [z.copy() for z in rows]
            for z in rows: z[:, ax] -= np.sign(v[ax]) * down[c] / max(f, 0.5)
            return rows
        for g, r in zip(idx, V):
            if cid[g] in down: same = False
            if g not in cut: new += drop([r], cid[g]); continue
            # flat triangles of one panel that carry one picture are joined before they are cut, which keeps the number of new triangles low
            (o, u, w, n, pb), L = cut[g]; same = False; n0 += 1; P2 = np.array(pb.exterior.coords)[:3]; flat = np.ptp(r[:, 3:6], axis=0).max() < 1e-4
            nr = np.round(n, 3); C = np.linalg.solve(np.c_[P2, np.ones(3)], r[:, 6:]) if r.shape[1] > 6 else np.zeros((3, 0))
            e0 = np.eye(3)[np.argmin(np.abs(nr))]; U = np.cross(n, e0); U /= np.linalg.norm(U); W = np.cross(n, U); G = np.c_[(T[g]) @ U, (T[g]) @ W]
            C = np.linalg.solve(np.c_[G, np.ones(3)], r[:, 6:]) if r.shape[1] > 6 else C
            key = (cid[g], tuple(nr), round(float(T[g].mean(0) @ n), 3), tuple(np.round(C, 3).ravel()), tuple(np.round(r[0, 3:6], 3))) if flat else ("one", g)
            q = groups.setdefault(key, dict(U=U, W=W, n=n, h=float((T[g] @ n).mean()), tri=[], over=[], area=0, ref=None, c=cid[g]))
            if key[0] != "one" and q["tri"]: G = np.c_[T[g] @ q["U"], T[g] @ q["W"]]
            q["tri"].append(Polygon(G)); a = Polygon(G).area
            if a > q["area"]: q["area"] = a; q["ref"] = (r, G)
            for pt in L:
                X = np.array(pt.exterior.coords)[:-1]; X = o + X[:, :1] * u + X[:, 1:] * w; q["over"].append(Polygon(np.c_[X @ q["U"], X @ q["W"]]))
        for q in groups.values():
            r, G = q["ref"]; M = np.linalg.inv(np.c_[G, np.ones(3)].T); body = shapely.unary_union(q["tri"]) if len(q["tri"]) > 1 else q["tri"][0]
            seen = [g for g in getattr(body.difference(shapely.unary_union(q["over"])), "geoms", [body.difference(shapely.unary_union(q["over"]))]) if g.geom_type == "Polygon" and not g.buffer(-2e-5).is_empty]
            rest = body.intersection(shapely.unary_union(seen).buffer(UNDER, join_style="mitre")) if seen else Polygon(); rows = []; f0 = np.cross(r[1, :3] - r[0, :3], r[2, :3] - r[0, :3])      # what shows, plus a hair under the layer's edge
            for poly in getattr(rest, "geoms", [rest]):
                if poly.geom_type != "Polygon" or poly.is_empty: continue
                for tr in shapely.constrained_delaunay_triangles(poly).geoms:
                    if tr.area < 1e-9: continue
                    x = np.array(tr.exterior.coords)[:3]; z = (M @ np.c_[x, np.ones(3)].T).T @ r
                    if np.cross(z[1, :3] - z[0, :3], z[2, :3] - z[0, :3]) @ f0 < 0: z = z[::-1]
                    z[:, 3:6] /= np.linalg.norm(z[:, 3:6], axis=1)[:, None]; rows.append(z); n1 += 1
            new += drop(rows, q["c"])
            # a door leaf keeps its inner face behind a painted front, so the paint does not show from inside the car
            if parts[k][0] == "leaf":
                hid = body.intersection(shapely.unary_union(q["over"]))
                for poly in getattr(hid, "geoms", [hid]):
                    if poly.geom_type != "Polygon" or poly.area < 0.03: continue
                    for tr in shapely.constrained_delaunay_triangles(poly).geoms:
                        z = (M @ np.c_[np.array(tr.exterior.coords)[:3], np.ones(3)].T).T @ r
                        if np.cross(z[1, :3] - z[0, :3], z[2, :3] - z[0, :3]) @ f0 < 0: z = z[::-1]
                        z[:, :3] -= q["n"] * BACK; new.append(z); n1 += 1
        if not same: out[k] = np.array(new)
    return out, (n0, n1)

def store(path, js, bb, blobs):
    """writes the car again with new contents for some accessors: {number: array}"""
    out = bytearray(); views = []; seen = {}
    def put(data, src):
        while len(out) % 4: out.append(0)
        v = {k: x for k, x in src.items() if k not in ("byteOffset", "byteLength")}; v.update(byteOffset=len(out), byteLength=len(data)); out.extend(data); views.append(v); return len(views) - 1
    for i, a in enumerate(js["accessors"]):
        v = js["bufferViews"][a["bufferView"]]; D = blobs.get(i, None)
        if D is None: D = acc(js, bb, i)
        else:
            a["count"] = len(D); a["componentType"] = {np.dtype(np.float32): 5126, np.dtype(np.uint16): 5123, np.dtype(np.uint32): 5125}[D.dtype]
            if "min" in a: a["min"] = [x.item() for x in D.min(0)]; a["max"] = [x.item() for x in D.max(0)]
        a["bufferView"] = put(np.ascontiguousarray(D).tobytes(), v); a.pop("byteOffset", None)
    for im in js.get("images", []):
        v = js["bufferViews"][im["bufferView"]]; im["bufferView"] = put(bb[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]], v)
    js["bufferViews"] = views; js["buffers"] = [{"byteLength": len(out)}]
    while len(out) % 4: out.append(0)
    js["buffers"][0]["byteLength"] = len(out); j = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(out)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(out), 0x004E4942) + bytes(out))

def flush(path):
    global LO, HI
    js, bb = load(path); names = [m["name"] for m in js["materials"]]; blobs = {}; info = [0, 0]
    LO, HI = 0.0, max(a["max"][0] for m in js["meshes"][:1] for p in m["primitives"] for a in [js["accessors"][p["attributes"]["POSITION"]]] if "max" in a)
    for nd in js["nodes"]:
        if "mesh" not in nd or "sticker" in nd["name"]: continue
        m = js["meshes"][nd["mesh"]]; parts = {}
        for q, p in enumerate(m["primitives"]):
            at = sorted(p["attributes"], key=lambda s: ["POSITION", "NORMAL", "TEXCOORD_0"].index(s)); V = np.concatenate([acc(js, bb, p["attributes"][s]) for s in at], 1)
            I = acc(js, bb, p["indices"]).ravel().astype(int) if "indices" in p else np.arange(len(V)); parts[q] = (names[p["material"]], V[I].reshape(-1, 3, V.shape[1]))
        new, c = work(parts, np.array(nd.get("translation", [0, 0, 0]), float)); info[0] += c[0]; info[1] += c[1]
        for q, V in new.items():
            p = m["primitives"][q]; at = sorted(p["attributes"], key=lambda s: ["POSITION", "NORMAL", "TEXCOORD_0"].index(s)); R, ix = np.unique(np.round(V.reshape(-1, V.shape[2]), 6).astype(np.float32), axis=0, return_inverse=True)
            c0 = 0
            for s in at: k = 2 if s == "TEXCOORD_0" else 3; blobs[p["attributes"][s]] = R[:, c0:c0 + k]; c0 += k
            if "indices" in p: blobs[p["indices"]] = ix.ravel().astype(np.uint16 if len(R) < 65535 else np.uint32)[:, None]
            else: raise ValueError("cars without indices are not handled")
    if blobs: store(path, js, bb, blobs)
    return info
if __name__ == "__main__":
    for f in sys.argv[1:]: a, b = flush(f); print(f"{os.path.basename(f)}: {a} panel triangles cut into {b}")
