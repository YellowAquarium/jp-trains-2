"""JR East E231-1000 (Tokaido / Utsunomiya / Takasaki lines, Shonan livery), simplified low poly, 15-car set
(Kozu 10-car K set + 5-car S set) -> one .glb per car plus formation.json.
usage: python e231_1000_lowpoly.py OUTDIR

Built from the E231-500 / E231-0 generators (same wide body, doors, windows and detail level) and the E233-3000
generator (double-deck Green cars, semi cross seating). From the user's side drawing (K.Y. Chung, Nanyue Express):
- the cab car's door and window layout is the E233-3000 cab car's (crew door at 1.78 m, first doorway at 3.82 m,
  a short panel with one small window after it), because the E231-1000 cab is longer than the E231-0 cab;
- Shonan stripes: green 1.40 to 1.60 m with orange 1.60 to 1.73 m above it, below the windows; a green band
  2.99 to 3.18 m above the windows; the crew door leaf is green; the passenger door leaves are plain;
- cab front: the E231-0 suburban face, with the headlights moved up into the top corners of the glazed area and only
  the tail lamps in the black lamp band under the stripe.
The drawing shows the cars with car 1 (Numazu / Ito end) on the left; in the models x = 0 is the front (Tokyo / Ueno
end, car 15 leading), so the drawing is mirrored when it is read across onto the Green cars and the pantograph cars.
"""
import sys, json
import numpy as np
import e231_500_lowpoly as B
import e231_0_lowpoly as Z           # suburban cab helpers (face outline splitting, rounded shapes)
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, HALF, PROF, FLAT, FLOOR, LIN, END0, END1, CARLEN,
                         CEIL_LOOP, XSECT, DI, side_strip, roof_strip, panel, door, end_wall, lining, shell_interior, bench,
                         screen, under, roof_gear, panto, bogie, write_glb)

MAT.update({
    "orange": dict(c=(245, 150, 38), metal=0.0, rough=0.45),   # Shonan orange (as the E233-3000, sampled from a photo)
    "sgreen": dict(c=(22, 168, 90), metal=0.0, rough=0.45),    # Shonan green
    "gseat":  dict(c=(70, 78, 92), metal=0.0, rough=0.85),
    "toilet": dict(c=(222, 222, 216), metal=0.0, rough=0.5),
    "cabgl":  dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.80),   # dark cab glazing, as in the photos
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),            # HID lamp lens, unlit
})

WIN = B.WIN                                            # side windows 1.86 to 2.85 m
STRIPES = [(1.40, 1.60, "sgreen"), (1.60, 1.73, "orange")]
TOP = [(2.99, 3.18, "sgreen")]
BANDS = STRIPES

def cantrail(M, s, a, b):
    y = s * (FLAT + 0.005)
    for z0, z1, m in TOP:
        M.quad(m, A(a, y, z0), A(b, y, z0), A(b, y, z1), A(a, y, z1))

def side_panel(M, s, a, b, wins, mat="stain"):
    panel(M, s, a, b, wins, WIN, mat=mat, bands=BANDS); cantrail(M, s, a, b)

def pdoor(M, s, d, **kw):
    door(M, s, d, top_bands=TOP, **kw)

# ---------- seats and interior (E233-3000 style, with the E231 window heights) ----------
def seats(M, s, a2, b2, doors, semi, between_doors):
    """Long benches, or a facing bay of four seat pairs in the middle of the panel on semi cross seat cars."""
    if semi and between_doors and b2 - a2 > 2.4:
        bay = 1.70; xa = a2 + (b2 - a2 - bay) / 2; xb = xa + bay
        bench(M, s, a2, xa); bench(M, s, xb, b2)
        yi, yo = s * (LIN - 0.95), s * (LIN - 0.02)
        for x0, x1 in ((xa, xa + 0.48), (xb - 0.48, xb)):
            M.box("seatbase", x0, x1, yi, yo, FLOOR, 1.50, faces="top")
            M.box("seat", x0, x1, yi, yo, 1.50, 1.62, faces="top")
        for xb_, sg in ((xa, 1), (xb, -1)):
            M.box("seat", xb_, xb_ + sg * 0.09, yi, yo, 1.62, 2.25, faces="top")
    else:
        bench(M, s, a2, b2)
    for xe, sg in ((a2, 1), (b2, -1)):
        if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)

