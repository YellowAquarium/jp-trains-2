"""Roof and car end parts that several sets need, sized by each set's own numbers. For use in a set's generator script:
    from parts import roof_curve, ac_unit, post_aerials, vent, aerial_box, gangway_frame, foot
M is the lowpoly_kit Mesh. x runs along the car, y across it, z up, in metres.
`half` is the body section from the side to the centre line, [(y, z), ...], as lowpoly_kit.HALF."""
import numpy as np
def A(*p): return np.array(p, float)
SINK = 0.03
def roof_curve(half):
    """Function y -> height of the roof there. Only the part above the straight side counts."""
    ymax = max(y for y, _ in half); i = max(k for k, (y, _) in enumerate(half) if y >= ymax - 1e-6); top = half[i:]
    return lambda y: float(np.interp(-abs(y), [-a for a, _ in top], [b for _, b in top]))
def foot(half, y):
    """Height for the lower edge of a roof part that reaches out to y: a little below the roof there, so no gap shows under it."""
    return roof_curve(half)(y) - SINK

def ac_unit(M, x0, x1, half, width=1.03, case=0.19, height=0.375, lean=0.05, mat="ac", steps=tuple((a, 1 - a ** 2.2) for a in (0.90, 0.78, 0.64, 0.49, 0.33, 0.165)), profile=None):
    """Air conditioner with an arched lid and a low upright casing along each side, the lower edge following the roof.
    width: half width. case: height of the side casing above the roof edge under it. height: top of the lid above the roof's centre line.
    profile: [(y, height above the roof's centre line)] from the side up to the middle, for a unit with its own outline (replaces case, height and steps).
    lean: how far the ends lean back towards the top. steps: (share of the width, share of the lid's rise) of the points between casing and top; more points, rounder lid.
    The texture kit then draws the casing's holes, the mesh, the fans and the ribs on the ends (Spec cars: ac=dict(mesh=..., fans=..., mesh_end=...))."""
    r = roof_curve(half); zf, zc, zt = foot(half, width), r(width) + case, r(0) + height
    P = [(width, zf), (width - 0.02, zc)] + [(width * a, zc + (zt - zc) * b) for a, b in steps] + [(0.0, zt)]
    if profile: P = [(width, zf)] + [(y, r(0) + h) for y, h in profile]; zc, zt = P[1][1], P[-1][1]
    P = [(-y, z) for y, z in P] + [(y, z) for y, z in P[::-1][1:]]
    e = lambda z: lean * max(0.0, (z - zc) / max(zt - zc, 1e-6))
    for (y0, z0), (y1, z1) in zip(P, P[1:]): M.quad(mat, A(x0 + e(z0), y0, z0), A(x1 - e(z0), y0, z0), A(x1 - e(z1), y1, z1), A(x0 + e(z1), y1, z1))
    for x, s in ((x0, 1), (x1, -1)): M.fan(mat, [A(x + s * e(z), y, z) for y, z in P])

def _rings(M, mat, x, y, rings, n, cap=True):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n; R = [[A(x + r * np.cos(t), y + r * np.sin(t), z) for t in a] for r, z in rings]
    for p, q in zip(R, R[1:]): M.ring_wall(mat, p, q)
    if cap: M.fan(mat, R[-1])
def post_aerials(M, half, thick=None, thin=None, n=8):
    """The two aerials behind a JR East cab: thick=(x, y) a stepped post with a rounded top, thin=(x, y) a slim one with a cap."""
    r = roof_curve(half)
    if thick:
        x, y = thick; z = r(abs(y) + 0.08); _rings(M, "dark", x, y, [(0.085, z - SINK), (0.080, z + 0.09)], n); _rings(M, "aerial", x, y, [(0.066, z + 0.09), (0.056, z + 0.33), (0.040, z + 0.36)], n)
    if thin:
        x, y = thin; z = r(abs(y) + 0.05); _rings(M, "dark", x, y, [(0.045, z - SINK), (0.038, z + 0.22)], n, False); _rings(M, "aerial", x, y, [(0.038, z + 0.20), (0.078, z + 0.215), (0.078, z + 0.255), (0.04, z + 0.27)], n); _rings(M, "dark", x, y, [(0.036, z + 0.27), (0.036, z + 0.32)], n)

def aerial(M, half, x, y, plate=None, h=0.36, n=10):
    """Tapered aerial on a short foot. plate=(length, width): the flat oval plate under it."""
    r = roof_curve(half); z = r(abs(y) + 0.08); w = 0.0 if plate is None else 0.02
    _rings(M, "dark", x, y, [(0.082, z - SINK), (0.076, z + 0.075)], n)
    if plate:
        a = np.linspace(0, 2 * np.pi, 16, endpoint=False); o = [(x + plate[0] / 2 * np.cos(t), y + plate[1] / 2 * np.sin(t)) for t in a]; lo, hi = [[A(u, v, q) for u, v in o] for q in (z + 0.075, z + 0.095)]
        M.ring_wall("dark", lo, hi); M.fan("dark", hi); M.fan("dark", lo[::-1])
    _rings(M, "aerial", x, y, [(0.078, z + 0.075 + w), (0.066, z + 0.10 + w), (0.056, z + h - 0.03), (0.040, z + h)], n)

