"""Keikyu New 1000 series, stainless cars in red and white film, 8-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python keikyu_1000_lowpoly.py OUTDIR [car names ...]
18 m cars with three doors a side on 1,435 mm gauge. Shared parts come from the texkit, e231-1000 and e233 folders."""
import sys, os
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [HERE, os.path.join(HERE, "..", "e233"), E231, os.path.join(HERE, "..", "texkit")]
import body
S = 1.40
HALF = [(S, 1.013), (S, 1.30), (S, 1.55), (S, 3.285), (1.386, 3.345), (1.342, 3.412), (1.262, 3.466), (1.10, 3.518), (.87, 3.564), (.62, 3.600), (.31, 3.630), (0., 3.640)]
LIN = 1.33
_ceil = [(LIN, 2.98), (1.16, 3.22), (.80, 3.34), (0.0, 3.41)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, FLAT=S, LIN=LIN, CEIL=_ceil, XSECT=[(-LIN, 1.13), (LIN, 1.13), *_ceil, *((-y, z) for y, z in _ceil[2::-1])], PTOP=2.985, FLOOR=1.13, END0=.25, END1=17.75, WIN_R=.115)
import e231_1000_lowpoly as G
import commuter, parts as K, keikyu_1000_cab as C
from e233_parts import pantograph, run
from lowpoly_kit import MAT, Mesh, A, END0, END1, end_wall, air_tank, rrect
MAT.update(commuter.MATS); MAT.update(K.MATS)
MAT.update({"kqred": dict(c=(200, 26, 38), metal=0.0, rough=0.38), "kqwhite": dict(c=(244, 238, 222), metal=0.0, rough=0.40), "skirt": dict(c=(206, 208, 212), metal=0.05, rough=0.5), "roll": dict(c=(214, 216, 219), metal=0.0, rough=0.5),
            "roof": dict(c=(190, 188, 183), metal=0.1, rough=0.65), "ac": dict(c=(180, 176, 169), metal=0.1, rough=0.6), "carrier": dict(c=(150, 146, 140), metal=0.3, rough=0.55), "tailoff": dict(c=(62, 58, 60), metal=0.2, rough=0.25), "lamp": dict(c=(206, 198, 182), metal=0.2, rough=0.25),
            "headoff": dict(c=(214, 218, 220), metal=0.3, rough=0.2), "seat": dict(c=(176, 52, 60), metal=0.0, rough=0.85), "gutter": dict(c=(92, 90, 88), metal=0.2, rough=0.6), "roofbox": dict(c=(196, 197, 198), metal=0.3, rough=0.5),
            "mast": dict(c=(226, 228, 229), metal=0.0, rough=0.5), "coupler": dict(c=(124, 122, 118), metal=0.4, rough=0.5), "rail": dict(c=(186, 189, 193), metal=0.4, rough=0.4), "post": dict(c=(70, 73, 78), metal=0.1, rough=0.5), "plateno": dict(c=(196, 198, 202), metal=0.3, rough=0.4)})
CE1 = END1; CREW, CJ = 1.362, .058; XP = 1.80
DOORS = [3.615, 9.000, 14.385]; HD, JAMB = .600, .113; P_ = HD + JAMB
AC = (7.96, 11.46)
UNIT = dict(width=1.100, lean=.05, profile=[(y, z - 3.640) for y, z in ((1.095, 3.632), (1.045, 3.716), (.960, 3.772), (.840, 3.834), (.690, 3.896), (.520, 3.944), (.340, 3.972), (.170, 3.985), (0., 3.989))])
SIDEWIN = {(DOORS[0] + P_, DOORS[1] - P_): [(5.070, 7.545, .5)], (DOORS[1] + P_, DOORS[2] - P_): [(10.455, 12.930, .5)], (DOORS[2] + P_, END1): [(15.857, 17.382, None)]}
WINS = {(END0, DOORS[0] - P_): [(.618, 2.143, None)], **SIDEWIN}
RED, WHITE = "kqred", "kqwhite"
BANDS = [(1.162, 1.597, RED), (1.597, 1.713, WHITE), (1.713, 1.797, RED)]; LEAF = [(1.100, 1.597, RED), *BANDS[1:]]
class Train(commuter.Train):
    def door(s, M, k, d, half=HD, **kw):
        """the film crosses the door leaves but not the bare frame round them"""
        q = dict(z1=s.door_top, leaf_win=s.leaf_win, win_r=s.leaf_r, jamb=s.jamb, half=half); q.update(kw)
        if not q.get("single"): q["wins"] = [(d - .523, d - .149), (d + .149, d + .523)]
        q0, b0 = L.side_strip, s.bands
        def strip(M_, mat, k_, a, b, z0, z1, **o):
            if mat != "leaf": return q0(M_, mat, k_, a, b, z0, z1, **o)
            for u, v in L.uncut(z0, z1, LEAF): q0(M_, mat, k_, a, b, u, v, **o)
            for u, v, m in LEAF:
                u, v = max(u, z0), min(v, z1)
                if v - u > 1e-6: q0(M_, m, k_, a, b, u, v, **o)
        L.side_strip = strip; s.bands = LEAF
        try: L.door(_Leaf(M, k, s), k, d, **q)
        finally: L.side_strip = q0; s.bands = b0
    def cantrail(s, M, k, x0, x1, gaps=()):
        """the wall above the doors, cut where the doorways and panels below it start"""
        c = [x0] + sorted(v for v in s.cuts if x0 + .02 < v < x1 - .02) + [x1]
        for a, b in zip(c, c[1:]): super().cantrail(M, k, a, b, gaps)
