"""A cab front as one smooth surface, for the JR East limited express sets.
Below the shoulder the surface follows a plan curve that runs from the middle of the face round the corner into the side. Above it, every place on
that curve has its own arc up to the middle line of the roof; the arcs change from the side view of the nose to the cross section of the body.
Places on the surface are (t, v): t in metres round the plan from the middle of the face, v the height, and above the shoulder the way up the arc."""
import numpy as np, shapely
from scipy.interpolate import PchipInterpolator as Q, RegularGridInterpolator as RG
from scipy.ndimage import gaussian_filter1d as _blur
from scipy.spatial import cKDTree
from shapely.geometry import Polygon, LineString, box as sbox
from lowpoly_kit import A
cv = lambda P: Q(*zip(*sorted(set(P))))
def _arc(P, n=400):
    """points along a line of points, evenly spaced"""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, s[-1], n); return np.c_[Q(s, P[:, 0])(q), Q(s, P[:, 1])(q)]
def _fair(R, T, gv, sh, prof, k=4):
    """the surface above the shoulder with the least bending that stays close to R; both halves are taken together"""
    from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import splu; from scipy.interpolate import RectBivariateSpline as RB
    i = np.unique(np.r_[np.arange(0, len(T), k), len(T) - 1]); j0 = int(np.searchsorted(gv, sh - .12)); j = np.unique(np.r_[np.arange(j0, len(gv), k), len(gv) - 1]); G = R[np.ix_(i, j)]; a, b = len(i), len(j); idx = np.arange(a * b).reshape(a, b); m = idx + a * b; m[0] = idx[0]; m[:, -1] = idx[:, -1]
    P = np.concatenate([G.reshape(-1, 3), G.reshape(-1, 3) * (1, -1, 1)]); quad = lambda q: [np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 3)]; F = np.concatenate(quad(idx) + quad(m)); u, inv = np.unique(F, return_inverse=True); F = inv.reshape(-1, 3); P = P[u]; n = len(P)
    A2 = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); k_ = A2 > 1e-9; F, A2 = F[k_], A2[k_]; L = coo_matrix((n, n)).tocsr(); M = np.full(n, 1e-7)
    for c in range(3): p, q, r = F[:, c], F[:, (c + 1) % 3], F[:, (c + 2) % 3]; w = np.clip(((P[q] - P[p]) * (P[r] - P[p])).sum(1) / A2, .01, 20) / 2; L = L + coo_matrix((np.r_[w, w], (np.r_[q, r], np.r_[r, q])), (n, n)).tocsr(); np.add.at(M, p, A2 / 6)
    L = diags(np.asarray(L.sum(1)).ravel()) - L; g = np.tile(gv[j], (a, 1)); up = np.clip((g - sh) / (gv[-1] - sh), 0, 1); r = np.interp(up, *zip(*prof)); r[g <= sh + 1e-6] = .004; r[-3:] = .004; r[:, -1] = np.minimum(r[:, -1], .10); lam = np.r_[r.ravel(), r.ravel()][u] ** -4.
    K = (L.T @ diags(1 / M) @ L + diags(lam * M)).tocsc(); lu = splu(K); X = np.stack([lu.solve(lam * M * P[:, c]) for c in range(3)], -1); D = np.zeros((a * b, 3)); own = u < a * b; D[u[own]] = X[own] - P[own]; D = D.reshape(a, b, 3); D[0, :, 1] = D[:, -1, 1] = 0; O = R.copy()
    for c in range(3): O[:, j0:, c] += RB(np.r_[-T[i][:0:-1], T[i]], gv[j], np.r_[D[:0:-1, :, c] * (-1 if c == 1 else 1), D[..., c]], kx=3, ky=3, s=0)(T, gv[j0:])
    O[..., 1] = np.maximum(O[..., 1], 0); return O
