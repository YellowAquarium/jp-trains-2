"""Double-deck Green cars of the E233-0 (SaRo E233-0 and SaRo E232-0, cars 4 and 5): 20.5 m long, half a metre longer than the other cars, with double doors.
Body from the texture kit's double_deck.py. x runs from the car 1 end, y > 0 is the side seen with car 1 on the right."""
import numpy as np
import e233_lowpoly as E, double_deck as DD, parts as K
from e233_lowpoly import L, G, HALF, Mesh, A, rect, rrect, FLAT, end_wall, bogie
FLOOR, LIN = L.FLOOR, L.LIN; MATS = E.MAT; MATS.update(DD.MATS); MATS["gseat"] = dict(c=(92, 104, 118), metal=0.0, rough=0.85)
LEN, E0, E1 = 20.5, .25, 20.25; HALF_DOOR = .65; DOORS = (3.73, 16.75); BOGIES = (2.84, 17.64)
UPPER = [(5.54, 7.28), (7.45, 9.19), (9.37, 11.11), (11.28, 13.02), (13.20, 14.94)]; SHORT = (6.50, 7.28)
UPZ, LOWZ, ENDZ = (2.71, 3.57), (1.04, 1.87), (1.92, 2.92); FOOT = .83
SHOULDER = [(1.475, 3.10), (1.470, 3.19), (1.448, 3.29), (1.408, 3.385), (1.345, 3.475), (1.25, 3.56), (1.13, 3.63)]
CROWN = [(1.13, 3.63), (1.03, 3.75), (.89, 3.855), (.69, 3.95), (.47, 4.02), (.24, 4.06), (0.0, 4.07)]
NEAR = [(.88, 1.75), (1.84, 2.34)]; FAR = [(LEN - b, LEN - a) for a, b in NEAR][::-1]; SLIT = FAR[0]            # windows of the car ends; the narrow one of the toilet end belongs to the conductor's room, on one side
PLATES = [(2.00, .24), (LEN - 2.00, .24)]; DISPLAY = (1.055, 1.58); LAMP = 2.27
def green(bands, mid, toilet=False):
    """bands: stripes of the car ends; mid: the stripe between the decks. toilet: car 4, whose end away from car 1 holds the toilet and has a single narrow window"""
    M = Mesh(); z = ENDZ; W = {k: [(*w, *UPZ) for w in UPPER] + [(*w, *LOWZ) for w in ([SHORT] + UPPER[1:] if k > 0 else UPPER)] for k in (-1, 1)}
    B = DD.Body(HALF, DOORS, HALF_DOOR, bogies=BOGIES, ends=(E0, E1), bands_end=bands, bands_mid=mid, windows_end={k: [(*w, *z) for w in NEAR + ([SLIT] if toilet and k < 0 else [] if toilet else FAR)] for k in (-1, 1)}, windows_mid=W,
                plates=[*PLATES, (sum(DISPLAY) / 2, DISPLAY[1] - DISPLAY[0] + .06)], plate_band=bands[-1][:2], shoulder=SHOULDER, crown=CROWN, foot_top=FOOT, roof_mid=(3.60, LEN - 3.60), door_top=2.99, middle=[(1.400, FOOT), (1.435, 1.06), (1.460, 1.30), (1.475, 1.55)])
    B.sides(M); B.under(M, "foot"); B.roof(M, collar=((2.95, 3.62), (LEN - 3.62, LEN - 2.95)), collar_w=1.0); B.dampers(M); B.end_boxes(M, z=3.30)
    for k in (-1, 1):
        for d in DOORS: L.door(M, k, d, half=HALF_DOOR, z1=2.99, leaf_win=(1.965, 2.90), win_r=.08)
        g = lambda u, v, k=k: A(u, k * (np.interp(v, B.Z, B.Y) + .006), v); q = rect(DISPLAY[0] + .02, DISPLAY[1] - .02, 3.065, 3.19); M.holes("black", rrect(*DISPLAY, 3.04, 3.215, .03), [q], g); M.fan("led_o", [g(u, v) for u, v in q])
        for x in (LAMP, LEN - 1.75): M.prism("sidelamp", "y", x, 3.12, .030, k * (FLAT - .01), k * (FLAT + .022), n=8)
    for d in DOORS: B.sill(M, d, HALF_DOOR + .042)
    end_wall(M, E0, -1, prof=B.prof); end_wall(M, E1, 1, prof=B.prof); F = B.ends_half()
    for a, b in ((.50, 2.93), (LEN - 2.93, LEN - .50)): K.ac_unit(M, a, b, F, width=1.05, case=.15, height=.43, lean=.02)
    K.gangway_frame(M, E0, -1); K.gangway_frame(M, E1, 1)
    # inside: two decks in the middle, one over the bogies
    lo, up, a, b = .50, 2.12, B.a, B.b; B.lining(M, lo, z1=3.56)
    M.quad("floor", A(a, -1.26, lo), A(b, -1.26, lo), A(b, 1.26, lo), A(a, 1.26, lo)); M.box("floor", a, b, -1.38, 1.38, up - .12, up)
    for p, q in ((E0, a), (b, E1)):
        M.quad("floor", A(p, -1.34, FLOOR), A(q, -1.34, FLOOR), A(q, 1.34, FLOOR), A(p, 1.34, FLOOR))
        for (y0, z0), (y1, z1) in zip(G.CEIL_LOOP, G.CEIL_LOOP[1:]): M.quad("ceiling", A(p, y0, z0), A(q, y0, z0), A(q, y1, z1), A(p, y1, z1))
        for k in (-1, 1):
            ws = NEAR if p < 5 else [SLIT] if toilet and k < 0 else [] if toilet else FAR
            M.holes("lining", [(p, FLOOR), (q, FLOOR), (q, 2.98), (p, 2.98)], [DD.rounded(*w, *z, r=.11) for w in ws] + [rect(d - HALF_DOOR, d + HALF_DOOR, FLOOR + .01, 2.95) for d in DOORS if p < d < q], lambda u, v, y=k * LIN: A(u, y, v))
    deck = [5.68 + .948 * i for i in range(10)]; K.partition(M, 2.96, FLOOR)            # ten rows upstairs; downstairs one side has nine, beside the equipment room
    if not toilet: K.partition(M, LEN - 2.96, FLOOR)
    for k in (-1, 1):
        rows = [(x, up) for x in deck] + [(x, lo) for x in (deck[1:] if k > 0 else deck)] + [(x, FLOOR) for x in (1.09, 2.03, *(() if toilet else (LEN - 2.60, LEN - 1.67)))]
        for x, f in rows: M.box("gseat", x, x + .50, k * .32, k * 1.22, f + .10, f + .44, faces="top"); M.box("gseat", x + .48, x + .60, k * .32, k * 1.22, f + .44, f + 1.12, faces="top")
        for h in (up - .125, 3.86): M.quad("lightstrip", A(a + .3, k * .3, h), A(b - .3, k * .3, h), A(b - .3, k * .45, h), A(a + .3, k * .45, h))
    xq = 6.32; f = lambda *p: M.quad("wcwall", *(A(*v) for v in p)); f((xq, .47, lo), (xq, 1.24, lo), (xq, 1.24, up - .12), (xq, .47, up - .12)); f((a, .47, lo), (xq, .47, lo), (xq, .47, up - .12), (a, .47, up - .12))      # equipment room
    if toilet: K.corner_rooms(M, 17.50, E1 - .02, FLOOR, {-1: [(.08, .50, "wcdoor"), (1.52, .52, "wcdoor")], 1: [(.08, .50, "wcdoor"), (1.60, .40, "curtain")]})       # conductor's room and toilet on one side of the aisle, staff room and washroom on the other
    for x0, x1, h, m in ((.55, 1.20, .36, "equip2"), (LEN - 1.20, LEN - .55, .36, "equip2")): M.box(m, x0, x1, -1.16, 1.16, h, .98)
    for x in BOGIES: bogie(M, x, False)
    return M
