"""JR East E233-0 (Chuo Rapid Line, orange vermilion), simplified low poly, 12-car set with the two Green cars
-> one .glb per car plus formation.json.

Built on the E233-3000 generator (same wide body, doors, windows, cab shell, interior, Green cars, bogies and roof
gear), with the Chuo Line livery and front read off photos:
  - one orange vermilion band below the windows and one above them on every car and across the door leaves,
  - on the cab front the orange is only on the corner pillars (continuing the side band round the corner); the
    band across the middle of the face is silver, with no stripe on the black glazed panel,
  - a wide front destination display between the headlights (train type and destination together), and no train
    number display on the lower panel,
  - Green cars (SaRo E233-0 and SaRo E232-0, cars 4 and 5) laid out from the drawing: double doors, big deck windows,
    a band below the windows at each end and one wide band between the two decks.
usage: python e233_0_lowpoly.py OUTDIR [car prefix ...]"""
import sys, os, json
import numpy as np
import e233_3000_lowpoly as B
import lowpoly_kit as K
from lowpoly_kit import MAT, A, bogie, rect, rrect, clipz, loft, pw, loop, write_glb, side_strip, FLAT, END0, END1

ORANGE = dict(c=(240, 110, 40), metal=0.0, rough=0.45)   # Chuo Line orange vermilion, from the photos
MAT["orange"] = dict(ORANGE); MAT["sgreen"] = dict(ORANGE)

# ---------- side stripes (one colour; kept on the two materials the E233-3000 uses for its two stripes) ----------
B.STRIPES = [(1.44, 1.68, "sgreen"), (1.68, 1.78, "orange")]
B.BANDS = B.STRIPES + [(3.07, 3.24, "sgreen")]
B.TOP = [(3.07, 3.24, "sgreen")]

# ---------- cab front ----------
ZB0, ZB1 = 1.44, 1.78          # orange on the corner pillars, the height of the side band

# the corner rings, split at every height where the face strips, the face's setback or the orange band change
# (the E233-5000 fix of 20 December, so no slit opens at the top corners), with the orange band levels added
ZS = set([z for _, z in B.R0H] + [z for z, _ in B.BLK] + [z for z, _ in B.XFZ] + [1.24, 1.43, ZB0, 1.68, ZB1, B.WS[0], B.WS[1], 3.27])
ZS = [z for z in ZS if 1.05 < z < 3.585]
R0H, R1H, R2H = B.split_same((B.R0H, B.R1H, B.R2H), ZS)
assert len(R0H) == len(R1H) == len(R2H)
xf, X1, NOSE, hw, panel_w, hb, BLK, WS = B.xf, B.X1, B.NOSE, B.hw, B.panel_w, B.hb, B.BLK, B.WS
DEST = (-0.765, 0.765, 3.205, 3.435)   # front destination display, measured on the head-on photo
HEAD_U, TAIL_U = 0.92, 1.08

