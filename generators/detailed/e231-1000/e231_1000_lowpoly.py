"""JR East E231-1000 (Tokaido / Utsunomiya / Takasaki lines, Shonan livery), simplified low poly, 15-car set
(Kozu 10-car K set + 5-car S set) -> one .glb per car plus formation.json.
usage: python e231_1000_lowpoly.py OUTDIR

Built from the E231-500 / E231-0 generators (same wide body, doors, windows and detail level) and the E233-3000
generator (double-deck Green cars, semi cross seating). From the user's side drawing (K.Y. Chung, Nanyue Express):
- doors, windows, underfloor boxes and the Green cars' raised roof are measured from the drawing, car type by car type;
- Shonan stripes: green 1.40 to 1.60 m with orange 1.60 to 1.73 m above it, below the windows; a green band
  2.99 to 3.18 m above the windows; the crew door leaf is green; the passenger door leaves are plain;
- cab front: e231_shell.py, from photos of the real train: thin even rim, smooth dome, headlights in the top corners of
  the glazed area and only the tail lamps in the black lamp band under the stripe.
The drawing shows the cars with car 1 (Numazu / Ito end) on the left; in the models x = 0 is the front (Tokyo / Ueno
end, car 15 leading), so the drawing is mirrored when it is read across onto the Green cars and the pantograph cars.
"""
import sys, os, json
import numpy as np
sys.path[:0] = [p for d in (os.path.dirname(os.path.abspath(__file__)),) for p in (d, os.path.join(d, "texkit"), os.path.join(d, "..", "texkit"))]      # the texture kit sits beside this file or one folder up
import e231_500_lowpoly as B
import e231_shell as S               # cab shell shared by the family
import parts as K                    # roof and car end parts (texture kit)
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, HALF, PROF, FLAT, FLOOR, LIN, END0, END1, CARLEN,
                         CEIL_LOOP, XSECT, DI, side_strip, uncut, roof_strip, panel, door, end_wall, lining, shell_interior, bench,
                         screen, panto, bogie, write_glb, air_tank)

MAT.update(S.MATS); MAT.update(K.MATS)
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

PLATE = 0.24           # the green band above the windows stops either side of each speaker plate (drawing)
def cantrail(M, s, a, b, plates=()):
    y = s * FLAT; cut = sorted(p for p in plates if a < p < b)
    for z0, z1, m in TOP:
        for x0, x1 in zip([a] + [p + PLATE / 2 for p in cut], [p - PLATE / 2 for p in cut] + [b]):
            M.quad(m, A(x0, y, z0), A(x1, y, z0), A(x1, y, z1), A(x0, y, z1))
        for p in cut: M.quad("stain", A(p - PLATE / 2, y, z0), A(p + PLATE / 2, y, z0), A(p + PLATE / 2, y, 3.10), A(p - PLATE / 2, y, 3.10))      # bare wall at the plates

Y318 = float(np.interp(3.18, [3.10, 3.25], [1.475, 1.435]))
def roof_edge(M, x0, x1, plates):
    """Roof whose lower edge starts at the top of the green band, with a small ledge there and nothing behind the band."""
    roof_strip(M, x0, x1, prof=[(np.sign(y) * Y318, 3.18) if abs(z - 3.10) < 1e-6 else (y, z) for y, z in PROF])
    for s in (-1, 1):
        u, v, y = max(x0, END0 + 0.02), min(x1, END1 - 0.02), s * (FLAT - 0.07); M.quad("lining", A(u, y, 2.95), A(v, y, 2.95), A(v, y, 3.12), A(u, y, 3.12))      # inside, so the band can't be seen through a window
        cut = sorted(p for p in plates if x0 < p < x1)
        for a, b in zip([x0] + [p + PLATE / 2 for p in cut], [p - PLATE / 2 for p in cut] + [x1]):
            M.quad("stain", A(a, s * FLAT, 3.18), A(b, s * FLAT, 3.18), A(b, s * Y318, 3.18), A(a, s * Y318, 3.18))
            for x in (a, b): M.tri("stain", A(x, s * FLAT, 3.10), A(x, s * FLAT, 3.18), A(x, s * Y318, 3.18))
        for p in cut: M.quad("stain", A(p - PLATE / 2, s * FLAT, 3.10), A(p + PLATE / 2, s * FLAT, 3.10), A(p + PLATE / 2, s * Y318, 3.18), A(p - PLATE / 2, s * Y318, 3.18))

