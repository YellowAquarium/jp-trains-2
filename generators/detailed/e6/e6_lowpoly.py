"""JR East E6 (Akita Shinkansen Komachi, 7 cars) for the Japanese Trains mod.
usage: python e6_lowpoly.py OUT_DIR [car names]   writes the cars and formation.json; e6_textures.py then draws the pictures.

Units are metres, built Z-up with the car along +X, written to .glb as Y-up. Cab cars: the nose tip is at x = 0 and the car runs to the coupler face at
x = 23.075. Intermediate cars: coupler face to coupler face, x = 0 to 20.5, x = 0 at the end nearer car 11. The nose surface is in e6_nose.py; the body
section is the last section of the nose, so the two meet without a step."""
import sys, json, os
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lowpoly_kit import Mesh, A, MAT, rrect, write_glb
import lowpoly_kit as K
import e6_nose as S
AKANE, SILVER, WHITE, SKIRT = (214, 26, 66), (166, 171, 180), (241, 242, 245), (232, 233, 236)          # the pink-red of the roof, the silver lines, the white of the sides, the covers below
MAT.update({
    "akane": dict(c=AKANE, metal=0.1, rough=0.32), "silver": dict(c=SILVER, metal=0.35, rough=0.38), "white": dict(c=WHITE, metal=0.05, rough=0.35), "cover": dict(c=SKIRT, metal=0.1, rough=0.45),
    "screen": dict(c=(12, 16, 24), metal=0.0, rough=0.30), "cabgl": dict(c=(20, 34, 46), metal=0.0, rough=0.15, alpha=0.62), "under": dict(c=(70, 72, 77), metal=0.2, rough=0.7), "gasket": dict(c=(34, 36, 40), metal=0.0, rough=0.85),
    "shield": dict(c=(206, 209, 212), metal=0.1, rough=0.5), "red": dict(c=(196, 40, 74), metal=0.2, rough=0.45), "step": dict(c=(46, 48, 52), metal=0.1, rough=0.8), "steprim": dict(c=(226, 227, 230), metal=0.1, rough=0.5), "cablin": dict(c=(58, 62, 68), metal=0.0, rough=0.9), "dest": dict(c=(14, 14, 16), metal=0.0, rough=0.35),
    "hollow": dict(c=(38, 40, 44), metal=0.1, rough=0.85), "steel": dict(c=(142, 146, 152), metal=0.5, rough=0.4),
    "seatg": dict(c=(122, 98, 80), metal=0.0, rough=0.85), "seatc": dict(c=(232, 226, 210), metal=0.0, rough=0.7), "seat": dict(c=(214, 172, 74), metal=0.0, rough=0.85), "carpet": dict(c=(46, 84, 128), metal=0.0, rough=0.9)})

# ---------------- body section and heights
SURF = S.surface(); NOSE_LEN = S.LEN; KN = SURF.knots; T_C, T_D, T_A, BOLT, FOOT = (int(KN[k]) for k in (3, 4, 7, 11, 13)); TS = np.arange(SURF.nt + 1.0)
_G = [tuple(p) for p in SURF.half(NOSE_LEN, TS)]; UP = _G[BOLT::-1]; LOW = _G[BOLT:FOOT + 1] + _G[-1:]              # UP: from the bolt line to the middle of the roof
def width(z): return float(np.interp(z, [p[1] for p in UP], [p[0] for p in UP]))
def low_y(z): return float(np.interp(z, [p[1] for p in LOW[-2::-1]], [p[0] for p in LOW[-2::-1]]))
SKIRT_Z = _G[BOLT][1]; PINK_Z, WALLTOP = _G[T_C][1], _G[T_D][1]; STRIPE = (1.88, 2.03); WIN_Z = (2.07, 2.565); FLOOR = 1.33; LIN = 1.30; DOOR_Z = (1.30, 3.09); DI = .05; WALL_T = .15; HALF_W = 1.47; R_WIN = .12
def rows(z0, z1, extra=()):
    """Heights of the section's points between z0 and z1, with the given ones added"""
    q = sorted({round(z, 4) for _, z in UP if z0 < z < z1} | {round(z, 4) for z in extra if z0 < z < z1}); r = [z0]
    for z in q + [z1]:
        if z - r[-1] > 0.004 or z in (z1, *extra): r.append(z)
    return r
def mat_at(z): return "akane" if z > PINK_Z else "silver" if z > WALLTOP or STRIPE[0] < z < STRIPE[1] else "white"
def face4(M, m, s, xa, xb, za, zb, off=0.0):
    a, b, c, d = (A(x, s * (width(z) + off), z) for x, z in ((xa, za), (xa, zb), (xb, zb), (xb, za))); M.quad(m, *((a, b, c, d) if s < 0 else (a, d, c, b)))
TAPER = [(12.70, 1.935, 1.935), (13.05, 1.920, 1.955), (13.4, 1.911, 1.972), (13.8, 1.903, 1.985), (NOSE_LEN, 1.894, 2.001), (14.8, 1.889, 2.012), (15.4, 1.885, 2.021), (16.2, 1.881, 2.028), (17.0, *STRIPE)]          # the silver stripe comes to a point on the cab cars
def stripe_at(x, k): return float(np.interp(x, [p[0] for p in TAPER], [p[k] for p in TAPER]))
def stripe(xa, xb, cab):
    X = [xa] + ([p[0] for p in TAPER if xa + 1e-6 < p[0] < xb - 1e-6] if cab else []) + [xb]; f = (lambda x, k: stripe_at(x, k)) if cab else (lambda x, k: STRIPE[k - 1]); return Polygon([(x, f(x, 1)) for x in X] + [(x, f(x, 2)) for x in X[::-1]])
def zone(M, m, s, P, y=width):
    """A flat shape (x, z) laid on the side of the body, cut at every height where the section bends"""
    if P.is_empty: return
    x0, z0, x1, z1 = P.bounds; Z = sorted({z for _, z in UP + LOW[:-1] if z0 + 1e-6 < z < z1 - 1e-6}); Z = [z0 - 1] + Z + [z1 + 1]
    for a, b in zip(Z, Z[1:]):
        for g in shapely.get_parts(P.intersection(sbox(x0 - 1, a, x1 + 1, b))):
            if g.geom_type != "Polygon" or g.area < 1e-7: continue
            for t in shapely.constrained_delaunay_triangles(g).geoms:
                c = list(t.exterior.coords)[:3]; c = c if t.exterior.is_ccw == (s < 0) else c[::-1]; p = [A(u, s * y(v), v) for u, v in c]
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: M.tri(m, *p)
def bent(h):
    """The outline with a point at every height where the section bends, as the wall round it has"""
    Z = sorted(z for _, z in UP); o = []
    for (xa, za), (xb, zb) in zip(h, h[1:] + h[:1]):
        k = sorted((z - za) / (zb - za) for z in Z if min(za, zb) + 1e-9 < z < max(za, zb) - 1e-9) if abs(zb - za) > 1e-9 else []; o += [(xa, za)] + [(xa + (xb - xa) * q, za + (zb - za) * q) for q in k]
    return o
def pane(M, s, w, h):
    """Reveal and glass of a window hole h (points in x, z)"""
    h = bent([tuple(p) for p in h])
    M.ring_wall("reveal", [A(u, s * width(v), v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (width(v) - .012), v) for u, v in h])
def hole(w): return rrect(w[0], w[1], w[2], w[3], R_WIN, seg=3)
def wall(M, s, xa, xb, wins=(), z0=None, z1=None, cab=False, steps=()):
    """One stretch of side wall with its window holes and glass; the stripe is part of the wall itself. steps: the recesses of the steps, cut out of it"""
    z0, z1 = SKIRT_Z if z0 is None else z0, WALLTOP if z1 is None else z1; hs = [hole(w) for w in wins if xa < (w[0] + w[1]) / 2 < xb]; P = Polygon([(xa, z0), (xb, z0), (xb, z1), (xa, z1)], hs)
    for q in steps: P = P.difference(q) if P.intersects(q) else P
    S_ = P.intersection(stripe(xa, xb, cab)); zone(M, "white", s, P.difference(S_)); zone(M, "silver", s, S_)
    for h in hs: pane(M, s, None, h)
