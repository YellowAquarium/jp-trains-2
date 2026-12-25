"""The E235's cab, shared by both sub-classes: a flat black front set into a rounded frame. The frame runs round the whole front as one even rim, its
top is a flat lip that stands a little proud of the roof, its foot slopes back under the car, and its corners are true curves. The dots on the lower panel are cut
into the panel itself, so nothing lies on anything else.
x is the distance behind the front, y to the driver's left (the viewer's right is -y), z up, in metres."""
import numpy as np
import shapely
from shapely.geometry import Polygon, MultiPolygon, box as sbox
import skirts as T
from lowpoly_kit import A, HALF, rect, rrect, FLOOR, CEIL_LOOP, XSECT, ZB
XW = .38                                              # the frame ends here on the sides; the stainless body starts
ROOF = 3.62; TOP, FOOT, HALFW = 3.688, 1.148, 1.462       # outline of the frame, seen from the front
UP, LO = (.44, .47), (.53, .57)                       # its corners: width and height of the curve, at the top and at the foot
BAND = .080                                           # width of the rim
PANEL = .045                                          # the black front lies this far behind the rim
Z_CREAM, Z_FOOT = 1.982, 1.382                        # the lower panel: from here down to here
BAR = (3.247, 3.302)                                  # pale bar between the display and the windscreen
SCREEN = (1.322, 2.269, 3.200)                        # windscreen: half width, foot, top
DEST = rect(-.705, .705, 3.316, 3.553); NUMBER = rect(.770, 1.165, 3.045, 3.165)
LAMP = (.873, 1.000, 3.365, 3.484); LAMP_CUT = 3.418   # square lamp units: the headlamp above, the tail lamp below
NOTCH, NOTCH_TOP = .385, 1.112                        # opening for the coupler
wall = lambda z: float(np.interp(z, [b for _, b in HALF[:8]], [a for a, _ in HALF[:8]]))

def _angles():
    """(place, angle) of every column round one half of the frame, from the middle of the foot to the middle of the top"""
    lo = sorted({*np.linspace(0, 90, 9)[1:-1], float(np.degrees(np.arccos((FOOT + LO[1] - Z_FOOT) / (LO[1] - BAND))))}); cz = TOP - UP[1]
    up = sorted({*np.linspace(0, 90, 11)[1:-1], *(float(np.degrees(np.arcsin((z - cz) / (UP[1] - BAND)))) for z in BAR)})
    thin = lambda q, keep: [a for i, a in enumerate(q) if a in keep or all(abs(a - b) > 3.2 for b in keep)]
    keep = [lo_ for lo_ in lo if abs(lo_ - np.degrees(np.arccos((FOOT + LO[1] - Z_FOOT) / (LO[1] - BAND)))) < 1e-6]; lo = thin(lo, keep); k2 = [float(np.degrees(np.arcsin((z - cz) / (UP[1] - BAND)))) for z in BAR] + [float(np.degrees(np.arcsin((z - cz) / UP[1]))) for z in (3.372, 3.400, 3.426)]; up = thin(sorted({*up, *k2}), k2)      # and where the body's edge turns from side to roof
    return lo, up
LOW, UPP = _angles()
def outline(d=0.0):
    """the frame's outline, d inside its outer edge: one point per column"""
    w, zt, zb = HALFW - d, TOP - d, FOOT + d; yl, zl, yu, zu = HALFW - LO[0], FOOT + LO[1], HALFW - UP[0], TOP - UP[1]; r = np.radians
    P = [(y, zb) for y in (0., .2, NOTCH, .66, yl)] + [(yl + (LO[0] - d) * np.sin(r(a)), zl - (LO[1] - d) * np.cos(r(a))) for a in LOW] + [(w, z) for z in (zl, Z_CREAM, 2.60, zu)]
    return P + [(yu + (UP[0] - d) * np.cos(r(a)), zu + (UP[1] - d) * np.sin(r(a))) for a in UPP] + [(y, zt) for y in (yu, .70, .35, 0.)]
