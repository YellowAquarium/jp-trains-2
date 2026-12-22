"""JR East E131-1000 (Tsurumi line, 3 cars), simplified low poly
-> one .glb per car plus formation.json.   usage: python e131_1000_lowpoly.py OUTDIR

Built with the shared low poly kit, with the E131-1000's own parts:
- narrow body: 2,778 mm wide with straight sides (no lower tumblehome), upright up to the cant rail and a tight
  curve over to a low, flat roof (3.625 m);
- the E131-1000 front: a flat, squared face with a sky blue frame round it (rounded edge all round, wrapping onto the
  sides for the first 0.30 m), a recessed black panel holding two windscreens, the fixed dummy door in the middle
  (with its window) and the destination display over it, a sky blue band across the bottom either side of the black
  middle column, the yellow and brown dot pattern under each windscreen, head and tail lamps behind the top of each
  windscreen, and a dark grey skirt with a dip in the middle under the coupler;
- doors and windows measured off side photos of set T1 (railfile.jp): cab cars a crew door at 1.70 m, then doorways
  at 3.74, 7.48, 12.39 and 17.29 m (the long full width cab makes the first door pitch short); the MoHa doorways at
  2.71, 7.58, 12.43 and 17.30 m; wide windows with a split pane between the doors, a small window in the short bay
  behind the cab and at each car end;
- livery: yellow below sky blue at waist height, broken at the doors and the crew door, and a sky blue line under a
  yellow line along the top of the sides;
- one low air conditioner on each car, a single arm PS33H pantograph at the rear of the KuMoHa and of the MoHa, small aerials on the cab car roofs.
In the models x = 0 is the front of the car. Car 1 (KuMoHa E131-1000, Ogimachi end) leads; car 3 (KuHa E130-1000,
Tsurumi end) is turned round.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- narrow straight-sided body with a flat roof; patch the kit's section in place ----------
W2 = 1.389                                 # half of the 2,778 mm body
HALF8 = [(W2, 0.92), (W2, 1.05), (W2, 1.55), (W2, 3.10), (W2, 3.34), (1.372, 3.445), (1.31, 3.52), (1.08, 3.585),
         (0.58, 3.615), (0.0, 3.625)]

def smooth_arc(half, i0=4, sub=3):
    """Catmull-Rom curve through half[i0:], each segment split in `sub`; the original points stay on the curve"""
    pts = [np.array(p, float) for p in half[i0:]]
    ext = [2 * pts[0] - pts[1]] + pts + [np.array((-pts[-2][0], pts[-2][1]))]     # mirror at the centre line
    out = [tuple(half[k]) for k in range(i0)]
    for k in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[k - 1], ext[k], ext[k + 1], ext[k + 2]
        for j in range(sub):
            t = j / sub
            q = 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((round(float(q[0]), 5), round(float(q[1]), 5)))
    out.append(tuple(half[-1]))
    return out

HALF = smooth_arc(HALF8)
K.HALF[:] = HALF
K.PROF[:] = K.loop(HALF)                  # in place: roof_strip and end_wall hold this list as their default
K.HZ = np.array([z for _, z in HALF[:4]]); K.HY = np.array([y for y, _ in HALF[:4]])
K.FLAT = W2
K.LIN = 1.32
K.CEIL[:] = [(K.LIN, K.LTOP), (1.18, 3.33), (0.80, 3.43), (0.0, 3.47)]
K.CEIL_LOOP[:] = K.loop(K.CEIL)
K.XSECT[:] = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR)] + [(y, z) for y, z in K.CEIL] + [(-y, z) for y, z in reversed(K.CEIL[:-1])]

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, FLOOR, END0, END1, roof_strip, panel, door,
                         side_strip, end_wall, lining, shell_interior, bench, screen, under, roof_gear, panto, write_glb)
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF
ZB = 0.92                                  # bottom of the body sides (level with the bottom of the face)

MAT.update({
    "tblue":   dict(c=(30, 156, 222), metal=0.0, rough=0.45),    # sky blue (sea): bands and the cab frame (photos)
    "tyellow": dict(c=(243, 192, 26), metal=0.0, rough=0.45),    # yellow (Tsurumi line since the 101 series)
    "tdot":    dict(c=(246, 198, 28), metal=0.0, rough=0.45),    # yellow dots on the front
    "tbrown":  dict(c=(160, 42, 50), metal=0.0, rough=0.45),     # brown dots (old electric cars), reads red brown
    "cabgl":   dict(c=(14, 20, 26), metal=0.3, rough=0.05, alpha=0.72),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
    "skirt":   dict(c=(66, 70, 74), metal=0.35, rough=0.5),      # dark grey skirt
    "dest":    dict(c=(225, 230, 235), emissive=0.8),            # full colour LED destination display, white text
})

WIN = (1.93, 2.90)
BANDS = [(1.40, 1.665, "tyellow"), (1.665, 1.79, "tblue")]
TOP = [(3.07, 3.14, "tblue"), (3.15, 3.22, "tyellow")]
SDISP = (9.70, 10.25)                      # side destination display, the top lines stop either side of it

def top_lines(M, s, a, b):
    """sky blue under yellow along the top of the side, broken at the side display"""
    y = s * (FLAT + 0.005)
    for x0, x1 in ((a, SDISP[0] - 0.03), (SDISP[1] + 0.03, b)):
        for z0, z1, m in TOP:
            M.quad(m, A(x0, y, z0), A(x1, y, z0), A(x1, y, z1), A(x0, y, z1))

def side_panel(M, s, a, b, wins):
    """wins: (x0, x1, mullion fraction or None[, z0, z1])"""
    panel(M, s, a, b, wins, WIN, bands=BANDS)

# ---------- cab front ----------
XN = 0.30                                   # the blue cab shell wraps this far onto the sides
RF = 0.08                                   # radius of the rounded edge round the face (sides)
RF_TOP = 0.12                               # over the top
NF = 4                                      # facets in the rounded edge
ZK = 1.195                                  # top of the blue bottom band = bottom of the black panel
ZL = 0.92                                   # bottom of the face
UC = 0.385                                  # half width of the black middle column (dummy door frame)
ZC = 1.10                                   # bottom of the black middle column, the coupler opening below
DB = 0.03                                   # the black panel sits this far back in the blue frame
SEC = [(W2, ZL)] + HALF[1:]                 # cab section: the body section carried down to the face bottom

def _normals(half):
    P = np.array(half, float); N = []
    for i in range(len(P)):
        a = P[max(i - 1, 0)]; b = P[min(i + 1, len(P) - 1)]
        if i == 0: N.append(np.array((1.0, 0.0))); continue
        if i == len(P) - 1: N.append(np.array((0.0, 1.0))); continue
        t = b - a; n = np.array((t[1], -t[0])); N.append(n / np.linalg.norm(n))
    return N
NRM = _normals(SEC)

def split_at(half, zs=(ZC, ZK)):
    """insert points at the heights zs; points may carry extra values after (y, z), which are interpolated too"""
    out = [tuple(half[0])]
    for p, q in zip(half, half[1:]):
        z0, z1 = p[1], q[1]
        for z in (zs if z1 > z0 else reversed(zs)):
            if min(z0, z1) + 1e-6 < z < max(z0, z1) - 1e-6:
                f = (z - z0) / (z1 - z0); out.append(tuple(a + (b - a) * f for a, b in zip(p, q)))
        out.append(tuple(q))
    return out

def rf(z):
    return RF if z < 3.30 else (RF_TOP if z > 3.48 else RF + (RF_TOP - RF) * (z - 3.30) / 0.18)

def cab_rings():
    """(y, z, set-back) half rings of the rounded edge, face outline first, ending on the full body section"""
    rings = []
    for k in range(NF + 1):
        th = np.pi / 2 * k / NF
        half = []
        for p, n in zip(SEC, NRM):
            r = rf(p[1]); ins = r * (1 - np.sin(th))
            half.append((float(p[0] - n[0] * ins), float(p[1] - n[1] * ins), r * (1 - np.cos(th))))
        half[-1] = (0.0,) + half[-1][1:]
        rings.append(split_at(half))
    return rings
RINGS = cab_rings()

def _inset(fw_side, fw_top):
    """the face outline moved further in: fw_side below 3.30 m, easing to fw_top over the top"""
    out = []
    for p, n in zip(SEC, NRM):
        z = p[1]; fw = fw_side if z < 3.30 else (fw_top if z > 3.48 else fw_side + (fw_top - fw_side) * (z - 3.30) / 0.18)
        r = rf(z) + fw
        out.append((float(p[0] - n[0] * r), float(p[1] - n[1] * r)))
    out[-1] = (0.0, out[-1][1])
    return out

def _top_of(half, zmin):
    """outline points above zmin (right half, from the side up to the centre line), starting with the point at zmin"""
    pts = split_at(half, (zmin,))
    return [(y, z) for y, z in pts if z >= zmin - 1e-9]

def _sym(right):
    """right half (from the side up to the centre line) -> the whole arc from +u over to -u"""
    return [p for p in right] + [(-y, z) for y, z in reversed(right[:-1])]

# black panel: the face outline set in 2.4 cm at the sides and 4 cm over the top, square at the bottom, with the black
# middle column carried down to ZC
BLACK_TOP = _top_of(_inset(0.024, 0.040), ZK)              # from (1.285, ZK) up to the centre line
BLACK = [(-UC, ZC), (UC, ZC), (UC, ZK)] + _sym(BLACK_TOP) + [(-UC, ZK)]
UB = BLACK_TOP[0][0]                                        # half width of the black panel

def _ztop(u, inset):
    ys = [y for y, _ in BLACK_TOP]; zs = [z for _, z in BLACK_TOP]
    return float(np.interp(abs(u), ys[::-1], zs[::-1])) - inset

def screen_poly(s, u0=0.42, u1=1.24, z0=1.91, rb=0.04, ri=0.07, inset=0.045, n=4):
    """one windscreen (s = +1: the +u side): square-ish, its top following the panel top"""
    a, b = (u0, u1)
    pts = []
    for k in range(n + 1):                  # bottom inner corner
        t = np.pi + np.pi / 2 * k / n
        pts.append((a + rb + rb * np.cos(t), z0 + rb + rb * np.sin(t)))
    for k in range(n + 1):                  # bottom outer corner
        t = 1.5 * np.pi + np.pi / 2 * k / n
        pts.append((b - rb + rb * np.cos(t), z0 + rb + rb * np.sin(t)))
    for u in np.linspace(b, a + ri, 9):     # top, following the panel top
        pts.append((float(u), _ztop(u, inset)))
    zt = _ztop(a + ri, inset)
    for k in range(1, n + 1):               # top inner corner
        t = np.pi / 2 + np.pi / 2 * k / n
        pts.append((a + ri + ri * np.cos(t), zt - ri + ri * np.sin(t)))
    if s < 0:
        pts = [(-u, v) for u, v in reversed(pts)]
    return pts

def _rounded(y0, y1, z0, z1, rb, rt, n=4):
    pts = []
    for cy, cz, r, a0 in ((y0 + rb, z0 + rb, rb, 180), (y1 - rb, z0 + rb, rb, 270), (y1 - rt, z1 - rt, rt, 0), (y0 + rt, z1 - rt, rt, 90)):
        for k in range(n + 1):
            t = np.radians(a0 + 90 * k / n)
            pts.append((cy + r * np.cos(t), cz + r * np.sin(t)))
    return pts

SCREEN = {s: screen_poly(s) for s in (-1, 1)}
DISP = rrect(-0.30, 0.30, 3.25, 3.44, 0.02, 1)              # destination display over the dummy door
LEAF = rect(-0.23, 0.23, ZK + 0.005, 3.06)                  # dummy door leaf
LEAF_WIN = _rounded(-0.185, 0.185, 2.14, 2.92, 0.05, 0.05)  # its window
DOOR_FRAME = rect(-0.33, 0.33, ZK + 0.005, 3.155)            # raised frame round the dummy door

def dots(s):
    """(u, z, material): four rows of four dots under each windscreen, each row a half pitch nearer the middle; the
    lower two rows have their two outer dots in brown"""
    out = []
    for r, (z, u0) in enumerate(((1.685, 0.79), (1.595, 0.715), (1.505, 0.64), (1.415, 0.56))):
        for k in range(4):
            out.append((s * (u0 + 0.152 * k), z, "tbrown" if (r >= 2 and k >= 2) else "tdot"))
    return out

def _clip(poly, zmin=None, zmax=None):
    out = []
    for p in clipz(poly, zmin, zmax):
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
    return out

def disc(cu, cz, r, n=12):
    return [(cu + r * np.cos(t), cz + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]

def build_cab(M, lights):
    loops = [[(-p[0],) + tuple(p[1:]) for p in h] + [tuple(p) for p in reversed(h[:-1])] for h in RINGS]
    n = len(loops[0])
    assert all(len(l) == n for l in loops)
    PR = [[A(back, y, z) for y, z, back in l] for l in loops]
    PR.append([A(XN, y, z) for y, z in loop(split_at(SEC))])
    assert len(PR[-1]) == n
    for P0, P1 in zip(PR, PR[1:]):
        for i in range(n - 1):                # not across the bottom: the coupler opening is there
            j = i + 1
            M.quad("tblue", P0[i], P0[j], P1[j], P1[i])
    face = lambda u, v: A(0.0, u, v)
    ring0 = RINGS[0]                                     # right half outline of the flat face, (y, z, 0)
    # upper frame: the face outline above ZK with the black panel cut out of it (an upside down U)
    top = [(y, z) for y, z, _ in ring0 if z >= ZK - 1e-9]
    frame = _sym(top) + [(-UB, ZK)] + [(-y, z) for y, z in BLACK_TOP[1:-1]] + [(0.0, BLACK_TOP[-1][1])] + \
            [(y, z) for y, z in reversed(BLACK_TOP[1:-1])] + [(UB, ZK)]
    M.holes("tblue", frame, [], face)
    # bottom band either side of the black column
    side = [(y, z) for y, z, _ in ring0 if z <= ZK + 1e-9]           # bottom (ZL) up to ZK on the right
    M.holes("tblue", [(UC, ZL)] + side + [(UC, ZK)], [], face)
    M.holes("tblue", [(-UC, ZL), (-UC, ZK)] + [(-y, z) for y, z in reversed(side)], [], face)
    # underside of the cab shell's bottom band, the step down from the body side, the coupler opening
    bot = [(0.0, UC)] + [(h[0][2], h[0][0]) for h in RINGS] + [(XN, W2), (XN, UC)]      # (x, y) under the band
    for s in (-1, 1):
        M.holes("tblue", bot, [], lambda u, v, s=s: A(u, s * v, ZL))
        M.quad("black", A(0.0, s * UC, ZL), A(XN, s * UC, ZL), A(XN, s * UC, ZC), A(0.0, s * UC, ZC))
    M.quad("black", A(DB, -UC, ZC), A(XN, -UC, ZC), A(XN, UC, ZC), A(DB, UC, ZC))
    M.quad("dark", A(XN, -UC, ZL), A(XN, UC, ZL), A(XN, UC, ZC), A(XN, -UC, ZC))
    # black panel, set back in the blue frame, with the windscreens, the dummy door and the destination display
    # the step round the black panel: blue, except under the black middle column, which is black
    for (u0, v0), (u1, v1) in zip(BLACK, BLACK[1:] + BLACK[:1]):
        m = "black" if max(v0, v1) < ZK - 1e-6 and max(abs(u0), abs(u1)) <= UC + 1e-6 and abs(v0 - v1) < 1e-9 else "tblue"
        M.quad(m, face(u0, v0), face(u1, v1), A(DB, u1, v1), A(DB, u0, v0))
    fb = lambda u, v: A(DB, u, v)
    M.holes("black", BLACK, [SCREEN[-1], SCREEN[1], DISP, DOOR_FRAME], fb)
    D = 0.035
    for sc in SCREEN.values():
        M.ring_wall("black", [fb(u, v) for u, v in sc], [A(DB + D, u, v) for u, v in sc])
        M.holes("cabgl", sc, [], lambda u, v: A(DB + D, u, v))
    # dummy door: a frame standing 1 cm proud, the leaf set back in it, its window
    df = lambda u, v: A(DB - 0.01, u, v)
    M.ring_wall("black", [fb(u, v) for u, v in DOOR_FRAME], [df(u, v) for u, v in DOOR_FRAME])
    M.holes("black", DOOR_FRAME, [LEAF], df)
    lf = lambda u, v: A(DB + 0.005, u, v)
    M.ring_wall("dark", [df(u, v) for u, v in LEAF], [lf(u, v) for u, v in LEAF])
    M.holes("black", LEAF, [LEAF_WIN], lf)
    M.ring_wall("dark", [lf(u, v) for u, v in LEAF_WIN], [A(DB + 0.03, u, v) for u, v in LEAF_WIN])
    M.holes("cabgl", LEAF_WIN, [], lambda u, v: A(DB + 0.03, u, v))
    # destination display
    M.ring_wall("black", [fb(u, v) for u, v in DISP], [A(DB + 0.03, u, v) for u, v in DISP])
    M.fan("dest", [A(DB + 0.03, u, v) for u, v in DISP])
    M.holes("cabgl", rect(-0.30, 0.30, 3.25, 3.44), [], lambda u, v: A(DB + 0.012, u, v))
    # behind the top of each windscreen: a black board with the headlight (outside) and the tail lamps (inside)
    lit = lights == "head"
    g = lambda u, v, e: A(DB + D + e, u, v)
    for s in (-1, 1):
        ua, ub = sorted((s * 0.72, s * 1.10))                           # small dark lamp housing
        M.fan("black", [g(u, v, 0.06) for u, v in rrect(ua, ub, 3.10, 3.28, 0.04, 2)])
        M.fan("head" if lit else "headoff", [g(u, v, 0.055) for u, v in disc(s * 1.01, 3.19, 0.055)])
        for du, dz in ((-0.045, -0.025), (0.045, -0.025), (0.0, 0.025)):
            M.fan("tailoff" if lit else "tail", [g(u, v, 0.055) for u, v in disc(s * 0.82 + du, 3.19 + dz, 0.022, 8)])
        # wiper parked across the screen, pivot under its outer half
        M.bar("dark", g(s * 0.92, 1.93, -0.012), g(s * 0.47, 2.36, -0.012), 0.03, 0.02)
        ua, ub = sorted((s * 0.89, s * 0.95))
        M.box("dark", DB - 0.02, DB, ua, ub, 1.80, 1.86)
        # two dark slots under the windscreen
        for a, b in ((0.47, 0.83), (1.02, 1.25)):
            ua, ub = sorted((s * a, s * b))
            M.fan("dark", [A(DB - 0.002, u, v) for u, v in rect(ua, ub, 1.775, 1.80)])
        # dot pattern
        for u, z, m in dots(s):
            M.fan(m, [A(DB - 0.002, uu, vv) for uu, vv in disc(u, z, 0.041)])
    # coupler and the dark under-front behind the bottom band
    M.box("dark", XN, 0.62, -1.25, 1.25, 0.55, ZB)
    M.box("black", -0.10, 0.06, -0.20, 0.20, 0.72, 1.00)
    M.box("equip2", -0.12, -0.10, -0.15, 0.15, 0.76, 0.96)
    M.box("dark", 0.06, XN + 0.05, -0.12, 0.12, 0.78, 0.94)
    for yb in (-0.62, 0.62): M.box("equip2", 0.02, 0.20, yb - 0.08, yb + 0.08, 0.60, ZL)   # brackets either side
    for yb in (-1.18, 1.18): M.box("dark", 0.10, 0.30, yb - 0.05, yb + 0.05, 0.62, ZL)
    # dark grey skirt: upright top half, the lower half raked back, a dip over the coupler
    SK = [(-1.20, 0.20), (1.20, 0.20), (1.28, 0.28), (1.28, 0.68), (0.72, 0.68), (0.62, 0.53), (-0.62, 0.53),
          (-0.72, 0.68), (-1.28, 0.68), (-1.28, 0.28)]
    xs = lambda z: -0.10 if z >= 0.36 else -0.10 + (0.36 - z) / 0.16 * 0.08
    up, lo = _clip(SK, zmin=0.36), _clip(SK, zmax=0.36)
    M.holes("skirt", up, [], lambda u, v: A(xs(v), u, v))
    M.holes("skirt", lo, [], lambda u, v: A(xs(v), u, v))
    SKi = K.insert_z(SK, [0.36])
    M.ring_wall("skirt", [A(xs(v), u, v) for u, v in SKi], [A(0.40, u, v) for u, v in SKi])
    M.fan("dark", [A(xs(0.36) - 0.002, u, v) for u, v in rect(-1.27, 1.27, 0.355, 0.365)])   # crease line
    M.box("dark", 0.10, 0.40, -1.10, 1.10, 0.68, 0.70)

def cab_interior(M, XP=2.08):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.08, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.08, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    # inside faces of the cab sides, with the cab side window and the crew door
    for sg in (-1, 1):
        out = [(0.08, FLOOR), (CREW - CREW_H, FLOOR), (CREW - CREW_H, 2.94), (CREW + CREW_H, 2.94), (CREW + CREW_H, FLOOR),
               (XP, FLOOR), (XP, K.LTOP), (0.08, K.LTOP)]
        M.holes("lining", out, [rrect(0.37, 1.17, 2.12, 2.73, WIN_R)], lambda u, v, sg=sg: A(u, sg * LIN, v))
    # full width driver's desk (the middle door is a dummy), a wall behind the front panel below the windscreens
    M.extrude_xz("desk", [(0.22, FLOOR), (0.85, FLOOR), (0.85, 1.98), (0.60, 2.12), (0.22, 2.04)], -1.25, 1.25)
    M.box("black", 0.07, 0.22, -1.28, 1.28, 1.10, 2.04, faces="top")
    M.box("dark", 1.20, 1.55, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.50, 1.58, -0.85, -0.45, 1.62, 2.35)

def side_display(M, s):
    """small destination display high on the side over the middle window, the top lines broken round it"""
    y = s * (FLAT + 0.012)
    M.box("black", SDISP[0], SDISP[1], s * FLAT, y, 3.04, 3.24)
    M.fan("led_o", [A(u, y + s * 0.001, v) for u, v in rect(SDISP[0] + 0.04, SDISP[1] - 0.04, 3.08, 3.20)])

def panto_ps33(M, px, raised=True):
    """PS33H single arm pantograph (side photos): a long low base frame on four insulators, the lower arm hinged
    near the middle of the frame, the knee towards +x and the upper arm reaching back so the pan sits over the -x
    half of the frame."""
    zr = 3.625
    for dx in (-0.70, 0.70):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.06, px + dx + 0.06, s * 0.52 - 0.06, s * 0.52 + 0.06, zr - 0.02, zr + 0.10, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.95, px + 0.95, s * 0.46, s * 0.58, zr + 0.10, zr + 0.15)
    for dx in (-0.70, 0.70): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.58, 0.58, zr + 0.10, zr + 0.15)
    M.box("panto", px - 0.25, px + 0.05, -0.30, 0.30, zr + 0.15, zr + 0.24)            # hinge and spring box
    if raised:
        knee = (px + 0.95, 0.0, 4.26); head = (px - 0.45, 0.0, 4.90)
        M.bar("panto", (px - 0.10, 0.0, zr + 0.24), knee, 0.06, 0.34)
        M.bar("panto", knee, head, 0.05, 0.05)
        M.bar("panto", (px + 0.20, 0.0, zr + 0.20), (px + 0.90, 0.0, 4.20), 0.025, 0.025)   # guide rod
        M.box("dark", head[0] - 0.14, head[0] + 0.14, -0.66, 0.66, head[2], head[2] + 0.05)
        for s in (-1, 1): M.bar("dark", (head[0], s * 0.66, head[2] + 0.03), (head[0], s * 0.82, head[2] - 0.08), 0.04, 0.03)
    else:
        M.bar("panto", (px - 0.10, 0.0, zr + 0.24), (px + 0.95, 0.0, zr + 0.30), 0.06, 0.34)
        M.bar("panto", (px + 0.95, 0.0, zr + 0.30), (px - 0.45, 0.0, zr + 0.34), 0.05, 0.05)
        M.box("dark", px - 0.59, px - 0.31, -0.66, 0.66, zr + 0.34, zr + 0.39)

def roof_aerial(M, x):
    """small roof aerial: a low base with a short mast"""
    M.box("dark", x - 0.12, x + 0.12, -0.10, 0.10, 3.61, 3.66, faces="top")
    M.bar("dark", (x, 0.0, 3.66), (x, 0.0, 3.80), 0.03, 0.03)

def ac_unit(M, a0, a1, z=3.50):
    """low air conditioner: a flat box with rounded-off ends, two fan grilles and side louvres"""
    b = [A(a0, -1.05, z), A(a1, -1.05, z), A(a1, 1.05, z), A(a0, 1.05, z)]
    t = [A(a0 + 0.12, -0.98, z + 0.40), A(a1 - 0.12, -0.98, z + 0.40), A(a1 - 0.12, 0.98, z + 0.40), A(a0 + 0.12, 0.98, z + 0.40)]
    M.ring_wall("ac", b, t); M.fan("ac", t)
    for xc in (a0 + 0.80, a1 - 0.80):
        M.fan("grille", [A(xc + 0.34 * np.cos(q), 0.34 * np.sin(q), z + 0.405) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    for s in (-1, 1):
        M.quad("grille", A(a0 + 1.45, s * 1.04, z + 0.08), A(a1 - 0.30, s * 1.04, z + 0.08), A(a1 - 0.31, s * 1.00, z + 0.34), A(a0 + 1.46, s * 1.00, z + 0.34))

# ---------- whole car ----------
CREW, CREW_H = 1.70, 0.29
CAB_DOORS = [3.74, 7.48, 12.39, 17.29]
MID_DOORS = [2.71, 7.58, 12.43, 17.30]
MUL = 0.32                                   # split of the wide windows, from the x = 0 end (photos)
CAB_WINS = {
    (CREW + CREW_H + 0.05, CAB_DOORS[0] - 0.70): [],
    (CAB_DOORS[0] + 0.70, CAB_DOORS[1] - 0.70): [(5.22, 5.98, None)],
    (CAB_DOORS[1] + 0.70, CAB_DOORS[2] - 0.70): [(8.96, 10.87, MUL)],
    (CAB_DOORS[2] + 0.70, CAB_DOORS[3] - 0.70): [(13.86, 15.80, MUL)],
    (CAB_DOORS[3] + 0.70, END1): [(18.77, 19.48, None)],
}
MID_WINS = {
    (END0, MID_DOORS[0] - 0.70): [(0.53, 1.22, None)],
    (MID_DOORS[0] + 0.70, MID_DOORS[1] - 0.70): [(4.20, 6.09, MUL)],
    (MID_DOORS[1] + 0.70, MID_DOORS[2] - 0.70): [(9.05, 10.95, MUL)],
    (MID_DOORS[2] + 0.70, MID_DOORS[3] - 0.70): [(13.91, 15.80, MUL)],
    (MID_DOORS[3] + 0.70, END1): [(18.78, 19.47, None)],
}
CAB_WIN = (0.35, 1.19, None, 2.10, 2.75)     # cab side window ahead of the crew door

def build_car(kind, ctype, panto_x=None, lights="head"):
    M = Mesh(); cab = kind == "cab"
    doors, wins = (CAB_DOORS, CAB_WINS) if cab else (MID_DOORS, MID_WINS)
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            side_panel(M, s, XN, CREW - CREW_H - 0.05, [CAB_WIN])
            door(M, s, CREW, half=CREW_H, jamb=0.05, single=True, opens=False, leaf_win=(2.12, 2.84), z1=3.00)   # crew door
            M.box("dark", CREW - CREW_H, CREW + CREW_H, s * 1.22, s * 1.37, 0.80, 0.84)      # cab door step
        for d in doors:
            door(M, s, d)
        for (a, b), w in sorted(wins.items()):
            side_panel(M, s, a, b, w)
        side_strip(M, "stain", s, x_start, END1, ZB, 1.05)                                 # below the kit's panels
        top_lines(M, s, x_start + 0.02, END1 - 0.05)
        side_display(M, s)
    roof_strip(M, x_start, END1, prof=PROF, zroof=3.40)
    M.quad("dark", A(x_start, -W2, ZB), A(END1, -W2, ZB), A(END1, W2, ZB), A(x_start, W2, ZB))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 2.10 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, doors, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights); cab_interior(M)
    under(M, ctype, 0.62 if cab else 0.4)
    ac_unit(M, *((8.70, 12.84) if cab else (7.12, 11.24)))
    if cab:                                                    # train radio aerial over the cab
        M.box("dark", 0.85, 1.25, -0.16, 0.16, 3.60, 3.645, faces="top")
        M.bar("dark", (1.05, 0.0, 3.645), (1.05, 0.0, 3.90), 0.05, 0.04)
    if cab:
        roof_aerial(M, 6.15)
        if panto_x is not None: roof_aerial(M, 7.85)
    if panto_x is not None:
        panto_ps33(M, panto_x)
    return M

CARS = {   # type: (kind, ctype, pantograph x, lights)
    "kumoha_e131_1000": ("cab", "M", 17.35, "head"),
    "moha_e131_1000":   ("mid", "Mp", 17.35, None),
    "kuha_e130_1000":   ("cab", "Tc", None, "tail"),
}
# car 1 (KuMoHa E131-1000, Ogimachi end) to car 3 (KuHa E130-1000, Tsurumi end); car 3 is turned round. Both
# pantographs sit at the rear (Tsurumi) end of their car.
FORMATION = ["kumoha_e131_1000", "moha_e131_1000", "kuha_e130_1000"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, px, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, px, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
