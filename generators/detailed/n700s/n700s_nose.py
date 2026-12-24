"""The N700S nose as one smooth surface: a table of key points round half of each cross section, joined by smooth curves both ways.
From the middle down: hood or cab pod, valley, shoulder, shoulder edge, the steep face under it, its foot (the root of the wing), the wing, the
white and grey line, the hull. Read off photos and drawings with a camera fitted to each: top line and hull from the side photo of an N700S, plan and wings
from the three-quarter photo of J30 and a head-on photo, the sections beside the cab from the surface lines of an N700 render."""
import numpy as np
from scipy.interpolate import PchipInterpolator as Q, Akima1DInterpolator as Ak
LEN = 10.70; GREY = .745
TOP = [(.03, .80), (.06, .93), (.10, 1.04), (.20, 1.21), (.33, 1.345), (.65, 1.565), (.97, 1.735), (1.41, 1.905), (1.85, 2.035), (2.29, 2.125), (2.73, 2.185), (3.05, 2.235), (3.35, 2.325), (3.63, 2.43), (4.32, 2.72),
       (4.84, 2.93), (5.13, 3.04), (5.43, 3.135), (5.84, 3.245), (6.32, 3.325), (6.92, 3.385), (7.65, 3.435), (8.46, 3.495), (9.4, 3.555), (10.7, 3.60)]
_t = Q(*zip(*TOP)); top = lambda x: float(_t(x))
PLAN = [(.03, .27), (.06, .44), (.12, .635), (.20, .79), (.35, .99), (.60, 1.215), (1.1, 1.445), (1.75, 1.57), (2.4, 1.625), (3.0, 1.645), (3.65, 1.655), (4.93, 1.65), (6.24, 1.63), (7.6, 1.595), (8.7, 1.575), (10.7, 1.575)]
_g = Q(*zip(*PLAN)); plan = lambda x: float(_g(x))
FOOT = [(.03, .70), (.10, .62), (.22, .54), (.32, .47), (.47, .40), (.78, .32), (1.3, .265), (2.0, .23), (2.5, .185), (3.0, .13), (3.5, .11), (4.0, .11), (4.35, .20), (10.7, .20)]
_f = Q(*zip(*FOOT)); foot = lambda x: float(_f(x))
# x: shoulder edge E, face under it U, root R, wing A B C D
SIDE = {.20: [(0.170, 1.170), (0.250, 1.150), (0.330, 1.125), (0.475, 1.080), (0.618, 1.010), (0.714, 0.930), (0.761, 0.840)],
 .60: [(0.230, 1.490), (0.330, 1.450), (0.440, 1.410), (0.685, 1.340), (0.952, 1.235), (1.134, 1.090), (1.191, 0.920)],
 1.10: [(0.350, 1.735), (0.440, 1.680), (0.540, 1.625), (0.806, 1.550), (1.126, 1.430), (1.342, 1.240), (1.420, 1.000)],
 1.75: [(0.500, 1.900), (0.600, 1.825), (0.710, 1.755), (1.007, 1.665), (1.327, 1.525), (1.490, 1.330), (1.552, 1.080)],
 2.40: [(0.680, 2.050), (0.800, 1.955), (0.900, 1.875), (1.157, 1.765), (1.446, 1.600), (1.586, 1.390), (1.627, 1.120)],
 3.00: [(0.860, 2.155), (0.980, 2.060), (1.060, 1.960), (1.275, 1.830), (1.518, 1.650), (1.632, 1.430), (1.663, 1.150)],
 3.65: [(1.010, 2.250), (1.100, 2.120), (1.140, 1.985), (1.313, 1.860), (1.559, 1.660), (1.656, 1.450), (1.672, 1.200)],
 4.31: [(1.09, 2.325), (1.15, 2.190), (1.19, 1.985), (1.34, 1.840), (1.58, 1.630), (1.655, 1.460), (1.665, 1.200)],
 4.93: [(1.16, 2.410), (1.22, 2.230), (1.25, 1.970), (1.38, 1.830), (1.59, 1.640), (1.665, 1.480), (1.67, 1.200)],
 5.58: [(1.245, 2.510), (1.305, 2.320), (1.325, 1.965), (1.42, 1.810), (1.60, 1.630), (1.665, 1.480), (1.67, 1.200)],
 6.24: [(1.345, 2.640), (1.405, 2.420), (1.43, 1.970), (1.485, 1.790), (1.61, 1.630), (1.665, 1.460), (1.66, 1.200)],
 6.84: [(1.42, 2.830), (1.505, 2.620), (1.55, 1.980), (1.575, 1.800), (1.65, 1.620), (1.675, 1.460), (1.65, 1.200)],
 7.60: [(1.53, 3.035), (1.625, 2.800), (1.66, 2.000), (1.665, 1.800), (1.675, 1.620), (1.68, 1.470), (1.64, 1.200)],
 8.70: [(1.595, 3.220), (1.665, 2.980), (1.68, 2.050), (1.68, 1.850), (1.68, 1.660), (1.68, 1.500), (1.639, 1.200)]}
