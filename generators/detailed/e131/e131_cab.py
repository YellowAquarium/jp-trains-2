"""The cab of the wide E131 sets (-0, -200, -500, -600; the -800 and the narrow -1000 have files of their own): one gently bowed front with a black glass panel up to the roof, a gangway door in a steel frame in the
middle, a frame in white (or the line's blue) that rounds over into the sides and the roof, and two blocks below the panel that stand 8 cm proud and fade
into the corners. Open space behind the skirt. The shape is good to about 2 cm.
x is the distance behind the front, y to the viewer's left, z above the rail."""
import numpy as np
import shapely
from scipy.interpolate import PchipInterpolator as Q
from shapely.geometry import Polygon, box as sbox
import soft_cab, skirts
from lowpoly_kit import A, HALF, FLAT, rect, rrect, FLOOR, CEIL_LOOP, XSECT, WIN_R, ZB, LIN
XS, XW, LEDGE = .372, .400, 1.168                   # the rounded corner is straight from XS, the stainless body starts at XW; top of the two lower blocks
SIDE = [(1.312, LEDGE), (1.333, 1.30), (1.353, 1.41), (1.368, 1.55), (1.376, 1.70), (1.381, 1.90), (1.382, 2.40), (1.380, 2.75), (1.374, 2.92), (1.360, 3.05)]          # outline of the black panel
_z = Q([0, .2, .45, .7, .9, 1.0, 1.1, 1.2, 1.28, 1.335, 1.360], [3.498, 3.492, 3.470, 3.437, 3.400, 3.379, 3.353, 3.307, 3.236, 3.153, 3.05])
FOOT = [(1.250, ZB), (1.272, 1.0), (1.295, 1.09), (1.3118, LEDGE - .001)]
wall = lambda z: float(np.interp(z, [b for _, b in HALF[:8]], [a for a, _ in HALF[:8]]))
nose = lambda y: -.1098 + .0822 * y * y                # front of the lower blocks
class Cab(soft_cab.Cab):
    def __init__(s):
        top = [(1.345, (FLAT, 3.12))] + list(zip((1.316, 1.284, 1.247, 1.205, 1.146, 1.040, .872, .620, .312, 0.), HALF[7:]))
        s.edge = FOOT + SIDE + [(y, float(_z(y))) for y, _ in top]; s.nw = len(FOOT + SIDE) + 2; s.xs, s.xt, s.xw, s.k, s.steps = XS, XS, XW, (.80, .72), (0, .09, .19, .30, .42, .56, .72, 1)
        s.back = [(XS, wall(z), z) for _, z in FOOT + SIDE] + [(XS, *p) for _, p in top]
        s._m = Q([.9, 3.10, 3.20, 3.35, 3.50, 3.6], [0., 0., .004, .018, .040, .057]); s._c = lambda z: 0.; s.yr = 1.; s.zr = (.90, 3.60)
        g = [y for y, _ in top[3:-1]]; s.gy = sorted({-9., 9., 0., *g, *(-y for y in g)}); s.gz = [-9.] + [z for _, z in s.edge[:s.nw + 1]] + [9.]
        s.outline = Polygon([(-y, z) for y, z in s.edge] + [(y, z) for y, z in s.edge[-2::-1]])
    def X(s, y, z): return nose(y) if z < LEDGE - .0005 else super().X(y, z) + .037 * y * y
C = Cab(); X, P = C.X, C.P

