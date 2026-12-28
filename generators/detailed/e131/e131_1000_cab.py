"""The cab of the narrow E131-1000 (Tsurumi line): the bowed front of the other sets on a body with upright sides. The middle is black like the panel: a door that is only there for the looks
sits in a shallow recess, with no steel frame round it. The two blocks below the panel, like the frame, are in the line's colour. The shape is good to about 2 cm.
x is the distance behind the front, y to the viewer's left, z above the rail."""
import numpy as np
from scipy.interpolate import PchipInterpolator as Q
from shapely.geometry import Polygon, box as sbox
import soft_cab, e131_cab as B
from e131_cab import A, HALF, FLAT, LEDGE, ZB, nose, disc, rect, rrect, under_front, interior, Skirt, _arch
XS, XW = .340, .366                                 # the rounded corner is straight from XS, the stainless body starts at XW
SIDE = [(1.3050, LEDGE), (1.3040, 1.30), (1.3030, 1.41), (1.3015, 1.55), (1.3000, 1.70), (1.2975, 1.90), (1.2920, 2.40), (1.2880, 2.75), (1.2850, 2.92), (1.2810, 3.05)]          # outline of the black panel
_z = Q([0, .200, .475, .694, .913, 1.045, 1.148, 1.222, 1.263, 1.281], [3.497, 3.491, 3.468, 3.432, 3.391, 3.358, 3.310, 3.239, 3.142, 3.05])
FOOT = [(1.288, ZB), (1.294, 1.0), (1.300, 1.09), (1.3048, LEDGE - .001)]
GAP = .381                                          # half width of the open middle between the blocks
class Cab(soft_cab.Cab):
    def __init__(s):
        ys = (1.252, 1.230, 1.196, 1.150, 1.084, .974, .812, .582, .300, 0.); top = [(1.270, (FLAT, 3.12))] + list(zip(ys, HALF[7:]))
        s.edge = FOOT + SIDE + [(y, float(_z(y))) for y, _ in top]; s.nw = len(FOOT + SIDE) + 2; s.xs, s.xt, s.xw, s.k, s.steps = XS, XS, XW, (.80, .72), (0, .09, .19, .30, .42, .56, .72, 1)
        s.back = [(XS, FLAT, z) for _, z in FOOT + SIDE] + [(XS, *p) for _, p in top]
        s._m = Q([.9, 3.10, 3.20, 3.35, 3.50, 3.6], [0., 0., .004, .018, .040, .057]); s._c = lambda z: 0.; s.yr = 1.; s.zr = (.90, 3.60)
        s.gy = sorted({-9., 9., 0., *(k * y for k in (-1, 1) for y in ys[2:-1])}); s.gz = [-9.] + [z for _, z in s.edge[:s.nw + 1]] + [9.]
        s.outline = Polygon([(-y, z) for y, z in s.edge] + [(y, z) for y, z in s.edge[-2::-1]])
    def X(s, y, z): return nose(y) if z < LEDGE - .0005 and abs(y) > GAP - .0005 else super().X(y, z) + .037 * y * y
C = Cab(); X, P = C.X, C.P
FOOTZ, DEEP = 1.100, .050                           # foot of the black middle; how deep the door lies in it
HOLE, LEAF = _arch(.302, 1.135, 3.075, .120), _arch(.252, 1.155, 3.032, .080)
LEAFWIN = rrect(-.143, .143, 2.119, 2.899, .070, 3)
PANEL = C.outline.intersection(sbox(-9, LEDGE, 9, 9)).difference(Polygon(HOLE)); COLUMN = sbox(-GAP + .001, FOOTZ, GAP - .001, LEDGE).difference(Polygon(HOLE))
_in = C.outline.buffer(-.062, join_style="round")
SCREENS = [_in.intersection(sbox(*q)).buffer(-.02).buffer(.02, quad_segs=2) for q in ((.440, 2.042, 9, 9), (-9, 2.042, -.440, 9))]
DEST = rect(-.303, .303, 3.220, 3.434)
HEAD = [disc(s * .996, 3.180, .055) for s in (-1, 1)]
TAIL = [disc(s * .806 + a, 3.190 + b, .024, 8) for s in (-1, 1) for a, b in ((0, .034), (-.036, -.022), (.036, -.022))]
def front(M, lights, dots, frame="white", r=.0384):
    lit = lights == "head"; D = [(m, Polygon(disc(s * y, z, r))) for y, z, m in dots for s in (-1, 1)]
    C.paint(M, [("black", PANEL)] + [("cabgl", q) for q in SCREENS] + D + [("led_o", DEST)] + [("head" if lit else "headoff", q) for q in HEAD] + [("tailoff" if lit else "tail", q) for q in TAIL], PANEL)
    C.lay(M, "black", COLUMN); C.cheeks(M, lambda a, b, roof: frame); blocks(M, frame); door(M); w = lambda y, z, e=-.022: P(y, z, e)
    for s in (-1, 1):                                                              # wipers and the rails under the windscreen
        for a, b, t in (((.883, 1.778), (.500, 2.360), .020), ((.845, 1.795), (.490, 2.335), .016), ((.488, 2.190), (.488, 2.670), .024)): M.bar("dark", w(s * a[0], a[1]), w(s * b[0], b[1]), t, .014)
        for a, b in ((.440, .782), (1.020, 1.206)): M.bar("dark", w(s * a, 1.784, -.014), w(s * b, 1.784, -.014), .020, .024)
