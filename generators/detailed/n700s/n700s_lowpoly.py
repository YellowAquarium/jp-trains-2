"""Low poly JR Central N700S (Tokaido J set, 16 cars) for the Japanese Trains mod, Subway Builder 2.

Same style and kit as the earlier low poly sets (lowpoly_kit.py): flat colour panels, see-through side windows with a
basic lit interior, blocky bogies. Units are metres, built Z-up with the car along +X, written to .glb as Y-up.
Cab cars: the nose tip is at x = 0 and the car runs to the coupler face at x = 27.35.
Intermediate cars: coupler face to coupler face, x = 0 to 25.0.
"""
import sys, json, os
import numpy as np
import mapbox_earcut as earcut
from lowpoly_kit import Mesh, A, MAT, rrect, rect, write_glb, panto

# extra materials for this set
MAT.update({
    "white":  dict(c=(243, 244, 242), metal=0.05, rough=0.35),
    "blue":   dict(c=(18, 58, 148), metal=0.05, rough=0.35),
    "screen": dict(c=(20, 27, 36), metal=0.35, rough=0.06),
    "cover":  dict(c=(118, 122, 128), metal=0.2, rough=0.6),
    "under":  dict(c=(70, 72, 77), metal=0.2, rough=0.7),
    "seatg":  dict(c=(122, 98, 80), metal=0.0, rough=0.85),
    "seat":   dict(c=(46, 74, 150), metal=0.0, rough=0.85),
    "carpet": dict(c=(96, 92, 104), metal=0.0, rough=0.9),
})

# ---------------- body cross-section (half, from the bottom centre round to the roof centre) ----------------
# The white shell stops at 0.73 m; below it the grey skirt (see skirt()) runs the whole length of every car.
# Points 0 to 2 are the hidden underside; point 3 is the white/grey line along the side.
HB = [(0.0, 0.72), (1.25, 0.72), (1.50, 0.725), (1.575, 0.73), (1.68, 1.50), (1.68, 2.62), (1.67, 2.95), (1.64, 3.18),
      (1.56, 3.36), (1.40, 3.49), (1.05, 3.57), (0.55, 3.60), (0.0, 3.60)]
HALF_W = 1.68            # 3,360 mm body width
FLAT0, FLAT1 = 1.50, 2.62  # flat (vertical) part of the side wall, where the windows are
WIN_Z = (2.05, 2.57)     # side windows
BAND = (1.785, 1.925)      # Tokaido blue: thick line below the windows
THIN = (1.565, 1.63)     # thin line below it
FLOOR = 1.30
LIN = 1.58               # inside face of the side wall
DOOR_Z = (1.20, 3.15)
DOOR_WIN = (2.38, 2.99)

def hb_roof(h):
    """Body section with the roof lowered to height h (the cab car's front section is 3,500 mm high)."""
    return [(y, z if z <= FLAT1 else FLAT1 + (z - FLAT1) * (h - FLAT1) / (3.60 - FLAT1)) for y, z in HB]

def ring(half, x):
    """Closed loop of 3D points: left side bottom to top, then right side top to bottom."""
    L = [A(x, -y, z) for y, z in half]
    R = [A(x, y, z) for y, z in reversed(half[1:-1])]
    return L + R

# ---------------- nose (dual supreme wing) ----------------
# Half sections at stations along the nose, measured back from the tip. 13 points each, same order as HB.
# Point 4 is the wing edge (widest point low down), 10 to 12 the cab canopy.
def tip_ring(zc=1.00, w=0.30, h=0.18):
    return [(w * np.cos(a), zc + h * np.sin(a)) for a in np.radians(np.linspace(-90, 90, 13))]