# --- openings, glass, display and lamps
GAP = .459                                           # half width of the open middle under the door
DOOR = [(-.442, 1.098), (.442, 1.098), (.442, 2.930), (.458, 2.930), (.458, 3.128), (-.458, 3.128), (-.458, 2.930), (-.442, 2.930)]            # steel frame of the gangway door
def _arch(w, z0, z1, r, n=5): a = np.linspace(0, np.pi / 2, n); q = [(w - r + r * np.cos(t), z1 - r + r * np.sin(t)) for t in a]; return [(-w, z0), (w, z0)] + q + [(-y, z) for y, z in q[::-1]]
HOLE = _arch(.380, 1.145, 3.073, .10)
LEAFWIN = rrect(-.200, .200, 1.822, 2.885, .060, 3)
PANEL = C.outline.intersection(sbox(-9, LEDGE, 9, 9)).difference(Polygon(DOOR))
_in = C.outline.buffer(-.070, join_style="round")
SCREENS = [_in.intersection(sbox(*q)).buffer(-.02).buffer(.02, quad_segs=2) for q in ((.515, 1.930, 9, 9), (-9, 1.930, -.515, 9))]
DEST = rect(-.303, .303, 3.215, 3.420)
def disc(y, z, r, n=14): return [(y + r * np.cos(a), z + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
HEAD = [disc(s * 1.077, 3.173, .055) for s in (-1, 1)]
TAIL = [disc(s * .890 + a, 3.200 + b, .024, 8) for s in (-1, 1) for a, b in ((0, .034), (-.036, -.022), (.036, -.022))]
def front(M, lights, dots, frame="white", r=.039):
    """dots: [(distance from the middle, height, material)] under the windscreens, the same on both sides, r: their radius; frame: material round the panel"""
    lit = lights == "head"; D = [(m, Polygon(disc(s * y, z, r))) for y, z, m in dots for s in (-1, 1)]
    C.paint(M, [("black", PANEL)] + [("cabgl", q) for q in SCREENS] + D + [("led_o", DEST)] + [("head" if lit else "headoff", q) for q in HEAD] + [("tailoff" if lit else "tail", q) for q in TAIL], PANEL)
    C.cheeks(M, lambda a, b, roof: frame); blocks(M, frame); door(M)
    w = lambda y, z, e=-.022: P(y, z, e)
    for s in (-1, 1):                                                              # wipers and the bar under the windscreen
        for a, b, t in (((.975, 1.785), (.560, 2.335), .020), ((.930, 1.800), (.545, 2.310), .016), ((.530, 2.010), (.530, 2.510), .024)): M.bar("dark", w(s * a[0], a[1]), w(s * b[0], b[1]), t, .014)
        for a, b in ((.490, .905), (1.045, 1.245)): M.bar("dark", w(s * a, 1.800, -.014), w(s * b, 1.800, -.014), .020, .020)
CH = (.549, .008)                                   # the blocks' inner ends are cut at an angle: from the front at y = CH[0] back to x = CH[1] at the gap
STEP = (.644, 1.070)                                # foot step let into the upper inner corner of each block
def blocks(M, mat):
    zt = LEDGE - .001; E = [p for p in FOOT]; ys = sorted({CH[0], STEP[0], *(y for y in C.gy if CH[0] < y < E[0][0])})
    side = Polygon([(CH[0], ZB)] + E + [(STEP[0], zt), STEP, (CH[0], STEP[1])])
    for s in (-1, 1):
        C.lay(M, mat, side if s > 0 else Polygon([(-y, z) for y, z in side.exterior.coords[:-1]])); f = lambda m, *p: M.quad(m, *(A(x, s * y, z) for x, y, z in (p if s > 0 else p[::-1]))); n = nose
        f(mat, (CH[1], GAP, ZB), (n(CH[0]), CH[0], ZB), (n(CH[0]), CH[0], STEP[1]), (CH[1], GAP, STEP[1]))                          # slanted inner end
        b = CH[1] + .004; f(mat, (b, GAP, STEP[1]), (b, STEP[0], STEP[1]), (b, STEP[0], zt), (b, GAP, zt)); f(mat, (b, STEP[0], STEP[1]), (n(STEP[0]), STEP[0], STEP[1]), (n(STEP[0]), STEP[0], zt), (b, STEP[0], zt))
        q = [(b, GAP, STEP[1]), (n(CH[0]), CH[0], STEP[1]), (n(STEP[0]), STEP[0], STEP[1]), (b, STEP[0], STEP[1])]; M.fan(mat, [A(x, s * y, z) for x, y, z in (q if s > 0 else q[::-1])])
        for a, c in zip(ys[1:], ys[2:] + [E[-1][0]]): f(mat, (n(a), a, zt), (n(c), c, zt), (X(c, LEDGE), c, LEDGE), (X(a, LEDGE), a, LEDGE))                       # the ledge on top
        f(mat, (b, GAP, zt), (b, STEP[0], zt), (X(STEP[0], LEDGE), STEP[0], LEDGE), (X(GAP, LEDGE), GAP, LEDGE))
        # closed underneath, and the walls of the open middle
        for a, c in zip(ys, ys[1:] + [E[0][0]]): f("dark", (XS, a, ZB), (XS, c, ZB), (n(c), c, ZB), (n(a), a, ZB))
        f("dark", (XS, GAP, ZB), (XS, CH[0], ZB), (n(CH[0]), CH[0], ZB), (CH[1], GAP, ZB)); R = [C.ring(0, t, s) for t in C.steps]; c = A(XS, s * E[0][0], ZB)
        for a, d in zip(R, R[1:]):
            if np.linalg.norm(np.cross(d - a, c - a)) > 1e-7: M.tri("dark", a, d, c)
        f("dark", (XS, GAP, ZB), (CH[1], GAP, ZB), (CH[1], GAP, DOOR[0][1]), (XS, GAP, DOOR[0][1])); f("black", (CH[1], GAP, DOOR[0][1]), (CH[1], GAP, LEDGE), (CH[1], .442, LEDGE), (CH[1], .442, DOOR[0][1]))
    yb = wall(ZB); zd = DOOR[0][1]; M.quad("dark", A(XS, -yb, ZB), A(XS, yb, ZB), A(XW, yb, ZB), A(XW, -yb, ZB)); M.quad("dark", A(XS, -GAP, ZB), A(XS, GAP, ZB), A(XS, GAP, zd), A(XS, -GAP, zd)); M.quad("dark", A(0, -GAP, zd), A(0, GAP, zd), A(XS, GAP, zd), A(XS, -GAP, zd))
def door(M):
    a, b, c = -.018, .012, .070; at = lambda x: (lambda u, v: A(x, u, v)); M.holes("frame", DOOR, [HOLE], at(a)); M.ring_wall("frame", [A(a, *p) for p in DOOR], [A(b, *p) for p in DOOR]); M.ring_wall("frame", [A(a, *p) for p in HOLE], [A(b, *p) for p in HOLE]); M.ring_wall("black", [A(b, *p) for p in HOLE], [A(c, *p) for p in HOLE])
    M.holes("black", HOLE, [LEAFWIN], at(c)); M.fan("cabgl", [A(c, *p) for p in LEAFWIN])
    M.box("rail", c - .012, c, .245, .295, 1.700, 1.850); M.box("rail", c - .040, c - .024, .170, .275, 1.795, 1.815); M.box("rail", c - .030, c, .262, .280, 1.795, 1.815)                    # handle

def interior(M, XP):
    a, b = round(LIN - .10, 3), round(LIN - .06, 3); M.quad("floor", A(.16, -a, FLOOR), A(XP, -b, FLOOR), A(XP, b, FLOOR), A(.16, a, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.30, y0 * .95, z0), A(XP, y0, z0), A(XP, y1, z1), A(.30, y1 * .95, z1))
    win, dr = rrect(-1.10, -.45, 2.05, 2.75, WIN_R), [(-.35, FLOOR), (.35, FLOOR), (.35, 2.95), (-.35, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(-.2, .2, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    for a, b in ((-1.26, -.46), (.46, 1.26)): M.extrude_xz("desk", [(.20, FLOOR), (.82, FLOOR), (.82, 1.99), (.60, 2.10), (.20, 2.05)], a, b)
    M.box("white", .30, .50, .74, .96, 2.05, 2.11, faces="top")             # the driver's timetable
    M.box("dark", .95, 1.30, .65, 1.05, FLOOR, 1.62, faces="top"); M.box("seat", 1.24, 1.32, .65, 1.05, 1.62, 2.35)

# --- skirt: leaning black plates that bend round into short wings along the sides
class Skirt:
    """The plates of one side, as heights and what lies there. inner, outer: [(z, y)] inner and outer edge; lean: [(z, x)] how far back the plate is; rear: [(z, x)] rear edge of the
    wing; bar: a plate runs right across the middle up to this height (0: two separate blocks); crease: sharper bends than this many degrees stay edges;
    fold: ((z, y), (z, y)) outer and inner end of a slanting fold, the heights of everything else are those at its outer end; lip: (x, y, z0, z1) front of a strip across the bottom, its half width
    and heights; more: other plates that belong to it; corner: how far the bend round to the side reaches back and in"""
    def __init__(s, inner=((.150, .425), (.62, .650)), outer=((.150, 1.060), (.42, 1.290), (.62, 1.290)), lean=((.150, .006), (.185, -.012), (.225, -.014), (.42, .056), (.62, .130)), rear=((.150, .60), (.62, .93)), bar=0., rows=(.167, .185, .205, .225, .30, .52), mat="skirt", crease=75, fold=None, lip=None, more=(), corner=(.20, .15)):
        s.fold, s.lip, s.more, s.corner = fold, lip, more, corner
        s.inner, s.outer, s.rear, s._x, s.bar, s.mat, s.crease = inner, outer, rear, Q(*zip(*lean)), bar, mat, crease; s.z0, s.z1 = lean[0][0], lean[-1][0]; s.rows = sorted({*rows, *(z for z, _ in (*inner, *outer) if s.z0 <= z <= s.z1), s.z0, s.z1, *([bar] if bar else [])})
    at = staticmethod(lambda P, z: float(np.interp(z, *zip(*P))))
    def back(s, y, z):
        """how far back the plate is at y"""
        c, r = s.corner; return float(s._x(z)) + c * (1 - np.sqrt(1 - min(1., max(0., (y - s.at(s.outer, z) + r) / r)) ** 2))
    def lift(s, p):
        """height with the slant of the fold"""
        if not s.fold: return p
        (zo, yo), (zi, yi) = s.fold; f = zi + (zo - zi) * min(1., max(0., (p[1] - yi) / (yo - yi))); z = p[2]
        return np.array((p[0], p[1], s.z0 + (z - s.z0) * (f - s.z0) / (zo - s.z0) if z <= zo and zo > s.z0 else f + (z - zo) * (s.z1 - f) / (s.z1 - zo)))
    def col(s, z, u): return s.lift(s._col(z, u))
    def _col(s, z, u):
        """u -1 to 0 across the middle, 0 to 1 across the plate, 1 to 2 round the corner, 2 to 3 back along the side"""
        c, r = s.corner; w = s.at(s.outer, z); x = float(s._x(z)); a, b = s.at(s.inner, z), w - r
        if u < 0: return np.array((x, a * (u + 1), z))
        if u <= 1: return np.array((x, a + (b - a) * u, z))
        if u <= 2: t = (u - 1) * np.pi / 2; return np.array((x + c * (1 - np.cos(t)), b + r * np.sin(t), z))
        return np.array((x + c + (s.at(s.rear, z) - x - c) * (u - 2), w, z))
    def build(s, M, t=.030):
        for q in s.more: q.build(M, t)
        U = (0, .5, 1, 1.17, 1.34, 1.5, 1.67, 1.84, 2, 3); F, I = [], {}; key = lambda p: tuple(np.round(p, 5)); lo, hi = s.z0, s.z1
        def inn(z, u):
            h = 1e-3; p = s.col(z, u); a = s.col(z, min(u + h, 3)) - s.col(z, max(u - h, -1)); b = s.col(min(z + h, hi), max(u, 0)) - s.col(max(z - h, lo), max(u, 0)) if u >= .5 else np.array((float(s._x(min(z + h, hi)) - s._x(max(z - h, lo))), 0, min(z + h, hi) - max(z - h, lo)))
            n = np.cross(a, b); n = n / np.linalg.norm(n); n = n if n[0] > 0 or (abs(n[0]) < .05 and n[1] < 0) else -n; q = p + n * t; return (q[0], q[1] if p[1] > 1e-6 else 0., max(q[2], lo))
        for a, b in zip(s.rows, s.rows[1:]):
            for u, v in zip(U, U[1:]) if not (s.bar and b <= s.bar + 1e-9) else zip((-1, *U), U):
                q = [(a, u), (a, v), (b, v), (b, u)]; p = [s.col(*w) for w in q]; F.append([tuple(w) for w in p])
                for w, r in zip(q, p): I.setdefault(key(r), inn(*w))
        J = {**{key(p): v for p, v in I.items()}, **{key((p[0], -p[1], p[2])): (v[0], -v[1], v[2]) for p, v in I.items()}}
        if s.lip: x, y, a, b = s.lip; M.box(s.mat, x, x + .05, -y, y, a, b)
        skirts._plate(M, s.mat, F + [[(x, -y, z) for x, y, z in f[::-1]] for f in F], lambda p: J[key(p)])
def under_front(M, skirt, foot=.44):
    """skirt, and what stands in the open space behind it. The coupler itself is put on by coupler.py"""
    skirt.build(M)
    for s in (-1, 1):
        M.box("equip", .27, .36, s * .420, s * .560, .600, ZB + .01); M.box("black", .262, .27, s * .465, s * .515, .700, .820)                    # spring boxes beside the coupler
        for y0, y1, x0, x1 in ((.80, .87, .30, .37), (1.02, 1.09, .30, .37), (1.18, 1.25, .62, .70)): M.box("dark", x0, x1, s * y0, s * y1, foot, ZB + .01)            # posts that carry the skirt
        for y0, y1 in ((.80, .87), (1.02, 1.09)): M.box("dark", max(.10, skirt.back(y1, foot) + .035), .30, s * y0, s * y1, foot, foot + .06)
    M.box("equip", .24, .32, -.62, .62, .545, .620)                                                      # cross beam
    M.prism("equip2", "x", -1.02, .765, .070, .10, .28, n=10); M.box("dark", .16, .22, -1.05, -.99, .765, ZB + .01)                                    # air cock at the viewer's right
    M.box("dark", .55, 1.35, -.24, .24, .74, 1.0)
