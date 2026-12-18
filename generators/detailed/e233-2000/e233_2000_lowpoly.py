"""JR East E233-2000 (Joban Line local trains and the Tokyo Metro Chiyoda Line through service), simplified low poly,
10-car set -> one .glb per car plus formation.json.

Built on the E233-3000 generator (interior, seats, cab desk) and the shared kit, with three changes read off the
K.Y. Chung drawing and the photos and front drawing you sent:
  - the narrow 2,770 mm body for the Chiyoda Line tunnels in place of the wide 2,950 mm body,
  - a new flat cab front with the emergency door on the left as you face it,
  - the door and window layout of the E233-2000 and one emerald stripe below the windows (no stripe above them).
usage: python e233_2000_lowpoly.py OUTDIR"""
import sys, json
import numpy as np
import lowpoly_kit as K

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

# ---------- narrow body: patch the kit before the E233-3000 generator imports it ----------
# half section, read off the drawing: sides upright from 1.55 m to the cantrail at 3.29 m, roof top 3.68 m above the rail
K.HALF = [(1.33, 1.05), (1.37, 1.25), (1.385, 1.55), (1.385, 3.10), (1.385, 3.29), (1.30, 3.47), (1.10, 3.58),
          (0.60, 3.65), (0.0, 3.68)]
# the roof curve, rounded with extra points so it doesn't show corners (18 Dec); the points above are kept
ROOF_TOP = smooth_top(K.HALF[3], K.HALF[4:])
K.HALF = K.HALF[:4] + ROOF_TOP
K.PROF = K.loop(K.HALF)
K.HZ = np.array([z for _, z in K.HALF[:4]]); K.HY = np.array([y for y, _ in K.HALF[:4]])
K.FLAT = 1.385
K.LIN = 1.31
K.FLOOR = 1.13            # floor height 1,130 mm
K.CEIL = [(K.LIN, K.LTOP), (1.14, 3.28), (0.80, 3.40), (0.0, 3.45)]
K.CEIL_LOOP = K.loop(K.CEIL)
K.XSECT = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR), (K.LIN, K.LTOP), (1.14, 3.28), (0.80, 3.40), (0.0, 3.45), (-0.80, 3.40),
           (-1.14, 3.28), (-K.LIN, K.LTOP)]
K.WIN_R = 0.13            # rounder window corners, as on the drawing
K.end_wall.__defaults__ = (K.PROF, "stain")
K.roof_strip.__defaults__ = ("stain", "roof", K.PROF, 3.27)

import e233_3000_lowpoly as B
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, clipz, loft, pw, loop, END0, END1, CARLEN, side_strip, roof_strip,
                         panel, door, end_wall, under, roof_gear, panto, write_glb)
FLAT, LIN, FLOOR = K.FLAT, K.LIN, K.FLOOR

MAT.update({
    "emerald": dict(c=(24, 178, 168), metal=0.0, rough=0.45),   # Joban local / Chiyoda emerald, between your two photos
    "cabgl2":  dict(c=(14, 20, 26), metal=0.3, rough=0.05, alpha=0.74),   # cab glazing: dark, but the cab shows through
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
})

WIN = (1.95, 2.89)                    # side windows
STRIPE = [(1.47, 1.82, "emerald")]    # one stripe below the windows; none above them on this series
MULL = 0.64                           # the big windows' divider sits 64% of the way from the front end (drawing)

def door2000(M, s, d, half=0.65, single=False, opens=True, slide=-1, leaf_win=(1.95, 2.89), wins=None):
    if wins is None:
        wins = [(d - half + 0.11, d + half - 0.11)] if single else [(d - 0.515, d - 0.14), (d + 0.14, d + 0.515)]
    door(M, s, d, half=half, single=single, leaf_win=leaf_win, leaf_bands=STRIPE, wins=wins, opens=opens, slide=slide)

def side_extras(M, s):
    """Side destination display above the middle of the car (drawing: 0.51 m by 0.14 m, centred on the car)."""
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rrect(9.74, 10.26, 3.04, 3.19, 0.03)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.78, 10.22, 3.065, 3.165)])

DOORS = [2.77, 7.59, 12.41, 17.23]     # same on cab and intermediate cars; spacing 4.82 m
def big(x0): return (x0, x0 + 1.90, MULL, WIN[0], WIN[1])
PANES = [(3.47, 6.89, [big(4.23)]), (8.29, 11.71, [big(9.05)]), (13.11, 16.53, [big(13.87)]),
         (17.93, END1, [(18.69, 19.39, None, WIN[0], WIN[1])])]

