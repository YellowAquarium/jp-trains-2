"""The Keikyu New 1000's cab: one smooth red shell with a gently bowed front, the glass half in black with the emergency door at the viewer's left,
a white band with the lettering "1000", a red cap that rounds over into the roof, and a light grey skirt with open space behind it."""
import numpy as np
import shapely
from scipy.interpolate import PchipInterpolator as Q, CubicSpline
from shapely.geometry import Polygon, box as sbox
import soft_cab, skirts
from lowpoly_kit import A, HALF, FLAT, rect, rrect, FLOOR, CEIL_LOOP, XSECT, WIN_R, LIN
XW, XR, FOOT = 1.004, 1.230, .950                   # the red shell ends at XW, the roof has its full width from XR; lower edge of the shell
ZW, ZL = 1.938, 1.541                               # upper and lower edge of the white band
# outline of the front: point on the front (y, z), and where it ends up on the side wall or the roof (y, z)
SIDE = [(1.247, z) for z in (FOOT, 1.10, 1.30, ZL, 1.74, ZW)] + [(1.262, 2.05), (1.282, 2.20), (1.296, 2.35), (1.303, 2.50), (1.304, 2.65), (1.299, 2.80), (1.287, 2.94), (1.272, 3.06), (1.257, 3.135)]
_top = [(1.257, 3.135, FLAT, 3.135), (1.231, 3.215, 1.382, 3.225), (1.187, 3.280, 1.338, 3.315), (1.112, 3.330, 1.250, 3.410), (.970, 3.363, 1.075, 3.508), (.800, 3.386, .870, 3.557), (.620, 3.405, .660, 3.592), (.310, 3.426, .330, 3.628), (0., 3.432, 0., 3.640)]
def _even(P, n):
    """n points along a smooth curve through P, closest together where it bends most"""
    P = np.array(P); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T) ** .5)]; f = CubicSpline(t, P, bc_type=((1, (P[1] - P[0]) / t[1]), (1, (P[-1] - P[-2]) / (t[-1] - t[-2])))); u = np.linspace(0, t[-1], 400); q = f(u); d = np.diff(q[:, :2], axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); w = np.r_[0, np.cumsum(np.hypot(*d.T) / 1.6 + np.r_[0, abs(np.diff(a))])]
    return [tuple(map(float, f(v))) for v in np.interp(np.linspace(0, w[-1], n), w, u)]
TOP = _even(_top, 15)[1:]; TOP[-1] = (0., 3.432, 0., 3.640)
class Cab(soft_cab.Cab):
    def __init__(s):
        s.nw = len(SIDE) - 1; s.edge = SIDE + [(a, b) for a, b, _, _ in TOP]; s.xs, s.xt, s.xw, s.k, s.steps = .83, .94, XW, (.88, .90), (0, .07, .16, .26, .38, .52, .67, .83, 1)
        n = len(TOP); s.back = [(s.xs, FLAT, z) for _, z in SIDE] + [(s.xs + (s.xt - s.xs) * min(1., (i + 1) / 4), y, z) for i, (_, _, y, z) in enumerate(TOP)]
        s._m = Q([.90, 1.10, 1.30, 1.60, 1.94, 2.35, 2.80, 3.20, 3.45], [.362, .342, .323, .309, .317, .374, .452, .522, .566]); s._c = lambda z: 0.; s.yr = 1.247; s.zr = (.90, 3.45)
        g = [a for a, *_ in TOP[1:-1]]; s.gy = sorted({-9., 9., 0., *g, *(-y for y in g)}); s.gz = [-9] + [z for _, z in s.edge] + [9]
        s.outline = Polygon([(-y, z) for y, z in s.edge] + [(y, z) for y, z in s.edge[-2::-1]])
    def X(s, y, z): return float(s._m(min(max(z, s.zr[0]), s.zr[1]))) + .149 * (abs(y) / 1.2) ** 2.2
C = Cab(); X, P = C.X, C.P

