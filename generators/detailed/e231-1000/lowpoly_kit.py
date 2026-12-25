"""Shared kit for the simplified low poly JR East cars (Japanese Trains mod).

Style: legacy train game look (A-Train, Trainz, Train Maker era). Flat colour panels, square cut windows you can see
through, a short window reveal, recessed doors, a basic lit interior (floor, lit ceiling, seat blocks), blocky bogies
and roof gear. Dimensions, door and window positions and the cab outlines are the same as the earlier detailed models.

Units are metres. Built Z-up with the car along +X from x=0 (coupler face) to x=20, then written to .glb as Y-up.
"""
import json, struct
from collections import defaultdict
from contextlib import contextmanager
import numpy as np
import mapbox_earcut as earcut

# material name: colour (sRGB 0-255), metal, rough, optional emissive strength, optional alpha
MAT = {
    "stain":   dict(c=(196, 200, 205), metal=0.45, rough=0.40),
    "leaf":    dict(c=(180, 184, 190), metal=0.45, rough=0.38),
    "reveal":  dict(c=(110, 114, 120), metal=0.3, rough=0.55),
    "roof":    dict(c=(150, 153, 157), metal=0.2, rough=0.7),
    "white":   dict(c=(244, 245, 241), metal=0.0, rough=0.45),
    "glass":   dict(c=(58, 80, 76), metal=0.2, rough=0.05, alpha=0.40),
    "cabgl":   dict(c=(24, 30, 36), metal=0.3, rough=0.05, alpha=0.55),
    "black":   dict(c=(24, 25, 28), metal=0.1, rough=0.6),
    "dark":    dict(c=(48, 49, 53), metal=0.2, rough=0.75),
    "equip":   dict(c=(64, 66, 70), metal=0.25, rough=0.6),
    "equip2":  dict(c=(84, 86, 91), metal=0.25, rough=0.55),
    "bogie":   dict(c=(46, 46, 50), metal=0.25, rough=0.7),
    "wheel":   dict(c=(118, 114, 108), metal=0.7, rough=0.4),
    "insul":   dict(c=(226, 214, 186), metal=0.0, rough=0.45),
    "panto":   dict(c=(86, 90, 96), metal=0.5, rough=0.4),
    "ac":      dict(c=(196, 198, 202), metal=0.3, rough=0.45),
    "grille":  dict(c=(70, 72, 76), metal=0.2, rough=0.6),
    "head":    dict(c=(255, 244, 214), emissive=6.0),
    "headoff": dict(c=(112, 110, 100), metal=0.5, rough=0.25),
    "tail":    dict(c=(255, 34, 24), emissive=6.0),
    "tailoff": dict(c=(100, 28, 24), metal=0.4, rough=0.3),
    "led_o":   dict(c=(255, 98, 22), emissive=5.0),
    "led_g":   dict(c=(52, 196, 140), emissive=4.0),
    "lining":  dict(c=(234, 232, 224), metal=0.0, rough=0.65),
    "ceiling": dict(c=(244, 244, 240), metal=0.0, rough=0.7),
    "floor":   dict(c=(150, 150, 146), metal=0.0, rough=0.85),
    "doorfl":  dict(c=(232, 196, 40), metal=0.0, rough=0.7),
    "seat":    dict(c=(52, 82, 160), metal=0.0, rough=0.85),
    "seatbase": dict(c=(168, 170, 174), metal=0.35, rough=0.45),
    "lightstrip": dict(c=(255, 252, 240), emissive=2.5),
    "desk":    dict(c=(72, 76, 82), metal=0.1, rough=0.6),
    "rubber":  dict(c=(30, 30, 32), metal=0.0, rough=0.9),
}

def A(*p): return np.array(p, float)