def roof(M, x0, x1):
    P = [(width(WALLTOP), WALLTOP)] + [p for p in UP if p[1] > WALLTOP + 0.004]
    for s in (-1, 1):
        for (ya, za), (yb, zb) in zip(P, P[1:]): a, b, c, d = A(x0, s * ya, za), A(x0, s * yb, zb), A(x1, s * yb, zb), A(x1, s * ya, za); M.quad(mat_at((za + zb) / 2), *((a, b, c, d) if s < 0 else (a, d, c, b)))
WELL, RAISE = 1.66, .38            # half length of the opening over a bogie; the covers end at this height there, so the wheels show
def gap(b): return Polygon([(b - WELL, -1), (b - WELL, LOW[-2][1]), (b - WELL + .15, RAISE), (b + WELL - .15, RAISE), (b + WELL, LOW[-2][1]), (b + WELL, -1)])
def skirt(M, x0, x1, bcs):
    """Covers level with the body, all along the car, raised over the bogies. Behind the raised part is open space."""
    zb = LOW[-2][1]; yb = LOW[-2][0]; bcs = sorted(bcs); P = sbox(x0, zb, x1, SKIRT_Z).difference(shapely.union_all([gap(b) for b in bcs])); cuts = [x0] + [v for b in bcs for v in (b - WELL, b + WELL)] + [x1]
    for s in (-1, 1): zone(M, "cover", s, P, low_y)
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if k % 2:
            for s in (-1, 1):
                e = [(a, zb), (a + .15, RAISE), (b - .15, RAISE), (b, zb)]; Z = sorted({z for _, z in LOW[:-1] if RAISE < z < SKIRT_Z} | {RAISE, SKIRT_Z})
                for u, v in zip(Z, Z[1:]): M.quad("under", *[A(x, s * (low_y(z) - .035), z) for x, z in ((a, u), (b, u), (b, v), (a, v))])
                L = [e[0]] + [(a + .15 * (z - zb) / (RAISE - zb), z) for z in sorted(z for _, z in LOW[:-1] if zb < z < RAISE)] + e[1:3] + [(b - .15 * (z - zb) / (RAISE - zb), z) for z in sorted((z for _, z in LOW[:-1] if zb < z < RAISE), reverse=True)] + [e[3]]
                M.ring_wall("under", [A(x, s * low_y(z), z) for x, z in L], [A(x, s * (low_y(z) - .035), z) for x, z in L], closed=False)
            y = low_y(SKIRT_Z) - .035; M.quad("under", A(a, -y, SKIRT_Z - .005), A(b, -y, SKIRT_Z - .005), A(b, y, SKIRT_Z - .005), A(a, y, SKIRT_Z - .005))
        else:
            M.quad("under", A(a, -yb, zb), A(b, -yb, zb), A(b, yb, zb), A(a, yb, zb))
            for xe in (a, b): M.holes("under", [(-y, z) for y, z in LOW[:-1]] + [(y, z) for y, z in LOW[-2::-1]], [], lambda u, v, xe=xe: A(xe, u, v))

# ---------------- doors: they slide into the wall, the leaf a little behind the side
def door_slide(xa, xb, windows, x_lo, x_hi, others=()):
    """Way the leaf slides (+1 or -1 along the car): the side where its pocket clears the windows, the other doors and the car end"""
    w = xb - xa
    def clash(a, b): return sum(max(0.0, min(b, wb) - max(a, wa)) for wa, wb, *_ in list(windows) + list(others)) + max(0.0, x_lo - a) * 10 + max(0.0, b - x_hi) * 10
    lo, hi = clash(xa - w, xa), clash(xb, xb + w)
    if abs(lo - hi) < 1e-9: return 1 if (xa + xb) / 2 < (x_lo + x_hi) / 2 else -1
    return -1 if lo < hi else 1
def opening(M, s, x0, x1, at=None):
    """Sides, head and sill of a doorway. at(x, z): half width of the outside there"""
    at = at or (lambda x, z: width(z)); z0, z1 = DOOR_Z; R = rows(z0, z1, (*STRIPE,))
    for xe in (x0, x1):
        for a, b in zip(R, R[1:]):
            c = (a + b) / 2; ya, yb = at(xe, a), at(xe, b); M.quad(mat_at(c), A(xe, s * ya, a), A(xe, s * yb, b), A(xe, s * (yb - DI), b), A(xe, s * (ya - DI), a)); M.quad("reveal", A(xe, s * (ya - DI), a), A(xe, s * (yb - DI), b), A(xe, s * (yb - WALL_T), b), A(xe, s * (ya - WALL_T), a))
    X = np.linspace(x0, x1, 7) if at(x0, 2) != at(x1, 2) else np.array([x0, x1])
    for a, b in zip(X, X[1:]):
        for m, z, d0, d1 in (("white", z1, 0, WALL_T), ("steel", z0, 0, WALL_T)): M.quad(m, A(a, s * (at(a, z) - d0), z), A(b, s * (at(b, z) - d0), z), A(b, s * (at(b, z) - d1), z), A(a, s * (at(a, z) - d1), z))
        M.quad("floor", A(a, s * (at(a, z0) - WALL_T), z0), A(b, s * (at(b, z0) - WALL_T), z0), A(b, s * (at(b, z0) - WALL_T), FLOOR), A(a, s * (at(a, z0) - WALL_T), FLOOR))
# the step below a door: a plate that hangs in a shallow recess, its black tread outwards, and swings up about its upper edge until it lies level below the sill
STEP_W = {.73: 1.39, .917: 1.44}; STEP_Z = (.962, 1.262); STEP_DEEP, STEP_OUT, STEP_T, STEP_STRIP = .078, .285, .040, .042          # length and heights of the recess, its depth; the plate from its hinge to its front edge, its thickness, the metal strip along the hinge
STEP_HINGE = (width(1.0) - .008, STEP_Z[1] - .004); STEP_UP = .4          # the hinge: from the middle of the car, above the rail; the share of the doors' clip after which the step is up
def recess(xc, w):
    """Outline of the recess (x, z): square above, a little rounded below"""
    a, b, (z0, z1), r = xc - w / 2, xc + w / 2, STEP_Z, .03; q = np.radians((0, 30, 60, 90)); return [(a, z1)] + [(a + r - r * np.cos(t), z0 + r - r * np.sin(t)) for t in q] + [(b - r + r * np.sin(t), z0 + r - r * np.cos(t)) for t in q] + [(b, z1)]
def step_bay(M, s, xc, w):
    """The recess behind the plate, with the drive of the step"""
    R = bent(recess(xc, w))[::-s]; yb = width(STEP_Z[1]) - STEP_DEEP; B = [(x, max(z, STEP_Z[0] + .012)) for x, z in R]; M.ring_wall("steprim", [A(x, s * width(z), z) for x, z in R], [A(x, s * yb, z) for x, z in B]); M.fan("steprim", [A(x, s * yb, z) for x, z in B])          # its floor slopes a little to the outside
    b = lambda m, x0, x1, z0, z1, d: M.box(m, xc + x0, xc + x1, s * yb, s * (yb + d), z0, z1); h = w / 2
    for e in (-1, 1): b("step", e * (h - .19) - .022, e * (h - .19) + .022, 1.090, 1.235, .021)          # the arms that lift the plate
    b("steprim", .19 - h, h - .19, 1.180, 1.212, .018); b("steel", .19 - h, h - .19, 1.135, 1.153, .014); b("steprim", h - .14, h - .06, 1.120, 1.225, .020)
def step_plate(M, s, xc, w):
    """The plate as it hangs: tread outwards, light rim with rounded front corners. u along the car, v from the hinge to the front edge"""
    h, D, r = w / 2 - .012, STEP_OUT, .034; yh, zh = STEP_HINGE; at = lambda u, v, d=0.0: A(xc + u, s * (yh - d), zh - v); q = np.radians(np.linspace(0, 90, 6))
    O = [(-h, 0)] + [(-h + r - r * np.cos(t), D - r + r * np.sin(t)) for t in q] + [(h - r + r * np.sin(t), D - r + r * np.cos(t)) for t in q] + [(h, 0)]; P = Polygon(O)
    T = P.buffer(-.008, join_style="mitre").intersection(sbox(-h, STEP_STRIP, h, D)).union(P.intersection(sbox(-h + .008, STEP_STRIP, h - .008, STEP_STRIP + .02))).difference(sbox(-h + .055, D - .020, h - .055, D)); S_ = P.intersection(sbox(-h, 0, h, STEP_STRIP))
    for m, g in (("step", T), ("steel", S_), ("steprim", P.difference(T).difference(S_))):
        for p in shapely.get_parts(g):
            if p.geom_type != "Polygon" or p.area < 1e-7: continue
            for t in shapely.constrained_delaunay_triangles(p).geoms: M.tri(m, *[at(*c) for c in list(t.exterior.coords)[:3]][::-s])
    def slab(m, O, t):                                         # the sides and the back, facing out of the plate
        M.ring_wall(m, [at(*p) for p in O[::-s]], [at(*p, t) for p in O[::-s]]); M.fan("steel", [at(*p, t) for p in O[::s]])
    v = STEP_STRIP - .006; slab("steprim", [(-h, v)] + O[1:-1] + [(h, v)], STEP_T); slab("steel", [(-h, 0), (-h, v), (h, v), (h, 0)], .009)          # thin along the hinge
