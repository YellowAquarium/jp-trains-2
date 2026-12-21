"""Keikyu New 1000 (second generation 1000 series), 5th batch painted aluminium cars, simplified low poly, 8-car set
-> one .glb per car plus formation.json.   usage: python keikyu_1000_lowpoly.py OUTDIR

Built with the shared low poly kit, like the JR sets, with these differences:
- 18 m cars (body 17.5 m) on 1,435 mm gauge; body 2.80 m wide with straight sides, roof crown 3.60 m above the rail;
- three double doors a side (1.30 m), 3.345 m from the body end to the first door centre, a 2.325 m window
  between doors (centre pillar 75 mm) and a 1.455 m window at each car end (Japanese Wikipedia), matching the side drawing;
- painted livery: Keikyu red with an ivory window band (1.73 to 2.95 m) that crosses the door leaves;
- cab front leaning back above the ivory band, a black glazed upper half (gangway door on the viewer's left, wide
  windscreen in front of the driver, headlights in the top corners beside the displays), "1000" on the ivory band,
  oval express and tail lamps in the red lower half and a silver skirt round the coupler;
- pantograph cars (Tpu, Tps) with two pantographs each, knees pointing to the car ends.
In the models x = 0 is the front coupler face of the car; car 1 (Muc, Uraga end) leads the set.
"""
import sys, json, os
import numpy as np
import lowpoly_kit as K

# ---------- 18 m car, 2.80 m straight-sided body: patch the kit before anything uses it ----------
HALFK = [(1.36, 1.05), (1.39, 1.20), (1.40, 1.55), (1.40, 3.10), (1.37, 3.26), (1.26, 3.38), (0.95, 3.50), (0.52, 3.575), (0.0, 3.60)]
K.HALF[:] = HALFK
K.PROF[:] = K.loop(HALFK)
K.HZ = np.array([z for _, z in HALFK[:4]]); K.HY = np.array([y for y, _ in HALFK[:4]])
K.FLAT = 1.40
K.LIN = 1.33
K.CEIL[:] = [(K.LIN, K.LTOP), (1.16, 3.26), (0.80, 3.37), (0.0, 3.42)]
K.CEIL_LOOP[:] = K.loop(K.CEIL)
K.XSECT[:] = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR)] + [(y, z) for y, z in K.CEIL] + [(-y, z) for y, z in reversed(K.CEIL[:-1])]
K.END0, K.END1, K.CARLEN = 0.25, 17.75, 18.0

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, DOOR_R, DI, clipz, loop, FLOOR, side_strip, roof_strip, door,
                         end_wall, lining, shell_interior, bench, screen, roof_gear, write_glb, leaf, _nullpart)
END0, END1 = K.END0, K.END1
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "stain":  dict(c=(206, 28, 40), metal=0.1, rough=0.42),     # Keikyu red, the painted aluminium body
    "leaf":   dict(c=(200, 27, 39), metal=0.1, rough=0.42),     # door leaves, red below the ivory
    "cream":  dict(c=(246, 238, 216), metal=0.0, rough=0.45),   # ivory window band
    "roof":   dict(c=(176, 178, 182), metal=0.2, rough=0.7),    # light grey roof
    "skirt":  dict(c=(196, 199, 204), metal=0.45, rough=0.38),  # silver skirt
    "seat":   dict(c=(176, 52, 60), metal=0.0, rough=0.85),     # red seat moquette
    "cabgl":  dict(c=(14, 20, 26), metal=0.3, rough=0.05, alpha=0.72),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
})

WIN = (1.88, 2.80)                 # side windows
CREAM = (1.73, 2.95)               # ivory band
DOOR_TOP = 3.00                    # door opening top (1.85 m doors on a 1.15 m floor)
DOOR_WIN = (1.95, 2.76)