class Mesh:
    """Triangle soup grouped by material. Moving parts (door leaves) are kept apart in self.parts, each with its own
    triangles and an info dict (ref: pivot point, moves: [(u, displacement)] keyframes, u from 0 closed to 1 open)."""
    def __init__(self):
        self.t = defaultdict(list); self.parts = {}; self._cur = self.t
    @contextmanager
    def part(self, key, **info):
        """Everything drawn inside the with block goes to the moving part key instead of the fixed body."""
        if key not in self.parts: self.parts[key] = dict(t=defaultdict(list), info=info)
        prev = self._cur; self._cur = self.parts[key]["t"]
        try: yield
        finally: self._cur = prev
    def tri(self, m, a, b, c): self._cur[m].append((np.asarray(a, float), np.asarray(b, float), np.asarray(c, float)))
    def quad(self, m, a, b, c, d): self.tri(m, a, b, c); self.tri(m, a, c, d)
    def fan(self, m, P):
        for i in range(1, len(P) - 1): self.tri(m, P[0], P[i], P[i + 1])
    def holes(self, m, outer, holes, f):
        """Flat polygon with holes in its own 2D (u, v) space, mapped to 3D by f(u, v)."""
        verts = list(outer) + [v for h in holes for v in h]
        ends = [len(outer)]
        for h in holes: ends.append(ends[-1] + len(h))
        idx = earcut.triangulate_float64(np.array(verts, float), np.array(ends, np.uint32))
        P = [f(*v) for v in verts]
        for i in range(0, len(idx), 3): self.tri(m, P[idx[i]], P[idx[i + 1]], P[idx[i + 2]])
    def ring_wall(self, m, R0, R1, closed=True):
        n = len(R0)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            self.quad(m, R0[i], R0[j], R1[j], R1[i])
    def box(self, m, x0, x1, y0, y1, z0, z1, faces="all"):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        v = [A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z0), A(x0, y1, z0), A(x0, y0, z1), A(x1, y0, z1), A(x1, y1, z1), A(x0, y1, z1)]
        q = ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 2, 3))
        for k in (q if faces == "all" else q[1:5] if faces == "sides" else q[:5]):   # "top": skip the underside nobody sees; "sides": the four walls
            self.quad(m, *[v[i] for i in k])
    def prism(self, m, axis, c1, c2, r, h0, h1, n=8, caps=True, rot=0.0):
        """n-sided prism (low poly cylinder)."""
        ang = np.linspace(0, 2 * np.pi, n, endpoint=False) + rot
        def pt(h, a):
            if axis == "x": return A(h, c1 + r * np.cos(a), c2 + r * np.sin(a))
            if axis == "y": return A(c1 + r * np.cos(a), h, c2 + r * np.sin(a))
            return A(c1 + r * np.cos(a), c2 + r * np.sin(a), h)
        R0 = [pt(h0, a) for a in ang]; R1 = [pt(h1, a) for a in ang]
        self.ring_wall(m, R0, R1)
        if caps: self.fan(m, R0); self.fan(m, R1)
    def bar(self, m, a, b, w, t):
        """Square section bar from point a to point b."""
        a, b = A(*a), A(*b); d = b - a; d /= np.linalg.norm(d)
        ref = A(0, 1, 0) if abs(d[1]) < 0.9 else A(1, 0, 0)
        u = np.cross(d, ref); u /= np.linalg.norm(u); v = np.cross(d, u)
        R0 = [a + u * w / 2 + v * t / 2, a - u * w / 2 + v * t / 2, a - u * w / 2 - v * t / 2, a + u * w / 2 - v * t / 2]
        R1 = [p + (b - a) for p in R0]
        self.ring_wall(m, R0, R1); self.fan(m, R0); self.fan(m, R1)
    def extrude_xz(self, m, pts, y0, y1):
        """Polygon in the x-z plane extruded across y."""
        f0 = lambda x, z: A(x, y0, z); f1 = lambda x, z: A(x, y1, z)
        self.holes(m, pts, [], f0); self.holes(m, pts, [], f1)
        self.ring_wall(m, [f0(*p) for p in pts], [f1(*p) for p in pts])
    def mapped(self, fn):
        """Apply fn(point) to every vertex (used for the cab taper and for mirroring a car). Moving parts follow,
        with their pivot and open movements turned the same way."""
        for m, L in self.t.items():
            self.t[m] = [tuple(fn(p) for p in tr) for tr in L]
        for P in self.parts.values():
            for m, L in P["t"].items():
                P["t"][m] = [tuple(fn(p) for p in tr) for tr in L]
            I = P["info"]; r0 = np.asarray(I["ref"], float); r1 = fn(r0)
            I["moves"] = [(u, fn(r0 + np.asarray(v, float)) - r1) for u, v in I["moves"]]
            I["ref"] = r1

def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

def rrect(x0, x1, z0, z1, r=0.09, seg=2):
    """Rectangle with rounded corners (seg straight pieces per corner), anticlockwise like rect()."""
    r = min(r, (x1 - x0) / 2 - 1e-4, (z1 - z0) / 2 - 1e-4)
    out = []
    for cx, cz, a0 in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
        for k in range(seg + 1):
            t = np.radians(a0 + 90 * k / seg)
            out.append((cx + r * np.cos(t), cz + r * np.sin(t)))
    return out

WIN_R = 0.10     # corner radius of the side windows
DOOR_R = 0.07    # corner radius of the door windows

def clipz(poly, zmin=None, zmax=None):
    def clip(P, keep, inter):
        out = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            ka, kb = keep(a), keep(b)
            if ka: out.append(a)
            if ka != kb: out.append(inter(a, b))
        return out
    P = list(poly)
    if zmin is not None:
        P = clip(P, lambda p: p[1] >= zmin, lambda a, b: (a[0] + (b[0] - a[0]) * (zmin - a[1]) / (b[1] - a[1]), zmin))
    if zmax is not None:
        P = clip(P, lambda p: p[1] <= zmax, lambda a, b: (a[0] + (b[0] - a[0]) * (zmax - a[1]) / (b[1] - a[1]), zmax))
    return P