N = len(outline()); FLATLOW = 5; SIDE0 = FLATLOW + len(LOW); SIDE1 = SIDE0 + 3                  # columns: foot, lower corner, side, upper corner, top

def _rear():
    """where each column meets the body: under the foot, round the lower corner, up the side and over the top, which stays level to its
    rear edge and ends there in line with the sides, 7 cm above the roof"""
    O = outline(); yl = O[FLATLOW - 1][0]; R = [(.150, y, ZB) for y, _ in O[:FLATLOW - 1]]; yb = wall(ZB); n = len(LOW); R.append((.156, yl, ZB))
    for i in range(1, n + 1):                                # half of the corner lies in the foot's edge, half on the side
        t = i / 4
        if t <= 1: a = t * np.pi / 2; R.append((XW - (XW - .156) * np.cos(a) ** 1.0, yl + (yb - yl) * np.sin(a), ZB))
        else: z = ZB + (O[SIDE0][1] - ZB) * ((i - 4) / (n - 3)) ** 1.15; R.append((XW, wall(z), z))
    R += [(XW, wall(z), z) for _, z in O[SIDE0:SIDE1 + 1]]
    # the top runs straight back with the outline that it has at the front, and meets the body's corner in one line
    cy, cz = HALF[7]; k = min((i for i in range(SIDE1 + 1, N - 4) if O[i][1] > cz + .04), key=lambda i: (cy - O[i][0]) / (O[i][1] - cz)); ty, tz = O[k]
    for y, z in O[SIDE1 + 1:]:
        e = max(y, cy if z <= cz else cy + (ty - cy) * (z - cz) / (tz - cz) if z < tz else y, float(np.interp(z, [b for _, b in HALF[7:]], [a for a, _ in HALF[7:]])) if z < 3.45 else y); R.append((XW, e, z))
    return R
REAR = _rear()
lean = lambda z: .014 * float(np.clip((z - 2.2) / 1.2, 0, 1))      # the front leans back a touch towards the top
EDGE = ((.080, .012), (.066, .002), (.034, 0.), (.016, .006), (.005, .018), (0., .036))          # section of the rim: distance inside the outline, distance behind the front

def cheek(i, t):
    """a point of the frame behind the rim: column i, t from the rim (0) to the body (1)"""
    y, z = outline(EDGE[-1][0])[i]; F, B = A(EDGE[-1][1] + lean(z), y, z), A(*REAR[i]); g = np.radians(LOW[i - FLATLOW]) if FLATLOW <= i < SIDE0 else 0.0
    C = (F + B) / 2 + .045 * np.sin(2 * g) * A(-.25, np.sin(g), -np.cos(g)); return (1 - t) ** 2 * F + 2 * t * (1 - t) * C + t * t * B      # fuller round the lower corners, straight elsewhere
STEPS = (0, .25, .5, .75, 1)
def cheek_shade():
    """{point: normal} over the frame behind the rim, taken from the surface itself, so that it shades as one soft shape round the lower corners"""
    G = np.array([[cheek(i, t) for t in STEPS] for i in range(N)]); d = np.zeros((2,) + G.shape)
    for i in range(N):
        a, b = max(i - 1, 0), min(i + 1, N - 1); u, v = G[i] - G[a], G[b] - G[i]; lu, lv = (np.linalg.norm(q, axis=-1, keepdims=True) + 1e-9 for q in (u, v)); d[0, i] = u / lu * lv + v / lv * lu     # even through unequal steps
    d[1] = np.gradient(G, axis=1); n = np.cross(d[0], d[1]); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; mid = A(.6, 0, 2.3); out = {}
    for i in range(N):
        for j in range(5):
            p, q = G[i, j], n[i, j]; q = q if q @ (p - mid) > 0 else -q
            if i in (0, N - 1): q = q * np.abs(np.sign(A(1, 0, 1))); q /= np.linalg.norm(q)
            for s in (1, -1): m = A(1, s, 1); out[tuple(np.round(p * m, 4))] = q * m
    return out