# ---------- sides ----------
def kq_panel(M, s, a, b, wins, cream_from=None):
    """Side wall between doors: red below and above, ivory band with the windows; cream_from starts the band later (cab)."""
    side_strip(M, "stain", s, a, b, 1.05, 1.55)
    f = lambda u, v: A(u, s * FLAT, v)
    c0 = a if cream_from is None else min(max(a, cream_from), b)
    if c0 > a:
        M.quad("stain", f(a, 1.55), f(c0, 1.55), f(c0, 3.10), f(a, 3.10))
    if c0 < b:
        M.quad("stain", f(c0, 1.55), f(b, 1.55), f(b, CREAM[0]), f(c0, CREAM[0]))
        M.quad("stain", f(c0, CREAM[1]), f(b, CREAM[1]), f(b, 3.10), f(c0, 3.10))
        holes = [rrect(w[0], w[1], WIN[0], WIN[1], WIN_R) for w in wins]
        M.holes("cream", rect(c0, b, CREAM[0], CREAM[1]), holes, f)
        for w, h in zip(wins, holes):
            M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
            M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            if w[2] is not None:
                xm = w[0] + (w[1] - w[0]) * w[2]
                M.quad("reveal", A(xm - 0.0375, s * (FLAT - 0.025), WIN[0]), A(xm + 0.0375, s * (FLAT - 0.025), WIN[0]),
                       A(xm + 0.0375, s * (FLAT - 0.025), WIN[1]), A(xm - 0.0375, s * (FLAT - 0.025), WIN[1]))

def kq_door(M, s, d, half=0.65, jamb=0.05):
    """Recessed double sliding door, leaves red below and ivory above with a narrow window each (opens, scriptable)."""
    x0, x1 = d - half, d + half
    z0, z1 = 1.08, DOOR_TOP
    f = lambda u, v: A(u, s * FLAT, v)
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        side_strip(M, "stain", s, ja, jb, 1.05, 1.55)
        M.quad("stain", f(ja, 1.55), f(jb, 1.55), f(jb, CREAM[0]), f(ja, CREAM[0]))
        M.quad("cream", f(ja, CREAM[0]), f(jb, CREAM[0]), f(jb, CREAM[1]), f(ja, CREAM[1]))
        M.quad("stain", f(ja, CREAM[1]), f(jb, CREAM[1]), f(jb, 3.10), f(ja, 3.10))
    M.quad("stain", f(x0, z1), f(x1, z1), f(x1, 3.10), f(x0, 3.10))
    side_strip(M, "stain", s, x0, x1, 1.05, z0)
    yl = s * (FLAT - DI)
    g = lambda u, v: A(u, yl, v)
    wins = [(d - 0.49, d - 0.16), (d + 0.16, d + 0.49)]
    for la, lb, dirn in ((x0, d, -1), (d, x1, 1)):
        with leaf(M, s, la, lb, dirn, group=("door", s, round(d, 3)), y=FLAT - DI):
            side_strip(M, "leaf", s, la, lb, z0, 1.55, inset=DI)
            M.quad("leaf", g(la, 1.55), g(lb, 1.55), g(lb, CREAM[0]), g(la, CREAM[0]))
            holes = [rrect(a, b, DOOR_WIN[0], DOOR_WIN[1], DOOR_R) for a, b in wins if a >= la - 1e-6 and b <= lb + 1e-6]
            M.holes("cream", rect(la, lb, CREAM[0], z1), holes, g)
            for h in holes:
                M.fan("glass", [A(u, yl - s * 0.01, v) for u, v in h])
            e0, e1 = (d - 0.01, d) if lb <= d + 1e-9 else (d, d + 0.01)
            side_strip(M, "black", s, e0, e1, z0, z1, inset=DI - 0.004)
    zs = [z0] + [z for z in K.HZ if z0 < z < z1] + [z1]
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("reveal", A(xe, s * K.oy(a), a), A(xe, s * K.oy(b), b), A(xe, s * (K.oy(b) - DI), b), A(xe, s * (K.oy(a) - DI), a))
    for z in (z0, z1):
        M.quad("reveal", A(x0, s * K.oy(z), z), A(x1, s * K.oy(z), z), A(x1, s * (K.oy(z) - DI), z), A(x0, s * (K.oy(z) - DI), z))

def side_display(M, s, x0=11.30, x1=12.10):
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(x0, x1, 2.975, 3.125)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(x0 + 0.05, x1 - 0.05, 3.00, 3.10)])