def loop(half): return [(-y, z) for y, z in half] + [(y, z) for y, z in reversed(half[:-1])]

# ---- body cross-section (same as the earlier models) ----
PTOP = 3.10        # the wall panels and doorways reach up to here; the strip between them and the roof edge is built apart
HALF = [(1.37, 0.93), (1.42, 1.30), (1.475, 1.55), (1.475, 3.10), (1.435, 3.25),
        (1.30, 3.365), (1.00, 3.465), (0.55, 3.55), (0.0, 3.575)]     # roof height from four photos of the real train
PROF = loop(HALF)
YB, ZB = HALF[0]      # the side wall ends here, level with the foot of the cab (side photo, drawing, two model railway photos); the sheet that closes the car underneath is at this height
HZ = np.array([z for _, z in HALF[:4]]); HY = np.array([y for y, _ in HALF[:4]])
def oy(z): return float(np.interp(z, HZ, HY))

END0, END1, CARLEN = 0.15, 19.85, 20.0
FLAT = 1.475
FLOOR = 1.165
LIN = 1.40            # inside face of the side wall
LTOP = 2.98           # top of the inside wall, where the ceiling starts
CEIL = [(LIN, LTOP), (1.22, 3.28), (0.85, 3.40), (0.0, 3.45)]
CEIL_LOOP = loop(CEIL)
XSECT = [(-LIN, FLOOR), (LIN, FLOOR), (LIN, LTOP), (1.22, 3.28), (0.85, 3.40), (0.0, 3.45), (-0.85, 3.40), (-1.22, 3.28), (-LIN, LTOP)]
DI = 0.06             # door recess
GW = 0.45             # half width of the gangway opening
LINER_Z0 = 1.30       # inside wall starts here (seats hide the rest)

def side_strip(M, m, s, x0, x1, za, zb, inset=0.0, off=0.0):
    """Strip on the outer side wall that follows the lower tumblehome."""
    zs = [za] + [z for z in HZ if za + 1e-6 < z < zb - 1e-6] + [zb]
    for a, b in zip(zs, zs[1:]):
        ya, yb = s * (oy(a) - inset + off), s * (oy(b) - inset + off)
        M.quad(m, A(x0, ya, a), A(x1, ya, a), A(x1, yb, b), A(x0, yb, b))

def roof_strip(M, x0, x1, side_mat="stain", roof_mat="roof", prof=PROF, zroof=3.24):
    top = [p for p in prof if p[1] >= PTOP - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        M.quad(roof_mat if min(z0, z1) >= zroof else side_mat, A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))

def uncut(a, b, bands):
    """The parts of the height a to b that no band covers. Bands lie in the wall's own surface, with no wall behind them, so they can't flicker from far away."""
    out = [(a, b)]
    for z0, z1, *_ in bands: out = [(p, q) for u, v in out for p, q in ((u, min(v, z0)), (max(u, z1), v)) if q - p > 1e-6]
    return out

def panel(M, s, a, b, windows, win_z, mat="stain", bands=(), top=()):
    """Side wall between doors. windows: (x0, x1, mullion fraction or None[, z0, z1]). bands: (z0, z1, material) painted on. top: more of them, drawn by the caller."""
    for u, v in uncut(ZB, 1.55, bands): side_strip(M, mat, s, a, b, u, v)
    holes = []
    for w in windows:
        z0, z1 = (w[3], w[4]) if len(w) > 3 else win_z
        holes.append(rrect(w[0], w[1], z0, z1, WIN_R))
    for z0, z1 in uncut(1.55, PTOP, [*bands, *top]): M.holes(mat, [(a, z0), (b, z0), (b, z1), (a, z1)], [h for h in holes if z0 < h[0][1] < z1], lambda u, v: A(u, s * FLAT, v))
    for w, h in zip(windows, holes):
        hz0, hz1 = min(v for _, v in h), max(v for _, v in h)
        M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        if w[2] is not None:
            xm = w[0] + (w[1] - w[0]) * w[2]
            M.quad("reveal", A(xm - 0.03, s * (FLAT - 0.025), hz0), A(xm + 0.03, s * (FLAT - 0.025), hz0),
                   A(xm + 0.03, s * (FLAT - 0.025), hz1), A(xm - 0.03, s * (FLAT - 0.025), hz1))
    for z0, z1, m in bands:
        side_strip(M, m, s, a, b, z0, z1)

