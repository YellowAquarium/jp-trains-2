"""JR East E531 (Joban Line and Ueno-Tokyo Line), simplified low poly, 15-car set (10-car base set and 5-car add-on set) -> one .glb
per car plus formation.json.   usage: python e531_lowpoly.py OUTDIR [car names ...]

Own body section (upright side to 3.30 m, roof 3.62 m), cab (e531_cab.py), doors, windows and bands, read off the side view of KuHa
E531-5; shared parts from the texture kit (soft_cab.py, commuter.py, parts.py, skirts.py, double_deck.py) and the E231-1000's folder."""
import sys, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [E231, os.path.join(HERE, "..", "texkit")]
import body
HALF = [(1.37, .93), (1.42, 1.30), (1.475, 1.55), (1.475, 3.30), (1.468, 3.345), (1.445, 3.392), (1.405, 3.440), (1.32, 3.492), (1.17, 3.532), (1.00, 3.562), (.78, 3.588), (.55, 3.605), (.28, 3.616), (0.0, 3.62)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, FLOOR=1.13, END0=0.25, END1=19.75, WIN_R=0.13)
import e231_1000_lowpoly as G
import commuter, parts as K, e531_cab as C
from lowpoly_kit import MAT, Mesh, A, rect, rrect, FLAT, DI, END0, END1, YB, ZB, end_wall, panto, bogie, air_tank, write_glb
MAT.update(commuter.MATS)
MAT.update({"insul": dict(c=(238, 235, 226), metal=0.0, rough=0.45), "hv": dict(c=(206, 209, 213), metal=0.1, rough=0.5), "blue": dict(c=(4, 88, 168), metal=0.0, rough=0.45), "cabwhite": dict(c=(236, 238, 238), metal=0.05, rough=0.40), "lowface": dict(c=(196, 200, 205), metal=0.45, rough=0.40),
            "tailoff": dict(c=(96, 18, 20), metal=0.3, rough=0.3), "headoff": dict(c=(232, 236, 238), metal=0.3, rough=0.2), "gseat": dict(c=(66, 76, 112), metal=0.0, rough=0.85),
            # light grey running gear, as on the Kato model of set K403
            "bogie": dict(c=(146, 148, 152), metal=0.25, rough=0.6), "equip": dict(c=(112, 114, 118), metal=0.25, rough=0.6), "equip2": dict(c=(132, 134, 138), metal=0.25, rough=0.55)})
UB = (3.137, 3.297)
T = commuter.Train(win=(1.96, 2.95), bands=[(*C.BLUE, "blue")], cant=[(*UB, "blue")], door_top=3.06, leaf_win=(1.965, 2.95), leaf_r=.10, jamb=.05, roof_from=3.392)
CE1 = 19.57                      # end of a cab car's body
CREW = 1.745; XP = 2.10
AC = {"cab": (8.55, 12.65), "mid": (8.72, 12.85)}
P = 16.1
def roof_gear(M):
    """pantograph (its knee towards car 1) and the high voltage gear behind it: arrester, circuit breaker and insulators, read off the side view of the KATO MoHa E531-2003"""
    T_ = Mesh(); panto(T_, P, head_dx=-.42); T_.mapped(lambda p: A(2 * P - p[0], -p[1], p[2]))
    for m, t in T_.t.items(): M.t[m] += t
    r = K.roof_curve(HALF); z = r(0); post = lambda x, y, h, w=.075, m="insul": M.prism(m, "z", x, y, w, r(abs(y) + w) - .03, z + h, n=8)
    M.box("hv", 13.97, 14.42, -.30, .30, r(.30) - .03, z + .43); M.prism("insul", "x", 0, z + .36, .06, 14.42, 14.72, n=8); M.prism("panto", "x", 0, z + .36, .025, 14.72, 15.38, n=6)
    post(17.22, .32, .50, .13); post(17.22, -.32, .50, .13)
    M.box("hv", 17.45, 18.25, -.42, .42, r(.42) - .03, z + .13); M.prism("insul", "x", 0, z + .30, .11, 17.42, 18.32, n=8)
    for x in (17.52, 18.22): M.box("hv", x - .05, x + .05, -.12, .12, z + .12, z + .32)
    for x, y in ((18.55, .30), (18.55, -.30), (18.98, .30), (18.98, -.30), (19.58, 0)): post(x, y, .46)
    M.prism("equip", "z", 19.28, .28, .12, r(.40) - .03, z + .36, n=10); M.prism("panto", "x", 0, z + .30, .022, 18.32, 19.58, n=6)
    M.box("panto", 18.50, 19.03, -.33, .33, z + .46, z + .50)

