"""The E233's cab (every sub-class but the -2000): one smooth surface from the glass round into the side walls, a black panel up to the roof
under a cap that curves back into it, white pillars that widen towards the foot, and a thin nose low on the front that fades out before the corners.
The shape is good to about 2 cm."""
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
import soft_cab, skirts as T
from lowpoly_kit import A, HALF, rect, rrect, FLOOR, CEIL_LOOP, XSECT, WIN_R, ZB
XW = .50                                            # the cab ends here; the stainless body starts
BAND = (1.433, 1.795)                               # the stripes on the face, level with those on the sides
CUT = .21; STEP = 1.080                                        # top of the recess at each lower corner
glass = lambda z: 1.123 + .1104 * (z - BAND[0])     # half width of the black panel
arch = lambda y: 3.550 - .0880 * y ** 2 - .0165 * y ** 4
CORNER = (1.333, 3.342)
N0 = next(i for i, (y, z) in enumerate(HALF) if z > 3.26) - 4
wall = lambda z: float(np.interp(z, [b for _, b in HALF[:4 + N0]], [a for a, _ in HALF[:4 + N0]]))
def _rows():
    """pairs of points: on the edge of the face, and where the rounded corner meets the body section"""
    low = [(1.10, z, wall(z), z) for z in (ZB, 1.0, STEP - .001, STEP + .001, 1.178, 1.24, 1.30, 1.37)]
    side = [(glass(z), z, wall(z), z) for z in (BAND[0], 1.495, 1.55, BAND[1], 2.0, 2.2, 2.39, 2.58, 2.78, 2.96, 3.13, 3.25)] + [(1.329, 3.297, *HALF[4 + N0]), (*CORNER, *HALF[5 + N0])]
    top = [(y, arch(y), *HALF[i + N0]) for y, i in ((1.265, 6), (1.16, 7), (.98, 8), (.69, 9), (.345, 10), (0., 11))]
    return low, side, top
class Cab(soft_cab.Cab):
    def __init__(s):
        low, side, top = _rows(); R = low + side + top; s.nw = len(low + side) - 1; s.edge = [(a, b) for a, b, _, _ in R]
        s.xs, s.xt, s.xw, s.k, s.steps = .40, .485, XW, (1.0, .57), (0, .10, .21, .33, .47, .63, .81, 1); n = len(R) - 1 - s.nw
        s.back = [(s.xs, y, z) for _, _, y, z in low + side] + [(s.xs + (s.xt - s.xs) * min(1, (i + 1) / 4) ** .8, y, z) for i, (_, _, y, z) in enumerate(top)]
        s._m = soft_cab.Q([.90, ZB, 1.20, 1.30, BAND[0], 1.62, 1.80, 2.04, 2.20, 2.39, 2.60, 2.80, 3.0, 3.17, 3.342, 3.45, 3.56], [.150, .142, .052, .028, .006, -.004, -.008, -.008, -.002, .012, .038, .078, .132, .180, .234, .272, .322]); s._c = lambda z: .015; s.yr = 1.333; s.zr = (.90, 3.56)
        s.gy = [-9, -1.265, -1.16, -.98, -.69, -.345, 0, .345, .69, .98, 1.16, 1.265, 9]; s.gz = [-9] + sorted({b for _, b in s.edge if b < 3.35}) + [9]
        s.outline = Polygon([(-y, z) for y, z in s.edge] + [(y, z) for y, z in s.edge[-2::-1]])
    def X(s, y, z):
        return max(super().X(y, z), CUT if z < STEP else -9)
    def ring(s, i, t, side):
        """the two lower corners are cut back flat under STEP"""
        z = s.edge[i][1]
        if z >= STEP: return super().ring(i, t, side)
        y = s.edge[i][0]; F = np.array((soft_cab.Cab.X(s, y, z), y, z)); B = np.array(s.back[i]); q = (1 - t) ** 2 * F + 2 * t * (1 - t) * np.array((F[0], B[1], B[2])) + t * t * B; return A(max(q[0], CUT), side * q[1], q[2])
