"""Makes the baked version of finished cars from the raw one.

    python bake.py                              every set in models/detailed
    python bake.py e231-1000 e259               these sets
    python bake.py path/to/car.glb              one car
    python bake.py --again                      also cars that haven't changed since the last run

The raw cars stay as they are. The results go to models/baked/<set>/, with the same file names and a formation.json.

A raw car keeps its fine lines in a texture and has doors, noses and gangways that move as on the real train. Not every program can
use that. The baked car has the same shape and interior, but:
  - no texture: the lines of the texture become part of the shape, cut level into their panel, each with a plain colour;
  - doors that only slide, straight along the car. Noses, gangways and other moving parts stand still, closed.
Printing that is too small to cut out, such as lettering and dots, is left out. A pattern of small holes becomes one plain area.

Everything is read from the car itself: which part of the texture lies on which panel, and where its colours change. Nothing has to be
set for a train. Each car is checked at the end; report.txt has a line for each, and overview_<set>.jpg shows every car with its original.

Needs Python 3.10 or newer with numpy, pillow and scipy:  python -m pip install numpy pillow scipy
"""
import argparse, hashlib, io, json, math, os, re, shutil, struct, subprocess, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.isdir(os.path.join(HERE, "python", "packages")): sys.path.insert(0, os.path.join(HERE, "python", "packages"))      # put there by the Windows starter
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")      # several cars run side by side instead
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from scipy import ndimage as nd
except ImportError as e:
    sys.exit(f"Something is missing: {e.name}. Type this, press Enter, and start again:\n\n    python -m pip install numpy pillow scipy\n")
Image.MAX_IMAGE_PIXELS = None
VERSION = 1                                        # raised when the results change, so that every car is made again

# ---------------------------------------------------------------- settings
FINE = 0.90              # how far a traced outline may stray from the texture, in its pixels
SAME = 15                # colours closer than this (0 to 255) count as one
DOT = 0.095              # metres: anything smaller both ways is a dot, a letter or a hole
SPECK = 0.035            # metres: single dots smaller than this are left out
EDGE = 0.011             # metres: a line thinner than this between two different colours only shades their edge, and is left out
MOST = 21000             # triangles: a car that comes out with more is traced again, more coarsely (one that starts out with many may have 10000 on top)
RUNNING = ("wheel", "bogie")                       # these keep one colour and one name each, so that a program can turn or swap a whole bogie
CLEAR = ("glass", "glass_inner", "cabgl")
LOOKS = 1.0              # percent: a car that differs more than this from the raw one in the pictures needs a look
INSET = 0.008            # metres: a door that stands level with the wall goes in this far
SHUT, OPEN = 2.5, 2.0                              # seconds that the doors take

# ---------------------------------------------------------------- .glb files
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class Car:
    """A .glb file: js (its description), get(i) (one of its lists of numbers), picture (RGBA, or None)"""
    def __init__(s, path):
        b = open(path, "rb").read()
        if b[:4] != b"glTF": raise ValueError("not a .glb file")
        if len(b) < struct.unpack("<I", b[8:12])[0]: raise ValueError("the file is incomplete: part of it is missing")
        n = struct.unpack("<I", b[12:16])[0]; s.js = json.loads(b[20:20 + n]); s.bin = b[28 + n:]; s.path = path; s.size = len(b)
    def get(s, i):
        a = s.js["accessors"][i]; v = s.js["bufferViews"][a["bufferView"]]; k = WIDE[a["type"]]; t = np.dtype(KIND[a["componentType"]]); at = v.get("byteOffset", 0) + a.get("byteOffset", 0); step = v.get("byteStride", 0)
        if step and step != k * t.itemsize: r = np.lib.stride_tricks.as_strided(np.frombuffer(s.bin, "u1")[at:], (a["count"], k * t.itemsize), (step, 1)); return np.frombuffer(r.tobytes(), t).reshape(-1, k)
        return np.frombuffer(s.bin, t, a["count"] * k, at).reshape(-1, k)
    def picture(s, texture):
        im = s.js["images"][s.js["textures"][texture]["source"]]; v = s.js["bufferViews"][im["bufferView"]]; at = v.get("byteOffset", 0)
        return np.asarray(Image.open(io.BytesIO(s.bin[at:at + v["byteLength"]])).convert("RGBA"))