# x: pod P1 P2 P3, valley V, shoulder S (ahead of 3.4 m they follow the crown of the hood)
PODS = {3.40: [(.22, 2.335), (.42, 2.320), (.60, 2.300), (.74, 2.280), (.85, 2.260)],
 3.88: [(.25, 2.525), (.45, 2.470), (.62, 2.400), (.77, 2.355), (.91, 2.325)],
 4.56: [(.27, 2.800), (.50, 2.720), (.68, 2.580), (.82, 2.460), (.97, 2.415)],
 5.25: [(.26, 3.070), (.49, 3.010), (.70, 2.800), (.87, 2.560), (1.04, 2.505)],
 5.80: [(.26, 3.225), (.49, 3.155), (.71, 2.910), (.89, 2.650), (1.08, 2.595)],
 6.28: [(.26, 3.310), (.49, 3.230), (.71, 3.000), (.90, 2.765), (1.12, 2.700)],
 6.84: [(.28, 3.375), (.53, 3.310), (.75, 3.140), (.94, 2.965), (1.17, 2.890)],
 7.60: [(.30, 3.425), (.58, 3.385), (.84, 3.290), (1.06, 3.190), (1.29, 3.110)],
 8.70: [(.35, 3.510), (.70, 3.490), (1.00, 3.445), (1.24, 3.395), (1.44, 3.330)]}
_xs = sorted(SIDE)

from scipy.ndimage import gaussian_filter1d as _blur
class Soft:
    """A curve along the nose through the table's points, evened out over about 0.3 m, so the surface has no sudden change of bend from one table row to the next"""
    def __init__(s, xs, ys, w=.32):
        q = Q(xs, ys); s.x = np.arange(xs[0], xs[-1] + 1e-9, .02); v = q(s.x); n = 60; e = np.r_[2 * v[0] - v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]]; b = _blur(e, w / .02)[n:-n]
        k = np.clip((s.x - 1.0) / 2.0, 0, 1); s.v = v * (1 - k) + b * k
    def __call__(s, x): return np.interp(x, s.x, s.v)
def setup(body):
    """body: half section of the car body, roof middle first: the same number of key points as a nose section (13, from the middle of the roof to just above the line)"""
    global _S, _P
    b = body
    _S = [[Soft(_xs + [LEN], [SIDE[x][j][k] for x in _xs] + [b[6 + j][k]]) for k in (0, 1)] for j in range(7)]
    px = sorted(PODS); fr = (.30, .55, .74, .87, .94)
    lo = [.2, .6, 1.1, 1.75, 2.4, 3.0]
    def crown(x, f):
        e = [float(q(x)) for q in _S[0]]; return f * e[0], top(x) - (top(x) - e[1]) * f ** 1.7
    _P = [[Soft(lo + px + [LEN], [crown(x, fr[j])[k] for x in lo] + [PODS[x][j][k] for x in px] + [b[1 + j][k]]) for k in (0, 1)] for j in range(5)]
