"""JR Central N700S (Tokaido J set, 16 cars) for the Japanese Trains mod.
usage: python n700s_lowpoly.py OUT_DIR   writes the 16 cars and formation.json; n700s_textures.py then draws the pictures.

Units are metres, built Z-up with the car along +X, written to .glb as Y-up. Cab cars: the nose tip is at x = 0 and the car runs to the
coupler face at x = 27.35. Intermediate cars: coupler face to coupler face, x = 0 to 25.0. The nose surface is in n700s_nose.py; the body
section is the last section of the nose, so the two meet without a step.
"""
import sys, json, os
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely import affinity
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lowpoly_kit import Mesh, A, MAT, rrect, write_glb
import lowpoly_kit as K
import n700s_nose as S
MAT.update({
    "white": dict(c=(243, 244, 242), metal=0.05, rough=0.35), "blue": dict(c=(18, 58, 148), metal=0.05, rough=0.35),
    "screen": dict(c=(20, 27, 36), metal=0.35, rough=0.06), "frame": dict(c=(92, 96, 108), metal=0.1, rough=0.5), "cabgl": dict(c=(30, 58, 60), metal=0.2, rough=0.08, alpha=0.62),
    "cover": dict(c=(118, 122, 128), metal=0.2, rough=0.6), "under": dict(c=(70, 72, 77), metal=0.2, rough=0.7), "hood": dict(c=(214, 211, 203), metal=0.0, rough=0.8),
    "lens": dict(c=(150, 160, 172), metal=0.4, rough=0.12), "cablin": dict(c=(58, 62, 68), metal=0.0, rough=0.9), "dest": dict(c=(14, 14, 16), metal=0.0, rough=0.35),
    "seatg": dict(c=(122, 98, 80), metal=0.0, rough=0.85), "seat": dict(c=(46, 74, 150), metal=0.0, rough=0.85), "carpet": dict(c=(96, 92, 104), metal=0.0, rough=0.9)})

# ---------------- body section and heights
S.setup([(0, 3.60), (.4, 3.597), (.8, 3.585), (1.05, 3.565), (1.28, 3.53), (1.46, 3.455), (1.60, 3.30), (1.668, 3.02), (1.68, 2.1), (1.68, 1.88), (1.68, 1.68), (1.68, 1.5), (1.639, 1.2)])
N = S.Nose(); NOSE_LEN = S.LEN; GREY_Z = S.GREY
HALF_W = 1.68; WIN_Z = (2.08, 2.61); BAND = (1.755, 1.945); THIN = (1.625, 1.69); FLOOR = 1.30; LIN = 1.58; DOOR_Z = (1.20, 3.15); WALL_T = 0.10; PLUG = 0.06; ROOF_Z = 3.40
_g = N.G[-1]; _a, _b = max(j for j in range(S.GR) if _g[j][1] >= WIN_Z[1] + .06), min(j for j in range(S.GR) if _g[j][1] <= BAND[1])      # the wall is straight from the stripe to above the windows
for _j in range(_a + 1, _b): _g[_j][0] = np.interp(_g[_j][1], [_g[_b][1], _g[_a][1]], [_g[_b][0], _g[_a][0]])
_G = [tuple(p) for p in N.G[-1]]; UP = [p for j, p in reversed(list(enumerate(_G[:S.GR + 1]))) if not (_a < j < _b and N.ts[j] % 1)]; LOW = _G[S.GR:]                  # above the line: from the line to the middle of the roof; below it: from the line to the middle of the floor
def width(z): return float(np.interp(z, [p[1] for p in UP], [p[0] for p in UP]))
def rows(z0, z1, extra=()):
    """Heights of the section's points between z0 and z1, with the given ones added."""
    q = sorted({round(z, 4) for _, z in UP if z0 < z < z1} | {round(z, 4) for z in extra if z0 < z < z1}); r = [z0]
    for z in q + [z1]:
        if z - r[-1] > 0.004 or z in (z1, *extra): r.append(z)
    return r
STRIPES = (*THIN, *BAND)
def mat_at(z): return "blue" if BAND[0] < z < BAND[1] or THIN[0] < z < THIN[1] else "white"
def face4(M, m, s, xa, xb, za, zb, off=0.0):
    a, b, c, d = (A(x, s * (width(z) + off), z) for x, z in ((xa, za), (xa, zb), (xb, zb), (xb, za)))
    M.quad(m, *((a, b, c, d) if s < 0 else (a, d, c, b)))
R_WIN = 0.14
def wall(M, s, xa, xb, wins=(), z0=GREY_Z, z1=ROOF_Z):
    """One stretch of side wall with its window holes and glass; the stripes are part of the wall itself."""
    top = WIN_Z[1] + 0.06; wins = [w for w in wins if xa < (w[0] + w[1]) / 2 < xb]
    for a, b in zip(r := rows(z0, z1, (*STRIPES, top)), r[1:]):
        if wins and a >= BAND[1] - 1e-6 and b <= top + 1e-6: continue
        face4(M, mat_at((a + b) / 2), s, xa, xb, a, b)
    if not wins: return
    hs = [rrect(a, b, WIN_Z[0], WIN_Z[1], R_WIN, seg=3) for a, b in wins]
    q = rows(BAND[1], top); M.holes("white", [(xb, z) for z in q] + [(xa, z) for z in q[::-1]], hs, lambda u, v: A(u, s * width(v), v))
    for h in hs:
        M.ring_wall("reveal", [A(u, s * width(v), v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (HALF_W - 0.015), v) for u, v in h])