NOSE = [
    (0.00, tip_ring(w=0.15, h=0.10, zc=0.97)),
    (0.25, [(0, .45), (.45, .46), (.75, .56), (.90, .80), (.96, .98), (.95, 1.12), (.90, 1.22), (.80, 1.29), (.68, 1.33), (.50, 1.33), (.30, 1.345), (.15, 1.355), (0, 1.36)]),
    (0.80, [(0, .24), (.70, .25), (1.05, .37), (1.20, .66), (1.29, .95), (1.27, 1.30), (1.17, 1.52), (1.05, 1.60), (.88, 1.62), (.65, 1.63), (.42, 1.60), (.20, 1.615), (0, 1.62)]),
    (1.60, [(0, .15), (.85, .155), (1.25, .24), (1.38, .55), (1.47, .95), (1.46, 1.40), (1.36, 1.70), (1.24, 1.82), (1.08, 1.85), (.85, 1.86), (.55, 1.82), (.28, 1.86), (0, 1.88)]),
    (3.00, [(0, .11), (.95, .115), (1.38, .21), (1.52, .50), (1.60, 1.00), (1.59, 1.55), (1.49, 1.90), (1.38, 2.06), (1.22, 2.12), (1.00, 2.14), (.62, 2.17), (.30, 2.225), (0, 2.25)]),
    (4.60, [(0, .11), (1.00, .11), (1.44, .23), (1.59, .60), (1.65, 1.10), (1.645, 1.80), (1.57, 2.20), (1.47, 2.38), (1.30, 2.45), (1.05, 2.48), (.74, 2.50), (.50, 2.70), (0, 2.78)]),
    (4.90, [(0, .23), (1.01, .23), (1.45, .33), (1.61, .74), (1.63, 1.12), (1.63, 1.86), (1.58, 2.25), (1.48, 2.45), (1.31, 2.52), (1.07, 2.56), (.76, 2.58), (.51, 2.77), (0, 2.86)]),
    (6.20, [(0, .72), (1.25, .72), (1.50, .725), (1.578, .73), (1.665, 1.55), (1.665, 2.40), (1.63, 2.70), (1.55, 2.90), (1.42, 3.00), (1.20, 3.06), (.85, 3.08), (.55, 3.17), (0, 3.20)]),
    (7.80, [(0, .72), (1.25, .72), (1.50, .725), (1.578, .73), (1.675, 1.55), (1.675, 2.60), (1.655, 2.86), (1.60, 3.04), (1.49, 3.19), (1.29, 3.29), (.95, 3.34), (.50, 3.36), (0, 3.37)]),
    (8.90, hb_roof(3.50)),
    (9.60, hb_roof(3.53)),
    (10.70, hb_roof(3.60)),
]
NOSE_LEN = 10.70

# N700S: sharp edges raised along both sides of the nose (JR Central design sheet: エッジを立てた形状).
# Point 7, the corner where the wing side turns into the nose top, is pushed out so the flat shading shows a crease.
EDGE = {0.25: 0.025, 0.80: 0.05, 1.60: 0.06, 3.00: 0.05, 4.60: 0.025, 4.90: 0.012}
def _edge(sec, d, j=7):
    sec = list(sec); (y6, z6), (y8, z8) = sec[j - 1], sec[j + 1]
    n = np.array([z8 - z6, -(y8 - y6)]); n = n / np.linalg.norm(n)
    if n[0] + n[1] < 0: n = -n
    y, z = sec[j]; sec[j] = (y + n[0] * d, z + n[1] * d)
    return sec
# Cab canopy (raised cab): points 8 to 11 give a valley inside the wing edge and a narrower, steeper-sided canopy,
# so the cab stands clear of the nose as in the head-on photos and the N700S CG. The centre line (point 12), the
# wing edge (point 7) and everything below it are unchanged, so the side and front outlines stay as fitted.
CANOPY = {
    0.80: [(.78, 1.645), (.40, 1.55), (.22, 1.615), (.11, 1.62)],
    1.60: [(1.06, 1.86), (.58, 1.69), (.34, 1.83), (.17, 1.875)],
    3.00: [(1.18, 2.08), (.85, 1.78), (.62, 2.12), (.33, 2.235)],
    4.60: [(1.28, 2.38), (1.12, 2.02), (.86, 2.56), (.55, 2.77)],
    4.90: [(1.30, 2.45), (1.14, 2.09), (.87, 2.65), (.57, 2.845)],
    6.20: [(1.40, 2.92), (1.20, 2.50), (.88, 3.03), (.62, 3.19)],
    7.80: [(1.48, 3.16), (1.28, 2.88), (.94, 3.25), (.60, 3.36)],
    8.90: [(1.55, 3.29), (1.37, 3.25), (1.04, 3.44), (.56, 3.48)],
}
NOSE = [(x, h[:8] + CANOPY[x] + h[12:] if x in CANOPY else h) for x, h in NOSE]
NOSE = [(x, _edge(h, EDGE[x]) if x in EDGE else h) for x, h in NOSE]

# Grey lower hull: on the low nose, point 3 is moved onto the white/grey line (0.78 m behind the tip, 0.74 m at 4.6 m),
# so everything below point 3 is grey on every section, nose and body alike.
GREY_J = 3
def _grey_line(sec, z):
    sec = list(sec)
    for (ya, za), (yb, zb) in zip(sec[2:5], sec[3:5]):
        if za <= z <= zb:
            sec[3] = (ya + (yb - ya) * (z - za) / (zb - za), z); break
    return sec