def _rim(M, mat):
    loops = [[A(x + lean(z), y, z) for y, z in outline(d)] for d, x in EDGE]; back = [A(*p) for p in REAR]; O = loops[-1]
    def q(m, a, b, c, d):
        for s in (1, -1): f = lambda p: A(p[0], s * p[1], p[2]); M.quad(m, *([f(a), f(b), f(c), f(d)] if s > 0 else [f(d), f(c), f(b), f(a)]))
    for P, Q in zip(loops, loops[1:]):
        for i in range(N - 1): q(mat, P[i], Q[i], Q[i + 1], P[i + 1])
    at = cheek
    cut = lambda i: O[i] + (back[i] - O[i]) * (O[i][2] - NOTCH_TOP) / (O[i][2] - back[i][2])
    for i in range(N - 1):
        if i < 2:                                            # over the coupler the foot stops at the opening
            q(mat, O[i], cut(i), cut(i + 1), O[i + 1]); q("dark", cut(i), A(XW - .02, O[i][1], NOTCH_TOP), A(XW - .02, O[i + 1][1], NOTCH_TOP), cut(i + 1))
            q("dark", A(XW - .02, O[i][1], NOTCH_TOP), A(XW - .02, O[i][1], ZB), A(XW - .02, O[i + 1][1], ZB), A(XW - .02, O[i + 1][1], NOTCH_TOP)); continue
        ts = (0, .25, .5, .75, 1) if FLATLOW - 2 < i < SIDE0 + 1 else (0, 1)
        for a, b in zip(ts, ts[1:]): q(mat, at(i, a), at(i, b), at(i + 1, b), at(i + 1, a))
    c = cut(2); q("dark", c, back[2], A(XW - .02, NOTCH, ZB), A(XW - .02, NOTCH, NOTCH_TOP))
    # the top's rear edge: a wall of the same colour straight down to the roof
    r = lambda y: float(np.interp(-y, [-a for a, _ in HALF[7:]], [b for _, b in HALF[7:]]))
    for i in range(SIDE1, N - 1):
        a, b = REAR[i], REAR[i + 1]
        if max(a[2] - r(a[1]), b[2] - r(b[1])) > .002: q(mat, A(*a), A(XW, a[1], min(a[2], r(a[1]) - .008)), A(XW, b[1], min(b[2], r(b[1]) - .008)), A(*b))
    for (y0, z0), (y1, z1) in zip(HALF[:9], HALF[1:9]): q("dark", A(XW + .002, y0 - .0006, z0), A(XW + .002, y0 - .030, z0), A(XW + .002, y1 - .030, z1), A(XW + .002, y1 - .0006, z1))      # closes the joint to the body
    # sheet that closes the cab underneath
    foot = [(x, y) for x, y, z in REAR if abs(z - ZB) < 1e-9 and y >= NOTCH - 1e-9]
    for s in (1, -1): M.holes("dark", [(XW - .02, s * NOTCH)] + [(x, s * y) for x, y in foot] + [(XW, s * foot[-1][1]), (XW, s * NOTCH)], [], lambda x, y: A(x, y, ZB))

def _tris(shape):
    for g in shapely.get_parts(shape):
        if g.geom_type != "Polygon" or g.area < 1e-8: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            if t.area > 1e-10: q = list(t.exterior.coords)[:3]; yield q if t.exterior.is_ccw else q[::-1]

def dots(rows=16, top=1.916, pitch=.0670, step=.0330):
    """the fade on the lower panel: squares that grow from row to row until they meet like a chess board, and below that the gaps between them, shrinking.
    Returns (squares of the frame's colour, squares left open in it, height where the two change places)"""
    small, holes = [], []; half = rows // 2
    for k in range(rows):
        z = top - step * (k + .5); d = k if k < half else rows - 1 - k; s = .0055 + (step - .0055) * (d / (half - 1)) ** .85
        for u in np.arange(-22, 23) * pitch + ((k + (k >= half)) % 2) * pitch / 2: (small if k < half else holes).append(sbox(u - s / 2, z - s / 2, u + s / 2, z + s / 2))
    return MultiPolygon(small), MultiPolygon(holes), top - step * half

