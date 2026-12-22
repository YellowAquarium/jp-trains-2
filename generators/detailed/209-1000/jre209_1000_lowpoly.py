"""JR East 209-1000 (Joban Line / Chiyoda Line through service, later Chuo Line rapid), simplified low poly, 10-car set
-> one .glb per car plus formation.json.   usage: python jre209_1000_lowpoly.py OUTDIR

Built from the E231-800 generator, since the E231-800 copied the 209-1000's body and cab; the differences are:
- single-pane side windows (the 209-1000 has drop windows and fixed windows, each one pane, no centre mullion);
- Chuo Line livery: one orange band under the windows, broken at the doors, and one orange band along the top of the
  sides above the side destination display; no bands on the cab side ahead of the crew door or on the crew door;
  one orange band across the cab front;
- the roof and the top of the cab face follow smooth curves (sampled superellipses fitted to the E231-800 outlines),
  and the cab face turns into the sides and roof through a rounded edge (four rings) instead of one bevel;
- the Chuo Line skirt: taller, with a deeper cut in the middle of its top edge and cut-off lower corners, and a small
  box hanging under the face on the gangway door side (front drawing);
- 10 cars, 6M4T: KuHa 209-1000, MoHa 209-1000 (single arm pantograph), MoHa 208-1000, SaHa 209-1000, ... KuHa 208-1000.
In the models x = 0 is the front of the car; car 1 (KuHa 209-1000, Tokyo end on the Chuo Line) leads the set.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- narrow straight-sided body: patch the kit's cross-section before anything uses it ----------
NTOP = 12     # segments in each quarter of the roof curve

def top_curve(W, zs, zt, p, q, n=NTOP):
    """quarter superellipse from the side (W, zs) to the top centre (0, zt); same parameter steps for every curve,
    so the body section, the face outline and the rings between them always have matching points"""
    out = []
    for k in range(n + 1):
        t = np.pi / 2 * k / n
        c, s = np.cos(t), np.sin(t)
        out.append((round(W * c ** (2 / p), 5) if k < n else 0.0, round(zs + (zt - zs) * s ** (2 / q), 5) if k else zs))
    return out

HALF8 = [(1.35, 1.05), (1.39, 1.20), (1.40, 1.55)] + top_curve(1.40, 3.10, 3.655, 1.95, 2.60)
K.HALF[:] = HALF8
K.PROF[:] = K.loop(HALF8)                 # in place: roof_strip and end_wall hold this list as their default
K.HZ = np.array([z for _, z in HALF8[:4]]); K.HY = np.array([y for y, _ in HALF8[:4]])
K.FLAT = 1.40
K.LIN = 1.33
K.CEIL[:] = [(K.LIN, K.LTOP), (1.16, 3.28), (0.80, 3.40), (0.0, 3.45)]
K.CEIL_LOOP[:] = K.loop(K.CEIL)
K.XSECT[:] = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR)] + [(y, z) for y, z in K.CEIL] + [(-y, z) for y, z in reversed(K.CEIL[:-1])]

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, FLOOR, END0, END1, side_strip, roof_strip, panel, door,
                         end_wall, lining, shell_interior, bench, screen, under, roof_gear, panto, write_glb)
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "chuo":  dict(c=(240, 110, 40), metal=0.0, rough=0.45),    # Chuo Line orange vermilion (as on the E233-0)
    "cabgl": dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.70),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
})

WIN = (1.86, 2.85)
BANDS = [(1.38, 1.78, "chuo")]
TOP = (3.04, 3.22)            # orange band along the top of the sides, running onto the curve where the side turns into the roof

def side_panel(M, s, a, b, wins, mat="stain", bands=BANDS):
    panel(M, s, a, b, wins, WIN, mat=mat, bands=bands)

def top_band(M, s, a, b):
    """the top band follows the body section between TOP[0] and TOP[1], 5 mm proud of the skin"""
    zs = [TOP[0]] + [z for _, z in HALF8 if TOP[0] < z < TOP[1]] + [TOP[1]]
    hz = [z for _, z in HALF8[2:]]; hy = [y for y, _ in HALF8[2:]]
    pts = [(float(np.interp(z, hz, hy)) + 0.005, z) for z in zs]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        M.quad("chuo", A(a, s * y0, z0), A(b, s * y0, z0), A(b, s * y1, z1), A(a, s * y1, z1))

def side_display(M, s):
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(9.72, 10.28, 2.92, 3.08)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.77, 10.23, 2.965, 3.035)])

def ac_dome(M, a0=8.1, a1=11.9, z=3.56, zt=3.99, w=1.12, cap=0.55, nsec=8):
    """rounded air conditioning cover: a superellipse section (half width w, top zt) swept along x, with
    quarter-ellipse ends of length cap; two fan grilles laid on its top"""
    sec = [(w * np.cos(t) ** (2 / 3.0), z + (zt - z) * np.sin(t) ** (2 / 3.0)) for t in np.linspace(0, np.pi / 2, nsec + 1)]
    sec = [(y, z0) for y, z0 in sec[:-1]] + [(0.0, zt)]
    full = [(-y, z0) for y, z0 in sec] + [(y, z0) for y, z0 in reversed(sec[:-1])]
    xs = [(a0 + cap * (1 - np.cos(t)), np.sin(t)) for t in np.linspace(0.25, np.pi / 2, 5)]
    xs += [(a1 - cap * (1 - np.cos(t)), np.sin(t)) for t in np.linspace(np.pi / 2, 0.25, 5)]
    rings = [[A(x, y * (0.55 + 0.45 * f), z + (z0 - z) * f) for y, z0 in full] for x, f in xs]
    for ra, rb in zip(rings, rings[1:]): M.ring_wall("ac", ra, rb, closed=False)
    for r, sg in ((rings[0], -1), (rings[-1], 1)):
        c = A(r[0][0] + sg * 0.01, 0.0, z + 0.02)
        for p0, p1 in zip(r, r[1:]): M.tri("ac", c, p1, p0) if sg < 0 else M.tri("ac", c, p0, p1)
    hy = [y for y, _ in reversed(sec)]; hz = [z0 for _, z0 in reversed(sec)]
    for xc in (a0 + 1.0, a1 - 1.0):
        ring = [(0.34 * np.cos(t), 0.34 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
        M.fan("grille", [A(xc + dx, dy, float(np.interp(abs(dy), hy, hz)) + 0.006) for dx, dy in ring])

# ---------- cab front ----------
KINKS = (1.06, 1.62)
def xf(z):
    if z < 1.06: return (1.06 - z) * 0.50
    if z < 1.62: return 0.0
    return (z - 1.62) * 0.085

# face outline (R0), a ring 0.12 m behind it (R1) and the body section at XN (R2), same point count each
def matched_curve(W, zs, zt, p, q):
    """the face outline curves sampled where they lie nearest each point of the body section's top curve, so the
    rings between them line up across the corner instead of twisting"""
    dense = np.array(top_curve(W, zs, zt, p, q, n=2000))
    out = []
    for y, z in top_curve(1.40, 3.10, 3.655, 1.95, 2.60):
        k = int(np.argmin(np.hypot(dense[:, 0] - y, dense[:, 1] - z)))
        out.append((round(float(dense[k, 0]), 5), round(float(dense[k, 1]), 5)))
    out[0], out[-1] = (W, zs), (0.0, zt)
    return out

R0H = [(1.31, 0.88), (1.33, 1.05), (1.36, 1.20), (1.37, 1.55)] + matched_curve(1.37, 3.10, 3.53, 4.00, 2.55)
R1H = [(1.33, 0.88), (1.345, 1.05), (1.38, 1.20), (1.39, 1.55)] + matched_curve(1.39, 3.10, 3.605, 2.15, 2.85)
CORNER_STEPS = 4     # rings in the rounded edge between the face (R0) and R1
R2H = [(1.34, 0.88)] + HALF8
XN = 0.40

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

def rounded(y0, y1, z0, z1, rb, rt, n=5):
    pts = []
    for cy, cz, r, a0 in ((y0 + rb, z0 + rb, rb, 180), (y1 - rb, z0 + rb, rb, 270), (y1 - rt, z1 - rt, rt, 0), (y0 + rt, z1 - rt, rt, 90)):
        for k in range(n + 1):
            t = np.radians(a0 + 90 * k / n)
            pts.append((cy + r * np.cos(t), cz + r * np.sin(t)))
    return pts

# +y is the viewer's left when looking at the front (the side with the gangway door)
BLACK = rounded(-1.33, 1.33, 1.67, 3.44, 0.06, 0.34, 6)
DOORWIN = rrect(0.62, 1.20, 2.17, 2.88, 0.05)           # window in the gangway door
SCREEN = rrect(-1.23, 0.48, 2.17, 2.96, 0.06)           # windscreen in front of the driver
DEST = rect(-0.43, 0.39, 3.12, 3.36)                    # destination display
NUMBER = rect(0.66, 1.06, 3.14, 3.32)                   # train number display
BOX = {s: rrect(*sorted((s * 0.62, s * 1.23)), 1.25, 1.53, 0.04) for s in (-1, 1)}   # lamp housings
BAND = ((1.22, 1.57, "chuo"),)
BAND_U = 1.31
DOOR_U = (0.56, 1.27)                                   # gangway door edges, seen as seams below the black panel
DOOR_Z0 = 1.08

def band_pieces(z0, z1):
    """band layer z0..z1 across the face, cut round the lamp housings"""
    bz0, bz1 = 1.25, 1.53
    cuts = sorted({z0, z1} | {z for z in (bz0, bz1) if z0 < z < z1})
    out = []
    for a, b in zip(cuts, cuts[1:]):
        if b <= bz0 + 1e-9 or a >= bz1 - 1e-9:
            out.append(rect(-BAND_U, BAND_U, a, b))
        else:
            for u0, u1 in ((-BAND_U, -1.23), (-0.62, 0.62), (1.23, BAND_U)):
                out.append(rect(u0, u1, a, b))
    return out

def build_cab(M, lights):
    R0, R1, R2 = loop(split_at(R0H)), loop(split_at(R1H)), loop(split_at(R2H))
    assert len(R0) == len(R1) == len(R2)
    # rounded edge: quarter-ellipse rings from the face outline R0 (tangent to the face) to R1 (tangent to the side)
    rings = []
    for k in range(CORNER_STEPS + 1):
        ph = np.pi / 2 * k / CORNER_STEPS
        w, sn = 1 - np.cos(ph), np.sin(ph)
        rings.append([A((1 - w) * xf(z0) + w * (0.12 + xf(z1)), y0 + (y1 - y0) * sn, z0 + (z1 - z0) * sn)
                      for (y0, z0), (y1, z1) in zip(R0, R1)])
    rings.append([A(XN, y, z) for y, z in R2])
    for ra, rb in zip(rings, rings[1:]):
        last = rb is rings[-1]
        for i in range(len(ra)):
            j = (i + 1) % len(ra)
            m = "roof" if last and min(rb[i][2], rb[j][2]) >= 3.27 else "stain"     # same colour line as the body roof
            M.quad(m, ra[i], ra[j], rb[j], rb[i])
    # closes the underside between the face lip and the body bottom
    M.holes("stain", [(-1.34, 0.88), (1.34, 0.88), (1.35, 1.05), (-1.35, 1.05)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v)
    notch = [(0.36, 0.88), (0.36, 0.98), (0.32, 1.02), (-0.32, 1.02), (-0.36, 0.98), (-0.36, 0.88)]
    outline = R0 + notch
    for z0, z1, hs in ((0.88, 1.06, []), (1.06, 1.62, [BOX[-1], BOX[1]]), (1.62, 3.50, [BLACK])):
        poly = clip_poly(outline, zmin=z0 if z0 > 0.88 else None, zmax=z1 if z1 < 3.50 else None)
        M.holes("stain", poly, hs, face)
    for (y0, z0), (y1, z1) in zip(notch, notch[1:]):
        M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    # black upper panel with the two windows and the two displays
    M.holes("black", BLACK, [DOORWIN, SCREEN, DEST, NUMBER], face)
    D = 0.04
    for w in (DOORWIN, SCREEN):
        M.ring_wall("black", [face(u, v) for u, v in w], [A(xf(v) + D, u, v) for u, v in w])
        M.fan("cabgl", [A(xf(v) + D, u, v) for u, v in w])
    for d in (DEST, NUMBER):
        M.ring_wall("black", [face(u, v) for u, v in d], [A(xf(v) + 0.03, u, v) for u, v in d])
        M.fan("led_o", [A(xf(v) + 0.03, u, v) for u, v in d])
    g = lambda u, v, e=D - 0.012: A(xf(v) + e, u, v)
    for wy in (-1.05, -0.35):     # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.23), g(wy + 0.60, 2.28), 0.03, 0.02)
    # Chuo band: one orange band from pillar to pillar, cut round the lamp housings
    for z0, z1, m in BAND:
        for p in band_pieces(z0, z1):
            M.holes(m, p, [], lambda u, v: A(xf(v) - 0.004, u, v))
    # gangway door edges: thin dark seams in the silver and the band below the black panel
    sx = lambda u, v: A(xf(v) - 0.006, u, v)
    for u in DOOR_U:
        M.fan("dark", [sx(uu, vv) for uu, vv in rect(u - 0.008, u + 0.008, DOOR_Z0, 1.62)])
    M.fan("dark", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.008, DOOR_U[1] + 0.008, DOOR_Z0 - 0.016, DOOR_Z0)])
    # the door's inner edge carries on up the black panel, between the door window and the windscreen (photo)
    M.fan("equip", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.006, DOOR_U[0] + 0.006, 1.70, 3.40)])
    # lamp housings: set in, framed, tail lamp on the outside, headlight on the inside
    lit = lights == "head"
    for s in (-1, 1):
        box = BOX[s]
        M.ring_wall("black", [face(u, v) for u, v in box], [A(xf(v) + 0.05, u, v) for u, v in box])
        M.fan("black", [A(xf(v) + 0.05, u, v) for u, v in box])
        ha, hb = sorted((s * 0.67, s * 0.91)); ta, tb = sorted((s * 0.94, s * 1.17))
        M.fan("head" if lit else "headoff", [A(xf(v) + 0.045, u, v) for u, v in rrect(ha, hb, 1.30, 1.48, 0.03, 1)])
        M.fan("tailoff" if lit else "tail", [A(xf(v) + 0.045, u, v) for u, v in rrect(ta, tb, 1.30, 1.48, 0.02, 1)])
    # coupler and its cover
    M.box("black", 0.30, 0.32, -0.36, 0.36, 0.66, 1.02)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.76, 0.90, faces="top")
    M.box("equip2", -0.04, 0.07, -0.22, 0.22, 0.72, 0.94)
    for sg in (-1, 1): M.box("dark", 0.07, 0.30, sg * 0.20, sg * 0.34, 0.84, 0.92)
    # skirt with the dip in the middle of its top edge
    # Chuo Line skirt, from the front drawing: top edge 0.69, a cut in the middle sloping from +-0.73 down to +-0.61 at
    # 0.54 then straight down to 0.47, lower corners cut off from (1.33, 0.29) to (1.19, 0.12)
    SK = [(-1.19, 0.12), (1.19, 0.12), (1.33, 0.29), (1.33, 0.69), (0.73, 0.69), (0.61, 0.54), (0.61, 0.47), (-0.61, 0.47),
          (-0.61, 0.54), (-0.73, 0.69), (-1.33, 0.69), (-1.33, 0.29)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.04, 0.92), (0.16, 1.0), (0.58, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.04, u * 0.92, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.25, 0.60, -1.25, 1.25, 0.66, 0.88)
    M.box("dark", 0.02, 0.16, 0.88, 1.06, 0.66, 0.80)       # small box hanging under the face, gangway door side (drawing)
    for yb in (-0.9, 0.9): M.box("dark", 0.55, 0.85, yb - 0.06, yb + 0.06, 0.60, 0.88)

def cab_interior(M, XP=1.50):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.30, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.30, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    # driver's desk across the driver's side only; the gangway side is left clear behind its door
    M.extrude_xz("desk", [(0.26, FLOOR), (0.85, FLOOR), (0.85, 1.92), (0.62, 2.06), (0.26, 2.00)], -1.25, 0.45)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)

# ---------- whole car ----------
CREW = 1.12
CAB_DOORS = [2.92, 7.45, 12.50, 17.50]
CAB_WINS = {(1.48, 2.22): [], (3.62, 6.75): [(4.42, 5.96, None)], (8.15, 11.80): [(8.96, 11.00, None)],
            (13.20, 16.80): [(13.99, 16.04, None)], (18.20, END1): [(19.03, 19.71, None)]}
MID_DOORS = [2.50, 7.50, 12.50, 17.50]
MID_WINS = {(END0, 1.80): [(0.33, 1.01, None)], (3.20, 6.80): [(3.97, 6.02, None)], (8.20, 11.80): [(8.98, 11.02, None)],
            (13.20, 16.80): [(13.98, 16.03, None)], (18.20, END1): [(18.99, 19.67, None)]}

def build_car(kind, ctype, with_panto=False, lights="head"):
    M = Mesh(); cab = kind == "cab"
    doors, wins = (CAB_DOORS, CAB_WINS) if cab else (MID_DOORS, MID_WINS)
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            side_panel(M, s, XN, CREW - 0.36, [], bands=())
            door(M, s, CREW, half=0.30, jamb=0.06, single=True, opens=False)   # crew door, plain stainless
            M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.38, 0.78, 0.82)      # cab door step
        for d in doors: door(M, s, d)
        for (a, b), w in sorted(wins.items()):
            side_panel(M, s, a, b, w)
        side_display(M, s)
        top_band(M, s, CREW - 0.36 if cab else END0, END1)
    roof_strip(M, x_start, END1, prof=PROF)
    M.quad("dark", A(x_start, -1.35, 1.05), A(END1, -1.35, 1.05), A(END1, 1.35, 1.05), A(x_start, 1.35, 1.05))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 1.52 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, doors, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights); cab_interior(M)
    under(M, ctype, 0.6 if cab else 0.4)
    ac_dome(M)                     # in place of the kit's box unit; no roof vents
    if cab:                        # train radio aerial, as the kit's roof_gear puts it
        M.box("dark", 1.30, 1.70, -0.18, 0.18, 3.62, 3.66, faces="top")
        M.bar("dark", (1.50, 0.0, 3.66), (1.50, 0.0, 3.98), 0.05, 0.04)
    if with_panto: panto(M, 16.6)
    return M

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_209_1000": ("cab", "Tc", False, "head"),
    "moha_209_1000": ("mid", "M", True, None),
    "moha_208_1000": ("mid", "Mp", False, None),
    "saha_209_1000": ("mid", "T", False, None),
    "kuha_208_1000": ("cab", "Tc", False, "tail"),
}
# car 1 (Tokyo end on the Chuo Line) to car 10 (Takao end); car 10 is turned round
FORMATION = ["kuha_209_1000", "moha_209_1000", "moha_208_1000", "saha_209_1000", "moha_209_1000", "moha_208_1000",
             "saha_209_1000", "moha_209_1000", "moha_208_1000", "kuha_208_1000"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pt, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
