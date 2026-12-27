"""The Odakyu 4000's cab: a gently bowed black and blue front between two rounded silver corner posts, an emergency door at the viewer's left, a blue cap
that rounds over into the roof, a silver chin that folds back under the blue, and a tall grey skirt with folded wings and open space behind it."""
import numpy as np
import shapely
from scipy.interpolate import CubicSpline
from shapely.geometry import Polygon, box as sbox
import soft_cab, skirts
from lowpoly_kit import A, HALF, FLAT, rect, rrect, FLOOR, CEIL_LOOP, XSECT, WIN_R, ZB, LIN
XW, XR = .695, 1.40                                 # the cab ends here and the stainless body starts; behind the cab the roof comes down to the body's own curve by here
W, BOW = 1.250, .130                                # half width of the front between the posts, and how far it is bowed back there
FOLD, TOPB = 1.290, 1.788                           # the blue panel on the front: its lower edge is the fold of the chin
Z1 = 3.343                                          # upper corners of the black panel
arch = lambda y: 3.405 - .0397 * y * y
N = next(i for i, (y, z) in enumerate(HALF) if y < FLAT - 1e-6)       # first point of the roof curve on the body section
# the cab's own roof section, fuller at the shoulders than the body's; same number of points as the body's roof curve
CAP = [(1.378, 3.340), (1.346, 3.424), (1.306, 3.472), (W, 3.512), (1.12, 3.548), (.93, 3.580), (.69, 3.612), (.345, 3.641), (0., 3.652)]; assert len(CAP) == len(HALF) - N
low_w = lambda z: W + max(0., FOLD - z) * .18       # the chin widens towards the foot
class Cab(soft_cab.Cab):
    def __init__(s):
        side = [(low_w(z), z, FLAT, z) for z in (ZB, 1.03, 1.12, 1.21, 1.275, FOLD, 1.305, 1.40, 1.52, 1.65, TOPB, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.12)] + [(W, z, *q) for z, q in zip((3.20, 3.248, 3.285, 3.315, Z1), [(FLAT, HALF[N - 1][1])] + CAP[:4])]
        top = [(y, arch(y), y, z) for y, z in CAP[4:]]
        R = side + top; s.nw = len(side) - 1; s.edge = [(a, b) for a, b, _, _ in R]
        s.xs, s.xt, s.xw, s.k, s.steps = .47, .62, XW, (.72, .90), (0, .07, .16, .26, .38, .52, .67, .83, 1)
        n = len(side) - 5; s.back = [(s.xs, y, z) for _, _, y, z in side[:n]] + [(s.xs + (s.xt - s.xs) * (i + 1) / 5, y, z) for i, (_, _, y, z) in enumerate(side[n:])] + [(s.xt, y, z) for _, _, y, z in top]
        s._m = soft_cab.Q([.90, ZB, 1.085, 1.20, 1.275, FOLD, 1.305, 1.45, TOPB, 2.07, 2.6, 3.0, 3.30, 3.45], [.097, .085, .047, .0205, .0032, .0002, .0008, .0105, .039, .0745, .1440, .1970, .2370, .2570]); s._c = lambda z: BOW * (s.yr / W) ** 2; s.yr = low_w(ZB); s.zr = (.90, 3.45)
        g = [y for y, _ in CAP[4:-1]]; s.gy = [-9, *(-y for y in g), 0, *g[::-1], 9]; s.gz = [-9] + sorted({b for _, b in s.edge if b < Z1 + 1e-6}) + [9]
        s.outline = Polygon([(-y, z) for y, z in s.edge] + [(y, z) for y, z in s.edge[-2::-1]])
C = Cab(); X, P = C.X, C.P

