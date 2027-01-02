"""Checks a textured set against the cars it was made from.
usage: python check.py SOURCE_DIR OUT_DIR [car names]     (SOURCE_DIR: the generator's cars; OUT_DIR: holds full, base and flat)
For every car:
  names    door parts, their pivots, notes and opening clips are exactly as in the source
  picture  every texture coordinate lies inside the picture, nothing is stretched or blurred
  layers   no two different surfaces lie in the same plane on top of each other (they would flicker)
  seated   every part on the roof meets the roof along its whole lower edge, and everything under the floor hangs from something
  through  no seat, floor or door mark sticks out through the side
  displays every display material is there and its coordinates run from 0 to 1
Prints one line per car and the details of anything wrong. Exit code 1 if anything is wrong."""
import sys, os; os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, struct, io
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
from texkit import comps, cast, normals
DT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}; NC = {"VEC4": 4, "VEC3": 3, "VEC2": 2, "SCALAR": 1}
class G:
    def __init__(s, p):
        b = open(p, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]
    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; k = NC[a["type"]]
        return np.frombuffer(s.b, DT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    def tris(s):
        """points in build space (n, 3, 3), material names, coordinates on the picture or None, node names"""
        T, M, U, N = [], [], [], []
        for nd in s.j["nodes"]:
            if "mesh" not in nd: continue
            t = np.array(nd.get("translation", [0, 0, 0]), float)
            for p in s.j["meshes"][nd["mesh"]]["primitives"]:
                a = p["attributes"]; I = s.acc(p["indices"]).ravel() if "indices" in p else np.arange(s.j["accessors"][a["POSITION"]]["count"])
                P = s.acc(a["POSITION"])[I].astype(float) + t; T.append(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).reshape(-1, 3, 3)); m = s.j["materials"][p["material"]]["name"]; k = len(I) // 3
                M += [m] * k; N += [nd["name"]] * k; U.append(s.acc(a["TEXCOORD_0"])[I].reshape(-1, 3, 2).astype(float) if "TEXCOORD_0" in a else np.full((k, 3, 2), np.nan))
        return np.concatenate(T), np.array(M, object), np.concatenate(U), np.array(N, object)
def same_parts(A, B):
    bad = []; a, b = A.j, B.j; strip = lambda n: {k: v for k, v in n.items() if k != "mesh"}
    if [strip(n) for n in a["nodes"]] != [strip(n) for n in b["nodes"]]: bad.append("part names, pivots or notes differ")
    if [q["name"] for q in a.get("animations", [])] != [q["name"] for q in b.get("animations", [])]: bad.append("clip names differ")
    else:
        for p, q in zip(a.get("animations", []), b.get("animations", [])):
            if p["channels"] != q["channels"] or not all(np.allclose(A.acc(s[k]), B.acc(t[k])) for s, t in zip(p["samplers"], q["samplers"]) for k in ("input", "output")): bad.append(f"clip {p['name']} differs")
    return bad
def picture(B, T, M, U):
    bad = []; im = Image.open(io.BytesIO((lambda v: B.b[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])(B.j["bufferViews"][B.j["images"][0]["bufferView"]]))); W = np.array(im.size)
    k = ~np.isnan(U[:, 0, 0]) & ~np.array([m.startswith("display_") for m in M]); u, t = U[k] * W, T[k]; m = M[k]
    if (U[k] < 0).any() or (U[k] > 1).any(): bad.append("coordinates outside the picture")
    k = np.ptp(u, axis=1).max(1) > 1e-3; u, t, m = u[k], t[k], m[k]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; x = e1 / np.linalg.norm(e1, axis=1)[:, None]; n = np.cross(e1, e2); y = np.cross(n, e1); y /= np.linalg.norm(y, axis=1)[:, None]
    E = np.stack([np.stack([(e1 * x).sum(1), (e1 * y).sum(1)], -1), np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], -1)], 1); J = np.linalg.solve(E, np.stack([u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]], 1)); s = np.linalg.svd(J, compute_uv=False); area = np.linalg.norm(n, axis=1) / 2
    # roofs, gutters and carriage ends are stored narrower on purpose (nothing changes along them)
    q = (~np.isin(m, ["roof"])) & (area > 0.02) & (s[:, 1] > 1) & ((s[:, 0] / np.maximum(s[:, 1], 1e-6) > 1.9) | (s[:, 1] < 95))
    for i in np.where(q)[0][:6]: bad.append(f"stretched: {m[i]} at {t[i].mean(0).round(2).tolist()}, {s[i].round().tolist()} px/m")
    return bad, im.size
