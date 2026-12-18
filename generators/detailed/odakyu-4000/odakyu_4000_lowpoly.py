"""Odakyu 4000 series (second generation, 2007), simplified low poly, 10-car set -> one .glb per car plus formation.json.
Same style as the approved E233-3000 and E231-500: flat colour panels, see-through windows, basic lit interior,
blocky running gear, and the character details of the real car.

Traced at true scale from the reference drawing (K.Y.Chung, rail.kychung.com: 45.8 px per metre, rail level at the wheel
bottoms) and the three photos. Body figures from Japanese Wikipedia: 2,770 mm straight-sided body (built for the Chiyoda
Line), cab car body 19,700 mm, intermediate car body 19,500 mm, door centres 4,820 mm (4,780 mm next to the cab),
1,890 mm windows between the doors and 700 mm end windows.

Units are metres. Built Z-up. Cab cars: nose (foremost point of the face) at x = 0, body to x = 19.70, coupler head ahead
of the nose like the E233 cab cars. Intermediate cars: x = 0 to 20.0 coupler to coupler, body 0.25 to 19.75.
usage: python odakyu_4000_lowpoly.py OUTDIR"""
import sys, json
import numpy as np
import lowpoly_kit as K
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, DOOR_R, clipz, loft, pw, loop, insert_z, bogie, panto, write_glb)

MAT.update({
    "stain":   dict(c=(192, 194, 193), metal=0.45, rough=0.45),   # dull finish stainless, no beads
    "leaf":    dict(c=(182, 184, 184), metal=0.45, rough=0.42),
    "roof":    dict(c=(176, 178, 180), metal=0.2, rough=0.7),
    "iblue":   dict(c=(30, 125, 195), metal=0.0, rough=0.40),    # Odakyu imperial blue (Munsell 2.14PB 4.22/8.48), checked against the photos
    "fblack":  dict(c=(36, 40, 44), metal=0.1, rough=0.35),       # black band on the face
    "skirt":   dict(c=(204, 207, 210), metal=0.1, rough=0.5),     # light grey skirt
    "hlhouse": dict(c=(18, 20, 24), metal=0.2, rough=0.25),       # black headlamp housing set into the blue band
    "cabgl":   dict(c=(10, 16, 22), metal=0.3, rough=0.05, alpha=0.84),
    "headoff": dict(c=(232, 236, 238), metal=0.3, rough=0.2),
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "coupler": dict(c=(150, 152, 154), metal=0.5, rough=0.45),
    "seat":    dict(c=(46, 74, 150), metal=0.0, rough=0.85),
})

# ---------------- body ----------------
# straight sided 2.77 m body (no tumblehome), small chamfer at the bottom edge, roof read off the drawing's front view
HALF = [(1.355, 0.96), (1.385, 0.995), (1.385, 3.24), (1.37, 3.33), (1.33, 3.43), (1.26, 3.52), (1.14, 3.59),
        (0.85, 3.645), (0.45, 3.67), (0.0, 3.675)]