class Shell:
    """side  [(half width, z)] of the body from its foot to the shoulder        face  [(x, z)] middle of the face from the foot to the shoulder
    plan  [(x behind the middle of the face, share of the half width)]          nose  [(x, z)] middle line from the shoulder to the crown
    top   [(x, z)] middle line behind the crown                                 cab, body  [(half width, z)] sections above the shoulder, front and rear
    xe    rear end of the cab block      reach  [(share of t, x)] where the arcs meet the middle line     turn  (from, to) shares of t over which nose becomes section
    dent  [(t0, t1, fade, z, height, depth)] hollows pressed into the surface    soft  how far the shoulder is evened out
    low  (z below which, z above which not, share, -x where it ends, -x where it is full) the corner of the foot is squarer than the rest    wide  above 1 the front stays broad further up    flow  how far, in metres, the arcs are evened out against each other towards the crown    fair  [(share of the way up, metres)] over what distance the surface above the shoulder is made fair
    ease  (x, x, metres) ahead of the first place the shoulder is rounded over that distance; behind the second it stays an edge"""
    D = .01
    def __init__(s, side, face, plan, nose, top, cab, body, xe, reach, turn=(.25, .62), blend=(1.2, 2.9), dent=(), soft=.05, ts=(), vs=(), low=None, wide=1., flow=0, fair=None, ease=None):
        s.zb, s.sh, s.xe = side[0][1], side[-1][1], xe; W0 = max(y for y, _ in side); s._W = cv([(z, y) for y, z in side]); s._X = cv([(z, x) for x, z in face]); s._sec = body
        p = np.array(sorted(plan)) * (1, W0); p = np.r_[p, [[xe + .3, W0]]]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, c[-1], .005); n = 80
        f = [Q(np.r_[-c[:0:-1], c], np.r_[g * p[:0:-1, k], p[:, k]])(t) for k, g in ((0, 1), (1, -1))]
        def even(v, g, w=.05): e = np.r_[g * v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]]; return _blur(e, w / .005)[n:-n]
        px, py = even(f[0], 1), np.minimum(even(f[1], -1), W0); px -= px[0]; s._pt, s._px, s._py = t, px, py; s.te = float(np.interp(xe - float(s._X(s.sh)) * 0, px, t))
        N = [(nose[0][0], s.sh)] + [q for q in nose if q[1] > s.sh]; H = cv([(x, z) for x, z in N[-1:] + list(top)]); s.H = H
        T = np.linspace(0, s.te, int(s.te / s.D) + 1); V0 = np.arange(s.zb, s.sh - 1e-9, s.D); m = 90; U = np.linspace(0, 1, m); x, y = np.interp(T, t, px), np.interp(T, t, py)
        P = _arc(N, m); a0, b0 = P[0], P[-1]; pn = (P - a0) / (b0 - a0)                                    # side view of the nose, from 0 to 1 both ways
        def sec(L): R = _arc([(-w, z) for w, z in L], m); return (R - R[0]) / (R[-1] - R[0])
        sc, sb = sec(cab), sec(body); g = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1)); G = np.empty((len(T), len(V0) + m, 3)); rc = cv([(u * s.te, q) for u, q in reach]); s.vf = s.sh + 1.0
        for i, ti in enumerate(T):
            k = np.clip(1 - x[i] / (xe * .55), 0, 1); sq = 1 - low[2] * (1 - g(V0, *low[:2])) * g(-x[i], *(low[3:] or (-.9, -.35))) if low else 1.; G[i, :len(V0), 0] = x[i] * sq + s._X(V0) * k; G[i, :len(V0), 1] = y[i] / W0 * s._W(V0); G[i, :len(V0), 2] = V0
            S = np.array((x[i] + float(s._X(s.sh)) * k, y[i] / W0 * float(s._W(s.sh)), s.sh)); xc = float(rc(ti)); C = np.array((xc, 0, float(H(xc)))); w = g(ti / s.te, *turn); q = pn * (1 - w) + (sc * (1 - (h := g(x[i], *blend))) + sb * h) * w
            G[i, len(V0):] = S + (C - S) * np.c_[q[:, 0], q[:, 0] ** (1 + (wide - 1) * (1 - w)), q[:, 1]]
        V = np.r_[V0, s.sh + U]; vv = np.r_[V0, s.sh + U * 1.9]                                             # even spacing for smoothing
        gv = np.arange(vv[0], vv[-1], .01); R = np.empty((len(T), len(gv), 3))
        for c_ in range(3): R[..., c_] = np.array([np.interp(gv, vv, G[i, :, c_]) for i in range(len(T))])
        e = 3 * int(soft / .01) + 40; B = _blur(np.concatenate([2 * R[:, :1] - R[:, e:0:-1], R, R[:, -2:-e - 2:-1] * (1, -1, 1)], 1), soft / .01, axis=1)[:, e:-e]; k = np.clip(1.6 - np.abs(gv - s.sh - .05) / .30, 0, 1)[None, :, None]; k = np.where(gv[None, :, None] > s.sh, np.maximum(k, .35), k); R = R * (1 - k) + B * k
        if ease:
            w = ease[2] / .01; e = int(4 * w); B = _blur(np.concatenate([2 * R[:, :1] - R[:, e:0:-1], R, R[:, -2:-e - 2:-1] * (1, -1, 1)], 1), w, axis=1)[:, e:-e]; j = int(np.searchsorted(gv, s.sh)); k = (np.clip(1.5 - np.abs(gv - s.sh - .05) / (3 * ease[2]), 0, 1) * (1 - g(R[:, j, :1], *ease[:2])))[..., None]; R = R * (1 - k) + B * k
        e = 60; M = np.concatenate([R[e:0:-1] * (1, -1, 1), R, 2 * R[-1:] - R[-2:-e - 2:-1]], 0); B = _blur(M, 3.0, axis=0)[e:-e]; k = np.clip((gv - s.sh) / .15, 0, 1)[None, :, None]; R = R * (1 - k) + B * k; R[..., 1] = np.maximum(R[..., 1], 0)
        if flow:
            e = min(int(4 * flow / .01), len(T) - 2); M = np.concatenate([R[e:0:-1] * (1, -1, 1), R, 2 * R[-1:] - R[-2:-e - 2:-1]], 0); top = R[:, -1].copy()
            for j in np.where(gv > s.sh + .02)[0]: u = np.clip((gv[j] - s.sh) / (gv[-1] - s.sh) / .55, 0, 1); R[:, j] = _blur(M[:, j], 1 + flow / .01 * u * u * (3 - 2 * u), axis=0)[e:-e]
            u = np.clip((gv - gv[-1] + .9) / .9, 0, 1); d = np.zeros_like(top); d[:, 2] = np.interp(R[:, -1, 0], top[:, 0], top[:, 2]) - R[:, -1, 2]; R += d[:, None] * (u * u * (3 - 2 * u))[None, :, None]; R[..., 1] = np.maximum(R[..., 1], 0); R[-1] = M[e + len(T) - 1]
        if fair: R = _fair(R, T, gv, s.sh, fair)
        s.T, s.V = T, np.where(gv <= s.sh, gv, s.sh + (gv - s.sh) / 1.9); s.R = R; s.V[-1] = s.vf; s.R[:, -1, 1] = 0; s.crown_ = bool(fair); s._fin(dent); s.ts, s.vs = ts, vs
    def _fin(s, dent=()):
        for k in range(2):
            n = np.cross(np.gradient(s.R, axis=1), np.gradient(np.concatenate([s.R[1:2] * (1, -1, 1), s.R], 0), axis=0)[1:]); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; n[:, -2:] = n[:, -3:-2] * (1, 0, 1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
            if k or not dent: break
            for t0, t1, f0, f1, z, h, d in dent:
                q = np.clip((s.T - t0) / f0, 0, 1) * np.clip((t1 - s.T) / f1, 0, 1); q = q * q * (3 - 2 * q); zc = np.array([z(t) for t in s.T]) if callable(z) else np.full(len(s.T), z); s.R = s.R - n * (d * q[:, None] * np.exp(-((s.R[..., 2] - zc[:, None]) / h) ** 2 * 1.0))[..., None]
        if s.crown_:                                                      # the last stretch up to the middle line, where the arcs run into each other
            x = s.R[:, -1, 0]; h = (s.H(x + .01) - s.H(x - .01)) / .02; e = np.stack([-h, 0 * h, 1 + 0 * h], -1); J = 16; w = np.linspace(0, 1, J)[None, :, None]; n[:, -J:] = n[:, -J:-J + 1] * (1 - w) + (e / np.linalg.norm(e, axis=-1, keepdims=True))[:, None] * w; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        s.Nn = n; s._f = RG((s.T, s.V), s.R, bounds_error=False, fill_value=None); s._n = RG((s.T, s.V), n, bounds_error=False, fill_value=None)
        s._tt, s._vv = np.meshgrid(s.T, s.V, indexing="ij"); s._tree = cKDTree(s.R.reshape(-1, 3)); s._trees = {}
    def point(s, t, v): t, v = np.broadcast_arrays(np.asarray(t, float), np.asarray(v, float)); return s._f(np.stack([np.clip(t, 0, s.te), np.clip(v, s.zb, s.vf)], -1))
    def normal(s, t, v): t, v = np.broadcast_arrays(np.asarray(t, float), np.asarray(v, float)); n = s._n(np.stack([np.clip(t, 0, s.te), np.clip(v, s.zb, s.vf)], -1)); return n / np.linalg.norm(n, axis=-1, keepdims=True)
    def near(s, p):
        """(t, v) and distance of the place closest to a point (x, y, z) of the +y half"""
        d, i = s._tree.query(p); return float(s._tt.flat[i]), float(s._vv.flat[i]), float(d)
    def _see(s, axes, P):
        key = tuple(axes); f = dict(((( 1, 2), (0, -.18)), ((0, 2), (1, .30)), ((0, 1), (2, .30))))[key]
        if key not in s._trees: k = s.Nn[..., f[0]] < f[1] if f[1] < 0 else s.Nn[..., f[0]] > f[1]; s._trees[key] = (cKDTree(s.R[k][:, list(key)]), s._tt[k], s._vv[k], s.R[k][:, list(key)])
        tr, tt, vv, R = s._trees[key]; P = np.asarray(P, float).reshape(-1, 2); d, i = tr.query(P, k=8); w = 1 / (d + 1e-5) ** 2; w /= w.sum(1, keepdims=True); t, v = (tt[i] * w).sum(1), (vv[i] * w).sum(1); q = np.arange(len(P))
        for _ in range(4):                                             # closer in, with the slope of the surface at that place
            e = P - s.point(t, v)[:, list(key)]; a = (s.point(t + .004, v) - s.point(t - .004, v))[:, list(key)] / .008; b = (s.point(t, v + .004) - s.point(t, v - .004))[:, list(key)] / .008; D = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; ok = np.abs(D) > .05; D = np.where(ok, D, 1)
            t = t + np.where(ok, np.clip((e[:, 0] * b[:, 1] - e[:, 1] * b[:, 0]) / D, -.03, .03), 0); v = v + np.where(ok, np.clip((a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / D, -.03, .03), 0); t, v = np.clip(t, 0, s.te), np.clip(v, s.zb, s.vf)
        return np.c_[t, v]
    def face(s, P, d=.05, r=0): return s._shape(P, (1, 2), d, r)        # outlines (y, z) as seen from the front, +y to the viewer's left
    def side(s, P, d=.08, r=0): return s._shape(P, (0, 2), d, r)        # outlines (x, z) as seen from the side
    def plan(s, P, d=.06, r=0): return s._shape(P, (0, 1), d, r)        # outlines (x, y) as seen from above
    def _shape(s, P, ax, d, r):
        P = [tuple(p) for p in P]; g = Polygon(P)
        if r: g = g.buffer(-r, join_style=2).buffer(r, quad_segs=3)
        P = fine(list(g.exterior.coords)[:-1], d); Pc = [(p[0], p[1]) for p in P]
        if ax[0] == 1 or ax[1] == 1: j = 0 if ax[0] == 1 else 1; Pc = [tuple(max(q, 0) if k == j else q for k, q in enumerate(p)) for p in Pc]
        return Polygon(s._see(ax, Pc)).buffer(0)
    def before(s, x, n=160):
        """everything ahead of the upright plane at x, down the sides and over the roof. Measured on the flat pieces that the sheet is made of, and with a corner wherever
        the border goes over an edge between two of them: so it is one straight line on the finished front, also where the surface folds in at the foot"""
        N = s.sheet(); X = lambda t, v: N.at(t, v)[0]
        def root(f, lo, hi):
            for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < x else (lo, m)
            return (lo + hi) / 2
        def thin(P):
            """without the corners that lie on a straight line"""
            out = [P[0]]
            for a, b in zip(P[1:], P[2:]):
                o = out[-1]; d = np.hypot(b[0] - o[0], b[1] - o[1])
                if abs((a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])) > 2e-5 * d: out.append(a)
            return out + [P[-1]]
        ts, vs = N.ts, N.vs; k = lambda t: int(np.clip(np.searchsorted(ts, t, "right") - 1, 0, len(ts) - 2)); a = []
        for q in sorted({*np.round(np.arange(s.zb, s.sh, .004), 5), *(v for v in vs if v <= s.sh), s.sh}): a.append((root(lambda t: X(t, q), 0, s.te), float(q)))
        full = [a[0]]                                                       # and where it goes over the slanting edge inside a field of the grid
        for (t0, v0), (t1, v1) in zip(a, a[1:]):
            i, j = k((t0 + t1) / 2), int(np.clip(np.searchsorted(vs, (v0 + v1) / 2, "right") - 1, 0, len(vs) - 2)); g = lambda t, v: (t - ts[i]) / (ts[i + 1] - ts[i]) - (v - vs[j]) / (vs[j + 1] - vs[j]); g0, g1 = g(t0, v0), g(t1, v1)
            if g0 * g1 < 0: v = root(lambda q: x + (g(root(lambda t: X(t, q), 0, s.te), q)) * (1 if g1 > g0 else -1), v0, v1); full.append((root(lambda t: X(t, v), 0, s.te), v))
            full.append((t1, v1))
        b = []
        for t in np.linspace(full[-1][0], 0, n)[1:]: b.append((float(t), float(root(lambda v: X(t, v), s.sh, s.vf))))
        return Polygon([(0, s.zb)] + thin(full) + thin(b)).buffer(0)
    def t_x(s, x): return float(np.interp(x, s._px, s._pt))             # place on the side at x
    def line(s, P, d=.05):
        """places along a line of points (x, y, z) in space"""
        P = np.asarray(P, float); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, c[-1], max(2, int(c[-1] / d) + 1)); return [s.near(p)[:2] for p in np.stack([Q(c, P[:, k])(q) for k in range(3)], -1)]
    def sheet(s): return Sheet(s.ts, s.vs, s.point, s.normal, s.zb)
    def tv(s, P):
        """places (t, v) under points of the +y half, and their distance from the surface"""
        d, i = s._tree.query(P); t, v = s._tt.flat[i].copy(), s._vv.flat[i].copy(); h = .004
        for _ in range(3):
            e = P - s.point(t, v); a = (s.point(t + h, v) - s.point(t - h, v)) / (2 * h); b = (s.point(t, v + h) - s.point(t, v - h)) / (2 * h); aa, bb, ab = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1); D = aa * bb - ab * ab; k = D > 1e-3; D = np.where(k, D, 1); p, q = (e * a).sum(1), (e * b).sum(1)
            t = np.clip(t + np.where(k, np.clip((p * bb - q * ab) / D, -.02, .02), 0), 0, s.te); v = np.clip(v + np.where(k, np.clip((q * aa - p * ab) / D, -.02, .02), 0), s.zb, s.vf)
        return np.c_[t, v], np.linalg.norm(P - s.point(t, v), axis=1)
    def ring(s, t=None):
        """section of the shell at its rear end, foot to middle line: [(y, z)]"""
        return [(float(y), float(z)) for _, y, z in s.point(s.te if t is None else t, np.asarray(s.vs))]
    even = False
    def _blend(s, t, v):
        T, V = np.array(s.ts, float), np.array(s.vs, float); N = s.normal(*np.meshgrid(T, V, indexing="ij")); i = np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2); j = np.clip(np.searchsorted(V, v, "right") - 1, 0, len(V) - 2)
        a, b = ((t - T[i]) / (T[i + 1] - T[i]))[:, None], ((v - V[j]) / (V[j + 1] - V[j]))[:, None]; p, q, r, w = N[i, j], N[i + 1, j], N[i + 1, j + 1], N[i, j + 1]
        n = np.where(a >= b, p + a * (q - p) + b * (r - q), p + b * (w - p) + a * (r - w)); return n / np.linalg.norm(n, axis=-1, keepdims=True)
    def border(s, P, d=.02):
        """places along an even curve through points (y, z) seen from the front, two of them never closer than d"""
        P = np.asarray(P, float); c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, c[-1], int(c[-1] / .005)); f = np.stack([Q(c, P[:, k])(q) for k in (0, 1)], -1); e = 30
        w = np.r_[2 * f[0] - f[e:0:-1], f, 2 * f[-1] - f[-2:-e - 2:-1]]; f = _blur(w, 5, axis=0)[e:-e]; tv = s._see((1, 2), f); w = np.r_[2 * tv[0] - tv[e:0:-1], tv, 2 * tv[-1] - tv[-2:-e - 2:-1]]; tv = _blur(w, 5, axis=0)[e:-e]; return [tuple(map(float, r)) for r in tv[::max(1, round(d / .005))]] + [tuple(map(float, tv[-1]))]
    def normals(s, P, tol=.03):
        """directions of the surface at points of the mesh. even: the ones of the grid, blended across its triangles, so that a cut through a triangle never shows in the shading"""
        q = np.c_[P[:, 0], np.abs(P[:, 1]), P[:, 2]]; tv, d = s.tv(q); n = s.normal(*tv.T) if not s.even else s._blend(*tv.T); n[:, 1] *= np.where(P[:, 1] < 0, -1, 1); n[d > tol] = np.nan; return n