NOSE = [(x, _grey_line(h, float(np.interp(x, [0.25, 4.60], [0.78, 0.74]))) if 0 < x <= 4.60 else h) for x, h in NOSE]
CREW_X, PASS_X = 8.00, 9.05     # crew door and front passenger door centres
NOSE_X = [0.0, 0.02, 0.08, 0.16, 0.25, 0.50, 0.80, 1.20, 1.60, 2.20, 3.00, 3.80, 4.60, 5.40, 6.20, 7.00, 7.80, 8.70, 9.55, 9.62, 10.70]
SKIRT_END = 10.70      # the nose skirt covers the front bogie and runs into the body skirt at the end of the nose
ZB = [(3.0, 0.11), (4.6, 0.11), (7.45, 0.12), (9.6, 0.155), (10.7, 0.20)]
SKIRT = [(0.0, 0.20), (1.40, 0.24), (1.52, 0.45), (1.575, 0.73)]   # body skirt, bottom centre to the white/grey line

def _nose_table(x):
    if x <= NOSE[0][0]: return NOSE[0][1]
    if x < NOSE[1][0]:     # rounded tip: the section grows like a cap, not linearly
        t = (x / NOSE[1][0]) ** 0.5
        return [(ya + (yb - ya) * t, za + (zb - za) * t) for (ya, za), (yb, zb) in zip(NOSE[0][1], NOSE[1][1])]
    for (xa, ha), (xb, hb) in zip(NOSE, NOSE[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            return [(ya + (yb - ya) * t, za + (zb - za) * t) for (ya, za), (yb, zb) in zip(ha, hb)]
    return NOSE[-1][1]

def nose_half(x):
    h = _nose_table(x)
    if 4.6 < x <= SKIRT_END:      # skirt over the front bogie, blending from the low nose into the body skirt
        zb = float(np.interp(x, [p[0] for p in ZB], [p[1] for p in ZB]))
        s = min(max((x - 4.6) / (SKIRT_END - 4.6), 0.0), 1.0)
        h = [(0.0, zb), (1.00 + 0.40 * s, zb + 0.04 * s), (1.44 + 0.08 * s, zb + 0.12 + 0.13 * s)] + h[3:]
    return h

class Surface:
    """Grid of rings (stations along x, 26 points round each ring) that the nose mesh is built from.
    Decals (windscreen, blue lines, lamps, door outlines) are cut to the grid cells and laid just above them."""
    def __init__(self, xs, half_fn, sx=1.0):
        self.xs = list(xs); self.sx = sx
        self.H = [half_fn(x) for x in xs]
    def P(self, i, side, j):
        y, z = self.H[i][j]
        return A(self.sx * self.xs[i], side * y, z)
    def build(self, M, mat="white", cap=True, lower=("cover", GREY_J)):
        n = len(self.xs)
        for i in range(n - 1):
            for side in (-1, 1):
                for j in range(12):
                    a, b = self.P(i, side, j), self.P(i, side, j + 1)
                    c, d = self.P(i + 1, side, j + 1), self.P(i + 1, side, j)
                    m = lower[0] if j < lower[1] else mat
                    if side < 0: M.quad(m, a, b, c, d)
                    else: M.quad(m, a, d, c, b)
        if cap:
            R = [self.P(0, -1, j) for j in range(13)] + [self.P(0, 1, j) for j in range(11, 0, -1)]
            M.fan(mat, R)
    def at(self, x, t, side):
        """Point on the faceted surface at station position x and section position t (0 to 12)."""
        xs = self.xs
        i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); j = int(np.clip(np.floor(t), 0, 11))
        u = (x - xs[i]) / (xs[i + 1] - xs[i]); v = t - j
        p00, p01 = self.P(i, side, j), self.P(i, side, j + 1)
        p10, p11 = self.P(i + 1, side, j), self.P(i + 1, side, j + 1)
        # pick the triangle of the quad the point is in (quads are split along p00-p11)
        if u >= v: p = p00 + u * (p10 - p00) + v * (p11 - p10)
        else: p = p00 + v * (p01 - p00) + u * (p11 - p01)
        nrm = np.cross(p10 - p00, p01 - p00) * (-side)
        if t >= 11.999: nrm[1] = 0.0     # on the centre line both halves share one normal, so decals meet without a seam
        nrm = nrm / (np.linalg.norm(nrm) + 1e-12)
        return p, nrm
    def decal(self, M, mat, poly, side, off=0.012):
        """poly: outline in (x, t) space. Cut to the grid cells, each piece laid flat on its facet."""
        xs = self.xs
        for i in range(len(xs) - 1):
            for j in range(12):
                piece = clip_rect(poly, xs[i], xs[i + 1], j, j + 1)
                if len(piece) < 3: continue
                idx = earcut.triangulate_float64(np.array(piece, float), np.array([len(piece)], np.uint32))
                P = []
                for x, t in piece:
                    p, n = self.at(min(max(x, xs[i]), xs[i + 1]), min(max(t, j), j + 1), side)
                    P.append(p + n * off)
                for k in range(0, len(idx), 3):
                    a, b, c = P[idx[k]], P[idx[k + 1]], P[idx[k + 2]]
                    M.tri(mat, a, b, c)

def clip_rect(poly, x0, x1, t0, t1):
    P = list(poly)
    for keep, inter in (
        (lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))),
        (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0]))),
        (lambda p: p[1] >= t0, lambda a, b: (a[0] + (b[0] - a[0]) * (t0 - a[1]) / (b[1] - a[1]), t0)),
        (lambda p: p[1] <= t1, lambda a, b: (a[0] + (b[0] - a[0]) * (t1 - a[1]) / (b[1] - a[1]), t1))):
        out = []
        for k in range(len(P)):
            a, b = P[k], P[(k + 1) % len(P)]
            ka, kb = keep(a), keep(b)
            if ka: out.append(a)
            if ka != kb: out.append(inter(a, b))
        P = out
        if len(P) < 3: return []
    # drop repeated points
    Q = []
    for p in P:
        if not Q or abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1]) > 1e-9: Q.append(p)
    if len(Q) > 2 and abs(Q[0][0] - Q[-1][0]) + abs(Q[0][1] - Q[-1][1]) < 1e-9: Q.pop()
    return Q if len(Q) >= 3 else []