def curve(P, n):
    """an even curve through the points"""
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T) ** .5)]; f = CubicSpline(t, P); return [tuple(p) for p in f(np.linspace(0, t[-1], n))]
# --- panel, glass, display, lamps (y is to the viewer's left)
SCREEN, DOORWIN = rrect(-1.212, .425, 2.100, 3.045, .025, 1), [(1.182, 2.095), (1.180, 3.262), (.582, 3.308), (.582, 2.095)][::-1]
DEST = rect(-.957, .336, 3.072, 3.325)
_house = [(1.141, FOLD), (1.150, 1.477)] + curve([(1.150, 1.477), (1.146, 1.526), (1.122, 1.566), (1.060, 1.581), (.965, 1.566), (.840, 1.527), (.737, 1.462), (.673, 1.375), (.638, FOLD)], 20)[1:]
HOUSE = [Polygon([(s * y, z) for y, z in _house]) for s in (-1, 1)]
ring = lambda y, z, r, n=20: Polygon([(y + r * np.cos(a), z + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)])
HEAD, TAIL = [ring(s * .997, 1.419, .048) for s in (-1, 1)], [ring(s * .853, 1.391, .052) for s in (-1, 1)]
NOTCH = [(-.322, ZB), (-.320, .990), (-.300, 1.026), (-.256, 1.045), (.256, 1.045), (.300, 1.026), (.320, .990), (.322, ZB)]           # opening for the coupler
def front(M, lights):
    F = C.outline.difference(Polygon([(NOTCH[0][0], ZB - 1), *NOTCH[1:-1], (NOTCH[-1][0], ZB - 1)])); disp = Polygon(DEST)
    C.paint(M, [("black", F), ("lowface", sbox(-9, 0, 9, FOLD)), ("iblue", sbox(-9, FOLD, 9, TOPB))] + [("black", q) for q in HOUSE] + [("cabgl", SCREEN), ("cabgl", DOORWIN), ("led_o", disp)]
            + [("tail" if lights == "tail" else "tailoff", q) for q in TAIL] + [("head" if lights == "head" else "headoff", q) for q in HEAD], F)
    C.lay(M, "black", disp.buffer(.02, join_style="mitre"), .03)
    C.cheeks(M, lambda a, b, roof: "cap" if roof else "white"); C.under(M, NOTCH)
    for s in (-1, 1):                                                          # the roof behind the cab comes down from the cab's section to the body's
        H = HALF[N - 1:]; q = [(FLAT, HALF[N - 1][1])] + CAP
        for (a, b), (c, d), (e, f), (g, h) in zip(q, q[1:], H, H[1:]):
            v = [A(XW, s * a, b), A(XR, s * e, f), A(XR, s * g, h), A(XW, s * c, d)]; M.quad("roof", *(v if s > 0 else v[::-1]))
    w = lambda u, z: P(-u, z, -.022)                                               # wipers (u to the viewer's right)
    for (a, b), (c, d), t in (((-.385, 2.205), (.185, 2.213), .022), ((-.02, 2.208), (.540, 2.026), .026), ((.143, 2.250), (.710, 2.217), .022), ((.49, 2.234), (1.062, 2.022), .026), ((-.985, 2.030), (-.640, 2.600), .026), ((-.680, 2.480), (-.612, 2.690), .022)): M.bar("dark", w(a, b), w(c, d), t, .014)

# --- skirt: a bowed front plate folded back into a wing on each side, the lower edge turned under
_Z = [.165, .180, .210, .260, .330, .420, .548, .660, .775]
fold = lambda z: float(np.interp(z, [.165, .21, .27, .775, .80, .935], [.985, 1.005, 1.030, 1.155, 1.146, 1.122]))
rear = lambda z: (float(np.interp(z, [.165, .18, .21, .26, .33, .42, .548, .775], [.330, .365, .410, .458, .497, .522, .547, .575])), float(np.interp(z, [.165, .18, .21, .26, .33, .42, .548, .775], [.995, 1.022, 1.062, 1.110, 1.160, 1.207, 1.262, 1.342])))
plate = lambda y, z: .122 + .082 * (y / 1.12) ** 2 + float(np.interp(z, [.165, .18, .21, .26], [.070, .040, .014, 0]))
OPEN = [(.655, .935), (.612, .700), (.597, .640), (.565, .585), (.520, .556), (.470, .548)]
def skirt(M, mat="skirt", t=.03):
    sh = Polygon([(0, _Z[0])] + [(fold(z), z) for z in _Z] + [(1.143, .800), (1.130, .835), (1.122, .935)] + OPEN + [(0, .548)]); I = {}; F = []; key = lambda p: tuple(np.round(p, 5))
    def put(q, w):
        F.append(q)
        for p, v in zip(q, w): I.setdefault(key(p), v)
    gz = [-9] + _Z[1:] + [.835, 9]; gy = [-9, .25, .447, .655, .82, .97, 9]
    for a, b in zip(gy, gy[1:]):
        for c, d in zip(gz, gz[1:]):
            for g in shapely.get_parts(sh.intersection(sbox(a, c, b, d))):
                if g.geom_type != "Polygon" or g.area < 1e-7: continue
                for q in shapely.constrained_delaunay_triangles(g).geoms:
                    q_ = list(q.exterior.coords)[:3]
                    if q.area < 1e-8: continue
                    q_ = q_ if q.exterior.is_ccw else q_[::-1]
                    put([(plate(y, z), y, z) for y, z in q_], [(plate(y, z) + t, y - (.6 * t if y > fold(z) - 1e-4 else 0), max(z, _Z[1])) for y, z in q_])
    f = lambda z, u: tuple(np.array((plate(fold(z), z), fold(z), z)) * (1 - u) + np.array((*rear(z), z)) * u + np.array((-.012, .006, 0)) * 4 * u * (1 - u))
    n = lambda p, u: (p[0] + (t if u == 0 else .3 * t), p[1] - (.6 * t if u == 0 else t), max(p[2], _Z[1]))
    U = (0, .33, .67, 1)
    for a, b in zip(_Z, _Z[1:]):
        for u, v in zip(U, U[1:]):
            q = [f(a, u), f(a, v), f(b, v), f(b, u)]; w = [n(q[0], u), n(q[1], v), n(q[2], v), n(q[3], u)]
            for k in ((0, 1, 2), (0, 2, 3)): put([q[i] for i in k], [w[i] for i in k])
    for s in (1, -1):
        m = lambda p: (p[0], s * p[1], p[2]); skirts._plate(M, mat, [[m(p) for p in (q if s < 0 else q[::-1])] for q in F], lambda p: m(I[key(m(p))]))
