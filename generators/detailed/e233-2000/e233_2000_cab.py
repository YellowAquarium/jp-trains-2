"""The E233-2000's cab: a flat black front between two upright white corner posts, an emergency door at the viewer's left, a dark cap that rounds
over into the roof, and a pale beam across the foot that stands a little proud of the silver panel above it."""
import numpy as np
from shapely.geometry import Polygon, box as sbox
import soft_cab
from e233_skirt import under_front
from lowpoly_kit import A, HALF, FLAT, rect, rrect, FLOOR, CEIL_LOOP, XSECT, WIN_R, ZB, LIN
XW = .50                                            # the cab ends here; the stainless body starts
W = 1.248                                           # half width of the flat front
BAND = (1.433, 1.778); LAMP = (1.479, 1.733)        # the green band and the lamp housings inside it
Z0, Z1 = 1.107, 3.386                               # foot of the front (top of the beam); upper corners of the black panel
arch = lambda y: 3.545 - .0600 * y ** 2 - .0270 * y ** 4
N = next(i for i, (y, z) in enumerate(HALF) if y < 1.30)       # where the white posts end on the body section
class Cab(soft_cab.Cab):
    def __init__(s):
        side = [(W, z, FLAT, z) for z in (Z0, 1.20, 1.30, BAND[0], 1.55, 1.66, BAND[1], 2.0, 2.2, 2.4, 2.6, 2.8, 2.95, 3.08, 3.18)] + [(W, 3.265, *HALF[N - 3]), (W, 3.325, *HALF[N - 2]), (W, 3.362, *HALF[N - 1]), (W, Z1, *HALF[N])]
        top = [(y, arch(y), *h) for y, h in zip((1.12, .93, .69, .345, 0.), HALF[N + 1:])]; assert len(top) == len(HALF) - N - 1
        R = side + top; s.nw = len(side) - 1; s.edge = [(a, b) for a, b, _, _ in R]; n = len(top)
        s.xs, s.xt, s.xw, s.k, s.steps = .27, .485, XW, (.93, .66), (0, .08, .18, .30, .44, .60, .79, 1)
        s.back = [(s.xs, y, z) for _, _, y, z in side[:-4]] + [(s.xs + .03 * (i + 1), y, z) for i, (_, _, y, z) in enumerate(side[-4:])] + [(.39 + .095 * min(1, (i + 1) / 3), y, z) for i, (_, _, y, z) in enumerate(top)]
        s._m = soft_cab.Q([ZB, Z0, 1.25, BAND[0], 1.80, 2.16, 2.38, 2.60, 2.91, 3.22, 3.376, 3.55], [.085, .060, .030, .003, .000, .003, .018, .044, .090, .150, .190, .250]); s._c = lambda z: .010; s.yr = W; s.zr = (ZB, 3.55)
        g = [y for y, _, _, _ in top[:-1]]; s.gy = [-9, *(-y for y in g), 0, *g[::-1], 9]; s.gz = [-9] + sorted({b for _, b in s.edge if b < Z1 + 1e-6}) + [9]
        s.outline = Polygon([(-y, z) for y, z in s.edge] + [(y, z) for y, z in s.edge[-2::-1]])
C = Cab(); X, P = C.X, C.P

# --- panel, glass, displays, lamps (+y is the viewer's left)
SCREEN, DOORWIN = rrect(-1.225, .395, 2.125, 3.082, .035, 1), rrect(.505, 1.212, 2.158, 3.033, .035, 1)
NUMBER, DEST = rect(.632, 1.096, 1.957, 2.085), rect(-.486, .486, 3.205, 3.400)
TAIL = [rect(*sorted((s * .615, s * .735)), 3.205, 3.375) for s in (-1, 1)]
HEAD = [rrect(*sorted((s * .804, s * 1.002)), 1.523, 1.682, .035, 2) for s in (-1, 1)]
HOUSE = [Polygon([(s * .675, LAMP[0] + .035), (s * .705, LAMP[0]), (s * 9, LAMP[0]), (s * 9, LAMP[1]), (s * .785, LAMP[1]), (s * .745, LAMP[1] - .035)]) for s in (-1, 1)]
def front(M, lights):
    F = C.outline; disp = [Polygon(NUMBER), Polygon(DEST)]
    C.paint(M, [("black", F), ("lowface", sbox(-9, 0, 9, BAND[0])), ("emerald", sbox(-9, BAND[0], 9, BAND[1]))] + [("black", q) for q in HOUSE] + [("cabgl", SCREEN), ("cabgl", DOORWIN)] + [("led_o", q) for q in disp]
            + [("tail" if lights == "tail" else "tailoff", q) for q in TAIL] + [("head" if lights == "head" else "headoff", q) for q in HEAD], F)
    for q in disp: C.lay(M, "black", q.buffer(.02, join_style="mitre"), .03)
    C.cheeks(M, lambda a, b, roof: "cap" if roof else "lowface" if b <= BAND[0] + 1e-6 else "white"); beam(M)
    w = lambda u, z: P(-u, z, -.022)                                               # wipers (u to the viewer's right)
    for (a, b), (c, d), t in (((-.20, 2.290), (.312, 2.262), .022), ((.159, 2.260), (.729, 2.045), .026), ((1.096, 2.046), (1.200, 2.600), .026), ((1.195, 2.500), (1.215, 2.960), .024)): M.bar("dark", w(a, b), w(c, d), t, .014)
    for y in (.488, 1.229): M.bar("dark", P(y, 2.13, -.004), P(y, 3.045, -.004), .022, .012)                 # raised frame of the emergency door's window
    M.bar("dark", P(.475, 1.800, -.012), P(1.235, 1.800, -.012), .030, .022)                             # ledge under it
    M.bar("dark", P(.41, 1.955, -.010), P(-1.20, 1.955, -.010), .026, .018)                              # and one under the windscreen