def t_of_z(half, z, j0=1, j1=8):
    """Section position t (0 to 12) of height z on the side of a half section."""
    zz = [half[j][1] for j in range(j0, j1 + 1)]
    return float(np.interp(z, zz, np.arange(j0, j1 + 1)))

def smooth(pts, n=6):
    """Rounded polygon through control points (closed Chaikin corner cutting)."""
    P = [tuple(p) for p in pts]
    for _ in range(2):
        Q = []
        for k in range(len(P)):
            a, b = np.array(P[k]), np.array(P[(k + 1) % len(P)])
            Q += [tuple(0.75 * a + 0.25 * b), tuple(0.25 * a + 0.75 * b)]
        P = Q
    return P

# ---------------- body pieces on the constant section ----------------
def side_band_t(z):
    """t on the body section for a height z on the side."""
    return t_of_z(HB, z, 1, 8)

def body_shell(M, x0, x1, windows, half=HB, mat="white"):
    """Constant-section body from x0 to x1: strips round the section, the flat side wall with window holes,
    blue lines, window reveals and glass."""
    for side in (-1, 1):
        for j in range(12):
            (ya, za), (yb, zb) = half[j], half[j + 1]
            if abs(za - FLAT0) < 1e-6 and abs(zb - FLAT1) < 1e-6: continue
            a, b, c, d = A(x0, side * ya, za), A(x0, side * yb, zb), A(x1, side * yb, zb), A(x1, side * ya, za)
            if side < 0: M.quad(mat, a, b, c, d)
            else: M.quad(mat, a, d, c, b)
        holes = [rrect(a, b, WIN_Z[0], WIN_Z[1], 0.11, seg=1) for a, b in windows]
        M.holes(mat, [(x0, FLAT0), (x1, FLAT0), (x1, FLAT1), (x0, FLAT1)], holes, lambda u, v, s=side: A(u, s * HALF_W, v))
        y = side * (HALF_W + 0.006)
        for z0, z1 in (BAND, THIN):
            M.quad("blue", A(x0, y, z0), A(x1, y, z0), A(x1, y, z1), A(x0, y, z1))
        for h in holes:
            M.ring_wall("reveal", [A(u, side * HALF_W, v) for u, v in h], [A(u, side * LIN, v) for u, v in h])
            M.fan("glass", [A(u, side * (HALF_W - 0.04), v) for u, v in h])

