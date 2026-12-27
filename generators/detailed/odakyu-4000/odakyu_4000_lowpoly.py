"""Odakyu 4000 series (second generation, 2007), simplified low poly, 10-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python odakyu_4000_lowpoly.py OUTDIR [car names ...]
The straight 2,770 mm body for the subway, with its own front, roof line and doors in bare steel frames. Shared parts come from the texkit, e231-1000 and e233 folders."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [HERE, os.path.join(HERE, "..", "e233"), E231, os.path.join(HERE, "..", "texkit")]
import body
S = 1.385
HALF = [(S, .945), (S, 1.30), (S, 1.55), (S, 3.270), (1.360, 3.312), (1.312, 3.366), (1.258, 3.408), (1.188, 3.446), (1.06, 3.494), (.88, 3.546), (.65, 3.594), (.325, 3.636), (0.0, 3.650)]
LIN = 1.31
_ceil = [(LIN, 2.98), (1.15, 3.24), (.80, 3.36), (0.0, 3.43)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, FLAT=S, LIN=LIN, CEIL=_ceil, XSECT=[(-LIN, 1.13), (LIN, 1.13), *_ceil, *((-y, z) for y, z in _ceil[2::-1])], PTOP=3.00, FLOOR=1.13, END0=.25, END1=19.75, WIN_R=.13)
import e231_1000_lowpoly as G
import commuter, parts as K, odakyu_4000_cab as C
from e233_parts import vent, pantograph, run
from lowpoly_kit import MAT, Mesh, A, END0, END1, end_wall, bogie, air_tank
MAT.update(commuter.MATS); MAT.update(K.MATS)
MAT.update({"iblue": dict(c=(30, 125, 195), metal=0.0, rough=0.40), "cap": dict(c=(30, 125, 195), metal=0.0, rough=0.40), "white": dict(c=(214, 215, 212), metal=0.25, rough=0.40), "lowface": dict(c=(190, 191, 189), metal=0.45, rough=0.40), "skirt": dict(c=(204, 207, 210), metal=0.1, rough=0.5),
            "roof": dict(c=(186, 188, 189), metal=0.2, rough=0.6), "carrier": dict(c=(186, 188, 190), metal=0.3, rough=0.5), "tailoff": dict(c=(74, 22, 24), metal=0.2, rough=0.25), "headoff": dict(c=(214, 218, 220), metal=0.3, rough=0.2), "seat": dict(c=(46, 74, 150), metal=0.0, rough=0.85)})
CE1 = 19.70; CREW = 1.045; XP = 1.70
CAB_DOORS = [2.76, 7.54, 12.36, 17.18]; DOORS = [2.77, 7.59, 12.41, 17.23]
AC = {"cab": (8.71, 12.82), "mid": (7.14, 11.26)}
UNIT = dict(width=1.087, lean=.03, profile=[(y, z - 3.650) for y, z in ((1.080, 3.600), (1.050, 3.667), (.990, 3.713), (.915, 3.757), (.80, 3.812), (.64, 3.876), (.47, 3.932), (.30, 3.975), (.15, 3.999), (0., 4.008))])
CAB_WINS = {(3.482, 6.818): [(4.205, 6.095, None)], (8.262, 11.638): [(9.005, 10.895, None)], (13.082, 16.458): [(13.825, 15.715, None)], (17.902, CE1): [(18.58, 19.28, None)]}
WINS = {(END0, 2.048): [(.655, 1.355, None)], (3.492, 6.868): [(4.235, 6.125, None)], (8.312, 11.688): [(9.055, 10.945, None)], (13.132, 16.508): [(13.875, 15.765, None)], (17.952, END1): [(18.645, 19.345, None)]}
class _Leaf(commuter._Banded):
    """the stripe crosses the door leaves but not the bare frame round them"""
    def quad(s, mat, *p): return s.M.quad(mat, *p)
class Train(commuter.Train):
    def door(s, M, k, d, half=.65, **kw):
        q = dict(z1=s.door_top, leaf_win=s.leaf_win, win_r=s.leaf_r, jamb=s.jamb, half=half); q.update(kw)
        if not q.get("single"): q["wins"] = [(d - .525, d - .148), (d + .148, d + .525)]
        q0 = L.side_strip
        def strip(M_, mat, k_, a, b, z0, z1, **o):
            if mat != "leaf": return q0(M_, mat, k_, a, b, z0, z1, **o)
            for u, v in L.uncut(z0, z1, s.bands): q0(M_, mat, k_, a, b, u, v, **o)
            for u, v, m in s.bands:
                u, v = max(u, z0), min(v, z1)
                if v - u > 1e-6: q0(M_, m, k_, a, b, u, v, **o)
        L.side_strip = strip
        try: L.door(_Leaf(M, k, s), k, d, **q)
        finally: L.side_strip = q0
    def cantrail(s, M, k, x0, x1, gaps=()):
        """the wall above the doors, cut where the doorways and panels below it start, so that each piece of the picture carries its own plates"""
        c = [x0] + sorted(v for v in s.cuts if x0 + .02 < v < x1 - .02) + [x1]
        for a, b in zip(c, c[1:]): super().cantrail(M, k, a, b, gaps)
T = Train(win=(1.935, 2.860), bands=[(1.490, 1.787, "iblue")], cant=[], door_top=2.969, leaf_win=(1.917, 2.855), leaf_r=.04, jamb=.072, roof_from=3.27)
# (from, to, height of the bottom, material), metres from the end of the car nearer car 10
UNDER = {"Tc": [(4.72, 6.32, .375, "equip"), (6.47, 8.34, .375, "equip"), (8.40, 11.61, .375, "equip2"), (11.61, 13.38, .375, "equip"), (13.38, 14.25, .48, "equip2"), (14.25, 14.97, .29, "equip"), (18.76, 19.37, .375, "equip")],
         "M1": [(.60, 1.06, .46, "equip"), (5.33, 7.05, .29, "equip"), (7.14, 8.27, "tank"), (8.77, 9.60, .19, "equip2"), (9.60, 11.80, .31, "equip"), (11.80, 12.94, .31, "equip2"), (13.31, 14.73, .31, "equip"), (19.00, 19.46, .46, "equip")],
         "M2": [(.60, 1.06, .46, "equip"), (5.33, 7.20, .29, "equip"), (7.64, 8.53, "tank"), (8.88, 11.76, .27, "equip"), (11.76, 12.87, .27, "equip2"), (13.22, 15.05, .31, "equip"), (19.00, 19.46, .46, "equip")],
         "T1": [(.60, 1.06, .46, "equip"), (5.90, 7.49, .30, "equip"), (7.57, 8.51, "tank"), (9.38, 10.04, .33, "equip"), (12.09, 13.95, .31, "equip2"), (19.00, 19.46, .46, "equip")],
         "T2": [(.60, 1.06, .46, "equip"), (5.90, 7.49, .30, "equip"), (7.57, 8.51, "tank"), (12.13, 13.46, .37, "equip2"), (19.00, 19.46, .46, "equip")]}
def underfloor(M, kind, motor, bogies=(3.10, 16.90)):
    for a, b, *q in UNDER[kind]:
        if q[0] == "tank": air_tank(M, a, b)
        else: M.box(q[1], a, b, -1.12, 1.12, q[0], .98)
    for x in bogies: bogie(M, x, motor)
def tail_end(M, x, d=1): end_wall(M, x, d); K.gangway_frame(M, x, d)
def eaves(M, x0, x1, ac):
    """gutter along the top of the side wall, and the long low casing on each shoulder of the roof beside the air conditioner"""
    r = K.roof_curve(HALF)
    for s in (-1, 1):
        M.box("gutter", x0, x1, s * (S - .004), s * (S + .016), 3.258, 3.284)
        a, b = ac[0] - .05, ac[1] + .86; y0, y1, z = 1.02, 1.205, 3.532; q = [(y1, r(y1) - .03), (y1, z), (y0, z), (y0, r(y0) - .03)]
        f = lambda x: [A(x, s * y, v) for y, v in q]
        M.quad("roofbox", f(a)[0], f(b)[0], f(b)[1], f(a)[1]); M.quad("roofbox", f(a)[1], f(b)[1], f(b)[2], f(a)[2]); M.fan("roofbox", f(a)); M.fan("roofbox", f(b)[::-1])
MAT.update({"gutter": dict(c=(168, 170, 171), metal=0.3, rough=0.5), "roofbox": dict(c=(178, 180, 181), metal=0.2, rough=0.6)})
def aerials(M):
    r = K.roof_curve(HALF); z = 3.652
    K._rings(M, "aerial", 1.13, 0., [(.120, z - .04), (.105, z + .115), (.095, z + .130)], 12)                    # cranked aerial on a round foot, its arm pointing back
    P = [(1.085, z + .13), (1.180, z + .13), (1.165, 3.900), (1.440, 3.945), (1.440, 3.965), (1.090, 3.985)]; M.extrude_xz("mast", P, -.035, .035)
    zr = r(.63); K._rings(M, "aerial", 1.59, -.53, [(.052, zr - .03), (.052, 3.735)], 10, False); K._rings(M, "aerial", 1.59, -.53, [(.052, 3.735), (.105, 3.742), (.105, 3.795), (.085, 3.800), (.085, 3.835), (.055, 3.842), (.050, 3.872)], 12)
    for x in (3.20, 5.97):                                                                                        # two grey posts, each on a flat plate
        zr = r(.42); K._rings(M, "dark", x, .32, [(.19, zr - .03), (.19, zr + .045)], 12); K._rings(M, "post", x, .32, [(.080, zr + .04), (.066, 3.915), (.045, 3.938)], 12)
MAT.update({"mast": dict(c=(150, 146, 136), metal=0.4, rough=0.45), "rail": dict(c=(176, 179, 183), metal=0.4, rough=0.4), "post": dict(c=(112, 120, 128), metal=0.1, rough=0.5)})
def cab_car(lights):
    M = Mesh(); D = CAB_DOORS
    for k in (-1, 1):
        T.crew_door(M, k, CREW, .27, (.880, 1.215, 2.044, 2.820), jamb=.085, rails=False); T.panel(M, k, CREW + .27 + .085, D[0] - .722, [])
        for x in (CREW - .31, CREW + .31):                                                                        # hand rails beside the crew door
            M.box("rail", x - .009, x + .009, k * (S - .002), k * (S + .018), 1.28, 2.43)
        for d in D: T.door(M, k, d)
        for (a, b), w in sorted(CAB_WINS.items()): T.panel(M, k, a, b, w, end=CE1)
        T.cuts = [CREW + .355] + [d + e for d in D for e in (-.722, .722)]; T.cantrail(M, k, C.XW, CE1); T.display(M, k, 9.66, 10.24, 3.005, 3.178)
    T.roof(M, C.XR, CE1); T.floor_plate(M, C.XW, CE1); tail_end(M, CE1); eaves(M, C.XW, CE1, AC["cab"])
    T.interior(M, XP + .02, CE1 - .02, D, CAB_WINS, True, False)
    C.front(M, lights); C.under_front(M); C.interior(M, XP); underfloor(M, "Tc", False, (3.05, 16.85)); K.ac_unit(M, *AC["cab"], HALF, **UNIT); vent(M, 17.83, h=.26); aerials(M); return M
def mid(kind, pant=()):
    M = Mesh()
    for k in (-1, 1):
        for d in DOORS: T.door(M, k, d)
        for (a, b), w in sorted(WINS.items()): T.panel(M, k, a, b, w)
        T.cuts = [d + e for d in DOORS for e in (-.722, .722)]; T.cantrail(M, k, END0, END1); T.display(M, k, 9.73, 10.31, 3.005, 3.178)
    T.roof(M, END0, END1); T.floor_plate(M, END0, END1); tail_end(M, END1); tail_end(M, END0, -1); eaves(M, END0, END1, AC["mid"])
    T.interior(M, END0 + .02, END1 - .02, DOORS, WINS, False, False); underfloor(M, kind, kind[0] == "M"); K.ac_unit(M, *AC["mid"], HALF, **UNIT); vent(M, 2.19, h=.26)
    for x in pant: pantograph(M, x)
    return M
CAB = 19.95; P1 = 17.18          # length of a cab car, which leaves 0.5 m between bodies; the pantograph stands at the end away from car 10
m = lambda *p: (lambda: mid(*p))
FORMATION = [("car10_kuha_4050", lambda: cab_car("tail"), False, 0.0, CAB), ("car09_deha_4000", m("M1", (P1,)), False), ("car08_deha_4100", m("M2"), False), ("car07_deha_4200", m("M1", (P1,)), False), ("car06_deha_4300", m("M2"), False),
             ("car05_saha_4350", m("T1"), False), ("car04_saha_4450", m("T2"), False), ("car03_deha_4400", m("M1", (P1,)), False), ("car02_deha_4500", m("M2"), False), ("car01_kuha_4550", lambda: cab_car("head"), True, 0.0, CAB)]
if __name__ == "__main__": run(FORMATION)