C = Cab(); X, P = C.X, C.P

# --- the nose: a thin edge low on the front, a hollow above it, sloping back below it; it stops at the corner recess and fades into the corner above that
NOSE_W, TIP = 1.21, 1.30
_nt = soft_cab.Q([ZB, 1.080, 1.118, 1.126, 1.170, 1.179, 1.190, 1.208, 1.236, 1.27], [-.045, -.088, -.100, -.110, -.112, -.106, -.070, -.018, .030, .064])
def nose_x(y, z): return float(_nt(z)) + (.105 + .025 * np.clip((z - ZB) / .20, 0, 1)) * y * y + 4.5 * max(0, abs(y) - 1.17) ** 2
NOTCH = [(-.402, ZB), (-.350, 1.060), (-.335, 1.090), (-.300, 1.106), (.300, 1.106), (.335, 1.090), (.350, 1.060), (.402, ZB)]
def nose(M, mat):
    N = lambda y, z: A(nose_x(y, z), y, z); gy = [.2, .402, .6, .78, .95, 1.1, 1.16, 1.21, 1.23, 1.25, 1.27, 1.29, 1.31, 1.33]; gy = [-y for y in gy[::-1]] + [0] + gy; gz = [ZB, 1.080, 1.118, 1.126, 1.170, 1.179, 1.190, 1.208, 1.236, 1.27]
    shape = Polygon([(-NOSE_W, ZB), *NOTCH, (NOSE_W, ZB), (NOSE_W, STEP), (1.33, STEP), (1.33, 1.27), (-1.33, 1.27), (-1.33, STEP), (-NOSE_W, STEP)])
    for a, b in zip(gy, gy[1:]):
        for c, d in zip(gz, gz[1:]):
            for g in shapely.get_parts(shape.intersection(sbox(a, c, b, d))):
                if g.geom_type != "Polygon" or g.area < 1e-7: continue
                for t in shapely.constrained_delaunay_triangles(g).geoms:
                    q = list(t.exterior.coords)[:3]
                    if t.area > 1e-8: M.tri(mat, *(N(*v) for v in (q if t.exterior.is_ccw else q[::-1])))
    wall_ = lambda a, b, x, m: M.quad(m, N(*a), N(*b), A(x, *b), A(x, *a))
    O = [(y, ZB) for y in gy if -NOSE_W <= y <= -.402]; O = [(-NOSE_W, STEP)] + O
    for a, b in zip(O, O[1:]): wall_(a, b, .22, mat); wall_((-b[0], b[1]), (-a[0], a[1]), .22, mat)
    for a, b in [(a, b) for a, b in zip(gy, gy[1:]) if min(abs(a), abs(b)) >= NOSE_W - 1e-9]: wall_((a, STEP), (b, STEP), .22, mat)
    for a, b in zip(NOTCH, NOTCH[1:]): wall_(a, b, .45, "dark")

# --- the front: panel, glass, displays, lamps (+y is the viewer's left)
HEAD = [[(s * .947 + .058 * np.cos(a), 3.329 + .058 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)] for s in (-1, 1)]
DEST, NUMBER = rect(-.67, .67, 3.180, 3.440), rect(.695, 1.115, 2.180, 2.300)
def tail_lamps(y): return [[(s * y + .040 * np.cos(a), 3.320 + .040 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)] for s in (-1, 1)]            # nothing red beside the display on a leading cab: there it would show a rapid service
def screen(z0=2.392, z1=3.135, d=.022):
    k = [(glass(z) - d, z) for z in (z0, 2.58, 2.78, 2.96, z1)]; return Polygon([(-y, z) for y, z in k[::-1]] + k)
