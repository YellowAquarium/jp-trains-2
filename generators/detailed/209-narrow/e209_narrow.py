"""The narrow 209s with the white 209-0 front: 209-2100 and 209-3000. Body, sides, doors and roof come from the E231-800
generator (../e231-800), which has the same 2.80 m straight-sided body; this file adds the white cab front, the lozenge
pantograph and the roof layout, and the two sets give their stripes, doors, windows and skirt.
x = 0 is the front of the car, y to the driver's left, z up."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("e231-800", "texkit")]
import numpy as np
import e231_800_lowpoly as G
import lowpoly_kit as K
import skirts as T
import parts as P
from lowpoly_kit import MAT, A, rect, rrect, clipz, loop, door, write_glb, FLOOR
H8, FLAT, BOT = G.HALF8, G.FLAT, G.BOT

MAT.update({"white": dict(c=(240, 241, 240), metal=0.0, rough=0.42), "lampglass": dict(c=(30, 33, 37), metal=0.2, rough=0.2)})
G.xf = xf = lambda z: -0.018 if z < 1.10 else 0.0 if z < 1.62 else (z - 1.62) * 0.055      # upright below, leaning back a little above
G.RIM = [(0.0, 0.070), (0.010, 0.045), (0.030, 0.022), (0.060, 0.007), (0.100, 0.0)]        # rounded edge: (distance behind the face, inset)
G.XN = XN = 0.36                                      # where the white shell ends on the sides
G.PLATES = {True: (), False: ()}
SEAM = 0.0                                            # width of the black joint behind the white shell (0: none)

# measured on the front picture of the 209-2100 and a front photo of the 209-3000, which agree within 2 cm
def _panel(hw=1.265, z0=1.25, r=0.20, off=0.128):
    a = np.linspace(0, np.pi / 2, 6)[:-1]; low = [(hw - r + r * np.sin(t), z0 + r - r * np.cos(t)) for t in a]
    up = [p for p in G.section(G.SM, off, 1.0) if p[1] > 1.9]; return loop([(min(y, hw), z) for y, z in low + [(hw, z0 + r)] + up])
BLACK = _panel()
SCREEN = rrect(-1.212, 1.212, 2.175, 3.08, 0.03, 2)
DEST, NUMBER, EXTRA = rect(-0.31, 0.35, 3.13, 3.40), rect(0.60, 1.00, 3.15, 3.30), rect(-0.99, -0.58, 3.12, 3.31)
HAS_EXTRA = False                                     # third display, on the driver's side (209-2100)
BAND = ()                                             # stripes on the black panel: (z0, z1, material)
BAND_U = 1.215
LBOX = (0.52, 1.05, 1.285, 1.535)                     # lamp box: inner and outer edge, bottom, top
HEAD, TAIL = (0.575, 0.785, 1.330, 1.470), (0.815, 1.010, 1.335, 1.470)
DB = 0.028                                            # the black panel lies this far inside the white frame
NOTCH = [(0.33, BOT), (0.33, 0.99), (0.29, 1.03), (-0.29, 1.03), (-0.33, 0.99), (-0.33, BOT)]

def front(M, lights):
    """White shell with the black panel, windscreen, displays, stripes and lamps."""
    R0 = loop(G.section(G.SM, G.RIM[0][1])); rings = [[A(d + xf(z), y, z) for y, z in loop(G.section(G.SM, i))] for d, i in G.RIM]
    rings += [[A(XN, y, z) for y, z in loop(G.section(G.SM))], [A(XN, y, z) for y, z in loop(G.section(G.ON))]]       # small step down to the roof
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); M.quad("white" if j else "dark", a[i], a[j], b[j], b[i])         # the last one is the underside
    M.holes("stain", [(-1.35, BOT), (1.35, BOT), (1.35, 1.05), (-1.35, 1.05)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v); outline = R0 + NOTCH
    for z0, z1, hs in ((BOT, 1.10, []), (1.10, 1.62, None), (1.62, 9.0, None)):
        q = G.clip_poly(outline, zmin=z0 if z0 > BOT else None, zmax=z1 if z1 < 9 else None)
        if hs is None:                                  # the opening for the black panel runs over the bend: cut it out of each length
            from shapely.geometry import Polygon
            r = Polygon(q).difference(Polygon(BLACK)); [M.holes("white", list(g.exterior.coords)[:-1], [list(i.coords)[:-1] for i in g.interiors], face) for g in getattr(r, "geoms", [r])]
        else: M.holes("white", q, hs, face)
    for (y0, z0), (y1, z1) in zip(NOTCH, NOTCH[1:]): M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    M.box("black", 0.30, 0.32, -0.33, 0.33, BOT, 1.03)      # back of the notch
    B = split(BLACK, 1.62); f = lambda u, v, e=0.0: A(xf(v) + DB + e, u, v)
    M.ring_wall("white", [face(u, v) for u, v in B], [f(u, v) for u, v in B])
    box = [rrect(*sorted((s * LBOX[0], s * LBOX[1])), LBOX[2], LBOX[3], 0.02, 1) for s in (-1, 1)]
    disp = [DEST, NUMBER] + ([EXTRA] if HAS_EXTRA else []); bz = (BAND[0][0], BAND[-1][1]); band = rrect(-BAND_U, BAND_U, *bz, 0.02, 1)
    cut = [SCREEN, *disp, *box, band]
    from shapely.geometry import Polygon
    for a, b in ((None, 1.62), (1.62, None)):
        r = Polygon(clipz(B, a, b))
        for h in cut: r = r.difference(Polygon(h))
        for g in getattr(r, "geoms", [r]): M.holes("black", list(g.exterior.coords)[:-1], [list(i.coords)[:-1] for i in g.interiors], f)
    for z0, z1, m in BAND:
        for a, b in ((None, 1.62), (1.62, None)):
            q = clipz(clipz(band, z0, z1), a, b)
            if len(q) > 2 and max(v for _, v in q) - min(v for _, v in q) > 1e-6: M.holes(m, q, [], f)
    M.ring_wall("black", [f(u, v) for u, v in SCREEN], [f(u, v, 0.03) for u, v in SCREEN]); M.fan("cabgl", [f(u, v, 0.03) for u, v in SCREEN])
    for d in disp: M.ring_wall("black", [f(u, v) for u, v in d], [f(u, v, 0.02) for u, v in d]); M.fan("led_o", [f(u, v, 0.02) for u, v in d])
    for a, b, u, v in ((0.60, 2.31, -0.23, 2.09), (-0.10, 2.27, -0.98, 2.09)): M.bar("dark", f(a, b, -0.004), f(u, v, -0.004), 0.03, 0.015)      # wipers
    for q, s in zip(box, (-1, 1)):
        M.ring_wall("black", [f(u, v) for u, v in q], [f(u, v, 0.03) for u, v in q]); L = []
        for (y0, y1, z0, z1), m in ((HEAD, "head" if lights == "head" else "headoff"), (TAIL, "tail" if lights == "tail" else "tailoff")):
            o = rrect(*sorted((s * y0, s * y1)), z0, z1, 0.025, 2); L.append(o); M.fan(m, [f(u, v, 0.03) for u, v in o])
        M.holes("lampglass", q, L, lambda u, v: f(u, v, 0.03))

def split(P_, z):
    """the outline with extra points where it crosses the height z"""
    out = []
    for (y0, z0), (y1, z1) in zip(P_, P_[1:] + P_[:1]):
        out.append((y0, z0))
        if (z0 - z) * (z1 - z) < -1e-12: k = (z - z0) / (z1 - z0); out.append((y0 + (y1 - y0) * k, z))
    return out

under_front = lambda M: None                            # skirt, posts and coupler: each set's own
def build_cab(M, lights): front(M, lights); under_front(M)
G.build_cab = build_cab

def cab_interior(M, XP=1.50):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]): M.quad("ceiling", A(0.30, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.30, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, K.WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.20, FLOOR), (0.80, FLOOR), (0.80, 1.98), (0.58, 2.12), (0.20, 2.06)], -1.25, 1.25)      # right across: no gangway door
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)
G.cab_interior = cab_interior

# ---------- sides ----------
wall = lambda z, e: np.interp(z, [k for _, k in H8], [h for h, _ in H8]) + e
def crew_door(M, s, x):
    door(M, s, x, half=0.30, jamb=0.05, single=True, leaf_win=(2.05, 2.83), opens=False); G.cantrail(M, s, x - 0.35, x + 0.35)
    w = rrect(x - 0.19, x + 0.19, 2.05, 2.83, K.DOOR_R); y0, y1 = s * (FLAT - K.DI), s * (FLAT - K.DI - 0.012)
    M.ring_wall("black", [A(u, y0, v) for u, v in w], [A(u, y1, v) for u, v in w])      # window rubber
G.crew_door, G.CREW_H = crew_door, 0.35
DISPLAY = (9.72, 10.28, 3.055, 3.235)
def side_display(M, s, off=0.007):
    x0, x1, z0, z1 = DISPLAY
    def patch(m, a, b, c, d, e):
        for u, v in ((c, 3.10), (3.10, d)):
            if v - u > 1e-6: M.quad(m, A(a, s * wall(u, e), u), A(b, s * wall(u, e), u), A(b, s * wall(v, e), v), A(a, s * wall(v, e), v))
    patch("black", x0, x1, z0, z1, off); patch("led_o", x0 + 0.05, x1 - 0.05, z0 + 0.045, z1 - 0.045, off + 0.003)
G.side_display = side_display
_side = G.side_panel
def side_panel(M, s, a, b, wins, mat="stain", bands=None, plates=()):
    """as on the E231-800, with the black joint behind the white shell and the bar across the opening part of a split window.
    wins: (x0, x1, share of the width where the pane bar stands, or None, side of the opening part: -1 low x, 1 high x)"""
    if abs(a - XN) < 1e-6 and SEAM:
        y = s * FLAT
        for (h0, z0), (h1, z1) in zip([(1.35, BOT)] + H8, H8):
            e = 0.004 * (z0 >= 3.09)                    # above the wall it lies on the roof piece
            if z1 <= 3.29: M.quad("black", A(a, s * (h0 + e), z0), A(a + SEAM, s * (h0 + e), z0), A(a + SEAM, s * (h1 + e), z1), A(a, s * (h1 + e), z1))
        a += SEAM
    if len(wins) == 0 and b < 1.5: bands = None          # the stripes start in front of the crew door
    _side(M, s, a, b, [w[:3] for w in wins], mat, G.BANDS if bands is None else bands, plates)
    for x0, x1, k, *q in wins:
        if k is None or not q: continue
        xm = x0 + (x1 - x0) * k; u, v = (xm, x1 - 0.03) if q[0] > 0 else (x0 + 0.03, xm); y = s * (FLAT - 0.025)
        M.quad("reveal", A(u, y, TRANSOM - 0.02), A(v, y, TRANSOM - 0.02), A(v, y, TRANSOM + 0.02), A(u, y, TRANSOM + 0.02))
TRANSOM = 2.37
G.side_panel = side_panel
def split_window(x0, x1, k, side):
    """a window with its pane bar at k of its width; 2, 4 or 6 mm of extra width tell the picture where to draw the bar"""
    w = np.floor((x1 - x0) * 100 + 1e-6) / 100 + {1: 0.002, 2: 0.004, 1.5: 0.006}[round(k * 3, 1)]; c = (x0 + x1) / 2; return (c - w / 2, c + w / 2, k, side)

# ---------- under the floor: from the side drawing of the MoHa 209-2100 and a side view of a model KuHa 209-2100; MoHa 208: as on the E231-0 ----------
UNDER = {"Tc": [(5.40, 6.85, 0.42, "equip2"), (6.85, 7.85, 0.40, "equip"), (8.10, 10.60, 0.38, "equip"), (11.77, 12.77, 0.34, "equip2"), (13.10, 14.55, 0.45, "equip")],
         "M":  [(5.45, 6.00, "tank"), (6.60, 7.34, 0.32, "equip2"), (8.26, 11.01, 0.37, "equip"), (12.73, 14.44, 0.31, "equip2")],
         "Mp": [(5.46, 7.38, 0.30, "equip"), (7.45, 8.15, "tank"), (8.47, 9.95, 0.30, "equip2"), (10.55, 12.09, 0.32, "equip"), (12.09, 13.49, 0.32, "equip2")]}
def under(M, ctype, x0=0.4):
    for a, b in ((x0, 1.0), (1.0, 19.6)): M.box("black", a, b, -1.18, 1.18, 0.98, 1.05)
    for a, b, z, *m in UNDER[ctype]:
        if z == "tank":
            for s in (-1, 1): M.prism("equip2", "x", s * 0.78, 0.74, 0.20, a, b, n=8, rot=np.pi / 8)
            M.box("dark", a + 0.1, b - 0.1, -0.85, 0.85, 0.90, 0.99)
        else: M.box(m[0], a, b, -1.20, 1.20, z, 0.98)
    for bc in (3.1, 16.9): K.bogie(M, bc, ctype != "Tc")
G.under = under

# ---------- roof ----------
UNIT = (8.70, 12.03)                                  # side drawing of the MoHa 209-2100, and the same on every car of the model sets
G.ac_unit = lambda M, x0, x1, half, **k: P.ac_unit(M, *UNIT, half, width=1.05, case=0.17, height=0.37)
AERIALS = dict(thick=(1.35, 0.64), thin=(1.35, -0.55))
G.post_aerials = lambda M, half, **k: P.post_aerials(M, half, **AERIALS)
G.radio_plate = lambda M: None

def mushroom(M, x, z=None):
    """square roof ventilator with rounded corners on a short stem"""
    r = P.roof_curve(H8); z = r(0); q = rrect(x - 0.22, x + 0.22, -0.24, 0.24, 0.07, 2); e = rrect(x - 0.27, x + 0.27, -0.29, 0.29, 0.09, 2); t = rrect(x - 0.17, x + 0.17, -0.19, 0.19, 0.06, 2)
    R = [[A(u, v, h) for u, v in o] for o, h in ((q, P.foot(H8, 0.24)), (q, z + 0.10), (e, z + 0.10), (e, z + 0.145), (t, z + 0.19))]
    for a, b in zip(R, R[1:]): M.ring_wall("aerial", a, b)
    M.fan("aerial", R[-1])

def lozenge(M, px, *_, **__):
    """raised lozenge pantograph: base frame on four insulators carried down into the roof, arms out to the knees and back to the head"""
    z = P.foot(H8, 0.57)
    for dx in (-0.60, 0.60):
        for s in (-1, 1): M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.50 - 0.07, s * 0.50 + 0.07, z, 3.80, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.70, px + 0.70, s * 0.44, s * 0.56, 3.80, 3.86)
    for dx in (-0.60, 0.60): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.56, 0.56, 3.80, 3.86)
    for s in (-1, 1):
        y = s * 0.42; b0, b1, k0, k1, h0, h1 = (px - 0.60, y, 3.88), (px + 0.60, y, 3.88), (px - 1.02, y * 0.85, 4.29), (px + 1.02, y * 0.85, 4.29), (px - 0.06, y * 0.55, 4.78), (px + 0.06, y * 0.55, 4.78)
        for a, b in ((b0, k0), (k0, h0), (b1, k1), (k1, h1)): M.bar("panto", a, b, 0.04, 0.04)
    for e in (-1, 1): M.bar("panto", (px + e * 1.02, -0.36, 4.29), (px + e * 1.02, 0.36, 4.29), 0.035, 0.035)
    M.box("panto", px - 0.56, px + 0.56, -0.05, 0.05, 3.80, 3.86); M.box("panto", px - 0.25, px + 0.25, -0.20, 0.20, 3.86, 3.94)
    for e in (-0.14, 0.09): M.box("dark", px + e, px + e + 0.05, -0.62, 0.62, 4.78, 4.83)
    for e in (-0.115, 0.115):
        for s in (-1, 1): M.bar("dark", (px + e, s * 0.62, 4.805), (px + e, s * 0.86, 4.69), 0.04, 0.03)
    for s in (-1, 1): M.bar("panto", (px - 0.12, s * 0.23, 4.78), (px + 0.12, s * 0.23, 4.78), 0.04, 0.04)
    z = P.foot(H8, 0.60)                              # box and cable beside the pantograph, towards the car end (drawing)
    M.box("aerial", 1.05, 1.70, 0.24, 0.52, 3.68, 3.86); [M.box("aerial", x - 0.04, x + 0.04, 0.28, 0.48, z, 3.68) for x in (1.17, 1.58)]
    M.bar("dark", (0.45, 0.38, P.roof_curve(H8)(0.38) + 0.02), (px - 0.55, 0.38, P.roof_curve(H8)(0.38) + 0.02), 0.05, 0.05)
G.panto = lozenge

def build(kind, ctype, pant, lights, vent=17.45):
    M = G.build_car(kind, ctype, pant, lights or "head"); mushroom(M, vent); return M

def write(cars, formation, out):
    G.SILL = SEAM;     man = []; os.makedirs(out, exist_ok=True)
    for i, t in enumerate(formation, 1):
        fn = f"car{i:02d}_{t}"; print(fn, write_glb(build(*cars[t]), f"{out}/{fn}.glb", fn), "tris"); man.append(dict(file=fn, flip=(i == len(formation)), gap=0.0))
    json.dump(man, open(f"{out}/formation.json", "w"), indent=1)