# --- glass, display, lamps, white band (y is to the viewer's left)
SCREEN, DOORWIN = [(-1.280, 3.005), (.352, 2.992), (.355, 2.084), (-1.236, 2.090)][::-1], [(1.182, 2.090), (1.177, 2.943), (.506, 2.958), (.522, 2.094)][::-1]
SCREEN, DOORWIN = [Polygon(q).buffer(-.03).buffer(.03, quad_segs=3) for q in (SCREEN, DOORWIN)]
DEST = [rrect(a, b, 3.076, 3.320, .022, 2) for a, b in ((.546, .852), (.046, .362), (-.842, -.148))]
HEAD = [rrect(*sorted((s * .972, s * 1.189)), 3.068, 3.238, .034, 3) for s in (-1, 1)]
LAMP = [rrect(*sorted((s * .671, s * 1.117)), 1.202, 1.436, .104, 6) for s in (-1, 1)]
TAIL = [rrect(*sorted((s * .760, s * .925)), 1.258, 1.380, .018, 2) for s in (-1, 1)]; SIDELT = [rrect(*sorted((s * .993, s * 1.063)), 1.260, 1.376, .008, 1) for s in (-1, 1)]
_e = [(1.247, ZW), (1.237, 1.862), (1.222, 1.790), (1.206, 1.735), (1.189, 1.684), (1.170, 1.640), (1.148, 1.606), (1.121, 1.579), (1.088, 1.559), (1.050, 1.547), (1.005, ZL)]
BAND = Polygon([(-y, z) for y, z in _e] + [(y, z) for y, z in _e[::-1]])
# lettering "1000": the nought is the same turned round, so half of it is enough
_o = [(.0564, .1211), (.0314, .1188), (.0106, .1133), (-.0099, .1040), (-.0313, .0897), (-.0520, .0705), (-.0720, .0453), (-.0900, .0152), (-.1038, -.0175), (-.1131, -.0495), (-.1156, -.0676), (-.1148, -.0808), (-.1122, -.0907), (-.1085, -.0984), (-.1033, -.1050), (-.0969, -.1106), (-.0875, -.1156), (-.0756, -.1192)]
_i = [(.0445, .1050), (.0501, .1041), (.0540, .1024), (.0570, .0996), (.0597, .0953), (.0612, .0896), (.0608, .0803), (.0526, .0570), (.0353, .0137), (.0130, -.0345), (-.0092, -.0764), (-.0220, -.0938), (-.0302, -.1005), (-.0378, -.1040)]
turn = lambda q: q + [(-a, -b) for a, b in q]
NUM = [Polygon([(-(.200 + a / 1000), 1.900 - b / 1000) for a, b in ((175, 43), (222, 43), (121, 276), (57, 276), (123, 123), (73, 123))])] + [Polygon([(-(u + a), 1.741 + b) for a, b in turn(_o)], [[(-(u + a), 1.741 + b) for a, b in turn(_i)]]) for u in (.533, .773, 1.013)]
NOTCH = [(-.343, FOOT), (-.343, 1.012), (-.333, 1.036), (-.309, 1.046), (.309, 1.046), (.333, 1.036), (.343, 1.012), (.343, FOOT)]                    # opening for the coupler
def front(M, lights):
    F = C.outline.difference(Polygon([(NOTCH[0][0], FOOT - 1), *NOTCH[1:-1], (NOTCH[-1][0], FOOT - 1)])); lit = lights == "head"
    C.paint(M, [("kqred", F), ("black", sbox(-9, ZW, 9, 9)), ("kqwhite", BAND)] + [("black", q) for q in NUM + LAMP] + [("cabgl", SCREEN), ("cabgl", DOORWIN)] + [("led_o", q) for q in DEST]
            + [("tailoff" if lit else "tail", q) for q in TAIL] + [("lamp", q) for q in SIDELT] + [("head" if lit else "headoff", q) for q in HEAD], F)
    C.cheeks(M, lambda a, b, roof: "kqred"); C.under(M, NOTCH); M.quad("dark", A(XW, -FLAT, FOOT), A(XW, FLAT, FOOT), A(XW, FLAT, HALF[0][1]), A(XW, -FLAT, HALF[0][1]))
    q = [(FLAT, HALF[3][1])] + [(y, z) for _, _, y, z in TOP if z > 3.30]; H = HALF[3:]; arc = lambda L: (lambda d: d / d[-1])(np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(L), axis=0).T))]); u, v = arc(q), arc(H)
    low = [(FLAT, SIDE[-1][1])] + [(y, z) for _, _, y, z in TOP if z <= 3.30] + [q[1]]
    for s in (-1, 1):                                                              # the edge of the roof draws in to meet the red shell
        i = j = 0; tri = lambda m, a, b, c: M.tri(m, *((a, b, c) if s > 0 else (a, c, b))); f = lambda x, p: A(x, s * p[0], p[1]); m = lambda: "stain" if j < 3 else "roof"
        while i < len(q) - 1 or j < len(H) - 1:
            if j == len(H) - 1 or i < len(q) - 1 and u[i + 1] <= v[j + 1]: tri(m() if j < len(H) - 1 else "roof", f(XW, q[i]), f(XR, H[j]), f(XW, q[i + 1])); i += 1
            else: tri(m(), f(XW, q[i]), f(XR, H[j]), f(XR, H[j + 1])); j += 1
        for a, b in zip(low, low[1:]): 
            if abs(a[0] - FLAT) + abs(b[0] - FLAT) > 1e-9: tri("gutter", f(XW, q[0]), f(XW, b), f(XW, a))
    w = lambda y, z: P(y, z, -.022)                                                # wipers
    for a, b, t in (((.872, 1.975), (1.186, 2.372), .018), ((.845, 1.990), (1.160, 2.388), .018), ((1.164, 2.618), (1.180, 2.140), .022), ((-.254, 1.987), (-.870, 2.128), .026), ((-.686, 2.133), (-1.214, 2.103), .022)): M.bar("dark", w(*a), w(*b), t, .014)

