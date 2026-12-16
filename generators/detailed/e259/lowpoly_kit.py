"""Shared kit for the simplified low poly JR East cars (Japanese Trains mod, Subway Builder 2).

Style: legacy train game look (A-Train, Trainz, Train Maker era). Flat colour panels, square cut windows you can see
through, a short window reveal, recessed doors, a basic lit interior (floor, lit ceiling, seat blocks), blocky bogies
and roof gear. Dimensions, door and window positions and the cab outlines are the same as the earlier detailed models.

Units are metres. Built Z-up with the car along +X from x=0 (coupler face) to x=20, then written to .glb as Y-up.
"""
import json, struct
from collections import defaultdict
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
    """Triangle soup grouped by material."""
    def __init__(self): self.t = defaultdict(list)
    def tri(self, m, a, b, c): self.t[m].append((np.asarray(a, float), np.asarray(b, float), np.asarray(c, float)))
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
        for k in (q if faces == "all" else q[:5]):   # "top": skip the underside nobody sees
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
        """Apply fn(point) to every vertex (used for the cab taper and for mirroring a car)."""
        for m, L in self.t.items():
            self.t[m] = [tuple(fn(p) for p in tr) for tr in L]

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
HALF = [(1.30, 1.05), (1.42, 1.30), (1.475, 1.55), (1.475, 3.10), (1.43, 3.28),
        (1.30, 3.41), (1.00, 3.53), (0.55, 3.625), (0.0, 3.655)]
PROF = loop(HALF)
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

def roof_strip(M, x0, x1, side_mat="stain", roof_mat="roof", prof=PROF, zroof=3.27):
    top = [p for p in prof if p[1] >= 3.10 - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        M.quad(roof_mat if min(z0, z1) >= zroof else side_mat, A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))

def panel(M, s, a, b, windows, win_z, mat="stain", bands=()):
    """Side wall between doors. windows: (x0, x1, mullion fraction or None[, z0, z1]). bands: (z0, z1, material) painted on."""
    side_strip(M, mat, s, a, b, 1.05, 1.55)
    holes = []
    for w in windows:
        z0, z1 = (w[3], w[4]) if len(w) > 3 else win_z
        holes.append(rrect(w[0], w[1], z0, z1, WIN_R))
    M.holes(mat, [(a, 1.55), (b, 1.55), (b, 3.10), (a, 3.10)], holes, lambda u, v: A(u, s * FLAT, v))
    for w, h in zip(windows, holes):
        hz0, hz1 = min(v for _, v in h), max(v for _, v in h)
        M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        if w[2] is not None:
            xm = w[0] + (w[1] - w[0]) * w[2]
            M.quad("reveal", A(xm - 0.03, s * (FLAT - 0.025), hz0), A(xm + 0.03, s * (FLAT - 0.025), hz0),
                   A(xm + 0.03, s * (FLAT - 0.025), hz1), A(xm - 0.03, s * (FLAT - 0.025), hz1))
    for z0, z1, m in bands:
        side_strip(M, m, s, a, b, z0, z1, off=0.005)

def door(M, s, d, half=0.65, jamb=0.05, single=False, leaf_win=(1.88, 2.87), leaf_bands=(), top_bands=(), z1=2.95, wins=None):
    """Recessed sliding door (single or double leaf) with square windows you can see through."""
    x0, x1 = d - half, d + half
    z0 = 1.08
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        side_strip(M, "stain", s, ja, jb, 1.05, 1.55)
        M.quad("stain", A(ja, s * FLAT, 1.55), A(jb, s * FLAT, 1.55), A(jb, s * FLAT, 3.10), A(ja, s * FLAT, 3.10))
        for bz0, bz1, m in leaf_bands: side_strip(M, m, s, ja, jb, bz0, bz1, off=0.005)
    M.quad("stain", A(x0, s * FLAT, z1), A(x1, s * FLAT, z1), A(x1, s * FLAT, 3.10), A(x0, s * FLAT, 3.10))
    side_strip(M, "stain", s, x0, x1, 1.05, z0)
    side_strip(M, "leaf", s, x0, x1, z0, 1.55, inset=DI)
    yl = s * (FLAT - DI)
    if wins is None:
        wins = [(x0 + 0.11, x1 - 0.11)] if single else [(x0 + 0.13, d - 0.11), (d + 0.11, x1 - 0.13)]
    holes = [rrect(a, b, leaf_win[0], leaf_win[1], DOOR_R) for a, b in wins]
    M.holes("leaf", [(x0, 1.55), (x1, 1.55), (x1, z1), (x0, z1)], holes, lambda u, v: A(u, yl, v))
    for h in holes:
        M.fan("glass", [A(u, yl - s * 0.01, v) for u, v in h])
    zs = [z0] + [z for z in HZ if z0 < z < z1] + [z1]
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("reveal", A(xe, s * oy(a), a), A(xe, s * oy(b), b), A(xe, s * (oy(b) - DI), b), A(xe, s * (oy(a) - DI), a))
    for z in (z0, z1):
        M.quad("reveal", A(x0, s * oy(z), z), A(x1, s * oy(z), z), A(x1, s * (oy(z) - DI), z), A(x0, s * (oy(z) - DI), z))
    if not single:
        side_strip(M, "black", s, d - 0.01, d + 0.01, z0, z1, inset=DI - 0.004)
    for bz0, bz1, m in leaf_bands:
        side_strip(M, m, s, x0, x1, bz0, bz1, inset=DI - 0.003)
    for bz0, bz1, m in top_bands:
        y = s * (FLAT + 0.005)
        M.quad(m, A(x0 - jamb, y, bz0), A(x1 + jamb, y, bz0), A(x1 + jamb, y, bz1), A(x0 - jamb, y, bz1))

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