def flush_door(M, side, xc, w, half=HB, xoff=0.008):
    """Plug door, flush with the side: a dark outline, a small window and a grab recess."""
    y = side * (HALF_W + xoff)
    x0, x1 = xc - w / 2, xc + w / 2
    z0, z1 = DOOR_Z
    g = 0.022
    for a, b, c, d in ((x0 - g, x0, z0, z1), (x1, x1 + g, z0, z1), (x0, x1, z1 - g, z1)):
        M.quad("dark", A(a, y, c), A(b, y, c), A(b, y, d), A(a, y, d))
    wx0, wx1 = xc - 0.11, xc + 0.11
    M.quad("screen", A(wx0, y, DOOR_WIN[0]), A(wx1, y, DOOR_WIN[0]), A(wx1, y, DOOR_WIN[1]), A(wx0, y, DOOR_WIN[1]))
    # the curved lower part of the section under the door
    for j in (1, 2, 3):
        (ya, za), (yb, zb) = half[j], half[j + 1]
        if zb <= z0 + 1e-6: continue
        za2 = max(za, z0); ya2 = float(np.interp(za2, [za, zb], [ya, yb]))
        for a, b in ((x0 - g, x0), (x1, x1 + g)):
            M.quad("dark", A(a, side * (ya2 + xoff), za2), A(b, side * (ya2 + xoff), za2), A(b, side * (yb + xoff), zb), A(a, side * (yb + xoff), zb))

def end_wall(M, xe, sgn, half=HB):
    """Car end: section closed off, with a rubber full-width gangway hood."""
    R = [(-y, z) for y, z in half] + [(y, z) for y, z in reversed(half[1:-1])]
    M.holes("white", R, [], lambda u, v: A(xe, u, v))
    xh = xe + sgn * 0.12
    hood = [(-1.32, 1.02), (1.32, 1.02), (1.48, 1.40), (1.50, 2.90), (1.25, 3.32), (0.0, 3.42), (-1.25, 3.32), (-1.50, 2.90), (-1.48, 1.40)]
    M.holes("rubber", hood, [], lambda u, v: A(xh, u, v))
    M.ring_wall("rubber", [A(xe, u, v) for u, v in hood], [A(xh, u, v) for u, v in hood])

# ---------------- running gear ----------------
WB = 1.25          # half wheelbase (2,500 mm)
WR = 0.43          # wheel radius (860 mm wheels)
def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.55, 0.62), (bc - 0.70, 0.62), (bc - 0.50, 0.50), (bc + 0.50, 0.50), (bc + 0.70, 0.62),
                               (bc + 1.55, 0.62), (bc + 1.55, 0.82), (bc - 1.55, 0.82)], s * 0.98, s * 1.12)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, WR + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR, s * 0.68), rim(WR, s * 0.805))   # 1,435 mm gauge: back to back 1,360 mm, 125 mm wide
            M.fan("wheel", rim(WR, s * 0.805))
            M.fan("wheel", rim(WR + 0.03, s * 0.68))
            M.box("dark", wx - 0.18, wx + 0.18, s * 0.92, s * 1.18, 0.32, 0.56)
        M.box("rubber", bc - 0.30, bc + 0.30, s * 0.85, s * 1.25, 0.82, 0.95, faces="top")
    M.box("bogie", bc - 0.30, bc + 0.30, -0.98, 0.98, 0.52, 0.72)
    for wx in (bc - WB, bc + WB):
        M.prism("wheel", "y", wx, WR, 0.09, -0.98, 0.98, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.45, bc + side * 0.95, -0.50, 0.50, 0.30, 0.60)

def _strip(M, mat, x0, x1, prof):
    """Strips along x through a profile given bottom to top on the +y side, mirrored to both sides."""
    for side in (-1, 1):
        for (ya, za), (yb, zb) in zip(prof, prof[1:]):
            a, b, c, d = A(x0, side * ya, za), A(x0, side * yb, zb), A(x1, side * yb, zb), A(x1, side * ya, za)
            if side < 0: M.quad(mat, a, b, c, d)
            else: M.quad(mat, a, d, c, b)