def places(js):
    """where every node stands: {node: 4 x 4 matrix}"""
    W = {}
    def walk(i, M):
        n = js["nodes"][i]; L = np.eye(4)
        if "matrix" in n: L = np.array(n["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = n.get("rotation", (0, 0, 0, 1)); L[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1)))
            L[:3, 3] = n.get("translation", (0, 0, 0))
        W[i] = M @ L
        for c in n.get("children", ()): walk(c, W[i])
    for i in js["scenes"][js.get("scene", 0)]["nodes"]: walk(i, np.eye(4))
    return W
def is_door(n): return "door" in n.get("extras", {})

lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)

class Parts:
    """All triangles of a car: P (n, 3, 3) points where they stand, N normals, uv places on the picture (or nan), m number of the material, node"""
    def __init__(s, car):
        js = car.js; W = places(js); P, N, U, m, k = [], [], [], [], []
        for i, n in enumerate(js["nodes"]):
            if "mesh" not in n or i not in W: continue
            M = W[i]; R = np.linalg.inv(M[:3, :3]).T
            for q in js["meshes"][n["mesh"]]["primitives"]:
                if q.get("mode", 4) != 4: continue
                a = q["attributes"]; p = car.get(a["POSITION"]).astype(float); I = car.get(q["indices"]).ravel().astype(int) if "indices" in q else np.arange(len(p))
                if not len(I): continue
                v = car.get(a["NORMAL"]).astype(float) if "NORMAL" in a else np.zeros_like(p); P.append((p[I] @ M[:3, :3].T + M[:3, 3]).reshape(-1, 3, 3)); N.append((v[I] @ R.T).reshape(-1, 3, 3)); c = len(I) // 3
                U.append(car.get(a["TEXCOORD_0"])[I].astype(float).reshape(-1, 3, 2) if "TEXCOORD_0" in a else np.full((c, 3, 2), np.nan)); m += [q.get("material", 0)] * c; k += [i] * c
        if not P: raise ValueError("there is no shape in this file")
        s.P, s.N, s.U, s.m, s.node = np.concatenate(P), np.concatenate(N), np.concatenate(U), np.array(m), np.array(k)
        f = np.cross(s.P[:, 1] - s.P[:, 0], s.P[:, 2] - s.P[:, 0]); bad = np.linalg.norm(s.N, axis=2).min(1) < .1; s.N[bad] = (f / np.maximum(np.linalg.norm(f, axis=1), 1e-15)[:, None])[bad][:, None]; s.N /= np.linalg.norm(s.N, axis=2)[..., None]

# ---------------------------------------------------------------- reading the texture
def bare(C, inside): near = nd.distance_transform_edt(~inside, return_distances=False, return_indices=True); return C[near[0], near[1]].astype(np.float32)      # past the panel's edge its last colour goes on
def tidy(C, inside):
    """C (h, w, 4) colours 0 to 255: every pixel that only mixes two neighbours, as along the edge of a line, takes the colour of the nearer one"""
    C = bare(C, inside)
    for _ in range(2):
        best = np.zeros(C.shape[:2], np.float32); new = C.copy()
        for ax in (0, 1):
            a, b = np.roll(C, 1, ax), np.roll(C, -1, ax); e = [slice(None)] * 2
            e[ax] = 0; a[tuple(e)] = C[tuple(e)]; e[ax] = -1; b[tuple(e)] = C[tuple(e)]
            d = b - a; D = np.abs(d).max(2); t = ((C - a) * d).sum(2) / np.maximum((d * d).sum(2), 1e-6); off = np.abs(C - a - t[..., None] * d).max(2)
            k = (D > SAME * .8) & (t > .03) & (t < .97) & (off < .16 * D + 4) & (D > best); best[k] = D[k]; new[k] = np.where(t[..., None] < .5, a, b)[k]
        C = new
    return C
def colours(C, tol=SAME):
    """numbers the colours of C, those that hardly differ together: (numbers (h, w), list of colours). The first is the commonest"""
    q = np.round(C).clip(0, 255).astype(np.uint32); key = q[..., 0] | q[..., 1] << 8 | q[..., 2] << 16 | q[..., 3] << 24; u, inv, n = np.unique(key, return_inverse=True, return_counts=True); K = np.stack([u >> s & 255 for s in (0, 8, 16, 24)], 1).astype(float); own = np.zeros(len(u), int); L = []
    for i in np.argsort(-n):
        for j, c in enumerate(L):
            if np.abs(K[i] - c).max() <= tol: own[i] = j; break
        else: own[i] = len(L); L.append(K[i])
    return own[inv].reshape(C.shape[:2]), L
CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
def fill(L, gone):
    """the pixels `gone` take the number of the nearest that stays"""
    if not gone.any() or gone.all(): return L
    i = nd.distance_transform_edt(gone, return_distances=False, return_indices=True); return L[i[0], i[1]]
def pieces(L):
    """connected areas of one number: (numbers of the areas, their boxes, how many pixels each has, the number each has)"""
    A = np.zeros(L.shape, int); n = 0
    for v in np.unique(L): a, c = nd.label(L == v, CROSS); A[a > 0] = a[a > 0] + n; n += c
    B = nd.find_objects(A); size = np.bincount(A.ravel(), minlength=n + 1)[1:]; val = np.array([L[b][A[b] == i + 1][0] for i, b in enumerate(B)]); return A, B, size, val
def boxes(B, su, sv): return np.array([(b[1].stop - b[1].start) / su for b in B]), np.array([(b[0].stop - b[0].start) / sv for b in B])
def plain(L, K, C, su, sv):
    """Patterns of small dots, such as the holes of a grille, become one area each, in the colour that they have from far away. Lettering goes. su, sv: pixels per metre"""
    A, B, size, val = pieces(L); wide, high = boxes(B, su, sv); h, w = L.shape; edge = np.array([b[0].start == 0 or b[1].start == 0 or b[0].stop == h or b[1].stop == w for b in B]); small = (wide < DOT) & (high < DOT) & ~edge; dot = small & (size >= 5)
    if dot.sum() < 5: return L, K
    M = dot[A - 1]; r = [max(1, int(round(.024 * s))) for s in (sv, su)]; box = np.ones((2 * r[0] + 1, 2 * r[1] + 1), bool); G, n = nd.label(nd.binary_dilation(M, box)); gone = np.zeros(L.shape, bool)
    cy, cx = (np.array([(b[a].start + b[a].stop) / 2 for b in B]) for a in (0, 1)); own = np.array([G[A == i + 1][0] if dot[i] else 0 for i in range(len(B))])
    for g, b in enumerate(nd.find_objects(G), 1):
        k = np.where(own == g)[0]
        if len(k) < 5: continue
        rows = 1 + (np.diff(np.sort(cy[k]) / sv) > .02).sum(); cols = 1 + (np.diff(np.sort(cx[k]) / su) > .02).sum()
        alike = size[k].std() < .4 * size[k].mean() and np.bincount(val[k]).max() > .8 * len(k); long = np.sort([(b[0].stop - b[0].start) / sv, (b[1].stop - b[1].start) / su])
        if long[0] < .17 and long[1] > 1.6 * long[0] and not alike: gone |= small[A - 1] & (G == g)      # a line of letters
        elif len(k) >= 7 and rows > 1 and cols > 1 and len(k) > 1.4 * max(rows, cols):
            b = tuple(slice(max(0, q.start - 4 * p), q.stop + 4 * p) for q, p in zip(b, r)); more = [i for i in np.unique(A[b][nd.binary_dilation(G[b] == g, box)]) - 1 if val[i] in val[k] and not edge[i] and min(wide[i], high[i]) < DOT * 2 and max(wide[i], high[i]) < .4 and size[i] < .35 * wide[i] * su * high[i] * sv + np.median(size[k]) * 6]
            Q = np.pad((M[b] & (G[b] == g)) | np.isin(A[b] - 1, more), [(p, p) for p in r]); Q = nd.binary_fill_holes(nd.binary_erosion(nd.binary_dilation(Q, box), box))[r[0]:-r[0], r[1]:-r[1]]
            ys, xs = np.where(Q); full = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            if Q[full].mean() > .86: Q[full] = True
            c = srgb(lin(C[b][Q] / 255).mean(0)) * 255; c[3] = C[b][Q][:, 3].mean(); j = next((j for j, q in enumerate(K) if np.abs(q - c).max() <= SAME), None)
            if j is None: j = len(K); K.append(c)
            L[b][Q] = j
    return fill(L, gone), K
def runs(A):
    """for every pixel of A: how long the stretch of its number is along the row, and which pixels (flat index, -1 for none) stand before and after it"""
    h, w = A.shape; new = np.ones((h, w), bool); new[:, 1:] = A[:, 1:] != A[:, :-1]; a = np.flatnonzero(new); b = np.r_[a[1:], h * w]; k = np.cumsum(new.ravel()) - 1
    return (b - a)[k].reshape(h, w), np.where(a % w == 0, -1, a - 1)[k].reshape(h, w), np.where(b % w == 0, -1, b)[k].reshape(h, w)
def clean(L, inside, su, sv, col):
    """takes out specks, and lines that only shade the edge between two other areas or, faintly, that of the panel. col: the colour of each number"""
    def specks(L): A, B, size, val = pieces(L); wide, high = boxes(B, su, sv); k = (size < (5 if L.shape[1] > 1 else 1)) | (np.maximum(wide, high) < SPECK); return fill(L, k[A - 1]) if k.any() else L
    n = np.bincount(L.ravel()); L = L.copy()         # a thin slanting line whose pixels only touch at their corners gets joined up
    for a, b, c, d in ((L[:-1, :-1], L[1:, 1:], L[:-1, 1:], L[1:, :-1]), (L[:-1, 1:], L[1:, :-1], L[:-1, :-1], L[1:, 1:])): k = (a == b) & (n[c] > n[a]) & (n[d] > n[a]); c[k] = a[k]
    L = specks(L); h, w = L.shape; O = nd.label(np.pad(~inside, 1, constant_values=True))[0]; hole = nd.binary_dilation((~inside) & (O[1:-1, 1:-1] != O[0, 0]), np.ones((3, 3), bool), 3)
    for _ in range(12):                            # the thinnest go first; what lay beside them may stay
        A, B, size, val = pieces(L); I = np.where(inside, A, 0); thick = np.full(len(B) + 1, np.inf); a, b0, b1 = runs(I); c, d0, d1 = (x.T for x in runs(I.T)); d0, d1 = (np.where(x < 0, -1, x % h * w + x // h) for x in (d0, d1))
        side = a / su <= c / sv; width = np.where(side, a / su, c / sv); before, after = np.where(side, b0, d0), np.where(side, b1, d1)
        for i, b in enumerate(B):
            q = I[b] == i + 1
            if q.any(): thick[i + 1] = np.percentile(width[b][q], 85) + i * 1e-8      # of two alike side by side only one goes
        slim = thick <= EDGE + 1 / max(su, sv)
        if not slim[1:].any(): break
        near = lambda x: np.where(x < 0, 0, I.ravel()[x]); m, n = near(before), near(after); lab = np.r_[-1, val]; shades = slim[I] & (I > 0) & (lab[m] != lab[n])
        weight = np.where(slim, 0, np.r_[-1, size]); weight[0] = -1; to = np.where(weight[m] >= weight[n], m, n); first = np.minimum(np.where(m > 0, thick[m], np.inf), np.where(n > 0, thick[n], np.inf)) < thick[I] - 1e-9; rim = ((m == 0) | (n == 0)) & (L > 0); go = shades & np.where(rim, (to > 0) & (hole | (np.abs(col[lab[I]] - col[lab[to]]).max(-1) < 60)), (weight[to] > 0) & ~(first & (slim[m] | slim[n])))
        for i in np.where(slim)[0]:
            if i == 0: continue
            b = B[i - 1]; q = I[b] == i
            if b[0].stop - b[0].start < .5 * h and b[1].stop - b[1].start < .5 * w: go[b] &= ~(q & rim[b] & ~hole[b])      # a short line at the panel's edge belongs to something that goes on in the next panel
            f = go[b][q].mean() if q.any() else 0
            if 0 < f < .12: go[b] &= ~q
        if not go.any(): break
        L = np.where(go, lab[to], L); L = specks(L)
    for _ in range(3):                             # spurs one pixel wide on something wider
        A, B, size, val = pieces(L); two = np.ones((2, 2), bool); core = np.zeros(L.shape, bool)
        for v in np.unique(L): core |= nd.binary_opening(np.pad(L == v, 2, mode="edge"), two)[2:-2, 2:-2]
        share = np.bincount(A.ravel(), core.ravel(), len(B) + 1) / np.maximum(np.bincount(A.ravel(), minlength=len(B) + 1), 1); go = ~core & (share[A] > .5); G, k = nd.label(go, np.ones((3, 3), bool))
        for i, b in enumerate(nd.find_objects(G)):     # but a thin line across one area stays
            y, x = b[0].stop - b[0].start, b[1].stop - b[1].start; big = tuple(slice(max(0, q.start - 1), q.stop + 1) for q in b); me = G[big] == i + 1
            if nd.label(nd.binary_dilation(me, np.ones((3, 3), bool)) & core[big] & (L[big] == L[big][me][0]), np.ones((3, 3), bool))[1] > 1: go[big] &= ~me; continue      # and so does what joins two parts of it
            if max(x, y) > 8:
                r, c = np.where(G[b] == i + 1); r, c = r + b[0].start, c + b[1].start; dy, dx = (1, 0) if x > y else (0, 1); m = (r >= dy) & (c >= dx) & (r + dy < h) & (c + dx < w); r, c = r[m], c[m]
                if len(r) and (L[r - dy, c - dx] == L[r + dy, c + dx]).mean() > .7: go[b] &= G[b] != i + 1
        if not go.any(): break
        L = fill(L, go)
    return specks(L)
def outlines(L, tol):
    """The borders between the numbers of L, as lines (x0, y0, x1, y1, number to the left, number to the right) in pixels with y0 <= y1.
    Areas that touch share the same border, so nothing gapes or overlaps."""
    h, w = L.shape; V = np.zeros((h + 1, w + 1), bool); H = np.zeros((h + 1, w + 1), bool)      # V[y, x]: border from (x, y) down to (x, y + 1); H[y, x]: from (x, y) to (x + 1, y)
    V[:h, 1:w] = L[:, 1:] != L[:, :-1]; H[1:h, :w] = L[1:] != L[:-1]; up = np.roll(V, 1, 0); up[0] = False; left = np.roll(H, 1, 1); left[:, 0] = False; deg = V.astype(int) + H + up + left
    J = (deg != 2) & (deg > 0); used = set(); out = []
    def nexts(x, y): return [(a, b, k) for a, b, k, ok in ((x, y + 1, (0, x, y), V[y, x]), (x + 1, y, (1, x, y), H[y, x]), (x, y - 1, (0, x, y - 1), y and V[y - 1, x]), (x - 1, y, (1, x - 1, y), x and H[y, x - 1])) if ok and k not in used]
    def walk(x, y, a, b, k):
        c = [(x, y)]
        while True:
            used.add(k); c.append((a, b))
            if J[b, a]: break
            q = nexts(a, b)
            if not q: break
            a, b, k = q[0]
        return c
    for y, x in np.argwhere(J):
        for a, b, k in nexts(x, y):
            if k not in used: out.append(walk(x, y, a, b, k))
    for E, d in ((V, 0), (H, 1)):
        for y, x in np.argwhere(E):
            if (d, x, y) not in used: out.append(walk(x, y, *((x, y + 1) if d == 0 else (x + 1, y)), (d, x, y)))
    S = []
    for c in out:
        (x, y), (a, b) = c[0], c[1]; p, q = (L[min(y, b), x], L[min(y, b), x - 1]) if a == x else (L[y - 1, min(x, a)], L[y, min(x, a)])      # what lies on the two sides of the first step
        if b < y or a < x: p, q = q, p
        c = thin(np.array(c, float), tol); s = np.c_[c[:-1], c[1:], np.full((len(c) - 1, 2), (q, p))]; f = (s[:, 1] > s[:, 3]) | ((s[:, 1] == s[:, 3]) & (s[:, 0] > s[:, 2])); S.append(np.where(f[:, None], s[:, [2, 3, 0, 1, 5, 4]], s))
    return np.concatenate(S) if S else np.zeros((0, 6))
def thin(c, tol):
    """a chain with only the points that it needs"""
    tol = min(tol, .03 * np.ptp(c, axis=0).max() + .1)
    ring = len(c) > 3 and (c[0] == c[-1]).all()
    if ring: x, y = c.T; tol = min(tol, .6 * abs((x[:-1] * y[1:] - x[1:] * y[:-1]).sum() / 2) / np.abs(np.diff(c, axis=0)).sum())      # no more than 0.3 of its thickness, or a thin line would close up
    if ring: t = np.abs((c[0] - c[-2]) - (c[1] - c[0])).max() > 0; i = next((i for i in range(1, len(c) - 1) if np.abs((c[i] - c[i - 1]) - (c[i + 1] - c[i])).max() > 0), 0) if not t else 0; c = np.r_[c[i:-1], c[:i + 1]]
    k = np.r_[True, np.abs((c[1:-1] - c[:-2]) - (c[2:] - c[1:-1])).max(1) > 1e-9, True] if len(c) > 2 else np.ones(len(c), bool); c = c[k]
    if len(c) > 3:                                 # a slope or curve is a staircase of pixels: it goes through the middle of the short steps
        d = np.abs(np.diff(c, axis=0)).sum(1); short = d < min(6, .12 * np.ptp(c, axis=0).max()); mid = (c[1:] + c[:-1]) / 2; o = [c[0]]
        for i in range(len(d)):
            if i and not (short[i - 1] or short[i]): o.append(c[i])
            if short[i]: o.append(mid[i])
            elif i and short[i - 1]: o.append(c[i] + (c[i + 1] - c[i]) / d[i])
            if not short[i] and i + 1 < len(d) and short[i + 1]: o.append(c[i + 1] - (c[i + 1] - c[i]) / d[i])
        c = np.array(o + ([o[0]] if ring else [c[-1]])); c = c[np.r_[True, np.abs(np.diff(c, axis=0)).max(1) > 1e-9]]
    if ring:                                       # start a closed one at a corner of its longest straight run, so that straight sides stay straight
        d = np.abs(np.diff(c, axis=0)).sum(1); i = int(d.argmax()); c = np.r_[c[i + 1:-1], c[:i + 2]] if i + 1 < len(c) - 1 else c; c = np.r_[c, c[:1]] if (c[0] != c[-1]).any() else c
    def go(a, b):
        if b - a < 2: return []
        p, q = c[a], c[b]; e = q - p; l = np.hypot(*e); x = c[a + 1:b] - p; d = np.abs(x[:, 0] * e[1] - x[:, 1] * e[0]) / l if l > 1e-9 else np.hypot(*x.T); i = int(d.argmax())
        return go(a, a + 1 + i) + [a + 1 + i] + go(a + 1 + i, b) if d[i] > tol else []
    sys.setrecursionlimit(20000); return c[[0, *go(0, len(c) - 1), len(c) - 1]]

# ---------------------------------------------------------------- cutting a panel
def cut(tris, S, L):
    """tris (n, 3, 2): the panel as triangles on the picture; S: border lines as outlines() gives them; L: numbers of the areas.
    Returns [(triangles (k, 3, 2), number of the area)]."""
    e = np.concatenate([tris[:, [i, (i + 1) % 3]] for i in range(3)]); a = (tris[:, 1, 0] - tris[:, 0, 0]) * (tris[:, 2, 1] - tris[:, 0, 1]) - (tris[:, 1, 1] - tris[:, 0, 1]) * (tris[:, 2, 0] - tris[:, 0, 0]); s = np.tile(np.sign(a), 3)
    q = np.round(e * 64).astype(np.int64).reshape(-1, 4); flip = (q[:, 1] > q[:, 3]) | ((q[:, 1] == q[:, 3]) & (q[:, 0] > q[:, 2])); k = np.where(flip[:, None], q[:, [2, 3, 0, 1]], q); e = np.where(flip[:, None], e.reshape(-1, 4)[:, [2, 3, 0, 1]], e.reshape(-1, 4)); s = np.where(flip, -s, s)
    u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); net = np.bincount(inv.ravel(), s); C = e[i][np.abs(net) > .5]; net = net[np.abs(net) > .5]                   # the panel's own edge: what two triangles share cancels out
    if not len(C): return []                       # nothing but triangles on top of each other
    lo, hi = C[:, [0, 2]].min(), C[:, [0, 2]].max(); y0, y1 = C[:, [1, 3]].min(), C[:, [1, 3]].max(); S = S[(S[:, 3] > y0) & (S[:, 1] < y1) & (np.maximum(S[:, 0], S[:, 2]) > lo) & (np.minimum(S[:, 0], S[:, 2]) < hi)]
    after = np.r_[np.full(len(C), -1), S[:, 5]].astype(int); before = np.r_[np.full(len(C), -1), S[:, 4]].astype(int); S = S[:, :4]; E = np.r_[C, S] if len(S) else C; kind = np.r_[net, np.zeros(len(S))]; Y = [E[:, 1], E[:, 3]]
    if len(S):                                     # where the panel's edge crosses a border
        d, f = C[:, None, 2:] - C[:, None, :2], S[None, :, 2:] - S[None, :, :2]; r = S[None, :, :2] - C[:, None, :2]; x = d[..., 0] * f[..., 1] - d[..., 1] * f[..., 0]
        with np.errstate(all="ignore"): t = (r[..., 0] * f[..., 1] - r[..., 1] * f[..., 0]) / x; v = (r[..., 0] * d[..., 1] - r[..., 1] * d[..., 0]) / x
        g = (np.abs(x) > 1e-9) & (t > 0) & (t < 1) & (v > 0) & (v < 1); Y.append((C[:, None, 1] + np.where(g, t, 0) * d[..., 1])[g])
    if y1 - y0 < 1e-3: return []                   # too thin to hold anything
    Y = np.unique(np.concatenate(Y)); Y = Y[(Y >= y0 - 1e-9) & (Y <= y1 + 1e-9)]; Y = Y[np.r_[True, np.diff(Y) > 1e-3]]
    if Y[-1] < y1: Y[-1] = y1
    k = E[:, 3] - E[:, 1] > 1e-9; E, kind, after, before = E[k], kind[k], after[k], before[k]; m = (E[:, 2] - E[:, 0]) / (E[:, 3] - E[:, 1]); at = lambda i, y: E[i, 0] + m[i] * (y - E[i, 1]); live = []; out = []; H, Wd = L.shape
    def end(r, y): r[3].append((at(r[1], y), y)); r[4].append((at(r[2], y), y)); out.append((fan(r[3], r[4]), r[0]))
    for a, b in zip(Y, Y[1:]):
        y = (a + b) / 2; i = np.where((E[:, 1] < y) & (E[:, 3] > y))[0]; x = at(i, y); o = np.argsort(x, kind="stable"); i, x = i[o], x[o]; w = np.cumsum(kind[i]); now = []; run = None; row = int(min(max(y, 0), H - 1))
        for j in range(len(i) - 1):
            if abs(w[j]) < .5: run = None; continue
            wide = x[j + 1] - x[j] > 1e-4
            if not wide:
                if run is not None: run[2] = i[j + 1]
                continue
            n = after[i[j]] if after[i[j]] >= 0 else before[i[j + 1]] if before[i[j + 1]] >= 0 else L[row, int(min(max((x[j] + x[j + 1]) / 2, 0), Wd - 1))]
            if run is not None and run[0] == n: run[2] = i[j + 1]
            else: run = [n, i[j], i[j + 1]]; now.append(run)
        left = live; live = []; top = [(at(r[1], a), at(r[2], a)) for r in left]
        for n, p, q in now:                        # the same area as in the slice above goes on; a corner beside it only adds a point
            u, v = at(p, a), at(q, a); g = next((k for k, r in enumerate(left) if r is not None and r[0] == n and abs(top[k][0] - u) < 2e-3 and abs(top[k][1] - v) < 2e-3), None)
            if g is None: live.append([n, p, q, [(u, a)], [(v, a)]]); continue
            r = left[g]; left[g] = None
            if r[1] != p and abs(m[r[1]] - m[p]) > 1e-4: r[3].append((u, a))
            if r[2] != q and abs(m[r[2]] - m[q]) > 1e-4: r[4].append((v, a))
            r[1], r[2] = p, q; live.append(r)
        for r in left:
            if r is not None: end(r, a)
    for r in live: end(r, Y[-1])
    return out
def fan(A, B):
    """triangles (n, 3, 2) of an area between a left side A and a right side B, both from top to bottom"""
    V = sorted([(y, 0, x) for x, y in A] + [(y, 1, x) for x, y in B]); P = [(x, y) for y, _, x in V]; side = [d for _, d, _ in V]; st = [0, 1]; out = []
    turn = lambda a, b, c: (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
    for j in range(2, len(P)):
        if side[j] != side[st[-1]]:
            for a, b in zip(st, st[1:]): out.append((a, b, j))
            st = [st[-1], j]
        else:
            last = st.pop()
            while st and (turn(st[-1], last, j) * (-1 if side[j] == 0 else 1)) > 1e-9: out.append((st[-1], last, j)); last = st.pop()
            st += [last, j]
    t = np.array([[P[i] for i in q] for q in out]).reshape(-1, 3, 2); return t[np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])) > 1e-4]