def side_panel(M, s, a, b, wins, mat="stain", plates=()):
    panel(M, s, a, b, wins, WIN, mat=mat, bands=BANDS, top=TOP); cantrail(M, s, a, b, plates)
    y = s * (FLAT - 0.07); u, v = max(a - 0.06, END0 + 0.02), min(b + 0.06, END1 - 0.02); M.quad("lining", A(u, y, 1.36), A(v, y, 1.36), A(v, y, 1.77), A(u, y, 1.77))      # inside, so the stripes can't be seen through a window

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

# ---------- cab front: the family's shell (e231_shell.py) with the E231-1000 lamp and display layout ----------
def build_cab(M, lights):
    """lights: "head" (leading: headlights lit), "tail" (trailing: tail lamps lit) or "off" (cab in the middle)."""
    xf, GL, LB, D = S.xf, S.GL, S.LB, S.GLASS_IN
    S.shell(M, STRIPES)
    # glazed area: dark glass, with the panel under the windscreen and the desk behind it
    M.holes("cabgl", GL, [], lambda u, v: A(xf(v) + D, u, v))
    M.holes("black", clipz(GL, zmax=2.14), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    M.holes("black", clipz(GL, zmin=3.09), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    g = lambda u, v, e: A(xf(v) + D + e, u, v)
    # +y is the driver's left, so the viewer's left as you face the cab
    M.fan("led_o", [g(u, v, -0.016) for u, v in rect(-0.415, 0.415, 3.125, 3.335)])      # destination, centre top
    M.fan("led_o", [g(u, v, -0.016) for u, v in rect(0.78, 1.16, 2.15, 2.27)])           # train number, lower left as you face it
    ang = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    for s in (-1, 1):                                                                     # headlights, just in front of the dark glass
        M.fan("head" if lights == "head" else "headoff", [g(s * LAMP[0] + LAMP[2] * np.cos(t), LAMP[1] + LAMP[2] * np.sin(t), -0.016) for t in ang])
    for wy in (-0.70, 0.05):    # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.20, -0.012), g(wy + 0.62, 2.13, -0.012), 0.03, 0.02)
    # lamp band: black, set in a little, with the LED tail lamp at each end
    M.ring_wall("black", [A(xf(v), u, v) for u, v in LB], [A(xf(v) + 0.03, u, v) for u, v in LB])
    T = [rrect(*sorted((s * 0.84, s * 1.04)), 1.20, 1.30, 0.03, 1) for s in (-1, 1)]
    M.holes("black", LB, T, lambda u, v: A(xf(v) + 0.03, u, v))
    for t in T:
        M.fan("tail" if lights == "tail" else "tailoff", [A(xf(v) + 0.03, u, v) for u, v in t])
    # coupler and its cover, then the skirt
    M.box("black", 0.30, 0.32, -0.44, 0.44, 0.70, 1.05)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.80, 0.94, faces="top")
    M.box("equip2", -0.06, 0.05, -0.22, 0.22, 0.76, 0.98)
    for sg_ in (-1, 1): M.box("dark", 0.05, 0.30, sg_ * 0.20, sg_ * 0.34, 0.88, 0.96)
    S.skirt(M)
    M.box("black", 0.25, 0.60, -1.20, 1.20, 0.62, 1.05)
    for yb in (-0.9, 0.9): M.box("dark", 0.55, 0.85, yb - 0.06, yb + 0.06, 0.60, 1.05)
LAMP = (0.93, 3.215, 0.050)     # headlights: distance from the middle, height, radius (camera-fitted photo)

# ---------- cars ----------
CREW = 1.78; CREW_HALF = 0.30; CREW_JAMB = 0.05
CAB_DOORS = [3.83, 7.49, 12.47, 17.44]      # drawing, checked against a side photo of a real car
XP = 2.15            # back wall of the cab

def side_extras(M, s):
    """Destination display and door lamps on the green band."""
    y = s * (FLAT + 0.012); D = list(rect(9.77, 10.23, 3.03, 3.11))
    M.holes("black", list(rect(9.72, 10.28, 2.985, 3.155)), [D], lambda u, v: A(u, y, v))
    M.fan("led_o", [A(u, y, v) for u, v in D])
    M.fan("lamp_o", [A(u, y, v) for u, v in rect(9.19, 9.29, 3.03, 3.11)])
    M.fan("lamp_r", [A(u, y, v) for u, v in rect(10.66, 10.76, 3.03, 3.11)])

def build_cab_car(lights, semi, toilet):
    M = Mesh(); XN = S.XN
    REAR = [(18.89, 19.61, None)]; rear = [] if toilet else REAR; D = CAB_DOORS
    wins = {(2.13, D[0] - 0.70): [], (D[0] + 0.70, D[1] - 0.70): [(5.29, 6.04, None)], (D[1] + 0.70, D[2] - 0.70): [(8.96, 11.01, 0.38)],
            (D[2] + 0.70, D[3] - 0.70): [(13.93, 15.98, 0.38)], (D[3] + 0.70, END1): rear}
    for s in (-1, 1):
        # the shell ends at XN; then the cab side with its window, then the crew door (leaf all green)
        side_panel(M, s, XN, CREW - CREW_HALF - CREW_JAMB, [(0.55, 1.28, None, 2.40, 2.93)])
        pdoor(M, s, CREW, half=CREW_HALF, jamb=CREW_JAMB, single=True, opens=False)
        x0, x1 = CREW - CREW_HALF, CREW + CREW_HALF
        for a, b, za, zb in ((x0, x1, 1.43, 1.86), (x0, x1, 2.89, 2.95), (x0, x0 + 0.105, 1.86, 2.89), (x1 - 0.105, x1, 1.86, 2.89)):
            side_strip(M, "sgreen", s, a, b, za, zb, inset=DI - 0.024)
        M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.40, 0.78, 0.82)     # crew door step, on two hangers
        for x in (CREW - 0.26, CREW + 0.26): M.quad("dark", A(x - 0.03, s * 1.27, 0.80), A(x + 0.03, s * 1.27, 0.80), A(x + 0.03, s * 1.27, 1.06), A(x - 0.03, s * 1.27, 1.06))
        for d in CAB_DOORS: pdoor(M, s, d)
        for (a, b), w in sorted(wins.items()):
            if toilet and a > 18.0 and s > 0: w = REAR    # the toilet is on the left side only
            side_panel(M, s, a, b, w, plates=CAB_PLATES)
        side_extras(M, s); K.shoulder_strip(M, 1.38, END1 - 0.05, s, HALF)
    for a, b in ((XN, 1.43), (1.43, END1)): roof_edge(M, a, b, CAB_PLATES)      # in two lengths, because the cab starts to narrow at 1.43 m
    for s in (-1, 1):                                                            # inside of the cab wall behind the stripes
        for a, b, z0, z1 in ((0.12, XN, 1.36, 1.77), (0.12, XN, 2.95, 3.12)):
            M.quad("lining", A(a, s * (FLAT - 0.07), z0), A(b, s * (FLAT - 0.07), z0), A(b, s * (FLAT - 0.07), z1), A(a, s * (FLAT - 0.07), z1))
    M.quad("dark", A(XN, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XN, 1.30, 1.05))
    end_wall(M, END1, 1)
    iw = {k: v for k, v in wins.items() if k[0] > 2.0}
    if toilet: iw[(D[3] + 0.70, END1)] = REAR
    interior(M, XP + 0.02, CAB_DOORS, iw, True, semi, toilet)
    build_cab(M, lights)
    B.cab_interior(M, XP)
    underfloor(M, UNDER["Tc1" if toilet and lights != "off" or not semi else "Tc15"], 0.6)
    K.ac_unit(M, 8.70, 12.87, HALF, height=0.395); K.aerial_box(M, 17.88, HALF); K.post_aerials(M, HALF, (1.45, 0.38), (1.50, -0.68)); K.gangway_frame(M, END1, 1)
    M.mapped(lambda p: A(p[0], p[1] * S.taper(p[0]), p[2]))   # the cab end narrows slightly, in one straight taper
    return M