def layers(T, M):
    n, l = normals(T); d = (n * T[:, 0]).sum(1); f = np.where((d < 0) | ((d == 0) & (n[:, 0] < 0)), -1, 1); n = n * f[:, None]; d = d * f; lo, hi, c = T.min(1), T.max(1), T.mean(1); area = l / 2; out = {}
    key = np.round(n * 50).astype(int) @ np.array([10007, 101, 1]); o = np.argsort(key)
    def inside(p, t, ax):
        a = [i for i in range(3) if i != ax]; P = p[a]; Q = t[:, a]; w = [(Q[(i + 1) % 3] - Q[i])[0] * (P - Q[i])[1] - (Q[(i + 1) % 3] - Q[i])[1] * (P - Q[i])[0] for i in range(3)]; return min(w) > 1e-5 or max(w) < -1e-5
    for i in range(len(T)):
        if area[i] < 2e-4: continue
        k = np.where((np.abs(d - d[i]) < 0.0006) & (M != M[i]) & (lo <= c[i] + 1e-3).all(1) & (hi >= c[i] - 1e-3).all(1))[0]
        for j in k:
            if abs(n[j] @ n[i]) > 0.9999 and inside(c[i], T[j], int(np.argmax(np.abs(n[i])))): out[tuple(sorted((M[i], M[j])))] = tuple(c[i].round(2).tolist())
    return out
def visible(T, p, others):
    """Can the point be seen from outside, from any of 26 directions?"""
    D = np.array([(np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)) for a in np.arange(0, 2 * np.pi, np.pi / 6) for e in (-0.3, 0.25, 0.8)]); return np.isinf(cast(np.repeat(p[None], len(D), 0) + D * 0.004, D, others)).any()