def door(M, s, d, half=0.65, jamb=0.05, single=False, leaf_win=(1.88, 2.87), leaf_bands=(), top_bands=(), z1=2.95, wins=None,
         opens=True, slide=-1, win_r=None):
    """Recessed sliding door (single or double leaf) with square windows you can see through.
    opens: passenger door whose leaves are separate parts that slide open (False for crew doors, which stay shut).
    slide: direction a single leaf slides along x when it opens (double leaves part from the middle)."""
    x0, x1 = d - half, d + half
    z0 = 1.08
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        side_strip(M, "stain", s, ja, jb, ZB, 1.55)
        for u, v in uncut(1.55, PTOP, top_bands): M.quad("stain", A(ja, s * FLAT, u), A(jb, s * FLAT, u), A(jb, s * FLAT, v), A(ja, s * FLAT, v))
        for bz0, bz1, m in leaf_bands: side_strip(M, m, s, ja, jb, bz0, bz1, off=0.005)
    for u, v in uncut(z1, PTOP, top_bands): M.quad("stain", A(x0, s * FLAT, u), A(x1, s * FLAT, u), A(x1, s * FLAT, v), A(x0, s * FLAT, v))
    side_strip(M, "stain", s, x0, x1, ZB, z0)
    yl = s * (FLAT - DI)
    if wins is None:
        wins = [(x0 + 0.11, x1 - 0.11)] if single else [(x0 + 0.13, d - 0.11), (d + 0.11, x1 - 0.13)]
    # leaves: one, or two meeting at d
    spans = [(x0, x1, slide)] if single else [(x0, d, -1), (d, x1, 1)]
    for la, lb, dirn in spans:
        ctx = leaf(M, s, la, lb, dirn, group=("door", s, round(d, 3)), y=FLAT - DI) if opens else _nullpart()
        with ctx:
            side_strip(M, "leaf", s, la, lb, z0, 1.55, inset=DI)
            holes = [rrect(a, b, leaf_win[0], leaf_win[1], win_r or DOOR_R, 3 if win_r else 2) for a, b in wins if a >= la - 1e-6 and b <= lb + 1e-6]
            M.holes("leaf", [(la, 1.55), (lb, 1.55), (lb, z1), (la, z1)], holes, lambda u, v: A(u, yl, v))
            for h in holes:
                M.fan("glass", [A(u, yl, v) for u, v in h])      # level with the leaf, or the lining shows as a thin line round the pane
            if not single:
                e0, e1 = (d - 0.01, d) if lb <= d + 1e-9 else (d, d + 0.01)
                side_strip(M, "black", s, e0, e1, z0, z1, inset=DI - 0.004)
            for bz0, bz1, m in leaf_bands:
                side_strip(M, m, s, la, lb, bz0, bz1, inset=DI - 0.003)
    zs = [z0] + [z for z in HZ if z0 < z < z1] + [z1]
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("reveal", A(xe, s * oy(a), a), A(xe, s * oy(b), b), A(xe, s * (oy(b) - DI), b), A(xe, s * (oy(a) - DI), a))
    for z in (z0, z1):
        M.quad("reveal", A(x0, s * oy(z), z), A(x1, s * oy(z), z), A(x1, s * (oy(z) - DI), z), A(x0, s * (oy(z) - DI), z))
    for bz0, bz1, m in top_bands:
        y = s * FLAT
        M.quad(m, A(x0 - jamb, y, bz0), A(x1 + jamb, y, bz0), A(x1 + jamb, y, bz1), A(x0 - jamb, y, bz1))

@contextmanager
def _nullpart():
    yield

def end_wall(M, xe, sgn, prof=PROF, mat="stain"):
    """Car end with a gangway door (glazed)."""
    gw = rect(-GW, GW, FLOOR, 3.02)
    M.holes(mat, prof, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.25, 0.25, 2.1, 2.8, DOOR_R)
    M.holes("leaf", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("reveal", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])

def lining(M, s, x0, x1, doors, windows, door_half=0.65, door_top=2.95, z1=LTOP):
    """Inside face of one side wall, notched for the doors, with the window openings cut out."""
    out = [(x0, LINER_Z0)]
    for d in sorted(doors):
        a, b = d - door_half, d + door_half
        if a <= x0 or b >= x1: continue
        out += [(a, LINER_Z0), (a, door_top), (b, door_top), (b, LINER_Z0)]
    out += [(x1, LINER_Z0), (x1, z1), (x0, z1)]
    holes = [rrect(w[0], w[1], w[2], w[3], WIN_R) for w in windows if w[0] > x0 and w[1] < x1]
    M.holes("lining", out, holes, lambda u, v: A(u, s * LIN, v))

