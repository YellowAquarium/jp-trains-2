"""JR East E5 (Tohoku Shinkansen, 10 cars) for the Japanese Trains mod.
usage: python e5_lowpoly.py OUT_DIR [car names]   writes the cars and formation.json; e5_textures.py then draws the pictures.

Units are metres, built Z-up with the car along +X, written to .glb as Y-up. Cab cars: the nose tip is at x = 0 and the car runs to the coupler face at
x = 26.5. Intermediate cars: coupler face to coupler face, x = 0 to 25.0, x = 0 at the end nearer car 1. The nose surface is in e5_nose.py; the body
section is the last section of the nose, so the two meet without a step."""
import sys, json, os
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box as sbox
from scipy.ndimage import gaussian_filter1d
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lowpoly_kit import Mesh, A, MAT, rrect, write_glb
import lowpoly_kit as K
import e5_nose as S
GREEN, PINK, WHITE, SKIRT = (0, 150, 141), (232, 44, 143), (241, 242, 245), (224, 226, 230)
MAT.update({
    "green": dict(c=GREEN, metal=0.1, rough=0.32), "pink": dict(c=PINK, metal=0.05, rough=0.35), "white": dict(c=WHITE, metal=0.05, rough=0.35), "cover": dict(c=SKIRT, metal=0.1, rough=0.45),
    "screen": dict(c=(12, 16, 24), metal=0.0, rough=0.30), "cabgl": dict(c=(20, 34, 46), metal=0.0, rough=0.15, alpha=0.62), "under": dict(c=(70, 72, 77), metal=0.2, rough=0.7), "gasket": dict(c=(34, 36, 40), metal=0.0, rough=0.85),
    "shield": dict(c=(206, 209, 212), metal=0.1, rough=0.5), "red": dict(c=(150, 34, 48), metal=0.2, rough=0.45), "cablin": dict(c=(58, 62, 68), metal=0.0, rough=0.9), "dest": dict(c=(14, 14, 16), metal=0.0, rough=0.35),
    "hollow": dict(c=(38, 40, 44), metal=0.1, rough=0.85), "steel": dict(c=(142, 146, 152), metal=0.5, rough=0.4),
    "seatg": dict(c=(122, 98, 80), metal=0.0, rough=0.85), "seatc": dict(c=(232, 226, 210), metal=0.0, rough=0.7), "seat": dict(c=(96, 104, 120), metal=0.0, rough=0.85), "carpet": dict(c=(110, 84, 74), metal=0.0, rough=0.9)})

# ---------------- body section and heights
SURF = S.surface(); NOSE_LEN = S.LEN; KN = SURF.knots; GRN, PNK, BOLT, FOOT = int(KN[7]), int(KN[9]), int(KN[13]), int(KN[14]); TS = np.arange(SURF.nt + 1.0)
_G = [tuple(p) for p in SURF.half(NOSE_LEN, TS)]; UP = _G[BOLT::-1]; LOW = _G[BOLT:FOOT + 1] + _G[-1:]              # UP: from the bolt line to the middle of the roof
def width(z): return float(np.interp(z, [p[1] for p in UP], [p[0] for p in UP]))
SKIRT_Z = _G[BOLT][1]; STRIPE = (_G[PNK][1], _G[GRN][1]); WIN_Z = (2.08, 2.60); WALLTOP = 3.31; FLOOR = 1.30; LIN = 1.46; DOOR_Z = (1.26, 3.17); DI = .05; WALL_T = .15; HALF_W = 1.63; R_WIN = .12
def rows(z0, z1, extra=()):
    """Heights of the section's points between z0 and z1, with the given ones added"""
    q = sorted({round(z, 4) for _, z in UP if z0 < z < z1} | {round(z, 4) for z in extra if z0 < z < z1}); r = [z0]
    for z in q + [z1]:
        if z - r[-1] > 0.004 or z in (z1, *extra): r.append(z)
    return r
def mat_at(z): return "green" if z > STRIPE[1] else "pink" if z > STRIPE[0] else "white"
def face4(M, m, s, xa, xb, za, zb, off=0.0):
    a, b, c, d = (A(x, s * (width(z) + off), z) for x, z in ((xa, za), (xa, zb), (xb, zb), (xb, za))); M.quad(m, *((a, b, c, d) if s < 0 else (a, d, c, b)))
def wall(M, s, xa, xb, wins=(), z0=SKIRT_Z, z1=WALLTOP):
    """One stretch of side wall with its window holes and glass; the stripe is part of the wall itself"""
    top = WIN_Z[1] + .05; bot = STRIPE[1]; wins = [w for w in wins if xa < (w[0] + w[1]) / 2 < xb]
    for a, b in zip(r := rows(z0, z1, (*STRIPE, top)), r[1:]):
        if wins and a >= bot - 1e-6 and b <= top + 1e-6: continue
        face4(M, mat_at((a + b) / 2), s, xa, xb, a, b)
    if not wins: return
    hs = [rrect(a, b, WIN_Z[0], WIN_Z[1], R_WIN, seg=3) for a, b in wins]; q = rows(bot, top); P = Polygon([(xb, z) for z in q] + [(xa, z) for z in q[::-1]], hs)
    for t in shapely.constrained_delaunay_triangles(P).geoms: M.tri("green", *[A(u, s * width(v), v) for u, v in list(t.exterior.coords)[:3]])          # keeps every point of the edge, so the pieces meet without a crack
    for h in hs: M.ring_wall("reveal", [A(u, s * width(v), v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (width(v) - .012), v) for u, v in h])
def roof(M, x0, x1):
    P = [(width(WALLTOP), WALLTOP)] + [p for p in UP if p[1] > WALLTOP + 0.004]
    for s in (-1, 1):
        for (ya, za), (yb, zb) in zip(P, P[1:]): a, b, c, d = A(x0, s * ya, za), A(x0, s * yb, zb), A(x1, s * yb, zb), A(x1, s * ya, za); M.quad("green", *((a, b, c, d) if s < 0 else (a, d, c, b)))
WELL = 1.80            # half length of the opening over a bogie
def skirt(M, x0, x1, bcs):
    """Covers level with the body, all along the car. Over a bogie only the thin side stands, with open space behind it."""
    P = LOW[:-1]; cuts = [x0] + [v for b in sorted(bcs) for v in (b - WELL, b + WELL)] + [x1]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        well = k % 2 == 1; (yb, zb) = P[-1]
        for s in (-1, 1):
            for (ya, za), (yc, zc) in zip(P, P[1:]): q = [A(a, s * ya, za), A(b, s * ya, za), A(b, s * yc, zc), A(a, s * yc, zc)]; M.quad("cover", *(q if s < 0 else q[::-1]))
            if well:
                q = [(y - .035, z) for y, z in P]; [M.quad("under", A(a, s * p[0], p[1]), A(b, s * p[0], p[1]), A(b, s * r[0], r[1]), A(a, s * r[0], r[1])) for p, r in zip(q, q[1:])]
                M.quad("under", A(a, s * yb, zb), A(b, s * yb, zb), A(b, s * (yb - .035), zb), A(a, s * (yb - .035), zb))
        if well: M.quad("under", A(a, -P[0][0] + .035, SKIRT_Z - .005), A(b, -P[0][0] + .035, SKIRT_Z - .005), A(b, P[0][0] - .035, SKIRT_Z - .005), A(a, P[0][0] - .035, SKIRT_Z - .005))
        else:
            M.quad("under", A(a, -yb, zb), A(b, -yb, zb), A(b, yb, zb), A(a, yb, zb))
            for xe in (a, b): M.holes("under", [(-y, z) for y, z in P] + [(y, z) for y, z in P[::-1]], [], lambda u, v, xe=xe: A(xe, u, v))