def vent(M, x, half, w=0.42, l=0.90, h=0.11, y=0.0, mat="roof", n=4):
    """Round-topped roof ventilator: l long, 2 w wide, h above the roof at its centre."""
    r = roof_curve(half); z0 = foot(half, abs(y) + w); zt = r(y) + h; t = np.linspace(0, np.pi, n + 1); P = [(y - w, z0)] + [(y - w * np.cos(a), r(abs(y) + w) + 0.02 + (zt - r(abs(y) + w) - 0.02) * np.sin(a)) for a in t] + [(y + w, z0)]
    for (y0, a0), (y1, a1) in zip(P, P[1:]): M.quad(mat, A(x - l / 2, y0, a0), A(x + l / 2, y0, a0), A(x + l / 2, y1, a1), A(x - l / 2, y1, a1))
    for e in (-l / 2, l / 2): M.fan(mat, [A(x + e, b, c) for b, c in P])

def mushroom(M, x, half, mat="aerial"):
    """square roof ventilator with rounded corners on a short stem (209, E217)"""
    from lowpoly_kit import rrect
    z = roof_curve(half)(0); q = rrect(x - 0.22, x + 0.22, -0.24, 0.24, 0.07, 2); e = rrect(x - 0.27, x + 0.27, -0.29, 0.29, 0.09, 2); t = rrect(x - 0.17, x + 0.17, -0.19, 0.19, 0.06, 2)
    R = [[A(u, v, h) for u, v in o] for o, h in ((q, foot(half, 0.24)), (q, z + 0.10), (e, z + 0.10), (e, z + 0.145), (t, z + 0.19))]
    for a, b in zip(R, R[1:]): M.ring_wall(mat, a, b)
    M.fan(mat, R[-1])

def shoulder_strip(M, x0, x1, s, half, y0=1.14, y1=1.32, h=0.045, lead=0.16, mat="roof"):
    """Raised strip along the roof edge (drip rail) on side s, ribs on its inner side and a small step down on its outer side.
    lead: length of the slanted front end behind a cab (0: cut straight, for a plain car end)."""
    r = roof_curve(half); d = 0.012; ym = [k for k, _ in half if y0 + 0.02 < k < y1 - 0.02]
    P = [(y0, r(y0) - 0.004)] + [(y, r(y) + h * (y - y0) / (y1 - y0) + 0.004) for y in sorted(ym)] + [(y1, r(y1) + h), (y1 + d, r(y1 + d) - 0.015)]
    f = lambda y: x0 + lead * min(1.0, (y - y0) / (y1 - y0))
    F, E = [A(f(y), s * y, z) for y, z in P], [A(x1, s * y, z) for y, z in P]
    for a, b, c, e in zip(F, F[1:], E[1:], E): M.quad(mat, a, b, c, e)
    for Q, x in ((F, f(y0)), (E, x1)): M.fan(mat, Q + [A(Q[0][0], s * y0, r(y0) - 0.05)] if x == x1 else Q)