# the plain cars, from the drawing (they are the same from either end)
MID_DOORS = [2.53, 7.51, 12.49, 17.47]
MID_WINS = {(END0, 1.83): [(0.36, 1.09, None)], (3.23, 6.81): [(3.995, 6.045, 0.38)], (8.21, 11.79): [(8.975, 11.025, 0.38)],
            (13.19, 16.77): [(13.955, 16.005, 0.62)], (18.17, END1): [(18.91, 19.64, None)]}
MID_PLATES = [5.02, 14.98]; CAB_PLATES = [5.67, 14.97]; GREEN_PLATES = [2.83, 17.18]

# underfloor boxes, read off the drawing (cars 1, 2, 3 and 6) and the side photo (car 15): (x0, x1, bottom height,
# material). "tank" is an air tank. x runs from the car 15 end, or from the cab on a cab car.
UNDER = {
    "Tc15": [(7.07, 7.71, 0.24, "equip2"), (8.62, 9.58, "tank"), (9.82, 12.85, 0.24, "equip")],
    "Tc1":  [(5.93, 6.61, 0.36, "equip"), (6.96, 8.04, "tank"), (8.90, 9.54, 0.25, "equip2"), (9.89, 12.05, 0.25, "equip"), (12.05, 12.84, 0.25, "equip2"), (13.67, 14.58, 0.25, "equip2")],
    "Mp":   [(5.48, 6.30, 0.24, "equip2"), (6.30, 6.90, 0.24, "equip"), (8.48, 9.91, 0.18, "equip2"), (10.51, 12.04, 0.29, "equip2"), (12.04, 13.96, 0.29, "equip"), (6.97, 8.04, "tank")],
    "M":    [(6.02, 6.62, 0.25, "equip2"), (6.62, 7.45, 0.25, "equip"), (7.54, 8.61, "tank"), (9.10, 9.96, 0.18, "equip2"), (9.96, 11.62, 0.23, "equip"), (11.62, 12.81, 0.23, "equip2"), (12.81, 14.64, 0.36, "equip")],
    "T":    [(5.89, 7.47, 0.25, "equip"), (9.34, 9.97, 0.25, "equip2"), (10.84, 11.91, "tank")],
}
def underfloor(M, items, x0=0.4, motored=False):
    for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
    for a, b, *q in items:
        if q[0] == "tank":
            air_tank(M, a, b)
        else: M.box(q[1], a, b, -1.16, 1.16, q[0], 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, motored)

