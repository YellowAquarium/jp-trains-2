"""JR East E217 (Yokosuka and Sobu Rapid lines, renewed sets), simplified low poly, 15-car set
(4-car add-on set + 11-car basic set) -> one .glb per car plus formation.json.
usage: python e217_lowpoly.py OUTDIR [car names...]

Built on the E231-1000 generator: the E217 is the E231's predecessor with the same 2,950 mm wide body, four double
doors a side at the same spacing, the same 20 m cars and double-deck Green cars, and a cab car side laid out like the
E231-1000's (measured off the Tomix side photo the user sent). What is new here:
- Yokosuka blue and cream: blue 1.38 to 1.50 m, cream 1.50 to 1.69 m, thin blue 1.69 to 1.76 m below the windows;
  cream 3.03 to 3.09 m with blue 3.09 to 3.18 m above them (side photo, scaled on the E231 window heights);
- the E217 cab: a raked face in silver, a big black upper panel with rounded lower corners holding the two
  windscreens, the gangway door in the middle and the three headlights above it; the stripes on the lower face
  either side of the door; a ledge, then a silver bumper round a black recess with the coupler and the tail lamps
  (photo of set R-37 and the Tomix close-up);
- the crew door leaf is plain stainless, and the stripes stop either side of it;
- single arm pantographs (the Tomix renewed set).
No JR mark and no E217 logo, as on the E531 and the E231 sets.
"""
import sys, json
import numpy as np
import mapbox_earcut as earcut
from shapely.geometry import Polygon, box as sbox
import e231_1000_lowpoly as E
B, Z = E.B, E.Z
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, loop, HALF, FLAT, FLOOR, END0, END1, CARLEN, CEIL_LOOP,
                         XSECT, side_strip, roof_strip, panel, end_wall, under, roof_gear, panto, write_glb)

MAT.update({
    "blue":  dict(c=(16, 72, 196), metal=0.0, rough=0.42),      # Yokosuka blue (same as the E235-1000 set)
    "cream": dict(c=(240, 228, 196), metal=0.0, rough=0.45),    # Yokosuka cream (same as the E235-1000 set)
    "gloss": dict(c=(16, 17, 20), metal=0.2, rough=0.15),       # black front panel
    "led_w": dict(c=(220, 232, 255), emissive=4.0),             # full colour LED destination (white text)
})

STRIPES = [(1.38, 1.50, "blue"), (1.50, 1.69, "cream"), (1.69, 1.76, "blue")]
TOP = [(3.03, 3.09, "cream"), (3.09, 3.18, "blue")]
E.BANDS = STRIPES; E.STRIPES = STRIPES; E.TOP = TOP
E.MIDSTRIPES = [(1.98, 2.12, "blue"), (2.12, 2.40, "cream"), (2.40, 2.47, "blue")]   # Green cars, between the decks
side_panel, pdoor, cantrail = E.side_panel, E.pdoor, E.cantrail

# ---------- cab front ----------
# The E217 nose is a moulded FRP cap that is nearly flat across the middle third (the gangway door), sweeps back on
# a smooth curve at both sides until it runs into the flat side walls, is upright from the foot of the face to the
# waist and raked back above it, then rolls over a big radius into the roof. Here it is one surface x = F(y, z) over
# the body section: F = rake(z) + S(z) * (1 - sqrt(1 - t^2)), t = (|y| - 0.50) / 0.975, so the curve leaves the
# flat middle at |y| = 0.50 and meets the side wall at XS, where it is tangent to it. The rake is the outline of the
# face measured off the side photo of set Y-47 (scaled on the door window); everything painted on the face (stripes,
# black panel, windscreens) is cut on a grid and laid on that surface, so the stripes run round the corners unbroken.
XS = 0.48                       # where the curved face meets the flat side wall (front of the cab side window)
XR = 0.80                       # where the cap meets the roof and the cantrail stripes begin (the FRP seam)
SEAM_X, ROOFSEAM_X = 0.78, 1.59 # the FRP cap's seams: down the side below the cab window, and across the roof
ZR  = [1.05, 1.12, 1.28, 1.42, 2.53, 2.68, 2.76, 2.92, 3.00, 3.07, 3.15, 3.23, 3.31, 3.39, 3.46, 3.54, 3.60, 3.625, 3.645, 3.655]
XRK = [0.07, 0.05, 0.03, 0.00, 0.00, 0.04, 0.07, 0.10, 0.13, 0.16, 0.20, 0.24, 0.29, 0.35, 0.41, 0.47, 0.53, 0.57, 0.62, 0.66]
def rake(z): return float(np.interp(z, ZR, XRK))
YC, YW = 0.50, FLAT - 0.50      # flat middle half width, width of the curved part
def _c(t): return 1.0 - np.sqrt(max(0.0, 1.0 - t * t))
def S(z): return XS - 0.005 - rake(min(z, 3.10))
def F(y, z):
    t = min(1.0, max(0.0, (abs(y) - YC) / YW))
    return rake(z) + S(z) * _c(t)