WELL = [(1.47, 0.32), (1.52, 0.45), (1.575, 0.73)]   # skirt over a bogie: stops 0.32 m above the rail, open underneath
def skirt(M, x0, x1, bcs):
    """Grey skirt the whole length of the car, flush with the body below the white/grey line at 0.73 m.
    It closes underneath between the bogies and stays open over each bogie so the wheels show below it."""
    cuts = sorted([v for bc in bcs for v in (bc - 1.75, bc + 1.75)] + [x0, x1])
    cuts = [min(max(v, x0), x1) for v in cuts]
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-3: continue
        well = any(bc - 1.75 - 1e-6 <= (a + b) / 2 <= bc + 1.75 + 1e-6 for bc in bcs)
        if well:
            _strip(M, "cover", a, b, WELL)
            M.quad("under", A(a, -1.55, 0.715), A(b, -1.55, 0.715), A(b, 1.55, 0.715), A(a, 1.55, 0.715))
        else:
            _strip(M, "under", a, b, [SKIRT[0], SKIRT[1]])
            _strip(M, "cover", a, b, SKIRT[1:])
            for xe in (a, b):      # closing faces where the skirt meets a bogie opening or the car end
                R = [(-1.575, 0.73), (-1.52, 0.45), (-1.40, 0.24), (0.0, 0.20), (1.40, 0.24), (1.52, 0.45), (1.575, 0.73)]
                M.holes("under", R, [], lambda u, v, xe=xe: A(xe, u, v))

# ---------------- interior ----------------
CEIL = [(LIN, 2.72), (1.42, 3.06), (0.95, 3.24), (0.0, 3.30)]
def interior(M, x0, x1, windows, rows, green=False, pitch=1.04):
    M.quad("carpet" if green else "floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    C = [(-y, z) for y, z in CEIL] + [(y, z) for y, z in reversed(CEIL[:-1])]
    for (ya, za), (yb, zb) in zip(C, C[1:]):
        M.quad("ceiling", A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.2, s * 0.55, 3.27), A(x1 - 0.2, s * 0.55, 3.27), A(x1 - 0.2, s * 0.85, 3.235), A(x0 + 0.2, s * 0.85, 3.235))
        holes = [rrect(a, b, WIN_Z[0], WIN_Z[1], 0.11, seg=1) for a, b in windows if a > x0 and b < x1]
        M.holes("lining", [(x0, FLOOR), (x1, FLOOR), (x1, 2.72), (x0, 2.72)], holes, lambda u, v, s=s: A(u, s * LIN, v))
    for xe in (x0, x1):
        R = [(-LIN, FLOOR), (LIN, FLOOR), (LIN, 2.72), (1.42, 3.06), (0.95, 3.24), (0.0, 3.30), (-0.95, 3.24), (-1.42, 3.06), (-LIN, 2.72)]
        M.holes("lining", R, [], lambda u, v, xe=xe: A(xe, u, v))
    blocks = [(-1.45, -0.35), (0.35, 1.45)] if green else [(-1.52, -0.08), (0.48, 1.52)]
    for k in range(rows):
        xr = x0 + 0.25 + k * pitch
        if xr + pitch > x1 + 0.05: break
        for y0, y1 in blocks:
            mat = "seatg" if green else "seat"
            M.box(mat, xr, xr + 0.62, y0, y1, FLOOR, FLOOR + 0.45, faces="top")
            M.box(mat, xr + 0.55, xr + 0.72, y0, y1, FLOOR + 0.45, FLOOR + 1.12, faces="top")

# ---------------- cars ----------------
CAB_LEN = 27.35
MID_LEN = 25.0
BODY_GAP = 0.25          # coupler face to body end
PITCH = 1.04
WW = 0.50                # standard window width
WWG = 0.64               # Green car window width

def wins(x0, n, pitch=PITCH, w=WW):
    return [(x0 + k * pitch - w / 2, x0 + k * pitch + w / 2) for k in range(n)]