class _Leaf(commuter._Banded):
    def quad(s, mat, *p): return s.M.quad(mat, *p)
T = Train(win=(1.920, 2.858), bands=BANDS, cant=[(3.006, 3.236, RED)], door_top=2.955, leaf_win=(1.925, 2.850), leaf_r=.07, jamb=JAMB, roof_from=3.466)

# "KEIKYU" beside the crew door: red film with a slanted edge, the lettering on a bare field that is let into it. (px, py) in millimetres from the rear upper corner
K_ = [(242, 77), (303, 77), (263, 156), (366, 77), (390, 77), (316, 143), (328, 265), (263, 265), (257, 172), (207, 265), (150, 265)]
LETTERS = [K_, [(425, 78), (559, 78), (549, 98), (476, 98), (448, 157), (522, 157), (514, 172), (441, 172), (406, 247), (500, 247), (490, 265), (342, 265)], [(575, 79), (628, 79), (554, 265), (500, 265)],
           [(x + 411 + (13 if x > 310 and y > 200 else 0), y + 2) for x, y in K_], [(840, 81), (905, 81), (899, 180), (985, 81), (1007, 81), (893, 204), (860, 266), (803, 266), (847, 186)],
           [(1010, 81), (1071, 81), (1006, 235), (1005, 249), (1015, 257), (1031, 256), (1048, 244), (1061, 222), (1134, 81), (1157, 81), (1082, 228), (1058, 253), (1022, 269), (985, 270), (957, 261), (944, 242), (948, 222)]]