N_SUB = (2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2)          # faces between one key point and the next, middle to grey line
def keys(x):
    x = max(x, .20); return [(0., top(x))] + [tuple(float(q(x)) for q in p) for p in _P] + [tuple(float(q(x)) for q in p) for p in _S] + [(plan(x), GREY)]
GI = sum(N_SUB)               # place (t) of the point on the white and grey line
TS = np.array(sorted({*range(GI + 6), *(.5 * k for k in range(15, 34))}), float)          # places round the section where the mesh has points: closer together over the valley, the shoulder and its edge
GR = int(np.where(TS == GI)[0][0]); _KT = np.r_[0, np.cumsum(N_SUB)]
def _even(v, sg, w):
    """evens out a curve round the section: mirrored at the middle, its lower end fixed"""
    n = 80; return _blur(np.r_[sg * v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]], w)[n:-n]
def half(x, ts=TS):
    """points of half a section from the middle of the top to the middle of the bottom"""
    K = np.array(keys(x)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(K, axis=0).T))]; t = np.interp(ts[ts <= GI], _KT, s)
    q = np.linspace(0, s[-1], 401)
    y, z = (np.interp(t, q, _even(Ak(np.r_[-s[2], -s[1], s], np.r_[sg * K[2, k], sg * K[1, k], K[:, k]], method="makima")(q), sg, min(.05, .02 * s[-1]) / q[1])) for k, sg in ((0, -1), (1, 1))); y[0] = 0
    if x < .20:                                                             # the blunt end: the section at 0.20 m drawn in towards the line
        fy, fz = plan(x) / plan(.20), (top(x) - GREY) / (top(.20) - GREY); y, z = y * fy, GREY + (z - GREY) * fz
    g, f = plan(x), foot(x); d = GREY - f; r = 1 - float(np.clip((x - 1.6) / 2.0, 0, 1)); m = lambda a, b: a * r + b * (1 - r)
    H = [(g * m(.965, .99), GREY - m(.36, .34) * d), (g * m(.87, .95), GREY - m(.68, .70) * d), (g * m(.70, .87), GREY - m(.90, 1.) * d), (g * m(.38, .45), GREY - m(.985, 1.) * d), (0., f)] if x < 4.2 else [(g * .985, .52), (g * .955, .36), (g * .93, f), (g * .5, f), (0., f)]
    return np.r_[np.c_[y, z], H]
def normals(P):
    """Direction of the smooth surface itself at points close to it (x, y, z), above the line; not a number where a point is off the surface"""
    out = np.full(P.shape, np.nan); F = np.linspace(0, GI, GI * 12 + 1); xr = np.round(P[:, 0], 4)
    for x in np.unique(xr):
        if not XS[0] <= x <= LEN: continue
        k = np.where(xr == x)[0]; a, b = max(x - .012, XS[0]), min(x + .012, LEN); n = len(F); C = half(x, F)[:n]; dx = (half(b, F)[:n] - half(a, F)[:n]) / (b - a) * float(np.clip((LEN - x) / .5, 0, 1)); dt = np.gradient(C, axis=0)
        D = np.stack([-(dt[:, 0] * dx[:, 1] - dt[:, 1] * dx[:, 0]), -dt[:, 1], dt[:, 0]], -1); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-12
        q = np.c_[np.abs(P[k, 1]), P[k, 2]]; d = np.linalg.norm(q[:, None] - C[None], axis=2); j = d.argmin(1); m = D[j].copy(); m[:, 1] *= np.where(P[k, 1] < 0, -1, 1); m[d.min(1) > .02] = np.nan; out[k] = m
    return out