def smooth_top(before, pts, sub=3):
    """Rounds the roof curve: centripetal Catmull-Rom through pts (cantrail point to the centre line, u falling to 0),
    adding sub - 1 points in each span; every original point is kept. before sets the tangent at the cantrail, and the
    curve leaves the centre line level (mirrored neighbour)."""
    ext = [before] + list(pts) + [(-pts[-2][0], pts[-2][1])]
    P = [np.array(p, float) for p in ext]
    out = [tuple(pts[0])]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0.0; t1 = t0 + np.linalg.norm(p1 - p0) ** 0.5; t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5; t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5
        for k in range(1, sub + 1):
            if k == sub: out.append(tuple(pts[i])); continue
            t = t1 + (t2 - t1) * k / sub
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            c = (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2
            out.append((round(float(c[0]), 4), round(float(c[1]), 4)))
    return out

# the roof curve, rounded with extra points so it doesn't show corners (18 Dec); the points above are kept
HALF = HALF[:2] + smooth_top(HALF[1], HALF[2:])
PROF = loop(HALF)
FLAT, LIN, FLOOR = 1.385, 1.31, 1.13
ZB, ZT = 0.995, 3.24              # flat side wall from ZB to ZT
DZ0, DZ1 = 1.15, 2.97             # door opening
WIN = (1.92, 2.95)                # side window opening
DWIN = (1.95, 2.88)               # door window
BAND = (1.51, 1.81)               # imperial blue band
DI = 0.06                         # door recess
GW = 0.42                         # half width of the gangway opening
LTOP = 3.00
CEIL = [(LIN, LTOP), (1.15, 3.24), (0.80, 3.34), (0.0, 3.38)]
CEIL_LOOP = loop(CEIL)
XSECT = [(-LIN, FLOOR), (LIN, FLOOR)] + CEIL + [(-y, z) for y, z in reversed(CEIL[:-1])]
LINER_Z0 = 1.25

def wall(M, s, x0, x1, z0, z1, holes=(), mat="stain"):
    M.holes(mat, rect(x0, x1, z0, z1), list(holes), lambda u, v: A(u, s * FLAT, v))

def chamfer(M, s, x0, x1):
    M.quad("stain", A(x0, s * 1.355, 0.96), A(x1, s * 1.355, 0.96), A(x1, s * FLAT, ZB), A(x0, s * FLAT, ZB))

def band(M, s, x0, x1, y=None):
    y = s * (FLAT + 0.005) if y is None else y
    M.quad("iblue", A(x0, y, BAND[0]), A(x1, y, BAND[0]), A(x1, y, BAND[1]), A(x0, y, BAND[1]))

def panel(M, s, a, b, windows=()):
    """Side wall between doors. windows: (x0, x1, mullion fraction from the low x end on the +y side, or None)."""
    chamfer(M, s, a, b)
    holes = [rrect(w[0], w[1], WIN[0], WIN[1], WIN_R) for w in windows]
    wall(M, s, a, b, ZB, ZT, holes)
    for w, h in zip(windows, holes):
        M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        if w[2] is not None:   # one drop window and one fixed pane; the car is the same turned round, so the divider swaps ends
            f = w[2] if s > 0 else 1 - w[2]
            xm = w[0] + (w[1] - w[0]) * f
            y = s * (FLAT - 0.025)
            M.quad("reveal", A(xm - 0.025, y, WIN[0]), A(xm + 0.025, y, WIN[0]), A(xm + 0.025, y, WIN[1]), A(xm - 0.025, y, WIN[1]))
    band(M, s, a, b)

def door(M, s, d, half=0.65, single=False, wins=None, leaf_win=DWIN, jamb=0.05, opens=True, slide=-1):
    """Recessed sliding door with see-through windows; the blue band runs across the leaves.
    opens: passenger door whose leaves slide open (False for the crew door). slide: direction a single leaf opens."""
    x0, x1 = d - half, d + half
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        chamfer(M, s, ja, jb); wall(M, s, ja, jb, ZB, ZT); band(M, s, ja, jb)
    chamfer(M, s, x0, x1)
    wall(M, s, x0, x1, DZ1, ZT)
    wall(M, s, x0, x1, ZB, DZ0)
    yl = s * (FLAT - DI)
    if wins is None:
        wins = [(x0 + 0.10, x1 - 0.10)] if single else [(d - 0.52, d - 0.13), (d + 0.13, d + 0.52)]
    spans = [(x0, x1, slide)] if single else [(x0, d, -1), (d, x1, 1)]
    for la, lb, dirn in spans:
        with (K.leaf(M, s, la, lb, dirn, group=("door", s, round(d, 3)), y=FLAT - DI) if opens else K._nullpart()):
            holes = [rrect(a, b, leaf_win[0], leaf_win[1], DOOR_R) for a, b in wins if a >= la - 1e-6 and b <= lb + 1e-6]
            M.holes("leaf", rect(la, lb, DZ0, DZ1), holes, lambda u, v: A(u, yl, v))
            for h in holes:
                M.fan("glass", [A(u, yl - s * 0.01, v) for u, v in h])
            if not single:
                e0, e1 = (d - 0.01, d) if lb <= d + 1e-9 else (d, d + 0.01)
                y = yl + s * 0.004
                M.quad("black", A(e0, y, DZ0), A(e1, y, DZ0), A(e1, y, DZ1), A(e0, y, DZ1))
            band(M, s, la, lb, y=yl + s * 0.003)
    for xe in (x0, x1):
        M.quad("reveal", A(xe, s * FLAT, DZ0), A(xe, s * FLAT, DZ1), A(xe, yl, DZ1), A(xe, yl, DZ0))
    for z in (DZ0, DZ1):
        M.quad("reveal", A(x0, s * FLAT, z), A(x1, s * FLAT, z), A(x1, yl, z), A(x0, yl, z))

def roof_strip(M, x0, x1):
    top = [p for p in PROF if p[1] >= ZT - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        M.quad("roof" if min(z0, z1) >= 3.33 else "stain", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))

def end_wall(M, xe, sgn):
    gw = rect(-GW, GW, FLOOR, 2.98)
    M.holes("stain", PROF, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.22, 0.22, 2.05, 2.80, DOOR_R)
    M.holes("leaf", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("reveal", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
    # gangway bellows (dark), as drawn at the car ends
    xb = xe + sgn * 0.20
    M.ring_wall("rubber", [A(xe, u, v) for u, v in rect(-0.62, 0.62, 1.05, 3.20)], [A(xb, u, v) for u, v in rect(-0.62, 0.62, 1.05, 3.20)])

def floorpan(M, x0, x1):
    M.quad("dark", A(x0, -1.355, 0.96), A(x1, -1.355, 0.96), A(x1, 1.355, 0.96), A(x0, 1.355, 0.96))

# ---------------- interior ----------------
def lining(M, s, x0, x1, doors, windows, door_half=0.65):
    out = [(x0, LINER_Z0)]
    for d, h in sorted(doors):
        a, b = d - h, d + h
        if a <= x0 or b >= x1: continue
        out += [(a, LINER_Z0), (a, DZ1), (b, DZ1), (b, LINER_Z0)]
    out += [(x1, LINER_Z0), (x1, LTOP), (x0, LTOP)]
    holes = [rrect(w[0], w[1], WIN[0], WIN[1], WIN_R) for w in windows if w[0] > x0 and w[1] < x1]
    M.holes("lining", out, holes, lambda u, v: A(u, s * LIN, v))

def shell_interior(M, x0, x1, doors, gang0=True, gang1=True):
    M.quad("floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.3, s * 0.60, 3.352), A(x1 - 0.3, s * 0.60, 3.352), A(x1 - 0.3, s * 0.78, 3.332), A(x0 + 0.3, s * 0.78, 3.332))
    gw = [rect(-GW, GW, FLOOR, 2.98)]
    if gang0: M.holes("lining", XSECT, gw, lambda u, v: A(x0, u, v))
    if gang1: M.holes("lining", XSECT, gw, lambda u, v: A(x1, u, v))
    for d, h in doors:
        for s in (-1, 1):
            if h > 0.5:
                M.quad("doorfl", A(d - h, s * LIN, FLOOR + 0.003), A(d + h, s * LIN, FLOOR + 0.003),
                       A(d + h, s * (LIN - 0.30), FLOOR + 0.003), A(d - h, s * (LIN - 0.30), FLOOR + 0.003))
            for xe in (d - h, d + h):
                M.quad("lining", A(xe, s * LIN, LINER_Z0), A(xe, s * LIN, DZ1), A(xe, s * (FLAT - DI), DZ1), A(xe, s * (FLAT - DI), LINER_Z0))
            M.quad("lining", A(d - h, s * LIN, DZ1), A(d + h, s * LIN, DZ1), A(d + h, s * (FLAT - DI), DZ1), A(d - h, s * (FLAT - DI), DZ1))

def bench(M, s, a, b):
    M.box("seatbase", a, b, s * (LIN - 0.44), s * (LIN - 0.01), FLOOR, FLOOR + 0.33, faces="top")
    M.box("seat", a, b, s * (LIN - 0.52), s * (LIN - 0.01), FLOOR + 0.33, FLOOR + 0.45, faces="top")
    M.box("seat", a, b, s * (LIN - 0.10), s * (LIN - 0.01), FLOOR + 0.45, FLOOR + 0.90, faces="top")

def screen(M, s, x, sg):
    M.box("seatbase", x - sg * 0.04, x, s * (LIN - 0.58), s * (LIN - 0.01), FLOOR + 0.05, FLOOR + 1.15)

def interior(M, x0, x1, doors, panels, gang0):
    """doors: (centre, half width); panels: (a, b, windows) between doors, seats along each."""
    shell_interior(M, x0, x1, doors, gang0=gang0)
    wins = [w for _, _, ws in panels for w in ws]
    for s in (-1, 1):
        lining(M, s, x0, x1, doors, wins)
        for a, b, _ in panels:
            a2, b2 = max(a, x0) + 0.10, min(b, x1) - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - h - 0.15)) < 0.3 or abs(xe - (d + h + 0.15)) < 0.3 for d, h in doors): screen(M, s, xe, sg)

# ---------------- running gear and roof ----------------
def under(M, x0, x1, boxes, bcs, motored):
    M.box("black", x0, x1, -1.20, 1.20, 0.90, 0.96, faces="top")
    for b in boxes:
        a, c, zb = b[:3]
        if len(b) > 3 and b[3] == "tank":
            for s in (-1, 1): M.prism("equip2", "x", s * 0.75, 0.68, 0.18, a, c, n=6, rot=np.pi / 6)
        else:
            M.box("equip" if (c - a) > 2 else "equip2", a, c, -1.15, 1.15, zb, 0.90)
    for bc in bcs: bogie(M, bc, motored)

def ac_unit(M, a0, a1, z=3.62):
    """Roof air conditioner with sloped ends and two fan grilles, as drawn (top about 4.0 m above rail)."""
    zt = 4.00
    b = [A(a0, -1.05, z), A(a1, -1.05, z), A(a1, 1.05, z), A(a0, 1.05, z)]
    t = [A(a0 + 0.18, -1.00, zt), A(a1 - 0.18, -1.00, zt), A(a1 - 0.18, 1.00, zt), A(a0 + 0.18, 1.00, zt)]
    M.ring_wall("ac", b, t); M.fan("ac", t)
    for xc in (a0 + 0.95, a1 - 0.95):
        M.fan("grille", [A(xc + 0.40 * np.cos(q), 0.40 * np.sin(q), zt + 0.005) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    for s in (-1, 1):
        M.quad("grille", A(a0 + 1.6, s * 1.035, z + 0.06), A(a1 - 1.6, s * 1.035, z + 0.06), A(a1 - 1.6, s * 1.01, zt - 0.06), A(a0 + 1.6, s * 1.01, zt - 0.06))

def roof_box(M, a, b):
    M.box("roof", a, b, -0.45, 0.45, 3.64, 3.80, faces="top")

def roof_line(M, x0, x1):
    """Thin roof walkway lines seen along the roof edge in the drawing."""
    for s in (-1, 1):
        M.quad("equip2", A(x0, s * 1.27, 3.523), A(x1, s * 1.27, 3.523), A(x1, s * 1.20, 3.56), A(x0, s * 1.20, 3.56))

# ---------------- cab front ----------------
# xf(z): how far the face sits back from its foremost point, read off the side view of the drawing
XFZ = [(0.96, 0.13), (1.10, 0.085), (1.29, 0.01), (1.55, 0.0), (1.79, 0.03), (3.45, 0.26), (3.52, 0.285), (3.58, 0.33),
       (3.62, 0.37), (3.65, 0.41), (3.68, 0.47)]
ZC = [z for z, _ in XFZ]
def xf(z): return float(np.interp(z, ZC, [p[1] for p in XFZ]))
NOSE = 0.68      # the silver cab corner wraps back to here, where the flat side starts
# rings round the cab corner: face outline (R0), part way round (R1), body section (R2). Same number of points each.
R0H = [(1.27, 0.96), (1.30, 0.995), (1.30, 1.29), (1.30, 1.79), (1.30, 2.12), (1.30, 3.00), (1.30, 3.24), (1.285, 3.34),
       (1.24, 3.43), (1.14, 3.51), (0.98, 3.57), (0.70, 3.615), (0.35, 3.64), (0.0, 3.645)]
R1H = [(1.33, 0.96), (1.365, 0.995), (1.365, 1.29), (1.365, 1.79), (1.365, 2.12), (1.365, 3.00), (1.36, 3.24), (1.34, 3.34),
       (1.29, 3.44), (1.20, 3.53), (1.06, 3.59), (0.78, 3.635), (0.40, 3.66), (0.0, 3.665)]
R2H = [(1.355, 0.96), (1.385, 0.995), (1.385, 1.29), (1.385, 1.79), (1.385, 2.12), (1.385, 3.00)] + HALF[2:]
# the same rounding round the cab corner (R2 follows the body section above)
R0H = R0H[:6] + smooth_top(R0H[5], R0H[6:])
R1H = R1H[:6] + smooth_top(R1H[5], R1H[6:])
assert len(R0H) == len(R1H) == len(R2H)
U45 = float(np.interp(3.45, [z for _, z in R0H], [u for u, _ in R0H]))   # face outline at the top of the blue corners
def X1(z): return xf(z) + 0.14 * (1 - xf(z) / NOSE)
D = 0.03          # glazing sits this far behind the face
FW = 1.24         # half width of the coloured face, between the silver corner pillars
BTOP = 3.40      # top of the black glazed band: the blue cap's lower edge, level across the face (platform photo)
BLK = [(-FW, 1.79), (FW, 1.79), (FW, BTOP), (-FW, BTOP)]   # square corners, so every colour meets at a right angle

def F(e=0.0):
    """Face mapping: u = metres right of centre as you face the car (y = -u), v = height."""
    return lambda u, v: A(xf(v) + e, -u, v)

def zpoly(M, mat, poly, e=0.0):
    """Polygon on the face, cut at the profile breaks so each piece follows the face."""
    P = insert_z(poly, ZC)
    zs = [None] + ZC + [None]
    for z0, z1 in zip(zs, zs[1:]):
        piece = clipz(P, z0, z1)
        if len(piece) >= 3: M.holes(mat, piece, [], F(e))

def mirror_u(poly): return [(-u, v) for u, v in reversed(poly)]

# the silver corner pillars run straight up to the roof: on the cab corners, stainless outside FW from the centre
# line and blue inside, with each corner quad cut along that line so the border is one vertical line.

def split_quad(M, Q, f):
    up, dn = [], []
    for k in range(4):
        a, b, fa, fb = Q[k], Q[(k + 1) % 4], f[k], f[(k + 1) % 4]
        if fa >= -1e-9: up.append(a)
        if fa <= 1e-9: dn.append(a)
        if (fa > 1e-9 and fb < -1e-9) or (fa < -1e-9 and fb > 1e-9):
            t = fa / (fa - fb); c = a + (b - a) * t
            up.append(c); dn.append(c)
    if len(up) >= 3: M.fan("stain", up)
    if len(dn) >= 3: M.fan("iblue", dn)

def build_cab(M, lights):
    R0, R1, R2 = loop(R0H), loop(R1H), loop(R2H)
    P0 = [A(xf(z), y, z) for y, z in R0]; P1 = [A(X1(z), y, z) for y, z in R1]; P2 = [A(NOSE, y, z) for y, z in R2]
    n = len(P0)
    for i in range(n):        # silver cab corners; the blue roof cap wraps over the top and back to the body
        j = (i + 1) % n
        for Pa, Pb in ((P0, P1), (P1, P2)):
            Q = [Pa[i], Pa[j], Pb[j], Pb[i]]
            split_quad(M, Q, [abs(q[1]) - FW for q in Q])
    # --- face panels ---
    zpoly(M, "stain", [(-1.27, 0.96), (1.27, 0.96), (1.30, 0.995), (1.30, 1.29), (-1.30, 1.29), (-1.30, 0.995)])   # stainless chin
    zpoly(M, "iblue", rect(-FW, FW, 1.29, 1.79))                                                                    # blue band
    for sg in (-1, 1):
        pil = [(FW, 1.29), (1.30, 1.29)] + [p for p in R0H if 1.29 + 1e-6 < p[1] < 3.43 - 1e-6] + [(FW, 3.43)]
        zpoly(M, "stain", pil if sg > 0 else mirror_u(pil))                                                        # silver pillars, straight up to the outline
    # blue cap: level lower edge at BTOP between the pillars, vertical sides at FW up to the face outline (3.43)
    top = [(-FW, BTOP), (FW, BTOP), (FW, 3.43)] + [(u, z) for u, z in R0H if z > 3.43 + 1e-6] + \
          [(-u, z) for u, z in reversed(R0H) if z > 3.43 + 1e-6 and u > 0] + [(-FW, 3.43)]
    zpoly(M, "iblue", top)
    # --- black glazed band (one plane), windows you can see through ---
    M.ring_wall("fblack", [F(0)(u, v) for u, v in BLK], [F(D)(u, v) for u, v in BLK])
    M.holes("cabgl", BLK, [], F(D))
    win_l = rrect(-1.17, -0.58, 2.14, 3.33, 0.04)    # emergency door window (left as you face)
    win_r = rrect(-0.45, 1.17, 2.14, 3.12, 0.04)     # windscreen
    M.holes("fblack", BLK, [win_l, win_r], F(D + 0.05))
    M.fan("lcd", [F(D + 0.04)(u, v) for u, v in rect(-0.42, 0.98, 3.16, 3.36)])
    # emergency door outline through the blue band, as in the photos
    for poly in (rect(-0.562, -0.548, 1.30, 1.79), rect(-1.222, -1.208, 1.30, 1.79), rect(-1.222, -0.548, 1.300, 1.314)):
        zpoly(M, "black", poly, -0.002)
    # headlamp housings: flat bottom, upright outer side, top sweeping down to a point at the inner end
    hh = [(-1.156, 1.31), (-0.72, 1.31), (-0.69, 1.32), (-0.75, 1.42), (-0.83, 1.50), (-0.93, 1.555), (-1.03, 1.578),
          (-1.12, 1.568), (-1.150, 1.53)]
    zpoly(M, "hlhouse", hh, -0.004); zpoly(M, "hlhouse", mirror_u(hh), -0.004)
    ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for sg in (-1, 1):   # HID headlamp on the outside, tail lamp on the inside
        M.fan("head" if lights == "head" else "headoff", [F(-0.008)(sg * 1.01 + 0.045 * np.cos(t), 1.43 + 0.045 * np.sin(t)) for t in ang])
        M.fan("tail" if lights == "tail" else "tailoff", [F(-0.008)(sg * 0.85 + 0.042 * np.cos(t), 1.42 + 0.042 * np.sin(t)) for t in ang])
    # wipers: two parked across the bottom of the windscreen, one standing on the emergency door window
    e = D - 0.012
    for (u0, v0), (u1, v1) in (((-0.40, 2.21), (0.46, 2.05)), ((0.11, 2.21), (0.99, 2.05)), ((-1.00, 2.08), (-0.62, 2.62))):
        M.bar("dark", F(e)(u0, v0), F(e)(u1, v1), 0.025, 0.012)
    # --- under the face ---
    M.box("black", 0.45, NOSE, -1.30, 1.30, 0.80, 0.96)
    sk = [(-1.02, 0.20), (1.02, 0.20), (1.08, 0.24), (1.145, 0.30), (1.19, 0.41), (1.255, 0.55), (1.30, 0.72), (1.30, 0.81),
          (1.365, 0.94), (0.65, 0.94), (0.65, 0.69), (0.53, 0.57), (-0.53, 0.57), (-0.65, 0.69), (-0.65, 0.94), (-1.365, 0.94),
          (-1.30, 0.81), (-1.30, 0.72), (-1.255, 0.55), (-1.19, 0.41), (-1.145, 0.30), (-1.08, 0.24)]
    loft(M, "skirt", sk, lambda z: 0.15, pw([(0.20, 0.47), (0.30, 0.48), (0.44, 0.52), (0.60, 0.57), (0.94, 0.57)]), kinks=(0.30, 0.44, 0.60))
    zpoly(M, "black", [(-0.65, 0.96), (0.65, 0.96), (0.65, 1.04), (0.60, 1.07), (-0.60, 1.07), (-0.65, 1.04)], -0.003)  # coupler recess top
    M.box("black", 0.40, 0.60, -0.66, 0.66, 0.57, 0.96)        # back of the coupler recess
    for u in (-0.45, 0.45):                                     # skirt seams
        M.quad("dark", A(0.147, -u - 0.005, 0.21), A(0.147, -u + 0.005, 0.21), A(0.147, -u + 0.005, 0.57), A(0.147, -u - 0.005, 0.57))
    for a, b, c, d in ((0.72, 1.08, 0.56, 0.572), (0.72, 1.08, 0.848, 0.86), (0.72, 0.732, 0.56, 0.86), (1.068, 1.08, 0.56, 0.86)):
        M.quad("dark", A(0.147, -a, c), A(0.147, -b, c), A(0.147, -b, d), A(0.147, -a, d))    # inspection lid, right as you face
    M.box("coupler", 0.04, 0.40, -0.22, 0.22, 0.74, 1.02)      # coupler mount
    M.box("dark", -0.06, 0.04, -0.06, 0.06, 0.84, 0.94)        # shank
    M.box("coupler", -0.28, -0.06, -0.15, 0.15, 0.78, 1.00)    # coupler head
    for sg in (-1, 1):
        M.box("stain", 0.20, 0.40, sg * 0.44, sg * 0.56, 0.72, 0.92)                                     # louvre boxes
        for k in range(3):
            z = 0.76 + 0.05 * k
            M.quad("dark", A(0.199, sg * 0.46, z), A(0.199, sg * 0.54, z), A(0.199, sg * 0.54, z + 0.02), A(0.199, sg * 0.46, z + 0.02))
        M.bar("stain", (0.22, sg * 0.52, 0.685), (0.22, sg * 0.61, 0.83), 0.05, 0.04)                    # upturned ends of the bar
    M.box("stain", 0.17, 0.27, -0.52, 0.52, 0.66, 0.71)        # silver bar across the bottom of the recess

def cab_interior(M, XP):
    M.quad("floor", A(0.20, -LIN, FLOOR), A(XP, -LIN, FLOOR), A(XP, LIN, FLOOR), A(0.20, LIN, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.45, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.45, y1, z1))
    win = rrect(-1.00, -0.30, 2.05, 2.70, WIN_R)
    dr = [(0.10, FLOOR), (0.70, FLOOR), (0.70, 2.90), (0.10, 2.90)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.22, 0.58, 2.05, 2.70, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.30, FLOOR), (0.80, FLOOR), (0.80, 1.98), (0.58, 2.10), (0.30, 2.04)], -1.20, 1.20)
    M.box("dark", 0.88, 1.18, -0.80, -0.42, FLOOR, 1.58, faces="top")
    M.box("seat", 1.12, 1.20, -0.80, -0.42, 1.58, 2.25)

# ---------------- cars ----------------
def wins_between(doors, half=0.65, w=1.89, frac=0.645):
    return [((a + b) / 2 - w / 2, (a + b) / 2 + w / 2, frac) for a, b in zip(doors, doors[1:])]

CAB_LEN, CAB_BODY = 19.95, 19.70
D_CAB = [2.76, 7.54, 12.36, 17.18]                    # 4,780 mm to the next door from the one nearest the cab, then 4,820 mm
CREW = (1.005, 0.27)                                  # crew door centre and half width
CAB_UNDER = [(4.72, 6.29, 0.42), (6.44, 8.19, 0.40), (8.31, 13.34, 0.38), (14.18, 14.87, 0.45)]

def build_cab_car(lights):
    M = Mesh()
    jam = 0.05
    panels = [(1.315, D_CAB[0] - 0.70, [])]
    for (a, b), w in zip(zip(D_CAB, D_CAB[1:]), wins_between(D_CAB)):
        panels.append((a + 0.70, b - 0.70, [w]))
    panels.append((D_CAB[-1] + 0.70, CAB_BODY, [(CAB_BODY - 1.12, CAB_BODY - 0.40, None)]))
    for s in (-1, 1):
        panel(M, s, NOSE, CREW[0] - CREW[1] - 0.04)
        door(M, s, CREW[0], half=CREW[1], single=True, wins=[(0.85, 1.20)], leaf_win=(2.08, 2.88), jamb=0.04, opens=False)   # crew door
        for d in D_CAB: door(M, s, d)
        for a, b, ws in panels: panel(M, s, a, b, ws)
        for xr in (0.77, 1.33):   # grab rails beside the crew door
            M.box("leaf", xr - 0.015, xr + 0.015, s * FLAT, s * (FLAT + 0.03), 1.42, 2.45)
        M.box("equip2", 0.95, 1.18, s * 1.10, s * 1.34, 0.66, 0.96)     # step under the crew door
    roof_strip(M, NOSE, CAB_BODY)
    floorpan(M, NOSE, CAB_BODY)
    end_wall(M, CAB_BODY, 1)
    doors = [(d, 0.65) for d in D_CAB]
    interior(M, 1.38, CAB_BODY - 0.02, doors, panels, gang0=False)
    build_cab(M, lights)
    cab_interior(M, 1.36)
    under(M, 0.70, CAB_BODY - 0.3, CAB_UNDER, (3.03, 16.83), False)
    # roof: air conditioner, small roof box, train radio antenna bracket, horn post and a spike antenna, as drawn
    ac_unit(M, 8.71, 12.82)
    roof_box(M, 17.60, 18.00)
    roof_line(M, NOSE + 0.3, CAB_BODY - 0.1)
    M.box("dark", 1.05, 1.18, -0.05, 0.05, 3.64, 3.97, faces="top")
    M.box("dark", 1.05, 1.44, -0.05, 0.05, 3.90, 3.97)
    M.prism("white", "z", 1.575, 0.0, 0.045, 3.64, 3.96, n=6)
    for xa in (3.20, 5.97):   # two spike antennas with a wider base, as drawn
        M.prism("dark", "z", xa, 0.0, 0.075, 3.66, 3.76, n=6)
        M.prism("dark", "z", xa, 0.0, 0.025, 3.76, 3.97, n=4)
    return M

MID_LEN, M0, M1 = 20.0, 0.25, 19.75
D_MID = [2.77, 7.59, 12.41, 17.23]
UNDER = {
    "M1": [(5.29, 6.71, 0.45), (7.04, 11.52, 0.38), (11.74, 13.04, 0.42), (13.04, 14.68, 0.40)],
    "M":  [(4.97, 6.82, 0.45), (7.15, 11.19, 0.38), (11.41, 12.50, 0.5, "tank"), (12.83, 14.68, 0.42)],
    "M4": [(5.86, 7.80, 0.48), (9.90, 10.55, 0.55), (10.95, 14.05, 0.42)],
    "T":  [(6.17, 7.91, 0.50), (11.04, 14.14, 0.45)],
}

def build_mid(kind, panto_at=None):
    M = Mesh()
    panels = [(M0, D_MID[0] - 0.70, [(M0 + 0.40, M0 + 1.12, None)])]
    for (a, b), w in zip(zip(D_MID, D_MID[1:]), wins_between(D_MID)):
        panels.append((a + 0.70, b - 0.70, [w]))
    panels.append((D_MID[-1] + 0.70, M1, [(M1 - 1.12, M1 - 0.40, None)]))
    for s in (-1, 1):
        for d in D_MID: door(M, s, d)
        for a, b, ws in panels: panel(M, s, a, b, ws)
    roof_strip(M, M0, M1)
    floorpan(M, M0, M1)
    end_wall(M, M1, 1); end_wall(M, M0, -1)
    interior(M, M0 + 0.02, M1 - 0.02, [(d, 0.65) for d in D_MID], panels, gang0=True)
    under(M, M0 + 0.15, M1 - 0.15, UNDER[kind], (3.10, 16.90), kind != "T")
    ac_unit(M, 8.77, 12.87)
    roof_box(M, 17.59, 18.02)
    roof_line(M, M0 + 0.1, M1 - 0.1)
    if panto_at is not None:
        panto(M, panto_at, raised=True)
    return M

# front to rear: car 10 (Tc1, KuHa 4050) leads, car 1 (Tc2, KuHa 4550) at the rear. Pantographs on cars 9, 7 and 3, at the end
# nearest car 10 (seen on car 9 in your photos; cars 7 and 3 assumed the same way round).
FORMATION = [
    ("car10_kuha_4050", lambda: build_cab_car("head"), False, CAB_LEN),
    ("car09_deha_4000", lambda: build_mid("M1", 2.78), False, MID_LEN),
    ("car08_deha_4100", lambda: build_mid("M"), False, MID_LEN),
    ("car07_deha_4200", lambda: build_mid("M1", 2.78), False, MID_LEN),
    ("car06_deha_4300", lambda: build_mid("M4"), False, MID_LEN),
    ("car05_saha_4350", lambda: build_mid("T"), False, MID_LEN),
    ("car04_saha_4450", lambda: build_mid("T"), False, MID_LEN),
    ("car03_deha_4400", lambda: build_mid("M1", 2.78), False, MID_LEN),
    ("car02_deha_4500", lambda: build_mid("M"), False, MID_LEN),
    ("car01_kuha_4550", lambda: build_cab_car("tail"), True, CAB_LEN),
]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for name, fn, flip, ln in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name, generator="JP Trains low poly builder (Odakyu 4000)")
        man.append(dict(file=name, flip=flip, gap=0.0, length=ln)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