def front(M, lights, base, frame="frame"):
    """base: colour of the lower panel at its top; the dots and the foot of the panel have the frame's"""
    _rim(M, frame); I = outline(BAND); P = lambda y, z, e=0.0: A(PANEL + lean(z) + e, y, z)
    face = Polygon([(-y, z) for y, z in I] + [(y, z) for y, z in I[-2::-1]]); up = face.intersection(sbox(-9, Z_FOOT, 9, 9))
    inner = lambda i, z=None: A(EDGE[0][1] + lean(I[i][1]), *I[i])
    k0 = min(range(N), key=lambda i: abs(I[i][1] - Z_FOOT) + (i < FLATLOW)); deep = PANEL + .030                    # column where the rim meets the panel's foot
    for s in (1, -1):
        f = lambda *p: M.quad(p[0], *([A(v[0], s * v[1], v[2]) for v in (p[1:] if s > 0 else p[:0:-1])]))
        for i in range(k0, N - 1): f(frame, inner(i), inner(i + 1), P(*I[i + 1]), P(*I[i]))
        # the hollow between the panel's foot and the rim, and the ledge over it
        col = lambda i: [inner(i)] + [A(x, I[i][0], I[i][1] + (Z_FOOT - I[i][1]) * t) for t, x in ((.12, .026), (.35, .046), (.65, .066), (1., deep))]
        for i in range(k0):
            a, b = col(i), col(i + 1)
            for j in range(4):
                if i + 1 == k0: b = [inner(k0)] + [A(x, *I[k0]) for x in (.026, .046, .066, deep)]
                f(frame, a[j], b[j], b[j + 1], a[j + 1])
            f(frame, A(deep, I[i][0], Z_FOOT), A(deep, I[i + 1][0], Z_FOOT), P(I[i + 1][0], Z_FOOT), P(I[i][0], Z_FOOT))
    M.box("dark", EDGE[2][1] - .001, .012, -.085, .085, FOOT + .010, FOOT + .028)                                           # slot in the rim over the coupler
    # what lies in the panel: later entries cover the earlier ones
    dot, open_, mid = dots(); lower = up.intersection(sbox(-9, 0, 9, Z_CREAM)); w, z0, z1 = SCREEN; glass = sbox(-w, z0, w, z1)
    L = [("fface", up), ("fgrey", up.intersection(sbox(-9, BAR[0], 9, BAR[1]))), (base, lower), (frame, lower.intersection(sbox(-9, 0, 9, mid)).difference(open_)), (frame, lower.intersection(dot)), ("cabgl", glass)]
    L += [("led_o", Polygon(q)) for q in (DEST, NUMBER)]
    for s in (-1, 1):
        a, b, c, d = LAMP; q = lambda u, v: sbox(min(s * a, s * b), u, max(s * a, s * b), v); L += [("tail" if lights == "tail" else "tailoff", q(c, LAMP_CUT - .004)), ("head" if lights == "head" else "headoff", q(LAMP_CUT + .004, d))]
    left = up; out = []
    for m, g in reversed(L): out.append((m, shapely.intersection(g, left, grid_size=1e-6))); left = shapely.difference(left, g, grid_size=1e-6)
    for m, g in out:
        for t in _tris(g): M.tri(m, *(P(*v) for v in t))
    for q in (DEST, NUMBER): M.fan("black", [P(y, z, .03) for y, z in Polygon(q).buffer(.02, join_style="mitre").exterior.coords[:-1]])
    b = lambda u, z: P(-u, z, -.014)                          # wipers (u to the viewer's right) with their arms, and the slot under the windscreen
    for (u0, v0), (u1, v1), t in (((-.725, 2.318), (-.190, 2.324), .020), ((-.36, 2.318), (.215, 2.120), .026), ((-.115, 2.338), (.415, 2.334), .020), ((.25, 2.334), (.820, 2.124), .026), ((.930, 2.120), (1.262, 2.680), .026), ((1.262, 2.560), (1.276, 2.900), .020)): M.bar("dark", b(u0, v0), b(u1, v1), t, .014)