SCREEN = screen()
def front(M, lights, bands, number=NUMBER, dest=DEST, pillar="white", tail=.785):
    """bands: [(z0, z1, material)] the stripes under the black panel; number, dest: outlines of the two displays; pillar: colour of the corner posts beside the stripes; tail: tail lamps, metres from the middle"""
    F = C.outline.difference(Polygon([(NOTCH[0][0], ZB - 1), *NOTCH[1:-1], (NOTCH[-1][0], ZB - 1)])); disp = [Polygon(number), Polygon(dest)]
    C.paint(M, [("black", F), ("lowface", sbox(-9, 0, 9, BAND[0]))] + [(m, sbox(-9, a, 9, b)) for a, b, m in bands] + [("cabgl", SCREEN)] + [("led_o", q) for q in disp]
            + [("tail" if lights == "tail" else "tailoff", q) for q in tail_lamps(tail)] + [("head" if lights == "head" else "headoff", q) for q in HEAD], F)
    for q in disp: C.lay(M, "black", q.buffer(.02, join_style="mitre"), .03)
    C.cheeks(M, lambda a, b, roof: "cap" if roof else "lowface" if b <= BAND[0] + 1e-6 else pillar if b <= BAND[1] + 1e-6 else "white")
    C.under(M, NOTCH); nose(M, "lowface")
    w = lambda u, z: P(-u, z, -.022)                                               # wipers (u to the viewer's right)
    for (a, b), (c, d), t in (((-.778, 2.307), (-.225, 2.320), .022), ((-.41, 2.305), (.16, 2.070), .026), ((-.157, 2.298), (.39, 2.312), .022), ((.21, 2.305), (.783, 2.070), .026), ((.89, 2.075), (1.205, 2.640), .026), ((1.200, 2.500), (1.245, 2.900), .024)): M.bar("dark", w(a, b), w(c, d), t, .014)

# --- skirt: two leaning wings with a grey plate between them; open space behind
lean = lambda z: float(np.interp(z, [.16, .20, .26, .34, .46, .67], [-.030, -.055, -.068, -.064, -.030, .078]))
WING = [(.372, .175), (1.09, .175), (1.285, .385), (1.285, .660), (.700, .660), (.372, .325)]
def wing(M, s, mat="cabwhite"):
    """one leaning plate, bent round the outer corner and run back along the side, 3 cm thick"""
    t = .03; F = lambda y, z: (lean(z) + .20 * max(0, (y - 1.00) / .285) ** 2 * np.clip((z - .10) / .22, .3, 1), y, z); q = lambda *p: M.quad(mat, *([A(x, s * y, z) for x, y, z in (p if s > 0 else p[::-1])]))
    SL = ((.475, .512), (.538, .575)) if s < 0 else (); G = sorted([.175, .20, .26, .325, .385, .46, .56, .660] + [z for q_ in SL for z in q_]); inn = lambda z: float(np.interp(z, [.175, .325, .660], [.372, .372, .700])); out = lambda z: float(np.interp(z, [.175, .385, .660], [1.09, 1.285, 1.285]))
    cols = lambda z: [inn(z), .775, 1.0, *(1.0 + (out(z) - 1.0) * k for k in (.35, .7, 1))]
    th = lambda z: t * float(np.clip((z - .175) / .12, 0, 1)); B = lambda p, y0: (p[0] + th(p[2]), p[1] - (th(p[2]) if y0 else 0), p[2])        # thins out to nothing at the foot
    for a, b in zip(G, G[1:]):
        ca, cb = cols(a), cols(b); cut_ = any(u - 1e-9 <= a and b <= v + 1e-9 for u, v in SL)
        for i in range(5):
            if cut_ and i == 1:                                                                      # two slots through the wing at the viewer's right
                p = [F(ca[1], a), F(ca[2], a), F(cb[2], b), F(cb[1], b)]; r = [B(v, 0) for v in p]
                for j in range(4):
                    if j in (1, 3) or min(abs(z - (a if j == 0 else b)) for q_ in SL for z in q_) < 1e-9: u, v = j, (j + 1) % 4; q(p[v], p[u], r[u], r[v])
                continue
            p = [F(ca[i], a), F(ca[i + 1], a), F(cb[i + 1], b), F(cb[i], b)]; q(*p); e = i == 4; r = [B(p[0], 0), B(p[1], e), B(p[2], e), B(p[3], 0)]; q(*r[::-1])
        p0, p1 = F(ca[0], a), F(cb[0], b); q(p1, B(p1, 0), B(p0, 0), p0)                       # inner edge
        # side return, with the step in its top edge and the slanted foot
        x0, x1 = F(ca[-1], a), F(cb[-1], b); back = lambda z: float(np.interp(z, [.175, .660], [.62, .94])); cut = lambda z: (.33, .61) if z >= .46 - 1e-9 else None
        ya, yb = out(a), out(b); seg = [(x0[0], .33, x1[0], .33), (.61, back(a), .61, back(b))] if a >= .46 - 1e-9 else [(x0[0], back(a), x1[0], back(b))]
        for u0, u1, v0, v1 in seg:
            q((u0, ya, a), (u1, ya, a), (v1, yb, b), (v0, yb, b)); ta, tb = th(a), th(b); q((v0, yb - tb, b), (v1, yb - tb, b), (u1, ya - ta, a), (u0, ya - ta, a)); q((u1, ya, a), (u1, ya - ta, a), (v1, yb - tb, b), (v1, yb, b))
            if u0 > .5: q((v0, yb, b), (v0, yb - tb, b), (u0, ya - ta, a), (u0, ya, a))
    yo = 1.285; q((.33, yo, .46), (.33, yo - t, .46), (.61, yo - t, .46), (.61, yo, .46))              # floor of the step
    for u0, u1 in ((F(yo, .660)[0], .33), (.61, .94)): q((u0, yo, .660), (u1, yo, .660), (u1, yo - t, .660), (u0, yo - t, .660))
    top = [F(y, .660) for y in cols(.660)]
    for i in range(5): e = i == 4; q(top[i], top[i + 1], B(top[i + 1], e), B(top[i], 0))