# ---------------- doors: they slide into the wall, the leaf a little behind the side
def door_slide(xa, xb, windows, x_lo, x_hi, others=()):
    """Way the leaf slides (+1 or -1 along the car): the side where its pocket clears the windows, the other doors and the car end"""
    w = xb - xa
    def clash(a, b): return sum(max(0.0, min(b, wb) - max(a, wa)) for wa, wb in list(windows) + list(others)) + max(0.0, x_lo - a) * 10 + max(0.0, b - x_hi) * 10
    lo, hi = clash(xa - w, xa), clash(xb, xb + w)
    if abs(lo - hi) < 1e-9: return 1 if (xa + xb) / 2 < (x_lo + x_hi) / 2 else -1
    return -1 if lo < hi else 1
def opening(M, s, x0, x1, at=None):
    """Sides, head and sill of a doorway. at(x, z): half width of the outside there"""
    at = at or (lambda x, z: width(z)); z0, z1 = DOOR_Z; R = rows(z0, z1, (*STRIPE,))
    for xe in (x0, x1):
        for a, b in zip(R, R[1:]):
            c = (a + b) / 2; ya, yb = at(xe, a), at(xe, b); M.quad(mat_at(c), A(xe, s * ya, a), A(xe, s * yb, b), A(xe, s * (yb - DI), b), A(xe, s * (ya - DI), a)); M.quad("reveal", A(xe, s * (ya - DI), a), A(xe, s * (yb - DI), b), A(xe, s * (yb - WALL_T), b), A(xe, s * (ya - WALL_T), a))
    X = np.linspace(x0, x1, 7) if at(x0, 2) != at(x1, 2) else np.array([x0, x1])
    for a, b in zip(X, X[1:]):
        for m, z, d0, d1 in (("green", z1, 0, WALL_T), ("steel", z0, 0, WALL_T)): M.quad(m, A(a, s * (at(a, z) - d0), z), A(b, s * (at(b, z) - d0), z), A(b, s * (at(b, z) - d1), z), A(a, s * (at(a, z) - d1), z))
        M.quad("floor", A(a, s * (at(a, z0) - WALL_T), z0), A(b, s * (at(b, z0) - WALL_T), z0), A(b, s * (at(b, z0) - WALL_T), FLOOR), A(a, s * (at(a, z0) - WALL_T), FLOOR))
def door(M, s, xc, w, slide):
    x0, x1 = xc - w / 2, xc + w / 2; z0, z1 = DOOR_Z
    for lo, hi in ((SKIRT_Z, z0), (z1, WALLTOP)):
        for a, b in zip(r := rows(lo, hi), r[1:]): face4(M, mat_at((a + b) / 2), s, x0, x1, a, b)
    opening(M, s, x0, x1)
    with K.leaf(M, s, x0, x1, slide, group=("door", s, round(xc, 3)), y=HALF_W - DI, zc=(z0 + z1) / 2):
        for a, b in zip(R := rows(z0, z1, (*STRIPE,)), R[1:]): face4(M, mat_at((a + b) / 2), s, x0, x1, a, b, off=-DI)
def vestibule(M, doors, x_lo, x_hi, rooms):
    """Plain vestibule behind each pair of doors, so that the open doorway shows an inside. rooms: x ranges already fitted out by interior()"""
    yi, yf = LIN, width(DOOR_Z[0]) - WALL_T
    for xc, w in doors:
        a, b = max(x_lo + .02, xc - w / 2 - 0.25), min(x_hi - .02, xc + w / 2 + 0.25); ends = [a, b]
        for ra, rb in rooms:
            assert rb <= xc - w / 2 or ra >= xc + w / 2, ("door inside the saloon", xc)
            if ra < b and rb > a:
                if ra >= xc: b = min(b, ra); ends[1] = None
                else: a = max(a, rb); ends[0] = None
        top = DOOR_Z[1]; yt = width(top) - WALL_T; M.quad("floor", A(a, -yf, FLOOR), A(b, -yf, FLOOR), A(b, yf, FLOOR), A(a, yf, FLOOR)); M.quad("ceiling", A(a, -yt, top), A(a, yt, top), A(b, yt, top), A(b, -yt, top))
        for s in (-1, 1):                                      # the wall beside the doorway, inside
            for p, q in ((a, xc - w / 2), (xc + w / 2, b)):
                if q - p > .01: M.quad("lining", A(p, s * yf, FLOOR), A(q, s * yf, FLOOR), A(q, s * yt, top), A(p, s * yt, top))
        for xe in ends:
            if xe is not None: M.quad("lining", A(xe, -yf, FLOOR), A(xe, yf, FLOOR), A(xe, yt, top), A(xe, -yt, top))
def passenger_doors(M, doors, windows, x_lo, x_hi, rooms):
    spans = [(xc - w / 2, xc + w / 2) for xc, w in doors]
    for xc, w in doors:
        sp = (xc - w / 2, xc + w / 2); slide = door_slide(*sp, windows, x_lo, x_hi, [q for q in spans if q != sp])
        for s in (-1, 1): door(M, s, xc, w, slide)
    vestibule(M, doors, x_lo, x_hi, rooms)

# ---------------- running gear
WB, WR = 1.25, 0.43          # half wheelbase (2,500 mm), wheel radius (860 mm wheels)
def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.55, 0.62), (bc - 0.70, 0.62), (bc - 0.50, 0.50), (bc + 0.50, 0.50), (bc + 0.70, 0.62), (bc + 1.55, 0.62), (bc + 1.55, 0.80), (bc - 1.55, 0.80)], s * 0.98, s * 1.12)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16; rim = lambda r, y: [A(wx + r * np.cos(t), y, WR + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR, s * 0.68), rim(WR, s * 0.805)); M.fan("wheel", rim(WR, s * 0.805)); M.fan("wheel", rim(WR + 0.03, s * 0.68))              # 1,435 mm gauge: back to back 1,360 mm, 125 mm wide
            M.box("dark", wx - 0.18, wx + 0.18, s * 0.92, s * 1.18, 0.32, 0.56)
        M.box("rubber", bc - 0.30, bc + 0.30, s * 0.85, s * 1.25, 0.74, 0.845, faces="top")
    M.box("bogie", bc - 0.30, bc + 0.30, -0.98, 0.98, 0.52, 0.72)
    for wx in (bc - WB, bc + WB): M.prism("wheel", "y", wx, WR, 0.09, -0.98, 0.98, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.45, bc + side * 0.95, -0.50, 0.50, 0.30, 0.60)

