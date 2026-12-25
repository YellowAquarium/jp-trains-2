"""The JNR 381 cab front as one smooth surface: a plan curve that runs from the middle of the face round the corner into the side, drawn in at the
foot, and a shoulder that rolls from the face and the sides up to the foot of the windscreen. Read off three photos of 100-type cabs, with a camera
fitted to each: the plan at four heights, the side section, the lamps, the windscreen and the cab roof.
Places on the surface are (t, v): t in metres round the plan from the middle of the face, v the height; above SH the shoulder runs from v = SH to VF."""
import numpy as np
from scipy.interpolate import PchipInterpolator as Q, CubicSpline
from scipy.ndimage import gaussian_filter1d as _blur
import shapely
from shapely.geometry import Polygon, box as sbox
from lowpoly_kit import A
ZB = .78; SH = 2.92; VF = 3.30; XE = 3.04          # foot of the body, start of the shoulder, its end (the foot of the windscreen), rear end of the cab block
SIDE = [(1.165, .78), (1.205, .86), (1.268, 1.0), (1.335, 1.13), (1.39, 1.29), (1.43, 1.45), (1.448, 1.65), (1.45, 1.75), (1.45, 2.54), (1.446, 2.75), (1.438, 2.92)]
_w = Q([z for _, z in SIDE], [y for y, _ in SIDE]); W = lambda z: _w(np.clip(z, ZB, SH))
_x = Q([.78, .84, .92, 1.05, 1.25, 1.45, 2.5, 2.75, 2.92], [.060, .040, .026, .014, .005, 0, 0, .003, .010]); X0 = lambda z: _x(np.clip(z, ZB, SH))
# plan: distance behind the foremost point, share of the half width
PLAN = [(0, 0), (.003, .12), (.012, .28), (.040, .45), (.090, .565), (.145, .65), (.205, .74), (.285, .83), (.390, .905), (.540, .961), (.70, .987), (.88, .9975), (1.10, 1), (1.6, 1), (2.2, 1), (XE + .3, 1)]
_p = np.array(PLAN) * (1, 1.45); _s = np.r_[0, np.cumsum(np.hypot(*np.diff(_p, axis=0).T))]
_t = np.arange(0, _s[-1] + 1e-9, .005); _f = [Q(np.r_[-_s[:0:-1], _s], np.r_[sg * _p[:0:-1, k], _p[:, k]])(_t) for k, sg in ((0, 1), (1, -1))]
def _soft(v, sg, w=.07):
    n = 60; k = w / .005; e = np.r_[sg * v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]]; return _blur(e, k)[n:-n]
_X, _Y = _soft(_f[0], 1), _soft(_f[1], -1); _Y = np.minimum(_Y, 1.45); _X -= _X[0]; TE = float(np.interp(XE, _X, _t))
t_y = lambda y, z: np.interp(np.abs(y) / W(z) * 1.45, _Y[_Y < 1.4499], _t[_Y < 1.4499])           # place on the face at y and height z
t_x = lambda x: np.interp(x, _X, _t)                                                             # place on the side at x
# foot of the windscreen and of the cab sides
G0, GC, GE = (.253, 0, 3.202), (1.188, 1.287, 3.185), (XE, 1.295, 3.185); TC = float(t_x(.97))
_ft = _t[_t <= TE + .006]; _F = np.array([np.interp(_ft, [0, TC, TE], [a, b, c]) for a, b, c in zip(G0, GC, GE)]).T; FOOT = _F.copy()
def point(t, v):
    """points of the half at +y: arrays t, v -> (x, y, z)"""
    t, v = np.broadcast_arrays(np.asarray(t, float), np.asarray(v, float)); z = np.minimum(v, SH); px, py = np.interp(t, _t, _X), np.interp(t, _t, _Y)
    x = px + X0(z) * np.clip(1 - px / .95, 0, 1); y = py / 1.45 * W(z)
    u = np.clip((v - SH) / (VF - SH), 0, 1); a = u * np.pi / 2; F = np.stack([np.interp(t, _ft, FOOT[:, k]) for k in range(3)], -1)
    D = np.hypot(F[..., 0] - x, F[..., 1] - y); p = 2.15 + 1.5 * np.clip((D - .18) / .55, 0, 1)
    s = 1 - np.cos(a) ** (2 / p); h = np.clip(np.sin(a), 0, 1) ** (2 / p); s = np.where(u >= 1, 1., s); h = np.where(u >= 1, 1., h)
    return np.stack([x + (F[..., 0] - x) * s, y + (F[..., 1] - y) * s, z + (F[..., 2] - SH) * h * (u > 0)], -1)