def NP(y, z, off=0.0, f=None):
    """Point on the nose surface (f: another height function), moved off along its normal (+ out, - in)."""
    f = f or F
    x = f(y, z)
    if off == 0.0: return A(x, y, z)
    e = 1e-4
    lim = YC + YW * 0.999 - e
    yy = max(-lim, min(lim, y))
    fy = (f(yy + e, z) - f(yy - e, z)) / (2 * e)
    fz = (f(y, z + e) - f(y, z - e)) / (2 * e)
    n = np.array([-1.0, fy, fz]); n /= np.linalg.norm(n)
    return A(x + off * n[0], y + off * n[1], z + off * n[2])

YG = sorted({s * (YC + t * YW) for s in (-1, 1) for t in (0, .35, .6, .78, .9, .965, .99)})
ZG = sorted(set(ZR[1:-1]) | {3.10, 3.28, 3.41, 3.53})
FACE = loop(HALF)                # outline of the face: the body section

def densify(pts, closed=True, ys=YG, zs=ZG):
    """Add the points where the polyline crosses the grid lines, so the edges of the surface pieces and the strips
    that join them to the body share their vertices."""
    out, n = [], len(pts)
    for i in range(n if closed else n - 1):
        (y0, z0), (y1, z1) = pts[i], pts[(i + 1) % n]
        ts = []
        for g in ys:
            if (y0 - g) * (y1 - g) < 0: ts.append((g - y0) / (y1 - y0))
        for g in zs:
            if (z0 - g) * (z1 - g) < 0: ts.append((g - z0) / (z1 - z0))
        out.append((y0, z0))
        out += [(y0 + t * (y1 - y0), z0 + t * (z1 - z0)) for t in sorted(ts)]
    if not closed: out.append(pts[-1])
    return out