def build_cab(lamps, rows, cab_doors=True):
    """lamps 'head' or 'tail'. rows: seat rows (one window each). Nose at x = 0."""
    M = Mesh()
    xs = NOSE_X
    S = Surface(xs, nose_half)
    S.build(M)
    # windscreen on the cab canopy
    for side in (-1, 1):
        S.decal(M, "screen", smooth([(3.60, 12.4), (3.62, 11.60), (3.75, 11.00), (4.00, 10.65), (4.50, 10.50), (5.50, 10.55), (6.50, 10.65), (7.10, 10.80), (7.30, 11.40), (7.30, 12.4)]), side)
    # headlamps (N700S): a larger lens, pointed at the front, on the nose edge, with two round lamps inside it
    lit = "head" if lamps == "head" else "headoff"
    for side in (-1, 1):
        S.decal(M, "screen", smooth([(0.36, 7.05), (0.55, 6.55), (0.80, 6.10), (1.00, 5.92), (1.16, 6.12), (1.10, 6.85), (0.94, 7.55), (0.72, 7.82), (0.52, 7.50)]), side, off=0.012)
        for xc, tc in ((1.02, 6.32), (0.93, 6.80)):      # the two round lamps at the wide rear end of the lens
            ring = [(xc + 0.075 * np.cos(a), tc + 0.23 * np.sin(a)) for a in np.radians(np.arange(0, 360, 45))]
            S.decal(M, lit, ring, side, off=0.02)
        if lamps == "tail":
            S.decal(M, "tail", smooth([(0.50, 7.20), (0.66, 6.80), (0.72, 7.10), (0.62, 7.45)]), side, off=0.026)
    # Tokaido blue on the nose
    for side in (-1, 1):
        def tz(x, z): return t_of_z(nose_half(x), z)
        # N700S: the thick line runs on over both doors and narrows to a point under the windscreen, the "S" of Supreme;
        # the thin line stops at the front passenger door (design sheet, N700S CG and photo of J0)
        XS = [7.96, 7.4, 6.8, 6.2, 5.6, 5.0, 4.4, 3.9]
        def zc(x): return 1.855 + (2.10 - 1.855) * (7.96 - x) / (7.96 - 3.30)
        def hz(x): return 0.10 * (x - 3.30) / (7.96 - 3.30)
        up = [(x, tz(x, zc(x) + hz(x))) for x in XS]; lo = [(x, tz(x, zc(x) - hz(x))) for x in XS]
        band = ([(NOSE_LEN, tz(NOSE_LEN, BAND[1])), (8.6, tz(8.6, BAND[1]))] + up + [(3.30, tz(3.30, 2.10))] + lo[::-1]
                + [(8.6, tz(8.6, BAND[0])), (NOSE_LEN, tz(NOSE_LEN, BAND[0]))])
        S.decal(M, "blue", band, side)
        thin = [(NOSE_LEN, tz(NOSE_LEN, THIN[1])), (8.95, tz(8.95, THIN[1])), (8.40, tz(8.40, 1.70)), (8.95, tz(8.95, THIN[0])), (NOSE_LEN, tz(NOSE_LEN, THIN[0]))]
        S.decal(M, "blue", thin, side)
        # crew door and the front passenger door, both in the tapering part of the nose
        if cab_doors:
            for xc, w, dz, wz in ((CREW_X, 0.58, (1.20, 2.94), (2.15, 2.76)), (PASS_X, 0.76, DOOR_Z, DOOR_WIN)):
                x0, x1 = xc - w / 2, xc + w / 2
                t0, t1 = tz(xc, dz[0]), tz(xc, dz[1])
                tw0, tw1 = tz(xc, wz[0]), tz(xc, wz[1])
                g, gt = 0.022, 0.03
                for poly in ([(x0 - g, t0), (x0, t0), (x0, t1), (x0 - g, t1)], [(x1, t0), (x1 + g, t0), (x1 + g, t1), (x1, t1)],
                             [(x0, t1 - gt), (x1, t1 - gt), (x1, t1), (x0, t1)]):
                    S.decal(M, "dark", poly, side, off=0.016)
                S.decal(M, "screen", [(xc - 0.10, tw0), (xc + 0.10, tw0), (xc + 0.10, tw1), (xc - 0.10, tw1)], side, off=0.016)
    # body behind the nose
    x0 = NOSE_LEN; x1 = CAB_LEN - BODY_GAP
    win = wins(10.60, rows, 1.023)
    rear_door = 10.60 + (rows - 1) * 1.023 + 1.15
    body_shell(M, x0, x1, win)
    for side in (-1, 1): flush_door(M, side, rear_door, 0.76)
    end_wall(M, x1, 1)
    interior(M, 10.0, rear_door - 0.55, win, rows, pitch=1.023)
    # cab interior seen through the doors is not modelled; a dark bulkhead closes the saloon at the front
    bcs = (6.10, 6.10 + 17.5)
    for bc in bcs: bogie(M, bc, False)
    skirt(M, SKIRT_END, x1, [bc for bc in bcs if bc + 1.75 > SKIRT_END])
    # front skirt underside and coupler cover line
    return M, rear_door