def tail_end(M, x):
    end_wall(M, x, 1); K.gangway_frame(M, x, 1)
def cab_car(lights, semi, toilet):
    """toilet cars have the last door nearer the middle (KuHa E531-5); the others follow the side drawing"""
    M = Mesh(); D = [3.71, 7.33, 12.26, 16.82 if toilet else 17.18]; e = D[3]
    W = {(2.115, 3.01): [], (4.41, 6.63): [(5.15, 5.90, None)], (8.03, 11.56): [(8.77, 10.82, None)], (12.96, e - .70): [(13.73, 15.35, None) if toilet else (13.70, 15.74, None)], (e + .70, CE1): [] if toilet else [(18.55, 19.30, None)]}
    for k in (-1, 1):
        T.panel(M, k, C.XW, CREW - .255 - .115, [(.545, 1.235, None, 2.50, 3.075)]); T.crew_door(M, k, CREW, .255, (1.57, 1.92, 2.14, 2.90), jamb=.115)
        for d in D: T.door(M, k, d)
        for (a, b), w in sorted(W.items()): T.panel(M, k, a, b, w, end=CE1)
        T.cantrail(M, k, C.XW, CE1, [(5.375, 5.645), (9.42, 10.17), (14.385, 14.665)]); T.display(M, k, 9.45, 10.14, 3.150, 3.285); T.lamp(M, k, 10.49, 3.205); K.shoulder_strip(M, .56, CE1 - .05, k, HALF, y0=1.225, y1=1.365)
    T.roof(M, C.XW, CE1); T.floor_plate(M, C.XW, CE1); tail_end(M, CE1)
    T.interior(M, XP + .02, CE1 - .02, D, {k: v for k, v in W.items() if k[0] > 2.2}, True, semi, -1 if toilet else 0)
    C.front(M, lights); C.under_front(M); C.interior(M, XP)
    underfloor(M, "Tc", (2.84, 16.69)); K.ac_unit(M, *AC["cab"], HALF, width=1.20, height=.36); K.mushroom(M, 17.73, HALF)
    K.post_aerials(M, HALF, (1.125, -.58), (.86, .75)); K.post_aerials(M, HALF, (4.13, -.58))
    return M

# boxes under the floor: cab cars from the side view of KuHa E531-5, motor cars from side views of the KATO MoHa E531-2003 and MoHa E530-2003, trailers as before
UNDER = {"Tc": [(5.80, 6.52, .52, "equip2"), (8.00, 8.88, "tank"), (9.05, 10.05, .42, "equip2"), (10.20, 13.20, .37, "equip"), (13.60, 14.27, .37, "equip2"), (18.45, 19.40, .36, "equip2")],
         "M": [(.55, 1.40, .72, "equip2"), (5.64, 6.59, .32, "equip"), (6.78, 8.59, .34, "equip2"), (8.62, 9.83, .30, "equip"), (10.25, 11.10, "tank"), (11.84, 12.60, .34, "equip2"), (12.76, 14.10, .35, "equip"), (14.35, 15.00, .44, "equip2"), (18.54, 19.16, .35, "equip2")],
         "Mp": [(5.57, 7.38, .32, "equip"), (7.42, 8.46, .32, "equip2"), (9.22, 10.04, .32, "equip"), (10.56, 11.75, "tank"), (12.40, 13.10, .34, "equip"), (13.40, 14.26, .34, "equip2")],
         "T": [(6.0, 7.4, "tank"), (9.2, 11.8, .42, "equip2"), (12.2, 13.4, .46, "equip")]}
def underfloor(M, ctype, bogies=(3.1, 16.9)):
    for a, b, *q in UNDER[ctype]:
        if q[0] == "tank": air_tank(M, a, b)
        else: M.box(q[1], a, b, -1.16, 1.16, q[0], .98)
    for x in bogies: bogie(M, x, ctype in ("M", "Mp"))

