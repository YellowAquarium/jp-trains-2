"""JR East E231-1000 (Tokaido / Utsunomiya / Takasaki lines, Shonan livery), 15-car set
(Kozu 10-car K set + 5-car S set) -> one .glb per car plus formation.json.
usage: python e231_1000_lowpoly.py OUTDIR

Built from the E231-500 / E231-0 generators (same wide body, doors, windows and detail level) and the E233-3000
generator (double-deck Green cars, semi cross seating):
- doors, windows, underfloor boxes and the Green cars' raised roof are set car type by car type;
- Shonan stripes: green 1.40 to 1.60 m with orange 1.60 to 1.73 m above it, below the windows; a green band
  2.99 to 3.18 m above the windows; the crew door leaf is green; the passenger door leaves are plain;
- cab front: e231_shell.py: thin even rim, smooth dome, headlights in the top corners of
  the glazed area and only the tail lamps in the black lamp band under the stripe.
In the models x = 0 is the front (Tokyo / Ueno end, car 15 leading); car 1 is at the Numazu / Ito end.
"""
import sys, os, json
import numpy as np
sys.path[:0] = [p for d in (os.path.dirname(os.path.abspath(__file__)),) for p in (d, os.path.join(d, "texkit"), os.path.join(d, "..", "texkit"))]      # the texture kit sits beside this file or one folder up
import e231_500_lowpoly as B
import e231_shell as S               # cab shell shared by the family
import parts as K                    # roof and car end parts (texture kit)
import double_deck as DD             # body of the double-deck Green cars (texture kit)
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, HALF, PROF, YB, ZB, FLAT, FLOOR, LIN, END0, END1, CARLEN,
                         CEIL_LOOP, XSECT, DI, side_strip, uncut, roof_strip, panel, door, end_wall, lining, shell_interior, bench,
                         screen, panto, bogie, write_glb, air_tank)

MAT.update(S.MATS); MAT.update(K.MATS); MAT.update(DD.MATS)
MAT.update({
    "orange": dict(c=(245, 150, 38), metal=0.0, rough=0.45),   # Shonan orange
    "sgreen": dict(c=(22, 168, 90), metal=0.0, rough=0.45),    # Shonan green
    "gseat":  dict(c=(70, 78, 92), metal=0.0, rough=0.85),
    "toilet": dict(c=(222, 222, 216), metal=0.0, rough=0.5),
    "cabgl":  dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.80),   # dark cab glazing
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),            # HID lamp lens, unlit
})

WIN = B.WIN                                            # side windows 1.86 to 2.85 m
STRIPES = [(1.40, 1.60, "sgreen"), (1.60, 1.73, "orange")]
TOP = [(2.99, 3.18, "sgreen")]
BANDS = STRIPES

PLATE = 0.24           # the green band above the windows stops either side of each speaker plate
def cantrail(M, s, a, b, plates=()):
    y = s * FLAT; cut = sorted(p for p in plates if a < p < b)
    for z0, z1, m in TOP:
        for x0, x1 in zip([a] + [p + PLATE / 2 for p in cut], [p - PLATE / 2 for p in cut] + [b]):
            M.quad(m, A(x0, y, z0), A(x1, y, z0), A(x1, y, z1), A(x0, y, z1))
        for p in cut: M.quad("stain", A(p - PLATE / 2, y, z0), A(p + PLATE / 2, y, z0), A(p + PLATE / 2, y, 3.10), A(p - PLATE / 2, y, 3.10))      # bare wall at the plates

Y318 = float(np.interp(3.18, [3.10, 3.25], [1.475, 1.435]))
def roof_edge(M, x0, x1, plates, join=0):
    """Roof whose lower edge starts at the top of the green band, with a small ledge there and nothing behind the band.
    join: this length begins at the cab's slab, takes over its smooth back edge and has the roof's own outline from this x on, ahead of the aerials."""
    prof = [(np.sign(y) * Y318, 3.18) if abs(z - 3.10) < 1e-6 else (y, z) for y, z in PROF]
    if join:
        S.roof_join(M, join, x0); roof_strip(M, join, x1, prof=[p for p in prof if p[1] > 3.24])
        for s in (-1, 1): roof_strip(M, x0, x1, prof=sorted([p for p in prof if 3.17 < p[1] < 3.26 and p[0] * s > 0], key=lambda p: p[0]))
    else: roof_strip(M, x0, x1, prof=prof)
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
            if toilet and s == (-1 if toilet is True else toilet) and b2 > 18.0: b2 = 17.6
            if b2 - a2 < 0.6: continue
            between = any(abs(a - (d + 0.70)) < 0.1 for d in doors) and any(abs(b - (d - 0.70)) < 0.1 for d in doors)
            seats(M, s, a2, b2, doors, semi, between)
    if toilet:   # at the rear end: True or -1 on the left side, 1 on the right
        K.toilet(M, -1 if toilet is True else toilet, 18.32, END1 - 0.05, FLOOR)      # its curved side ends beside the gangway door