# --- skirt: a bowed plate that rounds back into a wing on each side, its lower corners cut off
plate = lambda y, z: .425 + .115 * (abs(y) / 1.11) ** 2.2 + .12 * max(0., .80 - z)
YF, ZT = 1.015, .928                                                               # the plate starts to round back here; its upper edge
OPEN = [(.632, ZT), (.632, .455), (.626, .415), (.608, .378), (.580, .352), (.545, .339), (.500, .335)]
def _corner(z, u):
    """plan of the rounded corner at height z, u from 0 on the front to 1 at the rear edge"""
    yw, xr = float(np.interp(z, [.18, .34, .92], [1.180, 1.212, 1.285])), float(np.interp(z, [.18, .35, .92], [.80, .895, .965])); p0 = np.array((plate(YF, z), YF)); p2 = np.array((xr, yw)); c = np.array((p0[0] + .055, yw - .004)); p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * c + u * u * p2; return tuple(p)
def skirt(M, mat="skirt", t=.028):
    sh = Polygon([(0, .184), (YF, .184), (YF, ZT)] + OPEN + [(0, .335)]); I = {}; F = []; key = lambda p: tuple(np.round(p, 5))
    def put(q, w):
        F.append(q)
        for p, v in zip(q, w): I.setdefault(key(p), v)
    Z = [.184, .335, .455, .62, .78, ZT]; gz = [-9] + Z[1:-1] + [9]; gy = [-9, .25, .50, .632, .76, .89, 9]
    for a, b in zip(gy, gy[1:]):
        for c, d in zip(gz, gz[1:]):
            for g in shapely.get_parts(sh.intersection(sbox(a, c, b, d))):
                if g.geom_type != "Polygon" or g.area < 1e-7: continue
                for q in shapely.constrained_delaunay_triangles(g).geoms:
                    if q.area < 1e-8: continue
                    q_ = list(q.exterior.coords)[:3]; q_ = q_ if q.exterior.is_ccw else q_[::-1]; put([(plate(y, z), y, z) for y, z in q_], [(plate(y, z) + t, y, z) for y, z in q_])
    U = (0, .12, .25, .38, .52, .68, .84, 1.); low = lambda u: .184 + .165 * (1 - (1 - u) ** 2)                          # lower edge, rising round the corner
    lev = lambda u: [low(u) if z < low(u) or i == 0 else z for i, z in enumerate(Z)]
    f = lambda z, u: (*_corner(z, u), z)
    def n(p, u): e = np.array(_corner(p[2], min(u + .02, 1))) - np.array(_corner(p[2], max(u - .02, 0))); e = e / np.hypot(*e); return (p[0] + t * e[1], p[1] - t * e[0], p[2])
    for u, v in zip(U, U[1:]):
        a, b = lev(u), lev(v)
        for i in range(len(Z) - 1):
            q = [f(a[i], u), f(b[i], v), f(b[i + 1], v), f(a[i + 1], u)]; w = [n(q[0], u), n(q[1], v), n(q[2], v), n(q[3], u)]
            for k in ((0, 1, 2), (0, 2, 3)):
                p = np.array([q[j] for j in k])
                if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-7: put([q[j] for j in k], [w[j] for j in k])
    for s in (1, -1):
        m = lambda p: (p[0], s * p[1], p[2]); skirts._plate(M, mat, [[m(p) for p in (q if s < 0 else q[::-1])] for q in F], lambda p: m(I[key(m(p))]))