def door(M, s, xc, w, slide):
    x0, x1 = xc - w / 2, xc + w / 2; z0, z1 = DOOR_Z
    zone(M, "white", s, sbox(x0, SKIRT_Z, x1, z0).difference(Polygon(recess(xc, STEP_W[w]))))
    for a, b in zip(r := rows(z1, WALLTOP), r[1:]): face4(M, "white", s, x0, x1, a, b)
    opening(M, s, x0, x1); g = ("door", s, round(xc, 3)); step_bay(M, s, xc, STEP_W[w])
    with K.leaf(M, s, x0, x1, slide, group=g, y=HALF_W - DI, zc=(z0 + z1) / 2):
        for a, b in zip(R := rows(z0, z1, (*STRIPE,)), R[1:]): face4(M, mat_at((a + b) / 2), s, x0, x1, a, b, off=-DI)
    with K.fold(M, s, xc + .01, *STEP_HINGE, STEP_UP, g): step_plate(M, s, xc, STEP_W[w])          # the step swings up as the door opens
def vestibule(M, doors, x_lo, x_hi, rooms):
    """Plain vestibule behind each pair of doors, so that the open doorway shows an inside. rooms: x ranges already fitted out by interior()"""
    yi, yf = LIN, width(DOOR_Z[0]) - WALL_T
    for xc, w in doors:
        a, b = max(x_lo + .02, xc - w / 2 - 0.25), min(x_hi - .02, xc + w / 2 + 0.25); ends = [a, b]
        for ra, rb in rooms:
            assert rb <= xc - w / 2 or ra >= xc + w / 2, ("door inside the saloon", xc)
            if ra < b and rb > a:
                if ra >= xc: b = min(b, ra); ends[1] = None
                else: a = max(a, rb); ends[0] = None
        top = DOOR_Z[1]; yt = width(top) - WALL_T; M.quad("floor", A(a, -yf, FLOOR), A(b, -yf, FLOOR), A(b, yf, FLOOR), A(a, yf, FLOOR)); M.quad("ceiling", A(a, -yt, top), A(a, yt, top), A(b, yt, top), A(b, -yt, top))
        for s in (-1, 1):                                      # the wall beside the doorway, inside
            for p, q in ((a, xc - w / 2), (xc + w / 2, b)):
                if q - p > .01: M.quad("lining", A(p, s * yf, FLOOR), A(q, s * yf, FLOOR), A(q, s * yt, top), A(p, s * yt, top))
        for xe in ends:
            if xe is not None: M.quad("lining", A(xe, -yf, FLOOR), A(xe, yf, FLOOR), A(xe, yt, top), A(xe, -yt, top))
def passenger_doors(M, doors, windows, x_lo, x_hi, rooms):
    spans = [(xc - w / 2, xc + w / 2) for xc, w in doors]
    for xc, w in doors:
        sp = (xc - w / 2, xc + w / 2); slide = door_slide(*sp, windows, x_lo, x_hi, [q for q in spans if q != sp])
        for s in (-1, 1): door(M, s, xc, w, slide)
    vestibule(M, doors, x_lo, x_hi, rooms)

# ---------------- running gear
WB, WR = 1.25, 0.43          # half wheelbase (2,500 mm), wheel radius (860 mm wheels)
def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.55, 0.62), (bc - 0.70, 0.62), (bc - 0.50, 0.50), (bc + 0.50, 0.50), (bc + 0.70, 0.62), (bc + 1.55, 0.62), (bc + 1.55, 0.80), (bc - 1.55, 0.80)], s * 0.98, s * 1.12)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16; rim = lambda r, y: [A(wx + r * np.cos(t), y, WR + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR, s * 0.68), rim(WR, s * 0.805)); M.fan("wheel", rim(WR, s * 0.805)); M.fan("wheel", rim(WR + 0.03, s * 0.68))              # 1,435 mm gauge: back to back 1,360 mm, 125 mm wide
            M.box("dark", wx - 0.18, wx + 0.18, s * 0.92, s * 1.18, 0.32, 0.56)
        M.box("rubber", bc - 0.30, bc + 0.30, s * 0.85, s * 1.25, 0.74, 0.845, faces="top")
    M.box("bogie", bc - 0.30, bc + 0.30, -0.98, 0.98, 0.52, 0.72)
    for wx in (bc - WB, bc + WB): M.prism("wheel", "y", wx, WR, 0.09, -0.98, 0.98, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.45, bc + side * 0.95, -0.50, 0.50, 0.30, 0.60)

# ---------------- interior
CEIL = [(LIN, 2.70), (1.14, 2.96), (0.78, 3.08), (0.0, 3.12)]
def interior(M, x0, x1, windows, cls="std", pitch=.9825, seats=None):
    """Floor, walls with the window openings, lit ceiling and rows of seats. seats: (first, last) x of the seat rows"""
    M.quad("floor" if cls == "std" else "carpet", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR)); C = [(-y, z) for y, z in CEIL] + [(y, z) for y, z in reversed(CEIL[:-1])]
    for (ya, za), (yb, zb) in zip(C, C[1:]): M.quad("ceiling", A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.2, s * 0.42, 3.090), A(x1 - 0.2, s * 0.42, 3.090), A(x1 - 0.2, s * 0.70, 3.075), A(x0 + 0.2, s * 0.70, 3.075)); holes = [hole(w) for w in windows if w[0] > x0 and w[1] < x1]
        M.holes("lining", [(x0, FLOOR), (x1, FLOOR), (x1, 2.70), (x0, 2.70)], holes, lambda u, v, s=s: A(u, s * LIN, v))
    R = [(-LIN, FLOOR), (LIN, FLOOR)] + CEIL + [(-y, z) for y, z in CEIL[-2::-1]]
    for xe in (x0, x1): M.holes("lining", R, [], lambda u, v, xe=xe: A(xe, u, v))
    blocks = {"std": [(-1.24, -0.28), (0.28, 1.24)], "green": [(-1.22, -0.30), (0.30, 1.22)]}[cls]; mat = {"std": "seat", "green": "seatg"}[cls]; a, b = seats or (x0 + .3, x1 - .8); x = a
    while x <= b + 1e-6:
        for y0, y1 in blocks: M.box(mat, x, x + 0.60, y0, y1, FLOOR, FLOOR + 0.45, faces="top"); M.box(mat, x + 0.52, x + 0.70, y0, y1, FLOOR + 0.45, FLOOR + 1.10, faces="top")
        x += pitch

# ---------------- car ends
HOOD, ENDX = .235, .25
def end_wall(M, xe, sg, reach=HOOD):
    """Car end, closed, with the black rubber hood that carries the outline of the body across to the next car; below it the dampers"""
    H = [p for p in UP[:-1] if p[1] > 1.02]; H = [(width(1.02), 1.02)] + H; R = [(-y, z) for y, z in UP[:-1]] + [(0, UP[-1][1])] + [(y, z) for y, z in UP[-2::-1]]; M.holes("under", R, [], lambda u, v: A(xe, u, v))
    q = [(-y, z) for y, z in H] + [(0, UP[-1][1])] + [(y, z) for y, z in H[::-1]]; g = lambda k: [(y * k, 2.2 + (z - 2.2) * k) for y, z in q]; b, c = g(.978), g(.90); xl = xe + sg * reach
    P = lambda x, L: [A(x, u, v) for u, v in L]; M.ring_wall("gasket", P(xe, b), P(xl, b), closed=False); M.ring_wall("gasket", P(xl, b), P(xl, c), closed=False); M.ring_wall("gasket", P(xl, c), P(xe, c), closed=False)
    f = [(b[0][0], b[0][1]), (b[-1][0], b[-1][1])]; M.quad("gasket", A(xe, *f[0]), A(xl, *f[0]), A(xl, *f[1]), A(xe, *f[1]))
    M.holes("lining", rrect(-.40, .40, FLOOR, 3.02, .05), [], lambda u, v: A(xe + sg * .004, u, v))
    for s in (-1, 1): M.box("dark", xe - sg * .16, xe + sg * (reach - .01), s * 1.20, s * (low_y(.84) + .004), .72, .94)
    M.box("steel", xe, xe + sg * (reach + .012), -.16, .16, .86, 1.12)