def under(M, ctype, x0=0.4):
    """Underfloor equipment as plain boxes and tanks."""
    for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
    def eq(a, b, z0, m="equip", yw=1.16): M.box(m, a, b, -yw, yw, z0, 0.98)
    def tank(a, b, zc=0.70, r=0.16):
        for s in (-1, 1): M.prism("equip2", "x", s * 0.78, zc, r, a, b, n=6, rot=np.pi / 6)
    if ctype == "Tc":
        tank(6.6, 8.0); eq(9.0, 10.0, 0.45, "equip2"); eq(10.1, 12.9, 0.50); eq(13.2, 14.2, 0.60, "equip2")
    elif ctype == "M":
        eq(5.8, 7.0, 0.55, "equip2"); eq(7.2, 9.6, 0.42); eq(9.8, 11.6, 0.42, "equip2"); eq(12.0, 14.6, 0.48)
    elif ctype == "Mp":
        eq(5.6, 9.4, 0.46); eq(9.9, 11.4, 0.44, "equip2"); eq(11.6, 14.2, 0.50); tank(14.5, 15.6)
    else:
        tank(6.0, 7.4); eq(9.2, 11.8, 0.58, "equip2"); eq(12.2, 13.4, 0.64)
    for bc in (3.1, 16.9): bogie(M, bc, ctype in ("M", "Mp"))

def roof_gear(M, cab, ac=(8.7, 12.3), vents=(3.2, 16.8), z=3.57, antenna=(1.30, 1.70)):
    """Air conditioning unit with two painted fan grilles, roof vents, train radio antenna on cab cars."""
    a0, a1 = ac
    b = [A(a0, -1.02, z), A(a1, -1.02, z), A(a1, 1.02, z), A(a0, 1.02, z)]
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

def panto(M, px, raised=True):
    """Single arm pantograph built from bars."""
    for dx in (-0.72, 0.72):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.56 - 0.07, s * 0.56 + 0.07, 3.62, 3.82, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.82, px + 0.82, s * 0.50, s * 0.62, 3.82, 3.88)
    for dx in (-0.72, 0.72): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.62, 0.62, 3.82, 3.88)
    if raised:
        knee = (px + 0.95, 0.0, 4.36); head = (px - 0.05, 0.0, 4.96)
        M.bar("panto", (px - 0.55, 0.0, 3.94), knee, 0.06, 0.36)
        M.bar("panto", knee, head, 0.05, 0.05)
        M.box("dark", head[0] - 0.18, head[0] + 0.18, -0.70, 0.70, 4.95, 5.00)
    else:
        M.bar("panto", (px - 0.55, 0.0, 3.94), (px + 0.95, 0.0, 3.99), 0.06, 0.36)
        M.bar("panto", (px + 0.95, 0.0, 3.99), (px - 0.75, 0.0, 4.03), 0.05, 0.05)
        M.box("dark", px - 0.95, px - 0.59, -0.70, 0.70, 4.03, 4.08)

# ---- glTF writer ----
def lin(c):
    c = np.array(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist()

def write_glb(M, path, name, generator="JP Trains low poly builder"):
    """Writes one mesh with one primitive per material. Flat shading (face normals). Returns the triangle count."""
    bin_ = bytearray(); views, accs, prims, mats = [], [], [], []
    used_ext = set(); ntri = 0
    for m, L in sorted(M.t.items()):
        if not L: continue
        P = np.array([[[p[0], p[2], -p[1]] for p in tr] for tr in L], np.float32)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ln = np.linalg.norm(n, axis=1)
        keep = ln > 1e-10; P = P[keep]; n = (n[keep] / ln[keep, None]).astype(np.float32)
        if not len(P): continue
        ntri += len(P)
        pos = P.reshape(-1, 3); nor = np.repeat(n[:, None, :], 3, axis=1).reshape(-1, 3)
        for arr, typ in ((pos, "POSITION"), (nor, "NORMAL")):
            off = len(bin_); b = arr.astype(np.float32).tobytes(); bin_ += b
            while len(bin_) % 4: bin_ += b"\0"
            views.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=34962))
            acc = dict(bufferView=len(views) - 1, componentType=5126, count=len(arr), type="VEC3")
            if typ == "POSITION": acc.update(min=arr.min(0).tolist(), max=arr.max(0).tolist())
            accs.append(acc)
        prims.append(dict(attributes=dict(POSITION=len(accs) - 2, NORMAL=len(accs) - 1), material=len(mats)))
        d = MAT[m]; alpha = d.get("alpha", 1.0)
        mat = dict(name=m, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin(d["c"]) + [alpha],
                   metallicFactor=d.get("metal", 0.0), roughnessFactor=d.get("rough", 0.6)))
        if "emissive" in d:
            mat["emissiveFactor"] = lin(d["c"]); mat["pbrMetallicRoughness"]["baseColorFactor"] = [0.02, 0.02, 0.02, 1.0]
            if d["emissive"] > 1:
                mat["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": d["emissive"]}}
                used_ext.add("KHR_materials_emissive_strength")
        if alpha < 1: mat["alphaMode"] = "BLEND"
        mats.append(mat)
    gl = dict(asset=dict(version="2.0", generator=generator), scene=0, scenes=[dict(nodes=[0])],
              nodes=[dict(name=name, mesh=0)], meshes=[dict(name=name, primitives=prims)], materials=mats,
              accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))])
    if used_ext: gl["extensionsUsed"] = sorted(used_ext)
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942)); f.write(bin_)
    return ntri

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