def shell_interior(M, x0, x1, doors, door_half=0.65, gang0=True, gang1=True, lights=True):
    """Floor, ceiling with lit strips, door floor marks, inside faces of the end walls and the door openings."""
    M.quad("floor", A(x0, -1.34, FLOOR), A(x1, -1.34, FLOOR), A(x1, 1.34, FLOOR), A(x0, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
    if lights:
        for s in (-1, 1):
            M.quad("lightstrip", A(x0 + 0.3, s * 0.62, 3.405), A(x1 - 0.3, s * 0.62, 3.405), A(x1 - 0.3, s * 0.80, 3.385), A(x0 + 0.3, s * 0.80, 3.385))
    gw = [rect(-GW, GW, FLOOR, 3.02)]
    if gang0: M.holes("lining", XSECT, gw, lambda u, v: A(x0, u, v))
    if gang1: M.holes("lining", XSECT, gw, lambda u, v: A(x1, u, v))
    for d in doors:
        for s in (-1, 1):
            M.quad("doorfl", A(d - door_half, s * 1.34, FLOOR + 0.003), A(d + door_half, s * 1.34, FLOOR + 0.003),
                   A(d + door_half, s * 1.02, FLOOR + 0.003), A(d - door_half, s * 1.02, FLOOR + 0.003))
            for xe in (d - door_half, d + door_half):
                M.quad("lining", A(xe, s * LIN, LINER_Z0), A(xe, s * LIN, 2.95), A(xe, s * (FLAT - DI), 2.95), A(xe, s * (FLAT - DI), LINER_Z0))
            M.quad("lining", A(d - door_half, s * LIN, 2.95), A(d + door_half, s * LIN, 2.95), A(d + door_half, s * (FLAT - DI), 2.95), A(d - door_half, s * (FLAT - DI), 2.95))

def bench(M, s, a, b, seat="seat"):
    """Longitudinal seat block: one cushion block and one back slab."""
    M.box("seatbase", a, b, s * (LIN - 0.44), s * (LIN - 0.01), FLOOR, 1.50, faces="top")
    M.box(seat, a, b, s * (LIN - 0.52), s * (LIN - 0.01), 1.50, 1.62, faces="top")
    M.box(seat, a, b, s * (LIN - 0.10), s * (LIN - 0.01), 1.62, 2.06, faces="top")

def screen(M, s, x, sg):
    """Seat end screen beside a door."""
    M.box("seatbase", x - sg * 0.04, x, s * (LIN - 0.58), s * (LIN - 0.01), FLOOR + 0.05, 2.30)

# ---- running gear and roof ----
def bogie(M, bc, motored):
    """Blocky bolsterless bogie: side frames, bolster, four octagonal wheels, axle boxes."""
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.30, 0.66), (bc - 0.60, 0.66), (bc - 0.42, 0.52), (bc + 0.42, 0.52), (bc + 0.60, 0.66),
                               (bc + 1.30, 0.66), (bc + 1.30, 0.84), (bc - 1.30, 0.84)], s * 0.90, s * 1.04)
        for wx in (bc - 1.05, bc + 1.05):
            # round wheels on 1,067 mm gauge: tread 0.50 to 0.62 out from the centre line, thin flange on the inside
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, 0.43 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(0.43, s * 0.50), rim(0.43, s * 0.62))   # tread
            M.fan("wheel", rim(0.43, s * 0.62))                               # outer face
            M.fan("wheel", rim(0.46, s * 0.50))                               # flange on the inside
            M.box("dark", wx - 0.16, wx + 0.16, s * 0.86, s * 1.10, 0.33, 0.55)
        M.box("rubber", bc - 0.24, bc + 0.24, s * 0.72, s * 1.20, 0.84, 0.98, faces="top")
    M.box("bogie", bc - 0.28, bc + 0.28, -0.90, 0.90, 0.56, 0.74)
    for wx in (bc - 1.05, bc + 1.05):
        M.prism("wheel", "y", wx, 0.43, 0.08, -0.90, 0.90, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.42, bc + side * 0.88, -0.45, 0.45, 0.32, 0.62)

def air_tank(M, a, b, zc=0.70, r=0.16):
    """Air tank on each side, hung from the floor on two flat straps."""
    for s in (-1, 1):
        M.prism("equip2", "x", s * 0.78, zc, r, a, b, n=6, rot=np.pi / 6)
        for x in (a + 0.2 * (b - a), b - 0.2 * (b - a)):
            M.quad("black", A(x - 0.04, s * 0.78, zc + r * 0.7), A(x + 0.04, s * 0.78, zc + r * 0.7), A(x + 0.04, s * 0.78, 1.0), A(x - 0.04, s * 0.78, 1.0))