SKIN = ["roof", "stain", "white", "shell"]
def seated(T, M, skin=()):
    bad = []; skip = ("roof", "ceiling", "lining", "lightstrip", "glass", "glass_inner"); up = T[..., 2].min(1) > 3.40; n, _ = normals(T)
    lab = comps(T)
    for k in np.unique(lab[up]):
        g = np.where(lab == k)[0]; P = T[g]
        if P[..., 2].min() < 3.40 or M[g[0]] in skip or np.ptp(P[..., 2]) < 0.02: continue
        z0 = P[..., 2].min(); e = np.concatenate([P[:, [0, 1]], P[:, [1, 2]], P[:, [2, 0]]]); e = e[(e[..., 2] < z0 + 0.03).all(1)]
        if not len(e): continue
        pts = np.concatenate([e[:, 0] * (1 - f) + e[:, 1] * f for f in (0.02, 0.35, 0.65, 0.98)]); o = np.ones(len(T), bool); o[g] = False; c = pts.mean(0); O = pts + (c - pts) * 0.002; O[:, 2] += 0.02
        around = o & (T[..., 2].max(1) < z0 + 0.25) & np.isin(M, [*SKIN, *skin]); below = np.full(len(O), 9.0); top = 9.0 - cast(np.c_[O[:, :2], below], np.array([0, 0, -1.0]), T[around]); gap = pts[:, 2] - np.where(np.isfinite(top), top, -9)
        a, b = P.reshape(-1, 3).min(0) - 0.004, P.reshape(-1, 3).max(0) + 0.004; Q = T[o]; touch = ((Q.min(1) <= b) & (Q.max(1) >= a) & (Q[..., 2].max(1) < z0 + 0.5)[:, None]).all(1).any()
        inside = np.isfinite(cast(O, np.array([0, 0, 1.0]), T[o & np.isin(M, [*SKIN, *skin])])) & ~np.isfinite(top); gap = np.where(inside, 0, gap)      # end tucked under a higher roof
        rest = T[o & ~np.isin(M, [*SKIN, *skin]) & (T[..., 2].max(1) < z0 + 0.25)]; pa, pb = pts.min(0) - 0.004, pts.max(0) + 0.004; on = len(rest) and ((rest.min(1)[:, :2] <= pb[:2]).all(1) & (rest.max(1)[:, :2] >= pa[:2]).all(1) & (np.abs(rest[..., 2].max(1) - z0) < 0.006)).any()
        if on: continue
        if gap.min() > 0.12:                                       # stands on, or hangs from, another part
            if not touch: bad.append(f"{M[g[0]]} at x {c[0]:.2f}, z {z0:.2f} touches nothing")
        elif gap.max() > 0.003: i = int(np.argmax(gap)); bad.append(f"{M[g[0]]} at x {c[0]:.2f}: gap of {min(gap[i], 9) * 1000:.0f} mm under its edge, at y {pts[i, 1]:+.2f}, z {pts[i, 2]:.3f}")
    # under the floor: every connected group of touching parts must reach the floor or a wheel set
    low = T[..., 2].max(1) < 1.02; g = np.where(low)[0]
    if len(g):
        l = lab[g]; ids = np.unique(l); box = {k: (T[g[l == k]].reshape(-1, 3).min(0) - 0.004, T[g[l == k]].reshape(-1, 3).max(0) + 0.004) for k in ids}; ok = {k for k in ids if box[k][1][2] > 0.975 or M[g[l == k][0]] in ("wheel", "bogie")}; rest = [T[~low].reshape(-1, 3).min(0)]
        body = np.where(~low & (T[..., 2].min(1) < 1.1))[0]; B = T[body]
        for k in ids:
            if k in ok: continue
            a, b = box[k]; q = ((B.min(1) <= b) & (B.max(1) >= a)).all(1)
            if q.any(): ok.add(k)
        ch = True
        while ch:
            ch = False
            for k in ids:
                if k in ok: continue
                if any((box[k][0] <= box[j][1]).all() and (box[k][1] >= box[j][0]).all() for j in ok): ok.add(k); ch = True
        for k in ids:
            if k not in ok: c = (box[k][0] + box[k][1]) / 2; bad.append(f"{M[g[l == k][0]]} under the floor at x {c[0]:.2f}, y {c[1]:+.2f}, z {c[2]:.2f} hangs from nothing")
    return bad
def through(T, M, body):
    bad = []; q = np.isin(M, ["seatbase", "seat", "doorfl", "floor", "lining"]); P = T[q]; b = np.isin(M, body)
    for sd in (-1, 1):
        k = (T[q][..., 1] * sd).max(1) > 1.2; pts = P[k]; m = M[q][k]
        if not len(pts): continue
        i = np.argmax(pts[..., 1] * sd, 1); p = pts[np.arange(len(pts)), i] + (pts.mean(1) - pts[np.arange(len(pts)), i]) * 0.01; p[:, 2] = np.clip(p[:, 2], 1.06, None); O = p.copy(); O[:, 1] = sd * 3.0; t = cast(O, np.array([0, -sd, 0.0]), T[b]); s = 3.0 - t; o = np.isfinite(t) & (p[:, 1] * sd > s + 0.001)
        for a in sorted(set(m[o])): bad.append(f"{a} sticks out through the side ({int((m[o] == a).sum())} places)")
    return bad