def normal(t, v):
    e = .004; t, v = np.asarray(t, float), np.asarray(v, float); m = lambda t_: point(np.abs(t_), v) * np.where(t_[..., None] < 0, [1, -1, 1], [1, 1, 1])
    dt = m(np.minimum(t + e, TE)) - m(t - e); dv = point(t, np.minimum(v + e, VF - 1e-4)) - point(t, np.maximum(v - e, ZB)); n = np.cross(dv, dt); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n
T = sorted({0, .12, .25, .38, .50, .62, .73, .84, .94, 1.04, 1.14, 1.24, 1.34, 1.44, 1.54, 1.64, 1.74, 1.86, 2.2, 2.45, float(t_x(1.45)), float(t_x(2.25)), TC, TE})
V = [ZB, .86, .95, 1.06, 1.20, 1.36, 1.52, 1.75, 2.54, 2.75, SH] + [round(SH + (VF - SH) * u, 4) for u in (.09, .19, .30, .41, .52, .63, .74, .85, 1)]
_v = np.linspace(SH, VF, 2000); _vz = point(TE, _v)[:, 2]; GUT = (3.05, 3.105); GV = [round(float(np.interp(z, _vz, _v)), 4) for z in GUT]                    # the red gutter: its heights, and its place on the surface
V = sorted({v for v in V if min(abs(v - g) for g in GV) > .012} | set(GV))
class Sheet:
    """A curved sheet given by a grid of points and their outward directions; shapes in (t, v) are cut along the grid, so they lie in the surface"""
    def __init__(s, ts, vs, f, nf): s.ts, s.vs = np.array(ts, float), np.array(vs, float); s.G = f(s.ts[:, None], s.vs[None]); s.N = nf(*np.meshgrid(s.ts, s.vs, indexing="ij"))
    def at(s, t, v, off=0.):
        """point of the mesh itself (flat between the grid lines), off metres proud of it"""
        i = int(np.clip(np.searchsorted(s.ts, t, "right") - 1, 0, len(s.ts) - 2)); j = int(np.clip(np.searchsorted(s.vs, v, "right") - 1, 0, len(s.vs) - 2)); a = (t - s.ts[i]) / (s.ts[i + 1] - s.ts[i]); b = (v - s.vs[j]) / (s.vs[j + 1] - s.vs[j])
        f = lambda g: g[i, j] + a * (g[i + 1, j] - g[i, j]) + b * (g[i + 1, j + 1] - g[i + 1, j]) if a >= b else g[i, j] + b * (g[i, j + 1] - g[i, j]) + a * (g[i + 1, j + 1] - g[i, j + 1])
        return f(s.G) + (f(s.N) * off if off else 0)
    def lay(s, M, mat, shape, side, off=0., inner=False):
        t0, v0, t1, v1 = shape.bounds
        for i in range(len(s.ts) - 1):
            a, b = s.ts[i], s.ts[i + 1]
            if b <= t0 or a >= t1: continue
            for j in range(len(s.vs) - 1):
                c, d = s.vs[j], s.vs[j + 1]
                if d <= v0 or c >= v1: continue
                for tri in (((a, c), (b, c), (b, d)), ((a, c), (b, d), (a, d))):
                    P = Polygon(tri); g = P if shape.contains(P) else P.intersection(shape)
                    for q in shapely.get_parts(g):
                        if q.geom_type != "Polygon" or q.area < 1e-7: continue
                        L = [list(tri)] if q.area > P.area - 1e-9 else [list(r.exterior.coords)[:3] for r in shapely.constrained_delaunay_triangles(q).geoms]
                        for c3 in L:
                            p = [s.at(*w, off) for w in c3]; ccw = Polygon(c3).exterior.is_ccw; p = p if (ccw == (side < 0)) != inner else p[::-1]
                            if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: M.tri(mat, *(A(x, side * y, z) for x, y, z in p))
    def edge(s, M, mat, shape, side, o0, o1, open_foot=False):
        """wall round a shape between two distances from the surface; none along the middle line, where the two halves meet"""
        for g in shapely.get_parts(shape):
            for ring, w in [(g.exterior, 1)] + [(r, -1) for r in g.interiors]:
                R = list(ring.coords); c = [p for a, b in zip(R, R[1:]) for p in _split(a, b, s)] + [R[0]]; c = c if ring.is_ccw == (w > 0) else c[::-1]
                for a, b in zip(c, c[1:]):
                    if abs(a[0]) < 1e-6 and abs(b[0]) < 1e-6 or open_foot and max(a[1], b[1]) < ZB + 1e-6: continue
                    q = [s.at(*a, o0), s.at(*b, o0), s.at(*b, o1), s.at(*a, o1)]; q = [A(x, side * y, z) for x, y, z in q]
                    M.quad(mat, *(q if side < 0 else q[::-1]))
    def raised(s, M, mat, shape, side, off, base=0., wall=None): s.lay(M, mat, shape, side, off); s.edge(M, wall or mat, shape, side, base, off)
    def paint(s, M, layers, side, area):
        """layers [(material, shape)]: a later one covers the earlier ones; material None leaves a hole"""
        left = area
        for m, q in reversed(layers):
            p = q.intersection(left); left = left.difference(q)
            if m and not p.is_empty: s.lay(M, m, p, side)