def interior(M, x0, doors, wins, cab, semi=False, toilet=False):
    x1 = END1 - 0.02
    shell_interior(M, x0, x1, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + (tuple(w[3:5]) if len(w) > 3 else WIN) for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, x0, x1, doors, [w for w in winlist])
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, x0) + 0.10, b - 0.10
            if toilet and s < 0 and b2 > 18.0: b2 = 17.6
            if b2 - a2 < 0.6: continue
            between = any(abs(a - (d + 0.70)) < 0.1 for d in doors) and any(abs(b - (d - 0.70)) < 0.1 for d in doors)
            seats(M, s, a2, b2, doors, semi, between)
    if toilet:   # universal design toilet at the rear end, on the left side (the side the drawing shows)
        M.box("toilet", 18.32, END1 - 0.05, -1.30, -0.05, FLOOR, 3.0)   # kept inside the lower tumblehome

# ---------- cab front: E231 suburban face, E231-1000 lamp layout ----------
STRIPE = tuple(STRIPES)
Z.STRIPE = STRIPE
Z.SPLIT_Z = sorted(set(Z.KINKS) | {z for a, b, _ in STRIPE for z in (a, b)})
GL = Z._rounded(-1.33, 1.33, 1.83, 3.37, 0.20, 0.28)        # black glazed area (as the E231-0)
LB = Z._rounded(-1.34, 1.34, 1.14, 1.36, 0.08, 0.08, 3)      # black lamp band under the stripe (front drawing, photos)