def build_mid(rows, green=False, doors=2, toilet=0.0, pantos=()):
    """Intermediate car, x = 0 to 25.0. rows: seat rows; toilet: length of the toilet block at the far end."""
    M = Mesh()
    x0, x1 = BODY_GAP, MID_LEN - BODY_GAP
    pitch = 1.16 if green else PITCH
    w = WWG if green else WW
    d0 = x0 + 0.95
    w0 = d0 + 0.95
    win = wins(w0 + pitch / 2 - 0.1, rows, pitch, w)
    last = win[-1][1] if win else w0
    d1 = min(x1 - 0.95, last + 0.75) if toilet == 0 else last + 0.80
    body_shell(M, x0, x1, win)
    door_list = [d0, d1] if doors == 2 else [d1]
    for side in (-1, 1):
        for d in door_list: flush_door(M, side, d, 0.76)
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    interior(M, w0 - 0.45, last + 0.30, win, rows, green=green, pitch=pitch)
    bcs = (3.75, MID_LEN - 3.75)
    for bc in bcs: bogie(M, bc, True)
    skirt(M, x0, x1, bcs)
    for px in pantos:
        panto(M, px, raised=True)
        for s in (-1, 1):   # side shields beside the pantograph
            M.quad("white", A(px - 1.3, s * 1.18, 3.56), A(px + 1.3, s * 1.18, 3.56), A(px + 1.1, s * 1.12, 3.98), A(px - 1.1, s * 1.12, 3.98))
    return M

def build_mid_layout(car, green=False, pantos=(), wide=()):
    """Intermediate car laid out from K.Y.Chung's 16-car side drawing (n700_layout16.json):
    door centres and window spans in metres from the car-1 end. wide: door centres that are 1.0 m wide."""
    L = LAYOUT[str(car)]
    M = Mesh()
    x0, x1 = BODY_GAP, MID_LEN - BODY_GAP
    pitch = 1.16 if green else PITCH
    win = [(a, b) for a, b, h in L["wins"]]
    main = [(a, b) for a, b, h in L["wins"] if h >= 25 and (b - a) > (0.58 if green else 0.45)]
    body_shell(M, x0, x1, win)
    for side in (-1, 1):
        for d in L["doors"]:
            flush_door(M, side, d, 1.00 if any(abs(d - w) < 0.05 for w in wide) else 0.76)
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    interior(M, main[0][0] - 0.30, main[-1][1] + 0.30, win, len(main), green=green, pitch=pitch)
    bcs = (3.75, MID_LEN - 3.75)
    for bc in bcs: bogie(M, bc, True)
    skirt(M, x0, x1, bcs)
    for px in pantos:
        panto(M, px, raised=True)
        for s in (-1, 1):   # pantograph fairing beside the pantograph
            M.quad("white", A(px - 3.2, s * 1.18, 3.56), A(px + 3.2, s * 1.18, 3.56), A(px + 2.5, s * 1.12, 3.98), A(px - 2.5, s * 1.12, 3.98))
    return M

LAYOUT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "n700_layout16.json")))

# J set: car 1 (Hakata end) leads with headlamps on, car 16 (Tokyo end) at the rear, turned round, tail lamps on.
FORMATION = [
    ("car01_743", lambda: build_cab("head", 13)[0], False, CAB_LEN),
    ("car02_747", lambda: build_mid_layout(2), False, MID_LEN),
    ("car03_746_500", lambda: build_mid_layout(3), False, MID_LEN),
    ("car04_745", lambda: build_mid_layout(4), False, MID_LEN),
    ("car05_745_300", lambda: build_mid_layout(5, pantos=(MID_LEN - 6.7,)), False, MID_LEN),
    ("car06_746", lambda: build_mid_layout(6), False, MID_LEN),
    ("car07_747_400", lambda: build_mid_layout(7, wide=(21.775,)), False, MID_LEN),
    ("car08_735", lambda: build_mid_layout(8, green=True), False, MID_LEN),
    ("car09_736", lambda: build_mid_layout(9, green=True), False, MID_LEN),
    ("car10_737", lambda: build_mid_layout(10, green=True), False, MID_LEN),
    ("car11_746_700", lambda: build_mid_layout(11, wide=(21.753,)), False, MID_LEN),
    ("car12_745_600", lambda: build_mid_layout(12, pantos=(6.7,)), False, MID_LEN),
    ("car13_745_500", lambda: build_mid_layout(13), False, MID_LEN),
    ("car14_746_200", lambda: build_mid_layout(14), False, MID_LEN),
    ("car15_747_500", lambda: build_mid_layout(15), False, MID_LEN),
    ("car16_744", lambda: build_cab("tail", 15)[0], True, CAB_LEN),
]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []; tot = 0
    for name, fn, flip, ln in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name, generator="JP Trains low poly builder (N700S)")
        tot += n
        man.append(dict(file=name, flip=flip, gap=0.0, length=round(ln, 3))); print(name, n, "tris")
    print("total", tot)
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