def roof(M, x0, x1):
    P = [p for p in UP if p[1] > ROOF_Z + 0.004]; P = [(width(ROOF_Z), ROOF_Z)] + P
    for s in (-1, 1):
        for (ya, za), (yb, zb) in zip(P, P[1:]):
            a, b, c, d = A(x0, s * ya, za), A(x0, s * yb, zb), A(x1, s * yb, zb), A(x1, s * ya, za); M.quad("white", *((a, b, c, d) if s < 0 else (a, d, c, b)))
WELL_FOOT = tuple(.5 * (np.array(LOW[2]) + np.array(LOW[3]))); WELL = 1.78            # half length of the opening over a bogie
def skirt(M, x0, x1, bcs):
    """Grey skirt level with the body, all along the car. Over a bogie only its thin side stands, with open space behind it."""
    P = LOW[:-1]; cuts = [x0] + [v for b in sorted(bcs) for v in (b - WELL, b + WELL)] + [x1]
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        well = k % 2 == 1; P = LOW[:3] + [WELL_FOOT] if well else LOW[:4]
        for s in (-1, 1):
            for (ya, za), (yb, zb) in zip(P, P[1:]):
                q = [A(a, s * ya, za), A(b, s * ya, za), A(b, s * yb, zb), A(a, s * yb, zb)]; M.quad("cover", *(q if s < 0 else q[::-1]))
            if well: q = [(y - .035, z) for y, z in P]; [M.quad("under", A(a, s * p[0], p[1]), A(b, s * p[0], p[1]), A(b, s * r[0], r[1]), A(a, s * r[0], r[1])) for p, r in zip(q, q[1:])]
            if well: M.quad("under", A(a, s * P[-1][0], P[-1][1]), A(b, s * P[-1][0], P[-1][1]), A(b, s * (P[-1][0] - .035), P[-1][1]), A(a, s * (P[-1][0] - .035), P[-1][1]))
        yb, zb = P[-1]
        if well: M.quad("under", A(a, -P[0][0] + .035, GREY_Z - .005), A(b, -P[0][0] + .035, GREY_Z - .005), A(b, P[0][0] - .035, GREY_Z - .005), A(a, P[0][0] - .035, GREY_Z - .005))
        else:
            M.quad("under", A(a, -yb, zb), A(b, -yb, zb), A(b, yb, zb), A(a, yb, zb))
            for xe in (a, b) if len(cuts) > 2 else ():
                M.holes("under", [(-y, z) for y, z in P] + [(y, z) for y, z in P[::-1]], [], lambda u, v, xe=xe: A(xe, u, v))

def door_slide(xa, xb, windows, x_lo, x_hi, others=()):
    """Way the leaf slides (+1 or -1 along the car): the side where its pocket clears the windows, the other doors
    and the car end; if both are clear, towards the middle of the car."""
    w = xb - xa
    def clash(a, b):
        c = sum(max(0.0, min(b, wb) - max(a, wa)) for wa, wb in list(windows) + list(others))
        return c + max(0.0, x_lo - a) * 10 + max(0.0, b - x_hi) * 10
    lo, hi = clash(xa - w, xa), clash(xb, xb + w)
    if abs(lo - hi) < 1e-9: return 1 if (xa + xb) / 2 < (x_lo + x_hi) / 2 else -1
    return -1 if lo < hi else 1


def door(M, s, xc, w, slide):
    """Plug door: the leaf fills the opening level with the side. It steps in PLUG and slides into the side wall."""
    x0, x1 = xc - w / 2, xc + w / 2; z0, z1 = DOOR_Z; R = rows(z0, z1, (*STRIPES,))
    for a, b in zip(r := rows(GREY_Z, z0), r[1:]): face4(M, "white", s, x0, x1, a, b)
    for a, b in zip(r := rows(z1, ROOF_Z), r[1:]): face4(M, "white", s, x0, x1, a, b)
    for xe in (x0, x1):
        for a, b in zip(R, R[1:]): M.quad("reveal", A(xe, s * width(a), a), A(xe, s * width(b), b), A(xe, s * (width(b) - WALL_T), b), A(xe, s * (width(a) - WALL_T), a))
    yt, yb = width(z1), width(z0)
    M.quad("reveal", A(x0, s * yt, z1), A(x1, s * yt, z1), A(x1, s * (yt - WALL_T), z1), A(x0, s * (yt - WALL_T), z1))
    M.quad("floor", A(x0, s * yb, z0), A(x1, s * yb, z0), A(x1, s * (yb - WALL_T), z0), A(x0, s * (yb - WALL_T), z0))
    M.quad("floor", A(x0, s * (yb - WALL_T), z0), A(x1, s * (yb - WALL_T), z0), A(x1, s * (yb - WALL_T), FLOOR), A(x0, s * (yb - WALL_T), FLOOR))
    with K.leaf(M, s, x0, x1, slide, group=("door", s, round(xc, 3)), y=HALF_W, plug=PLUG, zc=(z0 + z1) / 2):
        for a, b in zip(R, R[1:]): face4(M, mat_at((a + b) / 2), s, x0, x1, a, b)