# ---------------- interior
CEIL = [(LIN, 2.72), (1.32, 3.02), (0.90, 3.18), (0.0, 3.24)]
def interior(M, x0, x1, windows, cls="std", pitch=1.048, seats=None):
    """Floor, walls with the window openings, lit ceiling and rows of seats. seats: (first, last) x of the seat rows"""
    M.quad("floor" if cls == "std" else "carpet", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR)); C = [(-y, z) for y, z in CEIL] + [(y, z) for y, z in reversed(CEIL[:-1])]
    for (ya, za), (yb, zb) in zip(C, C[1:]): M.quad("ceiling", A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.2, s * 0.50, 3.198), A(x1 - 0.2, s * 0.50, 3.198), A(x1 - 0.2, s * 0.80, 3.178), A(x0 + 0.2, s * 0.80, 3.178)); holes = [rrect(a, b, WIN_Z[0], WIN_Z[1], R_WIN, seg=3) for a, b in windows if a > x0 and b < x1]
        M.holes("lining", [(x0, FLOOR), (x1, FLOOR), (x1, 2.72), (x0, 2.72)], holes, lambda u, v, s=s: A(u, s * LIN, v))
    R = [(-LIN, FLOOR), (LIN, FLOOR)] + CEIL + [(-y, z) for y, z in CEIL[-2::-1]]
    for xe in (x0, x1): M.holes("lining", R, [], lambda u, v, xe=xe: A(xe, u, v))
    blocks = {"std": [(-1.42, -0.06), (0.50, 1.42)], "green": [(-1.38, -0.32), (0.32, 1.38)], "gran": [(-1.38, -0.12), (0.62, 1.34)]}[cls]; mat = {"std": "seat", "green": "seatg", "gran": "seatc"}[cls]; a, b = seats or (x0 + .3, x1 - .8); x = a
    while x <= b + 1e-6:
        for y0, y1 in blocks: M.box(mat, x, x + 0.60, y0, y1, FLOOR, FLOOR + 0.45, faces="top"); M.box(mat, x + 0.52, x + 0.70, y0, y1, FLOOR + 0.45, FLOOR + 1.10, faces="top")
        x += pitch

# ---------------- car ends
HOOD, ENDX = .245, .28
def end_wall(M, xe, sg, reach=HOOD):
    """Car end, closed, with the body-coloured hood that carries the outline of the body across to the next car and its dark rubber lip; below it the dampers"""
    H = [p for p in UP[:-1] if p[1] > .95]; H = [(width(.95), .95)] + H; R = [(-y, z) for y, z in UP[:-1]] + [(0, UP[-1][1])] + [(y, z) for y, z in UP[-2::-1]]; M.holes("under", R, [], lambda u, v: A(xe, u, v))
    q = [(-y, z) for y, z in H] + [(0, UP[-1][1])] + [(y, z) for y, z in H[::-1]]; g = lambda k: [(y * k, 2.2 + (z - 2.2) * k) for y, z in q]; a, b, c = g(.992), g(.965), g(.90); xh, xl = xe + sg * (reach - .05), xe + sg * reach
    P = lambda x, L: [A(x, u, v) for u, v in L]; M.ring_wall("green", P(xe, a), P(xh, a), closed=False); M.ring_wall("green", P(xh, a), P(xh, b), closed=False); M.ring_wall("gasket", P(xh, b), P(xl, b), closed=False); M.ring_wall("gasket", P(xl, b), P(xl, c), closed=False); M.ring_wall("gasket", P(xl, c), P(xe, c), closed=False)
    f = [(-H[0][0] * .992, .95), (H[0][0] * .992, .95)]; M.quad("gasket", A(xe, f[0][0], .95), A(xl, f[0][0], .95), A(xl, f[1][0], .95), A(xe, f[1][0], .95))
    M.holes("lining", rrect(-.45, .45, FLOOR, 3.10, .05), [], lambda u, v: A(xe + sg * .004, u, v))
    for s in (-1, 1): M.box("dark", xe - sg * .16, xe + sg * (reach - .01), s * 1.40, s * (width(.84) + .012), .72, .94)
    M.box("steel", xe, xe + sg * (reach + .02), -.16, .16, .86, 1.12)
CELL = .49
def stretch(a, b, wins):
    """A panel between doors in pieces: one round each window, plain ones between and beside them"""
    out = []; x = a
    for p, q in sorted(w for w in wins if a < w[0] and w[1] < b):
        c = (p + q) / 2; u, v = max(a, c - CELL), min(b, c + CELL)
        if u - x > 0.03: out.append((x, u))
        else: u = x
        out.append((u, v)); x = v
    if b - x > 1e-6: out.append((x, b))
    return out
