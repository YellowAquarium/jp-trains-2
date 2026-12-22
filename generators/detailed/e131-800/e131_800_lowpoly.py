"""JR East E131-800 (Senseki Line, Sendai area), simplified low poly, 4-car set N1 -> one .glb per car plus
formation.json.   usage: python e131_800_lowpoly.py OUTDIR

Built with the shared low poly kit, like the 209-2100 and E233 sets, with:
- the wide E131 body (2.95 m): the lower body curving in to the sill, straight sides, and a full, rounded roof
  shoulder (front view of the E131-0 drawing and of the E131-800 model set);
- the E131-800 cab front, which has no gangway door: a white frame round a black panel, a three part windscreen
  (two pillars, a slightly larger centre pane with the destination display at its top), headlights in the top
  outer corners of the side panes, the Senseki dot pattern in two blues on the lower black panel, a white band below
  it, and a dark skirt (snowplough) under the coupler; the cab corners are one rounded edge all the way round, as on
  the E233 sets;
- doors, windows and the side view from the E131-0 drawing, which has the same body layout as the E131-800 model
  set: a crew door, then four double doors a side; the door windows have rounded corners (E131-800 only);
- the Senseki livery: a blue line over sky blue under the windows (broken at the doors), sky blue over a blue line
  along the top of the side;
- formation N1 from the Ishinomaki end: KuMoHa E131-801, SaHa E131-801, MoHa E130-801, KuHa E130-801; one single
  arm pantograph each on the KuMoHa E131 and the MoHa E130; a toilet in the KuMoHa E131.
In the models x = 0 is the front of the car; car 1 (KuHa E130, Aoba-dori end) leads the set.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- wide body (2.95 m), lower body down to the sill at 0.89 m, full roof shoulder ----------
def _smooth_arc(half, i0=3, sub=3):
    pts = [np.array(p, float) for p in half[i0:]]
    ext = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    out = [tuple(half[k]) for k in range(i0)]
    for k in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[k - 1], ext[k], ext[k + 1], ext[k + 2]
        for j in range(sub):
            t = j / sub
            q = 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((round(float(q[0]), 5), round(float(q[1]), 5)))
    out.append(tuple(half[-1]))
    return out
SILL = 0.89
HALF131 = _smooth_arc([(1.27, SILL), (1.36, 1.10), (1.43, 1.32), (1.475, 1.55), (1.475, 3.10), (1.468, 3.24), (1.44, 3.36),
                       (1.375, 3.46), (1.24, 3.545), (0.95, 3.60), (0.50, 3.622), (0.0, 3.625)], i0=4, sub=2)
K.HALF[:] = HALF131
K.PROF[:] = K.loop(HALF131)
K.HZ = np.array([z for _, z in HALF131[:4]]); K.HY = np.array([y for y, _ in HALF131[:4]])
K.DOOR_R = 0.11       # the E131-800's door windows have well rounded corners (model set description)

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, loft, pw, FLOOR, FLAT, LIN, END0, END1, panel,
                         door, end_wall, lining, shell_interior, screen, under, roof_gear, panto, write_glb, side_strip)
PROF = K.PROF

MAT.update({
    "sky":     dict(c=(18, 150, 214), metal=0.0, rough=0.45),   # Senseki sky blue (photos)
    "navy":    dict(c=(72, 70, 160), metal=0.0, rough=0.45),    # Senseki blue line, a purple blue (photos)
    "dotsky":  dict(c=(28, 170, 230), metal=0.0, rough=0.40),   # light blue dots on the cab front (head-on photo)
    "dotblue": dict(c=(22, 92, 168), metal=0.0, rough=0.40),    # darker blue dots
    "cabgl":   dict(c=(12, 18, 26), metal=0.3, rough=0.05, alpha=0.74),
    "headoff": dict(c=(226, 228, 228), metal=0.3, rough=0.2),
    "coupler": dict(c=(112, 112, 114), metal=0.5, rough=0.45),
    "skirt":   dict(c=(38, 40, 44), metal=0.2, rough=0.5),      # dark grey skirt (photos)
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "idplate": dict(c=(200, 204, 206), metal=0.0, rough=0.4),  # ATACS ID display (light, with dark figures)
    "seat":    dict(c=(40, 58, 120), metal=0.0, rough=0.85),    # dark blue cushions (press release)
    "seatback": dict(c=(70, 160, 215), metal=0.0, rough=0.85),  # sky blue seat backs (press release)
    "toilet":  dict(c=(222, 222, 216), metal=0.0, rough=0.5),
})

WIN = (1.87, 2.87)                                  # side window bottom and top (E131-0 drawing)
BANDS = [(1.39, 1.63, "sky"), (1.63, 1.75, "navy")]  # under the windows: blue line over sky blue (photos, drawing heights)
TOP = [(3.00, 3.08, "navy"), (3.08, 3.18, "sky")]    # along the top of the side: sky blue over a blue line
DISP = (9.55, 10.25, 3.00, 3.18)                     # side destination display, in the top band (drawing)

def hy(z): return float(np.interp(z, [p[1] for p in HALF131], [p[0] for p in HALF131]))

def top_bands(M, s, a, b):
    """sky blue and blue along the top of the side, the length of the car, broken round the side display"""
    spans = [(a, b)]
    if a < DISP[0] - 0.04 and b > DISP[1] + 0.04: spans = [(a, DISP[0] - 0.04), (DISP[1] + 0.04, b)]
    for z0, z1, m in TOP:
        zs = [z0] + [z for _, z in HALF131 if z0 < z < z1] + [z1]
        for za, zb in zip(zs, zs[1:]):
            ya, yb = s * (hy(za) + 0.005), s * (hy(zb) + 0.005)
            for x0, x1 in spans: M.quad(m, A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))

def side_display(M, s):
    x0, x1, z0, z1 = DISP
    y = lambda z, e: s * (hy(z) + e)
    M.quad("black", A(x0, y(z0, .007), z0), A(x1, y(z0, .007), z0), A(x1, y(z1, .007), z1), A(x0, y(z1, .007), z1))
    a, b = z0 + 0.03, z1 - 0.03
    M.quad("led_o", A(x0 + .04, y(a, .010), a), A(x1 - .04, y(a, .010), a), A(x1 - .04, y(b, .010), b), A(x0 + .04, y(b, .010), b))

def side_panel(M, s, a, b, wins):
    """wall between doors; wins: (x0, x1, mullion fraction or None)"""
    panel(M, s, a, b, wins, WIN, bands=BANDS)

def sill(M, s, a, b):
    """the lower body below 1.05 m, down to the sill, the length of the car"""
    side_strip(M, "stain", s, a, b, SILL, 1.05)

# ---------- cab front ----------
# u = metres right of the centre line as you face the front, so y = -u. Heights and widths read off the model set's
# head-on view (ref3) and the head-on photo (ref6), with the E131-0 drawing's front view for the outline.
# xf(z): how far the face sits back from its foremost point (side views of the model set): upright below the
# windscreen, the windscreen leaning back, the frame curving back into the roof at the top
XFZ = [(SILL, 0.025), (1.00, 0.005), (1.15, 0.0), (1.90, 0.0), (2.40, 0.03), (2.90, 0.075), (3.25, 0.13), (3.45, 0.18),
       (3.54, 0.22), (3.60, 0.27), (3.625, 0.31)]
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
NOSE = 0.42          # where the white wrap of the rounded cab corner meets the stainless side
R2H = list(HALF131)
ROUND, ROUND_TOP, SIDE, NSEG = 0.06, 0.045, 0.08, 6
def _offset_in(pts, ds):
    P = np.array(pts, float); out = []
    for i in range(len(P)):
        n = np.zeros(2)
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < len(P):
                t = P[b] - P[a]; t /= np.linalg.norm(t); n += np.array([t[1], -t[0]])
        n /= np.linalg.norm(n); q = P[i] - n * ds[i]
        out.append((max(0.0, round(float(q[0]), 5)), round(float(q[1]), 5)))
    out[-1] = (0.0, out[-1][1])
    return out
R0H = [(R2H[0][0] - ROUND, R2H[0][1])] + _offset_in(R2H, [ROUND if z <= 3.30 else ROUND_TOP for _, z in R2H])[1:]
def hw(H, z): return float(np.interp(z, [p[1] for p in H], [p[0] for p in H]))

# black panel: half width 1.355, from 1.15 m to 3.55 m, small corners at the bottom, wide rounded corners at the top
BW, BZ0, BZ1, BRB, BRT = 1.355, 1.15, 3.55, 0.05, 0.32
PILLAR = 0.06        # least width of the white frame beside the panel (where the lower body curves in, the panel narrows)
def hb(z):
    if z < BZ0 - 1e-9 or z > BZ1 + 1e-9: return 0.0
    if z < BZ0 + BRB: h = BW - BRB + np.sqrt(max(0.0, BRB ** 2 - (BZ0 + BRB - z) ** 2))
    elif z > BZ1 - BRT: h = BW - BRT + np.sqrt(max(0.0, BRT ** 2 - (z - (BZ1 - BRT)) ** 2))
    else: h = BW
    return min(h, hw(R0H, z) - PILLAR)
GZ0 = 1.90            # bottom of the windscreen
FR = 0.035            # black frame round the glazing, inside the panel
def hg(z):
    if z < GZ0 - 1e-9 or z > BZ1 - FR + 1e-9: return 0.0
    return max(0.0, hb(z + FR) - FR if z + FR <= BZ1 else 0.0)
SEE = 3.05            # above this the panes have a black header behind them (lamps, displays); below it you see the cab
D = 0.03              # how far the black panel is set back from the white frame
PU, PW = 0.48, 0.035  # windscreen pillars: centre line and half width (ref3, ref6); the centre pane is the widest
HEAD = (1.13, 3.24, 0.065)     # headlight: u, height, radius (top outer corner of each side pane)
TAILL = (0.91, 3.27, 0.045)    # tail lamp just inboard of it
DEST = (0.32, 3.24, 3.49)      # destination display at the top of the centre pane (half width, bottom, top)
# Senseki dot pattern (ref6): four rows of dots on a staggered grid, half pitch DH across; each row lists the grid
# columns k (u = k * DH) of its light blue and darker blue dots. Mirror symmetric.
DH, DR = 0.074, 0.036
def _sym(ks): return sorted(set(ks + [-k for k in ks]))
DOTS = [(1.57, [], _sym([9, 11, 13, 15, 17])),
        (1.48, _sym([10, 12, 14, 16]), _sym([8])),
        (1.39, _sym([1, 3, 5, 9, 11, 13, 15, 17]), _sym([7])),
        (1.30, _sym([8, 10, 12, 14, 16]), _sym([0, 2, 4, 6]))]

def face_heights():
    arc_b = [BZ0 + BRB - BRB * np.cos(t) for t in np.linspace(0, np.pi / 2, 4)]
    arc_t = [BZ1 - BRT + BRT * np.sin(t) for t in np.linspace(0, np.pi / 2, 9)]
    arc_g = [z - FR for z in arc_t if z - FR >= GZ0]
    Z = set(round(z, 5) for z in [z for _, z in R0H] + arc_b + arc_t + arc_g + [p[0] for p in XFZ if p[0] <= R0H[-1][1]]
            + [SILL, 1.00, 1.05, BZ0, GZ0, SEE, 1.39, 1.63, 1.75] + list(np.linspace(BZ0, 1.55, 9)))
    return sorted(z for z in Z if SILL - 1e-9 <= z <= R0H[-1][1] + 1e-9)

def quad_nd(M, m, a, b, c, d):
    for t in ((a, b, c), (a, c, d)):
        if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-10: M.tri(m, *t)

def corner_rows(Zs):
    """one row per face height: face edge point, a rounded edge out to the body line and back along the side, then
    straight to NOSE (as on the E233 sets)"""
    zr = [p[1] for p in R0H]
    rows = []
    for z in Zs:
        k = min(max(i for i in range(len(zr)) if zr[i] <= z + 1e-12), len(zr) - 2)
        t = 0.0 if zr[k + 1] == zr[k] else (z - zr[k]) / (zr[k + 1] - zr[k])
        y0 = R0H[k][0] + t * (R0H[k + 1][0] - R0H[k][0])
        y2, z2 = (R2H[k][0] + t * (R2H[k + 1][0] - R2H[k][0]), R2H[k][1] + t * (R2H[k + 1][1] - R2H[k][1]))
        F = np.array((xf(z), y0, z)); Kp = np.array((xf(z2), y2, z2)); E = np.array((xf(z2) + SIDE, y2, z2))
        pts = [(1 - u) ** 2 * F + 2 * (1 - u) * u * Kp + u * u * E for u in np.linspace(0, 1, NSEG + 1)]
        rows.append(pts + [np.array((NOSE, y2, z2))])
    return rows

def build_cab(M, lights):
    Z = face_heights()
    half = corner_rows(Z)
    mirror = lambda row: [np.array((p[0], -p[1], p[2])) for p in row]
    rows = [mirror(r) for r in half] + [r for r in reversed(half[:-1])]
    for i in range(len(rows) - 1):
        for c in range(len(rows[i]) - 1):
            quad_nd(M, "white", *(np.asarray(A(*q), float) for q in (rows[i][c], rows[i + 1][c], rows[i + 1][c + 1], rows[i][c + 1])))
    # roof over the white wrap, from the cab corner back to NOSE, is part of the rows; underside of the nose at the sill
    lo_l, lo_r = half[0], mirror(half[0])
    outline = [(p[0], p[1]) for p in lo_r] + [(NOSE + 0.02, -R2H[0][0]), (NOSE + 0.02, R2H[0][0])] + [(p[0], p[1]) for p in reversed(lo_l)]
    M.holes("dark", outline, [], lambda u, v: A(u, v, SILL))

    P = lambda u, z, e=0.0: A(xf(z) + e, -u, z)
    def strip(m, ua, ub, za, zb, e=0.0):     # ua, ub: (u at za, u at zb) for the low and high u edges
        M.quad(m, P(ua[0], za, e), P(ua[1], zb, e), P(ub[1], zb, e), P(ub[0], za, e))
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        ia, ib = hb(za), hb(zb)
        if (ia == 0.0 and ib == 0.0) or za < BZ0 - 1e-9 or zb > BZ1 + 1e-9:
            strip("white", (-oa, -ob), (oa, ob), za, zb); continue
        for sg in (-1, 1):     # white frame either side of the black panel, and the return into the recess
            if sg > 0: strip("white", (ia, ib), (oa, ob), za, zb)
            else: strip("white", (-oa, -ob), (-ia, -ib), za, zb)
            M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
        ga, gb = hg(za), hg(zb)
        if za >= GZ0 - 1e-9 and (ga > 0 or gb > 0):
            strip("black", (-ia, -ib), (-ga, -gb), za, zb, D); strip("black", (ga, gb), (ia, ib), za, zb, D)
            strip("cabgl", (-ga, -gb), (ga, gb), za, zb, D)
            if za >= SEE - 1e-9: strip("black", (-ga, -gb), (ga, gb), za, zb, D + 0.06)
        else:
            strip("black", (-ia, -ib), (ia, ib), za, zb, D)
    # top and bottom walls of the recess
    for z in (BZ0,):
        w = hb(z)
        M.quad("black", P(-w, z), P(w, z), P(w, z, D), P(-w, z, D))
    # windscreen pillars, from the bottom of the glazing up to where the glazing narrows past them
    ztop = max(z for z in np.linspace(GZ0, BZ1, 400) if hg(z) >= PU + PW)
    for sg in (-1, 1):
        u0, u1 = sg * PU - PW, sg * PU + PW
        zs = [z for z in Z if GZ0 <= z <= ztop] + [ztop]
        zs = sorted(set(zs))
        for za, zb in zip(zs, zs[1:]):
            strip("black", (u0, u0), (u1, u1), za, zb, D - 0.004)
    # glazing bottom rail: a slim black bar across the bottom of the windscreen
    for za, zb in ((GZ0, GZ0 + 0.03),):
        strip("black", (-hg(zb), -hg(zb)), (hg(zb), hg(zb)), za, zb, D - 0.004)
    # headlight and tail lamp in the top outer corner of each side pane, in front of the glass
    ang = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    for sg in (-1, 1):
        u, z, r = HEAD
        M.fan("head" if lights == "head" else "headoff", [P(sg * u + r * np.cos(t), z + r * np.sin(t), D - 0.006) for t in ang])
        u, z, r = TAILL
        M.fan("tail" if lights == "tail" else "tailoff", [P(sg * u + r * np.cos(t), z + r * np.sin(t), D - 0.006) for t in ang[::2]])
    # destination display at the top of the centre pane, behind the glass; train number (left pane) and ATACS ID
    # display (right pane) at the bottom of the side panes, behind the glass (ref6)
    # (drawn on the inside face of the glass, so the glazing tint does not dull them)
    # (each split at the heights where the face bends, so it follows the leaning glass instead of cutting behind it)
    def panel_on_face(m, u0, u1, z0, z1, e):
        zs = sorted(set([z0, z1] + [z for z, _ in XFZ if z0 < z < z1]))
        for za, zb in zip(zs, zs[1:]): strip(m, (u0, u0), (u1, u1), za, zb, e)
    panel_on_face("black", -DEST[0] - 0.03, DEST[0] + 0.03, DEST[1] - 0.03, DEST[2] + 0.03, D - 0.002)
    panel_on_face("led_o", -DEST[0], DEST[0], DEST[1], DEST[2], D - 0.003)
    panel_on_face("led_o", -1.24, -1.04, 1.98, 2.10, D - 0.003)
    panel_on_face("idplate", 0.84, 1.18, 1.96, 2.07, D - 0.003)
    # wipers parked across the side panes (ref3, ref6)
    e = D - 0.015
    for (u0, v0), (u1, v1) in (((-1.00, 1.97), (-0.52, 2.46)), ((0.98, 1.97), (0.52, 2.40))):
        M.bar("dark", P(u0, v0, e), P(u1, v1, e), 0.03, 0.015)
    # Senseki dot pattern on the lower black panel
    for z, light, dark in DOTS:
        for ks, m in ((light, "dotsky"), (dark, "dotblue")):
            for k in ks:
                u = k * DH
                M.fan(m, [P(u + DR * np.cos(t), z + DR * np.sin(t), D - 0.004) for t in ang])
    # under the white band: dark under-front, coupler, hoses and equipment boxes either side
    M.box("black", 0.06, 0.62, -1.20, 1.20, 0.62, SILL)
    M.box("dark", 0.0, 0.30, -0.33, 0.33, 0.60, SILL, faces="top")
    M.box("coupler", -0.22, -0.02, -0.15, 0.15, 0.68, 0.86)
    M.box("dark", -0.02, 0.40, -0.07, 0.07, 0.72, 0.82, faces="top")
    for sg in (-1, 1):
        M.box("dark", -0.10, 0.05, sg * 0.20, sg * 0.26, 0.64, 0.80)
        M.box("dark", 0.05, 0.30, sg * 0.55, sg * 0.80, 0.66, 0.86)
        M.box("dark", 0.05, 0.30, sg * 0.95, sg * 1.15, 0.66, 0.86)
    # dark skirt (snowplough): full width with a straight top (model set head-on), chamfered lower corners, the lower
    # part reaching forward
    sk = [(-1.18, 0.17), (1.18, 0.17), (1.30, 0.30), (1.30, 0.62), (-1.30, 0.62), (-1.30, 0.30)]
    fx = pw([(0.17, 0.02), (0.30, 0.04), (0.62, 0.14)])
    loft(M, "skirt", sk, fx, lambda z: 0.42, kinks=(0.30,))
    M.box("black", 0.42, 0.62, -1.20, 1.20, 0.30, 0.62)

def cab_interior(M, XP):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.45, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.45, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    # wide driver's console across the cab (non-gangway front)
    M.extrude_xz("desk", [(0.22, FLOOR), (0.85, FLOOR), (0.85, 1.98), (0.60, 2.12), (0.22, 2.06)], -1.30, 1.30)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.22, 1.30, -0.85, -0.45, 1.62, 2.35)

# ---------- roof ----------
def roof(M, cab, pan_x=None, atacs=False):
    roof_gear(M, cab, ac=(8.55, 12.65) if cab else (7.95, 12.05), vents=(), antenna=(1.25, 1.65))
    if atacs:     # ATACS aerial on the KuHa E130 roof (model set description); a low dome, position not checked
        M.box("equip2", 2.35, 2.85, -0.22, 0.22, 3.60, 3.66, faces="top")
        M.prism("equip2", "z", 2.60, 0.0, 0.14, 3.66, 3.72, n=8)
    if pan_x is not None:
        panto(M, pan_x)

# ---------- seats ----------
def bench(M, s, a, b):
    """long bench: dark blue cushion, sky blue back (press release), stepped in below the lower body curve"""
    M.box("seatbase", a, b, s * (LIN - 0.44), s * (LIN - 0.08), FLOOR, 1.30, faces="top")
    M.box("seatbase", a, b, s * (LIN - 0.44), s * (LIN - 0.01), 1.30, 1.50, faces="top")
    M.box("seat", a, b, s * (LIN - 0.52), s * (LIN - 0.01), 1.50, 1.62, faces="top")
    M.box("seatback", a, b, s * (LIN - 0.10), s * (LIN - 0.01), 1.62, 2.06, faces="top")

# ---------- whole car ----------
# cab cars, read off the E131-0 drawing's KuHa E130 and KuMoHa E131 (same layout on the E131-800 model set):
# cab side window, crew door, four double doors; a small window between the first two doors, wide windows split by an
# upright about a third of the way along, and a small window at the far end
CAB_DOORS = [3.74, 7.41, 12.43, 17.43]
CREW = 1.68
def cab_wins(frac):
    return {(NOSE, CREW - 0.36): [(0.50, 1.22, 0.5)], (CREW + 0.36, 3.04): [], (4.44, 6.71): [(5.19, 5.96, None)],
            (8.11, 11.73): [(8.87, 10.97, frac)], (13.13, 16.73): [(13.90, 15.98, frac)], (18.13, END1): [(18.88, 19.66, None)]}
# middle cars (SaHa E131, MoHa E130): four double doors at an even 5 m pitch, wide windows between them and a small
# window at each end (not drawn: laid out like the cab cars' wide windows and end windows)
MID_DOORS = [2.50, 7.50, 12.50, 17.50]
MID_WINS = {(END0, 1.80): [(0.34, 1.12, None)], (3.20, 6.80): [(3.95, 6.05, 0.36)], (8.20, 11.80): [(8.95, 11.05, 0.36)],
            (13.20, 16.80): [(13.95, 16.05, 0.36)], (18.20, END1): [(18.88, 19.66, None)]}
TOILET = (4.48, 6.67)    # KuMoHa E131: toilet room between its first two doors, on the side with no window there

def build_car(kind, ctype, pan_x=None, lights="head", frac=0.36, toilet=False, atacs=False):
    M = Mesh(); cab = kind == "cab"
    doors = CAB_DOORS if cab else MID_DOORS
    wins = cab_wins(frac) if cab else MID_WINS
    x_start = NOSE if cab else END0
    for s in (-1, 1):
        if cab:
            door(M, s, CREW, half=0.30, jamb=0.06, single=True, opens=False)   # crew door, plain stainless
        for d in doors: door(M, s, d, leaf_win=(1.88, 2.86))
        for (a, b), w in sorted(wins.items()):
            if toilet and s < 0 and abs(a - 4.44) < 1e-6: w = []      # toilet: no window on this side
            side_panel(M, s, a, b, w)
        sill(M, s, x_start, END1)
        top_bands(M, s, x_start, END1)
        side_display(M, s)
    K.roof_strip(M, x_start, END1, prof=PROF, zroof=3.40)
    M.quad("dark", A(x_start, -1.35, 1.05), A(END1, -1.35, 1.05), A(END1, 1.35, 1.05), A(x_start, 1.35, 1.05))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = CREW + 0.42 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, doors, winlist if not (toilet and s < 0) else [w for w in winlist if not 4.4 < w[0] < 6.8])
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            if toilet and s < 0 and abs(a - 4.44) < 1e-6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)
    if toilet:     # universal toilet room, stepped in below the lower body curve
        M.box("toilet", TOILET[0], TOILET[1], -(LIN - 0.08), -0.05, FLOOR, 1.30)
        M.box("toilet", TOILET[0], TOILET[1], -LIN, -0.05, 1.30, 3.20)
    if cab:
        build_cab(M, lights); cab_interior(M, CREW + 0.40)
    under(M, ctype, 0.6 if cab else 0.4)
    roof(M, cab, pan_x, atacs)
    return M

# formation N1 (4gousya.net set list; jreastseries600.hatenablog.com), car 1 at the Aoba-dori end:
#   car 1 KuHa E130-801 (ATACS aerial), car 2 MoHa E130-801 (pantograph), car 3 SaHa E131-801,
#   car 4 KuMoHa E131-801 (pantograph, toilet), turned round so its cab faces Ishinomaki.
# One pantograph each on the MoHa E130 and the KuMoHa E131 (ameblo model review; 4gousya.net); the KuMoHa's sits at its
# inner end as on the E131-0 drawing (17.35 m from the cab); the MoHa's end is assumed (the car 3 end).
# The wide windows' upright sits about a third of the way along from the car 1 end of each car (drawing), so on the
# turned round KuMoHa it is two thirds along from its cab.
PAN = 17.35
CARS = [
    ("car01_kuha_e130_800", lambda: build_car("cab", "Tc", None, "head", 0.36, False, True), False),
    ("car02_moha_e130_800", lambda: build_car("mid", "Mp", PAN), False),
    ("car03_saha_e131_800", lambda: build_car("mid", "T"), False),
    ("car04_kumoha_e131_800", lambda: build_car("cab", "M", PAN, "tail", 0.64, True), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for fn, build, flip in CARS:
        print(fn, write_glb(build(), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=flip, gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