def build_cab(M, lights):
    """lights: "head" (leading: headlights lit), "tail" (trailing: tail lamps lit) or "off" (cab in the middle)."""
    xf, XN = B.xf, B.XN
    # split the corner at this set's stripe edges (Z._split's default list holds the E231-0 heights, fixed when it was defined)
    R0, R1, R2 = (loop(Z._split(h, Z.SPLIT_Z)) for h in (B.R0H, B.R1H, B.R2H))
    P0 = [A(xf(z), y, z) for y, z in R0]
    P1 = [A(0.12 + xf(z), y, z) for y, z in R1]
    P2 = [A(XN, y, z) for y, z in R2]
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        M.quad(Z._corner_mat(P0[i][2], P0[j][2]), P0[i], P0[j], P1[j], P1[i])
        M.quad("roof" if min(P1[i][2], P1[j][2]) >= 3.39 else Z._corner_mat(P1[i][2], P1[j][2]), P1[i], P1[j], P2[j], P2[i])
    # the stripe on the cab corner, raised to meet the face stripe and the side stripe (the stripes run round the corner)
    sg = lambda p: 1.0 if p[1] > 0 else -1.0
    Q0 = [A(p[0] - 0.004, p[1], p[2]) for p in P0]
    Q1 = [A(p[0] - 0.003, p[1] + sg(p) * 0.003, p[2]) for p in P1]
    Q2 = [A(p[0], p[1] + sg(p) * 0.005, p[2]) for p in P2]
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        m = Z._corner_mat(P0[i][2], P0[j][2], None)
        if m:
            M.quad(m, Q0[i], Q0[j], Q1[j], Q1[i]); M.quad(m, Q1[i], Q1[j], Q2[j], Q2[i])
    M.holes("white", [(-1.37, 0.93), (1.37, 0.93), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v)
    # wider black cut-out round the coupler than on the E231-0 (photos)
    notch = [(0.44, 0.93), (0.44, 1.00), (0.40, 1.03), (-0.40, 1.03), (-0.44, 1.00), (-0.44, 0.93)]
    outline = R0 + notch
    for z0, z1, hs in ((0.93, 1.06, []), (1.06, 1.82, [LB]), (1.82, 3.46, [GL])):
        poly = Z._clip(outline, zmin=z0 if z0 > 0.93 else None, zmax=z1 if z1 < 3.46 else None)
        M.holes("white", poly, hs, face)
    for (y0, z0), (y1, z1) in zip(notch, notch[1:]):
        M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    # glazed area: dark glass set in, with the panel under the windscreen and the desk behind it
    D = 0.04
    M.ring_wall("white", [face(u, v) for u, v in GL], [A(xf(v) + D, u, v) for u, v in GL])
    M.holes("cabgl", GL, [], lambda u, v: A(xf(v) + D, u, v))
    M.holes("black", clipz(GL, zmax=2.14), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    M.holes("desk", clipz(GL, zmin=3.00), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    g = lambda u, v, e=0.035: A(xf(v) + D + e, u, v)
    # +y is the driver's left, so the viewer's left as you face the cab
    M.fan("led_o", [g(u, v) for u, v in rect(-0.44, 0.44, 3.10, 3.24)])      # destination, centre top
    M.fan("led_o", [g(u, v) for u, v in rect(0.78, 1.16, 2.15, 2.27)])       # train number, lower left as you face it
    # HID headlights in the top corners of the glazed area (above the windscreen), just in front of the dark glass
    ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for s in (-1, 1):
        yc, zc = s * 0.98, 3.17
        M.fan("head" if lights == "head" else "headoff", [g(yc + 0.075 * np.cos(t), zc + 0.075 * np.sin(t), -0.006) for t in ang])
    for wy in (-0.70, 0.05):    # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.20, -0.012), g(wy + 0.62, 2.13, -0.012), 0.03, 0.02)
    M.box("dark", 0.0, 0.03, -1.10, 1.10, 1.95, 1.97)     # trim strip under the windscreen
    # green band with the orange line above it, cut to the face outline (no JR mark)
    for za, zb, m in STRIPE:
        M.holes(m, Z._clip(R0, za, zb), [], lambda u, v: A(xf(v) - 0.004, u, v))
    # lamp band: black, set in a little, with the LED tail lamp at each end
    M.ring_wall("black", [face(u, v) for u, v in LB], [A(xf(v) + 0.03, u, v) for u, v in LB])
    M.holes("black", LB, [], lambda u, v: A(xf(v) + 0.03, u, v))
    for s in (-1, 1):
        ta, tb = sorted((s * 0.82, s * 1.08))
        M.fan("tail" if lights == "tail" else "tailoff", [A(xf(v) + 0.027, u, v) for u, v in rrect(ta, tb, 1.19, 1.31, 0.03, 1)])
    M.box("dark", -0.012, 0.0, -0.95, 0.95, 1.07, 1.09)    # grille line on the lower panel
    # coupler and its cover, skirt as on the E231-0
    M.box("black", 0.30, 0.32, -0.44, 0.44, 0.70, 1.05)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.80, 0.94, faces="top")
    M.box("equip2", -0.06, 0.05, -0.22, 0.22, 0.76, 0.98)
    for sg_ in (-1, 1): M.box("dark", 0.05, 0.30, sg_ * 0.20, sg_ * 0.34, 0.88, 0.96)
    SK = [(-1.15, 0.12), (1.15, 0.12), (1.32, 0.34), (1.32, 0.48), (0.90, 0.48), (0.87, 0.51), (0.87, 0.62),
          (0.55, 0.62), (0.55, 0.43), (-0.55, 0.43), (-0.55, 0.62), (-0.87, 0.62), (-0.87, 0.51), (-0.90, 0.48), (-1.32, 0.48), (-1.32, 0.34)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.02, 0.90), (0.16, 1.0), (0.58, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.02, u * 0.90, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.25, 0.60, -1.25, 1.25, 0.62, 1.05)
    for yb in (-0.9, 0.9): M.box("dark", 0.55, 0.85, yb - 0.06, yb + 0.06, 0.60, 1.05)

# ---------- cars ----------
CREW = 1.78; CREW_HALF = 0.30; CREW_JAMB = 0.05
CAB_DOORS = [3.82, 7.47, 12.53, 17.57]
XP = 2.15            # back wall of the cab

def build_cab_car(lights, semi, toilet):
    M = Mesh(); XN = B.XN
    rear = [] if toilet else [(19.07, 19.72, None)]
    wins = {(2.13, 3.12): [], (4.52, 6.77): [(5.26, 6.02, None)], (8.17, 11.83): [(8.95, 10.99, 0.38)],
            (13.23, 16.87): [(14.0, 16.05, 0.38)], (18.27, END1): rear}
    for s in (-1, 1):
        # white FRP nose section, then the cab side with its window, then the crew door (leaf all green)
        panel(M, s, XN, 0.50, [], WIN, mat="white", bands=BANDS); cantrail(M, s, XN, 0.50)
        side_panel(M, s, 0.50, CREW - CREW_HALF - CREW_JAMB, [(0.55, 1.28, None, 2.40, 2.93)])
        pdoor(M, s, CREW, half=CREW_HALF, jamb=CREW_JAMB, single=True, opens=False)
        x0, x1 = CREW - CREW_HALF, CREW + CREW_HALF
        for a, b, za, zb in ((x0, x1, 1.08, 1.86), (x0, x1, 2.89, 2.95), (x0, x0 + 0.105, 1.86, 2.89), (x1 - 0.105, x1, 1.86, 2.89)):
            side_strip(M, "sgreen", s, a, b, za, zb, inset=DI - 0.003)
        M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.40, 0.78, 0.82)     # crew door step
        for d in CAB_DOORS: pdoor(M, s, d)
        for (a, b), w in sorted(wins.items()):
            if toilet and a > 18.0 and s > 0: w = [(19.07, 19.72, None)]    # the toilet is on the left side only
            side_panel(M, s, a, b, w)
        B.side_extras(M, s, XN)
    roof_strip(M, XN, 0.50, side_mat="white"); roof_strip(M, 0.50, END1)
    M.quad("dark", A(XN, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XN, 1.30, 1.05))
    end_wall(M, END1, 1)
    iw = {k: v for k, v in wins.items() if k[0] > 2.0}
    if toilet: iw[(18.27, END1)] = [(19.07, 19.72, None)]
    interior(M, XP + 0.02, CAB_DOORS, iw, True, semi, toilet)
    build_cab(M, lights)
    B.cab_interior(M, XP)
    under(M, "Tc", 0.6)
    roof_gear(M, True)
    M.mapped(lambda p: A(p[0], p[1] * (0.95 + 0.05 * min(1.0, max(0.0, p[0]))), p[2]))   # the cab end narrows slightly
    return M

def build_mid(ctype, pantos=(), semi=False):
    M = Mesh()
    doors, wins = B.MID_DOORS, B.MID_WINS
    for s in (-1, 1):
        for d in doors: pdoor(M, s, d)
        for (a, b), w in sorted(wins.items()): side_panel(M, s, a, b, w)
        B.side_extras(M, s, END0)
    roof_strip(M, END0, END1)
    M.quad("dark", A(END0, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(END0, 1.30, 1.05))
    end_wall(M, END1, 1); end_wall(M, END0, -1)
    interior(M, END0 + 0.02, doors, wins, False, semi)
    under(M, ctype)
    roof_gear(M, False)
    for px in pantos: panto(M, px)
    return M

# ---------- Green car (SaRo, double deck), after the E233-3000 one, laid out from the user's drawing ----------
GH = [(1.475, 3.40), (1.43, 3.62), (1.30, 3.82), (1.00, 3.98), (0.55, 4.05), (0.0, 4.07)]
GTOP = [(-y, z) for y, z in GH] + [(y, z) for y, z in reversed(GH[:-1])]
XL0, XL1 = 4.75, 15.25
UPPER = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30), (13.50, 14.26)]
LOWER = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30)]
UPZ, LOWZ = (2.74, 3.32), (0.98, 1.84)            # upper and lower deck window heights (drawing)
MIDSTRIPES = [(1.98, 2.38, "sgreen"), (2.38, 2.55, "orange")]   # between the decks (drawing)