FIELD, SLANT = [(1195, 64), (1096, 284)], [(735, -205), (805, 64), (908, 284), (1118, 786), (1121, 806), (1114, 824), (1096, 843), (1062, 862), (1000, 884), (900, 902), (862, 906)]
def keikyu(M, k, a, b):
    """side wall between the crew door and the first passenger door"""
    y = k * S; f = lambda u, v: A(u, y, v); z0, z1 = BANDS[-1][1], L.PTOP; X = lambda p: 2.950 - p / 1000; Z = lambda p: 2.760 - p / 1000
    c = CREW + .30 + JAMB
    for p, q in ((a, c), (c, b)):
        for u, v in L.uncut(L.ZB, z0, BANDS): L.side_strip(M, "stain", k, p, q, u, v)
        for u, v, m in BANDS: L.side_strip(M, m, k, p, q, u, v)
    s = [(X(u), min(Z(v), z1)) for u, v in SLANT]; red = Polygon([(a, z1)] + [(X(735 + 70 * (Z(-205) - z1) / .269), z1)] + s[1:] + [(a, s[-1][1])])
    fld = Polygon([(X(805) + .02, Z(64)), (X(FIELD[0][0]), Z(64)), (X(FIELD[1][0]), Z(284)), (X(908) + .02, Z(284))]); mid = (X(150) + X(1157)) / 2; W = sbox(a, z0, b, z1)
    turn = (lambda q: q) if k > 0 else (lambda q: shapely.transform(q, lambda p: np.c_[2 * mid - p[:, 0], p[:, 1]]))           # it reads from left to right on both sides
    y = k * (S - .07); M.quad("lining", A(a, y, L.FLOOR), A(b - .06, y, L.FLOOR), A(b - .06, y, 2.98), A(a, y, 2.98)); M.quad("lining", A(a, y, L.FLOOR), A(a, k * (S - .004), L.FLOOR), A(a, k * (S - .004), 2.98), A(a, y, 2.98)); y = k * S
    lt = shapely.union_all([turn(Polygon([(X(u), Z(v)) for u, v in q])) for q in LETTERS])
    if k < 0: fld = Polygon([(X(805) + .02, Z(64)), (X(1096), Z(64)), (X(1195), Z(284)), (X(908) + .02, Z(284))])
    red = red.difference(fld).intersection(W); lt = lt.intersection(W)
    for m, g in ((RED, red), ("black", lt), ("stain", W.difference(red).difference(lt))):
        for q in [r for p in (sbox(a, 0, c, 9), sbox(c, 0, b, 9)) for r in shapely.get_parts(g.intersection(p))]:
            if q.geom_type != "Polygon": continue
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                if t.area > 1e-8: M.tri(m, *(f(*p) for p in list(t.exterior.coords)[:3]))
DIGITS = {}
def digits(M, k, text, x, z, h=.118):
    """car number in thin metal figures on the red"""
    from PIL import ImageFont
    import cv2
    from PIL import Image, ImageDraw
    F = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 400); w = .146
    for i, c in enumerate(text):
        if c not in DIGITS:
            im = Image.new("L", (420, 480)); ImageDraw.Draw(im).text((210, 430), c, font=F, fill=255, anchor="ms"); cs, hi = cv2.findContours((np.array(im) > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); r = [cv2.approxPolyDP(q, 3.5, True)[:, 0].astype(float) for q in cs]
            DIGITS[c] = [Polygon(r[j], [r[n] for n in range(len(r)) if hi[0][n][3] == j]).buffer(0) for j in range(len(r)) if hi[0][j][3] < 0]
        for q in DIGITS[c]:
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                P = [((a - 210) / 291 * h * 1.08 + (i - 1.5) * w, (430 - b) / 291 * h) for a, b in list(t.exterior.coords)[:3]]; M.tri("plateno", *(A(x - k * u, k * (S + .003), z - h / 2 + v) for u, v in P))

# (from, to, height of the bottom, material), metres from the end nearer car 1
UNDER = {"Mc": [(4.81, 5.01, .32, "equip2"), (5.25, 5.79, .41, "equip"), (5.79, 6.24, "tank"), (6.34, 7.03, .27, "equip2"), (7.03, 7.72, .28, "equip"), (7.72, 9.20, .25, "equip2"), (9.26, 10.10, .28, "equip2"), (10.10, 10.75, .28, "equip"), (10.75, 11.51, .27, "equip2"), (11.67, 12.30, .32, "equip2"), (12.30, 12.75, .28, "equip"), (12.84, 13.21, .47, "equip")],
         "M": [(4.83, 5.02, .31, "equip2"), (5.17, 5.60, .42, "equip"), (5.92, 6.83, .26, "equip2"), (7.29, 7.95, .31, "equip2"), (7.95, 8.45, .33, "equip"), (8.45, 9.14, .26, "equip2"), (9.14, 9.56, .33, "equip"), (9.56, 10.20, .32, "equip2"), (10.65, 11.50, "tank"), (11.53, 13.00, .28, "equip")],
         "T": [(4.83, 5.02, .31, "equip2"), (5.40, 6.90, .30, "equip"), (7.10, 8.10, "tank"), (8.40, 10.30, .28, "equip2"), (10.60, 11.50, "tank"), (11.80, 13.00, .40, "equip")]}
def bogie(M, bc, motor):
    """the shared bogie with its wheels set out for 1,435 mm gauge"""
    q = Mesh(); L.bogie(q, bc, motor); w = lambda y: float(np.sign(y) * np.interp(abs(y), [0, .45, .50, .62, .86, 1.10, 1.20], [0, .45, .680, .805, .880, 1.12, 1.20])); q.mapped(lambda p: A(p[0], w(p[1]), p[2]))
    for m, t in q.t.items(): M.t[m] += t
def underfloor(M, kind, motor):
    for a, b, *q in UNDER[kind]:
        if q[0] == "tank": air_tank(M, a, b)
        else: M.box(q[1], a, b, -1.12, 1.12, q[0], 1.04)
    for x in (3.0, 15.0): bogie(M, x, motor)
def tail_end(M, x, d=1): end_wall(M, x, d); K.gangway_frame(M, x, d)
def eaves(M, x0, x1):
    """gutter along the top of the side wall, and the long casing on each shoulder of the roof beside the air conditioner"""
    r = K.roof_curve(HALF)
    for s in (-1, 1):
        M.box("gutter", x0, x1, s * (S - .004), s * (S + .012), 3.238, 3.262)
        a, b, c = 7.40, 12.30, .24; y0, y1, z = 1.00, 1.305, 3.492; q = [(y1, r(y1) - .03), (y1, z), (y0, z + .072), (y0, r(y0) - .03)]; g = lambda x, d: [A(x + d * (0 if i in (0, 3) else 1), s * y, v) for i, (y, v) in enumerate(q)]
        F, E = g(a, c), g(b, -.02)
        for i in range(3): M.quad("roofbox", F[i], E[i], E[i + 1], F[i + 1])
        M.fan("roofbox", F); M.fan("roofbox", E[::-1])
def aerials(M):
    r = K.roof_curve(HALF); z = r(.08)
    for x in (1.36, 4.72): K._rings(M, "post", x, 0., [(.110, z - .03), (.110, z + .035)], 14); K._rings(M, "post", x, 0., [(.066, z + .03), (.060, 3.925), (.050, 3.952), (.030, 3.962)], 14)
    for a, b, n in ((1.845, 3.315, 2), (5.64, 6.28, 1)):                                                                 # aerials in white frames
        t = .034
        M.box("mast", a + .05, b - .05, -t / 2, t / 2, 3.966, 4.0); M.box("mast", a + .02, b - .02, -t / 2, t / 2, 3.722, 3.750)
        for x, d in ((a, 1), (b, -1)): M.extrude_xz("mast", [(x, z - .04), (x + d * t, z - .04), (x + d * t, 3.945), (x + d * (t + .025), 3.966), (x + d * .055, 4.0), (x + d * .018, 3.988), (x, 3.955)][::d], -t / 2, t / 2)
        for x in np.linspace(a, b, 2 * n + 1)[1::2]: K._rings(M, "dark", x, 0., [(.17, z - .03), (.17, z + .02), (.11, z + .06), (.10, z + .13), (.05, z + .16)], 12)
        for x in np.linspace(a, b, n + 1)[1:-1]: M.box("mast", x - .014, x + .014, -t / 2, t / 2, z - .03, 3.970)
        for x in (a + .017, b - .017): M.box("roof", x - .09, x + .09, -.12, .12, z - .03, z + .025, faces="top")
def body_sides(M, k, wins, x0, num):
    for d in DOORS: T.door(M, k, d)
    for (a, b), w in sorted(wins.items()): T.panel(M, k, a, b, w)
    T.cantrail(M, k, x0, END1); T.display(M, k, 11.290, 12.110, 3.034, 3.180); digits(M, k, num, 11.75, 1.300)
def car(n, kind, pant=(), lights=None):
    M = Mesh(); cab = lights is not None; x0 = C.XW if cab else END0; wins = SIDEWIN if cab else WINS; T.cuts = [d + e for d in DOORS for e in (-P_, P_)] + ([CREW + .30 + JAMB] if cab else [])
    for k in (-1, 1):
        if cab:
            T.crew_door(M, k, CREW, .30, (CREW - .152, CREW + .166, 2.010, 2.760), jamb=CJ, rails=False); keikyu(M, k, CREW + .30 + CJ, DOORS[0] - P_)
            for e in (-1, 1):                                                       # hand rails inside the doorway
                x = CREW + e * .270; M.box("rail", x - .008, x + .008, k * (S - .032), k * (S - .016), 1.32, 2.60)
                for z in (1.35, 2.55): M.box("rail", *sorted((x, CREW + e * .301)), k * (S - .032), k * (S - .016), z, z + .018)
        body_sides(M, k, wins, x0, str(1072 + n))
    T.roof(M, C.XR if cab else x0, END1); T.floor_plate(M, x0, END1); tail_end(M, END1); eaves(M, x0, END1); underfloor(M, kind, kind[0] == "M"); K.ac_unit(M, *AC, HALF, **UNIT)
    if not cab: tail_end(M, END0, -1)
    T.interior(M, XP + .02 if cab else END0 + .02, END1 - .02, DOORS, wins, cab, False)
    if cab: C.front(M, lights); C.under_front(M); C.interior(M, XP); aerials(M)
    for x in pant: pantograph(M, x)
    return M
P1, P2 = 2.70, 15.30            # pantographs, over the bogies
c = lambda *a, **k: (lambda: car(*a, **k))
FORMATION = [("car01_deha_m2uc", c(1, "Mc", lights="head"), False, 0.0, 18.0), ("car02_deha_m1u", c(2, "M", (P1, P2)), False, 0.0, 18.0), ("car03_saha_tu", c(3, "T"), False, 0.0, 18.0), ("car04_deha_m1u2", c(4, "M", (P2,)), False, 0.0, 18.0),
             ("car05_deha_m2s", c(5, "Mc"), False, 0.0, 18.0), ("car06_saha_ts", c(6, "T"), False, 0.0, 18.0), ("car07_deha_m1s", c(7, "M", (P1, P2)), False, 0.0, 18.0), ("car08_deha_m2sc", c(8, "Mc", lights="tail"), True, 0.0, 18.0)]
if __name__ == "__main__": run(FORMATION)