# ---------------------------------------------------------------- the car
class Palette:
    """plain materials for the lines, each colour once"""
    def __init__(s): s.L = []
    def name(s, c):
        for q, n in s.L:
            if np.abs(q - c).max() <= SAME * .7: return n
        r = np.round(c).astype(int); n = "rubber" if c[:3].max() < 50 and np.ptp(c[:3]) < 14 and c[3] > 240 and all(m != "rubber" for _, m in s.L) else "trim_%02x%02x%02x" % tuple(r[:3]); s.L.append((np.array(c, float), n)); return n
def grid(p): return np.unique(np.round(p.reshape(-1, 3) * 2000).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1, 3)
def joined(P):
    """number of the connected piece that each triangle belongs to"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v = grid(P); e = np.r_[v[:, [0, 1]], v[:, [1, 2]]]; n = v.max() + 1; return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][v[:, 0]]

def blend(p, tri, val):
    """the values at the points p (n, 2), between those at the corners of the triangles (k, 3, 2) that they lie in"""
    a, b, c = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]; d = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]; d = np.where(np.abs(d) < 1e-9, 1e-9, d); q = p[:, None] - a; u = (q[..., 0] * c[:, 1] - q[..., 1] * c[:, 0]) / d; v = (b[:, 0] * q[..., 1] - b[:, 1] * q[..., 0]) / d
    W = np.stack([1 - u - v, u, v], -1); i = W.min(2).argmax(1); w = np.clip(W[np.arange(len(p)), i], 0, 1); return np.einsum("ij,ijk->ik", w / w.sum(1)[:, None], val[i])
def bake(car, fine=FINE):
    """the baked car as (triangles, normals, material, node, picture places for displays, {material: description})"""
    js = car.js; q = Parts(car); M = js.get("materials", [{}]); names = np.array([m.get("name", f"material_{i}") for i, m in enumerate(M)], object); T, NR, U, mat, node = q.P, q.N, q.U, q.m, q.node; name = names[mat].copy()
    for run in RUNNING:                            # a wheel or bogie part whose faces have several materials becomes one
        dark = np.isin(name, (run, "dark", "rubber", "black"))
        if (name == run).any(): i = np.where(dark)[0]; g = joined(T[i]); name[i[np.isin(g, np.unique(g[name[i] == run]))]] = run
    look = {}                                      # name: (colour with alpha, metal, rough, glow, both sides)
    for i, m in enumerate(M):
        b = m.get("pbrMetallicRoughness", {}); n = names[i]
        look.setdefault(n, dict(c=[*(srgb(b.get("baseColorFactor", (1, 1, 1, 1))[:3]) * 255), b.get("baseColorFactor", (1, 1, 1, 1))[3] * 255], src=i))
        if str(n).startswith("display_") and "baseColorTexture" in b: look[n]["c"][:3] = [10, 10, 10]      # displays stay blank and dark
    tex = np.array([("baseColorTexture" in m.get("pbrMetallicRoughness", {})) and not str(n).startswith("display_") for m, n in zip(M, names)]); pal = Palette(); out = []; stay = np.ones(len(T), bool); pics = {}
    for mi in np.where(tex)[0]:
        me = np.where((mat == mi) & ~np.isnan(U[:, 0, 0]))[0]
        if not len(me): continue
        b = M[mi]["pbrMetallicRoughness"]; ti = b["baseColorTexture"]["index"]; fac = np.array(b.get("baseColorFactor", (1, 1, 1, 1)), float); n = names[mi]
        if ti not in pics: pics[ti] = car.picture(ti)
        A = pics[ti]; H, W = A.shape[:2]; table = (srgb(lin(np.arange(256) / 255)[:, None] * fac[:3]) * 255).astype(np.float32); u = U[me] * (W, H); e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; size = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
        real = np.linalg.norm(np.cross(T[me, 1] - T[me, 0], T[me, 2] - T[me, 0]), axis=1) / 2
        isle, early = {}, []
        def shade(a): return np.concatenate([np.stack([table[a[..., k], k] for k in range(3)], -1), (a[..., 3:] * fac[3]).astype(np.float32)], -1)
        # some panels use one column of the picture for their whole length: they get a picture of their own, that column drawn out along them
        e = np.ptp(u, axis=1); line = (size < .75) & (e.max(1) > 1.5) & (e.min(1) < .5); rows = {}
        for i in np.where(line)[0]: k = int(e[i].argmax()); p = T[me[i]]; a, b = p[1] - p[0], p[2] - p[0]; f = np.cross(a, b); va, vb = u[i, 1:, k] - u[i, 0, k]; g = np.linalg.norm(va * np.cross(b, f) + vb * np.cross(f, a)) / max(f @ f, 1e-15); line[i] = 30 < g < 800; rows.setdefault((k, int(u[i, 0, 1 - k]), round(math.log2(g) * 2)), []).append(i) if line[i] else None
        flat = (size < .75) & ~line; big = np.where((size >= .75) & ~line)[0]
        for (k, fix, _), ix in rows.items():
            ix = np.array(ix); lo, hi = int(np.floor(u[ix][..., k].min())), int(np.ceil(u[ix][..., k].max())); z = np.clip(np.arange(lo, hi), 0, (W, H)[k] - 1); C = shade(A[z, min(fix, W - 1)] if k else A[min(fix, H - 1), z])[:, None]; ok = np.ones(C.shape[:2], bool); L, K = colours(tidy(C, ok))
            v = u[ix][..., k] - lo; p = T[me[ix]]; a, b = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; va, vb = v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]; g = a * vb[:, None] - b * va[:, None]; g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; big_ = np.abs(g).argmax(1); g *= np.sign(g[np.arange(len(g)), big_])[:, None]
            u[ix] = np.stack([np.einsum("nij,nj->ni", p, g), v], -1); sv = float((hi - lo) / max(np.linalg.norm(p.reshape(-1, 3)[v.ravel().argmax()] - p.reshape(-1, 3)[v.ravel().argmin()] - g[0] * ((p.reshape(-1, 3)[v.ravel().argmax()] - p.reshape(-1, 3)[v.ravel().argmin()]) @ g[0])), 1e-3))
            isle[(k, fix, _)] = (ix, L, K, 0, 0, ok, 1.0, sv); h = np.bincount(L.ravel(), minlength=len(K)) / L.size * real[ix].sum(); early += [(k_, a_) for k_, a_ in zip(K, h)]
        c = u[flat].mean(1).astype(int); spot = shade(A[np.clip(c[:, 1], 0, H - 1), np.clip(c[:, 0], 0, W - 1)])
        votes = early + [(k, a) for k, a in zip(spot, real[flat])]
        if len(big):
            cov = Image.new("L", (W, H)); dc = ImageDraw.Draw(cov)
            for t in u[big]: dc.polygon([tuple(p) for p in t - .5], fill=1, outline=1)
            cov = np.asarray(cov); lab, k = nd.label(cov, np.ones((3, 3))); box = nd.find_objects(lab); c = np.clip(u[big].mean(1).astype(int), 0, (W - 1, H - 1)); own = lab[c[:, 1], c[:, 0]]
            for g, ix in [(g, big[own == g]) for g in np.unique(own) if g]:
                y, x = box[g - 1]; y = slice(max(0, y.start - 2), min(H, y.stop + 2)); x = slice(max(0, x.start - 2), min(W, x.stop + 2)); inside = lab[y, x] == g; near = nd.binary_erosion(inside, np.ones((3, 3), bool)); inside = near if near.sum() > .3 * inside.sum() else inside; C = tidy(shade(A[y, x]), inside)
                X = np.concatenate([u[ix], np.ones((len(ix), 3, 1))], 2)
                with np.errstate(all="ignore"): J = np.linalg.solve(X, T[me[ix]]); w = size[ix]; su, sv = (float(1 / max(np.average(np.linalg.norm(J[:, k], axis=1), weights=w), 1e-6)) for k in (0, 1))
                L, K = colours(C); L, K = plain(L, K, C, su, sv); h = np.bincount(L[inside], minlength=len(K)) / max(inside.sum(), 1) * real[ix].sum(); votes += [(k_, a) for k_, a in zip(K, h) if a > 0]; isle[g] = (ix, L, K, x.start, y.start, inside, su, sv)
        # the material's own colour: the one that most of it has (for glass, the commonest clear one)
        V = [(k, a) for k, a in votes if n not in CLEAR or k[3] < 240] or votes; best, own = None, -1
        for k, _ in sorted(V, key=lambda z: -z[1])[:12]:
            a = sum(a for j, a in V if np.abs(j - k).max() <= SAME)
            if a > own: best, own = k, a
        base = np.average([j for j, a in V if np.abs(j - best).max() <= SAME], axis=0, weights=[a + 1e-9 for j, a in V if np.abs(j - best).max() <= SAME]); look[n] = dict(c=list(base), src=mi)
        if n in RUNNING: continue
        for ix, L, K, x0, y0, inside, su, sv in isle.values():
            lbl = [n if np.abs(k - base).max() <= SAME else pal.name(k) for k in K]; seen = [n] + sorted({lbl[i] for i in np.unique(L)} - {n}); L = clean(np.array([seen.index(k) if k in seen else 0 for k in lbl])[L], inside, su, sv, np.array([next(np.asarray(k, float) for k, l in zip([base, *K], [n, *lbl]) if l == x) for x in seen]))      # areas of one name count as one
            if (L == 0).all(): continue
            S = outlines(L, fine)
            if L.shape[1] == 1: far = np.abs(u[ix][..., 0]).max() + 9; S[:, [0, 2]] = np.where(S[:, [0, 2]] < .5, -far, far)      # one column, drawn out along the panel
            at = u - (x0, y0); G = {}
            fn = np.cross(T[me, 1] - T[me, 0], T[me, 2] - T[me, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-15)[:, None]
            for i in ix: G.setdefault((node[me[i]], *np.round(fn[i], 2), round(float(fn[i] @ T[me[i], 0]), 2)), []).append(i)
            for I in G.values():                                      # one flat piece of the panel at a time
                X = np.c_[at[I].reshape(-1, 2), np.ones(3 * len(I))]; Y = np.c_[T[me[I]].reshape(-1, 3), NR[me[I]].reshape(-1, 3)]; Z = np.linalg.lstsq(X, Y, rcond=None)[0]; r = np.abs(X @ Z - Y)
                for I in [I] if r[:, :3].max() < 3e-4 else [[i] for i in I]:
                    X = np.c_[at[I].reshape(-1, 2), np.ones(3 * len(I))]; Y = np.c_[T[me[I]].reshape(-1, 3), NR[me[I]].reshape(-1, 3)]; Z = np.linalg.lstsq(X, Y, rcond=None)[0]; even = np.abs(X @ Z - Y)[:, 3:].max() < .03; R = cut(at[I], S, L)
                    if all(k == 0 for _, k in R): continue
                    stay[me[I]] = False
                    for t, k in R:
                        if not len(t): continue
                        p = np.concatenate([t, np.ones((*t.shape[:2], 1))], 2) @ Z; f = np.cross(p[:, 1, :3] - p[:, 0, :3], p[:, 2, :3] - p[:, 0, :3])
                        if not even: p[..., 3:] = blend(t.reshape(-1, 2), at[I], NR[me[I]]).reshape(-1, 3, 3)
                        p[..., 3:] /= np.linalg.norm(p[..., 3:], axis=2)[..., None]; b = f @ fn[I[0]] < 0; p[b] = p[b][:, ::-1]; p = p[np.linalg.norm(f, axis=1) > 2e-8]; out.append((p[..., :3], p[..., 3:], [seen[k]] * len(p), [node[me[I[0]]]] * len(p)))
    for k, n in pal.L:
        if n not in look: look[n] = dict(c=list(k), src=None)
    if "glass_inner" in look and "glass" in look: name[name == "glass_inner"] = "glass"
    if out: a, b, c, d = (np.concatenate(k) for k in zip(*out)); T = np.concatenate([T[stay], a]); NR = np.concatenate([NR[stay], b]); name = np.concatenate([name[stay], c.astype(object)]); node = np.concatenate([node[stay], d]).astype(int); U = np.concatenate([U[stay], np.full((len(a), 3, 2), np.nan)])
    new = np.arange(len(T)) >= (stay.sum() if out else len(T)); p = np.round(T, 5); f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); size = np.linalg.norm(f, axis=1); k = (size > 2e-9) | ~new; T, NR, name, node, U, new = T[k], NR[k], name[k], node[k], U[k], new[k]; f = f[k] / np.maximum(size[k], 1e-15)[:, None]      # nothing without a surface, and no shading from behind
    back = (np.einsum("nij,nj->ni", NR, f) < 0) & new[:, None]; NR = np.where(back[..., None], f[:, None], NR)
    for i, (side, _) in level(T, node, js["nodes"]).items(): T[node == i, :, 2] -= side * INSET      # doors that stand level with the wall
    k = np.array([str(n).startswith("display_") for n in name]); U[~k] = np.nan; return T, NR, name, node, U, look

def ease(u): return u * u * (3 - 2 * u)
def write(car, path, T, NR, name, node, U, look):
    js = car.js; W = places(js); B = bytearray(); M = js.get("materials", [{}])
    G = dict(asset=dict(version="2.0", generator="JP Trains 2 baker"), scene=js.get("scene", 0), scenes=js["scenes"], nodes=json.loads(json.dumps(js["nodes"])), meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{}])
    if "extras" in js["asset"]: G["asset"]["extras"] = js["asset"]["extras"]
    if "copyright" in js["asset"]: G["asset"]["copyright"] = js["asset"]["copyright"]
    def put(a, kind, target=None, ends=False):
        while len(B) % 4: B.append(0)
        a = np.ascontiguousarray(a); G["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, **({"target": target} if target else {}))); B.extend(a.tobytes()); d = dict(bufferView=len(G["bufferViews"]) - 1, componentType={"u2": 5123, "u4": 5125, "f4": 5126}[a.dtype.str[1:]], count=len(a), type=kind)
        if ends: a = a.reshape(len(a), -1); d.update(min=[float(v) for v in a.min(0)], max=[float(v) for v in a.max(0)])
        G["accessors"].append(d); return len(G["accessors"]) - 1
    ids = {}
    def material(n):
        if n in ids: return ids[n]
        q = look[n]; old = M[q["src"]] if q["src"] is not None else {}; pbr = old.get("pbrMetallicRoughness", {}); a = q["c"][3] / 255; a = 1.0 if a > .97 else round(a, 3)
        d = dict(name=str(n), doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[round(float(v), 5) for v in lin(np.array(q["c"][:3]) / 255)] + [a], metallicFactor=pbr.get("metallicFactor", 0.0), roughnessFactor=pbr.get("roughnessFactor", .6)))
        for k in ("emissiveFactor", "extensions", "extras"):
            if k in old: d[k] = old[k]
        if a < 1: d["alphaMode"] = "BLEND"
        ids[n] = len(G["materials"]); G["materials"].append(d); return ids[n]
    for i, n in enumerate(G["nodes"]):
        if "mesh" not in n: continue
        k = node == i; I = np.linalg.inv(W[i]) if i in W else np.eye(4); prims = []
        for m in sorted(set(name[k])):
            j = k & (name == m); p = T[j].reshape(-1, 3) @ I[:3, :3].T + I[:3, 3]; v = NR[j].reshape(-1, 3) @ np.linalg.inv(I[:3, :3]); v /= np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]; R = [p, v] + ([U[j].reshape(-1, 2)] if not np.isnan(U[j]).any() else [])
            R, ix = np.unique(np.round(np.hstack(R), 5).astype("<f4"), axis=0, return_inverse=True); ix = ix.ravel().astype("<u2" if len(R) < 65535 else "<u4"); at = dict(POSITION=put(R[:, :3], "VEC3", 34962, True), NORMAL=put(R[:, 3:6], "VEC3", 34962))
            if R.shape[1] > 6: at["TEXCOORD_0"] = put(R[:, 6:], "VEC2", 34962)
            prims.append(dict(attributes=at, indices=put(ix, "SCALAR", 34963), material=material(m)))
        if prims: G["meshes"].append(dict(name=js["meshes"][n["mesh"]].get("name", n.get("name", "")), primitives=prims)); n["mesh"] = len(G["meshes"]) - 1
        else: del n["mesh"]
    D = [i for i, n in enumerate(G["nodes"]) if is_door(n)]                    # the doors slide straight along the car
    for i in D: o = G["nodes"][i]["extras"]["door"]["openOffset"]; o[:] = [o[0], 0.0, 0.0]; G["nodes"][i]["extras"]["door"].pop("openTurn", None)          # a folding step stays folded
    clips = []
    for act, sec in (("open", OPEN), ("close", SHUT)):
        for side in ("left", "right", "both"):
            a = dict(name=f"doors_{act}_{side}", channels=[], samplers=[]); t = np.linspace(0, 1, 9); clock = None
            for i in D:
                d = G["nodes"][i]["extras"]["door"]
                if side not in ("both", d["side"]): continue
                clock = put((t * sec).astype("<f4"), "SCALAR", None, True) if clock is None else clock; e = ease(t if act == "open" else 1 - t)[:, None]
                a["channels"].append(dict(sampler=len(a["samplers"]), target=dict(node=i, path="translation"))); a["samplers"].append(dict(input=clock, interpolation="LINEAR", output=put((np.array(G["nodes"][i].get("translation", (0, 0, 0))) + e * np.array(d["openOffset"])).astype("<f4"), "VEC3")))
            if a["channels"]: clips.append(a)
    if clips: G["animations"] = clips
    for n in G["nodes"]:
        x = n.get("extras", {}).get("doors")
        if isinstance(x, dict) and "clips" in x: x.update(clips=[c["name"] for c in clips], openSeconds=OPEN, closeSeconds=SHUT)
    used = sorted({e for m in G["materials"] for e in m.get("extensions", {})})
    if used: G["extensionsUsed"] = used
    while len(B) % 4: B.append(0)
    G["buffers"][0]["byteLength"] = len(B); J = json.dumps(G, separators=(",", ":"), ensure_ascii=False).encode(); J += b" " * (-len(J) % 4); tmp = f"{path}.part"
    with open(tmp, "wb") as f: f.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(J) + len(B), len(J), 0x4E4F534A) + J + struct.pack("<II", len(B), 0x4E4942) + B)
    os.replace(tmp, path)

# ---------------------------------------------------------------- pictures
def view(car, side, px, box, light=None):
    """car: (Parts, colours of the materials (n, 4) 0 to 1, pictures); side: "side", "front" or "top"; px pixels per metre; box (across from, to, up from, to). The picture, 0 to 255"""
    q, K, pics, blend_ = car; a, b, d, s = dict(side=(0, 1, 2, 1), front=(2, 1, 0, -1), top=(0, 2, 1, 1))[side]; W, H = int((box[1] - box[0]) * px), int((box[3] - box[2]) * px); X, Y = (q.P[..., a] - box[0]) * px, (box[3] - q.P[..., b]) * px; Z = q.P[..., d] * s
    img = np.full((H, W, 3), (236, 239, 244), np.float32); deep = np.full((H, W), -1e9, np.float32); L = np.array(dict(side=(.25, .55, .8), front=(-.8, .55, .25), top=(.2, .9, .35))[side]); L /= np.linalg.norm(L); N = q.N; f = np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0])[:, d] * s; N = np.where((np.sign(N.mean(1)[:, d] * s) < 0)[:, None, None], -N, N)
    S = .62 + .38 * np.clip(N @ L, 0, 1); see = (np.abs(f) > 1e-9) & (X.max(1) > 0) & (X.min(1) < W) & (Y.max(1) > 0) & (Y.min(1) < H); clear = blend_[q.m]
    for i in np.r_[np.where(see & ~clear)[0], sorted(np.where(see & clear)[0], key=lambda i: Z[i].mean())].astype(int):
        x, y = X[i], Y[i]; x0, x1 = max(0, math.ceil(x.min() - .5)), min(W - 1, math.floor(x.max() - .5)); y0, y1 = max(0, math.ceil(y.min() - .5)), min(H - 1, math.floor(y.max() - .5))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); D = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(D) < 1e-9: continue
        u = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / D; v = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / D; z = Z[i, 0] + u * (Z[i, 1] - Z[i, 0]) + v * (Z[i, 2] - Z[i, 0]); win = (slice(y0, y1 + 1), slice(x0, x1 + 1)); k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (z > deep[win] + 1e-5)
        if not k.any(): continue
        sh = (S[i, 0] + u * (S[i, 1] - S[i, 0]) + v * (S[i, 2] - S[i, 0]))[k][:, None]; c = np.broadcast_to(K[q.m[i]], (k.sum(), 4)); p = pics.get(q.m[i])
        if p is not None and not np.isnan(q.U[i, 0, 0]):
            t = q.U[i, 0] + u[k][:, None] * (q.U[i, 1] - q.U[i, 0]) + v[k][:, None] * (q.U[i, 2] - q.U[i, 0]); c = p[np.clip((t[:, 1] * p.shape[0]).astype(int), 0, p.shape[0] - 1), np.clip((t[:, 0] * p.shape[1]).astype(int), 0, p.shape[1] - 1)] / 255; c = np.c_[lin(c[:, :3]), c[:, 3]] * K[q.m[i]]
        o = c[:, 3:] if clear[i] else 1.0; img[win][k] = srgb(c[:, :3]) * 255 * sh * o + img[win][k] * (1 - o)
        if not clear[i]: deep[win][k] = z[k]
    return img.clip(0, 255)
def ready(car, q):
    """what view() needs"""
    M = car.js.get("materials", [{}]); K = np.array([m.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1, 1)) for m in M], float); g = np.array([m.get("emissiveFactor", (0, 0, 0)) for m in M], float); K[:, :3] = np.maximum(K[:, :3], g); pics, done = {}, {}
    for i, m in enumerate(M):
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t is not None and not str(m.get("name")).startswith("display_"):
            if t["index"] not in done: done[t["index"]] = car.picture(t["index"])
            pics[i] = done[t["index"]]
    return q, K, pics, np.array([m.get("alphaMode") == "BLEND" for m in M])
def pair(a, b, px=46):
    """the raw car above the baked one, from the side and the front; and how (from above too) much of the car looks different, in percent"""
    lo, hi = a[0].P.min((0, 1)), a[0].P.max((0, 1)); y = (min(lo[1], 0) - .1, min(hi[1], 5.5) + .1); z = max(abs(lo[2]), hi[2]) + .1; row, bad = [], []
    for c in (a, b): row.append([view(c, "side", px, (lo[0] - .2, hi[0] + .2, *y)), view(c, "front", px, (-z, z, *y)), view(c, "top", px, (lo[0] - .2, hi[0] + .2, -z, z))])
    for u, v in zip(*row):
        w = np.abs(nd.uniform_filter(u, (5, 5, 1)) - nd.uniform_filter(v, (5, 5, 1))).max(2); body = np.abs(u - (236, 239, 244)).max(2) > 2; bad.append(100 * ((w > 45) & body).sum() / max(body.sum(), 1))
    return np.vstack([np.hstack(r[:2]) for r in row]).astype(np.uint8), max(bad)

# ---------------------------------------------------------------- checks
def check(old, new, q, p):
    """what is wrong with the baked car `new`, next to the raw one `old`; q and p are their Parts"""
    bad = []; a, b = old.js, new.js; d = max(np.abs(q.P.min((0, 1)) - p.P.min((0, 1))).max(), np.abs(q.P.max((0, 1)) - p.P.max((0, 1))).max())
    if not (np.isfinite(p.P).all() and np.isfinite(p.N).all()): bad.append("broken shape: some points have no place")
    if d > .003: bad.append(f"size: differs by {d * 1000:.0f} mm from the raw car")
    area = lambda r: np.linalg.norm(np.cross(r.P[:, 1] - r.P[:, 0], r.P[:, 2] - r.P[:, 0]), axis=1) / 2
    A, B = np.bincount(q.node, area(q), len(a["nodes"])), np.bincount(p.node, area(p), len(b["nodes"]))
    for i in np.where(np.abs(A - B) > .004 * A + .002)[0]: bad.append(f"surface: {a['nodes'][i].get('name', i)} has {'lost' if B[i] < A[i] else 'gained'} {abs(A[i] - B[i]):.3f} of {A[i]:.2f} square metres")
    if [n.get("name") for n in a["nodes"]] != [n.get("name") for n in b["nodes"]]: bad.append("parts: the list of parts differs")
    D = [(n, m) for n, m in zip(a["nodes"], b["nodes"]) if is_door(n)]
    for n, m in D:
        if n.get("translation") != m.get("translation"): bad.append(f"door {n['name']}: stands elsewhere")
        u, v = n["extras"]["door"].get("openOffset", (0, 0, 0)), m["extras"]["door"].get("openOffset", (0, 0, 0))
        if abs(u[0] - v[0]) > 1e-4 or abs(v[1]) + abs(v[2]) > 1e-6: bad.append(f"door {n['name']}: opens the wrong way")
        elif abs(v[0]) < .2 and "openTurn" not in n["extras"]["door"]: bad.append(f"door {n['name']}: opens only {abs(v[0]) * 100:.0f} cm along the car")
    clips = {c["name"]: c for c in b.get("animations", [])}; name = {i: n for i, n in enumerate(b["nodes"])}
    for side in ("left", "right"):
        K = [m for _, m in D if m["extras"]["door"].get("side") == side]
        for act in ("open", "close"):
            c = clips.get(f"doors_{act}_{side}")
            if not K: continue
            if c is None or len(c["channels"]) != len(K): bad.append(f"movement: doors_{act}_{side} is missing or incomplete"); continue
            for h in c["channels"]:
                n = name[h["target"]["node"]]; v = new.get(c["samplers"][h["sampler"]]["output"]); r = np.array(n.get("translation", (0, 0, 0))); o = np.array(n["extras"]["door"]["openOffset"]); e = (r, r + o) if act == "open" else (r + o, r)
                if np.abs(v[0] - e[0]).max() > 1e-3 or np.abs(v[-1] - e[1]).max() > 1e-3: bad.append(f"movement: doors_{act}_{side} moves {n['name']} to the wrong place")
    if not D: bad.append("doors: none found. Each leaf needs a part of its own with a `door` entry in its extras")
    if "images" in b or "textures" in b: bad.append("texture: one is left in the file")
    show = lambda j: sorted(m["name"] for m in j.get("materials", []) if str(m.get("name")).startswith("display_"))
    if show(a) != show(b): bad.append(f"displays: {', '.join(sorted(set(show(a)) - set(show(b))))} went missing")
    return bad
def level(P, node, nodes, slack=.004):
    """door leaves whose face, slid open straight along the car, isn't behind the wall there: {number of the leaf: (side, how far it stands out)}"""
    D = [i for i, n in enumerate(nodes) if is_door(n)]; body = P[~np.isin(node, D)]; f = np.cross(body[:, 1] - body[:, 0], body[:, 2] - body[:, 0]); body = body[np.abs(f[:, 2]) > .8 * np.maximum(np.linalg.norm(f, axis=1), 1e-12)]; out = {}
    for i in D:
        p = P[node == i].reshape(-1, 3)
        if not len(p): continue
        s = 1 if p[:, 2].mean() > 0 else -1; o = nodes[i]["extras"]["door"].get("openOffset", (0, 0, 0))[0]; x = (p[:, 0].min() + p[:, 0].max()) / 2 + o; y = p[:, 1].min() + .25 * np.ptp(p[:, 1]); face = (p[np.abs(p[:, 1] - y) < .3 * np.ptp(p[:, 1])][:, 2] * s).max(); a, b, c = body[:, 0], body[:, 1], body[:, 2]
        d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); d = np.where(np.abs(d) < 1e-12, 1e-12, d); u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / d; k = (u >= 0) & (v >= 0) & (u + v <= 1)
        if not k.any(): continue
        w = ((a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[k] * s).max()
        if w > .5 and face > w - slack: out[i] = (s, face - w)
    return out

# ---------------------------------------------------------------- one car, one after the other
def digest(path): return hashlib.sha1(open(path, "rb").read()).hexdigest()[:16] + f"-{VERSION}"
def one(job):
    """makes one car: {"bad": what is wrong, "note": what is worth knowing, ...}"""
    src, dst, strip = job; t = time.time(); r = dict(bad=[], note=[])
    try:
        car = Car(src); q = Parts(car); most = max(MOST, len(q.P) + 10000)
        for fine in (FINE, 1.4 * FINE):
            made = bake(car, fine)
            if len(made[0]) <= most: break
        if fine > FINE: r["note"].append("coarser outlines")
        os.makedirs(os.path.dirname(dst), exist_ok=True); write(car, dst, *made); new = Car(dst); p = Parts(new); r["bad"] = check(car, new, q, p); a, b = ready(car, q), ready(new, p)
        im, off = pair(a, b); os.makedirs(os.path.dirname(strip), exist_ok=True); Image.fromarray(im).save(strip, quality=88)
        if off > LOOKS: r["bad"].append(f"looks: {off:.1f} percent of the car looks different, see the overview picture")
        a, b = level(q.P, q.node, car.js["nodes"]), level(p.P, p.node, new.js["nodes"])
        if a: r["note"].append(f"{len(a)} doors set {INSET * 1000:.0f} mm in")
        if b: r["note"].append(f"{len(b)} doors show in front of the wall when open")
        r.update(before=len(q.P), after=len(p.P), size=[car.size, new.size], off=round(off, 2), length=[float(q.P[..., 0].min()), float(q.P[..., 0].max())])
    except MemoryError: r["bad"].append("the computer ran out of memory. Close other programs and start again")
    except Exception as e:
        where = traceback.extract_tb(e.__traceback__)[-1]; r["bad"].append(f"could not be made: {type(e).__name__}: {e} (bake.py, line {where.lineno})" if not isinstance(e, (OSError, ValueError)) else f"could not be made: {e}")
    r["seconds"] = round(time.time() - t, 1); return r

def memory():
    """free memory in bytes"""
    try:
        if os.name == "nt":
            import ctypes
            class S(ctypes.Structure): _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("total", "free", "a", "b", "c", "d", "e")]
            s = S(); s.n = ctypes.sizeof(S); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)); return s.free
        return int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read())[1]) * 1024
    except Exception: return 4 << 30
