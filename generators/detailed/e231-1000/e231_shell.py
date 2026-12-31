"""Cab shell of the E231 suburban and commuter family: a rim of even width round the black glass, soft top corners, and behind the rim
one upright slab with a straight back edge, level with the roof (slab="level": E231-1000) or a little proud of it (slab=True: E231-0, -500
and 209-500), or a smooth domed roof. Shared shape; lamps, displays and stripes belong to each set.

In a set's build_cab(M, ...):
    import e231_shell as S
    S.shell(M, stripes, slab="level")   # rim, corners, slab, front plate with the openings for the glass and the lamp band
    S.skirt(M); S.coupler(M); S.brackets(M)
The space between the skirt and the body is open: never fill it with a block. shell() closes the underside of the cab, and
everything that crosses the gap (drawbar, brackets) runs up to the frame.
Openings: S.GL (glass, at S.xf(z) + S.GLASS_IN) and S.LB (lamp band). Pass lamp_band=None, or another outline, where a set differs.
Before writing the car, narrow the cab with S.taper: M.mapped(lambda p: A(p[0], p[1] * S.taper(p[0]), p[2])).
stripes: [(z0, z1, material), ...] that run round the corners. shell_mat, roof_mat: material names (add them to MAT).
The body behind starts at x = S.XN with lowpoly_kit's normal section, so side panels and roof_strip join it without a gap."""
import numpy as np
from lowpoly_kit import A, HALF, clipz

XN = 0.515                   # the shell ends here: the grey roof, the green band above the windows and the normal body all begin on this line
GLASS_IN = 0.018             # the glass sits this far behind the front plate
RIM = 0.058                  # width of the rim round the glass
LIP = 0.035                  # radius of the rim's rounded front edge
RIM_BACK = 0.135             # at the top, the roof colour starts this far behind the front edge
SEAM = {0: 1.0, 1: 0.985, 2: 0.90, 3: 0.77, 4: 0.62, 5: 0.47, 6: 0.37}      # round the corner that line runs back to XN: share of the way, for each point of TOP from the side up
KINKS = (1.06, 1.82)         # heights where the front bends
def xf(z): return (1.06 - z) * 0.50 if z < 1.06 else 0.0 if z < 1.82 else (z - 1.82) * 0.085
def taper(x): return 0.95 + 0.05 * float(np.clip(x / 1.43, 0, 1))

# front outline (half, from the bottom up) and the body point each one runs back to
LOW = [((1.34, 0.93), (1.37, 0.93)), ((1.38, 1.30), (1.42, 1.30)), ((1.40, 1.55), (1.475, 1.55))]
TOP = [((1.400, 3.100), (1.475, 3.100)), ((1.389, 3.180), (1.451, 3.190)), ((1.355, 3.246), (1.435, 3.250)), ((1.300, 3.296), (1.365, 3.310)), ((1.216, 3.336), (1.300, 3.365)), ((1.100, 3.370), (1.150, 3.415)),
       ((0.920, 3.402), (1.000, 3.465)), ((0.550, 3.440), (0.550, 3.550)), ((0.280, 3.456), (0.275, 3.5625)), ((0.0, 3.461), (0.0, 3.575))]