def vestibule(M, doors, x_lo, x_hi, rooms):
    """Plain vestibule behind each pair of doors (floor, flat ceiling, end panels) so the open doorway shows an
    inside. rooms: x ranges already fitted out by interior(); the vestibule stops at them."""
    yi = width(DOOR_Z[1]) - WALL_T
    yf = width(DOOR_Z[0]) - WALL_T
    for xc, w in doors:
        a, b = max(x_lo, xc - w / 2 - 0.25), min(x_hi, xc + w / 2 + 0.25)
        ends = [a, b]
        for ra, rb in rooms:
            assert rb <= xc - w / 2 or ra >= xc + w / 2, ("door inside the saloon", xc)
            if ra < b and rb > a:
                if ra >= xc: b = min(b, ra); ends[1] = None
                else: a = max(a, rb); ends[0] = None
        M.quad("floor", A(a, -yf, FLOOR), A(b, -yf, FLOOR), A(b, yf, FLOOR), A(a, yf, FLOOR))
        M.quad("ceiling", A(a, -yi, DOOR_Z[1]), A(a, yi, DOOR_Z[1]), A(b, yi, DOOR_Z[1]), A(b, -yi, DOOR_Z[1]))
        for xe in ends:
            if xe is None: continue
            M.quad("lining", A(xe, -LIN, FLOOR), A(xe, LIN, FLOOR), A(xe, LIN, DOOR_Z[1]), A(xe, -LIN, DOOR_Z[1]))

# ---------------- running gear
WB = 1.25          # half wheelbase (2,500 mm)
WR = 0.43          # wheel radius (860 mm wheels)
def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.55, 0.62), (bc - 0.70, 0.62), (bc - 0.50, 0.50), (bc + 0.50, 0.50), (bc + 0.70, 0.62),
                               (bc + 1.55, 0.62), (bc + 1.55, 0.82), (bc - 1.55, 0.82)], s * 0.98, s * 1.12)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, WR + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR, s * 0.68), rim(WR, s * 0.805))   # 1,435 mm gauge: back to back 1,360 mm, 125 mm wide
            M.fan("wheel", rim(WR, s * 0.805))
            M.fan("wheel", rim(WR + 0.03, s * 0.68))
            M.box("dark", wx - 0.18, wx + 0.18, s * 0.92, s * 1.18, 0.32, 0.56)
        M.box("rubber", bc - 0.30, bc + 0.30, s * 0.85, s * 1.25, 0.82, 0.95, faces="top")
    M.box("bogie", bc - 0.30, bc + 0.30, -0.98, 0.98, 0.52, 0.72)
    for wx in (bc - WB, bc + WB):
        M.prism("wheel", "y", wx, WR, 0.09, -0.98, 0.98, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.45, bc + side * 0.95, -0.50, 0.50, 0.30, 0.60)

# ---------------- interior
CEIL = [(LIN, 2.72), (1.42, 3.06), (0.95, 3.24), (0.0, 3.30)]
def interior(M, x0, x1, windows, rows, green=False, pitch=1.04):
    M.quad("carpet" if green else "floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    C = [(-y, z) for y, z in CEIL] + [(y, z) for y, z in reversed(CEIL[:-1])]
    for (ya, za), (yb, zb) in zip(C, C[1:]):
        M.quad("ceiling", A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.2, s * 0.55, 3.27), A(x1 - 0.2, s * 0.55, 3.27), A(x1 - 0.2, s * 0.85, 3.235), A(x0 + 0.2, s * 0.85, 3.235))
        holes = [rrect(a, b, WIN_Z[0], WIN_Z[1], R_WIN, seg=3) for a, b in windows if a > x0 and b < x1]
        M.holes("lining", [(x0, FLOOR), (x1, FLOOR), (x1, 2.72), (x0, 2.72)], holes, lambda u, v, s=s: A(u, s * LIN, v))
    for xe in (x0, x1):
        R = [(-LIN, FLOOR), (LIN, FLOOR), (LIN, 2.72), (1.42, 3.06), (0.95, 3.24), (0.0, 3.30), (-0.95, 3.24), (-1.42, 3.06), (-LIN, 2.72)]
        M.holes("lining", R, [], lambda u, v, xe=xe: A(xe, u, v))
    blocks = [(-1.45, -0.35), (0.35, 1.45)] if green else [(-1.52, -0.08), (0.48, 1.52)]
    for k in range(rows):
        xr = x0 + 0.25 + k * pitch
        if xr + pitch > x1 + 0.05: break
        for y0, y1 in blocks:
            mat = "seatg" if green else "seat"
            M.box(mat, xr, xr + 0.62, y0, y1, FLOOR, FLOOR + 0.45, faces="top")
            M.box(mat, xr + 0.55, xr + 0.72, y0, y1, FLOOR + 0.45, FLOOR + 1.12, faces="top")


def passenger_doors(M, doors, windows, x_lo, x_hi, rooms):
    """doors: (centre, width) of each pair of doors (one on each side, at the same place)."""
    spans = [(xc - w / 2, xc + w / 2) for xc, w in doors]
    for xc, w in doors:
        sp = (xc - w / 2, xc + w / 2); slide = door_slide(*sp, windows, x_lo, x_hi, [q for q in spans if q != sp])
        for s in (-1, 1): door(M, s, xc, w, slide)
    vestibule(M, doors, x_lo, x_hi, rooms)
HOOD = 0.21
def end_wall(M, xe, sg):
    """Car end, closed, with the pale hood that carries the outline of the body across to the next car."""
    H = UP[:-1]; R = [(-y, z) for y, z in H] + [(0, UP[-1][1])] + [(y, z) for y, z in H[::-1]]; M.holes("white", R, [], lambda u, v: A(xe, u, v))
    q = [(y * .985, 2.2 + (z - 2.2) * .985) for y, z in R]; xh = xe + sg * HOOD
    M.ring_wall("hood", [A(xe, u, v) for u, v in q], [A(xh, u, v) for u, v in q]); inn = [(y * .93, 2.2 + (z - 2.2) * .93) for y, z in R]
    M.ring_wall("hood", [A(xh, u, v) for u, v in q], [A(xh, u, v) for u, v in inn]); M.holes("rubber", inn, [], lambda u, v: A(xh - sg * .02, u, v)); M.ring_wall("rubber", [A(xh, u, v) for u, v in inn], [A(xh - sg * .02, u, v) for u, v in inn])