CELL = .46
def stretch(a, b, wins):
    """A panel between doors in pieces: one round each window, plain ones between and beside them"""
    out = []; x = a
    for p, q in sorted(w[:2] for w in wins if a < w[0] and w[1] < b):
        c = (p + q) / 2; u, v = max(a, c - CELL), min(b, c + CELL)
        if u - x > 0.03: out.append((x, u))
        else: u = x
        out.append((u, v)); x = v
    if b - x > 1e-6: out.append((x, b))
    return out
def body(M, x0, x1, doors, wins, cab=False):
    cuts = [x0] + [v for d, w in sorted(doors) for v in (d - w / 2, d + w / 2)] + [x1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        for s in (-1, 1): [wall(M, s, p, q, wins, cab=cab, steps=[Polygon(recess(d, STEP_W[w])) for d, w in doors]) for p, q in stretch(a, b, wins)]
    roof(M, x0, x1)

# ---------------- roof parts
def ztop(y): return float(np.interp(abs(y), [p[0] for p in UP[::-1]], [p[1] for p in UP[::-1]]))
def cover(M, x0, x1):
    """Low cover over the cable joint in the middle of the roof near a car end"""
    sec = [(0, .0, .30), (.25, .07, .27), (.75, .07, .27), (1, .0, .30)]; R = [[A(x0 + (x1 - x0) * u, y, z) for y, z in ((-b - .04, 3.59), (-b, 3.640 + h), (b, 3.640 + h), (b + .04, 3.59))] for u, h, b in sec]
    for p, q in zip(R, R[1:]): M.ring_wall("akane", p, q, closed=False)
def shield(M, a, sg):
    """The low wide bases beside the pantograph, each with a thin fin standing on it that dips in the middle where the arm folds. a: end of the bases towards the middle of the car, sg: way to the car end"""
    X = lambda u: a + sg * u; L = 5.43; yi, yo = .84, 1.31; top = lambda y: 3.645 - (y - yi) * .19
    for s in (-1, 1):
        sec = lambda u, k: [A(X(u), s * y, z) for y, z in ((yi, ztop(yi) - .03), (yi + .02, ztop(yi) - .02 + (top(yi) - ztop(yi) + .02) * k), (yo - .05, ztop(yo - .05) - .02 + (top(yo - .05) - ztop(yo - .05) + .02) * k), (yo, ztop(yo) - .03))]
        R = [sec(0, .15), sec(.22, 1), sec(L - .22, 1), sec(L, .15)]
        for i, (p, q) in enumerate(zip(R, R[1:])):
            for j, m in enumerate(("shield", "akane" if i != 1 else "shield", "shield")): M.quad(m, p[j], q[j], q[j + 1], p[j + 1])
        M.fan("shield", R[0]); M.fan("shield", R[-1])
        e = [(.26, 0), (1.10, 1), (1.98, 1), (2.73, .31), (3.48, 1), (4.36, 1), (5.17, 0)]; zb = lambda y: top(y) - .012; f = lambda u, h, o: A(X(u), s * ((1.165 if o else 1.00) - (.105 if o else .015) * h), zb(1.165 if o else 1.0) * (1 - h) + 4.15 * h)
        M.holes("shield", e, [], lambda u, v: f(u, v, 1)); M.holes("shield", e, [], lambda u, v: f(u, v, 0)); M.ring_wall("shield", [f(u, h, 1) for u, h in e], [f(u, h, 0) for u, h in e])
def pantograph(M, xb, sg, raised):
    """Single arm pantograph: a streamlined cover on two insulators, the arm hinged at xb and reaching sg (+1 or -1) along the car"""
    X = lambda u: xb + sg * u; sec = [(-.95, .02, .10), (-.80, .13, .22), (-.35, .19, .27), (.25, .19, .27), (.62, .12, .22), (.72, .03, .12)]; zc = 4.02
    R = [[A(X(u), b * np.cos(t), zc + h * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)] for u, h, b in sec]
    for p, q in zip(R, R[1:]): M.ring_wall("shield", p, q)
    M.fan("shield", R[0]); M.fan("shield", R[-1])
    for u in (-.42, .34):
        for k in range(5): M.prism("gasket", "z", X(u), 0, .115 if k % 2 == 0 else .08, 3.60 + .066 * k, 3.60 + .066 * (k + 1), n=10)
    M.prism("red", "y", X(.45), 4.10, .10, -.24, .24, n=8); knee, head = ((X(1.66), 0, 4.56), (X(.32), 0, 4.88)) if raised else ((X(1.70), 0, 4.20), (X(.62), 0, 4.32))
    M.bar("red", (X(.45), 0, 4.10), knee, .11, .10); M.bar("red", knee, head, .06, .06); M.prism("red", "y", knee[0], knee[2], .05, -.10, .10, n=8)
    h = head; M.box("dark", h[0] - .17, h[0] + .17, -.55, .55, h[2], h[2] + .05)
    for s in (-1, 1): M.bar("red", (h[0], s * .53, h[2] + .03), (h[0], s * .80, h[2] - .02), .05, .04); M.bar("red", (h[0], s * .80, h[2] - .02), (h[0], s * .92, h[2] - .16), .045, .035)
def cable(M, x0, x1):
    M.prism("dark", "x", 0.0, 3.672, .026, x0, x1, n=6, caps=False)
    for x in np.arange(x0 + .9, x1 - .2, 2.2): M.box("insul", x - .05, x + .05, -.055, .055, 3.62, 3.71, faces="top")

# ---------------- the nose: a grid of stations along it and points round the section. Shapes are cut into the grid, so they lie in the surface itself
XS = [.012, .03, .06, .11, .18, .27, .38, .50, .60, .68, .76, .84, .92, 1.00, 1.09, 1.19, 1.30, 1.42, 1.55, 1.69, 1.84, 2.00, 2.16, 2.32, 2.48, 2.62, 2.76, 2.90, 3.04, 3.15, 3.26, 3.38, 3.52, 3.66, 3.80, 3.95, 4.12, 4.30, 4.48, 4.66, 4.84, 5.02, 5.20, 5.38, 5.56, 5.74, 5.92, 6.10, 6.28, 6.46, 6.64, 6.80, 6.96, 7.12, 7.28, 7.46, 7.70, 8.0, 8.35, 8.7, 9.05, 9.4, 9.75, 10.1, 10.45, 10.8, 11.15, 11.5, 11.9, 12.3, 12.7, 13.1, 13.5, 13.9, NOSE_LEN]
class Nose:
    def __init__(s): s.G = np.array([SURF.half(x, TS) for x in XS]); s.xs = np.array(XS); s.nt = SURF.nt; s.ts = TS
    def at(s, x, t, inset=0.0):
        """point of the mesh itself (flat between its grid lines, cut along the same diagonal as the faces)"""
        i = int(np.clip(np.searchsorted(s.xs, x, "right") - 1, 0, len(s.xs) - 2)); j = int(np.clip(np.floor(t), 0, s.nt - 1)); u = (x - s.xs[i]) / (s.xs[i + 1] - s.xs[i]); v = t - j; g = s.G
        a, b, c, d = g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]; p = a + u * (b - a) + v * (c - b) if u >= v else a + v * (d - a) + u * (c - d); return np.array((x, *p))
    def t_of(s, x, z, t0, t1):
        """the place round the section at height z between the places t0 (higher) and t1"""
        T = np.linspace(t0, t1, 241); Z = np.array([s.at(x, t)[2] for t in T]); return float(np.interp(-z, -np.maximum.accumulate(Z[::-1])[::-1], T))
    def lay(s, M, mat, shape, side, move=None):
        """shape in (x, t), cut along the grid and its diagonals; move: shifts a point (x, y, z), for parts behind the surface"""
        x0, t0, x1, t1 = shape.bounds; move = move or (lambda x, t, p: p)
        for i in range(len(s.xs) - 1):
            a, b = s.xs[i], s.xs[i + 1]
            if b <= x0 or a >= x1: continue
            for j, k in zip(s.ts, s.ts[1:]):
                if k <= t0 or j >= t1: continue
                for tri in (((a, j), (b, j), (b, k)), ((a, j), (b, k), (a, k))):
                    P = Polygon(tri); g = P if shape.contains(P) else P.intersection(shape)
                    for q in shapely.get_parts(g):
                        if q.geom_type != "Polygon" or q.area < 1e-6: continue
                        for c in [list(q.exterior.coords)[:3]] if q is g and len(q.exterior.coords) == 4 else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]:
                            p = [move(*v, s.at(*v)) for v in c]; ccw = Polygon(c).exterior.is_ccw; p = p if ccw == (side > 0) else p[::-1]
                            if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: M.tri(mat, *(A(x, side * y, z) for x, y, z in p))
    def paint(s, M, layers, side, region=None, move=None):
        """layers [(material, shape)]: a later one covers the earlier ones"""
        left = region or sbox(s.xs[0], 0, s.xs[-1], s.nt)
        for m, q in reversed(layers):
            p = q.intersection(left); left = left.difference(q)
            if m and not p.is_empty: s.lay(M, m, p, side, move)
