"""Skirts for the cabs that don't use e231_shell.py: a thin plate cut to any outline, with wings that run back along the sides,
and open space behind it. Only the coupler and the posts that carry the skirt stand in that space.
    skirt(M, "white", OUTLINE, bottom=2)      OUTLINE: (y, z) going round from the lower corner at -y, as seen from the front
    posts(M, OUTLINE_TOP, ...)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e231-1000"))
from lowpoly_kit import A

def _plate(M, mat, faces, inner):
    """closed sheet: like e231_shell.plate, which can't be imported here without the E231 body section"""
    seen = {}; key = lambda p: tuple(np.round(p, 5))
    for F in faces:
        F = [A(*p) for p in F]; n = len(F); B = [A(*inner(p)) for p in F]
        for Q in (F, B[::-1]):
            for i in range(1, n - 1):
                if np.linalg.norm(np.cross(Q[i] - Q[0], Q[i + 1] - Q[0])) > 1e-7: M.tri(mat, Q[0], Q[i], Q[i + 1])
        for i in range(n):
            j = (i + 1) % n; k = frozenset((key(F[i]), key(F[j]))); seen[k] = None if k in seen else (F[i], F[j], B[j], B[i])
    for q in seen.values():
        if q is not None: M.quad(mat, *q)

def skirt(M, mat, outline, x0=0.14, x1=0.26, back=0.90, taper=0.92, t=0.035, rear=None):
    """outline: starts at the lower corner on the -y side and goes along the bottom to +y, up the +y side and back over the top.
    x0: front plate; x0 to x1: slanted corner; x1 to back: wings. x0 and x1 can be functions of the height, for a plate that leans. rear: height the wing's top falls to at its rear end (None: level)."""
    import shapely
    from shapely.geometry import Polygon
    X0, X1 = (q if callable(q) else (lambda z, q=q: q) for q in (x0, x1)); P = [tuple(map(float, p)) for p in outline]; f = lambda p: (X0(p[1]), p[0] * taper, p[1]); faces = []
    zt = max(z for _, z in P); lo = min(z for _, z in P)
    for g in shapely.constrained_delaunay_triangles(Polygon(P)).geoms:
        q = list(g.exterior.coords)[:3]; a = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
        faces.append([f(p) for p in (q if a > 0 else q[::-1])])
    k = max(i for i, p in enumerate(P) if p[1] <= lo + 1e-9 and p[0] > 0); C = [P[k]]                                # outer chain at +y: lower corner to the top
    ymax = max(p[0] for p in P)
    for p in P[k + 1:]:
        C.append(p)
        if p[0] >= ymax - 1e-9 and p[1] >= zt - 1e-9: break
        if p[0] < C[-2][0] - 1e-9: C.pop(); break
    for s in (-1, 1):
        for p, q in zip(C, C[1:]):
            g = [f(p), (X1(p[1]), p[0], p[1]), (X1(q[1]), q[0], q[1]), f(q)]; h = [(X1(p[1]), p[0], p[1]), (back, p[0], p[1]), (back, q[0], q[1]), (X1(q[1]), q[0], q[1])]
            for w in (g, h): faces.append([(x, s * y, z) for x, y, z in (w if s > 0 else w[::-1])])
    def inner(p):
        side = max(np.interp(p[2], [c[1] for c in C], [c[0] for c in C]), 0.1); edge = abs(p[1]) > side * taper - 1e-6
        if p[0] > X0(p[2]) + 1e-9: return (p[0] + (0.6 * t if p[0] < X1(p[2]) + 1e-9 else 0), p[1] - np.sign(p[1]) * t, p[2] + (0.3 * t if p[2] < lo + 1e-6 else 0))
        return (p[0] + t, p[1] - (np.sign(p[1]) * 0.7 * t if edge else 0), p[2])
    _plate(M, mat, faces, inner)

def _corner(flat, corner, power):
    """plan of a rounded corner: at u, from 0 (front) to 90 degrees (side), x, y, outward direction and 0"""
    (xc, yc), b, e = corner, corner[1] - flat, 2 / power
    def at(u):
        x, y = xc * (1 - np.cos(u) ** e if u < np.pi / 2 - 1e-9 else 1), flat + b * np.sin(u) ** e; g = np.array([-max(1 - x / xc, 0) ** (power - 1) / xc, ((y - flat) / b) ** (power - 1) / b]); return (float(x), float(y), *(g / np.hypot(*g)), 0.0)
    return at