def body(M, x0, x1, doors, wins, part=None):
    if part:                                     # a window cut by the start of this body
        h = Polygon(rrect(*part, WIN_Z[0], WIN_Z[1], R_WIN, seg=3)); xe = part[1] + .06; top = WIN_Z[1] + .06; g = sbox(x0, BAND[1], xe, top).difference(h)
        for s in (-1, 1):
            for q in shapely.get_parts(shapely.constrained_delaunay_triangles(g)): c = list(q.exterior.coords)[:3]; c = c if (Polygon(c).exterior.is_ccw) == (s < 0) else c[::-1]; M.tri('white', *(A(u, s * width(v), v) for u, v in c))
            for a, b in zip(r := rows(GREY_Z, ROOF_Z, (*STRIPES, top)), r[1:]):
                if not (a >= BAND[1] - 1e-6 and b <= top + 1e-6): face4(M, mat_at((a + b) / 2), s, x0, xe, a, b)
        roof(M, x0, xe); x0 = xe
    cuts = [x0] + [v for d, w in sorted(doors) for v in (d - w / 2, d + w / 2)] + [x1]
    for a, b in zip(cuts[::2], cuts[1::2]):
        for s in (-1, 1): [wall(M, s, p, q, wins) for p, q in stretch(a, b, wins)]
    roof(M, x0, x1)
def stretch(a, b, wins):
    """A panel between doors in pieces: one round each window, plain ones between and beside them."""
    out = []; x = a
    for p, q in sorted(w for w in wins if a < w[0] and w[1] < b):
        h = CELL if q - p < .58 and q - p > .4 else (q - p) / 2 + .09; c = (p + q) / 2; u, v = max(a, c - h), min(b, c + h)
        if u - x > 0.03: out.append((x, u))
        else: u = x
        out.append((u, v)); x = v
    if b - x > 1e-6: out.append((x, b))
    return out
CELL = 0.44

# ---------------- roof parts
def ztop(y): return float(np.interp(abs(y), [p[0] for p in UP[::-1]], [p[1] for p in UP[::-1]]))
def hump(M, x0, x1, tall=False, s=1):
    """Cover over the cable joint near a car end; s: 1 when its long slope looks towards the middle of the car at lower x."""
    X = lambda u: x0 + (x1 - x0) * (u if s > 0 else 1 - u); w = .36
    sec = [(0, .0, w), (.30, .15, w * .92), (.62, .24, w * .86), (.94, .24, w * .86), (1, .17, w * .9)] if not tall else [(0, .02, w * .7), (.5, .22, w * .75), (.96, .40, w * .7), (1, .33, w * .7)]
    R = [[A(X(u), y, z) for y, z in ((-b, 3.56), (-b, 3.60 + h * .72), (-b * .62, 3.60 + h), (b * .62, 3.60 + h), (b, 3.60 + h * .72), (b, 3.56))] for u, h, b in sec]
    for p, q in zip(R, R[1:]): M.ring_wall("white", p, q, closed=False)
    M.fan("white", R[-1]); M.fan("white", R[0])
    if tall:
        for k in range(5): M.prism("insul", "x", 0, 3.79, .085 if k % 2 == 0 else .055, X(1) + s * .10 * k, X(1) + s * .10 * (k + 1), n=10)
        M.box("white", *sorted((X(1) + s * .02, X(1) + s * .46)), -.05, .05, 3.55, 3.745)
def cable(M, x0, x1):
    M.prism("panto", "x", 0.0, 3.626, .030, x0, x1, n=6, caps=False)
    for x in np.arange(x0 + .9, x1 - .2, 2.0): M.box("insul", x - .05, x + .05, -.06, .06, 3.58, 3.668, faces="top")
def shield(M, px):
    """The two tall plates beside the pantograph, smooth trapezoids standing on the roof edge."""
    e = [(-2.95, 0), (-2.35, .28), (-1.75, .66), (-1.38, .88), (-1.05, .985), (-.6, 1.02), (.6, 1.02), (1.05, .985), (1.38, .88), (1.75, .66), (2.35, .28), (2.95, 0)]
    for s in (-1, 1):
        y0, y1 = 1.33, 1.25; f = lambda x, h, t: A(px + x, s * (y0 + (y1 - y0) * h - t), ztop(1.33) - .03 + h * 1.02 if h > 0 else ztop(1.33) - .05)
        P = [f(x, h, 0) for x, h in e]; Q = [f(x, h, .06) for x, h in e]; a = [(x, h) for x, h in e]
        M.holes("white", a, [], lambda u, v: f(u, v, 0)); M.holes("white", a, [], lambda u, v: f(u, v, .06)); M.ring_wall("white", P, Q)
def pantograph(M, px, sg):
    """Single arm pantograph on its ramped pedestal; sg: 1 when the long ramp looks towards lower x."""
    X = lambda u: px + sg * u; sec = [(-4.9, .0, .50), (-3.3, .33, .62), (-2.55, .58, .66), (-1.0, .60, .66), (-.55, .30, .66), (1.1, .30, .66), (2.2, .24, .62), (3.6, .0, .50)]
    R = [[A(X(u), y, z) for y, z in ((-b - .09, 3.56), (-b, 3.60 + h), (b, 3.60 + h), (b + .09, 3.56))] for u, h, b in sec]
    for p, q in zip(R, R[1:]): M.ring_wall("white", p, q, closed=False)
    M.fan("white", R[0]); M.fan("white", R[-1])
    for x in (-.25, .85):
        for s in (-1, 1): M.prism("insul", "z", X(x), s * .42, .07, 3.88, 4.10, n=8)
    M.box("panto", *sorted((X(-.40), X(1.0))), -.50, .50, 4.10, 4.17); M.prism("panto", "y", X(.75), 4.24, .09, -.34, .34, n=8)
    knee, head = (X(-1.10), 0, 4.52), (X(.10), 0, 4.96); M.bar("panto", (X(.75), 0, 4.24), knee, .13, .11); M.bar("panto", knee, head, .07, .07); M.prism("panto", "y", knee[0], knee[2], .06, -.12, .12, n=8)
    M.box("dark", X(.10) - .16, X(.10) + .16, -.58, .58, 4.95, 5.0); [M.bar("dark", (X(.10), s * .58, 4.98), (X(.10), s * .86, 4.86), .05, .04) for s in (-1, 1)]