def under(M, ctype, x0=0.4):
    """Underfloor equipment as plain boxes and tanks."""
    for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
    def eq(a, b, z0, m="equip", yw=1.16): M.box(m, a, b, -yw, yw, z0, 0.98)
    def tank(a, b): air_tank(M, a, b)
    if ctype == "Tc":
        tank(6.6, 8.0); eq(9.0, 10.0, 0.45, "equip2"); eq(10.1, 12.9, 0.50); eq(13.2, 14.2, 0.60, "equip2")
    elif ctype == "M":
        eq(5.8, 7.0, 0.55, "equip2"); eq(7.2, 9.6, 0.42); eq(9.8, 11.6, 0.42, "equip2"); eq(12.0, 14.6, 0.48)
    elif ctype == "Mp":
        eq(5.6, 9.4, 0.46); eq(9.9, 11.4, 0.44, "equip2"); eq(11.6, 14.2, 0.50); tank(14.5, 15.6)
    else:
        tank(6.0, 7.4); eq(9.2, 11.8, 0.58, "equip2"); eq(12.2, 13.4, 0.64)
    for bc in (3.1, 16.9): bogie(M, bc, ctype in ("M", "Mp"))

SINK = 0.03           # how far the foot of a roof part goes below the roof surface
def roof_z(y, half=HALF):
    """Height of the roof surface at y across the car (half: the body section from the side up to the centre line)."""
    top = [p for p in half if p[1] >= PTOP - 1e-6]
    return float(np.interp(-abs(y), [-a for a, _ in top], [b for _, b in top]))

def foot(y, half=HALF):
    """Height for the bottom edge of a roof part whose widest point is y from the centre line. The roof curves down
    towards the sides, so a flat base at the centre line's height leaves a gap under the outer edges."""
    return roof_z(y, half) - SINK

def roof_gear(M, cab, ac=(8.7, 12.3), vents=(3.2, 16.8), z=3.57, antenna=(1.30, 1.70)):
    """Air conditioning unit with two painted fan grilles, roof vents, train radio antenna on cab cars."""
    a0, a1 = ac
    zb = foot(1.02)      # the casing reaches down to the roof at its outer edges
    b = [A(a0, -1.02, zb), A(a1, -1.02, zb), A(a1, 1.02, zb), A(a0, 1.02, zb)]
    t = [A(a0 + 0.16, -0.96, z + 0.41), A(a1 - 0.16, -0.96, z + 0.41), A(a1 - 0.16, 0.96, z + 0.41), A(a0 + 0.16, 0.96, z + 0.41)]
    M.ring_wall("ac", b, t); M.fan("ac", t)
    for xc in (a0 + 0.85, a1 - 0.85):
        M.fan("grille", [A(xc + 0.36 * np.cos(a), 0.36 * np.sin(a), z + 0.415) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    for s in (-1, 1):
        M.quad("grille", A(a0 + 1.85, s * 1.005, z + 0.05), A(a1 - 0.25, s * 1.005, z + 0.05), A(a1 - 0.27, s * 0.965, z + 0.36), A(a0 + 1.87, s * 0.965, z + 0.36))
    for xv in vents:
        M.box("roof", xv - 0.45, xv + 0.45, -0.40, 0.40, 3.60, 3.70, faces="top")
    if cab:
        M.box("dark", antenna[0], antenna[1], -0.18, 0.18, 3.62, 3.66, faces="top")
        M.bar("dark", ((antenna[0] + antenna[1]) / 2, 0.0, 3.66), ((antenna[0] + antenna[1]) / 2, 0.0, 3.98), 0.05, 0.04)

def panto(M, px, raised=True, head_dx=-0.05):
    """Single arm pantograph built from bars."""
    for dx in (-0.72, 0.72):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.56 - 0.07, s * 0.56 + 0.07, foot(0.63), 3.82, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.82, px + 0.82, s * 0.50, s * 0.62, 3.82, 3.88)
    for dx in (-0.72, 0.72): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.62, 0.62, 3.82, 3.88)
    if raised:
        knee = (px + 0.95, 0.0, 4.36); head = (px + head_dx, 0.0, 4.96)
        M.bar("panto", (px - 0.55, 0.0, 3.94), knee, 0.06, 0.36)
        M.bar("panto", knee, head, 0.05, 0.05)
        M.box("dark", head[0] - 0.18, head[0] + 0.18, -0.70, 0.70, 4.95, 5.00)
    else:
        M.bar("panto", (px - 0.55, 0.0, 3.94), (px + 0.95, 0.0, 3.99), 0.06, 0.36)
        M.bar("panto", (px + 0.95, 0.0, 3.99), (px - 0.75, 0.0, 4.03), 0.05, 0.05)
        M.box("dark", px - 0.95, px - 0.59, -0.70, 0.70, 4.03, 4.08)

# ---- passenger doors that open ----
# Each passenger door leaf is its own node in the .glb, with its pivot at the middle of the leaf, and every car carries
# animation clips that slide the leaves open and shut (see write_glb). Crew and cab doors stay part of the body.
DOOR_OPEN_S = 2.0      # length of the doors_open_* clips, seconds
DOOR_CLOSE_S = 2.5     # length of the doors_close_* clips, seconds