def fine(P, d=.04):
    out = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, int(np.ceil(np.hypot(a[0] - b[0], a[1] - b[1]) / d))); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out
def _split(a, b, s):
    a, b = np.array(a), np.array(b); u = [0.] + sorted(float((g - a[k]) / (b[k] - a[k])) for k, L in ((0, s.ts), (1, s.vs)) for g in L if min(a[k], b[k]) + 1e-6 < g < max(a[k], b[k]) - 1e-6); return [tuple(a + (b - a) * w) for w in u]
class Sheet:
    """A curved sheet given by a grid of points and their outward directions; shapes in (t, v) are cut along the grid, so they lie in the surface"""
    def __init__(s, ts, vs, f, nf, zb=-9): s.ts, s.vs = np.array(ts, float), np.array(vs, float); s.G = f(s.ts[:, None], s.vs[None]); s.N = nf(*np.meshgrid(s.ts, s.vs, indexing="ij")); s.zb = zb
    def at(s, t, v, off=0.):
        """point of the mesh itself (flat between the grid lines), off metres proud of it"""
        i = int(np.clip(np.searchsorted(s.ts, t, "right") - 1, 0, len(s.ts) - 2)); j = int(np.clip(np.searchsorted(s.vs, v, "right") - 1, 0, len(s.vs) - 2)); a = (t - s.ts[i]) / (s.ts[i + 1] - s.ts[i]); b = (v - s.vs[j]) / (s.vs[j + 1] - s.vs[j])
        f = lambda g: g[i, j] + a * (g[i + 1, j] - g[i, j]) + b * (g[i + 1, j + 1] - g[i + 1, j]) if a >= b else g[i, j] + b * (g[i, j + 1] - g[i, j]) + a * (g[i + 1, j + 1] - g[i, j + 1])
        return f(s.G) + (f(s.N) * off if off else 0)
    def lay(s, M, mat, shape, side, off=0., inner=False):
        if shape.is_empty: return
        t0, v0, t1, v1 = shape.bounds; shapely.prepare(shape)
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
                            if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-8: M.tri(mat, *(A(x, side * y, z) for x, y, z in p))
    def edge(s, M, mat, shape, side, o0, o1, open_foot=False, upto=9.):
        """wall round a shape between two distances from the surface; none along the middle line, where the two halves meet, nor beyond t = upto"""
        for g in shapely.get_parts(shape):
            if g.geom_type != "Polygon": continue
            for ring, w in [(g.exterior, 1)] + [(r, -1) for r in g.interiors]:
                R = list(ring.coords); c = [p for a, b in zip(R, R[1:]) for p in _split(a, b, s)] + [R[0]]; c = c if ring.is_ccw == (w > 0) else c[::-1]
                for a, b in zip(c, c[1:]):
                    if abs(a[0]) < 1e-6 and abs(b[0]) < 1e-6 or open_foot and max(a[1], b[1]) < s.zb + 1e-6 or min(a[0], b[0]) > upto: continue
                    q = [s.at(*a, o0), s.at(*b, o0), s.at(*b, o1), s.at(*a, o1)]; q = [A(x, side * y, z) for x, y, z in q]; M.quad(mat, *(q if side < 0 else q[::-1]))
    def raised(s, M, mat, shape, side, off, base=0., wall=None): s.lay(M, mat, shape, side, off); s.edge(M, wall or mat, shape, side, base, off)
    def paint(s, M, layers, side, area):
        """layers [(material, shape)]: a later one covers the earlier ones; material None leaves a hole"""
        left = area
        for m, q in reversed(layers):
            p = q.intersection(left); left = left.difference(q)
            if m and not p.is_empty: s.lay(M, m, p, side)