def fin(M, x, sg):
    e = [(-.30, 3.55), (.22, 3.55), (.34, 3.98), (.12, 4.02)]; M.extrude_xz("white", [(x + sg * u, z) for u, z in e], -.045, .045)

# ---------------- cars
CAB_LEN = 27.35; MID_LEN = 25.0; BODY_GAP = 0.25; PITCH = 1.04; CREW_X, PASS_X = 8.00, 9.08
def dest(M, xc, w, zc=3.02, h=.19):
    """Side display, both sides: a blank dark panel of its own, just proud of the wall."""
    for s in (-1, 1): face4(M, "dest", s, xc - w / 2, xc + w / 2, zc - h / 2, zc + h / 2, off=.017)
def tline(pts, t0=11, t1=29):
    """(x, z) points on the side of the nose as (x, t)"""
    return [(x, N.t_of(x, z, t0, t1)) for x, z in pts]
def fine(P, step=.12):
    """More points along the edges, so that a straight line on the side stays straight on the curved nose."""
    o = []
    for a, b in zip(P, P[1:] + P[:1]):
        n = max(1, int(np.ceil(abs(b[0] - a[0]) / step))); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return o
def rounded(P, r):
    """polygon in (x, t) with its corners rounded by about r metres"""
    q = affinity.scale(Polygon(P), 1, .12, origin=(0, 0)).buffer(-r).buffer(r * 2, quad_segs=6).buffer(-r); return affinity.scale(q, 1, 1 / .12, origin=(0, 0))
def grow(P, d): return affinity.scale(affinity.scale(P, 1, .12, origin=(0, 0)).buffer(d, quad_segs=6), 1, 1 / .12, origin=(0, 0))
def curve(P, n=6, mirror=False):
    """Smooth closed outline through points in (x, t); mirror: the points are the half beside the middle line."""
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); P = np.r_[P, (P[::-1] * (1, -1))[1:-1]] if mirror else P; Q = np.r_[P, P[:1]]; d = np.sqrt(np.hypot(*(np.diff(Q, axis=0) * (1, .12)).T)); u = np.r_[0, np.cumsum(d)]; f = CubicSpline(u, Q, bc_type="periodic")
    return Polygon(f(np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b in zip(u, u[1:])]))).buffer(0)
HALF = sbox(0, 0, 11, 40)
FRAME = [(3.62, 0), (3.67, 2.7), (3.90, 5.0), (4.32, 6.25), (4.93, 7.38), (5.50, 7.75), (5.98, 7.62), (6.26, 7.05), (6.30, 6.2), (6.14, 5.25), (5.85, 4.5), (5.55, 4.10), (5.30, 3.92), (5.13, 3.75), (5.05, 2.7), (5.01, 1.4), (5.00, 0)]
GLASS_MAIN = [(3.72, -4.45), (3.72, 0), (3.78, 2.6), (3.97, 4.40), (5.08, 3.45), (4.98, 2.0), (4.95, 0), (4.95, -3.5)]
GLASS_SIDE = [(4.20, 5.40), (4.62, 4.98), (5.05, 4.62), (5.42, 4.50), (5.75, 4.78), (6.02, 5.35), (6.17, 6.1), (6.13, 6.85), (5.92, 7.27), (5.52, 7.40), (5.05, 7.12), (4.66, 6.55), (4.36, 5.98)]
LAMP = [(1.60, 21.10), (1.50, 20.45), (1.34, 20.03), (1.12, 19.98), (.89, 20.24), (.72, 20.68), (.72, 20.95), (.86, 21.45), (1.07, 21.90), (1.30, 21.86), (1.47, 21.55)]
SWORD = [(3.15, 1.94), (5.45, 2.135), (6.90, 2.245), (8.60, 2.07), (7.05, 2.04), (5.90, 2.00), (4.50, 1.962)]
CREW = (CREW_X - .11, CREW_X + .11, 2.25, 2.87); PAXW = (PASS_X - .125, PASS_X + .125, 2.44, 3.06)
def nose_shapes():
    main = rounded(GLASS_MAIN, .035).intersection(HALF); side = curve(GLASS_SIDE); frame = curve(FRAME, mirror=True).intersection(HALF)
    lamp = curve(LAMP, 4); bz = 10.70 + .01
    band = Polygon(tline(fine([(7.25, 1.975), (8.2, 1.962), (9.05, BAND[1]), (bz, BAND[1]), (bz, BAND[0]), (9.05, BAND[0]), (8.1, 1.862)])))
    thin = Polygon(tline(fine([(8.55, THIN[1]), (bz, THIN[1]), (bz, THIN[0]), (8.95, THIN[0])])))
    sword = Polygon(tline(fine(SWORD)))
    wins = []
    for a, b, z0, z1 in (CREW, PAXW): wins.append(Polygon(tline(fine(rrect(a, b, z0, z1, .09, seg=3), .06), 8, 24)))
    return dict(main=main, side=side, frame=frame, lamp=lamp, band=band, thin=thin, sword=sword, wins=wins)
