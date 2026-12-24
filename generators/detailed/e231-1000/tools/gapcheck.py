"""Cab corner gap check. For every open edge (edge used by one triangle only) on the cab end of a car, casts rays
from many outside viewpoints at a point just across the edge and reports where the ray goes deeper than DEPTH
past the surface without hitting anything (a see-through slit or hole).
usage: python3 gapcheck.py RENDER_DIR CAR.glb [CAR.glb ...], with CAB_SHELL_DIR set to the folder that holds the set's e231_shell.py and lowpoly_kit.py   (glTF axes: X along the car, Y up, Z sideways)"""
import sys, numpy as np
import os; sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
import render as R
DEPTH = 0.025          # m past the expected surface (a ray through a slit reaches the cab inside, far deeper)
TAPER = float(os.environ.get("CAB_TAPER", 1.0))   # length over which the cab narrows; 1.43 for cars made by texture_pass.py
OFF = 0.0015           # m across the open edge
def tris_of(path):
    parts = R.load_glb(path)[0]
    T = []; M = []
    for o in parts:
        P = o["P"].reshape(-1, 3, 3); T.append(P); M += [o["name"]] * len(P)
    return np.concatenate(T).astype(np.float64), np.array(M)
def raycast(O, D, T):
    """first hit distance for each ray (O, D: n x 3) against triangles T (m x 3 x 3); inf if none"""
    v0, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    out = np.full(len(O), np.inf)
    for k in range(0, len(O), 256):
        o = O[k:k + 256, None, :]; d = D[k:k + 256, None, :]
        p = np.cross(d, e2[None]); det = np.einsum("ijk,jk->ij", p, e1)
        ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = o - v0[None]; u = np.einsum("ijk,ijk->ij", s, p) * inv
        q = np.cross(s, e1[None]); v = np.einsum("ijk,ijk->ij", d, q) * inv
        t = np.einsum("jk,ijk->ij", e2, q) * inv
        hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-6)
        out[k:k + 256] = np.where(hit, t, np.inf).min(1)
    return out
