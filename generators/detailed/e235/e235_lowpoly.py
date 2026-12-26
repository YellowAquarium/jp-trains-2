"""JR East E235 family, simplified low poly: body, doors, roof and cars that both sub-classes share (the cab is in e235_cab.py). The sub-classes' own folders
hold their liveries, formations and pictures. Shared parts from the texture kit (commuter.py, parts.py, skirts.py), the E231-1000's folder and the E233's.
x runs along the car from its car 1 end, z up from the rail, in metres; the side y < 0 is the one seen with car 1 on the left."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [HERE, E231, os.path.join(HERE, "..", "texkit"), os.path.join(HERE, "..", "e233")]
import body
LOW = [(1.355, .95), (1.389, 1.08), (1.410, 1.178), (1.434, 1.30), (1.461, 1.433), (1.4710, 1.495), (1.475, 1.55)]         # the side curves in towards the foot
WALL = 3.372                                                                                                               # the side is upright up to here, then the roof curves over
HALF = LOW + [(1.475, WALL), (1.459, 3.400), (1.424, 3.426), (1.35, 3.452), (1.22, 3.483), (1.05, 3.516), (.85, 3.549), (.60, 3.583), (.30, 3.610), (0.0, 3.620)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, PTOP=3.044, FLOOR=1.13, END0=0.25, END1=19.75, WIN_R=0.155); L.HZ, L.HY = np.array([z for _, z in HALF[:8]]), np.array([y for y, _ in HALF[:8]])
import e231_1000_lowpoly as G
import commuter, parts as K, e235_cab as C
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from e233_parts import pantograph, tidy, run, MID, CAB
from lowpoly_kit import MAT, Mesh, A, rect, rrect, FLAT, DI, END0, END1, PTOP, YB, ZB, end_wall, bogie, air_tank
def _round(x0, x1, z0, z1, r=0.09, seg=4): return rrect(x0, x1, z0, z1, r, max(seg, 4))
L.panel.__globals__["rrect"] = _round                                  # round window corners without flats
MAT.update(commuter.MATS)
MAT.update({"fface": dict(c=(22, 24, 28), metal=0.1, rough=0.35), "fgrey": dict(c=(96, 100, 107), metal=0.2, rough=0.45), "skirt": dict(c=(58, 62, 70), metal=0.15, rough=0.6), "black": dict(c=(22, 24, 27), metal=0.1, rough=0.45),
            "tailoff": dict(c=(46, 48, 52), metal=0.1, rough=0.25), "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2)})
CE1 = 19.50; CREW = 1.745; XP = 2.15; LEAF_WIN = (1.930, 2.897)
CAB_DOORS = [3.747, 7.28, 12.22, 17.16]; DOORS = [2.59, 7.53, 12.47, 17.41]
AC = {"cab": (8.58, 12.67), "mid": (8.79, 12.87)}
AC_END = [(1.055, -.060), (1.047, .050), (1.020, .115), (.965, .170), (.880, .222), (.770, .270), (.640, .315), (.490, .355), (.330, .385), (.165, .403), (0., .410)]     # arched lid over a low casing
def ac(M, x0, x1):
    K.ac_unit(M, x0, x1, HALF, width=1.06, lean=.04, profile=AC_END)
    for k in (-1, 1):                                                    # the gutter under it, along the roof's edge
        r = K.roof_curve(HALF); M.box("roof", x0 - .55, x1 + .75, k * 1.09, k * 1.20, r(1.20) - .02, r(1.09) + .028, faces="top")
OVER = .625                                                             # half width of the coloured field over a door

def round_ends(starts, r=.045, seg=5):
    """the outer corners of stripes that begin on the side, to be cut round: starts: [(x, lower edge, upper edge)]"""
    a = np.linspace(0, np.pi / 2, seg + 1); return [Polygon([(x, z)] + [(x + r * (1 - np.sin(t)), z - h * r * (1 - np.cos(t))) for t in a]) for x, z0, z1 in starts for h, z in ((-1, z0), (1, z1))]
def bare(M, mats, shapes):
    """bare metal inside the shapes, where the stripes give way: shapes: {side: [polygons in x and z]}"""
    X = lambda c: (c[1] - c[0])[0] * (c[2] - c[0])[1] - (c[1] - c[0])[1] * (c[2] - c[0])[0]; U = {k: unary_union(v) for k, v in shapes.items()}
    for m in mats:
        out = []
        for t in M.t[m]:
            P = np.array(t); T = Polygon(P[:, [0, 2]]); S = U.get(int(np.sign(P[0, 1])))
            if S is None or abs(P[:, 1]).min() < 1.44 or T.area < 1e-9 or T.intersection(S).area < 1e-9: out.append(t); continue
            w = np.linalg.solve(np.c_[P[:, [0, 2]], np.ones(3)], P[:, 1]); turn = X(P[:, [0, 2]])
            for g, to in ((T.difference(S), out), (T.intersection(S), M.t["stain"])):
                for q in constrained_delaunay_triangles(g).geoms:
                    c = np.array(q.exterior.coords)[:3]; c = c if X(c) * turn > 0 else c[::-1]; to.append(tuple(A(x, w @ (x, z, 1), z) for x, z in c))
        M.t[m] = out
PLATES = {"cab": (5.55, 14.70), "mid": (5.08, 14.98)}                    # speaker plates over the windows

class E235:
    """bands: [(z0, z1, material)] stripes under the windows; cant: stripes along the roof edge; doors: material of the door leaves where they are painted, with a field of the same colour over each door.
    start: (x where the lower stripes start, x where the upper ones start) on the cab cars; base: colour of the lower front panel; under: {car type: boxes under the floor}"""
    def __init__(s, under, base="fface", bands=(), cant=(), doors=None, start=(2.40, 1.35)):
        s.under, s.base, s.bands, s.cant, s.leafpaint, s.start = under, base, list(bands), list(cant), doors, start
        s.T = commuter.Train(win=(1.930, 2.910), bands=bands, cant=cant, door_top=3.025, leaf_win=LEAF_WIN, leaf_r=.035, jamb=.05, roof_from=3.40)
        s.bare = commuter.Train(win=(1.930, 2.910), bands=(), cant=(), door_top=3.025, leaf_win=LEAF_WIN, leaf_r=.035, jamb=.05, roof_from=3.40); commuter.G.WIN = commuter.L.WIN = s.T.win; s.bare.lo, s.bare.hi = s.T.lo, s.T.hi
    def door(s, M, k, d):
        n = len(M.parts); s.T.door(M, k, d, wins=[(d - .535, d - .145), (d + .145, d + .535)])
        if s.leafpaint:
            for p in list(M.parts.values())[n:]:
                if "leaf" in p["t"]: p["t"][s.leafpaint] = p["t"].pop("leaf")
    def cantrail(s, M, k, x0, x1, doors, ways=()):
        """the wall between the tops of the doorways and the roof edge, cut at the doorways; ways: further cuts (x)"""
        y = k * FLAT; q = lambda m, a, b, u, v: M.quad(m, A(a, y, u), A(b, y, u), A(b, y, v), A(a, y, v)); cuts = sorted({x0, x1, *(d + e for d in doors for e in (-.70, .70)), *ways}); z1 = 3.372
        if s.cant: cuts = sorted({*cuts, max(x0, s.start[1])} if x0 < s.start[1] - .01 and x0 > .3 else set(cuts))
        for a, b in zip(cuts, cuts[1:]):
            d = next((d for d in doors if a < d < b), None); B = s.cant if not (x0 > .3 and b <= s.start[1] + 1e-6) else ()
            if d is not None and s.leafpaint:
                q("stain", a, b, PTOP, 3.094)
                for m, u, v in (("stain", a, d - OVER), (s.leafpaint, d - OVER, d + OVER), ("stain", d + OVER, b)): q(m, u, v, 3.094, z1)
                continue
            for u, v in L.uncut(PTOP, z1, B): q("stain", a, b, u, v)
            for u, v, m in B: q(m, a, b, u, v)
        y = k * (FLAT - .07); a, b = x0 + .02, x1 - .02; z = 3.035; M.quad("lining", A(a, y, z), A(b, y, z), A(b, y, z1 - .04), A(a, y, z1 - .04))
    def ends(s, M, x, d=1): end_wall(M, x, d); K.gangway_frame(M, x, d, z1=3.10)
    def aerial(s, M, x, y=0.0, plate=True, h=.36): K.aerial(M, HALF, x, y, (.40, .40) if plate else None, h)
    def rails(s, M, k, X, z0=1.27, z1=2.62, t=.011, off=.026):
        """handrails beside the crew door: they follow the curve of the side"""
        Z = [z0 + .01, 1.36, 1.433, 1.495, 1.55, z1 - .01]; P = [(C.wall(z) + off, z) for z in Z]
        for x in X:
            for (y0, a), (y1, b) in zip(P, P[1:]):
                q = lambda u0, v0, u1, v1: M.quad("rail", A(x + u0, k * (y0 + v0), a), A(x + u1, k * (y0 + v1), a), A(x + u1, k * (y1 + v1), b), A(x + u0, k * (y1 + v0), b)); q(-t, t, t, t); q(-t, -t, -t, t); q(t, t, t, -t)
            for z in (z0, z1 - .02): y = C.wall(z); M.box("rail", x - t - .002, x + t + .002, k * (y - .012), k * (y + off + t + .002), z, z + .02)
    def cab(s, lights, under="Tc", toilet=0, aerials=((1.17, 0.0, 1), (4.25, 0.0, 1), (16.10, .30, 0)), roof=()):
        M = Mesh(); T = s.T; D = CAB_DOORS; x0 = C.XW; wa = D[0] - .70
        W = {(4.447, 6.58): [(5.19, 5.91, None)], (7.98, 11.52): [(8.73, 10.77, None)], (12.92, 16.46): [(13.67, 15.71, None)], (17.86, CE1): [(18.65, 19.36, None)]}
        for k in (-1, 1):
            c0, c1 = CREW - .262 - .05, CREW + .262 + .05
            s.bare.panel(M, k, x0, c0, [(.43, 1.23, None, 2.39, 3.020)]); s.bare.crew_door(M, k, CREW, .262, (1.563, 1.917, 2.106, 2.869), jamb=.05, rails=False); s.rails(M, k, (CREW - .335, CREW + .335))
            if s.bands and s.start[0] < wa: s.bare.panel(M, k, c1, s.start[0], []); T.panel(M, k, s.start[0], wa, [])
            else: s.bare.panel(M, k, c1, wa, [])
            for d in D: s.door(M, k, d)
            for (a, b), w in sorted(W.items()): T.panel(M, k, a, b, [] if k == toilet and b == CE1 else w, end=CE1)
            s.cantrail(M, k, x0, CE1, D, (c0, c1)); T.display(M, k, 9.47, 10.03, 3.07, 3.232)
        T.roof(M, x0, CE1); T.floor_plate(M, x0, CE1); s.ends(M, CE1)
        T.interior(M, XP + .02, CE1 - .02, D, W, True, False, toilet)
        C.front(M, lights, s.base); C.under_front(M); C.interior(M, XP)
        s.underfloor(M, under, False, (2.83, 16.65)); ac(M, *AC["cab"]); K.post_aerials(M, HALF, None, (.89, .42))
        for x, y, p in aerials: s.aerial(M, x, y, p, .36 if p else .27)
        if s.bands and s.cant: s.gaps(M, PLATES["cab"], round_ends([(x, q[0][0], q[-1][1]) for x, q in zip(s.start, (s.bands, s.cant))]))
        s.on_roof(M, roof); return M
    def gaps(s, M, plates, more=()):
        """the lower one of the upper stripes gives way to the speaker plates"""
        q = [box(x - .160, s.cant[0][0], x + .160, s.cant[0][1]) for x in plates] + list(more); bare(M, {b[2] for b in (*s.bands, *s.cant)}, {-1: q, 1: q})
    def on_roof(s, M, boxes):
        """flat boxes and tank covers on the roof: (from, to, middle, half width, height over the roof, material)"""
        r = K.roof_curve(HALF)
        for a, b, y, w, h, m in boxes:
            e, zt = min(.09, h * .4), r(0) + h; zf = r(abs(y) + w) - .01; F = lambda i, z: [A(a + i, y - w + i, z), A(b - i, y - w + i, z), A(b - i, y + w - i, z), A(a + i, y + w - i, z)]
            R = [F(0, zf), F(0, zt - e), F(e * .13, zt - e * .5), F(e * .5, zt - e * .13), F(e, zt)]; [M.ring_wall(m, p, q) for p, q in zip(R, R[1:])]; M.fan(m, R[-1])
    def mid(s, under, motor=False, pant=(), toilet=0, aerials=(), last=17.41, end_wins=None, roof=(), turn=False):
        """last: middle of the last door; end_wins: windows behind it, where a car differs; turn: the toilet stands at the car 1 end: built the other way round, then turned"""
        M = Mesh(); T = s.T; D = DOORS[:3] + [last]
        W = {(END0, 1.89): [(.46, 1.17, None)], (3.29, 6.83): [(4.04, 6.08, None)], (8.23, 11.77): [(8.98, 11.02, None)], (13.17, last - .70): [(13.92, 15.96, None) if last > 17 else (13.92, 15.33, None)], (last + .70, END1): end_wins or [(18.83, 19.54, None)]}
        for k in (-1, 1):
            for d in D: s.door(M, k, d)
            for (a, b), w in sorted(W.items()): T.panel(M, k, a, b, [] if k == toilet and b == END1 else w)
            s.cantrail(M, k, END0, END1, D); T.display(M, k, 9.72, 10.28, 3.07, 3.232)
        T.roof(M, END0, END1); T.floor_plate(M, END0, END1); s.ends(M, END1); s.ends(M, END0, -1)
        T.interior(M, END0 + .02, END1 - .02, D, W, False, False, toilet); s.underfloor(M, under, motor, turn=turn); ac(M, *(AC["mid"] if not turn else [20 - v for v in AC["mid"][::-1]]))
        for i, x in enumerate(pant): pantograph(M, x, raised=i == 0)
        for x, y, p in aerials: s.aerial(M, x, y, p, .36 if p else .27)
        s.on_roof(M, roof)
        if s.cant: s.gaps(M, PLATES["mid"] if not turn else [20 - x for x in PLATES["mid"]])
        if turn: M.mapped(lambda p: A(20 - p[0], -p[1], p[2]))
        return M
    def underfloor(s, M, kind, motor, bogies=(3.1, 16.9), turn=False):
        for a, b, *q in s.under[kind]:
            if turn: a, b = 20 - b, 20 - a
            if q[0] == "tank": air_tank(M, a, b, zc=.66, r=.20)
            else: M.box(q[1], a, b, -1.16, 1.16, q[0], q[2] if len(q) > 2 else .98)
        for x in bogies: bogie(M, x, motor)