# ---- under the front
SK_Z = (.197, .300, .400, .480, .672); SK_X = (.075, -.020, -.062, -.066, .030)         # the skirt leans: how far its front lies from the frame's, by height
SK_X0 = lambda z: float(np.interp(z, SK_Z, SK_X))
def skirt(M, mat="skirt", back=.88, taper=.93, turn=.17, t=.035):
    """one bent plate with a notch for the coupler, slanted corners and wings along the sides, open behind"""
    side = [(1.08, .197), (1.295, .375), (1.295, .672)]; ys = lambda z: float(np.interp(z, [.197, .375, .672], [1.08, 1.295, 1.295])); inn = [(.735, .672), (.475, .492)]
    O = Polygon([(-y, z) for y, z in side[::-1]] + side + inn + [(-y, z) for y, z in inn[::-1]]); lev = sorted({*SK_Z, .375, .492}); F = []; f = lambda y, z: (SK_X0(z), y * taper, z)
    for a, b in zip(lev, lev[1:]):
        for g in shapely.get_parts(O.intersection(sbox(-9, a, 9, b))):
            if g.geom_type != "Polygon": continue
            q = [(round(y, 6), round(z, 6)) for y, z in g.exterior.coords[:-1]]; F.append([f(*p) for p in (q if g.exterior.is_ccw else q[::-1])])
        for s in (-1, 1):
            c = [(SK_X0(a), ys(a) * taper, a), (SK_X0(a) + turn, ys(a), a), (SK_X0(b) + turn, ys(b), b), (SK_X0(b), ys(b) * taper, b)]; w = [c[1], (back, ys(a), a), (back, ys(b), b), c[2]]
            for q in (c, w): F.append([(x, s * y, z) for x, y, z in (q if s > 0 else q[::-1])])
    def inner(p):
        if p[0] > SK_X0(p[2]) + 1e-6: return (p[0] + (.6 * t if p[0] < SK_X0(p[2]) + turn + 1e-6 else 0), p[1] - np.sign(p[1]) * t, p[2])
        return (p[0] + t, p[1] - (np.sign(p[1]) * .7 * t if abs(p[1]) > ys(p[2]) * taper - 1e-6 else 0), p[2])
    T._plate(M, mat, F, inner)
def under_front(M):
    skirt(M)
    T.coupler(M, z=.875, x0=-.13, box=False)
    for s in (-1, 1):
        M.box("equip2", .10, .30, s * .47, s * .60, .60, ZB + .01); M.box("equip2", .08, .26, s * .34, s * .64, .535, .62)      # hangers beside the coupler and the feet of the cross beam
        M.box("dark", .16, .24, s * .80, s * .86, .45, ZB + .01); M.box("dark", .10, .24, s * .80, s * .86, .45, .50); M.box("dark", .70, .78, s * 1.185, s * 1.255, .50, ZB + .01)      # brackets that carry the skirt
        M.box("dark", .30, .36, s * 1.00, s * 1.05, .62, ZB + .01)
    M.box("equip2", .12, .22, -.40, .40, .625, .69)

def interior(M, XP):
    M.quad("floor", A(.16, -1.27, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(.16, 1.27, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.36, y0 * .97, z0), A(XP, y0, z0), A(XP, y1, z1), A(.36, y1 * .97, z1))
    I = outline(BAND + .004); e = lambda s, i, x: A(x, s * I[i][0], I[i][1]) if x < .2 else A(XW - .01, s * (REAR[i][1] - .05), REAR[i][2] - .06)
    for s in (1, -1):                                        # lining behind the frame, seen through the windscreen
        for i in range(SIDE0 + 1, N - 1): M.quad("lining", *[e(s, i, PANEL + .035), e(s, i + 1, PANEL + .035), e(s, i + 1, XW + .02), e(s, i, XW + .02)][::s])
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, .13), [(.05, FLOOR), (.75, FLOOR), (.75, 2.95), (.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    M.extrude_xz("desk", [(.16, FLOOR), (.85, FLOOR), (.85, 2.08), (.60, 2.26), (.16, 2.22)], -1.10, 1.10)
    M.box("dark", .95, 1.30, -.85, -.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.24, 1.32, -.85, -.45, 1.62, 2.35)