N = Nose()
def tline(pts, t0=9, t1=31): return [(x, N.t_of(x, z, t0, t1)) for x, z in pts]           # (x, z) points on the side of the nose as (x, t)
def fine(P, step=.10):
    """More points along the edges, so that a straight line on the side stays straight on the curved nose"""
    o = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, int(np.ceil(abs(b[0] - a[0]) / step))); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return o
def grow(P, d): return affinity.scale(affinity.scale(P, 1, .13, origin=(0, 0)).buffer(d, quad_segs=6), 1, 1 / .13, origin=(0, 0))
def curve(P, n=6, mirror=False):
    """Smooth closed outline through points in (x, t); mirror: the points are the half beside the middle line"""
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); P = np.r_[P, (P[::-1] * (1, -1))[1:-1]] if mirror else P; Q = np.r_[P, P[:1]]; d = np.sqrt(np.hypot(*(np.diff(Q, axis=0) * (1, .13)).T)); u = np.r_[0, np.cumsum(d)]; f = CubicSpline(u, Q, bc_type="periodic")
    return Polygon(f(np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b in zip(u, u[1:])]))).buffer(0)
HALF = sbox(0, 0, NOSE_LEN, 40)
GLASS = [(4.00, 0), (4.06, 1.3), (4.13, 2.2), (4.21, 3.2), (4.28, 4.2), (4.34, 5.2), (4.43, 6.2), (4.60, 7.5), (4.82, 8.3), (5.10, 8.62), (5.30, 8.42), (5.50, 7.95), (5.78, 7.25), (6.12, 6.55), (6.45, 6.05), (6.68, 5.65), (6.84, 4.75), (6.95, 3.6), (7.05, 2.5), (7.14, 1.3), (7.17, 0)]
PANE = [(4.40, 0), (4.45, 1.25), (4.54, 2.5), (4.61, 3.6), (4.66, 4.75), (4.70, 5.85), (4.92, 5.45), (5.25, 4.65), (5.62, 3.70), (5.86, 2.95), (5.96, 1.9), (6.00, 0)]
SIDEP = [(4.80, 6.62), (5.35, 5.35), (5.85, 4.45), (6.22, 3.95), (6.42, 4.15), (6.47, 4.90), (6.34, 5.65), (6.00, 6.30), (5.65, 7.02), (5.32, 7.80), (5.06, 7.90), (4.88, 7.35)]
LAMP = [(3.80, 10.85), (3.88, 10.15), (4.02, 9.65), (4.25, 9.35), (4.60, 9.35), (4.95, 9.65), (5.28, 10.12), (5.50, 10.55), (5.55, 10.95), (5.45, 11.35), (5.20, 11.75), (4.85, 12.20), (4.50, 12.62), (4.20, 12.55), (3.95, 11.90)]
def rounded(P, r): q = affinity.scale(Polygon(P), 1, .13, origin=(0, 0)).buffer(-r).buffer(r * 2, quad_segs=5).buffer(-r); return affinity.scale(q, 1, 1 / .13, origin=(0, 0))
def disc(x, t, r): dt = r / .149; return Polygon([(x + r / .36 * np.cos(a), t + dt * np.sin(a)) for a in np.radians(np.arange(0, 360, 24))])
LAMPS = [(4.17, 10.88), (4.77, 10.28)]; TAIL = [(5.10, 10.30), (5.34, 10.62), (5.32, 11.05), (5.06, 10.92)]
CREW_X = 11.44; CREW_STEP = .60; CREW = (11.27, 11.63, 2.33, 2.87)
# the paint, read off along the nose as (x, t): lower edge of the pink, upper edge of its wedge, lower edge of the roof's pink, lower edge of the silver
EDGE_B = [(3.26, 12.3), (3.50, 13.25), (3.73, 14.0), (4.0, 14.58), (4.35, 14.90), (5.15, 14.93), (6.0, 14.93), (6.7, 14.93), (7.35, 14.97), (7.9, 15.18), (8.45, 15.68), (9.0, 16.30), (9.4, 16.62), (9.75, 16.86)]
EDGE_A = [(XS[0], T_A), (8.6, T_A), (9.0, 16.97), (9.4, 16.92), (9.75, 16.86)]
EDGE_C = [(3.26, 12.3), (3.40, 11.55), (3.55, 10.75), (3.70, 10.0), (3.83, 9.45), (4.02, 9.02), (4.25, 8.78), (4.60, 8.74), (4.95, 8.82), (5.30, 8.94), (5.60, T_C), (7.2, 9.05), (8.2, 9.28), (9.4, 9.40), (10.6, 9.32), (11.8, 9.10), (12.6, T_C), (NOSE_LEN, T_C)]
EDGE_D = [(NOSE_LEN, T_D), (6.60, T_D), (6.20, 11.08), (5.88, 11.38), (5.60, 11.78), (5.36, 12.18), (5.10, 12.58), (4.80, 12.98), (4.45, 13.32), (5.0, 13.74), (5.55, 14.08), (6.1, 14.32), (6.65, 14.47), (7.2, 14.56), (7.7, 14.70), (8.1, 14.93), (8.5, 15.36), (8.9, 15.90), (9.4, 16.52), (9.75, 16.86)]
def _seam():
    o = []
    for t in np.linspace(0, SURF.nt, 97):
        x = .66
        for _ in range(8): y, z = SURF.half(x, [t])[0]; x = S.seam(y, z)
        o.append((x, t))
    return o
def split(L):
    """The line with a point wherever it crosses the grid of the nose or a diagonal of it, so that what is built along it meets the cut faces exactly"""
    o = []; X = np.array(XS)
    for (xa, ta), (xb, tb) in zip(L, L[1:]):
        k = {0.0}
        for v, a, b in ((X, xa, xb), (TS, ta, tb)):
            if abs(b - a) > 1e-9: k |= {float(q) for q in (v - a) / (b - a) if 1e-6 < q < 1 - 1e-6}
        c = sorted(k) + [1.0]
        for u, v in zip(c, c[1:]):
            m = (u + v) / 2; xm, tm = xa + (xb - xa) * m, ta + (tb - ta) * m; i = int(np.clip(np.searchsorted(X, xm) - 1, 0, len(X) - 2)); g = lambda q: (xa + (xb - xa) * q - X[i]) / (X[i + 1] - X[i]) - (ta + (tb - ta) * q - np.floor(tm)); a, b = g(u), g(v)
            if a * b < -1e-12: k.add(u + (v - u) * a / (a - b))
        o += [(xa + (xb - xa) * q, ta + (tb - ta) * q) for q in sorted(k)]
    return o + [L[-1]]