def body(M, x0, x1, doors, wins):
    cuts = [x0] + [v for d, w in sorted(doors) for v in (d - w / 2, d + w / 2)] + [x1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        for s in (-1, 1): [wall(M, s, p, q, wins) for p, q in stretch(a, b, wins)]
    roof(M, x0, x1)

# ---------------- roof parts
def ztop(y): return float(np.interp(abs(y), [p[0] for p in UP[::-1]], [p[1] for p in UP[::-1]]))
def cover(M, x0, x1):
    """Low cover over the cable joint in the middle of the roof near a car end"""
    sec = [(0, .0, .30), (.25, .07, .27), (.75, .07, .27), (1, .0, .30)]; R = [[A(x0 + (x1 - x0) * u, y, z) for y, z in ((-b - .04, 3.60), (-b, 3.645 + h), (b, 3.645 + h), (b + .04, 3.60))] for u, h, b in sec]
    for p, q in zip(R, R[1:]): M.ring_wall("green", p, q, closed=False)
def shield(M, a, b):
    """The two tall plates beside the pantograph, standing on the roof edge"""
    e = [(a, 0), (a + 1.81, .90), (a + 1.95, .955), (a + 2.12, .98), (b - 1.96, .98), (b - 1.79, .955), (b - 1.65, .90), (b, 0)]; y0, y1 = 1.30, 1.24; zb = ztop(y0) - .04
    for s in (-1, 1):
        f = lambda x, h, t: A(x, s * (y0 + (y1 - y0) * h - t), zb + h * .99); P, Q = [f(x, h, 0) for x, h in e], [f(x, h, .07) for x, h in e]
        M.holes("shield", e, [], lambda u, v: f(u, v, 0)); M.holes("shield", e, [], lambda u, v: f(u, v, .07)); M.ring_wall("shield", P, Q)
def pantograph(M, xb, sg, raised):
    """Single arm pantograph: a streamlined cover on two insulators, the arm hinged at xb and reaching sg (+1 or -1) along the car"""
    X = lambda u: xb + sg * u; sec = [(-.95, .02, .10), (-.80, .13, .22), (-.35, .19, .27), (.25, .19, .27), (.62, .12, .22), (.72, .03, .12)]; zc = 4.10
    R = [[A(X(u), b * np.cos(t), zc + h * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)] for u, h, b in sec]
    for p, q in zip(R, R[1:]): M.ring_wall("shield", p, q)
    M.fan("shield", R[0]); M.fan("shield", R[-1])
    for u in (-.42, .34):
        for k in range(5): M.prism("gasket", "z", X(u), 0, .115 if k % 2 == 0 else .08, 3.60 + .075 * k, 3.60 + .075 * (k + 1), n=10)
    M.prism("red", "y", X(.45), 4.18, .10, -.24, .24, n=8); knee, head = ((X(1.55), 0, 4.62), (X(1.30), 0, 5.02)) if raised else ((X(1.72), 0, 4.30), (X(.62), 0, 4.42)); head = (X(.15), 0, 5.00) if raised else head
    M.bar("red", (X(.45), 0, 4.18), knee, .11, .10); M.bar("red", knee, head, .06, .06); M.prism("red", "y", knee[0], knee[2], .05, -.10, .10, n=8)
    h = head; M.box("dark", h[0] - .17, h[0] + .17, -.55, .55, h[2], h[2] + .05)
    for s in (-1, 1): M.bar("red", (h[0], s * .53, h[2] + .03), (h[0], s * .80, h[2] - .02), .05, .04); M.bar("red", (h[0], s * .80, h[2] - .02), (h[0], s * .92, h[2] - .16), .045, .035)
def cable(M, x0, x1):
    M.prism("dark", "x", 0.0, 3.672, .026, x0, x1, n=6, caps=False)
    for x in np.arange(x0 + .9, x1 - .2, 2.2): M.box("insul", x - .05, x + .05, -.055, .055, 3.62, 3.71, faces="top")

# ---------------- the nose: a grid of stations along it and points round the section. Shapes are cut into the grid, so they lie in the surface itself
XS = [.012, .03, .06, .11, .18, .27, .38, .50, .60, .68, .76, .84, .92, 1.00, 1.08, 1.17, 1.26, 1.36, 1.46, 1.57, 1.68, 1.74, 1.80, 1.86, 1.92, 1.98, 2.04, 2.10, 2.16, 2.22, 2.28, 2.335, 2.39, 2.445, 2.50, 2.555, 2.61, 2.665, 2.72, 2.775, 2.83, 2.885, 2.94, 3.05, 3.11, 3.17, 3.235, 3.30, 3.37, 3.44, 3.52, 3.60, 3.69, 3.78, 3.87, 3.97, 4.07, 4.17, 4.285, 4.40, 4.54, 4.68, 4.95, 5.20, 5.42, 5.62, 5.82, 6.04, 6.28, 6.54, 6.80, 7.06, 7.30, 7.52, 7.74, 7.96, 8.20, 8.46, 8.75, 9.05, 9.36, 9.68, 10.0, 10.35, 10.7, 11.1, 11.5, 11.9, 12.3, 12.7, 13.1, 13.5, 13.9, 14.3, 14.9, NOSE_LEN]
class Nose:
    def __init__(s): s.G = np.array([SURF.half(x, TS) for x in XS]); s.xs = np.array(XS); s.nt = SURF.nt; s.ts = TS
    def at(s, x, t, inset=0.0):
        """point of the mesh itself (flat between its grid lines, cut along the same diagonal as the faces)"""
        i = int(np.clip(np.searchsorted(s.xs, x, "right") - 1, 0, len(s.xs) - 2)); j = int(np.clip(np.floor(t), 0, s.nt - 1)); u = (x - s.xs[i]) / (s.xs[i + 1] - s.xs[i]); v = t - j; g = s.G
        a, b, c, d = g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]; p = a + u * (b - a) + v * (c - b) if u >= v else a + v * (d - a) + u * (c - d); return np.array((x, *p))
    def t_of(s, x, z, t0, t1):
        """the place round the section at height z between the places t0 (higher) and t1"""
        T = np.linspace(t0, t1, 241); Z = np.array([s.at(x, t)[2] for t in T]); return float(np.interp(-z, -np.maximum.accumulate(Z[::-1])[::-1], T))
    def lay(s, M, mat, shape, side, move=None):
        """shape in (x, t), cut along the grid and its diagonals; move: shifts a point (x, y, z), for parts behind the surface"""
        x0, t0, x1, t1 = shape.bounds; move = move or (lambda x, t, p: p)
        for i in range(len(s.xs) - 1):
            a, b = s.xs[i], s.xs[i + 1]
            if b <= x0 or a >= x1: continue
            for j, k in zip(s.ts, s.ts[1:]):
                if k <= t0 or j >= t1: continue
                for tri in (((a, j), (b, j), (b, k)), ((a, j), (b, k), (a, k))):
                    P = Polygon(tri); g = P if shape.contains(P) else P.intersection(shape)
                    for q in shapely.get_parts(g):
                        if q.geom_type != "Polygon" or q.area < 1e-6: continue
                        for c in [list(q.exterior.coords)[:3]] if q is g and len(q.exterior.coords) == 4 else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]:
                            p = [move(*v, s.at(*v)) for v in c]; ccw = Polygon(c).exterior.is_ccw; p = p if ccw == (side > 0) else p[::-1]
                            if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: M.tri(mat, *(A(x, side * y, z) for x, y, z in p))
    def paint(s, M, layers, side, region=None, move=None):
        """layers [(material, shape)]: a later one covers the earlier ones"""
        left = region or sbox(s.xs[0], 0, s.xs[-1], s.nt)
        for m, q in reversed(layers):
            p = q.intersection(left); left = left.difference(q)
            if m and not p.is_empty: s.lay(M, m, p, side, move)
N = Nose()
def tline(pts, t0=9, t1=BOLT): return [(x, N.t_of(x, z, t0, t1)) for x, z in pts]           # (x, z) points on the side of the nose as (x, t)
def fine(P, step=.10):
    """More points along the edges, so that a straight line on the side stays straight on the curved nose"""
    o = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, int(np.ceil(abs(b[0] - a[0]) / step))); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return o
def grow(P, d): return affinity.scale(affinity.scale(P, 1, .13, origin=(0, 0)).buffer(d, quad_segs=6), 1, 1 / .13, origin=(0, 0))
def curve(P, n=6, mirror=False):
    """Smooth closed outline through points in (x, t); mirror: the points are the half beside the middle line"""
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); P = np.r_[P, (P[::-1] * (1, -1))[1:-1]] if mirror else P; Q = np.r_[P, P[:1]]; d = np.sqrt(np.hypot(*(np.diff(Q, axis=0) * (1, .13)).T)); u = np.r_[0, np.cumsum(d)]; f = CubicSpline(u, Q, bc_type="periodic")
    return Polygon(f(np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b in zip(u, u[1:])]))).buffer(0)
