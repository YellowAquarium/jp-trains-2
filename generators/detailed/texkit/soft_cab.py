"""Cab for the sets whose front is one smooth face with rounded corners into the side walls and the roof (E531, E233, E235).
    C = Cab(edge, middle, curve, half, xs, xt, xw)
edge    half outline of the face (y, z), from the foot up to the middle of the top
middle  [(z, x)] profile of the face in the middle; curve: [(z, dx)] how much further back the face is at its edge
half    body section; xs, xt: where the rounded corner is straight on the side and in the middle of the roof; xw: where the cab's own colour ends and the car body starts
x is the distance behind the front, y to the driver's left, z up."""
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
from scipy.interpolate import PchipInterpolator as Q
from lowpoly_kit import A
STEPS = (0, .12, .27, .45, .68, 1)

class Cab:
    def __init__(s, edge, middle, curve, half, xs, xt, xw, k=(.60, .55), steps=STEPS):
        s.xs, s.xt, s.xw, s.k, s.steps = xs, xt, xw, k, steps; z, x = zip(*middle); s._m = Q(z, x); z, x = zip(*curve); s._c = Q(z, x); s.zr = (middle[0][0], middle[-1][0])
        s.yr = max(y for y, _ in edge); top = max(i for i, (y, _) in enumerate(half) if y >= half[2][0] - 1e-9); ztop = half[top][1]
        n = max(i for i, (y, zz) in enumerate(edge) if zz <= ztop + 1e-9 and y > .8 * s.yr); wall = lambda v: float(np.interp(v, [b for _, b in half[:top + 1]], [a for a, _ in half[:top + 1]]))
        low = sorted({*(round(b, 5) for _, b in edge[:n + 1]), *(b for _, b in half[:top] if b < edge[n][1])}); ey = lambda v: float(np.interp(v, [b for _, b in edge[:n + 1]], [a for a, _ in edge[:n + 1]]))
        roof = [(half[top][0], edge[n][1])] + [p for p in half[top:] if p[1] > edge[n][1] + 1e-6]; arc = lambda P: np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))]
        e, r = arc(edge[n:]), arc(roof); f = lambda t, i: float(Q(e / e[-1], np.array(edge[n:])[:, i])(t))
        s.nw = len(low) - 1; s.edge = [(ey(v), v) for v in low] + [(max(0., f(t, 0)), f(t, 1)) for t in (r / r[-1])[1:]]; s.edge[-1] = (0., edge[-1][1])
        s.back = [(xs, wall(v), v) for v in low] + [(xs + (xt - xs) * min(1, t / .35) ** .8, y, zz) for t, (y, zz) in zip((r / r[-1])[1:], roof[1:])]
        lo = min(y for y, _ in s.edge[:s.nw + 1]); gy = [y for y, _ in s.edge[s.nw:] if y < lo - 1e-6]; s.gy = sorted({-9., 9., *gy, *(-y for y in gy)}); s.gz = [-9.] + sorted({v for y, v in s.edge if y >= lo - 1e-6}) + [9.]
        s.outline = Polygon([(-y, v) for y, v in s.edge] + [(y, v) for y, v in s.edge[-2::-1]])
    def X(s, y, z):
        z = min(max(z, s.zr[0]), s.zr[1]); return float(s._m(z)) + float(s._c(z)) * (y / s.yr) ** 2
    def P(s, y, z, e=0.0): return A(s.X(y, z) + e, y, z)
    def ring(s, i, t, side):
        """point i of the edge carried back round the corner; t: 0 on the edge, 1 where it is straight"""
        y, z = s.edge[i]; F = np.array((s.X(y, z), y, z)); B = np.array(s.back[i]); w = np.clip((i - s.nw) / max(len(s.edge) - 1 - s.nw, 1), 0, 1); k = s.k[0] + (s.k[1] - s.k[0]) * w
        C = np.array((B[0] - k * (B[0] - F[0]), B[1], B[2])); p = (1 - t) ** 2 * F + 2 * t * (1 - t) * C + t * t * B; return A(p[0], side * p[1], p[2])
    def lay(s, M, mat, shape, e=0.0):
        """a flat (y, z) shape laid on the curved face, cut along a grid so that it follows the curve; e: metres behind the face"""
        shape = shape if hasattr(shape, "geom_type") else Polygon(shape)
        for a, b in zip(s.gy, s.gy[1:]):
            for c, d in zip(s.gz, s.gz[1:]):
                for g in shapely.get_parts(shape.intersection(sbox(a, c, b, d))):
                    if g.geom_type != "Polygon" or g.area < 1e-7: continue
                    for t in shapely.constrained_delaunay_triangles(g).geoms:
                        q = list(t.exterior.coords)[:3]
                        if t.area > 1e-8: M.tri(mat, *(s.P(*v, e) for v in (q if t.exterior.is_ccw else q[::-1])))
    def paint(s, M, layers, face=None):
        """layers: [(material, shape)], a later one covers the earlier ones; all lie in the face's own surface"""
        left = face if face is not None else s.outline
        for m, q in reversed(layers):
            q = q if hasattr(q, "geom_type") else Polygon(q); p = q.intersection(left); left = left.difference(q)
            if m: s.lay(M, m, p)
        return left
    def cheeks(s, M, col, back=None):
        """rounded corners and the short straight piece behind them. col(z0, z1, roof): material; back: where the straight piece ends (default xw)"""
        n = len(s.edge); xw = s.xw if back is None else back
        for side in (-1, 1):
            for i in range(n - 1):
                m = col(s.edge[i][1], s.edge[i + 1][1], i >= s.nw); f = lambda q: M.quad(m, *(q if side > 0 else q[::-1]))
                for a, b in zip(s.steps, s.steps[1:]): f([s.ring(i, a, side), s.ring(i + 1, a, side), s.ring(i + 1, b, side), s.ring(i, b, side)])
                (x0, y0, z0), (x1, y1, z1) = s.back[i], s.back[i + 1]; f([A(x0, side * y0, z0), A(x1, side * y1, z1), A(xw, side * y1, z1), A(xw, side * y0, z0)])
    def under(s, M, notch=None, mat="dark"):
        """closes the cab underneath, from the foot of the face to the body. notch: (y, z) points of an opening in the foot, from -y to +y"""
        y0, zb = s.edge[0]; foot = [(-y0, zb)] + (list(notch) if notch else []) + [(y0, zb)]
        foot = [p for a, b in zip(foot, foot[1:]) for p in ([a] + ([(y, a[1]) for y in s.gy if a[0] + 1e-6 < y < b[0] - 1e-6] if abs(a[1] - b[1]) < 1e-9 else []))] + [foot[-1]]
        for a, b in zip(foot, foot[1:]): M.quad(mat, s.P(*a), s.P(*b), A(s.xs, *b), A(s.xs, *a))
        if notch: M.fan(mat, [A(s.xs, y, z) for y, z in notch])
        for side in (-1, 1):
            q = [s.ring(0, t, side) for t in s.steps]; c = A(s.xs, side * y0, zb)
            for a, b in zip(q, q[1:]):
                if np.linalg.norm(np.cross(b - a, c - a)) > 1e-7: M.tri(mat, a, b, c)
        yb = s.back[0][1]; M.quad(mat, A(s.xs, -yb, zb), A(s.xs, yb, zb), A(s.xw, yb, zb), A(s.xw, -yb, zb))