SEAM = split(_seam()); COVER = Polygon([(0, 0)] + SEAM + [(0, SURF.nt)]).buffer(0)
def even(L, a=0, b=None, n=5):
    """More points on a smooth line through L[a:b]"""
    from scipy.interpolate import PchipInterpolator as Q
    b = len(L) if b is None else b; P = np.array(L[a:b], float); d = np.r_[0, np.cumsum(np.hypot(*(np.diff(P, axis=0) * (1, .13)).T))]; f = Q(d, P); u = np.concatenate([np.linspace(p, q, n, endpoint=False) for p, q in zip(d, d[1:])] + [d[-1:]]); return L[:a] + [tuple(map(float, f(v))) for v in u] + L[b:]
EDGE_B = even(EDGE_B); EDGE_C = even(EDGE_C); k_ = EDGE_D.index((4.45, 13.32)); EDGE_D = even(EDGE_D, 0, k_ + 1)[:-1] + even(EDGE_D[k_:])
AKANE_TOP = Polygon(fine([(XS[0], 0)] + EDGE_A[:1] + [(3.26, T_A), (3.26, 12.3)] + EDGE_C[1:] + [(NOSE_LEN, 0)])).buffer(0)
AKANE_WEDGE = Polygon(fine([(3.26, T_A), (3.26, 12.3)] + EDGE_B[1:] + EDGE_A[-2:0:-1])).buffer(0)
LINES = Polygon(fine(EDGE_C + EDGE_D + EDGE_B[-2:0:-1])).buffer(0)          # the silver line under the roof, round the lamp and along the wedge
STRIPE_N = Polygon(tline([(p[0], p[1]) for p in TAPER if p[0] <= NOSE_LEN] + [(p[0], p[2]) for p in TAPER[::-1] if TAPER[0][0] < p[0] <= NOSE_LEN]))
def nose_layers(lamps):
    lit = "head" if lamps == "head" else "headoff"; bolt = Polygon(tline(fine([(3.79, SKIRT_Z), (NOSE_LEN, SKIRT_Z)])[:-1] + [(NOSE_LEN, SKIRT_Z)], 22) + [(NOSE_LEN, FOOT), (3.79, FOOT)])
    return [("white", sbox(0, 0, NOSE_LEN, SURF.nt)), ("under", sbox(1.0, FOOT, NOSE_LEN, SURF.nt)), ("cover", bolt), ("silver", LINES), ("silver", STRIPE_N), ("akane", AKANE_WEDGE), ("akane", AKANE_TOP),
         ("screen", curve(GLASS, mirror=True).intersection(HALF)), ("cabgl", rounded([(x, -t) for x, t in PANE[::-1]] + PANE[1:-1], .03).intersection(HALF)), ("cabgl", curve(SIDEP, 4)), ("screen", curve(LAMP, 4)), *[(lit, disc(x, t, .058)) for x, t in LAMPS], ("tail" if lamps == "tail" else "tailoff", Polygon(TAIL)),
         ("screen", Polygon(tline(fine(rrect(CREW[0], CREW[1], CREW[2], CREW[3], .09, seg=3), .06))))]
def nose_hole(w): return Polygon(tline(fine(hole(w), .06)))
def nose_window(M, s, w):
    """A window where the nose still curves: the glass is a piece of the same surface, the reveal runs along the cut edge itself"""
    P = nose_hole(w); N.lay(M, "glass", P, s, lambda x, t, p: p - np.array([0, .012, 0])); L = [N.at(*q) for q in split(list(P.exterior.coords))]; M.ring_wall("reveal", [A(x, s * y, z) for x, y, z in L[:-1]], [A(x, s * LIN, z) for x, _, z in L[:-1]])

# ---------------- the coupler cover: two halves that go back into the nose and turn at the same time, in one motion, until they lie along its side walls with their edges a little ahead of the rim
PIVOT, SHIFT, TURN = (.72, .86), (.98, .10), -40.0
def seam_ring(k=1.0, back=0.0):
    """points of the cover's edge, drawn in by the factor k towards the middle of the opening"""
    P = [N.at(x, t) for x, t in SEAM]; return [np.array([x + back, y * k, 1.14 + (z - 1.14) * k]) for x, y, z in P]
def coupler_cover(M, layers):
    fr = lambda x, t, p: np.array([min(p[0] + .022, .74), p[1] * .972, 1.14 + (p[2] - 1.14) * .965])
    for s, nm in ((-1, "nose_cover_L"), (1, "nose_cover_R")):
        with M.part(nm, kind="nose", ref=A(PIVOT[0], s * PIVOT[1], 1.15), shift=A(SHIFT[0], s * SHIFT[1], 0), turn=s * TURN):
            N.paint(M, [q for q in layers if q[0] in ("white", "akane")], s, COVER.intersection(sbox(XS[0], 0, 2, SURF.nt))); N.lay(M, "hollow", COVER.intersection(sbox(XS[0], 0, 2, SURF.nt)), s, fr)
            h = N.G[0]; c = A(XS[0] - .010, 0, S.LINE)
            for j, (a, b) in enumerate(zip(h, h[1:])): M.tri("akane" if j < T_A else "white", c, *[A(XS[0], s * y, z) for y, z in ((a, b) if s < 0 else (b, a))])
            r = [A(x, s * y, z) for x, y, z in seam_ring()]; q = [A(*(fr(x, t, N.at(x, t)) * (1, s, 1))) for x, t in SEAM]; M.ring_wall("hollow", r, q, closed=False)
            e = [N.at(x, 0) for x in XS if x < SEAM[0][0]] + [N.at(*SEAM[0])]; f = [N.at(x, SURF.nt) for x in XS if x < SEAM[-1][0]] + [N.at(*SEAM[-1])]           # the edge along the middle
            for L, t in ((e, 0), (f, SURF.nt)): M.ring_wall("hollow", [A(*p) for p in L], [A(*fr(p[0], t, p)) for p in L], closed=False)