def coupler(M):
    x0, x1 = 0., .15; O = [(-.160, .740), (-.040, .740), (-.030, .722), (.030, .722), (.040, .740), (.160, .740), (.160, 1.030), (.045, 1.030), (.030, 1.054), (-.030, 1.054), (-.045, 1.030), (-.160, 1.030)]; C_ = rect(-.125, .030, .815, .960)
    M.holes("coupler", O, [C_], lambda u, v: A(x0, u, v)); M.ring_wall("coupler", [A(x0, *p) for p in O], [A(x1, *p) for p in O]); M.fan("coupler", [A(x1, *p) for p in O])
    M.ring_wall("dark", [A(x0, *p) for p in C_], [A(x0 + .09, *p) for p in C_]); M.fan("black", [A(x0 + .09, *p) for p in C_])
    c = [A(x0, y, v) for y, v in ((.042, .825), (.125, .825), (.125, .950), (.042, .950))]; d = [A(x0 - .07, y, v) for y, v in ((.055, .860), (.090, .860), (.090, .915), (.055, .915))]; M.ring_wall("carrier", c, d); M.fan("carrier", d)
    for y in (-.080, .080): M.prism("black", "x", y, 1.000, .022, x0 - .004, x0 + .01, n=8)
    for z in (1.012, .764): M.prism("black", "x", 0., z, .024, x0 - .004, x0 + .01, n=8)
    M.box("dark", x1 - .005, .62, -.085, .085, .80, .95); M.box("dark", .62, 1.35, -.26, .26, .76, 1.00)
def under_front(M):
    skirt(M); coupler(M)
    M.box("carrier", .420, .475, -.575, .575, .618, .680)                                                           # bar across the opening, with the spring boxes on it
    for s in (-1, 1):
        y = s * .502; M.box("carrier", .440, .560, y - .054, y + .054, .700, FOOT + .01); O = rrect(y - .026, y + .026, .768, .888, .024, 3); M.fan("black", [A(.436, a, b) for a, b in O])
        for z in (.796, .822, .848): M.box("equip2", .428, .437, y - .022, y + .022, z, z + .010)
        M.box("dark", .505, .575, s * .660, s * .715, .74, FOOT + .01); M.box("dark", .63, .70, s * .93, s * 1.00, .58, FOOT + .01)                       # brackets that carry the skirt
        M.box("dark", .10, .44, s * .155, s * .200, .640, .690)
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False); r = lambda y, q=.088: [A(.060 + q * np.cos(t), y, .546 + q * np.sin(t)) for t in a]               # white roll under the coupler, its arms and the step beside it
    M.ring_wall("roll", r(-.212), r(.212)); M.fan("roll", r(-.212)); M.fan("roll", r(.212)); M.box("roll", -.025, .140, -.212, .212, .448, .466)
    for y in (-.225, .225): M.box("dark", .04, .09, y - .012, y + .012, .50, .70)
    M.box("roll", .02, .05, -.330, -.245, .470, .575); M.box("dark", .045, .43, -.30, -.27, .555, .625); M.box("dark", .05, .10, -.30, .235, .690, .735)

def interior(M, XP):
    w = LIN - .06; M.quad("floor", A(.52, -1.16, FLOOR), A(XP, -w, FLOOR), A(XP, w, FLOOR), A(.52, 1.16, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.80, y0 * .95, z0), A(XP, y0, z0), A(XP, y1, z1), A(.80, y1 * .95, z1))
    for s in (-1, 1):                                                              # inside of the shell beside the front windows
        for z, v in zip((1.40, 2.0, 2.6), (2.0, 2.6, 3.02)): M.quad("lining", A(X(1.225, z) + .02, s * 1.225, z), A(.90, s * LIN, z), A(.90, s * LIN, v), A(X(1.225, v) + .02, s * 1.225, v))
        M.quad("lining", A(.90, s * LIN, 1.40), A(1.07, s * LIN, 1.40), A(1.07, s * LIN, 3.02), A(.90, s * LIN, 3.02))
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, WIN_R), [(.05, FLOOR), (.75, FLOOR), (.75, 2.93), (.05, 2.93)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    M.extrude_xz("desk", [(.54, FLOOR), (1.06, FLOOR), (1.06, 1.98), (.86, 2.05), (.54, 2.00)], -1.08, .36)       # the desk stops short of the emergency door
    M.box("dark", 1.14, 1.46, -.85, -.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.40, 1.48, -.85, -.45, 1.62, 2.35)