# ---------- cab front ----------
NOSE = 0.55             # body seam behind the face; the side stripe starts here
B.NOSE = NOSE           # cab ceiling in the E233-3000 cab interior starts here
# xf(z): how far the face sits back from its foremost point, traced from the side view of car 10
XFZ = [(1.05, 0.05), (1.14, 0.045), (1.30, 0.04), (1.47, 0.005), (1.82, 0.0), (2.27, 0.0), (2.64, 0.03), (3.00, 0.08),
       (3.20, 0.12), (3.40, 0.18), (3.50, 0.29), (3.60, 0.47), (3.66, 0.53)]
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
# half widths of the face edge (R0), part way round the corner (R1) and the body at the seam (R2)
R0H = [(1.25, 1.05), (1.29, 1.25), (1.30, 1.47), (1.30, 1.82), (1.30, 2.27), (1.30, 2.64), (1.30, 3.00), (1.30, 3.29),
       (1.24, 3.42), (1.06, 3.52), (0.70, 3.59), (0.0, 3.63)]
R1H = [(1.31, 1.05), (1.355, 1.25), (1.37, 1.47), (1.37, 1.82), (1.37, 2.27), (1.37, 2.64), (1.37, 3.00), (1.37, 3.29),
       (1.33, 3.44), (1.18, 3.54), (0.80, 3.62), (0.0, 3.665)]
R2H = [(1.33, 1.05), (1.37, 1.25), (1.381, 1.47), (1.385, 1.82), (1.385, 2.27), (1.385, 2.64), (1.385, 3.00),
       (1.385, 3.29), (1.30, 3.47), (1.10, 3.58), (0.60, 3.65), (0.0, 3.68)]
# the same rounding round the cab corner; each ring keeps the same number of points, and R2 is the body section
R0H = R0H[:7] + smooth_top(R0H[6], R0H[7:])
R1H = R1H[:7] + smooth_top(R1H[6], R1H[7:])
R2H = R2H[:7] + ROOF_TOP
assert len(R0H) == len(R1H) == len(R2H)
def hw(H, z): return float(np.interp(z, [p[1] for p in H], [p[0] for p in H]))
SKT = 0.66   # top of the skirt
# black panel: 1.24 m half width; the white pillars run straight up beside it until the face outline narrows to
# 1.24 m (3.42 m), so white meets black on one vertical line.  Above that the black runs up over the front edge to
# the grey roof, with no white or brow across the top (your photos, 18 Dec)
PTOP = 3.42
BLK = [(3.30, 1.24), (3.40, 1.20), (3.46, 1.08), (3.50, 0.70), (3.51, 0.0)]   # only its heights are still used
def hb(z): return 1.24 if z <= PTOP + 1e-6 else hw(R0H, z)
X1 = lambda z: xf(z) + 0.12 * (1 - xf(z) / NOSE)
D = 0.03                 # black panel set back into the white pillars
# see-through openings in the black panel, u = metres right of centre as you face the car
WSCR = (-0.45, 1.21, 2.20, 3.07)       # windscreen
DWIN = (-1.16, -0.59, 2.20, 2.85)      # emergency door window
EDOOR = (-1.235, -0.52, 1.16, 3.06)    # emergency door outline
ZS = sorted(set([z for z, _ in XFZ] + [z for _, z in R0H] + [z for z, _ in BLK] +
                [1.16, 1.47, 1.82, 1.98, 2.00, 2.13, 2.20, 2.85, 3.06, 3.07, 3.14, 3.20, 3.34, 3.40]))

def P(u, z, e=0.0): return A(xf(z) + e, -u, z)

def face_rect(m, u0, u1, z0, z1, e):
    """Rectangle on the face, split at every height where the face bends so it lies on the surface."""
    zs = [z0] + [z for z in ZS if z0 + 1e-6 < z < z1 - 1e-6] + [z1]
    for a, b in zip(zs, zs[1:]):
        M_.quad(m, P(u0, a, e), P(u1, a, e), P(u1, b, e), P(u0, b, e))