def _hull(yc, tuck, bottom):
    """half width of the skirt's sides at a height: upright, a soft bend, then sloping in"""
    yl, zk, rk = tuck; k = (yc - yl) / (zk - bottom)
    return lambda z: yc if z >= zk + rk else yl + k * (z - bottom) if z <= zk - rk else yc - k * (zk + rk - z) ** 2 / (4 * rk)

def curved_normals(T, x0=0.0, bottom=0.09, flat=0.96, corner=(0.24, 1.35), power=1.4, tuck=(1.115, 0.337, 0.055), t=0.035, fade=(30, 55)):
    """Corner directions for the triangles T of a curved_skirt that starts at x0, taken from its smooth surface. The line between the rounded corner and the
    sloping side is crisp at the bottom and fades out towards the top, between the two angles of `fade`. Not a number on the sheet's edges."""
    (xc, yc), hull = corner, _hull(corner[1], tuck, bottom); S = np.array([_corner(flat, corner, power)(u)[:4] for u in np.linspace(0, np.pi / 2, 1500)]); grid = np.linspace(bottom, tuck[1] + tuck[2], 800); hz = np.array([hull(z) for z in grid])
    ZC = np.interp(S[:, 1], hz, grid); out = np.full(T.shape, np.nan); I = S[:, :2] - S[:, 2:] * t
    def slope(z): d = (hull(z + 0.004) - hull(z - 0.004)) / 0.008; return np.array([0.0, 1.0, -d]) / np.hypot(1.0, d)
    def at(p, low):
        d = [np.hypot(*(Q - p[:2]).T) for Q in (S[:, :2], I)]; q = min(d, key=lambda v: v.min()); k = int(q.argmin()); w = np.array([S[k, 2], S[k, 3], 0.0]) if p[1] > flat - 0.01 and p[0] < xc + 1e-3 else np.array([-1.0, 0, 0]) if p[0] < xc else np.array([0, 1.0, 0])
        if p[0] >= xc - 1e-3: return slope(p[2])
        if q[k] < 0.003 and abs(p[2] - ZC[k]) < 0.003 and p[1] > tuck[0] - t:
            b = slope(ZC[k]); f = np.clip((fade[1] - np.degrees(np.arccos(np.clip(w @ b, -1, 1)))) / (fade[1] - fade[0]), 0, 1); f = 0.5 * f * f * (3 - 2 * f); w = (1 - f) * (b if low else w) + f * (w if low else b); return w / np.linalg.norm(w)
        return slope(p[2]) if low else w
    for i, q in enumerate(T):
        P = q - (x0, 0, 0); m = np.array([1.0, np.sign(P[:, 1].mean()) or 1.0, 1.0]); P = P * m; n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / (np.linalg.norm(n) + 1e-12); c = P.mean(0)
        if P[:, 1].max() < tuck[0] - 2 * t and abs(n[0]) < 0.8: continue                               # the edges of the raised pieces
        for low in (abs(n[2]) > 0.15, abs(n[2]) <= 0.15):
            g = np.array([at(p, low) for p in P])
            if np.all(np.abs(g @ n) > 0.80): out[i] = g * m; break
    return out