def save(path, data):
    tmp = path + ".part"; os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(tmp, "w", encoding="utf-8") as f: f.write(data)
    for i in range(20):                            # OneDrive or a virus scanner may hold the file for a moment
        try: return os.replace(tmp, path)
        except PermissionError: time.sleep(.25)
    os.replace(tmp, path)
def find(given):
    """the folder that holds models/detailed"""
    up = HERE
    while True:
        if os.path.isdir(os.path.join(up, "models", "detailed")): return up
        if os.path.dirname(up) == up: break
        up = os.path.dirname(up)
    note = os.path.join(HERE, "folder.txt")
    if os.path.exists(note):
        up = open(note, encoding="utf-8").read().strip()
        if os.path.isdir(os.path.join(up, "models", "detailed")): return up
    if os.name != "nt": stop("The folder models/detailed isn't above this script. Put the script inside the project's folder, or name a car or a folder of cars after the command.")
    print("The trains aren't next to this tool. A window opens: choose the project's folder, the one that holds the folder \"models\".\n")
    ask = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.FolderBrowserDialog; $d.Description='Choose the project folder, the one that holds the folder models'; $f=New-Object System.Windows.Forms.Form; $f.TopMost=$true; if($d.ShowDialog($f) -eq 'OK'){$d.SelectedPath}"
    up = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ask], capture_output=True).stdout.decode("utf-8", "replace").strip().lstrip("\ufeff")
    for p in (up, os.path.dirname(up), os.path.dirname(os.path.dirname(up))):
        if up and os.path.isdir(os.path.join(p, "models", "detailed")): save(note, p); return p
    stop("No trains were found in that folder. Start again and choose the folder that holds \"models\"." if up else "No folder was chosen. Start again when you are ready.")
