"""JR East E131, the wide sets (-0, -200, -500, -600, -800): body, doors and cars that they share. The cab is in e131_cab.py, that of the -800 in e131_800_cab.py. e131_0_lowpoly.py and the like hold
each set's livery, dots and formation. Shared parts come from the texkit, e231-1000 and e233 folders."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [HERE, os.path.join(HERE, "..", "e233"), E231, os.path.join(HERE, "..", "texkit")]
import body
LOW = [(1.347, .909), (1.389, 1.08), (1.410, 1.178), (1.434, 1.30), (1.461, 1.433), (1.471, 1.495), (1.475, 1.55)]          # the side curves in towards the foot
HALF = LOW + [(1.475, 3.20), (1.462, 3.275), (1.437, 3.335), (1.395, 3.387), (1.325, 3.427), (1.20, 3.470), (1.0, 3.517), (.70, 3.564), (.35, 3.591), (0.0, 3.600)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, PTOP=2.985, FLOOR=1.13, END0=.25, END1=19.75, WIN_R=.12); L.HZ, L.HY = np.array([z for _, z in HALF[:8]]), np.array([y for y, _ in HALF[:8]])
import e231_1000_lowpoly as G
import commuter, parts as K, e131_cab as C
from e233_parts import pantograph, run
from lowpoly_kit import MAT, Mesh, A, FLAT, END0, END1, end_wall, bogie, air_tank
MAT.update(commuter.MATS); MAT.update(K.MATS)
MAT.update({"white": dict(c=(240, 242, 242), metal=0.05, rough=0.40), "frame": dict(c=(204, 206, 207), metal=0.4, rough=0.38), "skirt": dict(c=(34, 36, 41), metal=0.1, rough=0.38), "pod": dict(c=(206, 208, 210), metal=0.1, rough=0.45),
            "tailoff": dict(c=(44, 46, 50), metal=0.2, rough=0.25), "headoff": dict(c=(214, 220, 224), metal=0.3, rough=0.2), "rbox": dict(c=(168, 171, 176), metal=0.1, rough=0.55), "roof": dict(c=(122, 125, 131), metal=0.1, rough=0.65)})
CE1 = 19.50; CREW, CH, CJ = 1.724, .313, .067; XP = 2.15; J = .067; P_ = .65 + J
CAB_DOORS = [3.727, 7.32, 12.26, 17.20]; DOORS = [2.59, 7.53, 12.47, 17.41]
AC = {"cab": (8.50, 12.62), "mid": (7.13, 11.25)}
AC_END = [(1.10, .003), (1.045, .071), (.93, .133), (.84, .188), (.68, .262), (.52, .315), (.27, .368), (0., .385)]          # height above the middle of the roof, top 3.985 m
def ac(M, x0, x1): K.ac_unit(M, x0, x1, HALF, width=1.10, lean=.03, profile=AC_END)
def resistors(M, box):
    """brake resistors: arched like the air conditioner, with louvres along both sides and ribs across the lid"""
    for a, b in box:
        K.ac_unit(M, a, b, HALF, width=1.08, lean=.0, mat="rbox", profile=[(1.08, .02), (1.06, .205), (.90, .245), (.68, .290), (.45, .322), (.22, .340), (0., .346)]); n = max(2, round((b - a) / .62)); r = K.roof_curve(HALF)(0)
        for x, e in zip(np.linspace(a, b, n + 1), np.linspace(a, b, n + 1)[1:]):
            for z in (.065, .105, .145): M.box("dark", x + .05, e - .05, -1.085, 1.085, r + z, r + z + .022)
        for x in np.linspace(a, b, n + 1)[1:-1]: M.box("rbox", x - .012, x + .012, -.60, .60, r + .28, r + .362)
def folded(M, x):
    """the front pantograph, lowered: it lies flat just above the roof, on short white insulators"""
    r = K.roof_curve(HALF); y = .56
    for dx in (-.72, .72):
        for k in (-1, 1): K._rings(M, "headoff", x + dx, k * y, [(.060, r(y) - .02), (.060, 3.655), (.042, 3.665), (.042, 3.685), (.060, 3.695), (.060, 3.72)], 8)
        M.box("panto", x + dx - .04, x + dx + .04, -.62, .62, 3.715, 3.765)
    for k in (-1, 1): M.box("panto", x - .82, x + .82, k * .50, k * .62, 3.715, 3.765)
    M.bar("panto", (x + .55, 0., 3.775), (x - .85, 0., 3.790), .05, .30); M.bar("panto", (x - .85, 0., 3.800), (x + .66, 0., 3.830), .045, .05)
    for a in (.50, .78):
        M.box("dark", x + a - .035, x + a + .035, -.55, .55, 3.835, 3.880)
        for k in (-1, 1): M.bar("dark", (x + a, k * .54, 3.855), (x + a, k * .80, 3.790), .035, .035); M.bar("dark", (x + a, k * .79, 3.795), (x + a, k * .90, 3.700), .035, .035)
def between(doors, a, b, wins): e = [a] + [d + s * P_ for d in doors for s in (-1, 1)] + [b]; return {(u, v): w for u, v, w in zip(e[::2], e[1::2], wins)}
CAB_WINS = between(CAB_DOORS, CREW + CH + CJ, CE1, [[], [(5.142, 5.895, None)], [(8.72, 10.77, None)], [(13.69, 15.69, None)], [(18.64, 19.36, None)]])
WINS = between(DOORS, END0, END1, [[(.42, 1.15, None)], [(4.035, 6.085, None)], [(8.975, 11.025, None)], [(13.915, 15.965, None)], [(18.85, 19.58, None)]])
# (from, to, height of the bottom, material) behind the cab of the KuHa E130 ("Tc") and the KuMoHa E131 ("Mc"), and from the car 1 end of the middle cars
UNDER = {"Tc": [(4.63, 5.17, .20, "equip2"), (5.26, 5.46, .57, "equip2"), (5.52, 7.20, .175, "equip"), (7.33, 8.80, .22, "equip2"), (9.11, 9.67, .26, "equip"), (9.67, 10.10, .24, "equip2"), (10.22, 11.41, .28, "equip"), (11.63, 13.13, "tank"), (13.43, 14.22, .24, "equip"), (14.22, 14.54, .35, "equip2")],
         "Mc": [(4.65, 5.35, .28, "equip"), (5.35, 5.54, .59, "equip2"), (5.72, 7.17, .22, "equip"), (7.17, 7.70, .33, "equip2"), (7.70, 8.54, .20, "equip2"), (8.54, 9.17, .33, "equip"), (9.17, 10.35, .28, "equip"), (10.46, 11.09, .28, "equip2"), (11.89, 12.74, .28, "equip2"), (12.87, 14.37, .26, "equip"), (14.59, 15.02, .26, "equip2")],
         "M": [(5.11, 5.36, .45, "equip2"), (5.36, 7.55, .30, "equip"), (7.66, 9.02, "tank"), (9.02, 9.90, .26, "equip2"), (9.90, 11.70, .33, "equip"), (11.80, 12.34, .30, "equip2"), (14.87, 15.28, .30, "equip2")],
         "T": [(4.95, 5.55, .30, "equip2"), (5.95, 7.35, .26, "equip"), (8.65, 9.95, "tank"), (11.45, 12.55, .28, "equip2")]}

class E131:
    """dots: [(distance from the middle, height, 1 or 2)]; frame: material round the front; skirt: e131_cab.Skirt; coupler: the electric coupler hangs under the coupler"""
    def __init__(s, dots, thin, thick, dot1, dot2, seat, frame="white", skirt=None, r=.039, post="tall", shape=C, leaf_r=.05):
        MAT.update({"e131_thin": dict(c=thin, metal=0.0, rough=0.45), "e131_thick": dict(c=thick, metal=0.0, rough=0.45), "e131_dot1": dict(c=dot1, metal=0.0, rough=0.4), "e131_dot2": dict(c=dot2, metal=0.0, rough=0.4), "seat": dict(c=seat, metal=0.0, rough=0.85)})
        s.shape = shape; s.post = post; s.dots = [(y, z, f"e131_dot{n}") for y, z, n in dots]; s.frame, s.skirt, s.r = frame, skirt or C.Skirt(), r
        s.T = commuter.Train(win=(1.865, 2.868), bands=[(1.398, 1.642, "e131_thick"), (1.642, 1.764, "e131_thin")], cant=[(3.005, 3.088, "e131_thin"), (3.088, 3.172, "e131_thick")], door_top=2.96, leaf_win=(1.90, 2.82), leaf_r=leaf_r, jamb=J, roof_from=3.33)
    def pod(s, M, k, x, z=3.03, d=1):
        """camera on the edge of the roof"""
        q = lambda a, r: [A(x + d * a, k * (FLAT + .030) + r * np.cos(t), z + .02 - .16 * a + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)]; R = [q(-.085, .030), q(-.065, .046), q(.070, .046), q(.085, .034)]
        for a, b in zip(R, R[1:]): M.ring_wall("pod", a, b)
        M.fan("pod", R[0]); M.fan("black", R[-1])
    def sides(s, M, k, x0, x1, doors, wins, plates, disp):
        T = s.T
        for d in doors: T.door(M, k, d)
        for (a, b), w in sorted(wins.items()): T.panel(M, k, a, b, w, end=x1)
        T.cantrail(M, k, x0, x1, [(p - .15, p + .15) for p in plates]); T.display(M, k, disp - .275, disp + .275, 3.020, 3.160, frame=.02); T.lamp(M, k, disp - .69, 3.045, r=.018)
    def strip(s, M, x):
        """gutter on the roof beside the rear half of the air conditioner and a little beyond"""
        for k in (-1, 1): K.shoulder_strip(M, *x, k, HALF, y0=1.155, y1=1.235, h=.028, lead=.05)
    def cab(s, lights, under="Tc", toilet=0, pant=(), box=(), mast=False, conduit=False, atacs=False):
        """pant: [(x, raised)]; box: [(x0, x1)] brake resistors in their own housing on the roof; mast: a slim aerial in front of the air conditioner; conduit: cable along the roof from the front pantograph; atacs: a second aerial at the inner end"""
        M = Mesh(); T = s.T; W = CAB_WINS
        for k in (-1, 1):
            T.panel(M, k, C.XW, CREW - CH - CJ, [(.43, 1.21, None, 2.08, 2.70)]); T.crew_door(M, k, CREW, CH, (1.525, 1.925, 2.03, 2.83), jamb=CJ, rails=False)
            for e in (-1, 1): M.box("rail", CREW + e * .284 - .009, CREW + e * .284 + .009, k * (FLAT - .034), k * (FLAT - .016), 1.33, 2.39)             # hand rails in the recess
            s.sides(M, k, C.XW, CE1, CAB_DOORS, {q: [] if k == toilet and q[1] == CE1 else w for q, w in W.items()}, (5.51, 14.66), 9.745)      # no window in the toilet
            s.pod(M, k, 1.89); s.pod(M, k, 19.24, d=-1)
        T.roof(M, C.XW, CE1); T.floor_plate(M, C.XW, CE1); s.tail_end(M, CE1); s.strip(M, (10.65, 13.65))
        T.interior(M, XP + .02, CE1 - .02, CAB_DOORS, W, True, False, toilet)
        s.shape.front(M, lights, s.dots, s.frame, s.r); C.under_front(M, s.skirt); C.interior(M, XP); s.underfloor(M, under, under == "Mc", (2.89, 16.60)); ac(M, *AC["cab"]); s.cab_roof(M)
        if mast: K._rings(M, 'aerial', 7.74, 0., [(.050, 3.57), (.050, 3.72), (.024, 3.73), (.020, 3.94)], 8)
        if conduit: s.conduit(M)
        if atacs: K.aerial(M, HALF, 16.90, 0., (.34, .22), .30)
        if toilet: M.box('equip', 18.33, 19.25, -.95, .95, .29, .98)
        for x, up in pant: pantograph(M, x) if up else folded(M, x)
        for i, t in enumerate(M.t.get("panto", [])): M.t["panto"][i] = [A(min(p[0], CE1 - .08), p[1], p[2]) for p in t]           # the cable ends at the car's own end wall
        resistors(M, box)
        return M
    def cab_roof(s, M):
        """aerial and horn over the cab, a second aerial further back, and by the set a tall dark post with a collar, a low one with a round head, or none; dark: the aerial itself is a thick dark post"""
        if s.post == "dark": r = float(K.roof_curve(HALF)(.405)); K._rings(M, "equip2", 1.14, .405, [(.064, r - .02), (.062, r + .25), (.050, r + .275), (.050, r + .315), (.004, r + .320)], 12)
        else: K.aerial(M, HALF, 1.09, .39, (.34, .22), .36)
        if s.post == "tall": K.post_aerials(M, HALF, None, (.70, -.60))
        if s.post == "low": r = float(K.roof_curve(HALF)(.60)); K._rings(M, "equip2", .95, -.60, [(.045, r - .02), (.040, r + .075), (.080, r + .095), (.085, r + .140), (.050, r + .185), (.004, r + .195)], 10)
        K.aerial(M, HALF, 6.10, 0., (.34, .22), .36)
        z = K.roof_curve(HALF)(.0); M.box("dark", .58, .80, -.05, .05, z - .03, z + .06); M.prism("equip2", "x", 0., z + .115, .062, .46, .90, n=12)
    def conduit(s, M):
        """black pipe along the edge of the roof, from the pantograph over the cab to the one at the other end"""
        r = K.roof_curve(HALF); y = 1.02; z = r(y) + .035; M.prism("dark", "x", y, z, .030, 3.90, 16.10, n=6)
        for a, b in (((3.92, y, z), (3.62, .62, r(.62) + .20)), ((16.08, y, z), (16.30, .62, r(.62) + .20))): M.bar("dark", a, b, .05, .05)
        for x in np.arange(4.6, 16, 1.6): M.box("dark", x - .03, x + .03, y - .05, y + .05, r(y + .05) - .02, z + .01)
    def tail_end(s, M, x, d=1): end_wall(M, x, d); K.gangway_frame(M, x, d)
    def mid(s, under, motor=False, pant=(), box=(), toilet=0):
        M = Mesh(); T = s.T
        for k in (-1, 1): s.sides(M, k, END0, END1, DOORS, WINS, (5.08, 14.97), 10.03); s.pod(M, k, .55); s.pod(M, k, 19.45, d=-1)
        T.roof(M, END0, END1); T.floor_plate(M, END0, END1); s.tail_end(M, END1); s.tail_end(M, END0, -1); s.strip(M, (6.10, 9.10))
        T.interior(M, END0 + .02, END1 - .02, DOORS, WINS, False, False, toilet); s.underfloor(M, under, motor); ac(M, *AC["mid"])
        for x, up in pant: pantograph(M, x) if up else folded(M, x)
        resistors(M, box)
        return M
    def underfloor(s, M, kind, motor, bogies=(3.1, 16.9)):
        for a, b, *q in UNDER[kind]:
            if q[0] == "tank": air_tank(M, a, b, zc=.54, r=.24)
            else: M.box(q[1], a, b, -1.16, 1.16, q[0], .98)
        for x in bogies: bogie(M, x, motor)
# dots of the -0 and -600: colour 1 along the top row and down the edge towards the door, colour 2 inside
DIAGONAL = [(1.277, 1.682, 1), (1.129, 1.665, 1), (.980, 1.665, 1), (.830, 1.665, 1), (1.214, 1.582, 2), (1.053, 1.573, 2), (.904, 1.573, 2), (.755, 1.573, 1), (1.299, 1.500, 2), (1.139, 1.481, 2), (.978, 1.481, 2), (.829, 1.481, 2), (.680, 1.481, 1), (1.237, 1.400, 2), (1.058, 1.389, 2), (.902, 1.389, 2), (.753, 1.389, 2), (.604, 1.389, 1)]
# dots of the -500 and -200, 1 white, 2 the line's colour
SAGAMI = [(.800, 1.669, 2), (.928, 1.669, 1), (1.055, 1.669, 1), (.734, 1.582, 2), (.860, 1.582, 2), (.988, 1.582, 2), (1.115, 1.582, 1), (.678, 1.503, 2), (.804, 1.503, 2), (.933, 1.503, 2), (.606, 1.427, 2), (.733, 1.427, 2), (.860, 1.427, 2), (1.115, 1.427, 2), (1.243, 1.427, 2)] + [(.662 + .1275 * i, 1.349, 2) for i in range(5)]
NAGANO = [(.805, 1.674, 1), (.737, 1.586, 1), (.862, 1.586, 1), (1.172, 1.511, 1), (.678, 1.511, 2), (.804, 1.511, 2), (.922, 1.511, 2)] + [(.609 + .1272 * i, 1.433, 2) for i in range(6)] + [(.538 + .1274 * i, 1.357, 2) for i in range(6)]
CAB = 19.75                                         # length of a cab car in the formation