SH = nose_shapes()
def disc(x, t, r=.058): return affinity.scale(Point(x, 0).buffer(r, quad_segs=3), 1, 1 / .115, origin=(x, 0)).buffer(0) if False else Polygon([(x + r * np.cos(a), t + r / .115 * np.sin(a)) for a in np.radians(np.arange(0, 360, 30))])
def build_cab(lamps, rows_):
    """lamps "head" or "tail". rows_: seat rows (one window each). Nose at x = 0."""
    M = Mesh(); lit = "head" if lamps == "head" else "headoff"; well = (6.10 - WELL, 6.10 + WELL)
    k0 = rrect(10.35, 10.85, WIN_Z[0], WIN_Z[1], R_WIN, seg=3); W0 = Polygon(tline(fine(k0, .06), 8, 24)).intersection(sbox(0, 0, NOSE_LEN, 40)); last = N.nt; J = S.GI + 3      # last point on the side of the hull
    for s in (-1, 1):
        L = [("under", sbox(4.0, J, 11, last)), ("cover", sbox(0, S.GI, 11, J).union(sbox(0, J, 4.0, last))), ("white", sbox(0, 0, 11, S.GI)), ("blue", SH["band"]), ("blue", SH["thin"]), ("blue", SH["sword"]), *[("screen", w) for w in SH["wins"]], ("frame", SH["frame"]), ("cabgl", SH["main"]), ("cabgl", SH["side"]), ("lens", SH["lamp"]),
             (lit, disc(1.335, 21.22)), (lit, disc(1.15, 20.77))]
        if lamps == "tail": L += [("tail", disc(.93, 20.72, .07))]
        L += [(None, sbox(well[0], J - .5, well[1], last + 1)), (None, W0)]; D = Polygon(tline(FRONT_DOOR, 8, 29))
        N.paint(M, L + [(None, D)], s); front_door(M, s, L, D)
        q = [(max(u, 0), v) for u, v in k0]; M.ring_wall("reveal", [A(u, s * float(N.at(min(u, NOSE_LEN - 1e-6), N.t_of(min(u, NOSE_LEN - 1e-6), v, 8, 24))[1]), v) for u, v in q], [A(u, s * LIN, v) for u, v in q]); M.fan("glass", [A(u, s * (HALF_W - .015), v) for u, v in q])
        # inside of the hull over the bogie: a thin side with open space behind it
        for x0, x1 in zip(v := [well[0]] + [x for x in N.xs if well[0] < x < well[1]] + [well[1]], v[1:]):
            for ja, jb in ((S.GI, S.GI + 1), (S.GI + 1, S.GI + 2), (S.GI + 2, J - .5)):
                p = [N.at(x, t) for x, t in ((x0, ja), (x1, ja), (x1, jb), (x0, jb))]; M.quad("under", *[A(x, s * (y - .035), z) for x, y, z in p])
    for x in well:
        p = [N.at(x, t) for t in range(S.GI, J + 1)]; M.holes("under", [(-y, z) for _, y, z in p] + [(y, z) for _, y, z in p[::-1]], [], lambda u, v, x=x: A(x, u, v))
    ya, yb = (N.at(x, S.GI)[1] - .03 for x in well); z = GREY_Z - .005; M.quad("under", A(well[0], -ya, z), A(well[1], -yb, z), A(well[1], yb, z), A(well[0], ya, z))
    N.tip(M); cab_inside(M); wiper(M); front_vestibule(M)
    # body behind the nose
    x0 = NOSE_LEN; x1 = CAB_LEN - BODY_GAP; win = [(10.60 + k * 1.023 - .25, 10.60 + k * 1.023 + .25) for k in range(rows_)]; first = 10.60
    rear = first + (rows_ - 1) * 1.023 + 1.15
    body(M, x0, x1, [(rear, .76)], [(first + k * 1.023 - .25, first + k * 1.023 + .25) for k in range(1, rows_)], part=(10.35, 10.85))
    passenger_doors(M, [(rear, .76)], win, x0, x1, [(10.0, rear - .55)]); end_wall(M, x1, 1); interior(M, 10.0, rear - .55, win, rows_, pitch=1.023)
    bogie(M, 6.10, False); bogie(M, 23.60, False); skirt(M, NOSE_LEN, x1, [23.60]); fin(M, 25.9 if rows_ == 13 else 25.35, 1)
    dest(M, first + (rows_ - 1) * 1.023 - .05, .46); dest(M, 10.56, .20); return M, rear
FRONT_DOOR = fine(rrect(PASS_X - .38, PASS_X + .38, 1.19, 3.16, .10, seg=4), .06)          # the passenger door behind the driver's cab, with its rounded corners
def side_y(x, z): return float(N.at(x, N.t_of(x, z, 8, 29))[1])
def door_bends(tol=.0004):
    """as few heights as follow the bend of the side at both upright edges of the door to within tol"""
    Zs = np.linspace(1.29, 3.06, 178); Y = np.array([[side_y(x, z) for z in Zs] for x in (PASS_X - .38, PASS_X + .38)]); keep = [0]
    while keep[-1] < len(Zs) - 1:
        a = keep[-1]; b = a + 1
        while b + 1 < len(Zs) and all(np.abs(np.interp(Zs[a:b + 2], (Zs[a], Zs[b + 1]), (y[a], y[b + 1])) - y[a:b + 2]).max() < tol for y in Y): b += 1
        keep.append(b)
    return [round(float(Zs[q]), 4) for q in keep[1:-1]]