COUPLER_IN = .41         # how far the coupler is drawn in while the nose is shut
def coupler(M, xf=.36, y=.06, z=.97, r=.066, reach=.15, deep=.18, n=16):
    """The coupler, a part of its own that slides out of the open nose. Drawn out, its face is .36 m behind the tip, so two faces touch when the noses stand .72 m into each other: a cone on one side, on the other a round hole that takes the cone of the other train, an air pipe under them, and the cover of the electric connector on top"""
    ring = lambda u, w, q: [(u + q * np.cos(t), w + q * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]; at = lambda x, pts: [A(x, u, v) for u, v in pts]
    H, P = ring(-y, z, r), ring(0, .852, .026); shape = lambda b, t: [(-.10, .80 - t), (.10, .80 - t), (b, .87), (b, 1.10), (-b, 1.10), (-b, .87)]
    with M.part("coupler", kind="slide", ref=A(1.0, 0, 1.0), rest=A(COUPLER_IN, 0, 0)):
        for m, x0, x1, q, holes in (("dark", xf, xf + .06, shape(.175, 0), [ring(-y, z, r + .012), P]), ("steel", xf + .06, .84, shape(.160, -.012), [H])):          # the face plate and the head behind it, open where the holes are
            M.holes(m, q, holes, lambda u, v, x=x0: A(x, u, v)); M.ring_wall(m, at(x0, q), at(x1, q)); M.holes(m, q, [H] if m == "dark" else [], lambda u, v, x=x1: A(x, u, v))
        M.ring_wall("steel", at(xf, ring(-y, z, r + .012)), at(xf + .004, H)); M.ring_wall("hollow", at(xf + .004, H), at(xf + deep, H)); M.fan("hollow", at(xf + deep, H))
        M.ring_wall("steel", at(xf, P), at(xf + .004, ring(0, .852, .014))); M.fan("hollow", at(xf + .004, ring(0, .852, .014)))
        c = [at(xf - d, ring(y, z, q)) for d, q in ((-.01, .062), (.03, .057), (.07, .046), (.11, .032), (reach - .012, .018), (reach, .008))]
        for a, b in zip(c, c[1:]): M.ring_wall("steel", a, b)
        M.fan("steel", c[-1])
        M.box("steel", .385, .74, -.215, .215, 1.10, 1.135); M.box("dark", .43, .74, -.18, .18, 1.135, 1.292); M.prism("steel", "y", .427, 1.218, .062, -.18, .18, n=14)          # the connector behind its rounded cover, between two cheeks
        for s in (-1, 1): M.box("dark", .375, .74, s * .182, s * .235, 1.135, 1.285); M.prism("dark", "x", s * .145, 1.225, .048, .74, 1.08, n=12); M.prism("steel", "x", s * .145, 1.225, .054, .75, .80, n=12)
        M.box("dark", .84, 2.35, -.11, .11, .86, 1.08)
def room_ring(q):
    """the section of the room at the share q of its length: just inside the skin, with a level floor behind the rim"""
    L = []
    for x, t in SEAM:
        u = x + (2.35 - x) * q; y, z = N.at(u, t)[1:]; w = max(z + .012 * np.sign(1.14 - z), min(N.at(x, t)[2] + .012, 1.14))
        S = np.array([N.at(u, k)[1:] for k in np.linspace(0, SURF.nt, 4 * SURF.nt + 1)]); near = abs(S[:, 1] - w) < .03          # where the floor is lifted the skin is narrower or wider than at the point itself
        if y > .02 and near.any(): y = min(y, S[near, 0].min())
        L.append((u, max(y - .015, 0) if y > .02 else 0, w))
    return L
def coupler_room(M):
    """What the open cover shows: a rim, a dark room and the coupler"""
    for s in (-1, 1):
        a = [A(x, s * y, z) for x, y, z in seam_ring()]; b = [A(x, s * y, z) for x, y, z in seam_ring(.955, .012)]; M.ring_wall("steel", a, b, closed=False); L = [b]
        for q in (.02, .25, .5, .75, 1): L.append([A(x, s * y, z) for x, y, z in room_ring(q)])          # the side walls follow the skin of the nose from the rim to the back of the room, so the halves have their place there
        for u, w in zip(L, L[1:]): M.ring_wall("hollow", u, w, closed=False)
    q = [(y, z) for _, y, z in room_ring(1)]; M.holes("hollow", q + [(-y, z) for y, z in q[-2:0:-1]], [], lambda u, v: A(2.35, u, v))
    coupler(M); M.box("dark", 1.05, 1.45, -.30, .30, 1.33, 1.44)
    for s in (-1, 1):
        M.box("steel", .94, 1.00, s * .55, s * .61, .72, 1.42); M.box("steel", .96, 1.02, s * .30, s * .61, 1.36, 1.42)
def plough(M):
    """The scooped plough under the lip, a shallow V in plan"""
    lo = [(1.20, 0), (1.27, .40), (1.46, .76), (1.85, .93), (2.22, 1.04), (2.50, 1.09), (2.80, 1.11), (3.10, 1.125), (3.40, 1.13)]; hi = [(1.26, 0), (1.36, .40), (1.57, .73), (1.95, .90), (2.28, 1.01), (2.52, 1.08), (2.80, 1.105), (3.10, 1.123), (3.40, 1.128)]
    for s in (-1, 1):
        a = [A(x, s * y, float(np.interp(x, [2.3, 2.6, 2.85, 3.1, 3.40], [.135, .142, .156, .170, .179]))) for x, y in lo]; b = [A(x, s * y, .47 if x < 2.2 else .42) for x, y in hi]; M.ring_wall("cover", a, b, closed=False); M.ring_wall("under", a, [A(p[0], 0, p[2]) for p in a], closed=False)
        for y in (.40, .49, .58, .67):                     # four round holes each side
            f = lambda q, z: np.interp(q, [p[1] for p in lo], [p[0] for p in lo]) + (z - .109) / .361 * (np.interp(q, [p[1] for p in hi], [p[0] for p in hi]) - np.interp(q, [p[1] for p in lo], [p[0] for p in lo])) - .014
            M.fan("dark", [A(float(f(y + .028 * np.cos(t), .235 + .036 * np.sin(t))), s * (y + .028 * np.cos(t)), .235 + .036 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)])
def wiper(M):
    def on(x, t, s, d): p, a, b, c = N.at(x, t), N.at(x + .05, t), N.at(x, t + .2), N.at(x, max(0, t - .2)); n = np.cross(a - p, b - c); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; q = p + n * d; return (q[0], s * q[1], q[2])
    for s in (-1, 1): p = on(4.27, 5.0, s, 0); M.prism("dark", "z", p[0], p[1], .045, p[2] - .03, p[2] + .05, n=8); M.bar("dark", on(4.30, 5.0, s, .04), on(4.95, 4.05, s, .035), .022, .022); M.bar("dark", on(4.52, 4.70, s, .02), on(5.36, 3.45, s, .02), .02, .03)
def cab_inside(M, layers):
    """Driver's cab behind the glass: dark lining, floor, desk with its screens, seat and rear wall"""
    X = [x for x in XS if 3.85 < x < 7.6]; hole = grow(shapely.union_all([q for m, q in layers if m in ("cabgl",)]), .02); reg = sbox(X[0], 0, X[-1], 11).difference(hole); fl = 1.48
    ins = lambda x, t, p: np.array([p[0], max(0, p[1] - .035) if t > 5 else p[1] * .97, p[2] - (.04 if t < 9 else .02)])
    for s in (-1, 1):
        N.lay(M, "cablin", reg, s, ins)
        for a, b in zip(X, X[1:]): p, q = ins(a, 11, N.at(a, 11)), ins(b, 11, N.at(b, 11)); M.quad("cablin", A(a, s * p[1], p[2]), A(b, s * q[1], q[2]), A(b, s * q[1], fl), A(a, s * p[1], fl)); M.quad("cablin", A(a, 0, fl), A(b, 0, fl), A(b, s * q[1], fl), A(a, s * p[1], fl))
    for xe in (X[0], X[-1]): p = [ins(xe, t, N.at(xe, t)) for t in range(0, 12)]; M.holes("cablin", [(-y, z) for _, y, z in p[1:]][::-1] + [(0, p[0][2])] + [(y, z) for _, y, z in p[1:]] + [(p[-1][1], fl), (-p[-1][1], fl)], [], lambda u, v: A(xe, u, v))
    M.box("dark", 4.62, 5.10, -.46, .46, fl, 2.02, faces="top"); M.quad("desk", A(4.60, -.45, 2.03), A(5.12, -.45, 2.07), A(5.12, .45, 2.07), A(4.60, .45, 2.03)); M.box("cablin", 5.62, 6.02, -.23, .23, fl, 1.90, faces="top"); M.box("cablin", 5.96, 6.08, -.23, .23, 1.88, 2.40, faces="top")

# ---------------- cars
CAB_LEN, MID_LEN = 23.075, 20.5; CAB_BOGIES, MID_BOGIES = (5.76, 19.90), (3.17, 17.32)
def dest(M, xc, w=.74, zc=2.965, h=.195):
    """Side display, both sides: a blank dark panel of its own in the wall"""
    for s in (-1, 1):
        for u, v in zip(r := rows(zc - h / 2, zc + h / 2), r[1:]): face4(M, "dest", s, xc - w / 2, xc + w / 2, u, v, off=.010)
        for u, v in zip(r := rows(zc - h / 2 - .03, zc + h / 2 + .03), r[1:]): face4(M, "dark", s, xc - w / 2 - .03, xc + w / 2 + .03, u, v, off=-.02)          # and a plate behind it, so that nothing shows along its edges
WIDE, SLIM = .917, .73; P_G, P_S, WW = 1.157, .9825, .55
CARS = {     # doors (centre, width), windows (first centre, pitch, how many), centre of the display; metres from the end nearer car 11, cab cars from the nose
    11: dict(doors=[(21.11, WIDE)], wins=[13.605 + P_G * k for k in range(6)], dest=19.39, cls="green"),
    12: dict(doors=[(8.460, WIDE)], wins=[10.10 + P_S * k for k in range(9)] + [19.55], dest=10.10, panto=(17.18, 1, False)),
    17: dict(doors=[(21.115, SLIM)], wins=[12.8675 + P_S * k for k in range(8)], dest=19.75)}
for k in (13, 14, 15, 16): CARS[k] = dict(doors=[(1.960, SLIM)], wins=[3.33 + P_S * i for i in range(15)], dest=3.33)
CARS[16]["panto"] = (20.5 - 17.18, -1, True)
def layout(no): c = CARS[no]; return c["doors"], [(x - WW / 2, x + WW / 2, *WIN_Z) if x != 19.55 else (19.29, 19.81, 2.10, 2.68) for x in c["wins"]]
def toilets(M, x0, x1, xd=0):
    """Closed rooms at the end of the car, their walls clear of the gangway"""
    for s in (-1, 1): M.quad("lining", A(x0, s * .48, FLOOR), A(x1, s * .48, FLOOR), A(x1, s * .48, 2.98), A(x0, s * .48, 2.98))
    M.quad("floor", A(x0, -.48, FLOOR), A(x1, -.48, FLOOR), A(x1, .48, FLOOR), A(x0, .48, FLOOR)); M.quad("ceiling", A(x0, -.48, 2.98), A(x1, -.48, 2.98), A(x1, .48, 2.98), A(x0, .48, 2.98))
    for s in (-1, 1): M.quad("leaf", A(x0 + .15, s * .475, FLOOR + .02), A(x0 + .75, s * .475, FLOOR + .02), A(x0 + .75, s * .475, 2.75), A(x0 + .15, s * .475, 2.75))
def backing(M, x):
    """A narrow band behind the joint between the nose and the body, so that no light shows through it"""
    P = _G[:BOLT + 1]; q = [(y - .006, z - (.006 if z > 3.3 else 0)) for y, z in P]; q[0] = (0, P[0][1] - .006)
    for s in (-1, 1):
        for (ya, za), (yb, zb) in zip(q, q[1:]): c = [A(x - .03, s * ya, za), A(x + .03, s * ya, za), A(x + .03, s * yb, zb), A(x - .03, s * yb, zb)]; M.quad(mat_at((za + zb) / 2), *(c if s < 0 else c[::-1]))
def nose_gap(b):
    """The raised part of the covers over the leading bogie, as (x, t)"""
    a, c = b - WELL, b + WELL; return Polygon([(a, SURF.nt), (a, FOOT)] + tline(fine([(a + .15, RAISE), (c - .15, RAISE)], .2)[:-1] + [(c - .15, RAISE)], 26, FOOT) + [(c, FOOT), (c, SURF.nt)])
def build_cab(no, lamps):
    M = Mesh(); dl, win = layout(no); L = nose_layers(lamps); b0, b1 = CAB_BOGIES; well = (b0 - WELL, b0 + WELL); x1 = CAB_LEN - ENDX; nw = [w for w in win if w[1] < NOSE_LEN]; bw = [w for w in win if w[0] > NOSE_LEN]; G = nose_gap(b0)
    for s in (-1, 1):
        N.paint(M, L + [(None, nose_hole(w)) for w in nw] + [(None, G), (None, COVER), (None, Polygon(tline(fine(recess(CREW_X, CREW_STEP), .06), 22)))], s); [nose_window(M, s, w) for w in nw]
        X = [well[0]] + [x for x in XS if well[0] < x < well[1]] + [well[1]]; tz = lambda x, z: N.t_of(x, z, 22, FOOT); inn = lambda x, z: A(x, s * (N.at(x, tz(x, z))[1] - .035), z); Z = [RAISE, .5, .7, SKIRT_Z]
        for a, b in zip(X, X[1:]):
            for u, v in zip(Z, Z[1:]): M.quad("under", inn(a, u), inn(b, u), inn(b, v), inn(a, v))
        E = [q for q in split(list(G.exterior.coords)) if q[1] <= FOOT + 1e-6]; E = sorted(E, key=lambda q: (q[0], -q[1] if q[0] < b0 else q[1])); P = [N.at(*q) for q in E]; M.ring_wall("under", [A(p[0], s * p[1], p[2]) for p in P], [A(p[0], s * (p[1] - .035), p[2]) for p in P], closed=False)
    for x in well: p = [N.at(x, t) for t in np.linspace(N.t_of(x, SKIRT_Z, 22, FOOT), FOOT, 8)]; M.holes("under", [(-y, z) for _, y, z in p] + [(y, z) for _, y, z in p[::-1]], [], lambda u, v, x=x: A(x, u, v))
    ya = [N.at(x, N.t_of(x, SKIRT_Z, 22, FOOT))[1] - .03 for x in well]; za = SKIRT_Z - .005; M.quad("under", A(well[0], -ya[0], za), A(well[1], -ya[1], za), A(well[1], ya[1], za), A(well[0], ya[0], za))
    backing(M, NOSE_LEN); coupler_cover(M, L); coupler_room(M); plough(M); cab_inside(M, L); wiper(M); nose_step(M)
    body(M, NOSE_LEN, x1, dl, bw, cab=True); room = (win[0][0] - .45, win[-1][1] + .45); rooms = [room]
    passenger_doors(M, dl, win, NOSE_LEN, x1, rooms); end_wall(M, x1, 1); interior(M, *room, win, CARS[no].get("cls", "std"), pitch=P_G if no == 11 else P_S, seats=(win[0][0] - .2, win[-1][0] - .1))
    bogie(M, b0, True); bogie(M, b1, True); skirt(M, NOSE_LEN, x1, [b1]); dest(M, CARS[no]["dest"])
    return M
def nose_step(M):
    """The folded step below the crew door. The side of the nose has its full width there, so it is built like the others"""
    for s in (-1, 1): step_bay(M, s, CREW_X, CREW_STEP); step_plate(M, s, CREW_X, CREW_STEP)
def build_mid(no):
    M = Mesh(); x0, x1 = ENDX, MID_LEN - ENDX; dl, win = layout(no); c = CARS[no]; body(M, x0, x1, dl, win); main = win[:9] if no == 12 else win
    room = (main[0][0] - .42, main[-1][1] + .42); passenger_doors(M, dl, win, x0, x1, [room]); end_wall(M, x0, -1); end_wall(M, x1, 1); interior(M, *room, win, "std", seats=(main[0][0] - .2, main[-1][0] - .1))
    d0 = dl[0][0] - dl[0][1] / 2 - .3
    if no == 12: toilets(M, 2.6, d0); [M.quad("lining", A(x, -LIN, FLOOR), A(x, LIN, FLOOR), A(x, LIN, 3.0), A(x, -LIN, 3.0)) for x in (19.0, 20.1)]
    else: toilets(M, main[-1][1] + .5, x1 - .05)
    toilets(M, x0 + .05, 2.55 if no == 12 else d0)
    for bc in MID_BOGIES: bogie(M, bc, no != 12)
    skirt(M, x0, x1, MID_BOGIES); a, b = 1.2, 19.3
    if "panto" in c:
        xb, sg, up = c["panto"]; shield(M, 14.82 if sg > 0 else MID_LEN - 14.82, sg); pantograph(M, xb, sg, up)
        if sg > 0: b = xb - 1.0
        else: a = xb + 1.0
    cable(M, a, b)
    if no != 12: cover(M, .5, 1.5)
    if no != 16: cover(M, 19.0, 20.0)
    dest(M, c["dest"]); return M
NAMES = ["car11_e611", "car12_e628", "car13_e625", "car14_e625_100", "car15_e627", "car16_e629", "car17_e621"]
FORMATION = [(f, f[3:5] == "17", CAB_LEN if f[3:5] in ("11", "17") else MID_LEN) for f in NAMES]          # car 11 (Tokyo end) leads with its headlamps on; car 17 is turned round, tail lamps on
def build(name): n = int(name[3:5]); return build_cab(n, "head" if n == 11 else "tail") if n in (11, 17) else build_mid(n)
def plan(name):
    """What the pictures need to know of a car: the pieces of its side walls between the doors, as (start, end, window or None), its doors and windows"""
    n = int(name[3:5]); dl, win = layout(n); cab = n in (11, 17); x0, x1 = (NOSE_LEN, CAB_LEN - ENDX) if cab else (ENDX, MID_LEN - ENDX)
    cuts = [x0] + [v for d, w in sorted(dl) for v in (d - w / 2, d + w / 2)] + [x1]; return [(p, q, next((w for w in win if p < (w[0] + w[1]) / 2 < q), None)) for a, b in zip(cuts[::2], cuts[1::2]) for p, q in stretch(a, b, win)], dl, win
if __name__ == "__main__":
    OUT = sys.argv[1]; only = sys.argv[2:]; os.makedirs(OUT, exist_ok=True); man = []; tot = 0
    for name, flip, ln in FORMATION:
        man.append(dict(file=name, flip=flip, gap=0.0, length=round(ln, 3)))
        if only and name not in only: continue
        n = write_glb(build(name), f"{OUT}/{name}.glb", name, generator="JP Trains 2 builder (E6)"); tot += n; print(name, n, "tris", flush=True)
    print("total", tot); json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