# ---------- cab front: the family's shell (e231_shell.py) with the E231-1000 lamp and display layout ----------
def build_cab(M, lights):
    """lights: "head" (leading: headlights lit), "tail" (trailing: tail lamps lit) or "off" (cab in the middle)."""
    xf, GL, LB, D = S.xf, S.GL, S.LB, S.GLASS_IN
    S.shell(M, STRIPES, slab="level")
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
    # the skirt, its brackets and the coupler; the space between skirt and body stays open
    S.skirt(M); S.coupler(M); S.brackets(M)
LAMP = (0.93, 3.215, 0.050)     # headlights: distance from the middle, height, radius

# ---------- cars ----------
CREW = 1.78; CREW_HALF = 0.30; CREW_JAMB = 0.05
CAB_DOORS = [3.83, 7.49, 12.47, 17.44]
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
    for a, b in ((XN, 1.43), (1.43, END1)): roof_edge(M, a, b, CAB_PLATES, join=1.30 if a == XN else 0)      # in two lengths, because the cab starts to narrow at 1.43 m
    for s in (-1, 1):                                                            # inside of the cab wall behind the stripes
        for a, b, z0, z1 in ((0.12, XN, 1.36, 1.77), (0.12, XN, 2.95, 3.12)):
            M.quad("lining", A(a, s * (FLAT - 0.07), z0), A(b, s * (FLAT - 0.07), z0), A(b, s * (FLAT - 0.07), z1), A(a, s * (FLAT - 0.07), z1))
    for a, b in ((XN, 1.43), (1.43, END1)): M.quad("dark", A(a, -YB, ZB), A(b, -YB, ZB), A(b, YB, ZB), A(a, YB, ZB))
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

# the plain cars (they are the same from either end)
MID_DOORS = [2.53, 7.51, 12.49, 17.47]
MID_WINS = {(END0, 1.83): [(0.36, 1.09, None)], (3.23, 6.81): [(3.995, 6.045, 0.38)], (8.21, 11.79): [(8.975, 11.025, 0.38)],
            (13.19, 16.77): [(13.955, 16.005, 0.62)], (18.17, END1): [(18.91, 19.64, None)]}
MID_PLATES = [5.02, 14.98]; CAB_PLATES = [5.67, 14.97]

# underfloor boxes: (x0, x1, bottom height,
# material). "tank" is an air tank. x runs from the car 15 end, or from the cab on a cab car.
UNDER = {
    "Tc15": [(7.07, 7.71, 0.24, "equip2"), (8.62, 9.58, "tank"), (9.82, 12.85, 0.24, "equip")],
    "Tc1":  [(5.93, 6.61, 0.36, "equip"), (6.96, 8.04, "tank"), (8.90, 9.54, 0.25, "equip2"), (9.89, 12.05, 0.25, "equip"), (12.05, 12.84, 0.25, "equip2"), (13.67, 14.58, 0.25, "equip2")],
    "Mp":   [(5.48, 6.30, 0.24, "equip2"), (6.30, 6.90, 0.24, "equip"), (8.48, 9.91, 0.18, "equip2"), (10.51, 12.04, 0.29, "equip2"), (12.04, 13.96, 0.29, "equip"), (6.97, 8.04, "tank")],
    "M":    [(6.02, 6.62, 0.25, "equip2"), (6.62, 7.45, 0.25, "equip"), (7.54, 8.61, "tank"), (9.10, 9.96, 0.18, "equip2"), (9.96, 11.62, 0.23, "equip"), (11.62, 12.81, 0.23, "equip2"), (12.81, 14.64, 0.36, "equip")],
    "T":    [(5.89, 7.47, 0.25, "equip"), (9.34, 9.97, 0.25, "equip2"), (10.84, 11.91, "tank")],
}
def underfloor(M, items, x0=0.4, motored=False):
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
    M.quad("dark", A(END0, -YB, ZB), A(END1, -YB, ZB), A(END1, YB, ZB), A(END0, YB, ZB))
    end_wall(M, END1, 1); end_wall(M, END0, -1)
    interior(M, END0 + 0.02, doors, wins, False, semi)
    underfloor(M, UNDER[ctype], motored=ctype != "T")
    K.ac_unit(M, 7.13, 11.30, HALF, height=0.395); K.aerial_box(M, 2.12, HALF); K.gangway_frame(M, END1, 1); K.gangway_frame(M, END0, -1)
    for px in pantos: panto(M, px, head_dx=-0.42)
    return M