def Nose(): return Sheet(T, V, point, normal)
# grey skirt: follows the same plan, a little further in, and leans inwards below its fold
FOLD = .47
def sk_point(t, z):
    t, z = np.broadcast_arrays(np.asarray(t, float), np.asarray(z, float)); px, py = np.interp(t, _t, _X), np.interp(t, _t, _Y); y = py / 1.45 * (1.135 + .03 * (np.minimum(z, .77) - .47) / .3); x = .145 + px * .97; e = .01
    tx, ty = np.interp(t + e, _t, _X) - np.interp(np.maximum(t - e, 0), _t, _X), np.interp(t + e, _t, _Y) - np.interp(np.maximum(t - e, 0), _t, _Y); n = np.hypot(tx, ty); d = np.clip(FOLD - z, 0, 1) * .62
    return np.stack([x + ty / n * d, y - tx / n * d, z], -1)
def sk_normal(t, z):
    e = .004; t, z = np.asarray(t, float), np.asarray(z, float); s = np.where(z >= FOLD - 1e-6, e, -e); m = lambda q: sk_point(np.abs(q), z) * np.where(q[..., None] < 0, [1, -1, 1], [1, 1, 1])
    dt = m(t + e) - m(t - e); dv = (sk_point(t, z + s) - sk_point(t, z)) * np.sign(s)[..., None]; n = np.cross(dv, dt); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
sk_x = lambda x: float(np.interp((x - .145) / .97, _X, _t)); sk_y = lambda y: float(np.interp(y / 1.15 * 1.45, _Y[_Y < 1.4499], _t[_Y < 1.4499]))
def Skirt(): return Sheet(sorted({0, .3, .52, .73, .9, 1.02, 1.14, 1.24, 1.34, 1.44, 1.56, 1.7, 1.86, 2.05, sk_x(1.17)}), [.20, FOLD, .77], sk_point, sk_normal)
SK_OUT = Polygon([(sk_y(.42), .77), (sk_x(1.165), .77), (sk_x(1.16), FOLD), (sk_x(1.0), .39), (sk_x(.73), .32), (sk_x(.42), .285), (0, .285), (0, .385), (sk_y(.40), .385), (sk_y(.42), .42)])
def _split(a, b, s):
    a, b = np.array(a), np.array(b); u = [0.] + sorted(float((g - a[k]) / (b[k] - a[k])) for k, L in ((0, s.ts), (1, s.vs)) for g in L if min(a[k], b[k]) + 1e-6 < g < max(a[k], b[k]) - 1e-6); return [tuple(a + (b - a) * w) for w in u]
def fine(P, d=.04):
    out = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, int(np.ceil(np.hypot(a[0] - b[0], a[1] - b[1]) / d))); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out
def face(P, d=.05): return Polygon([(float(t_y(max(y, 0), z)), z) for y, z in fine(P, d)]).buffer(0)          # outline (y, z) as seen from the front
def side(P): return Polygon([(float(t_x(x)), z) for x, z in P]).buffer(0)                                       # outline (x, z) as seen from the side
def normals(P):
    """direction of the surface at points (x, y, z) close to it; not a number elsewhere"""
    from scipy.spatial import cKDTree
    global _tree
    if "_tree" not in globals():
        tt, vv = np.meshgrid(np.arange(0, TE + 1e-6, .010), np.r_[np.arange(ZB, SH, .010), np.linspace(SH, VF, 60)], indexing="ij"); _tree = (cKDTree(point(tt, vv).reshape(-1, 3)), normal(tt, vv).reshape(-1, 3))
    q = P * (1, 1, 1); q = np.c_[P[:, 0], np.abs(P[:, 1]), P[:, 2]]; d, i = _tree[0].query(q); n = _tree[1][i].copy(); n[:, 1] *= np.where(P[:, 1] < 0, -1, 1); n[d > .03] = np.nan; return n
# the older kind: open boxes for the jumper cables beside the coupler, black plough underneath
SK_UP = Polygon([(sk_y(.41), .77), (sk_x(1.165), .77), (sk_x(1.16), FOLD), (sk_y(.41), FOLD)]).difference(Polygon([(sk_y(.58), .60), (sk_y(.60), .545), (sk_y(1.07), .545), (sk_y(1.09), .60), (sk_y(1.09), .80), (sk_y(.58), .80)]))
SK_LOW = Polygon([(0, .43), (sk_y(.38), .43), (sk_y(.42), FOLD), (sk_x(1.16), FOLD), (sk_x(1.0), .38), (sk_x(.75), .27), (sk_x(.42), .215), (0, .215)])