def build_mid(ctype, pantos=(), semi=False):
    M = Mesh()
    doors, wins = MID_DOORS, MID_WINS
    for s in (-1, 1):
        for d in doors: pdoor(M, s, d)
        for (a, b), w in sorted(wins.items()): side_panel(M, s, a, b, w, plates=MID_PLATES)
        side_extras(M, s); K.shoulder_strip(M, END0 + 0.05, END1 - 0.05, s, HALF, lead=0)
    roof_edge(M, END0, END1, MID_PLATES)
    M.quad("dark", A(END0, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(END0, 1.30, 1.05))
    end_wall(M, END1, 1); end_wall(M, END0, -1)
    interior(M, END0 + 0.02, doors, wins, False, semi)
    underfloor(M, UNDER[ctype], motored=ctype != "T")
    K.ac_unit(M, 7.13, 11.30, HALF, height=0.395); K.aerial_box(M, 2.12, HALF); K.gangway_frame(M, END1, 1); K.gangway_frame(M, END0, -1)
    for px in pantos: panto(M, px, head_dx=-0.42)
    return M

# ---------- Green car (SaRo, double deck), after the E233-3000 one, laid out from the user's drawing ----------
GH = [(1.475, 3.40), (1.43, 3.62), (1.30, 3.82), (1.00, 3.98), (0.55, 4.05), (0.0, 4.07)]
GTOP = [(-y, z) for y, z in GH] + [(y, z) for y, z in reversed(GH[:-1])]
XL0, XL1 = 4.75, 15.25
UPPER = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30), (13.50, 14.26)]
LOWER = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30)]
UPZ, LOWZ = (2.74, 3.32), (0.98, 1.84)            # upper and lower deck window heights (drawing)
MIDSTRIPES = [(1.98, 2.38, "sgreen"), (2.38, 2.55, "orange")]   # between the decks (drawing)

XR = (3.59, 16.45)     # the roof is raised between these two points; the single-deck ends have the plain cars' roof (drawing)