CH = (.487, -.020)                                  # the blocks' inner ends are cut at an angle: from the front at y = CH[0] back to x = CH[1] at the gap
def blocks(M, mat):
    zt = LEDGE - .001; ys = [CH[0]] + [y for y in C.gy if CH[0] < y < FOOT[0][0]]; n = nose; side = Polygon([(CH[0], ZB)] + FOOT + [(CH[0], zt)])
    for s in (-1, 1):
        C.lay(M, mat, side if s > 0 else Polygon([(-y, z) for y, z in side.exterior.coords[:-1]])); f = lambda m, *p: M.quad(m, *(A(x, s * y, z) for x, y, z in (p if s > 0 else p[::-1])))
        f(mat, (CH[1], GAP, ZB), (n(CH[0]), CH[0], ZB), (n(CH[0]), CH[0], zt), (CH[1], GAP, zt))                          # slanted inner end
        T = [(CH[1], GAP)] + [(n(y), y) for y in ys] + [(n(FOOT[-1][0]), FOOT[-1][0])]
        for (x0, a), (x1, b) in zip(T, T[1:]): f(mat, (x0, a, zt), (x1, b, zt), (X(b, LEDGE), b, LEDGE), (X(a, LEDGE), a, LEDGE))                           # the ledge on top
        F = [(CH[1], GAP)] + [(n(y), y) for y in ys] + [(n(FOOT[0][0]), FOOT[0][0])]
        for (x0, a), (x1, b) in zip(F, F[1:]): f("dark", (XS, a, ZB), (XS, b, ZB), (x1, b, ZB), (x0, a, ZB))                                              # closed underneath
        R = [C.ring(0, t, s) for t in C.steps]; c = A(XS, s * FOOT[0][0], ZB)
        for a, d in zip(R, R[1:]):
            if np.linalg.norm(np.cross(d - a, c - a)) > 1e-7: M.tri("dark", a, d, c)
        x = float(X(GAP - .001, LEDGE)); f("black", (XS, GAP, ZB), (CH[1], GAP, ZB), (CH[1], GAP, FOOTZ), (XS, GAP, FOOTZ)); f(mat, (x, GAP, FOOTZ), (CH[1], GAP, FOOTZ), (CH[1], GAP, zt), (x, GAP, zt))
    zd = FOOTZ; M.quad("dark", A(XS, -FLAT, ZB), A(XS, FLAT, ZB), A(XW, FLAT, ZB), A(XW, -FLAT, ZB)); M.quad("dark", A(XS, -GAP, ZB), A(XS, GAP, ZB), A(XS, GAP, zd), A(XS, -GAP, zd))
    g = [-GAP] + [y for y in C.gy if abs(y) < GAP] + [GAP]
    for a, b in zip(g, g[1:]): x0, x1 = (float(X(y, LEDGE)) for y in (a, b)); M.quad("dark", A(x0, a, zd), A(x1, b, zd), A(XS, b, zd), A(XS, a, zd))
def door(M):
    M.ring_wall("black", [P(*p) for p in HOLE], [A(DEEP, *p) for p in LEAF]); M.holes("black", LEAF, [LEAFWIN], lambda u, v: A(DEEP, u, v)); M.fan("cabgl", [A(DEEP, *p) for p in LEAFWIN])
    M.box("rail", -.016, .004, -.298, .298, 1.124, 1.140); M.box("rail", DEEP - .024, DEEP + .003, -.226, .226, 1.206, 1.220)                    # foot plates