def aerial_box(M, x, half, l=0.40, w=0.24, h=0.12, up=0.10, mat="dark"):
    """Small radio box on two legs."""
    r = roof_curve(half); z = r(0) + up; b = [A(x - l / 2, -w, z), A(x + l / 2, -w, z), A(x + l / 2, w, z), A(x - l / 2, w, z)]; t = [A(x + s * (l / 2 - 0.03), k * (w - 0.03), z + h) for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    M.ring_wall(mat, b, t); M.fan(mat, t); M.fan(mat, b)
    for d in (-l * 0.3, l * 0.3): M.box(mat, x + d - 0.03, x + d + 0.03, -w * 0.8, w * 0.8, foot(half, w * 0.8), z, faces="top")

def gangway_frame(M, xe, sgn, y=0.58, z0=1.10, z1=3.12, r=0.10, depth=0.10, t=0.10, mat="gangway"):
    """Raised frame round the gangway door at a car end. xe: the end wall; sgn: +1 at the rear end, -1 at the front; y: half width outside; t: thickness of the frame."""
    def ring(y, z0, z1, r, x):
        P = [(y, z0)]; P += [(y - r + r * np.cos(a), z1 - r + r * np.sin(a)) for a in np.linspace(0, np.pi / 2, 3)]; return [A(x, a, b) for a, b in P] + [A(x, -a, b) for a, b in P[::-1]]
    o0, o1, i1, i0 = ring(y, z0, z1, r, xe - sgn * 0.01), ring(y, z0, z1, r, xe + sgn * depth), ring(y - t, z0, z1 - t, r * 0.6, xe + sgn * depth), ring(y - t, z0, z1 - t, r * 0.6, xe - sgn * 0.01)
    for a, b in ((o0, o1), (o1, i1), (i1, i0)): M.ring_wall(mat, a, b, closed=False)
    M.box(mat, xe - sgn * 0.01, xe + sgn * depth, -y, y, z0 - 0.04, z0)

def toilet(M, s, x0, x1, floor, top=3.0, wall=1.30, post=0.20, door=0.52, n=6, side_door=False):
    """Toilet in one corner of a car end (the front end if x1 < x0), on side s. x0: the wall towards the saloon; x1: the car end. Its aisle side is one curve from the
    steel corner post (post: its distance from the centre line) back to the edge of the gangway door (door), so the door and its window stay clear.
    side_door: only the first part of the aisle side is coloured, as a sliding door, and the wall towards the saloon is plain."""
    C = [(x0 + (x1 - x0) * u, post + (door - post) * u ** 2) for u in np.linspace(0, 1, n + 1)]; w = lambda m, p, q: M.quad(m, *(A(x, s * y, z) for (x, y), z in ((p, floor), (q, floor), (q, top), (p, top))))
    f = s if x1 > x0 else -s; R = lambda m, p, q: w(m, q, p) if f < 0 else w(m, p, q)                                   # faces the saloon and the aisle
    R("wcsteel", (x0, post + 0.07), (x0, post)); R("toilet" if side_door else "wcpanel", (x0, post + 0.42), (x0, post + 0.07)); R("toilet", (x0, wall), (x0, post + 0.42))
    for i, (p, q) in enumerate(zip(C, C[1:])): R("toilet" if side_door and i >= 0.6 * n else "wcpanel", p, q)
    M.fan("toilet", [A(x, s * y, top) for x, y in ([(x0, wall)] + C + [(x1, wall)])[::int(f)]]); R("toilet", (x1, door), (x1, wall))
    M.quad("toilet", *(A(x, s * wall, z) for x, z in ((x0, floor), (x1, floor), (x1, top), (x0, top))[::int(-f)]))

def partition(M, x, floor, mat="lining", aisle=0.47, sides=(-1, 1), post=0.05):
    """Cross wall between saloon and vestibule or rooms: up to the ceiling, open over the aisle, a steel post along each edge."""
    import lowpoly_kit as L
    C = [(L.LIN, floor)] + [p for p in L.CEIL if p[0] > aisle + post]; z = float(np.interp(-(aisle + post), [-y for y, _ in L.CEIL], [v for _, v in L.CEIL]))
    for s in sides:
        M.fan(mat, [A(x, s * y, v) for y, v in [(aisle + post, floor)] + C + [(aisle + post, z)]]); M.quad("wcsteel", *(A(x, s * y, v) for y, v in ((aisle, floor), (aisle + post, floor), (aisle + post, z), (aisle, z))))
def corner_rooms(M, xa, xe, floor, doors, aisle=0.47, h=1.90):
    """Small rooms on both sides of the aisle at a car end (toilet, washroom, crew rooms), seen from outside: a cross wall towards the saloon and a wall along the aisle.
    xa: the cross wall; xe: the car end. doors: {side: [(distance from xa, width, material)]}, panels h high in the aisle wall."""
    import lowpoly_kit as L
    d = 1 if xe > xa else -1; z = float(np.interp(-aisle, [-y for y, _ in L.CEIL], [v for _, v in L.CEIL])); partition(M, xa, floor, "wcwall", aisle)
    for s in (-1, 1):
        q = lambda m, u, v, a, b: M.quad(m, A(u, s * aisle, a), A(v, s * aisle, a), A(v, s * aisle, b), A(u, s * aisle, b)); x = xa
        for u, w, m in doors.get(s, ()):
            u = xa + d * u; v = u + d * w; q("wcwall", x, u, floor, z); q(m, u, v, floor, floor + h); q("wcwall", u, v, floor + h, z); x = v
        q("wcwall", x, xe, floor, z)

# colours for these parts: MAT.update(parts.MATS) in the set's script
MATS = {"wcwall": dict(c=(226, 224, 216), metal=0.0, rough=0.5), "wcdoor": dict(c=(142, 158, 176), metal=0.1, rough=0.45), "curtain": dict(c=(196, 184, 160), metal=0.0, rough=0.9), "aerial": dict(c=(196, 198, 202), metal=0.0, rough=0.5), "gangway": dict(c=(62, 64, 69), metal=0.0, rough=0.8),
        "wcpanel": dict(c=(84, 92, 164), metal=0.0, rough=0.5), "wcsteel": dict(c=(168, 172, 177), metal=0.4, rough=0.4)}