def sill(M, xa, xb):
    """Red body side below the floor line, 0.90 to 1.05 m, with the ends closed."""
    for s in (-1, 1):
        M.quad("stain", A(xa, s * 1.36, 0.90), A(xb, s * 1.36, 0.90), A(xb, s * 1.36, 1.05), A(xa, s * 1.36, 1.05))
    for xe in (xa, xb):
        M.quad("stain", A(xe, -1.36, 0.90), A(xe, 1.36, 0.90), A(xe, 1.36, 1.05), A(xe, -1.36, 1.05))
    M.quad("dark", A(xa, -1.36, 0.90), A(xb, -1.36, 0.90), A(xb, 1.36, 0.90), A(xa, 1.36, 0.90))

# ---------- cab front ----------
KINKS = (1.58, 1.93, 3.15)
def xf(z):
    """Face position: upright below the ivory band's top, leaning back above it (side drawing)."""
    return 0.30 if z < 1.93 else 0.30 + (z - 1.93) * 0.15

# face outline (R0), a ring 0.12 m behind it (R1) and the body section at XN (R2), same point count each
R0H = [(1.30, 0.90), (1.30, 1.05), (1.31, 1.20), (1.31, 1.55), (1.31, 3.10), (1.28, 3.28), (1.18, 3.39), (0.95, 3.445), (0.50, 3.46), (0.0, 3.465)]
R1H = [(1.36, 0.90), (1.37, 1.05), (1.38, 1.20), (1.385, 1.55), (1.385, 3.10), (1.35, 3.29), (1.24, 3.42), (0.96, 3.50), (0.50, 3.53), (0.0, 3.535)]
R2H = [(1.36, 0.90)] + HALFK
XN = 0.90

def split_at(half, zs=KINKS):
    out = [half[0]]
    for (y0, z0), (y1, z1) in zip(half, half[1:]):
        for z in (zs if z1 > z0 else reversed(zs)):
            if min(z0, z1) + 1e-6 < z < max(z0, z1) - 1e-6:
                f = (z - z0) / (z1 - z0); out.append((y0 + (y1 - y0) * f, z))
        out.append((y1, z1))
    return out

def clip_poly(poly, zmin=None, zmax=None):
    out = []
    for p in clipz(poly, zmin, zmax):
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
    return out

def arc_top(y0, y1, z0, z1, rt, n=6):
    """Top of a panel with rounded top corners: from (y0, z0) up, across and down to (y1, z0)."""
    pts = [(y0, z0)]
    for cy, cz, a0 in ((y0 + rt, z1 - rt, 180), (y1 - rt, z1 - rt, 90)):
        for k in range(n + 1):
            t = np.radians(a0 - 90 * k / n)
            pts.append((cy + rt * np.cos(t), cz + rt * np.sin(t)))
    pts.append((y1, z0))
    return pts

# face layout, +y is the viewer's left (the gangway door side), measured off the front drawing and the photos
BL_U, BL_Z0, BL_Z1, BL_R = 1.30, 1.93, 3.41, 0.25
BLACK_TOP = arc_top(-BL_U, BL_U, BL_Z0, BL_Z1, BL_R)        # black glazed upper half
BLACK = BLACK_TOP[::-1]                                     # same outline as a closed polygon
DOORWIN = rrect(0.54, 1.22, 1.99, 2.80, 0.04)               # window in the gangway door
SCREEN = rrect(-1.22, 0.41, 1.99, 2.80, 0.05)               # windscreen in front of the driver
NUMBER = rect(0.58, 0.93, 3.03, 3.24)                       # display over the gangway door
TYPE = rect(0.05, 0.34, 3.03, 3.24)                         # service type display
DEST = rect(-0.98, -0.15, 3.03, 3.24)                       # destination display
HEADL = {s: rrect(*sorted((s * 0.99, s * 1.19)), 3.04, 3.19, 0.05) for s in (-1, 1)}
LAMP = {s: rrect(*sorted((s * 0.67, s * 1.11)), 1.19, 1.36, 0.08, 3) for s in (-1, 1)}   # oval express / tail lamps
DOOR_U = (0.475, 1.27)                                      # gangway door edges
DOOR_Z0 = 1.09
LOGO_BOX = (0.15, 1.14, 1.66, 1.89)                         # "1000" on the ivory band, viewer's right (u = viewer's right, y = -u)