def seal(M, tol=.0022, weld=.0004):
    """closes hairline seams: a point that lies on the open edge of a neighbouring triangle becomes a corner of that triangle as well"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    V, back = np.unique(np.array([p for L in M.t.values() for t in L for p in t]), axis=0, return_inverse=True); pr = cKDTree(V).query_pairs(weld, output_type="ndarray"); c = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(V), len(V))))[1]
    W = V[np.unique(c, return_index=True)[1]][c][back.ravel()].reshape(-1, 3, 3); i = 0                   # points closer than weld are one point
    for m, L in M.t.items():
        q = W[i:i + len(L)]; i += len(L); M.t[m] = [tuple(t) for t in q if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9]
    for _ in range(3):
        F = [(m, t) for m, L in M.t.items() for t in L]; K = [[tuple(np.round(p * 1e5).astype(int)) for p in t] for _, t in F]; n = {}
        for k in K:
            for a in range(3): e = tuple(sorted((k[a], k[(a + 1) % 3]))); n[e] = n.get(e, 0) + 1
        P = {}
        for (_, t), k in zip(F, K):
            for a in range(3):
                if n[tuple(sorted((k[a], k[(a + 1) % 3])))] == 1: P[k[a]] = t[a]; P[k[(a + 1) % 3]] = t[(a + 1) % 3]
        V = np.array(list(P.values())); tree = cKDTree(V); T = {m: [] for m in M.t}; done = 0
        for (m, t), k in zip(F, K):
            cut = None
            for a in range(3):
                p, q = t[a], t[(a + 1) % 3]
                if n[tuple(sorted((k[a], k[(a + 1) % 3])))] != 1: continue
                d = q - p; l = float(np.linalg.norm(d))
                if l < .006: continue
                on = []
                for i in tree.query_ball_point((p + q) / 2, l / 2):
                    u = float(np.dot(V[i] - p, d)) / l / l
                    if .002 < u * l < l - .002 and np.linalg.norm(V[i] - p - u * d) < tol: on.append((u, i))
                if on: cut = (a, [V[i] for _, i in sorted(on)]); break
            if cut is None: T[m].append(t); continue
            a, on = cut; c = t[(a + 2) % 3]; R = [t[a]] + on + [t[(a + 1) % 3]]; done += 1; T[m] += [(R[i], R[i + 1], c) for i in range(len(R) - 1)]
        M.t.clear(); M.t.update(T)
        if not done: break
