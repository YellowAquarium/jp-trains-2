"""Decals for the E259 low poly set: the N'EX branding and the headlight housings.

Each decal is a flat shape drawn in its own 2D space (letters, the aircraft, the lamp housings), triangulated, cut into
small triangles, then laid on the car body: every corner is cast onto the body along a ray (from the front for the nose,
from the side for the cab side logo) and lifted a few millimetres off the surface along the surface normal. So the decals
follow the curve of the nose and cab side, and they are plain coloured geometry in the GLB (no textures to lose).

Text outlines come from matplotlib's TextPath (needed only to build the models, not to use them).
"""
import numpy as np
import mapbox_earcut as earcut

# ---------------- 2D shapes: each is (outer, [holes]) with arrays of (s, t) ----------------
def _area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))

def _inside(pt, poly):
    x, y = pt; c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c

def _thin(p, tol):
    out = [p[0]]
    for q in p[1:]:
        if np.hypot(*(q - out[-1])) >= tol: out.append(q)
    if len(out) > 3 and np.hypot(*(out[-1] - out[0])) < tol: out.pop()
    return np.array(out)

def text_shapes(s, cap, font="Liberation Sans", weight="bold", style="normal", tol=None):
    """Outlines of a line of text with capital height `cap` (metres), baseline at t = 0, starting at s = 0.
    Returns (shapes, width)."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    prop = FontProperties(family=font, weight=weight, style=style)
    hcap = TextPath((0, 0), "H", size=1.0, prop=prop).get_extents().height
    size = cap / hcap
    tp = TextPath((0, 0), s, size=size, prop=prop)
    tol = tol or cap * 0.04
    polys = [_thin(np.array(q[:-1], float), tol) for q in tp.to_polygons(closed_only=True) if len(q) > 3]
    polys = [p for p in polys if len(p) >= 3 and abs(_area(p)) > 1e-9]
    polys.sort(key=lambda p: -abs(_area(p)))
    shapes = []                      # [outer, holes, depth]
    for p in polys:
        host = None
        for sh in shapes:
            if _inside(p[0], sh[0]): host = sh
        if host is not None and host[2] % 2 == 0: host[1].append(p)
        else: shapes.append([p, [], 0])
    ext = tp.get_extents()
    return [(o, h) for o, h, _ in shapes], ext.x1

def poly(*pts): return (np.array(pts, float), [])

def nex_letters(cap, w=0.24):
    """The N'EX lettering in straight strokes (cap height `cap`), baseline t = 0, from s = 0. Returns (white strokes,
    red diamond, total width). The diamond sits on the crossing of the X, as on the train."""
    k = cap; S = []
    S += [poly((0, 0), (w, 0), (w, 1), (0, 1)), poly((0.92 - w, 0), (0.92, 0), (0.92, 1), (0.92 - w, 1)),
          poly((0, 1), (w + 0.03, 1), (0.92, 0), (0.92 - w - 0.03, 0))]                                 # N
    # apostrophe: a right angle triangle in the gap between N and E, measured off your close-up. The right angle is at the
    # cap line on the N side; one leg runs along the cap line towards the E, the other runs down towards the baseline,
    # both about a fifth of the letter height
    S += [poly((0.97, 1.0), (1.18, 1.0), (0.97, 0.79))]
    e0, ew = 1.26, 0.74
    S += [poly((e0, 0), (e0 + w, 0), (e0 + w, 1), (e0, 1)), poly((e0, 1 - w), (e0 + ew, 1 - w), (e0 + ew, 1), (e0, 1)),
          poly((e0, 0.5 - w / 2), (e0 + ew - 0.08, 0.5 - w / 2), (e0 + ew - 0.08, 0.5 + w / 2), (e0, 0.5 + w / 2)),
          poly((e0, 0), (e0 + ew, 0), (e0 + ew, w), (e0, w))]                                             # E
    x0, xw, d = 2.12, 0.95, w * 1.12
    S += [poly((x0, 0), (x0 + d, 0), (x0 + xw, 1), (x0 + xw - d, 1)),
          poly((x0 + xw - d, 0), (x0 + xw, 0), (x0 + d, 1), (x0, 1))]                                    # X
    cx, cy, r = x0 + xw / 2, 0.5, 0.15
    dia = [poly((cx - r, cy), (cx, cy - r), (cx + r, cy), (cx, cy + r))]
    sc = lambda L: [(o * k, [h * k for h in H]) for o, H in L]
    return sc(S), sc(dia), (x0 + xw) * k

def aircraft(length):
    """Jet seen from above, nose at s = 0 pointing to -s, tail at s = length; t across the wings."""
    half = [(0.0, 0.0), (0.06, 0.04), (0.30, 0.05), (0.66, 0.56), (0.79, 0.55), (0.60, 0.05), (0.82, 0.05),
            (0.94, 0.24), (1.0, 0.23), (0.97, 0.035), (1.0, 0.0)]
    pts = half + [(s, -t) for s, t in reversed(half[1:-1])]
    return poly(*pts)[0] * length

def superellipse(cu, cz, a, b, n=2.6, k=40, taper=0.0):
    """Rounded housing: superellipse, narrowing towards the bottom by `taper` (fraction of the half width)."""
    th = np.linspace(0, 2 * np.pi, k, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    u = a * np.sign(c) * np.abs(c) ** (2 / n); z = b * np.sign(s) * np.abs(s) ** (2 / n)
    u = u * (1 - taper * np.clip(-z / b, 0, 1))
    return np.c_[cu + u, cz + z]

def disc(cu, cz, r, k=14):
    th = np.linspace(0, 2 * np.pi, k, endpoint=False)
    return np.c_[cu + r * np.cos(th), cz + r * np.sin(th)]

# ---------------- triangulate, cut small, cast onto the body ----------------
def triangulate(shape, maxedge):
    outer, holes = shape
    if _area(outer) < 0: outer = outer[::-1]
    holes = [h if _area(h) < 0 else h[::-1] for h in holes]
    verts = np.vstack([outer] + holes); ends = [len(outer)]
    for h in holes: ends.append(ends[-1] + len(h))
    idx = earcut.triangulate_float64(verts, np.array(ends, np.uint32)).reshape(-1, 3)
    tris = [verts[i] for i in idx]
    out = []
    while tris:
        t = tris.pop()
        e = [np.hypot(*(t[(i + 1) % 3] - t[i])) for i in range(3)]
        i = int(np.argmax(e))
        if e[i] <= maxedge: out.append(t); continue
        a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; m = (a + b) / 2
        tris += [np.array([a, m, c]), np.array([m, b, c])]
    return out

class Body:
    """The car body's triangles, for casting decals onto."""
    def __init__(self, M, keep=None):
        T, mats = [], []
        for m, L in M.t.items():
            for tr in L:
                P = np.array(tr)
                if keep is None or keep(P.mean(0)): T.append(P); mats.append(m)
        self.T = np.array(T); self.mats = mats
        self.e1 = self.T[:, 1] - self.T[:, 0]; self.e2 = self.T[:, 2] - self.T[:, 0]
        n = np.cross(self.e1, self.e2); self.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

    def cast(self, O, d):
        """First hit of rays from points O (N x 3) along direction d. Returns hit points, unit normals facing the ray,
        material names (None where nothing was hit)."""
        d = np.asarray(d, float); N = len(O)
        H = np.full((N, 3), np.nan); Nn = np.zeros((N, 3)); M = [None] * N
        p = np.cross(d, self.e2); det = np.einsum("ij,ij->i", self.e1, p)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        for c0 in range(0, N, 256):
            o = O[c0:c0 + 256]
            tv = o[:, None, :] - self.T[None, :, 0]
            u = np.einsum("nij,ij->ni", tv, p) * inv
            q = np.cross(tv, self.e1[None])
            v = (q @ d) * inv
            t = np.einsum("nij,ij->ni", q, self.e2) * inv
            good = ok[None] & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
            t = np.where(good, t, np.inf)
            k = np.argmin(t, axis=1)
            for r in range(len(o)):
                if np.isfinite(t[r, k[r]]):
                    H[c0 + r] = o[r] + t[r, k[r]] * d
                    nn = self.n[k[r]]; Nn[c0 + r] = nn if np.dot(nn, d) < 0 else -nn
                    M[c0 + r] = self.mats[k[r]]
        return H, Nn, M

def lay(M, body, mat, shapes, to3d, d, lift, maxedge=0.06, report=None):
    """Lay 2D `shapes` on `body`: to3d maps 2D points to ray origins (N x 3), d is the ray direction. Each corner sits
    `lift` metres off the surface. Returns the materials the corners landed on (for checks)."""
    tris = [t for sh in shapes for t in triangulate(sh, maxedge)]
    if not tris: return []
    P2 = np.vstack(tris)
    key = {}; uniq = []
    ix = []
    for p in P2:
        k = (round(p[0], 6), round(p[1], 6))
        if k not in key: key[k] = len(uniq); uniq.append(p)
        ix.append(key[k])
    U = np.array(uniq)
    H, Nn, mats = body.cast(to3d(U), d)
    P3 = H + Nn * lift
    for i in range(0, len(ix), 3):
        a, b, c = ix[i], ix[i + 1], ix[i + 2]
        if np.isnan(P3[[a, b, c]]).any(): continue
        A, B, C = P3[a], P3[b], P3[c]
        if np.dot(np.cross(B - A, C - A), -np.asarray(d, float)) < 0: B, C = C, B     # face out, towards the viewer
        M.tri(mat, A, B, C)
    return [m for m in mats if m is not None]