# the E231 cab shell (shared by every E231 set): face outline, middle ring and the body section behind the corner
R0H = [(1.34, 0.93), (1.38, 1.30), (1.40, 1.55), (1.40, 3.10), (1.34, 3.26), (1.20, 3.36), (0.95, 3.42), (0.52, 3.45), (0.0, 3.46)]
R1H = [(1.36, 0.93), (1.41, 1.30), (1.455, 1.55), (1.455, 3.12), (1.40, 3.29), (1.27, 3.40), (0.98, 3.49), (0.54, 3.55), (0.0, 3.57)]
R2H = [(1.37, 0.93), (1.42, 1.30), (1.475, 1.55), (1.475, 3.10), (1.43, 3.28), (1.30, 3.41), (1.00, 3.53), (0.55, 3.625), (0.0, 3.655)]
try:                                                      # the rebuilt shell (e231_shell.py), when it is next to the generator
    sys.path[1:1] = [os.environ.get("CAB_SHELL_DIR", ""), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; import e231_shell as _S
    R0H = [a for a, _ in _S.LOW + _S.TOP]; R2H = [b for _, b in _S.LOW + _S.TOP]; R1H = [((a[0] + 2 * b[0]) / 3, (a[1] + 2 * b[1]) / 3) for a, b in _S.LOW + _S.TOP]; TAPER = float(os.environ.get("CAB_TAPER", 1.43)); BAND = 0.09
except ImportError: BAND = 0.035
def _segdist(q, poly):
    best = 9.0
    for (a, b) in zip(poly, poly[1:]):
        a = np.array(a); b = np.array(b); d = b - a
        t = np.clip((q - a) @ d / (d @ d), 0, 1); best = min(best, np.linalg.norm(q - (a + t * d)))
    return best
def in_seam_band(p, tol=None):
    tol = BAND if tol is None else tol
    """True if p (glTF axes) lies on the band where the cab face meets the corner and the side"""
    if not (-0.05 < p[0] < 0.55 and 0.88 < p[1] < 3.70): return False
    f = 0.95 + 0.05 * min(1.0, max(0.0, p[0] / TAPER))
    q = np.array([abs(p[2]) / f, p[1]])
    return min(_segdist(q, h) for h in (R0H, R1H, R2H)) < tol
try: from lowpoly_kit import HALF as HALFP
except ImportError: HALFP = R2H[:0] + [(1.30, 1.05)] + R2H[1:]
def _env(poly, z):
    zs = [b for _, b in poly]; ys = [a for a, _ in poly]
    if z < zs[0] or z > zs[-1]: return -1.0
    return float(np.interp(z, zs, ys))
def inside_envelope(p):
    """True if p lies inside the body section (a slit leads into the car); False on an outer silhouette edge"""
    f = 0.95 + 0.05 * min(1.0, max(0.0, p[0] / TAPER))
    return abs(p[2]) / f < max(_env(R1H, p[1]), _env(HALFP, p[1])) + 0.002
def check(path, region=(-0.3, 0.72), lat=1.05, zr=(0.85, 3.62)):
    T, M = tris_of(path)
    c = T.mean(1)
    # cab end region: x < 0.72 (the face, the corner and the start of the side), outer part of the width
    sel = (c[:, 0] > region[0]) & (c[:, 0] < region[1]) & (np.abs(c[:, 2]) > lat) & (c[:, 1] > zr[0]) & (c[:, 1] < zr[1])
    keep = (T[:, :, 0].min(1) < 2.5)          # targets for the rays: everything that reaches the cab end
    TT = T[keep]
    R_ = T[sel]; MR = M[sel]
    key = lambda p: tuple(np.round(p * 1e4).astype(np.int64))
    cnt = {}
    for t in R_:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((key(t[a]), key(t[b])))); cnt[k] = cnt.get(k, 0) + 1
    # count edges against all near triangles too (an edge shared with a triangle outside the region is not open)
    for t in T[keep & ~sel]:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((key(t[a]), key(t[b]))))
            if k in cnt: cnt[k] += 1
    dirs = []
    for az in np.radians([-80, -60, -40, -20, 0, 20, 40, 60, 80]):
        for el in np.radians([-35, -10, 15, 40]):
            dirs.append((np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)))
    dirs = np.array(dirs)
    bad = []
    for t, m in zip(R_, MR):
        n = np.cross(t[1] - t[0], t[2] - t[0]); ln = np.linalg.norm(n)
        if ln < 1e-12: continue
        n /= ln
        cen = t.mean(0)
        nn = n
        # outward: away from the car's centre line (lateral) and forwards (-x) at the cab end
        outw = np.array([-0.6, 0.0, np.sign(cen[2])])
        if n @ outw < 0: n = -n
        # an overlay (stripe, gutter, trim) has the body skin just behind it; its free edges are not holes
        back = raycast((cen - n * 0.0015)[None], (-n)[None], TT)[0]
        if back < 0.030:
            continue
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((key(t[a]), key(t[b]))))
            if cnt.get(k, 0) != 1: continue
            e = t[b] - t[a]; L = np.linalg.norm(e)
            if L < 0.004: continue
            other = t[3 - a - b]
            perp = np.cross(n, e / L)
            if perp @ (other - t[a]) > 0: perp = -perp      # point away from this triangle
            for f in (0.2, 0.5, 0.8):
                p = t[a] + e * f + perp * OFF
                if not in_seam_band(p) or not inside_envelope(p): continue
                ds = dirs[(dirs @ n) < -0.5]                  # rays travelling into the surface, up to 60 degrees off square
                if not len(ds): continue
                O = p[None] - ds * 3.0
                hit = raycast(O, ds, TT)
                deep = np.isfinite(hit) & (hit > 3.0 + DEPTH)   # into the car and on to something inside it; no hit at all = a convex silhouette edge
                if deep.any():
                    bad.append((m, p, int(deep.sum()), len(ds)))
    return bad, int(sel.sum())
if __name__ == "__main__":
    for path in sys.argv[2:]:
        bad, n = check(path)
        name = path.split("/")[-1]
        print(f"{name}: {n} triangles checked, {len(bad)} see-through points")
        for m, p, k, tot in bad[:400]:
            print(f"   {m:10s} x={p[0]:.3f} up={p[1]:.3f} side={p[2]:+.3f}  {k}/{tot} rays through")