def logo_tris():
    """'1000' traced from a bold oblique font, as triangles in (u, v) metres fitted into LOGO_BOX (u = viewer's right)."""
    from PIL import Image, ImageDraw, ImageFont
    import cv2, mapbox_earcut as earcut
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf", 400)
    im = Image.new("L", (1400, 520), 0); d = ImageDraw.Draw(im)
    d.text((40, 40), "1000", fill=255, font=fnt)
    m = np.array(im) > 127
    ys, xs = np.nonzero(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape
    cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hier = hier[0]; out = []
    for i, c in enumerate(cs):
        if hier[i][3] != -1: continue
        rings = [c]; j = hier[i][2]
        while j != -1: rings.append(cs[j]); j = hier[j][0]
        polys = [cv2.approxPolyDP(r, 2.0, True)[:, 0, :].astype(float) for r in rings]
        polys = [p for p in polys if len(p) >= 3]
        verts = np.concatenate(polys); ends = np.cumsum([len(p) for p in polys]).astype(np.uint32)
        tri = np.asarray(earcut.triangulate_float64(verts, ends)).reshape(-1, 3)
        out.append(verts[tri])
    T = np.concatenate(out)
    u0, u1, v0, v1 = LOGO_BOX
    u = u0 + T[..., 0] / w * (u1 - u0); v = v1 - T[..., 1] / h * (v1 - v0)
    return np.stack([u, v], -1)

def build_cab(M, lights):
    R0, R1, R2 = loop(split_at(R0H)), loop(split_at(R1H)), loop(split_at(R2H))
    assert len(R0) == len(R1) == len(R2)
    P0 = [A(xf(z), y, z) for y, z in R0]
    P1 = [A(0.12 + xf(z), y, z) for y, z in R1]
    P2 = [A(XN, y, z) for y, z in R2]

    def band_mat(z):
        if z < KINKS[0]: return "stain"
        if z < KINKS[1]: return "cream"
        if z < KINKS[2]: return "black"
        return "stain"
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        zm = (P0[i][2] + P0[j][2]) / 2
        M.quad(band_mat(zm), P0[i], P0[j], P1[j], P1[i])
        M.quad("roof" if min(P1[i][2], P1[j][2]) >= 3.39 else "stain", P1[i], P1[j], P2[j], P2[i])
    face = lambda u, v: A(xf(v), u, v)
    outline = R0
    # red lower half with the lamp openings, ivory band, red top round the black glazed half
    M.holes("stain", clip_poly(outline, zmax=KINKS[0]), [LAMP[-1], LAMP[1]], face)
    M.holes("cream", clip_poly(outline, zmin=KINKS[0], zmax=KINKS[1]), [], face)
    up = clip_poly(outline, zmin=BL_Z0)
    # rotate so the clipped outline runs from its bottom point on -y over the top to its bottom point on +y
    ib = [k for k, (u, v) in enumerate(up) if abs(v - BL_Z0) < 1e-9]
    k0 = min(ib, key=lambda k: up[k][0]); k1 = max(ib, key=lambda k: up[k][0])
    seq = up[k0:] + up[:k0]
    if seq[1][1] <= BL_Z0 + 1e-9: seq = [seq[0]] + seq[1:][::-1]
    seq = seq[:seq.index(up[k1]) + 1]
    M.holes("stain", seq + BLACK_TOP[::-1], [], face)
    # black glazed half: door window, windscreen, three displays, two headlights
    M.holes("black", BLACK, [DOORWIN, SCREEN, NUMBER, TYPE, DEST, HEADL[-1], HEADL[1]], face)
    D = 0.04
    for w in (DOORWIN, SCREEN):
        M.ring_wall("black", [face(u, v) for u, v in w], [A(xf(v) + D, u, v) for u, v in w])
        M.fan("cabgl", [A(xf(v) + D, u, v) for u, v in w])
    for d in (NUMBER, TYPE, DEST):
        M.ring_wall("black", [face(u, v) for u, v in d], [A(xf(v) + 0.03, u, v) for u, v in d])
        M.fan("led_o", [A(xf(v) + 0.03, u, v) for u, v in d])
    lit = lights == "head"
    for s in (-1, 1):
        h = HEADL[s]
        M.ring_wall("black", [face(u, v) for u, v in h], [A(xf(v) + 0.03, u, v) for u, v in h])
        M.fan("head" if lit else "headoff", [A(xf(v) + 0.03, u, v) for u, v in h])
    g = lambda u, v, e=D - 0.012: A(xf(v) + e, u, v)
    for wy in (-1.10, -0.35):     # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.05), g(wy + 0.60, 2.09), 0.03, 0.02)
    M.bar("dark", g(0.62, 2.05), g(1.12, 2.08), 0.03, 0.02)
    # gangway door edges: thin dark seams in the red and the ivory below the black half, a dark line up the black half
    sx = lambda u, v: A(xf(v) - 0.004, u, v)
    for u in DOOR_U:
        M.fan("dark", [sx(uu, vv) for uu, vv in rect(u - 0.007, u + 0.007, DOOR_Z0, BL_Z0)])
    M.fan("dark", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.007, DOOR_U[1] + 0.007, DOOR_Z0 - 0.014, DOOR_Z0)])
    M.fan("equip", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.006, DOOR_U[0] + 0.006, BL_Z0 + 0.02, BL_Z1 - 0.05)])
    # "1000" in black on the ivory band (viewer's right: u is the viewer's right, so y = -u)
    for t in logo_tris():
        M.tri("black", *[A(xf(v) - 0.004, -u, v) for u, v in t])
    # oval express / tail lamps: set in, one lens each (the tail lamp sits inside the express lamp)
    for s in (-1, 1):
        lp = LAMP[s]
        M.ring_wall("black", [face(u, v) for u, v in lp], [A(xf(v) + 0.035, u, v) for u, v in lp])
        M.fan("headoff" if lit else "tail", [A(xf(v) + 0.035, u, v) for u, v in lp])
    # silver skirt round a dark coupler pocket, the coupler and its lower cover
    SK = [(-1.20, 0.20), (1.20, 0.20), (1.20, 0.90), (0.64, 0.90), (0.64, 0.29), (-0.64, 0.29), (-0.64, 0.90), (-1.20, 0.90)]
    M.holes("skirt", SK, [], lambda u, v: A(0.37, u, v))
    M.ring_wall("skirt", [A(0.37, y, z) for y, z in SK], [A(0.95, y * 1.02, z) for y, z in SK])
    M.box("black", 0.80, 0.86, -0.64, 0.64, 0.29, 0.90)
    M.box("dark", 0.06, 0.82, -0.12, 0.12, 0.70, 0.84, faces="top")
    M.box("equip2", -0.05, 0.08, -0.22, 0.22, 0.62, 0.92)
    M.box("skirt", 0.36, 0.48, -0.30, 0.30, 0.34, 0.52)
    for sg in (-1, 1): M.box("dark", 0.10, 0.80, sg * 0.30, sg * 0.40, 0.55, 0.62)   # air hoses