# slab=True: the slab's own back edge, one smooth curve over the shoulder and 2 to 3.5 cm proud of the roof, for each point of TOP
SLAB = [(1.475, 3.100), (1.475, 3.180), (1.461, 3.250), (1.405, 3.322), (1.325, 3.384), (1.170, 3.442), (1.008, 3.485), (0.553, 3.571), (0.276, 3.589), (0.0, 3.595)]
FINER = {3: (0.5,), 4: (0.5,), 5: (0.5,), 6: (0.33, 0.67), 7: (0.5,), 8: (0.5,)}      # more points on that curve: after which one, and how far along
# slab="level": the joint between slab and roof is one smooth curve within 7 mm of the roof's own outline, which is made of straight parts. A point for each
# of TOP from the third on, with the finer ones between; roof_join() is the first length of roof, from this curve to the outline.
LEVEL = [(1.435, 3.25), (1.3677, 3.313), (1.333, 3.3376), (1.2964, 3.359), (1.225, 3.3912), (1.1509, 3.4173), (1.0753, 3.44), (0.999, 3.4606), (0.8518, 3.4961), (0.6987, 3.5258), (0.5493, 3.5477), (0.4125, 3.5614), (0.2753, 3.5696), (0.1377, 3.5737), (0.0, 3.575)]
JOINT = 0.008                # width of the thin joint between the slab and the body, all the way round
def _slab(level=False):
    """TOP with the finer points, as (front, slab, roof): straight between the points of the front and the roof, curved along the slab.
    level: the slab's back edge is the outline of the body: up the green band to 3.18 m, over the gutter onto the roof, and along the roof (LEVEL)."""
    if level:
        F, B = ([np.array(v[k], float) for v in TOP] for k in (0, 1)); B[1] = np.array((1.475, 3.180)); out = [(F[i], B[i], B[i]) for i in (0, 1)]
        for i in range(2, len(F)):
            for t in (0, *FINER.get(i, ())): j = min(i + 1, len(F) - 1); out.append((F[i] + (F[j] - F[i]) * t, np.array(LEVEL[len(out) - 2]), B[i] + (B[j] - B[i]) * t))
        return out
    F, B, P = (np.array(v, float) for v in ([a for a, _ in TOP], [b for _, b in TOP], SLAB)); B[1] = (np.interp(3.18, [3.10, 3.25], [1.475, 1.435]), 3.18); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; d = np.gradient(P, l, axis=0); d[0] = (0, 1); d[-1] = (-1, 0); out = []
    for i in range(len(P)):
        out.append((F[i], P[i], B[i]))
        for t in FINER.get(i, ()):
            h = l[i + 1] - l[i]; c = P[i] * (1 + 2 * t) * (1 - t) ** 2 + d[i] * h * t * (1 - t) ** 2 + P[i + 1] * t * t * (3 - 2 * t) + d[i + 1] * h * t * t * (t - 1)
            out.append((F[i] + (F[i + 1] - F[i]) * t, c, B[i] + (B[i + 1] - B[i]) * t))
    return out
def roof_join(M, x1, x0=XN, roof_mat="roof"):
    """slab="level": the first length of roof above 3.25 m, from the slab's smooth back edge at x0 to the roof's own outline at x1. Use it in place of roof_strip there."""
    B = [np.array(b, float) for _, b in TOP[2:]]; R = _slab(True)[2:]; at = [next(k for k, r in enumerate(R) if np.allclose(r[2], b)) for b in B]
    for b0, b1, i, j in zip(B, B[1:], at, at[1:]):            # the points of the curve fan out to the two corners of the outline, so that no point lies on another's edge
        C = [r[1] for r in R[i:j + 1]]; m = len(C) // 2; F = [(b0, C[k], C[k + 1]) for k in range(m)] + [(b0, C[m], b1)] + [(b1, C[k], C[k + 1]) for k in range(m, len(C) - 1)]
        for s in (-1, 1):
            for T in F: q = [A(x1 if any(p is b for b in (b0, b1)) else x0, s * p[0], p[1]) for p in T]; M.tri(roof_mat, *(q if s < 0 else q[::-1]))
def _split(P, zs):
    """extra points where a straight part crosses one of the heights zs"""
    out = [P[0]]
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        for z in sorted(zs):
            if a0[1] + 1e-6 < z < a1[1] - 1e-6: f = (z - a0[1]) / (a1[1] - a0[1]); out.append(((a0[0] + (a1[0] - a0[0]) * f, z), (b0[0] + (b1[0] - b0[0]) * f, b0[1] + (b1[1] - b0[1]) * f)))
        out.append((a1, b1))
    return out