# ---- the mesh: a grid of stations along the nose and points round the section; shapes (glass, lamps, stripes) are cut into it, so they lie in the surface
import shapely
from shapely.geometry import Polygon, box as sbox
from lowpoly_kit import A
XS = [.03, .06, .11, .20, .30, .42, .56, .72, .90, 1.10, 1.32, 1.56, 1.80, 2.06, 2.32, 2.58, 2.82, 3.05, 3.22, 3.40, 3.58, 3.78, 4.02, 4.28, 4.55, 4.82, 5.08, 5.32, 5.56, 5.80, 6.05, 6.30, 6.56, 6.84, 7.12, 7.40, 7.70, 8.05, 8.40, 8.75, 9.10, 9.50, 9.90, 10.30, LEN]
XS = sorted(XS + [round((a + b) / 2, 3) for a, b in zip(XS, XS[1:]) if 4.5 < a < 8.7])
class Nose:
    def __init__(s): s.G = np.array([half(x) for x in XS]); s.xs = np.array(XS); s.nt = GI + 5; s.ts = TS
    def at(s, x, t):
        """point of the mesh itself (flat between its grid lines, cut along the same diagonal as the faces)"""
        i = int(np.clip(np.searchsorted(s.xs, x, "right") - 1, 0, len(s.xs) - 2)); j = int(np.clip(np.searchsorted(s.ts, t, 'right') - 1, 0, len(s.ts) - 2)); u = (x - s.xs[i]) / (s.xs[i + 1] - s.xs[i]); v = (t - s.ts[j]) / (s.ts[j + 1] - s.ts[j]); g = s.G
        a, b, c, d = g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]; p = a + u * (b - a) + v * (c - b) if u >= v else a + v * (d - a) + u * (c - d); return np.array((x, *p))
    def t_of(s, x, z, t0, t1):
        """the point round the section at height z between the points t0 (higher) and t1"""
        T = np.linspace(t0, t1, 400); Z = np.array([s.at(x, t)[2] for t in T]); return float(np.interp(-z, -np.maximum.accumulate(Z[::-1])[::-1], T))
    def lay(s, M, mat, shape, side):
        """shape in (x, t), cut along the grid and its diagonals"""
        x0, t0, x1, t1 = shape.bounds
        for i in range(len(s.xs) - 1):
            a, b = s.xs[i], s.xs[i + 1]
            if b <= x0 or a >= x1: continue
            for j, k in zip(s.ts, s.ts[1:]):
                if k <= t0 or j >= t1: continue
                for tri in (((a, j), (b, j), (b, k)), ((a, j), (b, k), (a, k))):
                    P = Polygon(tri); g = P if shape.contains(P) else P.intersection(shape)
                    for q in shapely.get_parts(g):
                        if q.geom_type != "Polygon" or q.area < 1e-6: continue
                        T = [list(q.exterior.coords)[:3]] if q is g and len(q.exterior.coords) == 4 else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]
                        for c in T:
                            p = [s.at(*v) for v in c]; ccw = Polygon(c).exterior.is_ccw; p = p if ccw == (side > 0) else p[::-1]
                            if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: M.tri(mat, *(A(x, side * y, z) for x, y, z in p))
    def paint(s, M, layers, side):
        """layers [(material, shape)]: a later one covers the earlier ones. The two sides are laid one by one"""
        left = sbox(s.xs[0], 0, s.xs[-1], s.nt)
        for m, q in reversed(layers):
            p = q.intersection(left); left = left.difference(q)
            if m and not p.is_empty: s.lay(M, m, p, side)
    def tip(s, M):
        x, h = s.xs[0], s.G[0]; R = [A(x, y, z) for y, z in h] + [A(x, -y, z) for y, z in h[-2:0:-1]]; c = A(x - .012, 0, GREY)
        n = len(R)
        for i in range(n):
            a, b = R[i], R[(i + 1) % n]; M.tri("white" if .5 * (a[2] + b[2]) > GREY else "cover", c, b, a)