def cab_interior(M, XP=1.62):
    M.quad("floor", A(0.40, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.40, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.62, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.62, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    # driver's desk across the driver's side only; the gangway side is left clear behind its door
    M.extrude_xz("desk", [(0.38, FLOOR), (0.97, FLOOR), (0.97, 1.92), (0.74, 2.04), (0.38, 1.99)], -1.22, 0.42)
    M.box("dark", 1.05, 1.38, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.34, 1.42, -0.85, -0.45, 1.62, 2.35)

# ---------- running gear and roof ----------
BOGIES = (3.00, 15.00)     # bogie centres 12.0 m apart, wheelbase 2.1 m (side drawing)

def bogie(M, bc, motored):
    """Blocky bogie on 1,435 mm gauge: side frames, bolster, four round wheels, axle boxes."""
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.30, 0.66), (bc - 0.60, 0.66), (bc - 0.42, 0.52), (bc + 0.42, 0.52), (bc + 0.60, 0.66),
                               (bc + 1.30, 0.66), (bc + 1.30, 0.84), (bc - 1.30, 0.84)], s * 0.92, s * 1.06)
        for wx in (bc - 1.05, bc + 1.05):
            # wheels 1,360 mm back to back, 125 mm wide: treads run on 1,435 mm gauge
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, 0.43 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(0.43, s * 0.68), rim(0.43, s * 0.805))
            M.fan("wheel", rim(0.43, s * 0.805))
            M.fan("wheel", rim(0.46, s * 0.68))
            M.box("dark", wx - 0.16, wx + 0.16, s * 0.88, s * 1.12, 0.33, 0.55)
        M.box("rubber", bc - 0.24, bc + 0.24, s * 0.72, s * 1.20, 0.84, 1.04, faces="top")
    M.box("bogie", bc - 0.28, bc + 0.28, -0.92, 0.92, 0.56, 0.74)
    for wx in (bc - 1.05, bc + 1.05):
        M.prism("wheel", "y", wx, 0.43, 0.08, -0.92, 0.92, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.42, bc + side * 0.88, -0.45, 0.45, 0.32, 0.62)