def build_green(left_w, right_w, toilet_left=False):
    """Built as the drawing shows it (car 1 end at x = 0), then turned end for end so that it faces the way the models
    run (x = 0 towards car 15). left_w, right_w: end section windows (x0, x1[, z0, z1]) at each end."""
    M = Mesh()
    dA, dB = 4.12, 15.92
    for s in (-1, 1):
        y = s * FLAT
        f = lambda u, v, y=y: A(u, y, v)
        for a, b, ws in ((END0, dA - 0.53, left_w), (dB + 0.53, END1, right_w)):
            side_strip(M, "stain", s, a, b, 1.05, 1.55)
            holes = [rrect(w[0], w[1], *(w[2:4] if len(w) > 2 else WIN), WIN_R) for w in ws]
            M.holes("stain", [(a, 1.55), (b, 1.55), (b, 3.40), (a, 3.40)], holes, f)
            for h in holes:
                M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            for z0, z1, m in BANDS + TOP: side_strip(M, m, s, a, b, z0, z1, off=0.005)
        for d in (dA, dB):
            pdoor(M, s, d, half=0.48, single=True, slide=1 if d < 10 else -1)   # leaf slides towards the middle of the car
            M.quad("stain", A(d - 0.53, y, 3.10), A(d + 0.53, y, 3.10), A(d + 0.53, y, 3.40), A(d - 0.53, y, 3.40))
        a, b = dA + 0.53, dB - 0.53
        hl = [rrect(w0, w1, *LOWZ, WIN_R) for w0, w1 in LOWER] + [rrect(w0, w1, *UPZ, WIN_R) for w0, w1 in UPPER]
        outline = [(a, 1.05), (XL0, 1.05), (XL0 + 0.35, 0.49), (XL1 - 0.35, 0.49), (XL1, 1.05), (b, 1.05), (b, 3.40), (a, 3.40)]
        M.holes("stain", outline, hl, f)
        for h in hl:
            M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        yo = s * (FLAT + 0.005)
        for z0, z1, m in MIDSTRIPES:
            M.quad(m, A(a, yo, z0), A(b, yo, z0), A(b, yo, z1), A(a, yo, z1))
        # destination display in the top band of the end section, next to the far door (drawing)
        yd = s * (FLAT + 0.008)
        M.fan("black", [A(u, yd, v) for u, v in rect(17.82, 18.34, 3.005, 3.165)])
        M.fan("led_o", [A(u, yd + s * 0.003, v) for u, v in rect(17.87, 18.29, 3.045, 3.125)])
    M.quad("dark", A(END0, -1.30, 1.05), A(XL0, -1.30, 1.05), A(XL0, 1.30, 1.05), A(END0, 1.30, 1.05))
    M.quad("dark", A(XL1, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XL1, 1.30, 1.05))
    M.quad("dark", A(XL0 + 0.35, -FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49), A(XL1 - 0.35, FLAT, 0.49), A(XL0 + 0.35, FLAT, 0.49))
    M.quad("stain", A(XL0, -FLAT, 1.05), A(XL0, FLAT, 1.05), A(XL0 + 0.35, FLAT, 0.49), A(XL0 + 0.35, -FLAT, 0.49))
    M.quad("stain", A(XL1, -FLAT, 1.05), A(XL1, FLAT, 1.05), A(XL1 - 0.35, FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.6 else "stain", A(END0, y0, z0), A(END1, y0, z0), A(END1, y1, z1), A(END0, y1, z1))
    gprof = [(-1.30, 1.05), (-1.42, 1.30), (-1.475, 1.55)] + GTOP + [(1.475, 1.55), (1.42, 1.30), (1.30, 1.05)]
    end_wall(M, END0, -1, prof=gprof); end_wall(M, END1, 1, prof=gprof)
    for xa_, xb_ in ((0.5, 1.9), (18.1, 19.5)):
        M.box("ac", xa_, xb_, -0.85, 0.85, 4.05, 4.20, faces="top"); M.quad("grille", A(xa_ + 0.1, -0.7, 4.205), A(xb_ - 0.1, -0.7, 4.205), A(xb_ - 0.1, 0.7, 4.205), A(xa_ + 0.1, 0.7, 4.205))
    # interior: two decks in the middle, single deck over the bogies
    LF, UF = 0.62, 2.30
    M.quad("floor", A(XL0 + 0.35, -1.34, LF), A(XL1 - 0.35, -1.34, LF), A(XL1 - 0.35, 1.34, LF), A(XL0 + 0.35, 1.34, LF))
    M.box("floor", XL0 + 0.6, XL1 - 0.6, -LIN, LIN, UF - 0.12, UF)
    for xa_, xb_ in ((END0, XL0 + 0.35), (XL1 - 0.35, END1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("ceiling", A(END0, y0 * 0.95, z0 - 0.08), A(END1, y0 * 0.95, z0 - 0.08), A(END1, y1 * 0.95, z1 - 0.08), A(END0, y1 * 0.95, z1 - 0.08))
    endholes = [rrect(w[0], w[1], *(w[2:4] if len(w) > 2 else WIN), WIN_R) for w in list(left_w) + list(right_w)]
    tx = (END0 + 0.05, 1.35)        # toilet and washroom at the left end (drawing: no window there)
    for s in (-1, 1):
        y = s * LIN
        M.holes("lining", [(END0, FLOOR), (XL0, FLOOR), (XL0 + 0.35, LF), (XL1 - 0.35, LF), (XL1, FLOOR), (END1, FLOOR), (END1, 3.35), (END0, 3.35)],
                endholes + hl + [rect(d - 0.48, d + 0.48, FLOOR + 0.01, 2.95) for d in (dA, dB)],
                lambda u, v, y=y: A(u, y, v))
        x_first = (tx[1] + 0.15) if toilet_left else END0 + 0.9
        rows = [(x, LF) for x in np.arange(XL0 + 0.75, XL1 - 1.2, 0.97)] + [(x, UF) for x in np.arange(XL0 + 0.85, XL1 - 1.1, 0.97)] + \
               [(x, FLOOR) for x in list(np.arange(x_first, dA - 0.7, 0.97)) + list(np.arange(dB + 0.75, END1 - 0.5, 0.97))]
        for x, fl in rows:   # one block per pair of seats (2+2 layout)
            M.box("gseat", x, x + 0.50, s * 0.32, s * 1.26, fl + 0.10, fl + 0.44, faces="top")
            M.box("gseat", x + 0.48, x + 0.60, s * 0.32, s * 1.26, fl + 0.44, fl + 1.12, faces="top")
    for fl, zc in ((LF, UF - 0.14), (UF, 3.90)):
        for s in (-1, 1):
            M.quad("lightstrip", A(XL0 + 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.45, zc - 0.01), A(XL0 + 0.6, s * 0.45, zc - 0.01))
    if toilet_left:
        M.box("toilet", tx[0], tx[1], 0.48, 1.30, FLOOR, 3.2)    # one side, leaving the aisle to the gangway clear
    M.box("black", 0.6, XL0, -1.18, 1.18, 0.98, 1.05); M.box("black", XL1, 19.6, -1.18, 1.18, 0.98, 1.05)
    M.box("equip", 0.9, 1.9, -1.1, 1.1, 0.62, 0.98); M.box("equip2", 18.2, 19.2, -1.1, 1.1, 0.62, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, False)
    M.mapped(lambda p: A(CARLEN - p[0], -p[1], p[2]))     # turn end for end: car 15 end at x = 0
    return M

# end section windows read off the drawing (x from the car 1 end)
END_3 = [(0.52, 1.39), (1.48, 2.35), (2.44, 3.31)]
END_2 = [(1.48, 2.35), (2.44, 3.31)]
FAR_3 = [(16.69, 17.56), (17.65, 18.52), (18.61, 19.48)]
FAR_2S = [(16.69, 17.56), (17.65, 18.52), (19.08, 19.72, 1.90, 2.58)]   # small window: conductor's room

# Model pantographs sit near the car 1 end of the motor car, as in the drawing (x = 16.6 m from the car 15 end).
P = 16.6
# front to rear (car 15 leading). Cars 11 to 15 are the 5-car S set, cars 1 to 10 the 10-car K set; car 11's cab
# meets car 10's cab. flip: the car is turned round (cab at the rear end).
FORMATION = [
    ("car15_kuha_e231_8000", lambda: build_cab_car("head", True, False), False),
    ("car14_saha_e231_3000", lambda: build_mid("T", (), True), False),
    ("car13_moha_e231_1000", lambda: build_mid("M", (P,)), False),
    ("car12_moha_e230_1000", lambda: build_mid("Mp"), False),
    ("car11_kuha_e230_6000", lambda: build_cab_car("off", False, True), True),
    ("car10_kuha_e231_8500", lambda: build_cab_car("off", True, True), False),
    ("car09_moha_e231_3500", lambda: build_mid("M", (P,), True), False),
    ("car08_moha_e230_1500", lambda: build_mid("Mp"), False),
    ("car07_saha_e231_1000", lambda: build_mid("T"), False),
    ("car06_saha_e231_1000", lambda: build_mid("T"), False),
    ("car05_saro_e231_1000", lambda: build_green(END_2, FAR_3, toilet_left=True), False),
    ("car04_saro_e230_1000", lambda: build_green(END_3, FAR_2S), False),
    ("car03_moha_e231_1500", lambda: build_mid("M", (P,)), False),
    ("car02_moha_e230_3500", lambda: build_mid("Mp", (), True), False),
    ("car01_kuha_e230_8000", lambda: build_cab_car("tail", True, True), True),
]
CAB_GAP = 0.4    # between car 11's and car 10's cab faces, as on the E231-0

if __name__ == "__main__":
    OUT = sys.argv[1]
    only = set(sys.argv[2:])
    man = []
    for name, fn, flip in FORMATION:
        man.append(dict(file=name, flip=flip, gap=CAB_GAP if name.startswith("car10") else 0.0))
        if only and name not in only: continue
        n = write_glb(fn(), f"{OUT}/{name}.glb", name); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
