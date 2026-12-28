"""The cab of the E131-800: the body and the frame of the other wide sets, but no gangway door. The windscreen is in three panes, a flat one in the middle and one
on each side that turns back towards the corner, and one white band runs right across below the panel, cut out for the coupler. The shape is good to about 2 cm.
x is the distance behind the front, y to the viewer's left, z above the rail."""
import numpy as np
from scipy.interpolate import PchipInterpolator as Q
from shapely.geometry import Polygon, box as sbox
import e131_cab as B
from e131_cab import A, XS, XW, LEDGE, ZB, FOOT, disc, rect, interior, under_front, Skirt, wall
_turn = Q([0, .42, .52, .60, .668, .742, .816, .890, .964, 1.040, 1.118, 1.199, 1.282, 1.40], [0, 0, .0015, .0055, .0112, .0185, .0268, .0354, .0436, .0528, .0632, .0755, .0905, .114])          # how far the front has turned back at y
nose = lambda y: -.072 + .0706 * y * y               # front of the white band
class Cab(B.Cab):
    def __init__(s): super().__init__(); s.gy = sorted({*s.gy, *(k * y for k in (-1, 1) for y in (.42, .52, .742))})
    def X(s, y, z): return nose(y) if z < LEDGE - .0005 else float(s._m(min(max(z, s.zr[0]), s.zr[1]))) + float(_turn(min(abs(y), 1.40)))
C = Cab(); X, P = C.X, C.P
PANEL = C.outline.intersection(sbox(-9, LEDGE, 9, 9))
_in = C.outline.buffer(-.060, join_style="round")
SIDE = [_in.intersection(sbox(*q)).buffer(-.02).buffer(.02, quad_segs=2) for q in ((.530, 2.062, 9, 9), (-9, 2.062, -.530, 9))]
SCREENS = [Polygon(rect(-.375, .375, 2.040, 3.000))] + SIDE
DEST = rect(-.293, .293, 3.205, 3.401)
HEAD = [disc(s * 1.070, 3.180, .055) for s in (-1, 1)]
TAIL = [disc(s * .890 + a, 3.195 + b, .024, 8) for s in (-1, 1) for a, b in ((0, .034), (-.036, -.022), (.036, -.022))]
CUT = [(-.441, ZB), (-.408, 1.040), (-.394, 1.060), (-.370, 1.066), (.370, 1.066), (.394, 1.060), (.408, 1.040), (.441, ZB)]          # opening for the coupler
def front(M, lights, dots, frame="white", r=.039):
    lit = lights == "head"; D = [(m, Polygon(disc(s * y, z, r))) for y, z, m in dots for s in ((-1, 1) if y else (1,))]
    C.paint(M, [("black", PANEL)] + [("cabgl", q) for q in SCREENS] + D + [("led_o", DEST)] + [("head" if lit else "headoff", q) for q in HEAD] + [("tailoff" if lit else "tail", q) for q in TAIL], PANEL)
    C.cheeks(M, lambda a, b, roof: frame); band(M, frame); w = lambda y, z, e=-.022: P(y, z, e)
    for s in (-1, 1):
        for a, b, t in (((.966, 1.770), (.560, 2.300), .020), ((.925, 1.785), (.545, 2.275), .016), ((.535, 1.990), (.535, 2.500), .024)): M.bar("dark", w(s * a[0], a[1]), w(s * b[0], b[1]), t, .014)
    G = [y for y in C.gy if abs(y) < 9]
    for a, b in ((-.866, 1.300), (-1.285, -1.075)):                                 # rails under the windscreen
        n = [a] + [y for y in G if a + .02 < y < b - .02] + [b]
        for p, q in zip(n, n[1:]): M.bar("dark", w(p, 1.778, -.012), w(q, 1.778, -.012), .020, .020)
def band(M, mat):
    """the white band below the panel: it stands proud of the panel and fades into the corners"""
    zt = LEDGE - .001; O = Polygon([(-y, z) for y, z in FOOT] + [(-FOOT[-1][0], zt), (FOOT[-1][0], zt)] + [(y, z) for y, z in FOOT[::-1]]).buffer(0); C.lay(M, mat, O.difference(Polygon(CUT[:1] + CUT[1:-1] + CUT[-1:] + [(.441, 0), (-.441, 0)])))
    e = FOOT[-1][0]; ys = [-e] + [y for y in C.gy if -e < y < e] + [e]
    for a, b in zip(ys, ys[1:]): M.quad(mat, A(nose(a), a, zt), A(nose(b), b, zt), A(X(b, LEDGE), b, LEDGE), A(X(a, LEDGE), a, LEDGE))
    C.under(M, CUT)