def under(M, ctype, x0):
    """Underfloor equipment as plain boxes and tanks, laid out after the side drawing."""
    M.box("black", x0, END1 - 0.15, -1.18, 1.18, 0.86, 0.90, faces="all")
    def eq(a, b, z0, m="equip", yw=1.14): M.box(m, a, b, -yw, yw, z0, 0.86)
    def tank(a, b, zc=0.66, r=0.15):
        for s in (-1, 1): M.prism("equip2", "x", s * 0.76, zc, r, a, b, n=6, rot=np.pi / 6)
    if ctype == "Mc":      # Muc / Msc: traction inverter and its gear
        eq(4.6, 5.5, 0.48, "equip2"); eq(5.8, 8.6, 0.40); eq(8.9, 10.2, 0.50, "equip2"); eq(10.5, 12.4, 0.44); tank(12.6, 13.6)
    elif ctype == "Tp":    # Tpu / Tps: auxiliary power supply, compressor, batteries
        eq(4.8, 6.2, 0.50, "equip2"); eq(6.5, 9.4, 0.44); tank(9.7, 10.8); eq(11.1, 13.2, 0.52, "equip2")
    else:                  # M1 / M2
        eq(4.7, 6.1, 0.50, "equip2"); eq(6.4, 9.3, 0.40); eq(9.6, 11.2, 0.48, "equip2"); eq(11.5, 13.4, 0.44)
    for bc in BOGIES: bogie(M, bc, ctype != "Tp")

def panto(M, px, knee, raised=True):
    """Single arm pantograph built from bars; knee = +1 or -1, the way the knee points along the car."""
    zb = -0.05    # the kit's pantograph sits on a 3.655 m roof; this roof is 3.60 m
    for dx in (-0.72, 0.72):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.56 - 0.07, s * 0.56 + 0.07, 3.62 + zb, 3.82 + zb, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.82, px + 0.82, s * 0.50, s * 0.62, 3.82 + zb, 3.88 + zb)
    for dx in (-0.72, 0.72): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.62, 0.62, 3.82 + zb, 3.88 + zb)
    kp = (px + knee * 0.95, 0.0, 4.36 + zb); head = (px - knee * 0.05, 0.0, 4.96 + zb)
    M.bar("panto", (px - knee * 0.55, 0.0, 3.94 + zb), kp, 0.06, 0.36)
    M.bar("panto", kp, head, 0.05, 0.05)
    M.box("dark", head[0] - 0.18, head[0] + 0.18, -0.70, 0.70, 4.95 + zb, 5.00 + zb)

def vent(M, a, b):
    M.box("roof", a, b, -0.36, 0.36, 3.55, 3.74, faces="top")
    M.box("grille", a + 0.06, b - 0.06, -0.30, 0.30, 3.74, 3.745, faces="top")