def _tri_shapely(M, mat, geom, f):
    gs = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    for g in gs:
        if g.geom_type != "Polygon" or g.area < 1e-8: continue
        rings = [list(g.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in g.interiors]
        verts = [v for r in rings for v in r]; ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        idx = earcut.triangulate_float64(np.array(verts, float), ends)
        Q = [f(*v) for v in verts]
        for i in range(0, len(idx), 3): M.tri(mat, Q[idx[i]], Q[idx[i + 1]], Q[idx[i + 2]])

def surf(M, mat, outer, holes=(), off=0.0, f=None, ys=YG, zs=ZG):
    """Flat (y, z) polygon laid on the nose surface, cut on the grid so that it follows the curve."""
    poly = Polygon(densify(outer, ys=ys, zs=zs), [densify(h, ys=ys, zs=zs) for h in holes]).buffer(0)
    Y, Zs = [-5.0] + list(ys) + [5.0], [-1.0] + list(zs) + [9.0]
    for y0, y1 in zip(Y, Y[1:]):
        for z0, z1 in zip(Zs, Zs[1:]):
            g = poly.intersection(sbox(y0, z0, y1, z1))
            if not g.is_empty: _tri_shapely(M, mat, g, lambda u, v: NP(u, v, off, f))

def corner_mat(za, zb, default="stain"):
    zm = (za + zb) / 2
    for a, b, m in STRIPES:
        if a < zm < b: return m
    return default

DOOR_Y = 0.34                   # half width of the gangway door
BAND_Y = 0.50                   # the stripes stop this far from the middle
GL = Z._rounded(-1.24, 1.24, 1.90, 3.38, 0.23, 0.35)          # black upper panel
WS = {s: rrect(*sorted((s * 0.47, s * 1.16)), 2.44, 3.24, 0.10) for s in (-1, 1)}   # windscreens
DW = rrect(-0.22, 0.22, 2.23, 3.07, 0.06)                     # gangway door window
HL = rrect(-0.34, 0.34, 3.235, 3.365, 0.03)                   # headlight unit
ZLIP0, ZLIP1 = 0.97, 1.05       # footstep lip along the foot of the face
def lip_x(y): return -0.07 + 0.40 * _c(min(1.0, max(0.0, (abs(y) - YC) / YW)))
def FB(y, z):                    # front of the bumper: the skirt below the recess stands forward (side photo), curved in plan
    return float(np.interp(z, [0.22, 0.40, 0.47, 0.97], [-0.06, -0.04, 0.14, 0.21])) + 0.36 * _c(min(1.0, max(0.0, (abs(y) - YC) / YW)))

def build_cab(M, lights):
    """lights: "head" (leading: headlights lit), "tail" (trailing: tail lamps lit) or "off" (cab in the middle)."""
    split = sorted(set(ZG) | {z for a, b, _ in STRIPES for z in (a, b)} | {3.10})
    out = densify(FACE, zs=split)
    # strips joining the edge of the face to the side wall (to XS) and to the roof (to XR above the cantrail)
    n = len(out)
    for i in range(n):
        (y0, z0), (y1, z1) = out[i], out[(i + 1) % n]
        if z0 < 1.051 and z1 < 1.051: continue                    # foot of the face: the lip is below
        top = max(z0, z1) > 3.10 + 1e-6
        xb = XR if top else XS
        m = "stain" if top else corner_mat(z0, z1)
        M.quad(m, NP(y0, z0), NP(y1, z1), A(xb, y1, z1), A(xb, y0, z0))
    # silver face round the black panel, then the stripes either side of the gangway door
    surf(M, "stain", FACE, [GL], zs=split)
    for s in (-1, 1):
        ya, yb = sorted((s * BAND_Y, s * 2.0))
        for za, zb, m in STRIPES:
            g = Polygon(FACE).intersection(sbox(ya, za, yb, zb))
            surf(M, m, list(g.exterior.coords)[:-1], off=0.004, zs=split)
    # door outline on the lower face
    for y in (-DOOR_Y, DOOR_Y):
        surf(M, "reveal", rect(y - 0.008, y + 0.008, 1.10, 1.90), off=0.006)
    surf(M, "reveal", rect(-DOOR_Y, DOOR_Y, 1.10, 1.115), off=0.006)
    # black panel, set in 2 cm with a crisp step, with the windscreens and the door window cut out
    D = 0.02
    gl = densify(GL)
    M.ring_wall("gloss", [NP(u, v) for u, v in gl], [NP(u, v, -D) for u, v in gl])
    surf(M, "gloss", GL, [WS[-1], WS[1], DW], off=-D)
    for h in (WS[-1], WS[1], DW):
        hd = densify(h)
        M.ring_wall("black", [NP(u, v, -D) for u, v in hd], [NP(u, v, -D - 0.04) for u, v in hd])
        surf(M, "cabgl", h, off=-D - 0.04)
    # gangway door: a lighter outline on the black panel
    for y in (-DOOR_Y, DOOR_Y):
        surf(M, "reveal", rect(y - 0.008, y + 0.008, 1.90, 3.20), off=-D + 0.002)
    surf(M, "reveal", rect(-DOOR_Y, DOOR_Y, 3.19, 3.205), off=-D + 0.002)
    # headlight unit above the door, three lamps
    surf(M, "dark", HL, off=-D + 0.003)
    for yc in (-0.22, 0.0, 0.22):
        surf(M, "head" if lights == "head" else "headoff", rrect(yc - 0.085, yc + 0.085, 3.255, 3.345, 0.03), off=-D + 0.005)
    # displays behind the windscreens (+y is the viewer's left as you face the cab): train number on the left,
    # destination on the right; desk and panel behind the glass; wipers
    g = lambda u, v, e=0.10: NP(u, v, -D - e)
    surf(M, "led_o", rect(0.66, 1.02, 3.09, 3.18), off=-D - 0.10)
    surf(M, "led_w", rect(-1.04, -0.58, 3.07, 3.19), off=-D - 0.10)
    for s in (-1, 1):
        ya, yb = sorted((s * 0.47, s * 1.16))
        surf(M, "black", rect(ya, yb, 2.44, 2.80), off=-D - 0.14)
        M.bar("dark", g(s * 0.62, 2.50, 0.03), g(s * 0.98, 2.95, 0.03), 0.025, 0.02)    # wiper, parked upright at an angle
    # underside of the nose between the foot of the face and the body
    ys = [y for y, z in out if z < 1.051]
    ys = sorted(set(ys) | {y for y in YG if abs(y) < 1.30})
    for y0, y1 in zip(ys, ys[1:]):
        M.quad("dark", NP(y0, ZLIP1), NP(y1, ZLIP1), A(XS, y1, ZLIP1), A(XS, y0, ZLIP1))
    # footstep lip, curved in plan like the face
    for y0, y1 in zip(ys, ys[1:]):
        L0, L1 = (lip_x(y0), lip_x(y1))
        M.quad("dark", A(L0, y0, ZLIP1), A(L1, y1, ZLIP1), NP(y1, ZLIP1), NP(y0, ZLIP1))          # tread
        M.quad("stain", A(L0, y0, ZLIP0), A(L1, y1, ZLIP0), A(L1, y1, ZLIP1), A(L0, y0, ZLIP1))  # front edge
        M.quad("stain", A(L0, y0, ZLIP0), A(L1, y1, ZLIP0), A(FB(y1, ZLIP0), y1, ZLIP0), A(FB(y0, ZLIP0), y0, ZLIP0))
    for y in (ys[0], ys[-1]):
        M.quad("stain", A(lip_x(y), y, ZLIP0), A(lip_x(y), y, ZLIP1), NP(y, ZLIP1), A(FB(y, ZLIP0), y, ZLIP0))
    # bumper: silver frame round a black recess with the coupler and the tail lamps
    W = ys[-1]
    SK = [(-W, ZLIP0), (W, ZLIP0), (W, 0.42), (W - 0.18, 0.22), (0.30, 0.22), (0.30, 0.28), (-0.30, 0.28),
          (-0.30, 0.22), (-W + 0.18, 0.22), (-W, 0.42)]
    RC = [(-1.07, 0.95), (1.07, 0.95), (1.07, 0.52), (0.95, 0.45), (-0.95, 0.45), (-1.07, 0.52)]
    bz = [0.30, 0.40, 0.47, 0.70]
    surf(M, "stain", SK, [RC], f=FB, zs=bz)
    sk = densify(SK[1:] + SK[:1], closed=False, zs=bz)
    M.ring_wall("stain", [NP(u, v, f=FB) for u, v in sk], [A(XS, u, v) for u, v in sk], closed=False)
    rc = densify(RC, zs=bz)
    M.ring_wall("black", [NP(u, v, f=FB) for u, v in rc], [A(0.50, u, v) for u, v in rc])
    M.holes("black", RC, [], lambda u, v: A(0.50, u, v))
    for s in (-1, 1):
        ya, yb = sorted((s * 0.72, s * 1.00))
        M.fan("tail" if lights == "tail" else "tailoff", [A(0.49, u, v) for u, v in rrect(ya, yb, 0.84, 0.93, 0.02, 1)])
        M.box("dark", 0.28, 0.50, s * 0.40 - 0.08, s * 0.40 + 0.08, 0.55, 0.78)     # air hoses and cocks
    M.box("dark", 0.14, 0.50, -0.13, 0.13, 0.72, 0.88, faces="top")            # coupler
    M.box("equip2", 0.06, 0.14, -0.20, 0.20, 0.68, 0.92)                       # coupler head
    M.box("dark", 0.36, 0.50, -0.30, 0.30, 0.50, 0.70)

def cap_seams(M):
    """The FRP cap's joint: down each side below and above the cab window, and across the roof."""
    for s in (-1, 1):
        y = s * (FLAT + 0.006)
        for z0, z1 in ((1.05 + 0.02, 2.36),):
            M.quad("reveal", A(SEAM_X - 0.006, y, z0), A(SEAM_X + 0.006, y, z0), A(SEAM_X + 0.006, y, z1), A(SEAM_X - 0.006, y, z1))
    top = [p for p in FACE if p[1] >= 3.10 - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        k = lambda y, z: (y * 1.004, 2.2 + (z - 2.2) * 1.004)
        (a0, b0), (a1, b1) = k(y0, z0), k(y1, z1)
        M.quad("reveal", A(ROOFSEAM_X - 0.006, a0, b0), A(ROOFSEAM_X + 0.006, a0, b0), A(ROOFSEAM_X + 0.006, a1, b1), A(ROOFSEAM_X - 0.006, a1, b1))

def cab_interior(M, XP):
    """As the E231's, kept clear of the curved face."""
    M.quad("floor", A(0.45, -1.34, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(0.45, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.55, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.55, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.32, FLOOR), (0.95, FLOOR), (0.95, 2.20), (0.62, 2.40), (0.32, 2.34)], -1.20, -0.40)
    M.extrude_xz("desk", [(0.32, FLOOR), (0.95, FLOOR), (0.95, 2.20), (0.62, 2.40), (0.32, 2.34)], 0.40, 1.20)
    M.box("dark", 1.05, 1.40, -0.95, -0.55, FLOOR, 1.62, faces="top")
    M.box("seat", 1.34, 1.42, -0.95, -0.55, 1.62, 2.35)

# ---------- cars ----------
CREW, CREW_HALF, CREW_JAMB = E.CREW, E.CREW_HALF, E.CREW_JAMB
CAB_DOORS = E.CAB_DOORS
XP = E.XP

def build_cab_car(lights, semi, toilet):
    M = Mesh()
    rear = [(18.95, 19.62, None)]
    wins = {(2.13, 3.12): [], (4.52, 6.77): [(5.26, 6.02, None)], (8.17, 11.83): [(8.95, 10.99, 0.38)],
            (13.23, 16.87): [(14.0, 16.05, 0.38)], (18.27, END1): rear}
    cw = CREW - CREW_HALF - CREW_JAMB
    for s in (-1, 1):
        # cab side with its window running up to the curved face, then the crew door (plain leaf; the stripes stop
        # either side of it); the cantrail stripes start at the cap's joint
        panel(M, s, XS, cw, [(0.53, 1.22, None, 2.42, 3.03)], E.WIN, bands=STRIPES)
        cantrail(M, s, XR, cw)
        pdoor(M, s, CREW, half=CREW_HALF, jamb=CREW_JAMB, single=True, opens=False)
        M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.40, 0.78, 0.82)     # crew door step
        for d in CAB_DOORS: pdoor(M, s, d)
        for (a, b), w in sorted(wins.items()):
            if toilet and a > 18.0 and s < 0: w = []          # the toilet side has no window at the rear end
            side_panel(M, s, a, b, w)
        B.side_extras(M, s, XR)
    roof_strip(M, XR, ROOFSEAM_X, roof_mat="stain")      # the silver cap runs back over the roof to its joint
    roof_strip(M, ROOFSEAM_X, END1)
    M.quad("dark", A(XS, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XS, 1.30, 1.05))
    end_wall(M, END1, 1)
    iw = {k: v for k, v in wins.items() if k[0] > 2.0}
    if toilet: iw[(18.27, END1)] = rear
    E.interior(M, XP + 0.02, CAB_DOORS, iw, True, semi, toilet)
    build_cab(M, lights)
    cap_seams(M)
    cab_interior(M, XP)
    under(M, "Tc", XS)
    roof_gear(M, True)
    M.mapped(lambda p: A(p[0], p[1] * (0.95 + 0.05 * min(1.0, max(0.0, p[0] / 1.2))), p[2]))   # the cab end narrows slightly
    return M

build_mid, build_green = E.build_mid, E.build_green
END_3, END_2, FAR_3, FAR_2S = E.END_3, E.END_2, E.FAR_3, E.FAR_2S
P = E.P

# front to rear: the 4-car add-on set leads (Tokyo / Chiba end), then the 11-car basic set with car 1 at the Kurihama
# end. Add-on cars show 増1 to 増4 (file names car_p1 to car_p4), as on the E235-1000. flip: car turned round.
FORMATION = [
    ("car_p4_kuha_e217_2000", lambda: build_cab_car("head", False, False), False),
    ("car_p3_moha_e217_2000", lambda: build_mid("M", (P,)), False),
    ("car_p2_moha_e216_2000", lambda: build_mid("Mp"), False),
    ("car_p1_kuha_e216_2000", lambda: build_cab_car("off", False, True), True),
    ("car11_kuha_e217_0", lambda: build_cab_car("off", True, True), False),
    ("car10_saha_e217_0", lambda: build_mid("T", (), True), False),
    ("car09_moha_e217_0", lambda: build_mid("M", (P,), True), False),
    ("car08_moha_e216_1000", lambda: build_mid("Mp"), False),
    ("car07_saha_e217_2000", lambda: build_mid("T"), False),
    ("car06_saha_e217_2000", lambda: build_mid("T"), False),
    ("car05_saro_e217_0", lambda: build_green(END_2, FAR_3, toilet_left=True), False),
    ("car04_saro_e216_0", lambda: build_green(END_3, FAR_2S), False),
    ("car03_moha_e217_2000", lambda: build_mid("M", (P,)), False),
    ("car02_moha_e216_2000", lambda: build_mid("Mp"), False),
    ("car01_kuha_e216_2000", lambda: build_cab_car("tail", False, True), True),
]
CAB_GAP = 0.4    # between car 増1's and car 11's cab faces

if __name__ == "__main__":
    OUT = sys.argv[1]
    only = set(sys.argv[2:])
    man = []
    for name, fn, flip in FORMATION:
        man.append(dict(file=name, flip=flip, gap=CAB_GAP if name.startswith("car11") else 0.0))
        if only and name not in only: continue
        n = write_glb(fn(), f"{OUT}/{name}.glb", name); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