DOOR_BENDS = door_bends()
def front_door(M, s, L, D):
    """Plug door in the part of the side that still narrows towards the nose: the leaf carries the same curve and stripes as the wall round it. It steps in PLUG, then slides back into the wall, away from the driver's door."""
    x0, x1 = PASS_X - .38, PASS_X + .38; e = []
    for (u, a), (w, b) in zip(FRONT_DOOR, FRONT_DOOR[1:] + FRONT_DOOR[:1]): e += [(u, a)] + ([(u, z) for z in (DOOR_BENDS if b > a else DOOR_BENDS[::-1])] if u == w and abs(b - a) > 1 else [])          # the upright edges follow the bend of the side
    e += e[:1]
    for (xa, za), (xb, zb) in zip(e, e[1:]):
        ya, yb = side_y(xa, za), side_y(xb, zb); M.quad("floor" if max(za, zb) < 1.25 else "reveal", A(xa, s * ya, za), A(xb, s * yb, zb), A(xb, s * (yb - WALL_T), zb), A(xa, s * (ya - WALL_T), za))
    v = [x0, *[x for x in N.xs if x0 < x < x1], x1]
    for a, b in zip(v, v[1:]):
        ya, yb = side_y(a, 1.19) - WALL_T, side_y(b, 1.19) - WALL_T; M.quad("floor", A(a, s * ya, 1.19), A(b, s * yb, 1.19), A(b, s * yb, FLOOR), A(a, s * ya, FLOOR))
    inner_side(M, s, sbox(x0 - .25, FLOOR, 10.0, DOOR_Z[1]).difference(Polygon(FRONT_DOOR)), WALL_T)
    with K.leaf(M, s, x0, x1, 1, group=("door", s, PASS_X), y=HALF_W, travel=.77, plug=PLUG, zc=2.175): N.paint(M, L, s, within=D); inner_side(M, s, Polygon(FRONT_DOOR), .025)
def inner_side(M, s, shape, d):
    """Plain lining d behind the side, for a shape in (x, z)"""
    X = [x for x in N.xs if shape.bounds[0] < x < shape.bounds[2]]; X = [shape.bounds[0], *X, shape.bounds[2]]; Z = [shape.bounds[1], *DOOR_BENDS, shape.bounds[3]]
    for a, b in zip(X, X[1:]):
        for c, e in zip(Z, Z[1:]):
            g = shape.intersection(sbox(a, c, b, e))
            for q in shapely.get_parts(g):
                if q.geom_type != "Polygon" or q.area < 1e-6: continue
                for t in shapely.constrained_delaunay_triangles(q).geoms: M.tri("lining", *(A(x, s * (side_y(x, z) - d), z) for x, z in list(t.exterior.coords)[:3]))
def front_vestibule(M):
    """Floor, ceiling and a wall towards the cab behind the front doors; the wall of the saloon closes the other end."""
    a, b, top = PASS_X - .38 - .25, 10.0, DOOR_Z[1]; v = [a, *[x for x in N.xs if a < x < b], b]; yf = lambda x: side_y(x, 1.25) - WALL_T; yc = lambda x: side_y(x, top) - WALL_T
    for p, q in zip(v, v[1:]):
        M.quad("floor", A(p, -yf(p), FLOOR), A(q, -yf(q), FLOOR), A(q, yf(q), FLOOR), A(p, yf(p), FLOOR)); M.quad("ceiling", A(p, -yc(p), top), A(p, yc(p), top), A(q, yc(q), top), A(q, -yc(q), top))
    h = [(side_y(a, z) - .03, z) for z in (FLOOR, 1.7, 2.1, 2.5, 2.8, top)]; M.holes("lining", [(-y, z) for y, z in h[::-1]] + h, [], lambda u, w: A(a, u, w))