# ---------- Green car (SaRo, double deck): body from the texture kit's double_deck.py ----------
DOORS_G = (4.19, 15.80); DOOR_G = 0.43            # middle of the doorways and half their width
GREEN_DISPLAY = (2.988, 3.10)                       # side destination display, in the upper band
UPPER = [(5.80, 7.50), (7.70, 9.42), (9.61, 11.34), (11.53, 13.25), (13.44, 14.20)]
LOWER = UPPER[:4]                                  # on this side; the other side has the short fifth window below too
UPZ, LOWZ, ENDZ = (2.665, 3.475), (0.99, 1.83), (1.88, 2.84)            # window heights: upper deck, lower deck, car ends
MIDSTRIPES = [(1.945, 2.375, "sgreen"), (2.375, 2.55, "orange")]        # between the decks
GREEN_BODY = {}                                     # what a set changes in the body: foot_top and middle, see double_deck.py
GREEN_PLATES = [2.99, 16.97, (17.98, 0.60)]                             # speaker plates and the gap for the destination display, on one side; the other side is the same turned round

def build_green(left_w, right_w, toilet_left=False, boxes=(), aerial_x=0.36):
    """Built with the car 1 end at x = 0, then turned end for end so that it faces the way the models
    run (x = 0 towards car 15). left_w, right_w: end section windows (x0, x1[, z0, z1]) at each end."""
    M = Mesh(); dA, dB = DOORS_G; ends = [(w[0], w[1], *(w[2:4] if len(w) > 2 else ENDZ)) for w in list(left_w) + list(right_w)]
    B = DD.Body(HALF, DOORS_G, DOOR_G, bands_end=[*BANDS, *TOP], bands_mid=MIDSTRIPES, windows_end=ends, windows_mid={s: [(*w, *UPZ) for w in UPPER] + [(*w, *LOWZ) for w in (LOWER if s < 0 else UPPER)] for s in (-1, 1)}, plates={-1: GREEN_PLATES, 1: [(CARLEN - p[0], p[1]) if isinstance(p, tuple) else CARLEN - p for p in GREEN_PLATES]}, plate_band=(TOP[0][0], TOP[-1][1]), ends=(END0, END1), **GREEN_BODY)
    B.sides(M); B.under(M); B.roof(M); B.dampers(M); B.end_boxes(M)
    for s in (-1, 1):
        for d in DOORS_G:
            door(M, s, d, half=DOOR_G, single=True, slide=1 if d < 10 else -1, leaf_win=(1.93, 2.84), wins=[(d - 0.205, d + 0.205)], win_r=0.165, top_bands=[(a, min(b, 3.10), m) for a, b, m in TOP if a < 3.09])      # the leaf slides towards the middle of the car
        # destination display in the top band of the end section, next to the far door
        g = lambda u: u if s < 0 else CARLEN - u; yd = s * (FLAT + 0.006); (z0, z1), D = GREEN_DISPLAY, list(rect(*sorted((g(17.765), g(18.195))), GREEN_DISPLAY[0] + 0.024, GREEN_DISPLAY[1] - 0.024))
        if z1 > 3.1001: ya, yb = (B.pt(0, z, 1)[1] + 0.018 for z in (z0, z1)); f = lambda u, v, s=s: A(u, s * float(np.interp(v, (z0, z1), (ya, yb))), v)      # on the curve of the shoulder
        else: f = lambda u, v, yd=yd: A(u, yd, v)
        M.holes("black", rrect(*sorted((g(17.72), g(18.24))), z0, z1, 0.03), [D], f); M.fan("led_o", [f(u, v) for u, v in D])
        for u, z, m in ((2.72, 2.945, "dark"), (17.31, min(3.07, GREEN_DISPLAY[0] + 0.082), "sidelamp")): M.prism(m, "y", g(u), z, 0.030, s * (FLAT - 0.01), s * (FLAT + 0.022), n=8)      # small lamps
    for d in DOORS_G: B.sill(M, d, DOOR_G + 0.06)
    end_wall(M, END0, -1, prof=B.prof); end_wall(M, END1, 1, prof=B.prof); E = B.ends_half()
    for xa_, xb_ in ((0.625, 3.045), (16.965, 19.375)): K.ac_unit(M, xa_, xb_, E, width=1.0, case=0.165, height=0.485, lean=0.02)
    K.aerial_box(M, aerial_x, E); K.gangway_frame(M, END0, -1); K.gangway_frame(M, END1, 1)
    # interior: two decks in the middle, single deck over the bogies
    LF, UF, a, b = 0.50, 2.07, B.a, B.b; B.lining(M, LF)
    M.quad("floor", A(a, -1.26, LF), A(b, -1.26, LF), A(b, 1.26, LF), A(a, 1.26, LF)); M.box("floor", a, b, -1.38, 1.38, UF - 0.12, UF)
    for xa_, xb_ in ((END0, a), (b, END1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
        for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(xa_, y0, z0), A(xb_, y0, z0), A(xb_, y1, z1), A(xa_, y1, z1))
        for s in (-1, 1):
            H = [DD.rounded(*w, r=0.11) for w in ends if xa_ < w[0] < xb_] + [rect(d - DOOR_G, d + DOOR_G, FLOOR + 0.01, 2.95) for d in DOORS_G if xa_ < d < xb_]
            M.holes("lining", [(xa_, FLOOR), (xb_, FLOOR), (xb_, 2.98), (xa_, 2.98)], H, lambda u, v, y=s * LIN: A(u, y, v))
    crew = any(len(w) > 2 for w in right_w); row = lambda ws: [w[0] + 0.05 for w in ws if len(w) == 2]        # the crew rooms are behind the small windows
    for s in (-1, 1):
        deck = list(np.arange(a + 0.95, b - 1.2, 0.97)); rows = [(x, LF) for x in (deck[:-1] if s < 0 else deck)] + [(x, UF) for x in deck] + [(x, FLOOR) for x in row(left_w) + row(right_w)]      # one row fewer below, beside the equipment room
        for x, fl in rows:   # one block per pair of seats (2+2 layout)
            M.box("gseat", x, x + 0.50, s * 0.32, s * 1.22, fl + 0.10, fl + 0.44, faces="top")
            M.box("gseat", x + 0.48, x + 0.60, s * 0.32, s * 1.22, fl + 0.44, fl + 1.12, faces="top")
    for zc, y0, y1 in ((UF - 0.125, 0.3, 0.45), (3.86, 0.3, 0.45)):
        for s in (-1, 1): M.quad("lightstrip", A(a + 0.3, s * y0, zc), A(b - 0.3, s * y0, zc), A(b - 0.3, s * y1, zc), A(a + 0.3, s * y1, zc))
    DOOR = [(0.45, 0.55, "wcdoor")]; K.partition(M, dA - DOOR_G - 0.18, FLOOR); K.partition(M, dB + DOOR_G + 0.18, FLOOR)
    if toilet_left: K.corner_rooms(M, 1.50, END0 + 0.02, FLOOR, {1: DOOR, -1: [(0.55, 0.60, "curtain")]})       # toilet on one side of the aisle, washroom on the other
    if crew: K.corner_rooms(M, 18.56, END1 - 0.02, FLOOR, {1: DOOR, -1: DOOR})                                    # conductor's room and staff room
    xq = deck[-1] - 0.12; f = lambda *p: M.quad("wcwall", *(A(*v) for v in p)); f((xq, -0.47, LF), (xq, -1.24, LF), (xq, -1.24, UF - 0.12), (xq, -0.47, UF - 0.12)); f((xq, -0.47, LF), (b, -0.47, LF), (b, -0.47, UF - 0.12), (xq, -0.47, UF - 0.12))      # equipment room
    for x0, x1, z0, m in boxes: M.box(m, x0, x1, -1.16, 1.16, z0, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, False)
    M.mapped(lambda p: A(CARLEN - p[0], -p[1], p[2]))     # turn end for end: car 15 end at x = 0
    return M

# end section windows (x from the car 1 end)
END_3 = [(0.665, 1.515), (1.605, 2.455), (2.55, 3.40)]
END_2 = [(1.605, 2.455), (2.55, 3.40)]
FAR_3 = [(16.59, 17.44), (17.53, 18.385), (18.47, 19.325)]
FAR_2S = [(16.59, 17.44), (17.53, 18.385), (18.955, 19.575, 1.90, 2.58)]   # small window: conductor's room

# Model pantographs sit near the car 1 end of the motor car (x = 17.26 m from the car 15 end).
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