def under_front(M, box=False):
    """box: an electric coupler hangs under the coupler"""
    for s in (-1, 1): wing(M, s)
    if box: M.box("equip2", -.16, .14, -.20, .20, .565, .705); M.box("dark", -.168, -.16, -.16, .16, .59, .68)
    M.box("equip2", -.050, .02, -.366, .366, .175, .470); M.box("equip2", -.02, .06, -.56, .56, .325, .465)            # plate between the wings
    T.coupler(M, z=.862, x0=-.02, box=False)
    for s in (-1, 1):
        M.box("dark", .36, .44, s * .66, s * .72, .40, ZB + .01); M.box("dark", .16, .36, s * .66, s * .72, .40, .46); M.box("dark", .78, .86, s * 1.19, s * 1.25, .50, ZB + .01)      # brackets that carry the skirt
        M.box("equip", .30, .36, s * .44, s * .56, .62, .93)
    M.box("equip", .28, .34, -.52, .52, .60, .66); M.box("dark", .06, .13, .93, 1.05, .56, .86)                         # carrier under the coupler; the cock over the wing at the viewer's left

def interior(M, XP):
    M.quad("floor", A(.16, -1.27, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(.16, 1.27, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.42, y0 * .97, z0), A(XP, y0, z0), A(XP, y1, z1), A(.42, y1 * .97, z1))
    for k in (-1, 1): M.quad("lining", A(.44, k * 1.415, 2.98), A(.56, k * 1.415, 2.98), A(.56, k * 1.415, 3.30), A(.44, k * 1.415, 3.30))
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, WIN_R), [(.05, FLOOR), (.75, FLOOR), (.75, 2.95), (.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    M.extrude_xz("desk", [(.18, FLOOR), (.85, FLOOR), (.85, 2.08), (.60, 2.26), (.18, 2.20)], -1.10, 1.10)
    M.box("dark", .95, 1.30, -.85, -.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.24, 1.32, -.85, -.45, 1.62, 2.35)
