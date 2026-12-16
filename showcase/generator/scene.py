"""Depot lineup showcase of the JP Trains low poly sets."""
import json, struct, sys, os, time, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import raster as R

MODELS = os.environ.get("JPT_MODELS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models", "detailed"))

# ---------------------------------------------------------------- loading
def load_glb(path):
    data = open(path, "rb").read()
    jl, _ = struct.unpack_from("<II", data, 12)
    js = json.loads(data[20:20 + jl])
    binb = data[20 + jl + 8:]
    def acc(i):
        a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        if a["componentType"] == 5126:
            return np.frombuffer(binb, np.float32, a["count"] * n, off).reshape(-1, n)
        dt = {5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        return np.frombuffer(binb, dt, a["count"], off)
    out = []
    def _walk(i, off):
        nd = js["nodes"][i]
        off = off + np.array(nd.get("translation", [0.0, 0.0, 0.0]), np.float64)
        if "mesh" in nd: yield nd["mesh"], off
        for c in nd.get("children", []): yield from _walk(c, off)
    roots = js["scenes"][js.get("scene", 0)]["nodes"] if js.get("scenes") else range(len(js["nodes"]))
    # door leaves are child nodes placed by their translation (closed position)
    for mi, off in [x for r in roots for x in _walk(r, np.zeros(3))]:
        m = js["meshes"][mi]
        for p in m["primitives"]:
            P = acc(p["attributes"]["POSITION"]) + off
            if "indices" in p:
                P = P[acc(p["indices"])]
            mat = js["materials"][p["material"]]
            pbr = mat.get("pbrMetallicRoughness", {})
            bc = pbr.get("baseColorFactor", [1, 1, 1, 1])
            em = mat.get("emissiveFactor")
            out.append(dict(name=mat.get("name", ""), T=np.array(P, np.float64).reshape(-1, 3, 3),
                            col=np.array(em if em else bc[:3], float), alpha=float(bc[3]),
                            kind=1 if em else 0, metal=float(pbr.get("metallicFactor", 0.0))))
    return out


_cache = {}
def train(setname, ncars=None, reverse=False):
    form = json.load(open(f"{MODELS}/{setname}/formation.json"))
    if reverse:   # turn the whole set end for end: last car first, each car turned round, gaps kept between the same cars
        gaps = [c.get("gap", 0.0) for c in form]
        form = [dict(c, flip=not c["flip"], gap=(gaps[len(form) - i] if i else 0.0)) for i, c in enumerate(reversed(form))]
    if ncars: form = form[:ncars]
    parts = []; cur = 0.0
    for c in form:
        L = c.get("length", 20.0)
        x0 = cur + c.get("gap", 0.0)
        key = (setname, c["file"])
        if key not in _cache: _cache[key] = load_glb(f"{MODELS}/{setname}/{c['file']}.glb")
        for o in _cache[key]:
            T = o["T"].copy()
            if c["flip"]:
                T[:, :, 0] = L - T[:, :, 0]; T[:, :, 2] = -T[:, :, 2]
            T[:, :, 0] += x0
            parts.append(dict(o, T=T))
        cur = x0 + L
    return parts, cur


def move(parts, dx=0, dy=0, dz=0):
    return [dict(o, T=o["T"] + np.array([dx, dy, dz])) for o in parts]

# ---------------------------------------------------------------- scenery primitives
def box(x0, x1, y0, y1, z0, z1, bottom=False):
    v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    # index = xi*4 + yi*2 + zi
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    if not bottom: f = [q for q in f if q != (0, 4, 5, 1)]
    T = []
    for a, b, c, d in f:
        T += [[v[a], v[b], v[c]], [v[a], v[c], v[d]]]
    return np.array(T)


def strut(p0, p1, s):
    """Square prism of side s from p0 to p1 (no end caps)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; d /= np.linalg.norm(d)
    a = np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.9 else np.cross(d, [1, 0, 0])
    a /= np.linalg.norm(a); b = np.cross(d, a)
    h = s / 2
    off = [a * h + b * h, -a * h + b * h, -a * h - b * h, a * h - b * h]
    T = []
    for i in range(4):
        q0, q1 = off[i], off[(i + 1) % 4]
        T += [[p0 + q0, p1 + q0, p1 + q1], [p0 + q0, p1 + q1, p0 + q1]]
    return np.array(T)


def lin(rgb255):
    c = np.array(rgb255, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def part(T, col, kind=0, metal=0.0, alpha=1.0):
    return dict(T=np.asarray(T, float).reshape(-1, 3, 3), col=np.asarray(col, float), kind=kind, metal=metal, alpha=alpha, name="scene")


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def digit_tris(ch, xface, yc, zc, h=0.30, w=0.17, t=0.035):
    """7-segment digit on a plane facing -X at x = xface, centred (yc, zc). z grows to the viewer's left
    when looking along +X... we pass the screen-right direction sign via w."""
    T = []
    hw, hh = w / 2, h / 2
    segs = {"a": ((-hw, hh), (hw, hh)), "g": ((-hw, 0), (hw, 0)), "d": ((-hw, -hh), (hw, -hh)),
            "f": ((-hw, 0), (-hw, hh)), "b": ((hw, 0), (hw, hh)), "e": ((-hw, -hh), (-hw, 0)), "c": ((hw, -hh), (hw, 0))}
    for s in SEG[ch]:
        (u0, v0), (u1, v1) = segs[s]
        za, zb = sorted([zc + u0, zc + u1]); ya, yb = sorted([yc + v0, yc + v1])
        T.append(box(xface - 0.01, xface, ya - t / 2, yb + t / 2, za - t / 2, zb + t / 2))
    return np.concatenate(T)

# ---------------------------------------------------------------- depot
GAUGE_NARROW, GAUGE_STD = 1.067, 1.435
SPACING = 4.6
X0, X1 = -260.0, 470.0


def depot(track_gauges, portal_xs, numbers):
    P = []
    ntr = len(track_gauges)
    zmin, zmax = -SPACING * 0.5 - 2.5, (ntr - 1) * SPACING + SPACING * 0.5 + 2.5
    yb = -0.36
    # outer ground (gravel and dirt)
    P.append(part([[[-3000, yb - 0.02, -3000], [3000, yb - 0.02, 3000], [3000, yb - 0.02, -3000]],
                   [[-3000, yb - 0.02, -3000], [-3000, yb - 0.02, 3000], [3000, yb - 0.02, 3000]]], lin((112, 122, 86)), kind=2))
    # ballast field
    P.append(part(box(X0, X1, yb - 0.02, yb, zmin - 4, zmax + 4)[:2] if False else
                  [[[X0, yb, zmin - 4], [X1, yb, zmax + 4], [X1, yb, zmin - 4]], [[X0, yb, zmin - 4], [X0, yb, zmax + 4], [X1, yb, zmax + 4]]],
                  lin((150, 146, 140)), kind=2))
    for k, g in enumerate(track_gauges):
        zc = k * SPACING
        gn = None
        if isinstance(g, (tuple, list)): g, gn = g   # dual gauge: (wide, narrow); the far rail is shared, a third rail lies inside on the near side
        # raised bed (trapezoid prism, sides + top)
        top, bot, ytop = 1.75, 2.35, -0.175
        sec = [(-bot, yb), (-top, ytop), (top, ytop), (bot, yb)]
        T = []
        for i in range(3):
            (za, ya), (zb, ybb) = sec[i], sec[i + 1]
            for xa in np.arange(X0, X1, 20.0):
                xb = xa + 20
                T += [[[xa, ya, zc + za], [xb, ya, zc + za], [xb, ybb, zc + zb]], [[xa, ya, zc + za], [xb, ybb, zc + zb], [xa, ybb, zc + zb]]]
        P.append(part(T, lin((158, 154, 148)), kind=2))
        # sleepers
        sl = []
        hl = 1.2 if g < 1.2 else 1.3
        for x in np.arange(X0 + 0.3, X1, 0.6):
            sl.append(box(x - 0.1, x + 0.1, -0.22, -0.153, zc - hl, zc + hl))
        P.append(part(np.concatenate(sl), lin((150, 147, 140))))
        # rails
        rails = [(-1, zc - g / 2), (1, zc + g / 2)] + ([(-1, zc + g / 2 - gn)] if gn else [])
        for s, zi in rails:
            zo = zi + s * 0.065
            za, zb = sorted([zi, zo]); zm = (za + zb) / 2
            head, web, foot, top_ = [], [], [], []
            for xa in np.arange(X0, X1, 10.0):
                xb = xa + 10
                head.append(box(xa, xb, -0.05, -0.004, za, zb))
                top_.append(box(xa, xb, -0.004, 0.0, za + 0.008, zb - 0.008))
                web.append(box(xa, xb, -0.135, -0.05, zm - 0.008, zm + 0.008))
                foot.append(box(xa, xb, -0.153, -0.135, zm - 0.065, zm + 0.065))
            P.append(part(np.concatenate(head + web + foot), lin((92, 58, 44))))
            P.append(part(np.concatenate(top_), lin((175, 175, 178)), metal=0.8))
    # overhead line
    wire = lin((40, 40, 44))
    steel = lin((150, 152, 155))
    mast = []
    wires = []
    for px in portal_xs:
        for zc in (zmin, zmax):
            mast.append(box(px - 0.15, px + 0.15, yb, 8.0, zc - 0.15, zc + 0.15, bottom=False))
        # truss beam: two chords top and bottom on front and back faces, with diagonals
        for dx in (-0.3, 0.3):
            for y in (7.15, 7.85):
                mast.append(strut((px + dx, y, zmin), (px + dx, y, zmax), 0.08))
            n = int((zmax - zmin) / 0.9)
            zs = np.linspace(zmin, zmax, n + 1)
            for i in range(n):
                y0, y1 = (7.15, 7.85) if i % 2 == 0 else (7.85, 7.15)
                mast.append(strut((px + dx, y0, zs[i]), (px + dx, y1, zs[i + 1]), 0.04))
        for i in range(0, int((zmax - zmin) / 0.9) + 1, 2):
            z = zmin + i * 0.9
            mast.append(strut((px - 0.3, 7.15, z), (px + 0.3, 7.15, z), 0.04))
            mast.append(strut((px - 0.3, 7.85, z), (px + 0.3, 7.85, z), 0.04))
        for k in range(ntr):
            zc = k * SPACING
            # hanger from beam to messenger, steady arm to contact wire
            wires.append(strut((px, 7.15, zc), (px, 6.15, zc), 0.035))
            wires.append(strut((px, 6.15, zc + 0.6), (px, 5.1, zc + 0.15), 0.03))
            # track number board on top of the beam, facing the noses (-X)
            if numbers is not None and px == portal_xs[numbers[0]]:
                bx = px - 0.32
                mast.append(strut((bx + 0.02, 7.85, zc), (bx + 0.02, 8.1, zc), 0.05))
                num = str(numbers[1] + k)
                P.append(part(box(bx - 0.04, bx, 8.1, 8.72, zc - 0.34, zc + 0.34), lin((38, 40, 42))))
                dig = [digit_tris(ch, bx - 0.04, 8.41, zc + (-0.13 if j == 0 else 0.13), w=0.16) for j, ch in enumerate(num)]
                P.append(part(np.concatenate(dig), lin((235, 235, 232))))
    P.append(part(np.concatenate(mast), steel, metal=0.3))
    # wires along each track, messenger with droppers
    for k in range(ntr):
        zc = k * SPACING
        for xa in np.arange(X0, X1, 5.0):
            xb = xa + 5
            wires.append(strut((xa, 5.1, zc + 0.15), (xb, 5.1, zc + 0.15), 0.022))
            wires.append(strut((xa, 6.15, zc + 0.15), (xb, 6.15, zc + 0.15), 0.02))
            wires.append(strut((xa + 2.5, 5.1, zc + 0.15), (xa + 2.5, 6.15, zc + 0.15), 0.008))
    P.append(part(np.concatenate(wires), wire))
    # distant tree line and a few low buildings round the depot
    rng = np.random.default_rng(7)
    trees, sheds = [], []
    for a in np.linspace(0, 2 * np.pi, 260, endpoint=False):
        r = 330 + rng.uniform(-40, 40)
        cx, cz = 200 + r * np.cos(a) * 1.25, 15 + r * np.sin(a)
        w = rng.uniform(14, 26); h = rng.uniform(8, 16)
        trees.append(box(cx - w / 2, cx + w / 2, yb, h, cz - w / 2, cz + w / 2))
    for cx, cz, w, d, h in [(330, 70, 60, 26, 11), (380, -40, 40, 22, 8), (520, 20, 70, 30, 13), (250, 95, 30, 24, 9)]:
        sheds.append(box(cx - w / 2, cx + w / 2, yb, h, cz - d / 2, cz + d / 2))
    P.append(part(np.concatenate(trees), lin((70, 92, 66))))
    P.append(part(np.concatenate(sheds), lin((196, 198, 200))))
    return P

# ---------------------------------------------------------------- render
def render(parts, eye, tgt, fov, W, H, ss, shadow_box, out, L=(-0.55, 0.62, -0.5), exposure=1.0, sunS=8192, skyS=3072, amb=0.95, sun=2.3):
    t0 = time.time()
    op = [o for o in parts if o["alpha"] >= 1]
    gl = [o for o in parts if o["alpha"] < 1]
    V = np.concatenate([o["T"] for o in op])
    cols = np.concatenate([np.repeat(o["col"][None], len(o["T"]), 0) for o in op])
    kinds = np.concatenate([np.full(len(o["T"]), o["kind"], np.int32) for o in op])
    metal = np.concatenate([np.full(len(o["T"]), o["metal"]) for o in op])
    nrm = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
    ln = np.linalg.norm(nrm, axis=1); good = ln > 1e-12
    V, cols, kinds, metal, nrm = V[good], cols[good], kinds[good], metal[good], nrm[good] / ln[good, None]
    print(f"  {len(V)} opaque tris, {sum(len(o['T']) for o in gl)} glass tris", flush=True)
    L = np.array(L, float); L /= np.linalg.norm(L)
    bmin, bmax = np.array(shadow_box[0], float), np.array(shadow_box[1], float)
    sunM = R.light_matrix(L, bmin, bmax)
    sunq = R.depth_map(V, sunM, sunS)
    dirs = []
    for i in range(8):
        a = i * math.pi / 4 + 0.2
        dirs.append((math.cos(a) * 0.75, 1.0, math.sin(a) * 0.75))
    dirs.append((0.05, 1, 0.03))
    skyMs = np.array([R.light_matrix(d, bmin, bmax) for d in dirs])
    skyqs = np.array([R.depth_map(V, M, skyS) for M in skyMs])
    print(f"  shadow maps {time.time()-t0:.0f}s", flush=True)
    Wi, Hi = W * ss, H * ss
    view = R.look_at(eye, tgt); proj = R.persp(fov, W / H, 0.05, 3000)
    M = proj @ view
    sx, sy, q, idx = R.project(V, M, Wi, Hi, near_w=0.05)
    qbuf = np.full((Hi, Wi), -1.0, np.float64)
    idb = np.zeros((Hi, Wi), np.int32)
    R.raster(sx, sy, q, idx.astype(np.int32), Wi, Hi, qbuf, idb)
    print(f"  raster {time.time()-t0:.0f}s", flush=True)
    sky_top = lin((132, 170, 218)) * 1.0
    sky_hor = lin((222, 228, 234)) * 1.05
    sun_col = np.array([1.0, 0.95, 0.86]) * sun
    amb_col = np.array([0.62, 0.68, 0.80]) * amb
    outb = np.zeros((Hi, Wi, 3), np.float32)
    # bias in q units: ortho q range per metre
    def qscale(Mx):
        return abs(Mx[2, :3] @ L)  # not exact; use generic small value
    R.shade(qbuf, idb, np.linalg.inv(view), proj[0, 0], proj[1, 1], Wi, Hi, nrm, cols, kinds, metal,
            sunM, sunS, sunq, 0.04 * np.linalg.norm(sunM[2, :3]), L, sun_col, skyMs, skyS, skyqs, 0.12 * max(np.linalg.norm(m[2, :3]) for m in skyMs), amb_col,
            np.array(eye, float), sky_top, sky_hor, sky_hor * 1.02, 900.0, outb)
    print(f"  shade {time.time()-t0:.0f}s", flush=True)
    # glass
    if gl:
        G = np.concatenate([o["T"] for o in gl])
        gc = np.concatenate([np.repeat(o["col"][None], len(o["T"]), 0) for o in gl])
        ga = np.concatenate([np.full(len(o["T"]), o["alpha"]) for o in gl])
        gn = np.cross(G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]); gl_ = np.linalg.norm(gn, axis=1); ok = gl_ > 1e-12
        G, gc, ga, gn = G[ok], gc[ok], ga[ok], gn[ok] / gl_[ok, None]
        cen = G.mean(1); vd = cen - np.array(eye); dist = np.linalg.norm(vd, axis=1); vd /= dist[:, None]
        flipn = (gn * vd).sum(1) > 0; gn[flipn] *= -1
        cosv = np.clip(-(gn * vd).sum(1), 0, 1)
        ndl = np.clip(gn @ L, 0, None)
        light = amb_col[None] * 0.8 + sun_col[None] * ndl[:, None] * 0.5
        rd = vd - 2 * (vd * gn).sum(1)[:, None] * gn
        sky_ref = np.where(rd[:, 1:2] > 0, sky_hor + (sky_top - sky_hor) * np.clip(rd[:, 1:2], 0, 1) ** 0.55, lin((120, 116, 110)) * 0.6)
        fres = 0.05 + 0.6 * (1 - cosv) ** 5
        rgb = gc * light + (fres[:, None] * sky_ref * 0.9) / ga[:, None]
        fg = 1 - np.exp(-dist / 900.0)
        rgb = rgb * (1 - fg[:, None]) + sky_hor * 1.02 * fg[:, None]
        rgba = np.concatenate([rgb, ga[:, None]], 1)
        order = np.argsort(-dist)
        G, rgba = G[order], rgba[order]
        gx, gy, gq, gidx = R.project(G, M, Wi, Hi, near_w=0.05)
        R.raster_glass(gx, gy, gq, np.ascontiguousarray(rgba[gidx]), Wi, Hi, qbuf, outb)
    img = outb.reshape(H, ss, W, ss, 3).mean((1, 3)) * exposure
    img = 1 - np.exp(-img * 1.15)  # soft shoulder
    img = np.where(img <= 0.0031308, img * 12.92, 1.055 * np.clip(img, 0, None) ** (1 / 2.4) - 0.055)
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
    print(f"  saved {out} {time.time()-t0:.0f}s", flush=True)