def one(a):
    name, src, out = a; A = G(f"{src}/{name}.glb"); bad = []; info = ""
    for mode in ("full", "base", "flat"):
        f = f"{out}/{mode}/{name}.glb"
        if not os.path.exists(f): continue
        B = G(f); T, M, U, N = B.tris(); b = same_parts(A, B)
        if mode != "flat": q, size = picture(B, T, M, U); b += q; info += f"{mode} {size[0]}x{size[1]} {os.path.getsize(f) // 1024} KB  "
        disp = {m: U[M == m] for m in set(M) if m.startswith("display_")}
        for m, u in disp.items():
            if abs(u.min()) > 1e-4 or abs(u.max() - 1) > 1e-4: b.append(f"{m}: coordinates don't run from 0 to 1")
        if mode == "full":
            k = np.array(["sticker" not in m for m in M]); L = layers(T[k], M[k]); info += f"{len(T)} triangles  displays: {', '.join(sorted(disp)) or 'none'}  "
            inside = {"floor", "lining", "seat", "seatbase", "gseat", "desk", "toilet", "ceiling", "doorfl", "carpet", "wcwall", "wcdoor", "curtain", "wcsteel", "wcpanel"}
            V = {p: c for p, c in L.items() if not inside & set(p) and visible(T, np.array(c), T)}
            b += [f"{p[0]} and {p[1]} share a plane at {c}" for p, c in V.items()] + seated(T[k], M[k]) + through(T[k], M[k], ["stain", "leaf", *(["white"] if not (M[k] == "stain").any() else []), "green", "ygreen", "red", "livery_stripe", "livery_stripe_2", "livery_stripe_3"])
        bad += [f"[{mode}] {q}" for q in b]
    return f"{name}: {info}" + ("OK" if not bad else f"{len(bad)} to look at\n   " + "\n   ".join(bad)), bool(bad)