def leaf(M, s, xa, xb, dirn, group, y, travel=None, plug=0.0, zc=2.0):
    """with leaf(...): draws one sliding door leaf from x = xa to xb on side s (+1 or -1 across the car). When the door
    opens the leaf slides dirn (+1 or -1 along the car) by travel (its own width unless given), into the wall pocket.
    plug: inward step taken before the slide (plug doors). group: any key shared by the leaves of one doorway.
    y: distance of the leaf from the centre line (for the pivot)."""
    travel = (xb - xa) if travel is None else travel
    if plug:
        moves = [(0.0, A(0, 0, 0)), (0.25, A(0, -s * plug, 0)), (1.0, A(dirn * travel, -s * plug, 0))]
    else:
        moves = [(0.0, A(0, 0, 0)), (1.0, A(dirn * travel, 0, 0))]
    return M.part(f"leaf{len(M.parts)}", kind="door", group=group, ref=A((xa + xb) / 2, s * y, zc), moves=moves)

def _ease(u): return u * u * (3 - 2 * u)

def door_track(moves, seconds, reverse=False, steps=8):
    """Key times and displacements for one leaf, eased within each stage of its movement."""
    T, V = [], []
    for (u0, v0), (u1, v1) in zip(moves, moves[1:]):
        for k in range(0 if not T else 1, steps + 1):
            f = k / steps; u = u0 + (u1 - u0) * f
            T.append(u); V.append(v0 + (v1 - v0) * _ease(f))
    T = np.array(T); V = np.array(V)
    if reverse: T = 1 - T[::-1]; V = V[::-1]
    return T * seconds, V