def _glass():
    """the glass outline: the front outline moved in by RIM at the top and sides, rounded lower corners"""
    T = np.array([p for p, _ in TOP]); d = np.gradient(T, axis=0); n = np.c_[-d[:, 1], d[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; n[0] = (-1, 0); n[-1] = (0, -1); q = T + n * RIM
    y, z, r = q[0, 0], 1.83, 0.20; low = [(y - r + r * np.cos(a), z + r + r * np.sin(a)) for a in np.radians([-90, -67, -45, -22, 0])]; h = low + [tuple(p) for p in q]
    return h + [(-a, b) for a, b in h[:-1][::-1]]          # anticlockwise from the lower right corner
GL = [(float(a), float(b)) for a, b in _glass()]
def rounded(y0, y1, z0, z1, r, n=3):
    out = []
    for cy, cz, a0 in ((y1 - r, z0 + r, -90), (y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180)): out += [(cy + r * np.cos(np.radians(a0 + 90 * k / n)), cz + r * np.sin(np.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out
LB = rounded(-1.33, 1.33, 1.13, 1.365, 0.08)

def shell(M, stripes=(), glass=GL, lamp_band=LB, shell_mat="shell", roof_mat="roof", notch=0.40, base="dark", across=False, slab=False):
    """rim, corners and dome, then the front plate with its openings. notch: half width of the black cut-out for the coupler. base: the underside of the cab, seen through the gap over the skirt.
    lamp_band: one opening or a list of them. across: the glass opening may run over the bends of the front.
    slab: the shell is one slab with a straight, upright back edge at XN, from the foot over the shoulder to the top. "level": nothing stands out,
    the slab runs straight on into the sides and the roof, with only a thin joint between them (E231-1000). True: a little proud of the roof
    that starts right behind it (E231-0, -500 and 209-500). Without it the roof colour runs forward to RIM_BACK behind the front edge."""
    zs = set(KINKS) | {z for a, b, _ in stripes for z in (a, b)}; level = slab == "level"; fine = _slab(level); top = [(a, b) for a, b, _ in fine] if slab else TOP
    H = _split(LOW + top, zs); n = len(H); up = n - len(top) + 1       # from this point on the body behind is roof
    F = np.array([a for a, _ in H]); B = np.array([b for _, b in H]); D = np.linalg.norm(B - F, axis=1); dr = (B - F) / D[:, None]; x0 = np.array([xf(z) for z in F[:, 1]]); L = np.minimum(LIP, 0.6 * D); dep = XN - x0
    t1, t2 = np.radians(35), np.radians(68); R = [(x0, 0 * D), (x0 + LIP * (1 - np.cos(t1)), L * np.sin(t1)), (x0 + LIP * (1 - np.cos(t2)), L * np.sin(t2))]; xs, rs = R[-1]
    full = 2.0
    if slab:                                 # over the top the slab runs almost level from its back edge and bends down close to the front
        full = 2 + (1.6 if level else 0.7) * np.clip((np.arange(n) - (n - len(top))) / (6 if level else 3), 0, 1); U = [np.full(n, u) for u in (0.09, 0.22, 0.42, 0.68, 1.0)]
    else:
        u3 = (RIM_BACK - (xs - x0)) / (XN - xs)
        for j, u in SEAM.items(): u3[n - len(TOP) + j] = max(u, u3[n - len(TOP) + j]) if u < 1 else u3[n - len(TOP) + j]
        U = [u3, u3 + (1 - u3) * 0.5, np.ones(n)]
    for u in U: R.append((xs + (XN - xs) * u, rs + (D - rs) * (1 - (1 - u) ** full)))
    if level: (x0_, r0_), (x1_, r1_) = R[-2:]; f = 1 - JOINT / (x1_ - x0_); R.insert(-1, (x0_ + (x1_ - x0_) * f, r0_ + (r1_ - r0_) * f))      # the joint is cut off the last length, which stays straight
    band = lambda z: next((m for a, b, m in stripes if a < z < b), None)      # the stripes are part of the shell's surface, not a layer on top, so they can't flicker from far away
    pt = lambda k, i, s, o=(0, 0): A(R[k][0][i] + o[0], s * (F[i, 0] + dr[i, 0] * R[k][1][i] + o[1]), F[i, 1] + dr[i, 1] * R[k][1][i])
    for s in (-1, 1):
        for k in range(len(R) - 1):
            for i in range(n - 1): M.quad(roof_mat if not slab and k >= 3 and i >= up else "joint" if level and k == len(R) - 2 else band((F[i, 1] + F[i + 1, 1]) / 2) or shell_mat, pt(k, i, s), pt(k, i + 1, s), pt(k + 1, i + 1, s), pt(k + 1, i, s))
        if level:                            # over the gutter the slab leaves the outline by up to 2 cm: close that corner towards the back
            p = [A(XN, s * y, z) for y, z in ((1.475, 3.18), (1.435, 3.25), (float(np.interp(3.18, [3.10, 3.25], [1.475, 1.435])), 3.18))]; M.tri(shell_mat, *(p if s > 0 else p[::-1]))
        elif slab:                           # the small step from the slab's back edge down to the roof
            p, q = ([A(XN, s * v[k][0], v[k][1]) for v in fine] for k in (1, 2))        # from 3.18 m up; the set's roof_edge closes the ledge below that
            for i in range(1, len(p) - 1): M.quad(shell_mat, p[i], p[i + 1], q[i + 1], q[i])
    # front plate
    half = [tuple(p) for p in F]; outline = [(-y, z) for y, z in half] + half[::-1][1:]
    face = lambda u, v: A(xf(v), u, v); N = [(notch, 0.93), (notch, 1.00), (notch - 0.04, 1.03), (-notch + 0.04, 1.03), (-notch, 1.00), (-notch, 0.93)]
    def clip(P, a, b):
        out = []
        for p in clipz(P, a, b):
            if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
        if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
        return out
    Z = [None] + sorted({1.06, 1.82} | {z for a, b, _ in stripes for z in (a, b)}) + [None]; H = [glass] + ([] if not lamp_band else list(lamp_band) if np.ndim(lamp_band[0]) > 1 else [lamp_band])
    for a, b in zip(Z, Z[1:]):
        lo, hi = -9 if a is None else a, 9 if b is None else b; hs = [h for h in H if lo < min(v for _, v in h) and max(v for _, v in h) < hi]; H = [h for h in H if h not in hs]
        part = [h for h in H if min(v for _, v in h) < hi - 1e-9 and max(v for _, v in h) > lo + 1e-9]; m = band((max(lo, 0.9) + min(hi, 3.4)) / 2) or shell_mat
        if part and across:                  # an opening that runs over a bend of the front: cut it out of each length of the plate
            from shapely.geometry import Polygon
            P = Polygon(clip(outline + N, a, b))
            for h in part + hs: P = P.difference(Polygon(h))
            for g in getattr(P, "geoms", [P]): M.holes(m, list(g.exterior.coords)[:-1], [list(i.coords)[:-1] for i in g.interiors], face)
            continue
        M.holes(band((max(lo, 0.9) + min(hi, 3.4)) / 2) or shell_mat, clip(outline + N, a, b), hs, face)
    assert across or not H, "a stripe edge crosses the glass or the lamp band"
    for (y0, z0), (y1, z1) in zip(N, N[1:]): M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    M.ring_wall("black", [face(u, v) for u, v in glass], [A(xf(v) + GLASS_IN, u, v) for u, v in glass])
    # behind and below: the underside joins the shell's lower edge point for point, with the coupler cut-out closed at the back
    if HALF[0][1] > 0.94:                    # a body whose side ends higher than the cab: close the step behind the shell
      for q in (-1, 1): M.holes(shell_mat, [(1.30, 0.93), (1.37, 0.93), (1.42, 1.30), (1.30, 1.05)], [], lambda u, v: A(XN, q * u, v))
      M.holes(base, [(-1.30, 0.93), (1.30, 0.93), (1.30, 1.05), (-1.30, 1.05)], [], lambda u, v: A(XN, u, v))
    foot = [tuple(pt(k, 0, 1)[:2]) for k in range(len(R)) if not level or k != len(R) - 2]; f0 = xf(0.93)
    M.holes(base, [(f0, notch)] + foot + [(x, -y) for x, y in foot[::-1]] + [(f0, -notch), (0.30, -notch), (0.30, notch)], [], lambda u, v: A(u, v, 0.93))
    M.holes("black", N, [], lambda u, v: A(0.30, u, v))

def plate(M, mat, faces, inner):
    """A closed sheet: faces are flat convex pieces (lists of points) that share edges, inner(p) gives the point on the back."""
    seen = {}; key = lambda p: tuple(np.round(p, 5))
    for F in faces:
        F = [A(*p) for p in F]; n = len(F); least = lambda k: min(np.linalg.norm(np.cross(F[(k + i) % n] - F[k], F[(k + i + 1) % n] - F[k])) for i in range(1, n - 1))
        k = max(range(n), key=least); F = F[k:] + F[:k]; B = [A(*inner(p)) for p in F]
        for Q in (F, B[::-1]):
            for i in range(1, n - 1):
                if np.linalg.norm(np.cross(Q[i] - Q[0], Q[i + 1] - Q[0])) > 1e-7: M.tri(mat, Q[0], Q[i], Q[i + 1])      # start where no triangle comes out flat
        for i in range(len(F)):
            j = (i + 1) % len(F); k = frozenset((key(F[i]), key(F[j]))); seen[k] = None if k in seen else (F[i], F[j], B[j], B[i])
    for q in seen.values():
        if q is not None and max(abs(q[0][1]), abs(q[1][1])) > 1e-6: M.quad(mat, *q)      # no wall inside, where the two halves meet

def skirt(M, mat="white", top=0.585, vee=(0.74, 0.38, 0.255), bottom=0.10, step=0.485, back=0.44, end=(0.97, 0.755), t=0.035):
    """White plate with a deep V cut out of its top edge, slightly pointed in plan, t thick. Its wings run back at full height to
    x = back, then lower (to the height step) to x = end at the top and the bottom edge."""
    a, b, zv = vee; x = lambda y: 0.01 + 0.075 * abs(y); zc = bottom + 0.22; yc = 1.03 + 0.21 * (zv - bottom) / (zc - bottom); xc = end[1] + (end[0] - end[1]) * (zc - bottom) / (step - bottom); w = 0.24
    f = lambda y, z: (x(y), y, z); deep = zv < zc                    # deep notch: its floor line ends on the lower corner's slope; shallow: on the upright edge at y = 1.24
    up = lambda lo, hi: [f(1.24, z) for z in sorted({zc, step, top} | (set() if deep else {zv})) if lo - 1e-9 <= z <= hi + 1e-9]
    F = [[f(0, bottom), f(1.03, bottom)] + ([f(yc, zv)] if deep else up(zc, zv)) + [f(b, zv), f(0, zv)], [f(b, zv)] + ([f(yc, zv)] if deep else []) + up(zc if deep else zv, top) + [f(a, top)],
         [(w, 1.36, step), (w, 1.36, top)] + up(step, top)[::-1], [(w, 1.36, zc), (w, 1.36, step)] + up(zc, step)[::-1], [(w, 1.16, bottom), (w, 1.36, zc), f(1.24, zc)] + ([f(yc, zv)] if deep else []) + [f(1.03, bottom)],
         [(w, 1.36, step), (back, 1.36, step), (back, 1.36, top), (w, 1.36, top)], [(w, 1.36, zc), (xc, 1.36, zc), (end[0], 1.36, step), (back, 1.36, step), (w, 1.36, step)], [(w, 1.16, bottom), (end[1], 1.16, bottom), (xc, 1.36, zc), (w, 1.36, zc)]]
    F = [[A(*p) for p in q] for q in F]
    def inner(p):
        if p[0] >= w - 1e-9: return (p[0] + (0.012 if p[0] < w + 1e-9 else 0), p[1] - t, p[2] + (0.4 * t if p[2] < bottom + 1e-6 else 0))
        return (p[0] + t, p[1] * (1 - 0.6 * t * (p[1] > 1.0)), p[2])
    for s in (-1, 1):
        m = lambda p: (p[0], s * p[1], p[2]); FF = [[m(p) for p in (q if s < 0 else q[::-1])] for q in F]       # both halves face outwards
        plate(M, mat, FF, lambda p: m(inner(m(p))))

def coupler(M, z=0.855, x0=-0.06, box=True):
    """Close coupler: a square head with its opening and cone, the drawbar, and the draft gear hung under the frame. box: the round-cornered
    electric coupler under the head (sets with the deep skirt notch have it, such as S-20; U523 with its shallow notch has not)."""
    if box:
        P = [(0.05 + 0.105 * np.cos(t), 0.47 + 0.085 * np.sin(t)) for t in np.radians(np.arange(0, 360, 45) + 22.5)]
        M.extrude_xz("equip2", P, -0.22, 0.22)
        for y in (-0.12, 0.12): M.box("dark", 0.0, 0.05, y - 0.025, y + 0.025, 0.53, z - 0.16)
    h = 0.165; O = [(-h, z - h), (h, z - h), (h, z + h), (-h, z + h)]; C = [(-0.125, z - 0.09), (0.0, z - 0.09), (0.0, z + 0.09), (-0.125, z + 0.09)]
    M.holes("equip2", O, [C], lambda u, v: A(x0, u, v)); M.ring_wall("equip2", [A(x0, *p) for p in O], [A(0.05, *p) for p in O]); M.fan("equip2", [A(0.05, *p) for p in O])
    M.ring_wall("dark", [A(x0, *p) for p in C], [A(x0 + 0.08, *p) for p in C]); M.fan("black", [A(x0 + 0.08, *p) for p in C])
    c = [A(x0, y, v) for y, v in ((0.02, z - 0.06), (0.135, z - 0.06), (0.135, z + 0.06), (0.02, z + 0.06))]; d = [A(x0 - 0.07, y, v) for y, v in ((0.05, z - 0.03), (0.105, z - 0.03), (0.105, z + 0.03), (0.05, z + 0.03))]
    M.ring_wall("equip2", c, d); M.fan("equip2", d)
    M.box("dark", 0.05, 0.46, -0.075, 0.075, z - 0.065, z + 0.065); M.box("dark", 0.46, 1.30, -0.24, 0.24, 0.74, 1.0)

def brackets(M, top=0.585, foot=0.40, post="dark", x=(0.78, 0.89), y=(1.25, 1.335), low=0.39):
    """What carries the skirt: on each side a slim inner post behind the front plate and an outer one at the end of the wing, both up to the frame.
    They are dark, as the rest of the underframe. x, y, low: where the outer one stands and how far down it goes."""
    for s in (-1, 1):
        M.box("dark", 0.31, 0.43, s * 0.76, s * 0.84, foot, 0.945); M.box("dark", 0.09, 0.31, s * 0.76, s * 0.84, foot, foot + 0.08)
        M.box(post, *x, s * y[0], s * y[1], low, 0.90); M.box(post, x[0] - 0.03, x[1] + 0.03, s * (y[0] - 0.03), s * (y[1] + 0.01), 0.88, 0.95)
        M.box("equip", 0.33, 0.37, s * 0.52, s * 0.61, 0.70, 0.945)                              # hose holders beside the coupler
    M.box("dark", 0.34, 0.40, -0.76, 0.76, top + 0.01, top + 0.08)                             # cross stay

MATS = {"shell": dict(c=(196, 200, 206), metal=0.0, rough=0.42),      # painted silver, as the sides
        "joint": dict(c=(118, 122, 128), metal=0.0, rough=0.6)}
