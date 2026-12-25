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