def splits(path, least=8.0, run=0.10):
    """Shading edges that start or stop in the middle of a smooth surface: a line between two faces of one material and node where the light breaks at one end and not at the other.
    Connected edges of `run` metres or more with such an end are listed; an edge that runs on to the border of the piece is a real one."""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); bb = b[28 + n:]; out = []
    def acc(i):
        a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]; t = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]; w = {"VEC3": 3, "SCALAR": 1}[a["type"]]
        return np.frombuffer(bb, t, a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    for nd in js["nodes"]:
        G = {}
        for p in js["meshes"][nd["mesh"]]["primitives"] if "mesh" in nd else ():
            m = js["materials"][p["material"]]["name"]
            if "indices" not in p: continue
            i = acc(p["indices"]).ravel(); G.setdefault(m, []).append((acc(p["attributes"]["POSITION"])[i].reshape(-1, 3, 3), acc(p["attributes"]["NORMAL"])[i].reshape(-1, 3, 3)))
        for m, L in G.items():
            T, N = (np.concatenate(q).astype(float) for q in zip(*L)); _, v = np.unique(np.round(T.reshape(-1, 3) * 2000).astype(np.int64), axis=0, return_inverse=True); v = v.reshape(-1, 3); E = {}
            for f in range(len(T)):
                for k in range(3):
                    a, c = (f, k), (f, (k + 1) % 3); a, c = (a, c) if v[a] < v[c] else (c, a); E.setdefault((v[a], v[c]), []).append((a, c))
            H, W = [], []; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12
            for e, q in E.items():
                if len(q) != 2 or abs(fn[q[0][0][0]] @ fn[q[1][0][0]]) < np.cos(np.radians(50)): continue          # more than 50 degrees is an edge of the real thing
                (a, c), (d, h) = q; g = [np.degrees(np.arccos(np.clip(abs(N[x] @ N[y]), 0, 1))) for x, y in ((a, d), (c, h))]
                if max(g) > least: H.append((*(T[a] + T[c]) / 2, np.linalg.norm(T[a] - T[c]), max(g), min(g))); W.append(e)
            H = np.array(H).reshape(-1, 6); W = np.array(W).reshape(-1, 2); left = np.ones(len(H), bool)
            while left.any():
                grp = np.zeros(len(H), bool); grp[np.argmax(left)] = True
                while True:
                    g = left & np.isin(W, W[grp]).any(1)
                    if (g == grp).all(): break
                    grp = g
                left &= ~grp; q = H[grp]
                if (q[:, 5] < 1).any() and q[:, 3].sum() > run: out.append(f"[splits] {m} {nd.get('name', '')}: a shading edge of {q[:, 3].sum():.2f} m that starts or stops in a smooth surface, up to {q[:, 4].max():.0f} degrees, x {q[:, 0].min():.2f} to {q[:, 0].max():.2f}, y {-q[:, 2].max():.2f} to {-q[:, 2].min():.2f}, z {q[:, 1].min():.2f} to {q[:, 1].max():.2f}")
    return out
FAR = [(k, d) for k in ("front", "side", "right") for d in (100, 300)]
def far(path, save=None):
    """Layers that flicker from far away. Draws the car from 100 and 300 m twice, zoomed in: once with a camera whose depth starts at 0.5 m, as in a game
    (24 bit depth: layers closer than about 1 mm at 100 m and 1 cm at 300 m get mixed up), and once with exact depth. The two pictures have to agree, bar single thin lines such as a door rubber."""
    import render_tex as R
    P = R.load(path); bad = []; pics = []
    for kind, d in FAR:
        if kind == "front" and not any(o["name"].startswith("display_front") for o in P): continue
        w = 5.0 if kind == "front" else 24.0; tgt = (0.3, 2.0, 0.0) if kind == "front" else (10.0, 2.0, 0.0); q = d / np.sqrt(1 + 0.06 ** 2 + 0.03 ** 2)
        eye = {"front": (tgt[0] - q, 2.0 + 0.03 * q, 0.06 * q), "side": (tgt[0] - 0.06 * q, 2.0 + 0.03 * q, q), "right": (tgt[0] - 0.06 * q, 2.0 + 0.03 * q, -q)}[kind]
        W, H = (420, 420) if kind == "front" else (1200, 280); fov = 2 * np.degrees(np.arctan(w * H / W / 2 / d)); V = R.look_at(eye, tgt)
        a, b = (np.asarray(R.render(P, W, H, V, R.persp(fov, W / H, n, d + 60), eye, camlight=0.4, ss=2)).astype(int) for n in (0.5, d - 30.0)); m = np.abs(a - b).max(2) > 45
        if save: pics.append(R.Image.fromarray(a.astype("uint8")))
        if m.mean() > 0.001: y, x = np.nonzero(m); bad.append(f"[far] {kind} from {d} m: {m.mean():.2%} of the picture flickers, most of it round ({np.median(x) / W:.2f}, {np.median(y) / H:.2f}) of the picture")
    if save:
        S = R.Image.new("RGB", (max(i.width for i in pics), sum(i.height for i in pics))); y = 0
        for i in pics: S.paste(i, (0, y)); y += i.height
        S.save(save)
    return bad
if __name__ == "__main__":
    src, out, only = sys.argv[1], sys.argv[2], sys.argv[3:]; L = sorted(f[:-4] for f in os.listdir(f"{out}/full") if f.endswith(".glb")); r = False
    with ProcessPoolExecutor(4) as ex:
        for t, b in ex.map(one, [(f, src, out) for f in L if not only or f in only]): print(t, flush=True); r |= b
    for f in L:
        if not only or f in only:
            b = splits(f"{out}/full/{f}.glb"); r |= bool(b); print(f"{f}: shading " + ("OK" if not b else "\n   " + "\n   ".join(b)))
    try:                                                      # needs a display for drawing: run with xvfb-run -a where there is none
        q = {f: far(f"{out}/full/{f}.glb") for f in L if not only or f in only}; r |= any(q.values())
        for f, b in q.items(): print(f"{f}: far views " + ("OK" if not b else "\n   " + "\n   ".join(b)))
    except Exception as e: r = True; print("far views not checked:", e)
    sys.exit(int(r))
