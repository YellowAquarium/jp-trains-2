"""A long Shinkansen nose as one smooth surface: a table of key points round half of each cross section, joined by smooth curves both ways.
A set gives its own table; everything is in metres, x behind the tip, y from the middle, z above the rail."""
import numpy as np
from scipy.interpolate import PchipInterpolator as Q, Akima1DInterpolator as Ak
from scipy.ndimage import gaussian_filter1d as _blur

class Soft:
    """A curve along the nose through the table's points, evened out a little so that no bend shows at a table row"""
    def __init__(s, xs, ys, w=.25, calm=(1.0, 2.5), early=0):
        q = Q(xs, ys); s.x = np.arange(xs[0], xs[-1] + 1e-9, .02); v = q(s.x); n = 60
        e = np.r_[2 * v[0] - v[n:0:-1], v, 2 * v[-1] - v[-2:-n - 2:-1]]; b = _blur(e, w / .02)[n:-n]
        if early:                                          # ahead of that the curve bends like a root, so it is evened out over the root of x
            u = np.arange(np.sqrt(xs[0]), 2.2, .005); f = q(u * u); f = _blur(np.r_[2 * f[0] - f[n:0:-1], f, 2 * f[-1] - f[-2:-n - 2:-1]], early / .005)[n:-n]; v = np.where(s.x < u[-1] ** 2, np.interp(np.sqrt(s.x), u, f), v)
        k = np.clip((s.x - calm[0]) / (calm[1] - calm[0]), 0, 1); s.v = v * (1 - k) + b * k
    def __call__(s, x): return np.interp(x, s.x, s.v)

class Surface:
    """table {x: [(y, z), ...]} with the same number of key points in every row, from the middle of the top to the middle of the bottom.
    sub: faces between one key point and the next. sharp: key points where the section keeps its edge."""
    def __init__(s, table, sub, top=None, sharp=(), blur=.045, soft=.25, calm=(1.0, 2.5), early=0):
        s.X = np.array(sorted(table)); s.K = np.array([table[x] for x in s.X], float); s.n = s.K.shape[1]; s.sub = sub; s.top = top; s.sharp = [0, *sharp, s.n - 1]; s.blur = blur
        s.C = [[Soft(s.X, s.K[:, j, k], soft, calm, early) for k in (0, 1)] for j in range(s.n)]; s.knots = np.r_[0, np.cumsum(sub)]; s.nt = int(s.knots[-1])
    def keys(s, x):
        k = np.array([[float(c(x)) for c in p] for p in s.C]); k[0, 0] = 0; k[-1, 0] = 0
        if s.top: k[0, 1] = s.top(x)
        return k
    def half(s, x, ts):
        """points (y, z) of half a section at the places ts (0 .. nt)"""
        K = s.keys(x); w_ = float(s.blur(x)) if callable(s.blur) else s.blur; ts = np.asarray(ts, float); out = np.empty((len(ts), 2))
        for a, b in zip(s.sharp, s.sharp[1:]):
            k = K[a:b + 1]; d = np.maximum(np.hypot(*np.diff(k, axis=0).T), 1e-5); c = np.r_[0, np.cumsum(d)]; t0, t1 = s.knots[a], s.knots[b]; m = (ts >= t0) & (ts <= t1)
            u = np.interp(ts[m], s.knots[a:b + 1], c); q = np.linspace(0, c[-1], 301)
            for w in (0, 1):
                sg = -1 if w == 0 else 1
                kk, cc = k[:, w], c
                if a == 0 and len(k) > 2: kk = np.r_[sg * k[2, w], sg * k[1, w], kk]; cc = np.r_[-c[2], -c[1], cc]               # mirrored at the middle line
                if b == s.n - 1 and len(k) > 2: kk = np.r_[kk, sg * k[-2, w], sg * k[-3, w]]; cc = np.r_[cc, 2 * c[-1] - c[-2], 2 * c[-1] - c[-3]]
                v = Ak(cc, kk, method="makima")(q) if len(cc) > 2 else np.interp(q, cc, kk); N = 80
                lo = sg * v[N:0:-1] if a == 0 else 2 * v[0] - v[N:0:-1]; hi = sg * v[-2:-N - 2:-1] if b == s.n - 1 else 2 * v[-1] - v[-2:-N - 2:-1]
                v = _blur(np.r_[lo, v, hi], min(w_, .02 * c[-1]) / max(q[1], 1e-9))[N:-N]; out[m, w] = np.interp(u, q, v)
        out[ts == 0, 0] = 0; out[ts == s.nt, 0] = 0; out[:, 0] = np.maximum(out[:, 0], 0); return out