def antenna_frame(M, a, b, cells=1):
    """Rectangular train radio antenna frame on the cab roof (side drawing)."""
    zt = 3.90
    for x in np.linspace(a, b, cells + 1):
        M.bar("dark", (x, 0.0, 3.57), (x, 0.0, zt), 0.04, 0.04)
    M.bar("dark", (a - 0.02, 0.0, zt), (b + 0.02, 0.0, zt), 0.04, 0.04)
    M.box("dark", a, b, -0.12, 0.12, 3.56, 3.62, faces="top")

def gear(M, ctype, cab):
    roof_gear(M, False, ac=(7.95, 11.45), vents=(), z=3.52)
    if cab:
        vent(M, 4.67, 5.24)
        antenna_frame(M, 1.83, 3.27, cells=3)
        antenna_frame(M, 5.48, 6.09, cells=1)
    else:
        vent(M, 4.85, 5.40); vent(M, 12.57, 13.14)
    if ctype == "Tp":
        panto(M, 2.80, -1); panto(M, 15.20, 1)
        for a, b in ((0.88, 1.50), (16.50, 17.12)):    # lightning arresters / fuse boxes beside the pantographs
            M.box("roof", a, b, -0.22, 0.22, 3.56, 3.70, faces="top")

# ---------- whole car ----------
DOORS = [3.595, 9.000, 14.405]
MID_WINS = {(END0, 2.895): [(0.605, 2.060, None)], (4.295, 8.295): [(5.135, 7.460, 0.5)],
            (9.705, 13.705): [(10.540, 12.865, 0.5)], (15.105, END1): [(15.940, 17.395, None)]}
CREW = 1.29
CAB_WINS = {(1.60, 2.895): [(1.890, 2.200, None)], (4.295, 8.295): [(5.135, 7.460, 0.5)],
            (9.705, 13.705): [(10.540, 12.865, 0.5)], (15.105, END1): [(15.940, 17.395, None)]}

def build_car(kind, ctype, lights="head"):
    M = Mesh(); cab = kind == "cab"
    wins = CAB_WINS if cab else MID_WINS
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            kq_panel(M, s, XN, CREW - 0.31, [], cream_from=99)
            door(M, s, CREW, half=0.26, jamb=0.05, single=True, opens=False, leaf_win=(1.89, 2.69), z1=2.85,
                 wins=[(CREW - 0.18, CREW + 0.18)])                                  # crew door, stays shut
            M.box("dark", CREW - 0.26, CREW + 0.26, s * 1.22, s * 1.38, 0.95, 0.99)  # cab door step
        for d in DOORS: kq_door(M, s, d)
        for (a, b), w in sorted(wins.items()):
            kq_panel(M, s, a, b, w, cream_from=1.75 if cab else None)
        side_display(M, s)
    roof_strip(M, x_start, END1, prof=PROF)
    M.quad("dark", A(x_start, -1.36, 1.05), A(END1, -1.36, 1.05), A(END1, 1.36, 1.05), A(x_start, 1.36, 1.05))
    sill(M, x_start, END1)
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 1.64 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, DOORS, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, DOORS, winlist, door_top=DOOR_TOP)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in DOORS): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights); cab_interior(M)
    under(M, ctype, XN + 0.05 if cab else END0 + 0.15)
    gear(M, ctype, cab)
    return M

CARS = {   # type: (kind, ctype, lights)
    "deha_muc": ("cab", "Mc", "head"),
    "saha_tpu": ("mid", "Tp", None),
    "deha_m2u": ("mid", "M", None),
    "deha_m1u": ("mid", "M", None),
    "deha_m1s": ("mid", "M", None),
    "deha_m2s": ("mid", "M", None),
    "saha_tps": ("mid", "Tp", None),
    "deha_msc": ("cab", "Mc", "tail"),
}
# car 1 (Muc, Uraga end) to car 8 (Msc, Shinagawa end), 3rd to 5th batch formation; car 8 is turned round
FORMATION = ["deha_muc", "saha_tpu", "deha_m2u", "deha_m1u", "deha_m1s", "deha_m2s", "saha_tps", "deha_msc"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0, length=K.CARLEN))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