def curved_skirt(M, mat, tab=(0.52, 0.79, 0.74), dip=0.565, shelf=0.55, wing=0.42, bottom=0.09, flat=0.96, corner=(0.24, 1.35), power=1.4, back=0.666, tuck=(1.115, 0.337, 0.055), heel=0.50, t=0.035, r=0.075, n=12):
    """Tall plate, flat across the middle, that curves back round both ends. Its sides curve in under the car all the way down to the lower edge
    of the front plate (E231-500).
    tab: (inner y, outer y, top) of the raised piece on each side of the coupler; dip: top of the plate between them; shelf: top outside
    them; wing: top of the sides, behind the step; flat: half width of the flat part; corner: (x, y) where the side begins; power: how
    full the corner is in plan (2: an ellipse, less: flatter); back: rear end;
    tuck: (y of the side's lower edge, height at which the side starts to turn in, half height of the bend there); heel: rear end of the
    lower edge, from where the rear end curves up to `back`; r: radius of the rounded inside corners."""
    import shapely
    from shapely.geometry import Polygon
    a, b, zt = tab; arc = lambda cy, cz, r, p, q, k=4: [(cy + r * np.cos(u), cz + r * np.sin(u)) for u in np.radians(np.linspace(p, q, k + 1))]
    P = [(0, bottom), (flat, bottom), (flat, shelf)] + arc(b + r, shelf + r, r, 270, 180) + [(b, zt), (a, zt)] + arc(a - 0.03, dip + 0.03, 0.03, 0, -90, 2) + [(0, dip)]
    xc, yc = corner; yl, zk, rk = tuck; F, I = [], {}; key = lambda p: tuple(np.round(p, 5))
    def put(q, w):
        F.append(q)
        for p, v in zip(q, w): I.setdefault(key(p), v)
    for g in shapely.constrained_delaunay_triangles(Polygon(P)).geoms:
        q = list(g.exterior.coords)[:3]; q = q if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) > (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) else q[::-1]
        put([(0.0, y, z) for y, z in q], [(t, y, z) for y, z in q])
    hull = _hull(yc, tuck, bottom)
    rear = lambda z: heel + (back - heel) * np.sin(np.pi / 2 * np.clip((z - bottom) / (zk - 0.03 - bottom), 0, 1)) ** 0.9
    # stations round the corner and along the side: x, y, outward normal, share of the side (0 to 1)
    station = _corner(flat, corner, power)
    L = [station(u) for u in np.linspace(0, np.pi / 2, n + 1)]
    step = [xc + 0.02 + d for d in (0.0, 0.004, 0.018, 0.040, 0.070)]; ztop = [shelf, wing + 0.055, wing + 0.028, wing + 0.008, wing]
    L += [(x, yc, 0.0, 1.0, (x - step[-1]) / (back - step[-1])) for x in [*step, *np.linspace(step[-1], back, 5)[1:]]]; top = [shelf] * (n + 1) + ztop + [wing] * 4
    grid = np.linspace(bottom, zk + rk, 400); H = (0, 0.12, 0.24, 0.38, 0.60, 0.80, 1)                 # rows below the line where the side starts to turn in, so that line is an edge of the sheet
    def row(q, zt):
        x, y, nx, ny, s = q; R, B = [], []; zc = float(np.interp(y, [hull(z) for z in grid], grid))
        for z in [zt] + [zc + (bottom - zc) * h for h in H]:
            w = min(y, hull(z)); e = x if x <= step[-1] else step[-1] + s * (rear(z) - step[-1]); dz = (hull(z + 0.004) - hull(z - 0.004)) / 0.008 if w < y - 1e-9 or y > yc - 1e-9 else 0.0        # the plate's thickness is taken square to its face
            v = np.array((nx, ny, 0.0)) if w >= y - 1e-9 and dz < 1e-6 else np.array((0.0, 1.0, -dz)) / np.hypot(1.0, dz); p = np.array((e, w, z)); R.append(tuple(p)); u = p - v * t; B.append((float(u[0]), float(u[1]), float(max(u[2], bottom))))
        return R, B
    G = [row(q, z) for q, z in zip(L, top)]
    for (A0, B0), (A1, B1) in zip(G, G[1:]):
        for i in range(len(H)):
            q = [A0[i], A0[i + 1], A1[i + 1], A1[i]]; w = [B0[i], B0[i + 1], B1[i + 1], B1[i]]; o = [j for j in range(4) if key(q[j]) != key(q[j - 1])]
            if len(o) == 3: put([q[j] for j in o], [w[j] for j in o])
            elif len(o) == 4:                                          # split along the diagonal that lies further out, since the sheet bulges outwards; the same on both sides
                v = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1])); v = v * (1 if v[1] >= 0 else -1); d = (np.add(q[0], q[2]) - np.add(q[1], q[3])) @ v
                for c in ((0, 1, 2), (0, 2, 3)) if d >= 0 else ((0, 1, 3), (1, 2, 3)): put([q[j] for j in c], [w[j] for j in c])
    for s in (1, -1):
        m = lambda p: (p[0], s * p[1], p[2]); _plate(M, mat, [[m(p) for p in (q if s < 0 else q[::-1])] for q in F], lambda p: m(I[key(m(p))]))

def posts(M, y_in=0.80, y_out=1.24, top=0.62, frame=0.92, x=(0.60, 0.70), foot=0.40, mat="dark", stay=True):
    """slim posts from the skirt up to the frame: an inner pair behind the front plate, an outer pair on the wings"""
    for s in (-1, 1):
        M.box("dark", 0.31, 0.42, s * (y_in - 0.04), s * (y_in + 0.04), foot, frame); M.box("dark", 0.165, 0.31, s * (y_in - 0.04), s * (y_in + 0.04), foot, foot + 0.07)
        M.box(mat, x[0], x[1], s * (y_out - 0.075), s * y_out, foot, frame)
    if stay: M.box("dark", 0.34, 0.39, -(y_in - 0.04), y_in - 0.04, top + 0.02, top + 0.08)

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
    M.box("dark", 0.045, 0.46, -0.075, 0.075, z - 0.065, z + 0.065); M.box("dark", 0.46, 1.30, -0.24, 0.24, 0.74, 1.0)