HALF = sbox(0, 0, NOSE_LEN, 40)
GLASS = [(5.53, 0), (5.53, 1.4), (5.55, 2.7), (5.66, 3.8), (5.90, 4.75), (6.22, 5.45), (6.60, 6.12), (7.00, 6.68), (7.36, 6.88), (7.66, 6.55), (7.90, 5.75), (8.05, 4.80), (8.13, 3.95), (8.02, 3.42), (7.84, 2.85), (7.68, 2.0), (7.58, 1.0), (7.55, 0)]
PANE = [(5.62, 0), (5.62, 2.0), (5.68, 3.55), (5.88, 4.18), (6.35, 4.22), (6.86, 3.98), (6.94, 3.60), (6.86, 2.75), (6.76, 1.6), (6.72, 0)]
SIDEP = [(6.30, 5.05), (6.62, 5.02), (7.10, 4.82), (7.62, 4.58), (7.80, 4.66), (7.74, 5.30), (7.50, 6.05), (7.20, 6.30), (6.88, 6.10), (6.55, 5.60)]
def rounded(P, r): q = affinity.scale(Polygon(P), 1, .13, origin=(0, 0)).buffer(-r).buffer(r * 2, quad_segs=5).buffer(-r); return affinity.scale(q, 1, 1 / .13, origin=(0, 0))
def disc(x, t, r): dt = r / .149; return Polygon([(x + r / .36 * np.cos(a), t + dt * np.sin(a)) for a in np.radians(np.arange(0, 360, 24))])
LAMPS = [(7.04, .52), (7.08, 1.57)]; TAIL = [(7.12, 2.42), (7.20, 3.05), (7.31, 3.05), (7.24, 2.42)]
CREW_X, PASS_X, PASS_W = 12.655, 13.838, .73; CREW = (12.50, 12.84, 2.37, 2.90)
def _seam():
    o = []
    for t in np.linspace(0, SURF.nt, 97):
        x = .66
        for _ in range(8): y, z = SURF.half(x, [t])[0]; x = S.seam(y, z)
        o.append((x, t))
    return o
def split(L):
    """The line with a point wherever it crosses the grid of the nose or a diagonal of it, so that what is built along it meets the cut faces exactly"""
    o = []; X = np.array(XS)
    for (xa, ta), (xb, tb) in zip(L, L[1:]):
        k = {0.0}
        for v, a, b in ((X, xa, xb), (TS, ta, tb)):
            if abs(b - a) > 1e-9: k |= {float(q) for q in (v - a) / (b - a) if 1e-6 < q < 1 - 1e-6}
        c = sorted(k) + [1.0]
        for u, v in zip(c, c[1:]):
            m = (u + v) / 2; xm, tm = xa + (xb - xa) * m, ta + (tb - ta) * m; i = int(np.clip(np.searchsorted(X, xm) - 1, 0, len(X) - 2)); g = lambda q: (xa + (xb - xa) * q - X[i]) / (X[i + 1] - X[i]) - (ta + (tb - ta) * q - np.floor(tm)); a, b = g(u), g(v)
            if a * b < -1e-12: k.add(u + (v - u) * a / (a - b))
        o += [(xa + (xb - xa) * q, ta + (tb - ta) * q) for q in sorted(k)]
    return o + [L[-1]]
SEAM = split(_seam()); COVER = Polygon([(0, 0)] + SEAM + [(0, SURF.nt)]).buffer(0)
PINKL = [(4.83, GRN), (5.15, GRN + 1.4), (5.5, GRN + 3.3), (5.85, GRN + 5.2), (6.28, PNK), (NOSE_LEN, PNK), (NOSE_LEN, GRN)]
PDOOR = Polygon(tline(fine([(PASS_X - PASS_W / 2, DOOR_Z[0]), (PASS_X + PASS_W / 2, DOOR_Z[0]), (PASS_X + PASS_W / 2, DOOR_Z[1]), (PASS_X - PASS_W / 2, DOOR_Z[1])])))
def nose_layers(lamps):
    lit = "head" if lamps == "head" else "headoff"; L = [("white", sbox(0, GRN, NOSE_LEN, SURF.nt)), ("under", sbox(1.0, FOOT, NOSE_LEN, SURF.nt)), ("cover", sbox(3.38, BOLT, NOSE_LEN, FOOT)), ("green", sbox(0, 0, NOSE_LEN, GRN)), ("pink", Polygon(PINKL)),
         ("screen", curve(GLASS, mirror=True).intersection(HALF)), ("cabgl", rounded([(x, -t) for x, t in PANE[::-1]] + PANE[1:-1], .03).intersection(HALF)), ("cabgl", curve(SIDEP, 4)), *[(lit, disc(x, t, .062)) for x, t in LAMPS], ("tail" if lamps == "tail" else "tailoff", Polygon(TAIL)),
         ("screen", Polygon(tline(fine(rrect(CREW[0], CREW[1], CREW[2], CREW[3], .09, seg=3), .06))))]
    return L
def nose_door(M, s, layers):
    """The passenger door behind the crew door stands where the nose still curves: the leaf is a piece of the same surface, a little behind it"""
    x0, x1 = PASS_X - PASS_W / 2, PASS_X + PASS_W / 2; L = split(list(PDOOR.exterior.coords)); P = [N.at(*q) for q in L]; g = lambda p, d, z=None: A(p[0], s * (p[1] - d), p[2] if z is None else z)
    for (xa, ta), (xb, tb), a, b in zip(L, L[1:], P, P[1:]):          # the doorway's sides run along the cut edge itself, so there is no slit beside them
        t = (ta + tb) / 2; side = abs(xb - xa) < 1e-6; low = not side and a[2] < 2; m = "steel" if low else "green" if t < GRN else "pink" if t < PNK else "white"
        M.quad(m, g(a, 0), g(b, 0), g(b, DI), g(a, DI)); M.quad("steel" if low else "reveal", g(a, DI), g(b, DI), g(b, WALL_T), g(a, WALL_T))
        if low: M.quad("floor", g(a, WALL_T), g(b, WALL_T), g(b, WALL_T, FLOOR), g(a, WALL_T, FLOOR))
    with K.leaf(M, s, x0, x1, 1, group=("door", s, round(PASS_X, 3)), y=1.58, zc=sum(DOOR_Z) / 2): N.paint(M, [q for q in layers if q[0] in ("white", "green", "pink")], s, PDOOR, lambda x, t, p: p - np.array([0, DI, 0]))

# ---------------- the coupler cover: two halves that go back into the nose and turn at the same time, in one motion, until they lie along its side walls with their edges a little ahead of the rim
PIVOT, SHIFT, TURN = (.72, .86), (.98, .08), -40.0
def seam_ring(k=1.0, back=0.0):
    """points of the cover's edge, drawn in by the factor k towards the middle of the opening"""
    P = [N.at(x, t) for x, t in SEAM]; return [np.array([x + back, y * k, 1.14 + (z - 1.14) * k]) for x, y, z in P]
def coupler_cover(M, layers):
    fr = lambda x, t, p: np.array([min(p[0] + .022, .74), p[1] * .972, 1.14 + (p[2] - 1.14) * .965])
    for s, nm in ((-1, "nose_cover_L"), (1, "nose_cover_R")):
        with M.part(nm, kind="nose", ref=A(PIVOT[0], s * PIVOT[1], 1.15), shift=A(SHIFT[0], s * SHIFT[1], 0), turn=s * TURN):
            N.paint(M, [q for q in layers if q[0] in ("white", "green")], s, COVER.intersection(sbox(XS[0], 0, 2, SURF.nt))); N.lay(M, "hollow", COVER.intersection(sbox(XS[0], 0, 2, SURF.nt)), s, fr)
            h = N.G[0]; c = A(XS[0] - .010, 0, S.LINE)
            for j, (a, b) in enumerate(zip(h, h[1:])): M.tri("green" if j < GRN else "white", c, *[A(XS[0], s * y, z) for y, z in ((a, b) if s < 0 else (b, a))])
            r = [A(x, s * y, z) for x, y, z in seam_ring()]; q = [A(*(fr(x, t, N.at(x, t)) * (1, s, 1))) for x, t in SEAM]; M.ring_wall("hollow", r, q, closed=False)
            e = [N.at(x, 0) for x in XS if x < SEAM[0][0]] + [N.at(*SEAM[0])]; f = [N.at(x, SURF.nt) for x in XS if x < SEAM[-1][0]] + [N.at(*SEAM[-1])]           # the edge along the middle
            for L, t in ((e, 0), (f, SURF.nt)): M.ring_wall("hollow", [A(*p) for p in L], [A(*fr(p[0], t, p)) for p in L], closed=False)
