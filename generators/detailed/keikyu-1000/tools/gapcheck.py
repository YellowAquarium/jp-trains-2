"""Cab corner gap check. For every open edge (edge used by one triangle only) on the cab end of a car, casts rays
from many outside viewpoints at a point just across the edge and reports where the ray goes deeper than DEPTH
past the surface without hitting anything (a see-through slit or hole).
usage: python3 gapcheck.py RENDER_DIR CAR.glb [CAR.glb ...]   (glTF axes: X along the car, Y up, Z sideways)"""
import sys, numpy as np
import os; sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
import render as R
DEPTH = 0.025          # m past the expected surface (a ray through a slit reaches the cab inside, far deeper)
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
# the Keikyu New 1000 cab shell: face outline, ring behind it and the body section at the end of the corner
R0H = [(1.2, 0.9), (1.2, 1.05), (1.2, 1.2), (1.2, 1.55), (1.2, 2.95), (1.17, 3.13), (1.1, 3.26), (0.95, 3.35), (0.5, 3.41), (0.0, 3.42)]
R1H = [(np.float64(1.313), np.float64(0.9)), (np.float64(1.313), np.float64(1.05)), (np.float64(1.334), np.float64(1.2)), (np.float64(1.341), np.float64(1.55)), (np.float64(1.341), np.float64(3.056)), (np.float64(1.311), np.float64(3.222)), (np.float64(1.213), np.float64(3.345)), (np.float64(0.95), np.float64(3.456)), (np.float64(0.514), np.float64(3.527)), (np.float64(0.0), np.float64(3.547))]
R2H = [(1.36, 0.9), (1.36, 1.05), (1.39, 1.2), (1.4, 1.55), (1.4, 3.1), (1.37, 3.26), (1.26, 3.38), (0.95, 3.5), (0.52, 3.575), (0.0, 3.6)]
def _segdist(q, poly):
    best = 9.0
    for (a, b) in zip(poly, poly[1:]):
        a = np.array(a); b = np.array(b); d = b - a
        t = np.clip((q - a) @ d / (d @ d), 0, 1); best = min(best, np.linalg.norm(q - (a + t * d)))
    return best
def in_seam_band(p, tol=0.035):
    """True if p (glTF axes) lies on the band where the cab face meets the corner and the side"""
    if not (0.20 < p[0] < 1.00 and 0.88 < p[1] < 3.70): return False
    f = 1.0
    q = np.array([abs(p[2]) / f, p[1]])
    return min(_segdist(q, h) for h in (R0H, R1H, R2H)) < tol
HALFP = R2H
def _env(poly, z):
    zs = [b for _, b in poly]; ys = [a for a, _ in poly]
    if z < zs[0] or z > zs[-1]: return -1.0
    return float(np.interp(z, zs, ys))
def inside_envelope(p):
    """True if p lies inside the cab shell (a slit leads into the car); False beyond the outer surface. The Keikyu corner
    is a quarter ellipse from the face outline R0 (at the face) to the body section R2 (at XN): across it follows sin,
    along the car 1 - cos, so the shell's half width at p's distance behind the face is found from that curve."""
    x, z, y = p[0], p[1], abs(p[2])
    xf = 0.30 if z < 1.93 else 0.30 + (z - 1.93) * 0.15
    XN = 0.90
    w0, w2 = _env(R0H, z), _env(R2H, z)
    if w0 < 0: return False
    bw = lambda u: 0.12 * min(u / 1.20, 1.0) ** 2.2          # the face bows back towards its edges
    if y <= w0: return x >= xf + bw(y) - 1e-4                # in front of the face: outside
    xe = xf + bw(w0)
    if x < xe - 1e-4: return False
    ca = min(1.0, max(0.0, (x - xe) / (XN - xe)))
    sa = np.sin(np.arccos(1.0 - ca))
    return y < w0 + (w2 - w0) * sa + 0.0005
def check(path, region=(0.0, 1.05), lat=1.05, zr=(0.85, 3.62)):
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