def build_cab(M, lights):
    R0, R1, R2 = loop(R0H), loop(R1H), loop(R2H)
    P0 = [A(xf(z), y, z) for y, z in R0]; P1 = [A(X1(z), y, z) for y, z in R1]; P2 = [A(NOSE, y, z) for y, z in R2]
    n = len(P0)
    for i in range(n):   # cab corners: orange between ZB0 and ZB1, joining the side band and the pillar
        j = (i + 1) % n
        for Pa, Pb in ((P0, P1), (P1, P2)):
            zmin = min(Pa[i][2], Pa[j][2]); zmax = max(Pa[i][2], Pa[j][2])
            if zmin >= 3.42: m = "cap"
            elif zmin >= ZB0 - 1e-6 and zmax <= ZB1 + 1e-6: m = "orange"
            elif zmin >= ZB1 - 1e-6: m = "white"
            else: m = "lowface"
            B.quad_nd(M, m, Pa[i], Pa[j], Pb[j], Pb[i])
    M.holes("lowface", [(-1.38, 1.05), (1.38, 1.05), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(NOSE, u, v))
    D = 0.05
    Z = sorted(set([z for _, z in R0H] + [z for z, _ in BLK] + [z for z, _ in B.XFZ if 1.05 < z < 3.585] + [1.24, 1.43, ZB0, ZB1, WS[0], WS[1], 3.27]))
    P = lambda y, z, e=0.0: A(xf(z) + e, y, z)
    def strip(m, ya, yb, za, zb, e=0.0):
        M.quad(m, P(ya[0], za, e), P(yb[0], za, e), P(yb[1], zb, e), P(ya[1], zb, e))
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        if zb <= ZB0:
            strip("lowface", (-oa, -ob), (oa, ob), za, zb)
        elif zb <= ZB1:   # orange pillars either side, silver across the middle (no band on the face itself)
            ia, ib = panel_w(za), panel_w(zb)
            for sg in (-1, 1): strip("orange", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
            strip("white", (-ia, -ib), (ia, ib), za, zb)
        elif zb <= 3.52:   # white pillars and light grey cap round the recessed black glazed area
            ia, ib = hb(za), hb(zb)
            for sg in (-1, 1):
                strip("cap" if za >= 3.38 else "white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
                M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
            strip("cabgl", (-ia, -ib), (ia, ib), za, zb, D)
            if za >= WS[1] or zb <= WS[0]:
                strip("black", (-ia, -ib), (ia, ib), za, zb, D + 0.05)
        else:
            strip("cap", (-oa, -ob), (oa, ob), za, zb)
    # close the 5 mm step where the painted side bands start at the cab seam, so no light line shows there
    for sg in (-1, 1):
        for z0, z1, _ in B.BANDS:
            zs = [z0] + [z for z in K.HZ if z0 + 1e-6 < z < z1 - 1e-6] + [z1]
            for a, b in zip(zs, zs[1:]):
                M.quad("orange", A(NOSE, sg * K.oy(a), a), A(NOSE, sg * (K.oy(a) + 0.006), a),
                       A(NOSE, sg * (K.oy(b) + 0.006), b), A(NOSE, sg * K.oy(b), b))
    w0 = panel_w(ZB1)
    M.quad("black", P(-w0, ZB1), P(w0, ZB1), P(w0, ZB1, D), P(-w0, ZB1, D))
    front = lambda u, v: P(u, v, D - 0.006)     # just in front of the glass
    ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for sg in (-1, 1):
        # headlight set straight into the black glazed band; the small tail lamp just outside it (position not checked)
        M.fan("head" if lights == "head" else "headoff", [front(sg * HEAD_U + 0.07 * np.cos(t), 3.32 + 0.07 * np.sin(t)) for t in ang])
        M.fan("tail" if lights == "tail" else "tailoff", [front(sg * TAIL_U + 0.04 * np.cos(t), 3.32 + 0.04 * np.sin(t)) for t in ang[::2]])
    # wide destination display between the headlights (train type and destination in one display, as on the 201 series)
    u0, u1, v0, v1 = DEST
    M.fan("black", [P(u, v, D - 0.004) for u, v in rect(u0, u1, v0, v1)])
    M.fan("led_o", [P(u, v, D - 0.008) for u, v in rect(u0 + 0.04, u1 - 0.04, v0 + 0.02, v1 - 0.02)])
    # windscreen wipers, read off the front view (u = metres right of centre as you face the car)
    e = D - 0.015
    for (a0, b0), (a1, b1) in (((-0.78, 2.35), (-0.10, 2.35)), ((-0.05, 2.35), (0.58, 2.35)),
                               ((-0.47, 2.35), (0.23, 2.08)), ((0.03, 2.35), (0.84, 2.08)), ((0.88, 2.08), (1.23, 2.97))):
        M.bar("dark", P(-a0, b0, e), P(-a1, b1, e), 0.03, 0.015)
    # bumper, under-front, coupler and skirt: as on the E233-3000
    bump = [(-1.40, 1.20), (1.40, 1.20), (1.38, 1.04), (1.33, 0.97), (-1.33, 0.97), (-1.38, 1.04)]
    bfx = pw([(0.97, 0.0), (1.08, -0.085), (1.20, -0.085)])
    loft(M, "lowface", clipz(bump, 1.08, None), bfx, lambda z: 0.55, kinks=())
    loft(M, "leaf", clipz(bump, None, 1.08), bfx, lambda z: 0.55, kinks=())
    M.box("black", 0.0, 0.62, -1.29, 1.29, 0.70, 0.97)
    hump = [(-0.50, 0.96), (0.50, 0.96), (0.42, 1.07), (0.33, 1.12), (-0.33, 1.12), (-0.42, 1.07)]
    loft(M, "black", hump, lambda z: -0.10, lambda z: 0.20)
    M.box("coupler", -0.27, -0.08, -0.15, 0.15, 0.74, 1.02)
    M.box("dark", -0.08, 0.40, -0.07, 0.07, 0.83, 0.93, faces="top")
    for sg in (-1, 1): M.box("dark", -0.16, 0.0, sg * 0.20, sg * 0.26, 0.76, 0.90)
    sk = [(0.69, 0.70), (0.47, 0.51), (0.36, 0.38), (0.33, 0.16), (1.05, 0.16), (1.28, 0.37), (1.28, 0.70)]
    fxs = pw([(0.16, -0.05), (0.22, -0.09), (0.46, -0.08), (0.70, 0.15)])
    bxs = pw([(0.16, 0.65), (0.58, 0.95), (0.70, 0.95)])
    for sg in (-1, 1):
        loft(M, "white", sk, fxs, lambda z: 0.35, s=sg, kinks=(0.22, 0.46))
        loft(M, "white", clipz(sk, None, 0.52), lambda z: 0.35, lambda z: 0.62, s=sg)
        loft(M, "white", clipz(sk, 0.20, None), lambda z: 0.62, bxs, s=sg, kinks=(0.58,))
    M.box("coupler", 0.08, 0.30, -0.36, 0.36, 0.16, 0.48, faces="top")
    for v0_, v1_ in ((0.492, 0.523), (0.555, 0.585)):
        M.fan("black", [A(fxs(v) - 0.006, -u, v) for u, v in rect(0.80, 1.03, v0_, v1_)])
    M.box("black", fxs(0.72) - 0.02, 0.30, -1.03, -0.92, 0.65, 0.72)

B.build_cab = build_cab

# ---------- Green cars (SaRo E233-0 and SaRo E232-0) ----------
# Laid out from your K.Y. Chung drawing (cars 4 and 5), which differs from the E233-3000 Green car: double doors, a
# taller flat side up to 3.62 m, five big upper deck windows, four big lower windows and a short fifth, and the side
# destination display in the top band of the end section. The drawing's Green car body is about 2% longer than the
# other cars; its lengths are scaled to the 19.7 m body used here so the car still fits the 20 m car spacing.
from lowpoly_kit import Mesh, LIN, FLOOR, WIN_R, CARLEN, end_wall, bogie
GH = [(1.475, 3.62), (1.44, 3.78), (1.32, 3.93), (1.05, 4.04), (0.55, 4.10), (0.0, 4.12)]
GTOP = [(-y, z) for y, z in GH] + [(y, z) for y, z in reversed(GH[:-1])]
XL0, XL1 = 4.45, 15.55            # where the body drops down to the lowered floor between the bogies
DA, DB = 3.60, 16.40              # double doors
UPPER = [(5.37, 7.09), (7.25, 8.97), (9.14, 10.86), (11.03, 12.75), (12.92, 14.64)]
LOWER = [(5.37, 7.09), (7.25, 8.97), (9.14, 10.86), (11.03, 12.75), (12.92, 13.69)]
UPZ, LOZ = (2.70, 3.58), (0.99, 1.87)
GBAND = (1.98, 2.58)              # orange between the decks
RIGHT_W = [(17.31, 17.80), (17.89, 18.72)]
LEFT_W = {"saro_e233": [], "saro_e232": [(1.36, 2.22), (2.31, 2.80)]}
GDISP = (18.55, 19.00)            # side destination display, end section top band

def build_green(kind="saro_e232", toilet=False):
    M = Mesh()
    ends = [(END0, DA - 0.70, LEFT_W[kind]), (DB + 0.70, END1, RIGHT_W)]
    for s in (-1, 1):
        y = s * FLAT
        f = lambda u, v, y=y: A(u, y, v)
        for a, b, ws in ends:
            side_strip(M, "stain", s, a, b, 1.05, 1.55)
            holes = [rrect(w0, w1, B.WIN[0], B.WIN[1], WIN_R) for w0, w1 in ws]
            M.holes("stain", [(a, 1.55), (b, 1.55), (b, GH[0][1]), (a, GH[0][1])], holes, f)
            for h in holes:
                M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            for z0, z1, m in B.BANDS: side_strip(M, m, s, a, b, z0, z1, off=0.005)
        for d in (DA, DB):
            B.door233(M, s, d)
            M.quad("stain", A(d - 0.70, y, 3.10), A(d + 0.70, y, 3.10), A(d + 0.70, y, GH[0][1]), A(d - 0.70, y, GH[0][1]))
            for z0, z1, m in B.TOP: side_strip(M, m, s, d - 0.70, d + 0.70, z0, z1, off=0.005)
        a, b = DA + 0.70, DB - 0.70
        hl = [rrect(w0, w1, LOZ[0], LOZ[1], 0.12) for w0, w1 in LOWER] + [rrect(w0, w1, UPZ[0], UPZ[1], 0.12) for w0, w1 in UPPER]
        outline = [(a, 1.05), (XL0, 1.05), (XL0 + 0.35, 0.49), (XL1 - 0.35, 0.49), (XL1, 1.05), (b, 1.05), (b, GH[0][1]), (a, GH[0][1])]
        M.holes("stain", outline, hl, f)
        for h in hl:
            M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        yo = s * (FLAT + 0.005)
        M.quad("orange", A(a, yo, GBAND[0]), A(b, yo, GBAND[0]), A(b, yo, GBAND[1]), A(a, yo, GBAND[1]))
        # dark grey skirt along the lowered part, below the lower deck windows (drawing and photo)
        e = 0.35 * (1.05 - 0.85) / (1.05 - 0.49)
        M.fan("dark", [A(XL0 + e, yo, 0.85), A(XL1 - e, yo, 0.85), A(XL1 - 0.35, yo, 0.49), A(XL0 + 0.35, yo, 0.49)])
        x0, x1 = GDISP; yd = s * (FLAT + 0.008)
        M.fan("black", [A(u, yd, v) for u, v in rect(x0, x1, 3.04, 3.27)])
        M.fan("led_o", [A(u, yd + s * 0.003, v) for u, v in rect(x0 + 0.04, x1 - 0.04, 3.07, 3.24)])
    M.quad("dark", A(END0, -1.30, 1.05), A(XL0, -1.30, 1.05), A(XL0, 1.30, 1.05), A(END0, 1.30, 1.05))
    M.quad("dark", A(XL1, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XL1, 1.30, 1.05))
    M.quad("dark", A(XL0 + 0.35, -FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49), A(XL1 - 0.35, FLAT, 0.49), A(XL0 + 0.35, FLAT, 0.49))
    M.quad("stain", A(XL0, -FLAT, 1.05), A(XL0, FLAT, 1.05), A(XL0 + 0.35, FLAT, 0.49), A(XL0 + 0.35, -FLAT, 0.49))
    M.quad("stain", A(XL1, -FLAT, 1.05), A(XL1, FLAT, 1.05), A(XL1 - 0.35, FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.8 else "stain", A(END0, y0, z0), A(END1, y0, z0), A(END1, y1, z1), A(END0, y1, z1))
    gprof = [(-1.30, 1.05), (-1.42, 1.30), (-1.475, 1.55)] + GTOP + [(1.475, 1.55), (1.42, 1.30), (1.30, 1.05)]
    end_wall(M, END0, -1, prof=gprof); end_wall(M, END1, 1, prof=gprof)
    for xa_, xb_ in ((0.5, 1.9), (18.1, 19.5)):   # air conditioning over each end section
        M.box("ac", xa_, xb_, -0.85, 0.85, 4.10, 4.24, faces="top"); M.quad("grille", A(xa_ + 0.1, -0.7, 4.245), A(xb_ - 0.1, -0.7, 4.245), A(xb_ - 0.1, 0.7, 4.245), A(xa_ + 0.1, 0.7, 4.245))
    # interior: two decks in the middle, single deck over the bogies
    LF, UF = 0.62, 2.30
    M.quad("floor", A(XL0 + 0.35, -1.34, LF), A(XL1 - 0.35, -1.34, LF), A(XL1 - 0.35, 1.34, LF), A(XL0 + 0.35, 1.34, LF))
    M.box("floor", XL0 + 0.6, XL1 - 0.6, -LIN, LIN, UF - 0.12, UF)
    for xa_, xb_ in ((END0, XL0 + 0.35), (XL1 - 0.35, END1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("ceiling", A(END0, y0 * 0.95, z0 - 0.08), A(END1, y0 * 0.95, z0 - 0.08), A(END1, y1 * 0.95, z1 - 0.08), A(END0, y1 * 0.95, z1 - 0.08))
    allw = [w for _, _, ws in ends for w in ws]
    for s in (-1, 1):
        y = s * LIN
        M.holes("lining", [(END0, FLOOR), (XL0, FLOOR), (XL0 + 0.35, LF), (XL1 - 0.35, LF), (XL1, FLOOR), (END1, FLOOR), (END1, 3.55), (END0, 3.55)],
                [rrect(w0, w1, B.WIN[0], B.WIN[1], WIN_R) for w0, w1 in allw] + hl + [rect(d - 0.65, d + 0.65, FLOOR + 0.01, 2.95) for d in (DA, DB)],
                lambda u, v, y=y: A(u, y, v))
        rows = [(x, LF) for x in np.arange(XL0 + 0.75, XL1 - 1.2, 0.97)] + [(x, UF) for x in np.arange(XL0 + 0.85, XL1 - 1.1, 0.97)] + \
               [(x, FLOOR) for x in list(np.arange(END0 + 0.9, DA - 0.9, 0.97)) + list(np.arange(DB + 0.95, END1 - 0.75, 0.97))]
        for x, fl in rows:   # one block per pair of seats (2+2 layout)
            if toilet and fl == FLOOR and x < DA: continue
            M.box("gseat", x, x + 0.50, s * 0.32, s * 1.26, fl + 0.10, fl + 0.44, faces="top")
            M.box("gseat", x + 0.48, x + 0.60, s * 0.32, s * 1.26, fl + 0.44, fl + 1.12, faces="top")
    for fl, zc in ((LF, UF - 0.14), (UF, 3.95)):
        for s in (-1, 1):
            M.quad("lightstrip", A(XL0 + 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.45, zc - 0.01), A(XL0 + 0.6, s * 0.45, zc - 0.01))
    if toilet:   # the end with no windows on the drawing (car 4): toilet room
        M.box("toilet", END0 + 0.05, DA - 0.75, -(LIN - 0.08), LIN * 0.2, FLOOR, 1.30)
        M.box("toilet", END0 + 0.05, DA - 0.75, -LIN, LIN * 0.2, 1.30, 3.2)
    M.box("black", 0.6, XL0, -1.18, 1.18, 0.98, 1.05); M.box("black", XL1, 19.6, -1.18, 1.18, 0.98, 1.05)
    M.box("equip", 0.9, 1.9, -1.1, 1.1, 0.62, 0.98); M.box("equip2", 18.2, 19.2, -1.1, 1.1, 0.62, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, False)
    return M

# ---------- interior pieces that poked through the lower body ----------
# The seat bases, seat end screens and toilet room of the E233-1000/3000 reach the inside face of the wall (1.39 m out)
# right down to the floor, where the lower body has already curved in (1.355 m at floor height), so a light strip
# showed along the bottom of the sides. Here they step in below 1.30 m.
from lowpoly_kit import LIN as _LIN, FLOOR as _FLOOR
def bench(M, s, a, b, seat="seat"):
    M.box("seatbase", a, b, s * (_LIN - 0.44), s * (_LIN - 0.08), _FLOOR, 1.30, faces="top")
    M.box("seatbase", a, b, s * (_LIN - 0.44), s * (_LIN - 0.01), 1.30, 1.50, faces="top")
    M.box(seat, a, b, s * (_LIN - 0.52), s * (_LIN - 0.01), 1.50, 1.62, faces="top")
    M.box(seat, a, b, s * (_LIN - 0.10), s * (_LIN - 0.01), 1.62, 2.06, faces="top")
def screen(M, s, x, sg):
    M.box("seatbase", x - sg * 0.04, x, s * (_LIN - 0.58), s * (_LIN - 0.08), _FLOOR + 0.05, 1.30)
    M.box("seatbase", x - sg * 0.04, x, s * (_LIN - 0.58), s * (_LIN - 0.01), 1.30, 2.30)
B.bench, B.screen = bench, screen
_interior = B.interior
def interior(M, x0, doors, wins, cab, semi=False, toilet=False):
    if not toilet: return _interior(M, x0, doors, wins, cab, semi, False)
    box = M.box
    def stepped(m, x0_, x1_, y0, y1, z0, z1, **kw):   # the toilet room, stepped in below 1.30 m
        if m == "toilet" and z0 < 1.30:
            box(m, x0_, x1_, -(_LIN - 0.08), y1, z0, 1.30, **kw); box(m, x0_, x1_, y0, y1, 1.30, z1, **kw)
        else: box(m, x0_, x1_, y0, y1, z0, z1, **kw)
    M.box = stepped
    try: _interior(M, x0, doors, wins, cab, semi, True)
    finally: del M.box
B.interior = interior

# ---------- underfloor ----------
# Equipment boxes between the bogies read off your drawing (tools/e233_0_underfloor_from_drawing.py), as (x0, x1,
# bottom height), x = 0 at the car's front end in the model. The drawing shows cars 1, 2, 3, 6 and 7; the cars it does
# not show take the layout of a drawn car of the same type: car 12 like car 1, cars 8 and 11 like car 3, car 10 like
# car 7 and car 9 like car 6. The Green cars keep their own underframe.
UNDER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "e233_0_underfloor.json")))
UNDER.update(car12=UNDER["car01"], car11=UNDER["car03"], car08=UNDER["car03"], car10=UNDER["car07"], car09=UNDER["car06"])

def under_from(car):
    """Stands in for the kit's under(): the black underframe slab, the boxes read off the drawing, and the bogies."""
    def under(M, ctype, x0=0.4):
        for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
        for i, (a, b, z) in enumerate(UNDER[car]):
            M.box("equip" if i % 2 == 0 else "equip2", a, b, -1.16, 1.16, z, 0.98)
        for bc in (3.1, 16.9): bogie(M, bc, ctype in ("M", "Mp"))
    return under

def car(name, fn):
    """Builds one car with its own underfloor layout (the Green cars build their own)."""
    def build():
        if name.split("_")[0] in UNDER: B.under = under_from(name.split("_")[0])
        return fn()
    return build

# ---------- formation ----------
# pantographs read off your drawing (car 2 has one near each end, car 7 one at the Takao end): 2.75 m and 17.25 m
PAN0, PAN1 = 2.75, 17.25
# front to rear: car 12 (Takao end) to car 1 (Tokyo end). 12-car T set after the Green cars were added (cars 4 and 5),
# from the Wikipedia formation tables and your drawing (cars 1 to 7). Pantographs: two on MoHa E233 (the second carried
# folded, as the spare), one each on MoHa E233-200 and E233-400. Toilets: car 4 (SaRo E233) and car 6 (SaHa E233-500); see the README.
FORMATION = [
    ("car12_kuha_e232_0", lambda: B.build_cab_car("head", False, False), False),
    ("car11_moha_e232_400", lambda: B.build_mid("Mp"), False),
    ("car10_moha_e233_400", lambda: B.build_mid("M", (PAN0,)), False),
    ("car09_saha_e233_0", lambda: B.build_mid("T"), False),
    ("car08_moha_e232_200", lambda: B.build_mid("Mp"), False),
    ("car07_moha_e233_200", lambda: B.build_mid("M", (PAN0,)), False),
    ("car06_saha_e233_500", lambda: B.build_mid("T", (), False, True), False),
    ("car05_saro_e232_0", lambda: build_green("saro_e232", False), False),
    ("car04_saro_e233_0", lambda: build_green("saro_e233", True), False),
    ("car03_moha_e232_0", lambda: B.build_mid("Mp"), False),
    ("car02_moha_e233_0", lambda: B.build_mid("M", (PAN0, PAN1)), False),
    ("car01_kuha_e233_0", lambda: B.build_cab_car("tail", False, False), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; only = sys.argv[2:]; man = []
    for name, fn, flip in FORMATION:
        if only and not any(name.startswith(o) for o in only): continue
        n = write_glb(car(name, fn)(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.0)); print(name, n, "tris")
    if not only: json.dump(man, open(f"{OUT}/formation.json", "w"))