COUPLER_IN = .41         # how far the coupler is drawn in while the nose is shut
def coupler(M, xf=.36, y=.06, z=.97, r=.066, reach=.15, deep=.18, n=16):
    """The coupler, a part of its own that slides out of the open nose. Drawn out, its face is .36 m behind the tip, so two faces touch when the noses stand .72 m into each other: a cone on one side, on the other a round hole that takes the cone of the other train, an air pipe under them, and the cover of the electric connector on top"""
    ring = lambda u, w, q: [(u + q * np.cos(t), w + q * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]; at = lambda x, pts: [A(x, u, v) for u, v in pts]
    H, P = ring(-y, z, r), ring(0, .852, .026); shape = lambda b, t: [(-.10, .80 - t), (.10, .80 - t), (b, .87), (b, 1.10), (-b, 1.10), (-b, .87)]
    with M.part("coupler", kind="slide", ref=A(1.0, 0, 1.0), rest=A(COUPLER_IN, 0, 0)):
        for m, x0, x1, q, holes in (("dark", xf, xf + .06, shape(.175, 0), [ring(-y, z, r + .012), P]), ("steel", xf + .06, .84, shape(.160, -.012), [H])):          # the face plate and the head behind it, open where the holes are
            M.holes(m, q, holes, lambda u, v, x=x0: A(x, u, v)); M.ring_wall(m, at(x0, q), at(x1, q)); M.holes(m, q, [H] if m == "dark" else [], lambda u, v, x=x1: A(x, u, v))
        M.ring_wall("steel", at(xf, ring(-y, z, r + .012)), at(xf + .004, H)); M.ring_wall("hollow", at(xf + .004, H), at(xf + deep, H)); M.fan("hollow", at(xf + deep, H))
        M.ring_wall("steel", at(xf, P), at(xf + .004, ring(0, .852, .014))); M.fan("hollow", at(xf + .004, ring(0, .852, .014)))
        c = [at(xf - d, ring(y, z, q)) for d, q in ((-.01, .062), (.03, .057), (.07, .046), (.11, .032), (reach - .012, .018), (reach, .008))]
        for a, b in zip(c, c[1:]): M.ring_wall("steel", a, b)
        M.fan("steel", c[-1])
        M.box("steel", .385, .74, -.215, .215, 1.10, 1.135); M.box("dark", .43, .74, -.18, .18, 1.135, 1.292); M.prism("steel", "y", .427, 1.218, .062, -.18, .18, n=14)          # the connector behind its rounded cover, between two cheeks
        for s in (-1, 1): M.box("dark", .375, .74, s * .182, s * .235, 1.135, 1.285); M.prism("dark", "x", s * .145, 1.225, .048, .74, 1.08, n=12); M.prism("steel", "x", s * .145, 1.225, .054, .75, .80, n=12)
        M.box("dark", .84, 2.35, -.11, .11, .86, 1.08)
def room_ring(q):
    """the section of the room at the share q of its length: just inside the skin, with a level floor behind the rim"""
    L = []
    for x, t in SEAM:
        u = x + (2.35 - x) * q; y, z = N.at(u, t)[1:]; w = max(z + .012 * np.sign(1.14 - z), min(N.at(x, t)[2] + .012, 1.14))
        S = np.array([N.at(u, k)[1:] for k in np.linspace(0, SURF.nt, 4 * SURF.nt + 1)]); near = abs(S[:, 1] - w) < .03          # where the floor is lifted the skin is narrower or wider than at the point itself
        if y > .02 and near.any(): y = min(y, S[near, 0].min())
        L.append((u, max(y - .025, 0) if y > .02 else 0, w))
    return L
def coupler_room(M):
    """What the open cover shows: a rim, a dark room and the coupler"""
    for s in (-1, 1):
        a = [A(x, s * y, z) for x, y, z in seam_ring()]; b = [A(x, s * y, z) for x, y, z in seam_ring(.955, .012)]; M.ring_wall("steel", a, b, closed=False); L = [b]
        for q in (.02, .12, .25, .37, .5, .62, .75, .87, 1): L.append([A(x, s * y, z) for x, y, z in room_ring(q)])          # the side walls follow the skin of the nose from the rim to the back of the room, so the halves have their place there
        for u, w in zip(L, L[1:]): M.ring_wall("hollow", u, w, closed=False)
    q = [(y, z) for _, y, z in room_ring(1)]; M.holes("hollow", q + [(-y, z) for y, z in q[-2:0:-1]], [], lambda u, v: A(2.35, u, v))
    coupler(M); M.box("dark", 1.05, 1.45, -.30, .30, 1.33, 1.44)
    for s in (-1, 1):
        M.box("steel", .94, 1.00, s * .55, s * .61, .72, 1.42); M.box("steel", .96, 1.02, s * .30, s * .61, 1.36, 1.42)
def _section(x):
    """the cross section of the nose at x"""
    P = SURF.half(x, np.linspace(0, SURF.nt, 8 * SURF.nt + 1)); return Polygon([*P, *(P[::-1] * (-1, 1))]).buffer(0)
def plough(M):
    """The scooped plough under the lip, a shallow V in plan"""
    lo = [(1.29, 0), (1.36, .42), (1.55, .84), (1.95, 1.05), (2.35, 1.23), (2.60, 1.32), (2.85, 1.355), (3.10, 1.386), (3.35, 1.402)]; hi = [(1.35, 0), (1.45, .42), (1.66, .80), (2.05, 1.00), (2.40, 1.17), (2.62, 1.28), (2.85, 1.35), (3.10, 1.384), (3.35, 1.40)]
    lo_z = lambda x: float(np.interp(x, [2.3, 2.6, 2.85, 3.1, 3.35], [.109, .122, .148, .164, .172])); C = []          # the top edge: a smooth line of the plough's own, a few millimetres outside the shell, so that no face of the shell shows in it
    for k in np.linspace(0, len(lo) - 1, 8 * (len(lo) - 1) + 1):
        a, b = (np.array([np.interp(k, range(len(L)), [p[i] for p in L]) for i in (0, 1)]) for L in (lo, hi)); a = np.r_[a, lo_z(a[0])]; b = np.r_[b, np.interp(k, range(len(hi)), [.47 if p[0] < 2.2 else .42 for p in hi])]
        far = lambda p: (lambda q, P: q.distance(P) * (-1 if q.contains(P) else 1))(_section(p[0]), Point(p[1], p[2]))
        w = np.linspace(0, 1, 241); d = np.array([far(a + (b - a) * v) for v in w]); j = np.where(d < .005)[0]
        if len(j) and j[0] == 0: break
        C.append((a, a + (b - a) * (w[j[0]] if len(j) else 1.)))
    lo_, top = (np.array(q) for q in zip(*C)); up = top.copy(); up[1:-1] = gaussian_filter1d(top, .7, axis=0, mode="nearest")[1:-1]; inn = up * (1, .975, 1) + (0, 0, .055)
    for s in (-1, 1):
        a, b, c = ([A(x, s * y, z) for x, y, z in q] for q in (lo_, up, inn)); M.ring_wall("cover", a, b, closed=False); M.ring_wall("under", b, c, closed=False); M.ring_wall("under", a, [A(p[0], 0, p[2]) for p in a], closed=False)
        for y in (.465, .57, .68, .79):                     # four round holes each side
            f = lambda q, z: np.interp(q, [p[1] for p in lo], [p[0] for p in lo]) + (z - .109) / .361 * (np.interp(q, [p[1] for p in hi], [p[0] for p in hi]) - np.interp(q, [p[1] for p in lo], [p[0] for p in lo])) - .014
            M.fan("dark", [A(float(f(y + .028 * np.cos(t), .215 + .040 * np.sin(t))), s * (y + .028 * np.cos(t)), .215 + .040 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)])
def wiper(M):
    def on(x, t, s, d): p, a, b, c = N.at(x, t), N.at(x + .05, t), N.at(x, t + .2), N.at(x, max(0, t - .2)); n = np.cross(a - p, b - c); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; q = p + n * d; return (q[0], s * q[1], q[2])
    for s in (-1, 1): p = on(5.52, 3.05, s, 0); M.prism("dark", "z", p[0], p[1], .045, p[2] - .03, p[2] + .05, n=8); M.bar("dark", on(5.55, 3.05, s, .04), on(6.30, 3.55, s, .035), .022, .022); M.bar("dark", on(5.95, 3.42, s, .02), on(6.72, 3.42, s, .02), .02, .03)
def cab_inside(M, layers):
    """Driver's cab behind the glass: dark lining, floor, desk with its screens, seat and rear wall"""
    X = [x for x in XS if 5.1 < x < 8.6]; hole = grow(shapely.union_all([q for m, q in layers if m in ("cabgl",)]), .02); reg = sbox(X[0], 0, X[-1], 11).difference(hole); fl = 1.66
    ins = lambda x, t, p: np.array([p[0], max(0, p[1] - .035) if t > 5 else p[1] * .97, p[2] - (.04 if t < 9 else .02)])
    for s in (-1, 1):
        N.lay(M, "cablin", reg, s, ins)
        for a, b in zip(X, X[1:]): p, q = ins(a, 11, N.at(a, 11)), ins(b, 11, N.at(b, 11)); M.quad("cablin", A(a, s * p[1], p[2]), A(b, s * q[1], q[2]), A(b, s * q[1], fl), A(a, s * p[1], fl)); M.quad("cablin", A(a, 0, fl), A(b, 0, fl), A(b, s * q[1], fl), A(a, s * p[1], fl))
    for xe in (X[0], X[-1]): p = [ins(xe, t, N.at(xe, t)) for t in range(0, 12)]; M.holes("cablin", [(-y, z) for _, y, z in p[1:]][::-1] + [(0, p[0][2])] + [(y, z) for _, y, z in p[1:]] + [(p[-1][1], fl), (-p[-1][1], fl)], [], lambda u, v: A(xe, u, v))
    M.box("dark", 5.75, 6.25, -.52, .52, fl, 2.12, faces="top"); M.quad("desk", A(5.72, -.50, 2.13), A(6.28, -.50, 2.17), A(6.28, .50, 2.17), A(5.72, .50, 2.13)); M.box("seat", 6.75, 7.15, -.23, .23, fl, 1.98, faces="top"); M.box("seat", 7.08, 7.20, -.23, .23, 1.96, 2.45, faces="top")

# ---------------- cars
CAB_LEN, MID_LEN = 26.5, 25.0; CAB_BOGIES, MID_BOGIES = (5.28, 22.75), (3.75, 21.25)
def dest(M, xc, w, zc=3.045, h=.205):
    """Side display, both sides: a blank dark panel of its own in the wall"""
    for s in (-1, 1): face4(M, "dest", s, xc - w / 2, xc + w / 2, zc - h / 2, zc + h / 2, off=.012)
    for s in (-1, 1):                                      # and a plate behind it, so that nothing shows along its edges
        for u, v in zip(r := rows(zc - h / 2 - .03, zc + h / 2 + .03), r[1:]): face4(M, "dark", s, xc - w / 2 - .03, xc + w / 2 + .03, u, v, off=-.02)
CARS = {     # doors (centre, width), windows (first centre, pitch, how many) or a list, class, centre of the long and of the small display; metres from the end nearer car 1, cab cars from the nose
    1: dict(doors=[(PASS_X, PASS_W), (22.55, .73)], wins=(15.967, 1.048, 6), dest=(21.208, 15.967)),
    3: dict(doors=[(1.79, .73), (21.07, .73)], wins=(3.046, 1.048, 17), dest=(19.814, 3.046), panto=(22.45, -1, False)),
    5: dict(doors=[(3.755, .73), (21.215, 1.05)], wins=[5.797 + 1.048 * k for k in range(12)] + [18.701], dest=(17.325, 5.797)),
    7: dict(doors=[(1.79, .73), (21.07, .73)], wins=(3.046, 1.048, 17), dest=(19.814, 3.046), panto=(20.05, 1, True)),
    9: dict(doors=[(21.225, 1.23)], wins=[1.463] + [3.33 + 1.1572 * k for k in range(14)], dest=(18.373, None), cls="green"),
    10: dict(doors=[(PASS_X, PASS_W)], wins=(16.271, 1.31, 6), dest=(16.271, None), cls="gran")}
for k in (2, 4, 6, 8): CARS[k] = dict(doors=[(.765, .73), (24.235, .73)], wins=(2.544, 1.048, 20), dest=(22.456, 2.544))
WW = .548
def layout(no): c = CARS[no]; w = c["wins"]; w = [w[0] + w[1] * k for k in range(w[2])] if isinstance(w, tuple) else w; return c["doors"], [(x - WW / 2, x + WW / 2) for x in w]
def toilets(M, x0, x1, xd):
    """Closed rooms beside the vestibule at the end nearer car 10, their walls clear of the gangway"""
    for s in (-1, 1): M.quad("lining", A(x0, s * .52, FLOOR), A(x1, s * .52, FLOOR), A(x1, s * .52, 3.05), A(x0, s * .52, 3.05))
    M.quad("floor", A(x0, -.52, FLOOR), A(x1, -.52, FLOOR), A(x1, .52, FLOOR), A(x0, .52, FLOOR)); M.quad("ceiling", A(x0, -.52, 3.05), A(x1, -.52, 3.05), A(x1, .52, 3.05), A(x0, .52, 3.05))
    for s in (-1, 1): M.quad("leaf", A(x0 + .35, s * .515, FLOOR + .02), A(x0 + 1.0, s * .515, FLOOR + .02), A(x0 + 1.0, s * .515, 2.75), A(x0 + .35, s * .515, 2.75))
def backing(M, x):
    """A narrow band behind the joint between the nose and the body, so that no light shows through it"""
    P = _G[:BOLT + 1]; q = [(y - .006, z - (.006 if z > 3.4 else 0)) for y, z in P]; q[0] = (0, P[0][1] - .006)
    for s in (-1, 1):
        for (ya, za), (yb, zb) in zip(q, q[1:]): c = [A(x - .03, s * ya, za), A(x + .03, s * ya, za), A(x + .03, s * yb, zb), A(x - .03, s * yb, zb)]; M.quad(mat_at((za + zb) / 2), *(c if s < 0 else c[::-1]))
def build_cab(no, lamps):
    M = Mesh(); dl, win = layout(no); L = nose_layers(lamps); b0, b1 = CAB_BOGIES; well = (b0 - WELL, b0 + WELL); x1 = CAB_LEN - ENDX
    for s in (-1, 1):
        N.paint(M, L + [(None, PDOOR), (None, sbox(well[0], FOOT, well[1], SURF.nt)), (None, COVER)], s); nose_door(M, s, L)
        for a, b in zip(v := [well[0]] + [x for x in XS if well[0] < x < well[1]] + [well[1]], v[1:]):
            for j in range(BOLT, FOOT): M.quad("under", *[A(x, s * (N.at(x, t)[1] - .035), N.at(x, t)[2]) for x, t in ((a, j), (b, j), (b, j + 1), (a, j + 1))])
            M.quad("under", *[A(x, s * (N.at(x, FOOT)[1] - d), N.at(x, FOOT)[2]) for x, d in ((a, 0), (b, 0), (b, .035), (a, .035))])
    for x in well: p = [N.at(x, t) - (0, .006 if t < FOOT else 0, 0) for t in range(BOLT, FOOT + 1)]; M.holes("under", [(-y, z) for _, y, z in p] + [(y, z) for _, y, z in p[::-1]], [], lambda u, v, x=x: A(x, u, v))
    za = [N.at(x, BOLT)[2] - .005 for x in well]; ya = [N.at(x, BOLT)[1] - .03 for x in well]; M.quad("under", A(well[0], -ya[0], za[0]), A(well[1], -ya[1], za[1]), A(well[1], ya[1], za[1]), A(well[0], ya[0], za[0]))
    backing(M, NOSE_LEN); coupler_cover(M, L); coupler_room(M); plough(M); cab_inside(M, L); wiper(M)
    body(M, NOSE_LEN, x1, [d for d in dl if d[0] > NOSE_LEN], win); room = (win[0][0] - .5, win[-1][1] + .5); rooms = [room]
    passenger_doors(M, [d for d in dl if d[0] > NOSE_LEN], win, NOSE_LEN, x1, rooms); vestibule(M, [d for d in dl if d[0] < NOSE_LEN], 12.9, x1, rooms); end_wall(M, x1, 1); interior(M, *room, win, CARS[no].get("cls", "std"), pitch=1.048 if no == 1 else 1.31, seats=(win[0][0] - .2, win[-1][0] - .1))
    if no == 1: toilets(M, 23.2, x1 - .05, 22.55)
    bogie(M, b0, False); bogie(M, b1, False); skirt(M, NOSE_LEN, x1, [b1]); d = CARS[no]["dest"]; dest(M, d[0], .765)
    if d[1]: dest(M, d[1], .285, 3.05, .10)
    return M
def build_mid(no):
    M = Mesh(); x0, x1 = ENDX, MID_LEN - ENDX; dl, win = layout(no); c = CARS[no]; cls = c.get("cls", "std"); body(M, x0, x1, dl, win); main = win[1:] if no == 9 else win
    room = (main[0][0] - .42, main[-1][1] + .42); passenger_doors(M, dl, win, x0, x1, [room]); end_wall(M, x0, -1); end_wall(M, x1, 1); interior(M, *room, win, cls, pitch=1.157 if cls == "green" else 1.048, seats=(main[0][0] - .2, main[-1][0] - .1))
    if no == 9: [M.quad("lining", A(x, -LIN, FLOOR), A(x, LIN, FLOOR), A(x, LIN, 3.05), A(x, -LIN, 3.05)) for x in (.9, 2.1)]
    if no % 2: toilets(M, dl[-1][0] + dl[-1][1] / 2 + .3, x1 - .05, 0)
    if dl[0][0] > 1.5:                                         # rooms from the car end to the door, on both sides of the saloon where it lies between them
        a, b = x0 + .05, dl[0][0] - dl[0][1] / 2 - .3; [toilets(M, p, q, 0) for p, q in ([(a, room[0]), (room[1], b)] if room[1] < b else [(a, b)])]
    for bc in MID_BOGIES: bogie(M, bc, True)
    skirt(M, x0, x1, MID_BOGIES); a, b = 1.3, 23.7
    if "panto" in c: xb, sg, up = c["panto"]; shield(M, 17.83, 24.60); pantograph(M, xb, sg, up); b = min(xb, xb + sg * 1.7) - 1.0
    if 3 <= no <= 7:
        cable(M, a, b); cover(M, .55, 1.6)
        if "panto" not in c: cover(M, 23.4, 24.45)
    d = c["dest"]; dest(M, d[0], .765)
    if d[1]: dest(M, d[1], .285, 3.05, .10)
    return M
NAMES = ["car01_e523", "car02_e526_100", "car03_e525", "car04_e526_200", "car05_e525_400", "car06_e526_300", "car07_e525_100", "car08_e526_400", "car09_e515", "car10_e514"]
FORMATION = [(f, int(f[3:5]) == 10, CAB_LEN if int(f[3:5]) in (1, 10) else MID_LEN) for f in NAMES]          # car 1 (Tokyo end) leads with its headlamps on; car 10 is turned round, tail lamps on
def build(name): n = int(name[3:5]); return build_cab(n, "head" if n == 1 else "tail") if n in (1, 10) else build_mid(n)
def plan(name):
    """What the pictures need to know of a car: the pieces of its side walls between the doors, as (start, end, window or None), its doors and windows"""
    n = int(name[3:5]); dl, win = layout(n); cab = n in (1, 10); x0, x1 = (NOSE_LEN, CAB_LEN - ENDX) if cab else (ENDX, MID_LEN - ENDX); dd = [d for d in dl if d[0] > x0]
    cuts = [x0] + [v for d, w in sorted(dd) for v in (d - w / 2, d + w / 2)] + [x1]; return [(p, q, next((w for w in win if p < (w[0] + w[1]) / 2 < q), None)) for a, b in zip(cuts[::2], cuts[1::2]) for p, q in stretch(a, b, win)], dl, win
if __name__ == "__main__":
    OUT = sys.argv[1]; only = sys.argv[2:]; os.makedirs(OUT, exist_ok=True); man = []; tot = 0
    for name, flip, ln in FORMATION:
        man.append(dict(file=name, flip=flip, gap=0.0, length=round(ln, 3)))
        if only and name not in only: continue
        n = write_glb(build(name), f"{OUT}/{name}.glb", name, generator="JP Trains 2 builder (E5)"); tot += n; print(name, n, "tris", flush=True)
    print("total", tot); json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
