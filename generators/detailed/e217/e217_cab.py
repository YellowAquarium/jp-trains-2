"""The E217's cab: one smooth surface, curved in plan, upright up to the waist and leaning back above it, with a crisp edge down
each side, soft cheeks into the side walls and a silver cap that runs back over the roof.
Measured on the user's photos: a side view of set Y-47 (profile, cheek, side window, cap, skirt) and a front view of set R-37
(panel, windows, lamps, stripes, skirt). x is the distance behind the front, y to the driver's left, z up; all in final measures."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("e231-1000", "texkit")]
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, box as sbox
from scipy.interpolate import PchipInterpolator as Q
import e231_1000_lowpoly as G
import skirts as T
from lowpoly_kit import MAT, A, rect, rrect, HALF, FLOOR, CEIL_LOOP, XSECT, WIN_R, ZB
S = G.S; taper = S.taper
STR = [(1.41, 1.52, "blue"), (1.52, 1.71, "cream"), (1.71, 1.775, "blue")]

# ---------- shape ----------
XS, XT, XCAP = 0.56, 0.87, 1.65         # side walls start here; the cap turns level here; the cap ends here
YR = 1.27                               # half width between the two edges of the face
_c = Q([.90, 1.05, 1.15, 1.89, 2.29, 2.54, 2.79, 3.04, 3.29, 3.44, 3.54, 3.62], [.135, .128, .120, .100, .113, .144, .195, .288, .420, .538, .667, .783])       # profile in the middle
_r = Q([.90, 1.92, 2.29, 2.54, 2.79, 3.04, 3.29, 3.48, 3.62], [.265, .263, .295, .328, .377, .445, .555, .680, .840])                                         # profile of the edges
def X(y, z): z = min(z, 3.62); a = float(_c(z)); return a + (float(_r(z)) - a) * (y / YR) ** 2
def P(y, z, e=0.0): return A(X(y, z) + e, y, z)
arch = lambda y, top=3.545, drop=0.152: top - drop * (abs(y) / 1.2) ** 2
def _edge():
    """half outline of the face, from the foot up to the middle of the top"""
    low = [(1.205, ZB), (1.215, 1.05), (1.245, 1.25), (1.263, 1.41), (1.27, 1.52), (1.27, 1.71), (1.27, 1.775)] + [(1.27, z) for z in (1.95, 2.12, 2.29, 2.45, 2.62, 2.79, 2.95, 3.10, 3.20)]
    a = [(1.270, 3.325), (1.262, 3.362), (1.232, arch(1.232))]; return low + a + [(y, arch(y)) for y in (1.10, .95, .78, .60, .42, .22, 0.0)]
EDGE = _edge(); NW = [i for i, p in enumerate(EDGE) if abs(p[1] - 3.10) < 1e-9][0]        # up to this one the edge meets the side wall
wall = lambda z: float(np.interp(z, [k for _, k in HALF[:4]], [h for h, _ in HALF[:4]]))
CAP = np.array([(1.475, 3.10), (1.472, 3.20), (1.440, 3.30), (1.34, 3.395), (1.10, 3.482), (.80, 3.560), (.42, 3.620), (0.0, 3.640)])
def _back():
    """for every point of the edge the point behind it where cheek or cap turn straight: (x, y before the taper, z)"""
    out = [(XS, wall(z), z) for _, z in EDGE[:NW + 1]]; E = np.array(EDGE[NW:]); e = np.r_[0, np.cumsum(np.hypot(*np.diff(E, axis=0).T))]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(CAP, axis=0).T))]
    for t in (e / e[-1])[1:]:
        s = t * c[-1]; out.append((XS + (XT - XS) * min(1, t / 0.16) ** 0.8, float(Q(c, CAP[:, 0])(s)), float(Q(c, CAP[:, 1])(s))))
    return out
BACK = _back(); STEPS = (0, .12, .27, .45, .68, 1)
def ring(i, t, s):
    """point i of the edge carried back along cheek or cap; t: 0 at the edge, 1 where it is straight; s: side"""
    y, z = EDGE[i]; F = np.array((X(y, z), y, z)); x, by, bz = BACK[i]; B = np.array((x, by * taper(x), bz)); w = np.clip((i - NW) / 6, 0, 1); k = 0.60 - 0.25 * w
    C = np.array((x - k * (x - F[0]), B[1], B[2])); p = (1 - t) ** 2 * F + 2 * t * (1 - t) * C + t * t * B; return A(p[0], s * p[1], p[2])

# ---------- on the face (y, z) ----------
_g = [(1.25 - .21 + .21 * np.sin(a), 1.90 + .21 - .21 * np.cos(a)) for a in np.linspace(0, np.pi / 2, 7)]
_t = [(1.25, 3.315), (1.246, 3.350), (1.226, arch(1.226) - .004)] + [(y, arch(y)) for y in (1.10, .95, .78, .60, .42, .22, 0.0)]      # its top runs up to the silver cap
GLASS = [(-y, z) for y, z in _g + _t] + [(y, z) for y, z in (_g + _t)[-2::-1]]
def _screen(s):
    q = [(1.21, 2.455), (1.21, 3.275), (1.195, 3.302)] + [(y, arch(y) - .055) for y in (1.10, .95, .75, .55, .42)] + [(.42, 2.455)]; return [(s * y, z) for y, z in q]
SCREENS = [_screen(-1), _screen(1)]; DOORWIN = rrect(-.215, .215, 2.28, 3.08, .05, 3); DOOR_Y, DOOR_Z = .34, (1.05, 3.24)
LAMPS = rrect(-.345, .345, 3.335, 3.505, .035, 2); HEAD = [rrect(c - .088, c + .088, 3.357, 3.483, .035, 2) for c in (-.225, 0, .225)]
NUMBER, DEST = rect(.52, .94, 3.195, 3.32), rect(-1.06, -.56, 3.17, 3.30)      # +y is the viewer's left
STRIPE_Y = .49

GY = [-9] + [s * y for s, L in ((-1, (1.27, 1.12, .98, .82, .65, .45, .22)), (1, (0, .22, .45, .65, .82, 0.98, 1.12, 1.27))) for y in (L if s < 0 else L)] + [9]
GZ = [-9, 1.05, 1.25, 1.52, 1.89, 2.12, 2.29, 2.45, 2.62, 2.79, 2.95, 3.10, 3.20, 3.30, 3.40, 3.48, 9]
def lay(M, mat, shape, f=P):
    """a flat (y, z) shape laid on the curved face, cut along a grid so that it follows the curve"""
    shape = shape if hasattr(shape, "geom_type") else Polygon(shape)
    for a, b in zip(GY, GY[1:]):
        for c, d in zip(GZ, GZ[1:]):
            for g in shapely.get_parts(shape.intersection(sbox(a, c, b, d))):
                if g.geom_type != "Polygon" or g.area < 1e-7: continue
                for t in shapely.constrained_delaunay_triangles(shapely.segmentize(g, 10)).geoms:
                    q = list(t.exterior.coords)[:3]
                    if t.area > 1e-8: M.tri(mat, *(f(*v) for v in (q if t.exterior.is_ccw else q[::-1])))
NOTCH = [(-1.09, ZB), (-1.09, .99), (-1.04, 1.04), (1.04, 1.04), (1.09, .99), (1.09, ZB)]
def front(M, lights):
    L = [(-y, z) for y, z in EDGE] + [(y, z) for y, z in EDGE[-2::-1]]; face = Polygon(L).difference(Polygon([(-1.09, ZB - 1), *NOTCH[1:-1], (1.09, ZB - 1)])); gl = Polygon(GLASS)
    stripes = [(Polygon([(s * STRIPE_Y, STR[0][0]), (s * 2, STR[0][0]), (s * 2, STR[-1][1]), (s * STRIPE_Y, STR[-1][1])]).intersection(face)) for s in (-1, 1)]
    r = 0.035; stripes = [q.intersection(sbox(*sorted((s * STRIPE_Y, s * 9)), 0, 9) if 0 else q) for q, s in zip(stripes, (-1, 1))]
    corner = [Polygon([(s * STRIPE_Y, z), (s * (STRIPE_Y + r), z), (s * (STRIPE_Y + r * .3), z + k * r * .3), (s * STRIPE_Y, z + k * r)]) for s in (-1, 1) for z, k in ((STR[0][0], 1), (STR[-1][1], -1))]
    band = shapely.union_all(stripes).difference(shapely.union_all(corner))
    lay(M, "shell", face.difference(gl).difference(band))
    for a, b, m in STR: lay(M, m, band.intersection(sbox(-9, a, 9, b)))
    g = P                                                                             # the black panel is flush with the face
    lamps, disp = [Polygon(h) for h in HEAD], [Polygon(NUMBER), Polygon(DEST)]; glass = [Polygon(q).difference(shapely.union_all(disp)) for q in SCREENS] + [Polygon(DOORWIN)]
    lay(M, "black", gl.difference(shapely.union_all([*[Polygon(q) for q in SCREENS], Polygon(DOORWIN), *lamps])), g)
    for q in glass: lay(M, "cabgl", q, g)
    for q in disp: lay(M, "led_o", q, g); lay(M, "black", q.buffer(.03, join_style="mitre"), lambda y, z: P(y, z, .03))
    for q in lamps: lay(M, "head" if lights == "head" else "headoff", q, g)
    for s in (-1, 1):                                                                 # wipers: arm from the pivot, blade upright beside the door
        w = lambda y, z: P(y, z, -.012); M.bar("dark", w(s * .81, 2.28), w(s * .46, 2.75), .025, .015); M.bar("dark", w(s * .475, 2.52), w(s * .475, 3.02), .018, .015)
        lay(M, "black", Polygon([(s * .42, 2.45), (s * 1.195, 2.45), (s * 1.195, 2.64), (s * .42, 2.64)]) if s > 0 else Polygon([(-1.195, 2.45), (-.42, 2.45), (-.42, 2.64), (-1.195, 2.64)]), lambda y, z: P(y, z, .10))
    # cheeks and cap
    n = len(EDGE); col = lambda a, b: next((m for u, v, m in STR if u - 1e-6 <= a and b <= v + 1e-6), "shell")
    for s in (-1, 1):
        for i in range(n - 1):
            m = col(EDGE[i][1], EDGE[i + 1][1]) if i < NW else "shell"
            for a, b in zip(STEPS, STEPS[1:]): q = [ring(i, a, s), ring(i + 1, a, s), ring(i + 1, b, s), ring(i, b, s)]; M.quad(m, *(q if s > 0 else q[::-1]))
        for i in range(NW, n - 1):                                                    # straight on: to the stripe's start below the gutter, to the end of the cap above it
            (x0, y0, z0), (x1, y1, z1) = BACK[i], BACK[i + 1]; low = z1 <= ZG + 1e-6
            for u, v in ((None, 1.43), (1.43, XCAP)) if not low else ((None, XTOP),):
                p = lambda x, y, z, e=u: A(x if e is None else e, s * y * taper(x if e is None else e), z); r_ = lambda y, z, e=v: A(e, s * y * taper(e), z); q = [p(x0, y0, z0), p(x1, y1, z1), r_(y1, z1), r_(y0, z0)]; M.quad("shell", *(q if s > 0 else q[::-1]))
        # the step from the cap down to the roof at its rear end, and its lower edge
        for i in range(IG, n - 1):
            (_, y0, z0), (_, y1, z1) = BACK[i], BACK[i + 1]; rz = lambda y: float(np.interp(-y, [-a for a, _ in HALF[3:]], [b for _, b in HALF[3:]])); lo = lambda y, z: min(z, rz(y) - .01)
            q = [A(XCAP, s * y0, z0), A(XCAP, s * y1, z1), A(XCAP, s * y1, lo(y1, z1)), A(XCAP, s * y0, lo(y0, z0))]; M.quad("shell", *(q if s > 0 else q[::-1]))
        (gx, gy, gz) = BACK[IG]
        for u, v in ((gx, 1.43), (1.43, XCAP)): M.quad("shell", *(lambda q: q if s < 0 else q[::-1])([A(u, s * gy * taper(u), gz), A(v, s * gy * taper(v), gz), A(v, s * 1.4765 * taper(v), 3.1815), A(u, s * 1.4765 * taper(u), 3.1815)]))      # down to the gutter
        K_ = [(1.4765, 3.1815), (1.468, 3.205), (1.449, 3.270), (1.316, 3.384), (1.20, 3.422)]           # silver plate on the roof's shoulder behind the cap
        for (y0, z0), (y1, z1), (e0, e1) in zip(K_, K_[1:], ((2.262, 2.26), (2.26, 2.245), (2.245, 2.21), (2.21, 2.18))): M.quad("shell", A(XCAP, s * y0, z0), A(e0, s * y0, z0), A(e1, s * y1, z1), A(XCAP, s * y1, z1))
        (y0, z0), (y1, z1) = K_[-1], (1.18, 3.392); M.quad("shell", A(XCAP, s * y0, z0), A(2.18, s * y0, z0), A(2.18, s * y1, z1), A(XCAP, s * y1, z1))
        for (y0, z0), (y1, z1), (e0, e1) in zip(K_, K_[1:], ((2.262, 2.26), (2.26, 2.245), (2.245, 2.21), (2.21, 2.18))): M.quad("shell", A(e0, s * y0, z0), A(e0, s * (y0 - .022), z0 - .03), A(e1, s * (y1 - .022), z1 - .03), A(e1, s * y1, z1))
    # underside: along the foot of the face with its cut-out, back to the side walls' start
    foot = [(-EDGE[0][0], ZB)] + NOTCH + [(EDGE[0][0], ZB)]
    foot = [p for a, b in zip(foot, foot[1:]) for p in ([a] + ([(y, a[1]) for y in GY if a[0] < y < b[0]] if abs(a[1] - b[1]) < 1e-9 else []))] + [foot[-1]]
    for a, b in zip(foot, foot[1:]): M.quad("dark", P(*a), P(*b), A(XS, *b), A(XS, *a))
    M.fan("dark", [A(XS, y, z) for y, z in NOTCH])
    for s in (-1, 1):
        q = [ring(0, t, s) for t in STEPS]
        for a, b in zip(q, q[1:]): M.quad("dark", a, b, A(XS, s * EDGE[0][0], ZB), A(XS, s * EDGE[0][0], ZB)) if np.linalg.norm(np.cross(b - a, A(XS, s * EDGE[0][0], ZB) - a)) > 1e-7 else None
ZG = 3.20; IG = next(i for i, b in enumerate(BACK) if i > NW and b[2] >= ZG - 1e-6); ZG = BACK[IG][2]; XTOP = 0.918      # gutter: below it the wall with its stripes, which start at XTOP

def step(M):
    """the two boards along the foot of the face, either side of the gangway door"""
    ys = [.49, .62, .78, .94, 1.08, 1.19]; sec = lambda y: [P(y, 1.155, .02), A(X(y, 1.15) - .10, y, 1.145), A(X(y, 1.15) - .115, y, 1.125), A(X(y, 1.15) - .10, y, 1.09), P(y, 1.045, .02)]
    for s in (-1, 1):
        R = [[A(p[0], s * p[1], p[2]) for p in sec(y)] for y in ys]
        for a, b in zip(R, R[1:]):
            for i in range(4): q = [a[i], b[i], b[i + 1], a[i + 1]]; M.quad("shell", *(q if s < 0 else q[::-1]))
        for q in (R[0], R[-1]): M.fan("shell", q)

SK = [(1.08, .155), (1.19, .255), (1.26, .42), (1.30, .70), (1.31, .915)]; IN = [(1.065, .915), (1.05, .62), (1.02, .49), (.94, .44), (.27, .44), (.27, .30)]
def sx(y, z): c = (y / YR) ** 2; a, b = -.03 + .16 * c, .12 + .16 * c; k = np.clip((z - .46) / .14, 0, 1); k = k * k * (3 - 2 * k); return a + (b - a) * k
def skirt(M, t=0.035):
    """silver frame round the open space for the coupler: two uprights, a bar standing further forward, wings along the sides"""
    o = SK + IN; L = o + [(-y, z) for y, z in o[::-1]]; poly = Polygon(L); F = []; zs, ys = [-9, .25, .45, .50, .55, .60, .70, 9], [-9, -1.05, -.8, -.5, -.27, 0, .27, .5, .8, 1.05, 9]
    for a, b in zip(ys, ys[1:]):
        for c, d in zip(zs, zs[1:]):
            for g in shapely.get_parts(poly.intersection(sbox(a, c, b, d))):
                if g.geom_type != "Polygon" or g.area < 1e-7: continue
                for q in shapely.constrained_delaunay_triangles(g).geoms:
                    if q.area > 1e-8: v = list(q.exterior.coords)[:3]; F.append([(sx(*p), *p) for p in (v if q.exterior.is_ccw else v[::-1])])
    C = [p for a, b in zip(SK, SK[1:]) for p in [a] + [(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]), z) for z in zs if a[1] < z < b[1]]] + [SK[-1]]
    w = lambda y, z: (sx(y, z) + .07, y + .022, z); e = lambda y, z: (float(np.interp(z, [.155, .255, .42, .60, .915], [.56, .70, .82, .88, .88])), y + .035, z + (.05 if z < .2 else 0))
    for s in (-1, 1):
        for p, q in zip(C, C[1:]):
            for a, b in ((lambda y, z: (sx(y, z), y, z), w), (w, e)): v = [a(*p), b(*p), b(*q), a(*q)]; F.append([(x, s * y, z) for x, y, z in (v if s > 0 else v[::-1])])
    zo = [z for _, z in C]; yo = [y for y, _ in C]
    def inner(p):
        out = abs(p[1]) > np.interp(p[2], zo, yo) - 1e-6
        if out and p[0] > sx(p[1], p[2]) + .02: return (p[0] + (.4 * t if p[0] < .5 else 0), p[1] - np.sign(p[1]) * t, p[2] + (.3 * t if p[2] < .2 else 0))
        return (p[0] + t, p[1] - (np.sign(p[1]) * .6 * t if out else 0), p[2])
    T._plate(M, "shell", F, inner)

def under_front(M, lights):
    step(M); skirt(M); S.coupler(M, z=.84, x0=-.035)
    for s in (-1, 1):
        M.box("dark", .22, .46, s * .64, s * 1.0, .885, 1.0); M.fan("tail" if lights == "tail" else "tailoff", [A(.215, u, v) for u, v in rrect(*sorted((s * .68, s * .96)), .905, .975, .02, 2)])      # tail lamps, hung in the cut-out
        M.box("equip", .26, .40, s * .40, s * .55, .68, .99); M.box("dark", .42, .50, s * 1.13, s * 1.21, .60, .94)
    M.box("dark", .36, .42, -1.14, 1.14, .62, .68)

def interior(M, XP):
    """clear of the curved face"""
    M.quad("floor", A(.45, -1.30, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(.45, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): k = .955; M.quad("ceiling", A(.72, y0 * k, z0), A(XP, y0, z0), A(XP, y1, z1), A(.72, y1 * k, z1))
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, WIN_R), [(.05, FLOOR), (.75, FLOOR), (.75, 2.95), (.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    for a, b in ((-1.17, -.40), (.40, 1.17)): M.extrude_xz("desk", [(.42, FLOOR), (1.0, FLOOR), (1.0, 2.16), (.70, 2.36), (.42, 2.30)], a, b)
    M.box("dark", 1.10, 1.45, -.95, -.55, FLOOR, 1.62, faces="top"); M.box("seat", 1.39, 1.47, -.95, -.55, 1.62, 2.35)