def split_quad(M, Q, f, mpos, mneg):
    """Cut a quad along the line where f (given at its corners) is 0: mpos where f >= 0, mneg where f <= 0."""
    up, dn = [], []
    for k in range(4):
        a, b, fa, fb = Q[k], Q[(k + 1) % 4], f[k], f[(k + 1) % 4]
        if fa >= -1e-9: up.append(a)
        if fa <= 1e-9: dn.append(a)
        if (fa > 1e-9 and fb < -1e-9) or (fa < -1e-9 and fb > 1e-9):
            c = a + (b - a) * (fa / (fa - fb)); up.append(c); dn.append(c)
    if len(up) >= 3: M.fan(mpos, up)
    if len(dn) >= 3: M.fan(mneg, dn)

def build_cab(M, lights):
    global M_
    M_ = M
    R0, R1, R2 = loop(R0H), loop(R1H), loop(R2H)
    P0 = [A(xf(z), y, z) for y, z in R0]; P1 = [A(X1(z), y, z) for y, z in R1]; P2 = [A(NOSE, y, z) for y, z in R2]
    n = len(P0)
    for i in range(n - 1):   # cab corners: stainless below the stripe height; above it white outside 1.24 m from the
        j = i + 1            # centre line (the pillars, straight up), black (front band) or grey roof (back band) inside
        for k, (Pa, Pb) in enumerate(((P0, P1), (P1, P2))):
            Q = [Pa[i], Pa[j], Pb[j], Pb[i]]
            if min(Pa[i][2], Pa[j][2]) < 1.47 - 1e-6:
                M.quad("lowface", *Q)
            else:
                split_quad(M, Q, [abs(q[1]) - 1.24 for q in Q], "white", "black" if k == 0 else "roof")
    M.quad("dark", A(0.05, -1.30, 1.05), A(NOSE, -1.30, 1.05), A(NOSE, 1.30, 1.05), A(0.05, 1.30, 1.05))
    # face, band by band
    def strip(m, ua, ub, za, zb, e=0.0):
        M.quad(m, P(ua[0], za, e), P(ub[0], za, e), P(ub[1], zb, e), P(ua[1], zb, e))
    holes = [WSCR, DWIN]
    for za, zb in zip(ZS, ZS[1:]):
        if za < 1.05 - 1e-6 or zb > 3.63 + 1e-6: continue
        oa, ob = hw(R0H, za), hw(R0H, zb)
        if zb <= 1.47 + 1e-6:
            strip("lowface", (-oa, -ob), (oa, ob), za, zb)
        elif zb <= 1.82 + 1e-6:   # emerald band between the white pillars
            for sg in (-1, 1): strip("white", (sg * 1.24, sg * 1.24), (sg * oa, sg * ob), za, zb)
            strip("emerald", (-1.24, -1.24), (1.24, 1.24), za, zb)
        elif zb <= 3.51 + 1e-6:   # black panel set back between the pillars, with the windows cut out
            ia, ib = hb(za), hb(zb)
            for sg in (-1, 1):
                if za < PTOP - 1e-6: strip("white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
                M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
            segs = [(-1.0, 1.0)]   # fractions of the panel width are not needed: work in u directly
            cuts = sorted((h[0], h[1]) for h in holes if h[2] <= za + 1e-6 and h[3] >= zb - 1e-6)
            if za >= 3.30:
                strip("black", (-ia, -ib), (ia, ib), za, zb, D)
            else:
                u = -1.24
                for c0, c1 in cuts + [(1.24, 1.24)]:
                    if c0 > u + 1e-6: strip("black", (u, u), (c0, c0), za, zb, D)
                    u = max(u, c1)
        else:   # dark top of the face, under the roof (head-on photo)
            strip("black", (-oa, -ob), (oa, ob), za, zb)
    # small lip where the set-back black panel meets the flush black top
    M.quad("black", P(-hw(R0H, 3.51), 3.51), P(hw(R0H, 3.51), 3.51), P(hw(R0H, 3.51), 3.51, D), P(-hw(R0H, 3.51), 3.51, D))
    # step along the foot of the black panel, at the top of the emerald band
    M.quad("black", P(-1.24, 1.82), P(1.24, 1.82), P(1.24, 1.82, D), P(-1.24, 1.82, D))
    # window reveals and glass (cab shows through)
    for u0, u1, z0, z1 in holes:
        ring = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
        for (a0, b0), (a1, b1) in zip(ring, ring[1:] + ring[:1]):
            M.quad("black", P(a0, b0, D), P(a1, b1, D), P(a1, b1, D + 0.05), P(a0, b0, D + 0.05))
        face_rect("cabgl2", u0, u1, z0, z1, D + 0.02)
    # emergency door: outline, a black box above its window, the train number display below it
    lw = 0.012
    u0, u1, z0, z1 = EDOOR
    for uu in (u0, u1):
        face_rect("dark", uu - lw / 2, uu + lw / 2, z0, 1.47, -0.003)
        face_rect("dark", uu - lw / 2, uu + lw / 2, 1.47, 1.82, -0.003)
        face_rect("dark", uu - lw / 2, uu + lw / 2, 1.82, z1, D - 0.003)
    face_rect("dark", u0, u1, z1 - lw, z1, D - 0.003)
    face_rect("dark", u0, u1, z0, z0 + lw, -0.003)
    face_rect("dark", -1.13, -0.62, 1.98, 2.13, D - 0.003)
    face_rect("lcd", -1.10, -0.65, 2.00, 2.11, D - 0.005)
    face_rect("dark", -0.50, 1.22, 1.995, 2.005, D - 0.003)    # line along the black band under the windscreen
    # destination display and red tail lamps either side, in the band above the windscreen
    face_rect("dark", -0.79, 0.78, 3.14, 3.40, D - 0.003)
    face_rect("led_o", -0.52, 0.53, 3.17, 3.37, D - 0.006)
    for sg in (-1, 1):
        face_rect("tail" if lights == "tail" else "tailoff", sg * 0.62, sg * 0.745, 3.20, 3.34, D - 0.006)
    # headlight housings in the emerald band, with the lamps in them (front drawing)
    for sg in (-1, 1):
        hous = [(1.24, 1.52), (0.67, 1.52), (0.74, 1.79), (1.24, 1.79)]
        M.holes("black", [(sg * u, v) for u, v in hous][::sg], [], lambda u, v: P(u, v, -0.003))
        M.holes("dark", [(sg * u, v) for u, v in rrect(0.77, 1.05, 1.555, 1.745, 0.04)][::sg], [], lambda u, v: P(u, v, -0.005))
        M.holes("head" if lights == "head" else "headoff", [(sg * u, v) for u, v in rrect(0.80, 1.01, 1.58, 1.71, 0.03)][::sg], [],
                lambda u, v: P(u, v, -0.007))
    # windscreen wipers (dark bars behind the glass)
    e = D + 0.015
    for (a0, b0), (a1, b1) in (((0.10, 2.32), (0.75, 2.32)), ((0.40, 2.32), (0.98, 2.22)), ((1.00, 2.24), (1.18, 2.98))):
        M.bar("dark", P(a0, b0, e), P(a1, b1, e), 0.03, 0.015)
    # bumper: silver, full width, standing 3.5 cm in front of the face, dark posts near the ends
    bump = [(-1.40, 1.14), (1.40, 1.14), (1.40, 0.96), (1.36, 0.90), (-1.36, 0.90), (-1.40, 0.96)]
    loft(M, "lowface", bump, lambda z: -0.035, lambda z: 0.55)
    for sg in (-1, 1):
        M.box("equip", -0.045, 0.0, sg * 1.19, sg * 1.31, 0.90, 1.12)
    # black under-front with the coupler cover rising into the bumper
    M.box("black", 0.0, 0.62, -1.30, 1.30, SKT, 0.90)
    hump = [(-0.53, 0.895), (0.53, 0.895), (0.47, 1.12), (-0.47, 1.12)]
    loft(M, "black", hump, lambda z: -0.045, lambda z: 0.20)
    M.box("coupler", -0.27, -0.08, -0.15, 0.15, 0.74, 1.02)      # coupler head
    M.box("dark", -0.08, 0.40, -0.07, 0.07, 0.83, 0.93, faces="top")
    for sg in (-1, 1): M.box("dark", -0.16, 0.0, sg * 0.20, sg * 0.26, 0.76, 0.90)   # air hoses
    # skirt: a stainless plate (5 cm) leaning forward at the foot, with a V-shaped centre opening and chamfered lower
    # corners; only its outer edge wraps back along the sides.  Slimmed on 18 Dec from a solid white block after the
    # overlay on the three-quarter photo (top lowered from 0.70 to 0.66 m).
    sk = [(0.72, SKT), (0.36, 0.46), (0.35, 0.18), (1.12, 0.18), (1.31, 0.38), (1.31, SKT)]
    fxs = pw([(0.18, -0.06), (0.25, -0.07), (0.46, -0.03), (SKT, 0.08)])
    T = 0.05
    zc = 0.18 + (1.19 - 1.12) / (1.31 - 1.12) * (0.38 - 0.18)
    outer = [(1.19, SKT), (1.19, zc), (1.31, 0.38), (1.31, SKT)]
    bxs = pw([(0.18, 0.62), (0.58, 0.95), (0.70, 0.95)])
    for sg in (-1, 1):
        loft(M, "lowface", sk, fxs, lambda z: fxs(z) + T, s=sg, kinks=(0.25, 0.46))
        loft(M, "lowface", outer, lambda z: fxs(z) + T, bxs, s=sg, kinks=(0.46, 0.58))
    M.box("equip", 0.10, 0.30, -0.36, 0.36, 0.18, 0.50, faces="top")   # recessed plate seen through the opening
    # "=" marks and the small black box above them, on the right of the skirt as you face the car
    for v0, v1 in ((0.505, 0.525), (0.545, 0.565)):
        M.fan("black", [A(fxs(v) - 0.006, -u, v) for u, v in rect(0.79, 1.03, v0, v1)])
    M.box("black", fxs(0.63) - 0.01, 0.30, -1.20, -0.99, 0.60, SKT - 0.005)

# ---------- cars ----------
def body_sides(M, s, x_start, cab):
    if cab:
        door2000(M, s, 1.07, half=0.31, single=True, opens=False, leaf_win=(2.07, 2.92))   # crew door
        panes = [(NOSE, 0.71, []), (1.43, 2.07, [])] + PANES
    else:
        panes = [(END0, 2.07, [(0.61, 1.31, None, WIN[0], WIN[1])])] + PANES
    for d in DOORS: door2000(M, s, d)
    for a, b, w in panes: panel(M, s, a, b, w, WIN, bands=STRIPE)
    side_extras(M, s)
    return panes

def roof(M, cab, pantos):
    roof_gear(M, cab, ac=(8.74, 12.86) if cab else (7.12, 11.21))
    for px, raised in pantos: panto(M, px, raised=raised)

XP = 1.72      # cab back wall
def build_cab_car(lights):
    M = Mesh()
    for s in (-1, 1): panes = body_sides(M, s, NOSE, True)
    roof_strip(M, NOSE, END1)
    M.quad("dark", A(0.05, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(0.05, 1.30, 1.05))
    end_wall(M, END1, 1)
    B.interior(M, XP + 0.02, DOORS, {(a, b): w for a, b, w in panes[1:]}, True)
    build_cab(M, lights)
    B.cab_interior(M, XP)
    under(M, "Tc", 0.6)
    roof(M, True, [])
    return M

def build_mid(ctype, pantos=()):
    M = Mesh()
    for s in (-1, 1): panes = body_sides(M, s, END0, False)
    roof_strip(M, END0, END1)
    M.quad("dark", A(END0, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(END0, 1.30, 1.05))
    end_wall(M, END1, 1); end_wall(M, END0, -1)
    B.interior(M, END0 + 0.02, DOORS, {(a, b): w for a, b, w in panes}, False)
    under(M, ctype)
    roof(M, False, pantos)
    return M

# front to rear: car 10 (Toride / Ayase end) to car 1 (Yoyogi-Uehara end), from the Wikipedia formation table.
# Pantographs: one on each MoHa E233; car 6 carries a second one at its Toride end, kept folded (spare).
PAN = 17.35
FORMATION = [
    ("car10_kuha_e233_2000", lambda: build_cab_car("head"), False),
    ("car09_moha_e233_2400", lambda: build_mid("M", [(PAN, True)]), False),
    ("car08_moha_e232_2400", lambda: build_mid("Mp"), False),
    ("car07_saha_e233_2200", lambda: build_mid("T"), False),
    ("car06_moha_e233_2000", lambda: build_mid("M", [(PAN, True), (2.65, False)]), False),
    ("car05_moha_e232_2000", lambda: build_mid("Mp"), False),
    ("car04_saha_e233_2000", lambda: build_mid("T"), False),
    ("car03_moha_e233_2200", lambda: build_mid("M", [(PAN, True)]), False),
    ("car02_moha_e232_2200", lambda: build_mid("Mp"), False),
    ("car01_kuha_e232_2000", lambda: build_cab_car("tail"), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; man = []
    only = sys.argv[2:]
    for name, fn, flip in FORMATION:
        if only and not any(name.startswith(o) for o in only): continue
        n = write_glb(fn(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.0)); print(name, n, "tris")
    if not only: json.dump(man, open(f"{OUT}/formation.json", "w"))