def cab_inside(M):
    """Driver's cab behind the glass: dark lining, floor, desk with its screens, seat and rear wall."""
    X = [x for x in N.xs if 3.3 < x < 6.6]; hole = grow(SH["main"].union(SH["side"]), .02)
    class In(S.Nose):
        def __init__(s): s.G = N.G.copy(); s.xs = N.xs; s.nt = N.nt; s.ts = N.ts; d = np.gradient(s.G, axis=1); n = np.stack([-d[..., 1], d[..., 0]], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; s.G += n * -.03 * np.sign((n * (s.G - np.array([0, 2.0]))).sum(-1, keepdims=True)); s.G[:, 0, 0] = 0
    I = In(); reg = sbox(X[0], 0, X[-1], 10).difference(hole)
    for s in (-1, 1): I.lay(M, "cablin", reg, s)
    y0, y1 = 1.0, 1.05; M.quad("cablin", A(X[0], -y0, 2.0), A(X[-1], -y1, 2.0), A(X[-1], y1, 2.0), A(X[0], y0, 2.0))
    p = [I.at(X[-1] - 1e-6, t) for t in range(0, 11)]; M.holes("cablin", [(-y, z) for _, y, z in p[1:]][::-1] + [(0, p[0][2])] + [(y, z) for _, y, z in p[1:]] + [(y1, 2.0), (-y1, 2.0)], [], lambda u, v: A(X[-1], u, v))
    M.box("dark", 4.15, 4.62, -.62, .62, 2.0, 2.38, faces="top"); M.quad("desk", A(4.10, -.60, 2.36), A(4.66, -.60, 2.44), A(4.66, .60, 2.44), A(4.10, .60, 2.36))
    M.box("seat", 5.05, 5.45, .02, .48, 2.0, 2.22, faces="top"); M.box("seat", 5.40, 5.52, .02, .48, 2.2, 2.72, faces="top")
def on(x, t, s, d):
    """a point d metres outside the nose"""
    p, a, b = N.at(x, t), N.at(x + .05, t), N.at(x, t + .2); c = N.at(x, max(0, t - .2)); n = np.cross(a - p, b - c); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; q = p + n * d; return (q[0], s * q[1], q[2])
def wiper(M):
    """One arm from the foot of the glass near the middle, its blade upright on the left half (as seen from the front)."""
    M.prism("dark", "z", 3.69, 0.0, .055, 2.40, 2.50, n=8); a = on(3.75, .1, 1, .05); c = on(4.45, 3.45, 1, .045); M.bar("dark", a, c, .022, .022); a2 = on(3.80, .55, 1, .04); c2 = on(4.30, 3.75, 1, .04); M.bar("dark", a2, c2, .016, .016)
    M.bar("dark", on(4.08, 4.1, 1, .025), on(4.88, 3.15, 1, .025), .022, .03)
HUMPS = {3: "R", 4: "LR", 5: "L", 6: "LR", 7: "LR", 8: "Lr", 9: "lR", 10: "LR", 11: "LR", 12: "R", 13: "LR", 14: "L"}
def layout(car):
    L = LAYOUT[str(car)]; return [(d, 1.00 if any(abs(d - w) < .05 for w in WIDE.get(car, ())) else .76) for d in L["doors"]], [(a, b) for a, b, h in L["wins"]]
WIDE = {7: (21.775,), 11: (21.753,)}
def build_mid(car, green=False, pantos=()):
    """Intermediate car: doors and windows at the places of n700_layout16.json, in metres from the end nearer car 1."""
    M = Mesh(); x0, x1 = BODY_GAP, MID_LEN - BODY_GAP; dl, win = layout(car); L = LAYOUT[str(car)]["wins"]
    main = [(a, b) for a, b, h in L if h >= 25 and (b - a) > (.58 if green else .45)]; body(M, x0, x1, dl, win)
    passenger_doors(M, dl, win, x0, x1, [(main[0][0] - .30, main[-1][1] + .30)]); end_wall(M, x0, -1); end_wall(M, x1, 1)
    interior(M, main[0][0] - .30, main[-1][1] + .30, win, len(main), green=green, pitch=1.16 if green else PITCH); bcs = (3.75, MID_LEN - 3.75)
    for bc in bcs: bogie(M, bc, True)
    skirt(M, x0, x1, bcs); a, b = 2.6, 22.0
    for q in HUMPS.get(car, ""):
        if q == "L": hump(M, .66, 2.66, s=-1)
        elif q == "R": hump(M, 22.0, 24.0, s=1)
        elif q == "r": hump(M, 21.4, 24.0, True, 1); b = 21.5
        elif q == "l": hump(M, 1.0, 3.6, True, -1); a = 3.5
    for px, sg in pantos: shield(M, px); pantograph(M, px, sg); a, b = (a, px - 4.6) if sg > 0 else (px + 4.6, b)
    if car in HUMPS and car not in (3, 14): cable(M, a, b)
    dest(M, (main[0][0] + main[0][1]) / 2 + (.0), .20); dest(M, (main[-1][0] + main[-1][1]) / 2, .46); return M
LAYOUT = json.load(open(os.path.join(HERE, "n700_layout16.json")))
# J set: car 1 (Hakata end) leads with headlamps on, car 16 (Tokyo end) at the rear, turned round, tail lamps on
FORMATION = [("car01_743", lambda: build_cab("head", 13)[0], False, CAB_LEN)] + [(f, (lambda n=int(f[3:5]): build_mid(n, green=n in (8, 9, 10), pantos={5: ((18.3, 1),), 12: ((6.7, -1),)}.get(n, ()))), False, MID_LEN) for f in
    "car02_747 car03_746_500 car04_745 car05_745_300 car06_746 car07_747_400 car08_735 car09_736 car10_737 car11_746_700 car12_745_600 car13_745_500 car14_746_200 car15_747_500".split()] + [("car16_744", lambda: build_cab("tail", 15)[0], True, CAB_LEN)]
def plan(name):
    """What the pictures need to know of a car: the pieces of its side walls between the doors, as (start, end, window or None), and its doors."""
    n = int(name[3:5])
    if n in (1, 16):
        k = 13 if n == 1 else 15; rear = 10.60 + (k - 1) * 1.023 + 1.15; dl = [(rear, .76)]; win = [(10.60 + i * 1.023 - .25, 10.60 + i * 1.023 + .25) for i in range(1, k)]; x0, x1 = 10.91, CAB_LEN - BODY_GAP
    else: dl, win = layout(n); x0, x1 = BODY_GAP, MID_LEN - BODY_GAP
    cuts = [x0] + [v for d, w in sorted(dl) for v in (d - w / 2, d + w / 2)] + [x1]; P = [(p, q, next((w for w in win if p < (w[0] + w[1]) / 2 < q), None)) for a, b in zip(cuts[::2], cuts[1::2]) for p, q in stretch(a, b, win)]
    if n in (1, 16): P.insert(0, (NOSE_LEN, 10.91, (10.35, 10.85)))
    return P, dl, win
if __name__ == "__main__":
    OUT = sys.argv[1]; only = sys.argv[2:]; os.makedirs(OUT, exist_ok=True); man = []; tot = 0
    for name, fn, flip, ln in FORMATION:
        man.append(dict(file=name, flip=flip, gap=0.0, length=round(ln, 3)))
        if only and name not in only: continue
        n = write_glb(fn(), f"{OUT}/{name}.glb", name, generator="JP Trains 2 builder (N700S)"); tot += n; print(name, n, "tris")
    print("total", tot); json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)