def build_green(left_w, right_w, toilet_left=False, boxes=(), aerial_x=0.36):
    """Built as the drawing shows it (car 1 end at x = 0), then turned end for end so that it faces the way the models
    run (x = 0 towards car 15). left_w, right_w: end section windows (x0, x1[, z0, z1]) at each end."""
    M = Mesh()
    dA, dB = 4.12, 15.92
    for s in (-1, 1):
        y = s * FLAT
        f = lambda u, v, y=y: A(u, y, v)
        for a, b, ws in ((END0, dA - 0.53, left_w), (dB + 0.53, END1, right_w)):
            for u, v in uncut(1.05, 1.55, BANDS): side_strip(M, "stain", s, a, b, u, v)
            holes = [rrect(w[0], w[1], *(w[2:4] if len(w) > 2 else WIN), WIN_R) for w in ws]
            for z0, z1 in uncut(1.55, 3.10, [*BANDS, *TOP]): M.holes("stain", [(a, z0), (b, z0), (b, z1), (a, z1)], holes if z0 < 2 < z1 else [], f)
            for h in holes:
                M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            for z0, z1, m in BANDS: side_strip(M, m, s, a, b, z0, z1)
            cantrail(M, s, a, b, GREEN_PLATES)
        for d in (dA, dB):
            pdoor(M, s, d, half=0.48, single=True, slide=1 if d < 10 else -1)   # leaf slides towards the middle of the car
            M.quad("stain", A(d - 0.53, y, 3.18), A(d + 0.53, y, 3.18), A(d + 0.53, y, 3.403), A(d - 0.53, y, 3.403))
        a, b = dA + 0.53, dB - 0.53
        hl = [rrect(w0, w1, *LOWZ, WIN_R) for w0, w1 in LOWER] + [rrect(w0, w1, *UPZ, WIN_R) for w0, w1 in UPPER]
        outline = [(a, 1.05), (XL0, 1.05), (XL0 + 0.35, 0.49), (XL1 - 0.35, 0.49), (XL1, 1.05), (b, 1.05), (b, 3.40), (a, 3.40)]
        for p, q in ((None, MIDSTRIPES[0][0]), (MIDSTRIPES[-1][1], None)): M.holes("stain", clipz(outline, p, q), [h for h in hl if (h[0][1] < 2.2) == (p is None)], f)
        for h in hl:
            M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        for xe, xo in ((a, XL0), (b, XL1)):      # the straight middle wall stands out past the curved foot of the doorway: close the step
            M.fan("stain", [A(xe, s * q, z) for q, z in ((1.475, 1.55), (1.475, 1.05), (1.30, 1.05), (1.42, 1.30))])
            M.quad("stain", A(xe, s * 1.28, 1.05), A(xo, s * 1.28, 1.05), A(xo, s * 1.475, 1.05), A(xe, s * 1.475, 1.05))
        yo = s * FLAT
        for z0, z1, m in MIDSTRIPES:
            M.quad(m, A(a, yo, z0), A(b, yo, z0), A(b, yo, z1), A(a, yo, z1))
        # destination display in the top band of the end section, next to the far door (drawing)
        yd = s * (FLAT + 0.012); D = list(rect(17.87, 18.29, 3.045, 3.125))
        M.holes("black", list(rect(17.82, 18.34, 3.005, 3.165)), [D], lambda u, v, yd=yd: A(u, yd, v))
        M.fan("led_o", [A(u, yd, v) for u, v in D])
    M.quad("dark", A(END0, -1.30, 1.05), A(XL0, -1.30, 1.05), A(XL0, 1.30, 1.05), A(END0, 1.30, 1.05))
    M.quad("dark", A(XL1, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XL1, 1.30, 1.05))
    M.quad("dark", A(XL0 + 0.35, -FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49), A(XL1 - 0.35, FLAT, 0.49), A(XL0 + 0.35, FLAT, 0.49))
    M.quad("stain", A(XL0, -FLAT, 1.05), A(XL0, FLAT, 1.05), A(XL0 + 0.35, FLAT, 0.49), A(XL0 + 0.35, -FLAT, 0.49))
    M.quad("stain", A(XL1, -FLAT, 1.05), A(XL1, FLAT, 1.05), A(XL1 - 0.35, FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.6 else "stain", A(XR[0], y0, z0), A(XR[1], y0, z0), A(XR[1], y1, z1), A(XR[0], y1, z1))
    roof_edge(M, END0, XR[0], GREEN_PLATES); roof_edge(M, XR[1], END1, GREEN_PLATES)
    low = [p for p in PROF if p[1] >= 3.10 - 1e-6]
    for x in XR: M.holes("roof", [(-FLAT, 3.10)] + GTOP + [(FLAT, 3.10)] + low[::-1][1:-1], [], lambda u, v: A(x, u, v))   # step up to the raised roof
    end_wall(M, END0, -1); end_wall(M, END1, 1)
    for xa_, xb_ in ((0.62, XR[0] + 0.02), (XR[1] - 0.02, 19.38)): K.ac_unit(M, xa_, xb_, HALF, case=0.30, height=0.465)
    K.aerial_box(M, aerial_x, HALF); K.gangway_frame(M, END0, -1); K.gangway_frame(M, END1, 1)
    # interior: two decks in the middle, single deck over the bogies
    LF, UF = 0.62, 2.30
    M.quad("floor", A(XL0 + 0.35, -1.34, LF), A(XL1 - 0.35, -1.34, LF), A(XL1 - 0.35, 1.34, LF), A(XL0 + 0.35, 1.34, LF))
    M.box("floor", XL0 + 0.6, XL1 - 0.6, -LIN, LIN, UF - 0.12, UF)
    for xa_, xb_ in ((END0, XL0 + 0.35), (XL1 - 0.35, END1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("ceiling", A(XR[0], y0 * 0.95, z0 - 0.08), A(XR[1], y0 * 0.95, z0 - 0.08), A(XR[1], y1 * 0.95, z1 - 0.08), A(XR[0], y1 * 0.95, z1 - 0.08))
    for xa_, xb_ in ((END0, XR[0]), (XR[1], END1)):
        for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(xa_, y0, z0), A(xb_, y0, z0), A(xb_, y1, z1), A(xa_, y1, z1))
    endholes = [rrect(w[0], w[1], *(w[2:4] if len(w) > 2 else WIN), WIN_R) for w in list(left_w) + list(right_w)]
    tx = (END0 + 0.05, 1.35)        # toilet and washroom at the left end (drawing: no window there)
    for s in (-1, 1):
        y = s * LIN
        M.holes("lining", [(END0, FLOOR), (XL0, FLOOR), (XL0 + 0.35, LF), (XL1 - 0.35, LF), (XL1, FLOOR), (END1, FLOOR), (END1, 2.98), (XR[1], 2.98), (XR[1], 3.35), (XR[0], 3.35), (XR[0], 2.98), (END0, 2.98)],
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
        M.box("toilet", tx[0], tx[1], 0.48, 1.30, FLOOR, 2.96)    # one side, leaving the aisle to the gangway clear
    M.box("black", 0.6, XL0, -1.18, 1.18, 0.98, 1.05); M.box("black", XL1, 19.6, -1.18, 1.18, 0.98, 1.05)
    for a, b, z0, m in boxes: M.box(m, a, b, -1.16, 1.16, z0, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, False)
    M.mapped(lambda p: A(CARLEN - p[0], -p[1], p[2]))     # turn end for end: car 15 end at x = 0
    return M

# end section windows read off the drawing (x from the car 1 end)
END_3 = [(0.52, 1.39), (1.48, 2.35), (2.44, 3.31)]
END_2 = [(1.48, 2.35), (2.44, 3.31)]
FAR_3 = [(16.69, 17.56), (17.65, 18.52), (18.61, 19.48)]
FAR_2S = [(16.69, 17.56), (17.65, 18.52), (19.08, 19.72, 1.90, 2.58)]   # small window: conductor's room

# Model pantographs sit near the car 1 end of the motor car, as in the drawing (x = 17.26 m from the car 15 end).
P = 17.26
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
    ("car05_saro_e231_1000", lambda: build_green(END_2, FAR_3, True, [(0.45, 1.35, 0.17, "equip"), (18.55, 19.25, 0.23, "equip2")], 19.64), False),
    ("car04_saro_e230_1000", lambda: build_green(END_3, FAR_2S, False, [(18.55, 19.25, 0.23, "equip2")], 0.36), False),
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