# ---- glTF writer ----
def lin(c):
    c = np.array(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist()

def _gl(p): return [float(p[0]), float(p[2]), float(-p[1])]          # build space (Z up) to glTF (Y up)

def write_glb(M, path, name, generator="JP Trains low poly builder"):
    """Writes the car: the fixed body as one mesh with one primitive per material (flat shading, face normals), and
    each passenger door leaf as a child node with its own mesh, pivot at the middle of the leaf. Adds the door clips
    doors_open_left/right/both and doors_close_left/right/both. Left and right are as seen looking towards the
    x = 0 end of the car (the front of a car that is not turned round). Returns the triangle count."""
    bin_ = bytearray(); views, accs, mats, matidx = [], [], [], {}
    used_ext = set(); ntri = [0]
    def add(arr, comp=5126, typ="VEC3", target=34962, minmax=False):
        off = len(bin_); b = np.ascontiguousarray(arr, np.float32).tobytes(); bin_.extend(b)
        while len(bin_) % 4: bin_.extend(b"\0")
        v = dict(buffer=0, byteOffset=off, byteLength=len(b))
        if target: v["target"] = target
        views.append(v)
        a = np.asarray(arr, np.float32).reshape(len(arr), -1)
        acc = dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=typ)
        if minmax: acc.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        accs.append(acc); return len(accs) - 1
    def material(m):
        if m in matidx: return matidx[m]
        d = MAT[m]; alpha = d.get("alpha", 1.0)
        mat = dict(name=m, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin(d["c"]) + [alpha],
                   metallicFactor=d.get("metal", 0.0), roughnessFactor=d.get("rough", 0.6)))
        if "emissive" in d:
            mat["emissiveFactor"] = lin(d["c"]); mat["pbrMetallicRoughness"]["baseColorFactor"] = [0.02, 0.02, 0.02, 1.0]
            if d["emissive"] > 1:
                mat["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": d["emissive"]}}
                used_ext.add("KHR_materials_emissive_strength")
        if alpha < 1: mat["alphaMode"] = "BLEND"
        matidx[m] = len(mats); mats.append(mat); return matidx[m]
    def mesh(T, origin=(0.0, 0.0, 0.0)):
        o = np.array(_gl(origin), np.float32); prims = []
        for m, L in sorted(T.items()):
            if not L: continue
            P = np.array([[[p[0], p[2], -p[1]] for p in tr] for tr in L], np.float32)
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ln = np.linalg.norm(n, axis=1)
            keep = ln > 1e-10; P = P[keep]; n = (n[keep] / ln[keep, None]).astype(np.float32)
            if not len(P): continue
            ntri[0] += len(P)
            pos = (P - o).reshape(-1, 3); nor = np.repeat(n[:, None, :], 3, axis=1).reshape(-1, 3)
            prims.append(dict(attributes=dict(POSITION=add(pos, minmax=True), NORMAL=add(nor)), material=material(m)))
        return prims
    meshes = [dict(name=name, primitives=mesh(M.t))]
    nodes = [dict(name=name, mesh=0)]
    # door leaves: side from the pivot, doors numbered from the x = 0 end, leaves a, b along x
    doors = {}
    for key, P in M.parts.items():
        I = P["info"]
        if I.get("kind") != "door": continue
        side = "left" if I["ref"][1] < 0 else "right"
        doors.setdefault((side, I["group"]), []).append(P)
    tracks = {"left": [], "right": []}; summary = {"left": [], "right": []}
    for side in ("left", "right"):
        groups = sorted([v for (sd, _), v in doors.items() if sd == side], key=lambda L: np.mean([p["info"]["ref"][0] for p in L]))
        for k, L in enumerate(groups, 1):
            L = sorted(L, key=lambda p: p["info"]["ref"][0]); entry = dict(number=k, leaves=[])
            for j, P in enumerate(L):
                I = P["info"]
                nm = f"door_{side[0].upper()}{k}" + ("abcd"[j] if len(L) > 1 else "")
                prims = mesh(P["t"], I["ref"])
                if not prims: continue
                meshes.append(dict(name=nm, primitives=prims))
                opened = I["moves"][-1][1]
                nodes.append(dict(name=nm, mesh=len(meshes) - 1, translation=_gl(I["ref"]),
                                  extras=dict(door=dict(side=side, number=k, leaf="abcd"[j] if len(L) > 1 else "",
                                                        openOffset=[round(v, 4) for v in _gl(opened)]))))
                tracks[side].append((len(nodes) - 1, I))
                entry["leaves"].append(nm)
            summary[side].append(entry)
    if len(nodes) > 1: nodes[0]["children"] = list(range(1, len(nodes)))
    anims = []
    if tracks["left"] or tracks["right"]:
        for verb, secs, rev in (("open", DOOR_OPEN_S, False), ("close", DOOR_CLOSE_S, True)):
            for which in ("left", "right", "both"):
                chans, samps, tcache = [], [], {}
                for side in (("left", "right") if which == "both" else (which,)):
                    for ni, I in tracks[side]:
                        T, V = door_track(I["moves"], secs, rev)
                        tk = tuple(np.round(T, 6))
                        if tk not in tcache: tcache[tk] = add(T.reshape(-1, 1), typ="SCALAR", target=None, minmax=True)
                        out = np.array([_gl(np.asarray(I["ref"]) + v) for v in V], np.float32)
                        samps.append(dict(input=tcache[tk], output=add(out, target=None), interpolation="LINEAR"))
                        chans.append(dict(sampler=len(samps) - 1, target=dict(node=ni, path="translation")))
                if chans: anims.append(dict(name=f"doors_{verb}_{which}", channels=chans, samplers=samps))
        nodes[0]["extras"] = dict(doors=dict(
            left=summary["left"], right=summary["right"],
            sides="left and right as seen looking towards the x = 0 end of the car (glTF +Z is left, -Z is right); swap them for a car with flip true in formation.json",
            clips=[a["name"] for a in anims], openSeconds=DOOR_OPEN_S, closeSeconds=DOOR_CLOSE_S))
    gl = dict(asset=dict(version="2.0", generator=generator), scene=0, scenes=[dict(nodes=[0])],
              nodes=nodes, meshes=meshes, materials=mats,
              accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))])
    if anims: gl["animations"] = anims
    if used_ext: gl["extensionsUsed"] = sorted(used_ext)
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942)); f.write(bin_)
    return ntri[0]

# ---- lofted solids (skirts, bumpers) ----
def insert_z(poly, zs):
    """Add a vertex wherever an edge of poly crosses one of the heights zs."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        out.append(a)
        lo, hi = sorted((a[1], b[1]))
        cuts = sorted((z for z in zs if lo + 1e-6 < z < hi - 1e-6), reverse=(a[1] > b[1]))
        for z in cuts:
            t = (z - a[1]) / (b[1] - a[1]); out.append((a[0] + (b[0] - a[0]) * t, z))
    return out

def loft(M, mat, poly, xa, xb, s=1, kinks=(), cap_mat=None):
    """Front outline poly (u, v) in the y-z plane, pushed back from x = xa(v) to x = xb(v); y = s * u.
    kinks: heights where xa or xb bend, so each cap piece stays flat."""
    P = insert_z(poly, kinks)
    zs = [None] + sorted(kinks) + [None]
    for f, m in ((xa, cap_mat or mat), (xb, mat)):
        for z0, z1 in zip(zs, zs[1:]):
            piece = clipz(P, z0, z1)
            if len(piece) >= 3: M.holes(m, piece, [], lambda u, v, f=f: A(f(v), s * u, v))
    M.ring_wall(mat, [A(xa(v), s * u, v) for u, v in P], [A(xb(v), s * u, v) for u, v in P])

def pw(pts):
    """Piecewise linear function of height from (z, value) pairs."""
    zz = [p[0] for p in pts]; vv = [p[1] for p in pts]
    return lambda z: float(np.interp(z, zz, vv))