DOORS = [2.62, 7.54, 12.46, 17.38]
WINS = {(END0, 1.92): [(.57, 1.30, None)], (3.32, 6.84): [(4.05, 6.11, None)], (8.24, 11.76): [(8.97, 11.03, None)], (13.16, 16.68): [(13.89, 15.95, None)], (18.08, END1): [(18.70, 19.43, None)]}
def mid(ctype, pant=False, semi=False):
    M = Mesh()
    for k in (-1, 1):
        for d in DOORS: T.door(M, k, d)
        for (a, b), w in sorted(WINS.items()): T.panel(M, k, a, b, w)
        T.cantrail(M, k, END0, END1, [(4.94, 5.22), (9.62, 10.38), (14.78, 15.06)]); T.display(M, k, 9.65, 10.35, 3.150, 3.285); T.lamp(M, k, 10.70, 3.205); K.shoulder_strip(M, END0 + .05, END1 - .05, k, HALF, y0=1.225, y1=1.365, lead=0)
    T.roof(M, END0, END1); T.floor_plate(M, END0, END1); tail_end(M, END1); end_wall(M, END0, -1); K.gangway_frame(M, END0, -1)
    T.interior(M, END0 + .02, END1 - .02, DOORS, WINS, False, semi)
    underfloor(M, ctype); K.ac_unit(M, *AC["mid"], HALF, width=1.20, height=.36)
    K.mushroom(M, 2.27 if pant else 17.65, HALF)        # KATO's formation chart: towards car 1 on the pantograph cars, away from it on the others
    if pant: roof_gear(M)
    return M

# double-deck Green cars: the shared body with the Joban blue
G.BANDS = G.STRIPES = [(*C.BLUE, "blue")]; G.TOP = [(*UB, "blue")]; G.MIDSTRIPES = [(1.95, 2.545, "blue")]; G.GREEN_DISPLAY = (3.150, 3.285)
def green(*a):
    """car 1 leads here, while the E231-1000's Green cars are built with car 15 leading, so they are turned round"""
    M = G.build_green(*a); M.mapped(lambda p: A(20 - p[0], -p[1], p[2])); return M
def tidy(M):
    for t in [M.t] + [p["t"] for p in M.parts.values()]:
        for m in t: t[m] = [q for q in t[m] if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-8]
    return M

MID, CAB = 20.0, 19.82
# front to rear, car 1 leading; (name, builder, turned round, length, gap in front)
FORMATION = [
    ("car01_kuha_e530_0", lambda: cab_car("head", True, True), False, CAB, 0.0), ("car02_moha_e530_0", lambda: mid("Mp", False, True), False, MID, 0.0), ("car03_moha_e531_1000", lambda: mid("M", True), False, MID, 0.0),
    ("car04_saro_e530_0", lambda: green(G.END_3, G.FAR_2S, False, [(18.55, 19.25, .23, "equip2")], .47), False, MID, 0.0),
    ("car05_saro_e531_0", lambda: green(G.END_2, G.FAR_3, True, [(.45, 1.35, .17, "equip"), (18.55, 19.25, .23, "equip2")], 19.53), False, MID, 0.0),
    ("car06_saha_e530_2000", lambda: mid("T"), False, MID, 0.0), ("car07_moha_e530_2000", lambda: mid("Mp"), False, MID, 0.0), ("car08_moha_e531_2000", lambda: mid("M", True), False, MID, 0.0), ("car09_saha_e531_0", lambda: mid("T", False, True), False, MID, 0.0),
    ("car10_kuha_e531_0", lambda: cab_car("off", True, True), True, CAB, 0.0), ("car11_kuha_e530_2000", lambda: cab_car("off", False, True), False, CAB, 0.4), ("car12_moha_e530_1000", lambda: mid("Mp"), False, MID, 0.0), ("car13_moha_e531_0", lambda: mid("M", True, True), False, MID, 0.0),
    ("car14_saha_e531_0", lambda: mid("T", False, True), False, MID, 0.0), ("car15_kuha_e531_1000", lambda: cab_car("tail", True, False), True, CAB, 0.0)]
if __name__ == "__main__":
    OUT, only, man = sys.argv[1], set(sys.argv[2:]), []; os.makedirs(OUT, exist_ok=True)
    for name, fn, flip, length, gap in FORMATION:
        man.append(dict(file=name, flip=flip, gap=gap, length=length))
        if only and name not in only: continue
        print(name, write_glb(tidy(fn()), f"{OUT}/{name}.glb", name), "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