def many(n, what): return f"{n} {what}" + ("" if n == 1 else "s")
def stop(text): print("\n" + text); sys.exit(1)

def formation(src, dst, S, name):
    """formation.json of a set, with a length for every car"""
    path = os.path.join(src, "formation.json")
    if not os.path.exists(path): return ["formation.json is missing"]
    try: F = json.load(open(path, encoding="utf-8")); L = F if isinstance(F, list) else F["cars"]; gone = []
    except Exception as e: return [f"formation.json can't be read: {e}"]
    for c in L:
        r = S.get(f"{name}/{c['file']}")
        if not os.path.exists(os.path.join(src, c["file"] + ".glb")): gone.append(f"formation.json names {c['file']}, which isn't there")
        if "length" not in c and r and "length" in r: c["length"] = round(round((r["length"][1] + .05) / .05) * .05, 2)
    save(os.path.join(dst, "formation.json"), json.dumps(F, indent=1, ensure_ascii=False) + "\n"); return sorted(set(gone))
def overview(sheet, strips):
    """one picture of a whole set: each car, raw above baked"""
    try: font = ImageFont.load_default(15)
    except TypeError: font = ImageFont.load_default()
    I = [(n, Image.open(p)) for n, p in strips if os.path.exists(p)]
    if not I: return
    half = len(I) if len(I) < 5 else -(-len(I) // 2); w = max(i.width for _, i in I) + 16; C = [I[:half], I[half:]] if half < len(I) else [I]; S = Image.new("RGB", (w * len(C), max(sum(i.height + 34 for _, i in c) for c in C)), (255, 255, 255)); d = ImageDraw.Draw(S)
    for k, c in enumerate(C):
        y = 0
        for n, i in c: d.text((k * w + 8, y + 6), f"{n}: raw above, baked below", (40, 40, 40), font=font); S.paste(i, (k * w + 8, y + 26)); y += i.height + 34
    S.save(sheet, quality=85)
def report(path, S, sets, faults):
    """report.txt, with what needs a look first"""
    K = [(k, S[k]) for s in sets for k in sorted(S) if k.split("/")[0] == s]; bad = [(k, r) for k, r in K if r["bad"]]; T = ["Baked versions", time.strftime("%d %B %Y, %H:%M"), ""]
    T.append(f"{many(len(K), 'car')} of {many(len(sets), 'train')}. " + ("Everything is in order." if not bad and not faults else f"{many(len(bad), 'car')} to look at." if bad else "The cars are in order, but see below.")); T.append("")
    if bad or faults:
        T += ["NEEDS A LOOK", ""]
        for k, r in bad: T.append(k); T += [f"    {b}" for b in r["bad"][:6]] + ([f"    and {len(r['bad']) - 6} more"] if len(r["bad"]) > 6 else [])
        T += [f"{s}\n    {t}" for s, L in faults.items() for t in L] + [""]
    T += ["ALL TRAINS", "", "Each line: the car, triangles before and after, how much of it looks different, and notes. README.md explains the notes.", ""]
    for s in sets:
        C = [(k, r) for k, r in K if k.split("/")[0] == s]; T.append(f"{s}: " + ("OK" if not any(r["bad"] for _, r in C) and s not in faults else "needs a look, see above"))
        for k, r in C: T.append(f"    {k.split('/')[1]:<32} " + (f"{r['before']:>6} {r['after']:>6}  {r['off']:>4.1f} %" if "after" in r else " " * 21) + ("  " + ("NEEDS A LOOK" if r["bad"] else "OK")) + ("  " + "; ".join(r["note"]) if r["note"] else ""))
    save(path, "\r\n".join(T) + "\r\n")

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("what", nargs="*", help="names of sets, folders with cars, or .glb files; nothing for every set"); a.add_argument("--again", action="store_true", help="also cars that haven't changed"); a.add_argument("--out", help="another folder for the results"); a.add_argument("--jobs", type=int, help="how many cars at once"); a.add_argument("--open", action="store_true", help=argparse.SUPPRESS); a = a.parse_args()
    away = [w for w in a.what if os.path.exists(w)]; C = []                       # (set, car, file)
    root = None if away and len(away) == len(a.what) else find(a.what); base = os.path.join(root, "models", "detailed") if root else None
    for w in a.what or sorted(os.listdir(base)):
        d = w if w in away and not (base and os.path.isdir(os.path.join(base, w))) else os.path.join(base, w)
        if d.lower().endswith(".glb") and os.path.isfile(d): d = os.path.abspath(d); C.append((os.path.basename(os.path.dirname(d)), os.path.basename(d)[:-4], d)); continue
        if not os.path.isdir(d):
            if a.what: stop(f"There is no train called {w}. The names are those of the folders in models/detailed.")
            continue
        d = os.path.abspath(d); inner = [d] if any(f.lower().endswith(".glb") for f in os.listdir(d)) else [os.path.join(d, x) for x in sorted(os.listdir(d)) if os.path.isdir(os.path.join(d, x))]
        for e in inner: C += [(os.path.basename(e), f[:-4], os.path.join(e, f)) for f in sorted(os.listdir(e)) if f.lower().endswith(".glb")]
    if not C: stop("There are no cars (.glb files) there.")
    if a.out: out = os.path.abspath(a.out)
    elif all(root and os.path.abspath(f).startswith(os.path.abspath(base) + os.sep) for *_, f in C): out = os.path.join(root, "models", "baked")
    else:
        d = os.path.dirname(C[0][2]); r = find_up(d); out = os.path.join(r, "models", "baked") if r else os.path.join(os.path.dirname(d), "baked")
    if any(os.path.abspath(os.path.join(out, s)) == os.path.dirname(f) for s, _, f in C): stop("The results would land on top of the raw cars. Choose another folder with --out.")
    room = os.path.join(out, "_check"); os.makedirs(room, exist_ok=True); note = os.path.join(room, "state.json"); S = {}
    try: S = json.load(open(note, encoding="utf-8"))
    except Exception: pass
    todo = []
    print("Looking for new and changed cars ...")
    for s, c, f in C:
        k = f"{s}/{c}"; key = digest(f); goal = os.path.join(out, s, c + ".glb"); strip = os.path.join(room, "cars", s, c + ".jpg")
        if a.again or S.get(k, {}).get("key") != key or not (os.path.exists(goal) and os.path.exists(strip)): todo.append((k, key, (f, goal, strip)))
    sets = list(dict.fromkeys(s for s, *_ in C)); need = sum(os.path.getsize(j[0]) for *_, j in todo) * 2.5 + 2e8; free = shutil.disk_usage(out).free
    if free < need: stop(f"There isn't enough room on the disk: about {need / 1e9:.1f} GB are needed, and {free / 1e9:.1f} GB are free.")
    print(f"{many(len(C), 'car')} of {many(len(sets), 'train')}, {len(todo)} to make." + ("" if not todo else " You can close this window at any time: the next start carries on from there.") + "\n")
    jobs = a.jobs or max(1, min((os.cpu_count() or 2) - 1, int(memory() / 1.2e9), 12)); ends = {s: sum(k.split("/")[0] == s for k, *_ in todo) for s in sets}; faults = {}; n = 0
    def finish(s):
        f = formation(os.path.dirname(next(p for t, _, p in C if t == s)), os.path.join(out, s), S, s); faults.pop(s, None)
        if f: faults[s] = f
        overview(os.path.join(room, f"overview_{s}.jpg"), [(c, os.path.join(room, "cars", s, c + ".jpg")) for t, c, _ in C if t == s])
    def got(k, key, r):
        nonlocal n
        n += 1; s, c = k.split("/"); r["key"] = key if "after" in r else None; S[k] = r; save(note, json.dumps(S)); print(f"  {n} of {len(todo)}   {s}   {c}   " + ("OK" if not r["bad"] else "needs a look: " + r["bad"][0]), flush=True); ends[s] -= 1
        if not ends[s]: finish(s)
    try:
        for s in sets:
            if not ends[s]: finish(s)
        if jobs == 1 or len(todo) == 1:
            for k, key, j in todo: got(k, key, one(j))
        else: several(todo, jobs, got)
    except KeyboardInterrupt:
        import multiprocessing as mp
        print("\nStopped. The next start carries on from here.", flush=True)
        for c in mp.active_children(): c.kill()
        os._exit(1)
    for k in [k for k in S if k.split("/")[0] in sets and k not in {f"{s}/{c}" for s, c, _ in C}]: del S[k]      # cars that are gone
    save(note, json.dumps(S)); page = os.path.join(room, "report.txt"); every = sorted({k.split("/")[0] for k in S}); report(page, S, every, faults); bad = sum(bool(S[f"{s}/{c}"]["bad"]) for s, c, _ in C)
    print("\n" + (f"Finished. {bad} of {many(len(C), 'car')} need a look: the report says why." if bad else "Finished. The cars are in order, but the report has a note on formation.json." if faults else f"Finished. {many(len(C), 'car')}, all in order.") + f"\n\nCars:    {out}\nReport:  {page}")
    if a.open and os.name == "nt": os.startfile(page)
    return 0
def find_up(d):
    while os.path.dirname(d) != d:
        if os.path.isdir(os.path.join(d, "models", "detailed")): return d
        d = os.path.dirname(d)
def several(todo, jobs, got):
    """several cars side by side. A car that makes its helper stop altogether is tried once more on its own, and then left"""
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
    from concurrent.futures.process import BrokenProcessPool
    import multiprocessing as mp
    rest = list(todo)[::-1]; tried = {}
    while rest:
        run = {}; pool = ProcessPoolExecutor(jobs, mp_context=mp.get_context("spawn"))
        try:
            while rest or run:
                while rest and len(run) < jobs: t = rest.pop(); run[pool.submit(one, t[2])] = t
                for f in wait(run, return_when=FIRST_COMPLETED)[0]: r = f.result(); t = run.pop(f); got(t[0], t[1], r)
        except BrokenProcessPool:
            for t in run.values():
                tried[t[0]] = tried.get(t[0], 0) + 1
                if tried[t[0]] > 2: got(t[0], t[1], dict(bad=["could not be made: the computer probably ran out of memory. Close other programs and start again"], note=[]))
                else: rest.append(t)
            jobs = max(1, jobs // 2)
        except BaseException: pool.shutdown(False, cancel_futures=True); raise
        finally: pool.shutdown(False, cancel_futures=True)
if __name__ == "__main__":
    for f in (sys.stdout, sys.stderr):
        try: f.reconfigure(encoding="utf-8", errors="replace")
        except Exception: pass
    try: sys.exit(main())
    except PermissionError as e: stop(f"Windows doesn't let this tool write here: {e.filename}\nClose programs that have the file open, or move the folder to a place of your own, such as Documents.")
