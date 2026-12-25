"""JR East E233 family, simplified low poly: body, doors and cars that every sub-class shares (the cab is in e233_cab.py). The sub-classes' own folders
hold their liveries, formations and pictures. Shared parts from the texture kit (soft_cab.py, commuter.py, parts.py, skirts.py, double_deck.py) and the E231-1000's folder."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); E231 = os.path.join(HERE, "..", "e231-1000"); sys.path[:0] = [HERE, E231, os.path.join(HERE, "..", "texkit")]
import body, shapely
from shapely.geometry import Polygon
LOW = [(1.355, .94), (1.389, 1.08), (1.410, 1.178), (1.434, 1.30), (1.461, 1.433), (1.4710, 1.495), (1.475, 1.55)]          # the side curves in towards the foot
HALF = LOW + [(1.475, 3.25), (1.451, 3.34), (1.402, 3.413), (1.32, 3.466), (1.20, 3.504), (1.0, 3.556), (.70, 3.607), (.35, 3.641), (0.0, 3.653)]
L = body.load(os.path.join(E231, "lowpoly_kit.py"), HALF=HALF, PTOP=3.03, FLOOR=1.13, END0=0.25, END1=19.75, WIN_R=0.13); L.HZ, L.HY = np.array([z for _, z in HALF[:8]]), np.array([y for y, _ in HALF[:8]])
import e231_1000_lowpoly as G
import commuter, parts as K, e233_cab as C
from e233_parts import vent, pantograph, ac, tidy, run, MID, CAB
from lowpoly_kit import MAT, Mesh, A, rect, rrect, FLAT, DI, END0, END1, YB, ZB, end_wall, bogie, air_tank
MAT.update(commuter.MATS)
MAT.update({"cap": dict(c=(60, 62, 68), metal=0.2, rough=0.5), "white": dict(c=(240, 242, 242), metal=0.05, rough=0.40), "cabwhite": dict(c=(240, 242, 242), metal=0.05, rough=0.40), "lowface": dict(c=(196, 200, 205), metal=0.45, rough=0.40),
            "tailoff": dict(c=(27, 28, 32), metal=0.1, rough=0.25), "headoff": dict(c=(232, 236, 238), metal=0.3, rough=0.2)})
CE1 = 19.50; CREW = 1.76; XP = 2.15
CAB_DOORS = [3.74, 7.28, 12.22, 17.16]; DOORS = [2.59, 7.53, 12.47, 17.41]
AC = {"cab": (8.47, 12.59), "mid": (7.13, 11.25)}

class E233:
    """stripes: [(z0, z1, material)] under the windows; top: the same along the roof edge; front: stripes on the face; under: {car type: boxes under the floor}; vents: a ventilator on every roof;
    displays: outlines of the front displays where they differ (number, dest), and of the tail lamps (tail, metres from the middle);
    pillar: colour of the white corner posts beside the stripes; post: (x, y) of the slim post on the cab roof"""
    def __init__(s, stripes, top, front, under, aerials=((1.08, -.42, 1), (4.10, .42, 0)), vents=False, displays=None, pillar="white", post=(.68, .42)):
        s.displays, s.pillar, s.post = displays or {}, pillar, post; s.front, s.under = front, under; s.T = commuter.Train(win=(1.945, 2.90), bands=stripes, cant=top, door_top=2.99, leaf_win=(1.965, 2.90), leaf_r=.08, jamb=.05, roof_from=3.34, door_bands=True); s.aerials, s.vents = aerials, vents; s.stripes, s.top = stripes, top
    def cab(s, lights, under="Tc", semi=False, toilet=0, more=(), box=False):
        M = Mesh(); T = s.T; D = CAB_DOORS
        W = {(2.115, 3.04): [], (4.44, 6.58): [(5.16, 5.875, None)], (7.98, 11.52): [(8.72, 10.78, None)], (12.92, 16.46): [(13.66, 15.72, None)], (17.86, CE1): [(18.64, 19.37, None)]}
        for k in (-1, 1):
            T.panel(M, k, C.XW, CREW - .26 - .10, [(.565, 1.255, None, 2.42, 2.98)]); T.crew_door(M, k, CREW, .26, (1.55, 1.96, 2.04, 2.90), jamb=.10)
            for d in D: T.door(M, k, d)
            for (a, b), w in sorted(W.items()): T.panel(M, k, a, b, [] if k == toilet and b == CE1 else w, end=CE1)      # no window in the toilet
            T.cantrail(M, k, C.XW, CE1, [(5.39, 5.67), (14.56, 14.84)]); T.display(M, k, 9.455, 10.055, 3.06, 3.195); K.shoulder_strip(M, .56, CE1 - .05, k, HALF, y0=1.225, y1=1.365)
        T.roof(M, C.XW, CE1); T.floor_plate(M, C.XW, CE1); s.tail_end(M, CE1)
        T.interior(M, XP + .02, CE1 - .02, D, {k: v for k, v in W.items() if k[0] > 2.2}, True, semi, toilet)
        C.front(M, lights, s.front, pillar=s.pillar, **s.displays); C.under_front(M, box); C.interior(M, XP)
        s.underfloor(M, under, False, (2.83, 16.65)); ac(M, *AC["cab"]); s.cab_roof(M, more); return M
    def cab_roof(s, M, more=()):
        """slim post at the front, then the aerials: (x, y, whether it stands on an oval plate); more: further ones on this car alone"""
        if s.vents: vent(M, 17.76)
        K.post_aerials(M, HALF, None, s.post)
        for x, y, p in (*s.aerials, *more): K.aerial(M, HALF, x, y, (.84, .42) if p else None, .36 if p else .27)
    def tail_end(s, M, x, d=1): end_wall(M, x, d); K.gangway_frame(M, x, d)
    def mid(s, under, motor=False, pant=(), semi=False, toilet=0):
        M = Mesh(); T = s.T
        W = {(END0, 1.89): [(.42, 1.15, None)], (3.29, 6.83): [(4.03, 6.09, None)], (8.23, 11.77): [(8.97, 11.03, None)], (13.17, 16.71): [(13.91, 15.97, None)], (18.11, END1): [(18.85, 19.58, None)]}
        for k in (-1, 1):
            for d in DOORS: T.door(M, k, d)
            for (a, b), w in sorted(W.items()): T.panel(M, k, a, b, [] if k == toilet and b == END1 else w)      # no window in the toilet
            T.cantrail(M, k, END0, END1, [(4.94, 5.22), (14.83, 15.11)]); T.display(M, k, 9.73, 10.33, 3.06, 3.195); K.shoulder_strip(M, END0 + .05, END1 - .05, k, HALF, y0=1.225, y1=1.365, lead=0)
        T.roof(M, END0, END1); T.floor_plate(M, END0, END1); s.tail_end(M, END1); s.tail_end(M, END0, -1)
        T.interior(M, END0 + .02, END1 - .02, DOORS, W, False, semi, toilet); s.underfloor(M, under, motor); ac(M, *AC["mid"])
        if s.vents: vent(M, 12.0 if len(pant) > 1 else 2.15)
        for i, x in enumerate(pant): pantograph(M, x, raised=i == 0)
        return M
    def underfloor(s, M, kind, motor, bogies=(3.1, 16.9)):
        for a, b, *q in s.under[kind]:
            if q[0] == "tank": air_tank(M, a, b)
            else: M.box(q[1], a, b, -1.16, 1.16, q[0], .98)
        for x in bogies: bogie(M, x, motor)
def inlay(M, k, shapes, wall="stain"):
    """shapes [(material, outline in x and z)] set into the flat wall on side k, later ones on top; None leaves the wall as it is. All of them lie in the wall itself, so nothing can flicker"""
    y = k * FLAT; area = shapely.union_all([p for _, p in shapes]); keep, hit = [], []
    for t in M.t[wall]:
        q = np.array(t); f = np.abs(q[:, 1] - y).max() < 1e-6 and shapely.intersects(Polygon(q[:, ::2]).buffer(-1e-6), area); (hit if f else keep).append(t)
    left = shapely.union_all([Polygon(np.array(t)[:, ::2]).buffer(1e-7, join_style="mitre") for t in hit]).simplify(1e-5); M.t[wall] = keep; parts = []
    only = lambda g: shapely.union_all([q for q in shapely.get_parts(g) if q.geom_type == "Polygon"])
    for m, p in reversed(shapes): p = only(shapely.intersection(p, left, grid_size=1e-6)); parts.append((m or wall, p)); left = only(shapely.difference(left, p, grid_size=1e-6))
    for m, p in [*parts, (wall, left)]:
        for g in shapely.constrained_delaunay_triangles(p).geoms:
            q = list(g.exterior.coords)[:3]; w = Polygon(q).exterior.is_ccw
            M.tri(m, *[A(a, y, b) for a, b in (q if w == (k < 0) else q[::-1])])