# --- the beam: front face, rounded ends, ledge on top, an opening for the coupler
BZ0, BX = .865, -.044
FOOT = [(-FLAT, BZ0), (-.97, BZ0), (-.90, .878), (-.80, .915), (-.74, .930), (-.44, .930), (-.405, .945), (-.370, 1.040), (-.350, 1.070), (-.315, 1.086)]; FOOT = FOOT + [(-y, z) for y, z in FOOT[::-1]]
BY = [0, .315, .345, .350, .370, .405, .44, .74, .80, .90, .97, 1.10, 1.20, 1.265, 1.305, 1.340, 1.365, 1.380, FLAT]
def bx(y): t = max(0., (abs(y) - 1.265) / (FLAT - 1.265)); return BX + .125 * (1 - np.sqrt(max(0., 1 - t * t)))
def beam(M, mat="cabwhite"):
    lo = lambda y: float(np.interp(y, *zip(*FOOT))); ys = [-y for y in BY[:0:-1]] + BY; B = lambda y, z: A(bx(y), y, z); q = M.quad
    for a, b in zip(ys, ys[1:]):
        q(mat, B(a, Z0), B(a, lo(a)), B(b, lo(b)), B(b, Z0)); hole = abs(a + b) / 2 < .44
        q("dark" if hole else mat, B(a, lo(a)), A(XW, a, lo(a)), A(XW, b, lo(b)), B(b, lo(b)))                 # underneath
        for (y0, z0), (y1, z1) in (((a, lo(a)), (b, lo(b))),):
            if max(z0, z1) > ZB + 1e-6 or min(z0, z1) < ZB - 1e-6: q("dark", A(XW, y0, ZB), A(XW, y1, ZB), A(XW, y1, z1), A(XW, y0, z0))      # closes it against the body
    for k in (-1, 1): q(mat, *[A(x, k * FLAT, z) for x, z in ((bx(FLAT), BZ0), (XW, BZ0), (XW, Z0), (bx(FLAT), Z0))[::k]])
    # ledge: from the beam's upper edge back to the foot of the front
    R = [C.ring(0, t, 1) for t in C.steps]; inn = [A(X(y, Z0), y, Z0) for y in [v for v in ys if 0 <= v < W - .02]] + R + [A(XW, FLAT, Z0)]
    out = [B(y, Z0) for y in ys if y >= 0] + [A(XW, FLAT, Z0)]; i = j = 0
    while i < len(inn) - 1 or j < len(out) - 1:                                       # zip the two lines together
        di = np.linalg.norm(inn[i + 1] - out[j]) if i < len(inn) - 1 else 9e9; dj = np.linalg.norm(out[j + 1] - inn[i]) if j < len(out) - 1 else 9e9
        t = (inn[i], out[j], inn[i + 1]) if di <= dj else (inn[i], out[j], out[j + 1])
        if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-8:
            for k in (-1, 1): M.tri(mat, *[v * A(1, k, 1) for v in (t if k > 0 else t[::-1])])
        if di <= dj: i += 1
        else: j += 1

def interior(M, XP):
    w = LIN - .06; M.quad("floor", A(.12, -1.20, FLOOR), A(XP, -w, FLOOR), A(XP, w, FLOOR), A(.12, 1.20, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.40, y0 * .95, z0), A(XP, y0, z0), A(XP, y1, z1), A(.40, y1 * .95, z1))
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, WIN_R), [(.05, FLOOR), (.75, FLOOR), (.75, 2.95), (.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    M.extrude_xz("desk", [(.14, FLOOR), (.80, FLOOR), (.80, 2.02), (.56, 2.12), (.14, 2.08)], -1.15, .44)       # the desk stops short of the emergency door
    M.box("dark", .90, 1.25, -.85, -.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.19, 1.27, -.85, -.45, 1.62, 2.35)