def coupler(M, z=.855):
    h, H = .200, .185; O = [(-h, z - .13), (-.13, z - H), (.13, z - H), (h, z - .13), (h, z + .13), (.13, z + H), (-.13, z + H), (-h, z + .13)]; C_ = rect(-.150, .015, z - .095, z + .095); x0, x1 = -.19, -.05
    M.holes("equip2", O, [C_], lambda u, v: A(x0, u, v)); M.ring_wall("equip2", [A(x0, *p) for p in O], [A(x1, *p) for p in O]); M.fan("equip2", [A(x1, *p) for p in O])
    M.ring_wall("dark", [A(x0, *p) for p in C_], [A(x0 + .08, *p) for p in C_]); M.fan("black", [A(x0 + .08, *p) for p in C_])
    c = [A(x0, y, v) for y, v in ((.025, z - .07), (.165, z - .07), (.165, z + .07), (.025, z + .07))]; d = [A(x0 - .10, y, v) for y, v in ((.06, z - .02), (.10, z - .02), (.10, z + .02), (.06, z + .02))]; M.ring_wall("equip2", c, d); M.fan("equip2", d)
    M.box("dark", x1 - .005, .46, -.085, .085, z - .075, z + .075); M.box("dark", .46, 1.30, -.26, .26, .73, .99)
def under_front(M):
    skirt(M); coupler(M)
    B = [(-.560, .640), (-.520, .605), (-.415, .605), (-.330, .655), (.330, .655), (.415, .605), (.520, .605), (.560, .640), (.560, .655), (.445, .655), (.340, .712), (-.340, .712), (-.445, .655), (-.560, .655)]            # bar under the coupler
    M.holes("carrier", B, [], lambda u, v: A(.17, u, v)); M.holes("carrier", B[::-1], [], lambda u, v: A(.23, u, v)); M.ring_wall("carrier", [A(.17, *p) for p in B], [A(.23, *p) for p in B])
    for s in (-1, 1):
        M.box("carrier", .185, .300, s * .447, s * .553, .712, ZB + .01); M.quad("black", *(A(.182, s * y, v) for y, v in ((.478, .775), (.522, .775), (.522, .885), (.478, .885))))         # spring boxes that hold it
        M.box("dark", .24, .30, s * .47, s * .53, .66, .72)
        M.box("dark", .235, .300, s * .885, s * .955, .50, ZB + .01); M.box("dark", .200, .240, s * .885, s * .955, .50, .56)                                                 # brackets that carry the skirt
        M.box("dark", .430, .500, s * 1.095, s * 1.155, .52, ZB + .01); M.box("dark", .430, .500, s * 1.095, s * 1.195, .52, .56)

def interior(M, XP):
    w = LIN - .06; M.quad("floor", A(.20, -1.18, FLOOR), A(XP, -w, FLOOR), A(XP, w, FLOOR), A(.20, 1.18, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.52, y0 * .95, z0), A(XP, y0, z0), A(XP, y1, z1), A(.52, y1 * .95, z1))
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, WIN_R), [(.05, FLOOR), (.75, FLOOR), (.75, 2.95), (.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    M.extrude_xz("desk", [(.24, FLOOR), (.82, FLOOR), (.82, 1.98), (.60, 2.05), (.24, 2.00)], -1.12, .42)       # the desk stops short of the emergency door
    M.box("dark", .92, 1.24, -.85, -.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.18, 1.26, -.85, -.45, 1.62, 2.35)
