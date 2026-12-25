"""JR East E233-2000 (Joban Line local trains through to the Chiyoda and Odakyu lines), simplified low poly, 10-car set, car 1 leading -> one .glb
per car plus formation.json.   usage: python e233_2000_lowpoly.py OUTDIR [car names ...]
The narrow body for the subway (2,790 mm, straight sides) and its own front; skirt, pantographs and air conditioners are the E233 family's.
Car 6 also has a spare pantograph, folded down."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [HERE, os.path.join(HERE, "..", "e233"), E231, os.path.join(HERE, "..", "texkit")]
import body
S = 1.385
HALF = [(S, .927), (S, 1.30), (S, 1.55), (S, 3.250), (1.375, 3.330), (1.338, 3.405), (1.272, 3.462), (1.12, 3.520), (.93, 3.568), (.69, 3.606), (.345, 3.641), (0.0, 3.650)]
LIN = 1.31
_ceil = [(LIN, 2.98), (1.15, 3.28), (.80, 3.40), (0.0, 3.45)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, FLAT=S, LIN=LIN, CEIL=_ceil, XSECT=[(-LIN, 1.13), (LIN, 1.13), *_ceil, *((-y, z) for y, z in _ceil[2::-1])], PTOP=3.00, FLOOR=1.13, END0=.25, END1=19.75, WIN_R=.13)
import e231_1000_lowpoly as G
import commuter, parts as K, e233_2000_cab as C
from e233_parts import vent, pantograph, run
from lowpoly_kit import MAT, Mesh, END0, END1, end_wall, bogie, air_tank
MAT.update(commuter.MATS); MAT.update(K.MATS)
MAT.update({"emerald": dict(c=(20, 176, 142), metal=0.0, rough=0.45), "cap": dict(c=(60, 62, 68), metal=0.2, rough=0.5), "white": dict(c=(240, 242, 242), metal=0.05, rough=0.40), "cabwhite": dict(c=(228, 231, 233), metal=0.05, rough=0.40),
            "lowface": dict(c=(196, 200, 205), metal=0.45, rough=0.40), "tailoff": dict(c=(27, 28, 32), metal=0.1, rough=0.25), "headoff": dict(c=(232, 236, 238), metal=0.3, rough=0.2)})
CE1 = 19.70; CREW = 1.087; XP = 1.86
CAB_DOORS = [2.764, 7.552, 12.339, 17.127]; DOORS = [2.818, 7.606, 12.394, 17.182]
AC = {"cab": (8.71, 12.82), "mid": (7.13, 11.24)}
UNIT = dict(width=1.085, lean=.03, profile=[(y, z - 3.650) for y, z in ((1.075, 3.610), (1.045, 3.648), (.990, 3.700), (.920, 3.747), (.800, 3.826), (.660, 3.900), (.500, 3.967), (.330, 4.018), (.160, 4.050), (0., 4.060))])        # taller than on the wide cars
CAB_WINS = {(3.485, 6.831): [(4.203, 6.118, None)], (8.273, 11.618): [(8.990, 10.905, None)], (13.060, 16.406): [(13.778, 15.693, None)], (17.848, CE1): [(18.566, 19.284, None)]}
WINS = {(END0, 2.097): [(.664, 1.382, None)], (3.539, 6.885): [(4.255, 6.170, None)], (8.327, 11.673): [(9.043, 10.957, None)], (13.115, 16.461): [(13.830, 15.745, None)], (17.903, END1): [(18.618, 19.336, None)]}
T = commuter.Train(win=(1.926, 2.862), bands=[(1.448, 1.796, "emerald")], cant=[], door_top=2.945, leaf_win=(1.926, 2.862), leaf_r=.05, jamb=.072, roof_from=3.30, door_bands=True)
# (from, to, height of the bottom, material), metres from the car's front end in the set
UNDER = {"Tc": [(5.03, 5.38, .37, "equip"), (5.79, 5.99, .56, "equip2"), (6.57, 8.93, .30, "equip"), (9.30, 12.49, .19, "equip2"), (12.49, 13.93, .30, "equip"), (14.30, 14.91, .30, "equip")],
         "M": [(.58, 1.06, .45, "equip"), (5.32, 7.04, .30, "equip"), (7.11, 8.28, "tank"), (8.76, 9.59, .17, "equip2"), (9.59, 11.25, .30, "equip"), (11.25, 12.92, .30, "equip2"), (13.26, 14.70, .30, "equip")],
         "Mp": [(.58, 1.06, .45, "equip"), (5.32, 7.06, .28, "equip"), (7.13, 8.28, "tank"), (8.87, 10.50, .28, "equip2"), (10.50, 12.20, .28, "equip"), (12.26, 13.61, .28, "equip2"), (13.66, 14.72, .40, "equip"), (14.94, 15.14, .58, "equip2")],
         "T": [(.58, 1.06, .45, "equip"), (5.32, 7.04, .36, "equip"), (7.91, 8.26, .42, "equip2"), (8.74, 11.26, .73, "equip"), (9.24, 10.15, "tank"), (11.44, 12.35, .73, "equip2"), (12.63, 13.96, .40, "equip"), (14.35, 14.70, .40, "equip2")]}
def underfloor(M, kind, motor):
    for a, b, *q in UNDER[kind]:
        if q[0] == "tank": air_tank(M, a, b)
        else: M.box(q[1], a, b, -1.12, 1.12, q[0], .98)
    for x in (3.1, 16.9): bogie(M, x, motor)
def tail_end(M, x, d=1): end_wall(M, x, d); K.gangway_frame(M, x, d)
STRIP = dict(y0=1.125, y1=1.262)
def cab_car(lights, vent_at=17.83):
    M = Mesh(); D = CAB_DOORS
    for k in (-1, 1):
        T.panel(M, k, C.XW, CREW - .24 - .07, []); T.crew_door(M, k, CREW, .24, (.893, 1.281, 2.036, 2.880), jamb=.07); T.panel(M, k, CREW + .24 + .07, D[0] - .65 - .072, [])
        for d in D: T.door(M, k, d)
        for (a, b), w in sorted(CAB_WINS.items()): T.panel(M, k, a, b, w, end=CE1)
        T.cantrail(M, k, C.XW, CE1); T.display(M, k, 9.68, 10.22, 3.02, 3.165); K.shoulder_strip(M, 1.42, CE1 - .05, k, HALF, **STRIP)
    T.roof(M, C.XW, CE1); T.floor_plate(M, C.XW, CE1); tail_end(M, CE1)
    T.interior(M, XP + .02, CE1 - .02, D, CAB_WINS, True, False)
    C.front(M, lights); C.under_front(M, notch=True, slots=((.459, .486), (.519, .547))); C.interior(M, XP); underfloor(M, "Tc", False); K.ac_unit(M, *AC["cab"], HALF, **UNIT); vent(M, vent_at)
    K.post_aerials(M, HALF, None, (.90, -.53)); K.aerial(M, HALF, 1.07, .39, (.62, .42), .36); K.aerial(M, HALF, 3.88, .37, (.62, .42), .36); rods(M, 1.45, -.015); return M
def rods(M, x, y):
    """two slim rods on one round foot"""
    z = K.roof_curve(HALF)(abs(y) + .1); K._rings(M, "dark", x, y, [(.125, z - .03), (.085, z + .13)], 10)
    for d in (-.028, .028): K._rings(M, "aerial", x, y + d, [(.024, z + .11), (.024, z + .36), (.012, z + .38)], 6)
def mid(kind, pant=(), vent_at=2.13):
    M = Mesh()
    for k in (-1, 1):
        for d in DOORS: T.door(M, k, d)
        for (a, b), w in sorted(WINS.items()): T.panel(M, k, a, b, w)
        T.cantrail(M, k, END0, END1); T.display(M, k, 9.73, 10.27, 3.02, 3.165); K.shoulder_strip(M, END0 + .05, END1 - .05, k, HALF, lead=0, **STRIP)
    T.roof(M, END0, END1); T.floor_plate(M, END0, END1); tail_end(M, END1); tail_end(M, END0, -1)
    T.interior(M, END0 + .02, END1 - .02, DOORS, WINS, False, False); underfloor(M, kind, kind in ("M", "Mp")); K.ac_unit(M, *AC["mid"], HALF, **UNIT)
    if vent_at: vent(M, vent_at)
    for i, x in enumerate(pant): pantograph(M, x, raised=i == 0)
    return M
P1, P0 = 17.21, 2.79; CAB = 19.95          # pantographs; length of a cab car, which leaves 0.5 m between bodies
m = lambda *p: (lambda: mid(*p))
FORMATION = [("car10_kuha_e233_2000", lambda: cab_car("tail"), False, 0.0, CAB), ("car09_moha_e233_2400", m("M", (P1,)), False), ("car08_moha_e232_2400", m("Mp", (), 18.05), False), ("car07_saha_e233_2200", m("T"), False),
             ("car06_moha_e233_2000", m("M", (P1, P0), 11.97), False), ("car05_moha_e232_2000", m("Mp", (), 18.05), False), ("car04_saha_e233_2000", m("T"), False),
             ("car03_moha_e233_2200", m("M", (P1,)), False), ("car02_moha_e232_2200", m("Mp", (), 18.05), False), ("car01_kuha_e232_2000", lambda: cab_car("head"), True, 0.0, CAB)]
if __name__ == "__main__": run(FORMATION)
