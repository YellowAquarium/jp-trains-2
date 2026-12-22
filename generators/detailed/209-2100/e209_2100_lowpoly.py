"""JR East 209-2100 (Boso area: Uchibo, Sotobo, Narita, Sobu and Kashima lines; converted from Keihin-Tohoku 209-0
cars), simplified low poly, 6-car set C6xx -> one .glb per car plus formation.json.   usage: python e209_2100_lowpoly.py OUTDIR

Built with the shared low poly kit, like the E231-800 (the same narrow 2.80 m straight-sided body family), with:
- a smoother roof: the roof profile is a curve from the top of the straight side (3.10 m) to the crest;
- the 209-0 cab front as converted for the Boso area: a white frame round a recessed black panel with rounded corners,
  the windscreen in its upper part (displays behind it), the yellow over blue band and two framed lamp boxes in its
  lower part; the cab corners are one rounded edge all the way round (as on the E233 sets), the white wraps round
  onto the sides and a black band follows behind it; a protruding white ledge under the face, the coupler in a notch,
  and a white skirt with a deep opening in its top;
- doors and windows from the user's MoHa 209-2100 drawing: doors at 2.66, 7.55, 12.45 and 17.34 m, a large window
  between each pair of doors (one fixed, the others split into a fixed third and an opening part with a bar, as the
  converted cars have) and a small window at each car end; the KuHa layout from the user's model side view;
- Boso livery: yellow over blue band under the windows, blue line over a yellow band along the top of the sides;
- one air conditioning unit, a lozenge pantograph on each MoHa 209-2100 at its car 1 end, side destination displays.
In the models x = 0 is the front of the car; car 1 (KuHa 208-2100, Chiba end) leads the set.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- narrow straight-sided body (2.80 m), smooth roof ----------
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
# straight side up to the top band, a tight cant rail and a low roof (end view of the drawing)
HALF9 = _smooth_arc([(1.35, 1.05), (1.39, 1.20), (1.40, 1.55), (1.40, 3.10), (1.397, 3.26), (1.375, 3.35), (1.31, 3.43),
                     (1.10, 3.51), (0.72, 3.585), (0.36, 3.625), (0.0, 3.64)], i0=4, sub=2)
K.HALF[:] = HALF9
K.PROF[:] = K.loop(HALF9)
K.HZ = np.array([z for _, z in HALF9[:4]]); K.HY = np.array([y for y, _ in HALF9[:4]])
K.FLAT = 1.40
K.LIN = 1.33
K.CEIL[:] = [(K.LIN, K.LTOP), (1.16, 3.28), (0.80, 3.40), (0.0, 3.45)]
K.CEIL_LOOP[:] = K.loop(K.CEIL)
K.XSECT[:] = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR)] + [(y, z) for y, z in K.CEIL] + [(-y, z) for y, z in reversed(K.CEIL[:-1])]

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, loft, pw, FLOOR, END0, END1, panel, door,
                         end_wall, lining, shell_interior, bench, screen, under, roof_gear, write_glb)
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "byellow": dict(c=(238, 198, 22), metal=0.0, rough=0.45),   # Boso yellow (photo of the Uchibo train)
    "bblue":   dict(c=(38, 82, 178), metal=0.0, rough=0.45),    # Boso blue
    "lowface": dict(c=(214, 216, 216), metal=0.1, rough=0.45),  # light grey top of the ledge under the face
    "cabgl":   dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.72),
    "headoff": dict(c=(226, 228, 228), metal=0.3, rough=0.2),
    "lampframe": dict(c=(150, 154, 160), metal=0.5, rough=0.35),
    "coupler": dict(c=(112, 112, 114), metal=0.5, rough=0.45),
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "seat":    dict(c=(46, 140, 150), metal=0.0, rough=0.85),   # teal seats seen through the windows of the model sets
})

WIN = (1.91, 2.88)                                   # side window bottom and top (drawing)
BANDS = [(1.55, 1.66, "bblue"), (1.66, 1.80, "byellow")]   # under the windows: yellow over blue (drawing, render)
TOP = [(3.15, 3.26, "byellow"), (3.26, 3.30, "bblue")]     # along the top of the side: blue line over yellow
DISP = (9.70, 10.30, 3.07, 3.28)                     # side destination display (drawing, model sides)

def hy(z): return float(np.interp(z, [p[1] for p in HALF9], [p[0] for p in HALF9]))

def top_bands(M, s, a, b):
    """yellow and blue along the top of the side, following the body, broken round the side display"""
    spans = [(a, b)]
    if a < DISP[0] - 0.04 and b > DISP[1] + 0.04: spans = [(a, DISP[0] - 0.04), (DISP[1] + 0.04, b)]
    for z0, z1, m in TOP:
        zs = [z0] + [z for _, z in HALF9 if z0 < z < z1] + [z1]
        for za, zb in zip(zs, zs[1:]):
            ya, yb = s * (hy(za) + 0.005), s * (hy(zb) + 0.005)
            for x0, x1 in spans: M.quad(m, A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))

def side_display(M, s):
    x0, x1, z0, z1 = DISP
    y = lambda z, e: s * (hy(z) + e)
    M.quad("black", A(x0, y(z0, .007), z0), A(x1, y(z0, .007), z0), A(x1, y(z1, .007), z1), A(x0, y(z1, .007), z1))
    a, b = z0 + 0.04, z1 - 0.04
    M.quad("led_o", A(x0 + .05, y(a, .010), a), A(x1 - .05, y(a, .010), a), A(x1 - .05, y(b, .010), b), A(x0 + .05, y(b, .010), b))

def side_panel(M, s, a, b, wins):
    """wall between doors; wins: (x0, x1, kind) with kind None (one fixed pane), "lo" (fixed third at the low x end,
    the opening part with its bar beyond it) or "hi" (the same turned round)"""
    kw = [(w[0], w[1], None if w[2] is None else (1 / 3 if w[2] == "lo" else 2 / 3)) for w in wins]
    panel(M, s, a, b, kw, WIN, bands=BANDS)
    y = s * (FLAT - 0.025)
    for x0, x1, kind in wins:      # the bar across the opening part of a split window
        if kind is None: continue
        xm = x0 + (x1 - x0) * (1 / 3 if kind == "lo" else 2 / 3)
        u0, u1 = (xm, x1 - 0.03) if kind == "lo" else (x0 + 0.03, xm)
        M.quad("reveal", A(u0, y, 2.35), A(u1, y, 2.35), A(u1, y, 2.39), A(u0, y, 2.39))

# ---------- cab front ----------
# u = metres right of the centre line as you face the front (front render of the kit), so y = -u
XFZ = [(1.05, -0.02), (1.13, -0.02), (1.15, 0.0), (2.70, 0.0), (3.00, 0.02), (3.25, 0.05), (3.42, 0.09), (3.50, 0.13),
       (3.56, 0.18), (3.60, 0.24), (3.65, 0.28)]
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
NOSE = 0.36          # where the white rounded corner meets the body; a black band runs from here to XN on the sides
XN = 0.50
R2H = list(HALF9)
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

# black panel: half width 1.285, bottom 1.30 m with 0.13 m corners, top 3.42 m with 0.26 m corners (front render)
BW, BZ0, BZ1, BRB, BRT = 1.285, 1.30, 3.42, 0.13, 0.26
def hb(z):
    if z < BZ0 - 1e-9 or z > BZ1 + 1e-9: return 0.0
    if z < BZ0 + BRB: return BW - BRB + np.sqrt(max(0.0, BRB ** 2 - (BZ0 + BRB - z) ** 2))
    if z > BZ1 - BRT: return BW - BRT + np.sqrt(max(0.0, BRT ** 2 - (z - (BZ1 - BRT)) ** 2))
    return BW
# windscreen: 2.22 to 3.39 m, a 3.5 cm black frame inside the panel, top corners 0.23 m
GZ0, GZ1, GR = 2.22, 3.39, 0.23
def hg(z):
    if z < GZ0 - 1e-9 or z > GZ1 + 1e-9: return 0.0
    h = hb(z) - 0.035
    if z > GZ1 - GR: h = min(h, BW - 0.035 - GR + np.sqrt(max(0.0, GR ** 2 - (z - (GZ1 - GR)) ** 2)))
    return max(h, 0.0)
SEE = 3.14            # above this the windscreen has a black header behind it (displays); below it you see the cab
D = 0.035             # how far the black panel is set back from the white frame

def face_heights():
    arc_b = [BZ0 + BRB - BRB * np.cos(t) for t in np.linspace(0, np.pi / 2, 6)]
    arc_t = [BZ1 - BRT + BRT * np.sin(t) for t in np.linspace(0, np.pi / 2, 8)]
    arc_g = [GZ1 - GR + GR * np.sin(t) for t in np.linspace(0, np.pi / 2, 7)]
    Z = set(round(z, 5) for z in [z for _, z in R0H] + arc_b + arc_t + arc_g + [p[0] for p in XFZ if p[0] <= R0H[-1][1]]
            + [1.05, 1.13, 1.15, GZ0, SEE, 1.65, 1.78, 1.91])
    return sorted(z for z in Z if 1.05 - 1e-9 <= z <= R0H[-1][1] + 1e-9)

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
        za, zb = rows[i][0][2], rows[i + 1][0][2]
        m = "lowface" if max(za, zb) <= 1.13 + 1e-9 else "white"
        for c in range(len(rows[i]) - 1):
            quad_nd(M, m, *(np.asarray(A(*q), float) for q in (rows[i][c], rows[i + 1][c], rows[i + 1][c + 1], rows[i][c + 1])))
    # black band on the sides behind the white wrap (roof grey over the top), from NOSE to XN
    R2 = loop(R2H)
    for (y0, z0), (y1, z1) in zip(R2, R2[1:]):
        m = "roof" if min(z0, z1) >= 3.42 else "black"
        M.quad(m, A(NOSE, y0, z0), A(NOSE, y1, z1), A(XN, y1, z1), A(XN, y0, z0))
    # underside of the nose at 1.05 m
    lo_l, lo_r = half[0], mirror(half[0])
    outline = [(p[0], p[1]) for p in lo_r] + [(XN, -R2H[0][0]), (XN, R2H[0][0])] + [(p[0], p[1]) for p in reversed(lo_l)]
    M.holes("dark", outline, [], lambda u, v: A(u, v, 1.05))

    P = lambda u, z, e=0.0: A(xf(z) + e, -u, z)
    def strip(m, ua, ub, za, zb, e=0.0):     # ua, ub: (u at za, u at zb) for the low and high u edges
        M.quad(m, P(ua[0], za, e), P(ua[1], zb, e), P(ub[1], zb, e), P(ub[0], za, e))
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        ia, ib = hb(za), hb(zb)
        fm = "lowface" if zb <= 1.13 + 1e-9 else "white"
        if ia == 0.0 and ib == 0.0:
            strip(fm, (-oa, -ob), (oa, ob), za, zb); continue
        if za < BZ0 - 1e-9 or zb > BZ1 + 1e-9:
            strip(fm, (-oa, -ob), (oa, ob), za, zb); continue
        for sg in (-1, 1):
            if sg > 0: strip("white", (ia, ib), (oa, ob), za, zb)
            else: strip("white", (-oa, -ob), (-ia, -ib), za, zb)
            M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
        ga, gb = hg(za), hg(zb)
        if za >= GZ0 - 1e-9 and zb <= GZ1 + 1e-9 and (ga > 0 or gb > 0):
            strip("black", (-ia, -ib), (-ga, -gb), za, zb, D); strip("black", (ga, gb), (ia, ib), za, zb, D)
            strip("cabgl", (-ga, -gb), (ga, gb), za, zb, D)
            if za >= SEE - 1e-9: strip("black", (-ga, -gb), (ga, gb), za, zb, D + 0.06)
        else:
            strip("black", (-ia, -ib), (ia, ib), za, zb, D)
    # top and bottom walls of the recess
    for z in (BZ0, BZ1):
        w = hb(z)
        if w > 0: M.quad("black", P(-w, z), P(w, z), P(w, z, D), P(-w, z, D))
    # Boso band across the black panel: yellow over blue (front render)
    for z0, z1, m in ((1.65, 1.78, "bblue"), (1.78, 1.91, "byellow")):
        M.fan(m, [P(u, v, D - 0.004) for u, v in rrect(-1.17, 1.17, z0, z1, 0.015, 1)])
    # lamp boxes: silver frame, black inside, tail lamp outboard and headlight inboard
    lit = lights == "head"
    for sg in (-1, 1):
        a, b = sorted((sg * 0.53, sg * 1.07))
        M.fan("lampframe", [P(u, v, D - 0.004) for u, v in rrect(a, b, 1.33, 1.57, 0.02, 1)])
        M.fan("black", [P(u, v, D - 0.008) for u, v in rect(a + 0.025, b - 0.025, 1.355, 1.545)])
        ta, tb = sorted((sg * 0.81, sg * 1.04)); ha, hb_ = sorted((sg * 0.57, sg * 0.78))
        M.fan("tail" if lights == "tail" else "tailoff", [P(u, v, D - 0.011) for u, v in rect(ta, tb, 1.38, 1.52)])
        M.fan("head" if lit else "headoff", [P(u, v, D - 0.011) for u, v in rect(ha, hb_, 1.38, 1.52)])
    # displays behind the windscreen header: train number (left), destination (centre), type display (right, dark)
    g = lambda u, v: P(u, v, D + 0.03)
    M.fan("led_o", [g(u, v) for u, v in rect(-1.01, -0.59, 3.20, 3.33)])
    M.fan("led_o", [g(u, v) for u, v in rect(-0.34, 0.29, 3.18, 3.36)])
    M.fan("lcd", [g(u, v) for u, v in rect(0.58, 0.99, 3.20, 3.33)])
    # wipers parked across the bottom of the windscreen, reaching down onto the panel (front render)
    e = D - 0.015
    for (u0, v0), (u1, v1) in (((-0.62, 2.36), (0.26, 2.12)), ((0.11, 2.31), (1.01, 2.12))):
        M.bar("dark", P(u0, v0, e), P(u1, v1, e), 0.03, 0.015)
    # white ledge under the face, its top light grey, rounded at the corners in plan to follow the cab corners (ref8)
    plan = [(0.45, -1.35), (0.03, -1.35)] + [(0.03 - 0.10 * np.sin(t), -1.25 - 0.10 * np.cos(t)) for t in np.linspace(0, np.pi / 2, 5)[1:]]
    plan = plan + [(x, -y) for x, y in reversed(plan)]
    M.holes("lowface", plan, [], lambda u, v: A(u, v, 1.05))
    M.holes("white", plan, [], lambda u, v: A(u, v, 0.97))
    M.ring_wall("white", [A(x, y, 0.97) for x, y in plan], [A(x, y, 1.05) for x, y in plan])
    # under the ledge: dark under-front, coupler and its housing, hoses
    M.box("black", 0.05, 0.62, -1.25, 1.25, 0.79, 0.97)
    M.box("dark", 0.0, 0.30, -0.31, 0.31, 0.61, 1.06, faces="top")
    M.box("coupler", -0.25, -0.05, -0.15, 0.15, 0.70, 0.98)
    M.box("dark", -0.05, 0.40, -0.07, 0.07, 0.80, 0.90, faces="top")
    for sg in (-1, 1):
        M.box("dark", -0.12, 0.05, sg * 0.20, sg * 0.26, 0.72, 0.86)
        M.box("equip2", 0.10, 0.30, sg * 0.62, sg * 0.82, 0.80, 0.95)
    # white skirt: full width, its top cut down to a deep opening in the middle, the lower part sloping back
    sk = [(-1.31, 0.19), (1.31, 0.19), (1.31, 0.79), (0.86, 0.79), (0.86, 0.61), (0.75, 0.61), (0.455, 0.33),
          (-0.455, 0.33), (-0.75, 0.61), (-0.86, 0.61), (-0.86, 0.79), (-1.31, 0.79)]
    fx = pw([(0.19, 0.20), (0.42, 0.04), (0.79, 0.04)])
    loft(M, "white", sk, fx, lambda z: 0.36, kinks=(0.42,))
    M.box("coupler", 0.20, 0.36, -0.60, 0.60, 0.33, 0.61, faces="top")     # plate seen through the opening
    M.box("black", 0.36, 0.62, -1.25, 1.25, 0.40, 0.79)

def cab_interior(M, XP=1.42):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.40, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.40, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.20, FLOOR), (0.80, FLOOR), (0.80, 2.02), (0.58, 2.16), (0.20, 2.12)], -1.25, 1.25)
    M.box("dark", 0.90, 1.25, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.18, 1.26, -0.85, -0.45, 1.62, 2.35)

# ---------- roof ----------
def lozenge_panto(M, px):
    """lozenge (diamond) pantograph, raised: base frame on four insulators, arms from the base out to the knees and
    back in to the collector head"""
    for dx in (-0.60, 0.60):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.50 - 0.07, s * 0.50 + 0.07, 3.60, 3.78, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.70, px + 0.70, s * 0.44, s * 0.56, 3.78, 3.84)
    for dx in (-0.60, 0.60): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.56, 0.56, 3.78, 3.84)
    for s in (-1, 1):     # lozenge read off the drawing: base pivots 0.60 m either side, knees out at 1.02 m and 4.29 m up,
        y = s * 0.42      # head at 4.80 m
        b0, b1 = (px - 0.60, y, 3.86), (px + 0.60, y, 3.86)
        k0, k1 = (px - 1.02, y * 0.85, 4.29), (px + 1.02, y * 0.85, 4.29)
        h0, h1 = (px - 0.06, y * 0.55, 4.78), (px + 0.06, y * 0.55, 4.78)
        for a, b in ((b0, k0), (k0, h0), (b1, k1), (k1, h1)): M.bar("panto", a, b, 0.04, 0.04)
    M.box("panto", px - 0.25, px + 0.25, -0.20, 0.20, 3.84, 3.90)
    M.box("dark", px - 0.14, px + 0.14, -0.70, 0.70, 4.78, 4.84)
    for s in (-1, 1): M.bar("panto", (px - 0.06, s * 0.23, 4.78), (px + 0.06, s * 0.23, 4.78), 0.04, 0.04)

def roof(M, cab, panto):
    # air conditioning unit: on the MoHa 209-2100 where the drawing has it (8.8 to 12.1 m), centred on the others
    roof_gear(M, False, ac=(8.8, 12.1) if panto else (8.35, 11.65), vents=())
    if cab:    # train radio aerial and a small aerial on the front of the roof (front render)
        for u, hgt in ((-0.55, 0.16), (0.48, 0.10)):
            M.prism("equip2", "z", 0.62, -u, 0.035, 3.60, 3.60 + hgt, n=6)
            M.prism("equip2", "z", 0.62, -u, 0.06, 3.60 + hgt, 3.63 + hgt, n=6)
    if panto:
        lozenge_panto(M, 3.5)
        M.box("equip2", 1.10, 2.10, -0.35, 0.35, 3.60, 3.72, faces="top")    # roof equipment beside the pantograph
        M.prism("equip2", "z", 17.5, 0.0, 0.04, 3.63, 3.72, n=6)              # small mushroom vent at the far end (drawing)
        M.prism("equip2", "z", 17.5, 0.0, 0.09, 3.72, 3.75, n=6)

# ---------- whole car ----------
DOORS = [2.66, 7.55, 12.45, 17.34]
CREW = 1.00
# middle cars: car numbers face car 1 at x = 0; the drawing's large windows: one fixed, two split with the fixed third
# towards the far end; small windows at both ends
MID_WINS = {(END0, 1.96): [(0.46, 1.26, None)], (3.36, 6.85): [(4.06, 6.14, None)], (8.25, 11.75): [(8.95, 11.03, "hi")],
            (13.15, 16.64): [(13.84, 15.92, "hi")], (18.04, END1): [(18.74, 19.54, None)]}
# cab cars (model side view): crew door, a plain panel, then the same doors; the window nearest the cab is fixed,
# the other two split with the fixed third towards the cab
CAB_WINS = {(XN, CREW - 0.34): [], (CREW + 0.34, 1.96): [], (3.36, 6.85): [(4.06, 6.14, None)],
            (8.25, 11.75): [(8.95, 11.03, "lo")], (13.15, 16.64): [(13.84, 15.92, "lo")], (18.04, END1): [(18.74, 19.54, None)]}

def build_car(kind, ctype, with_panto=False, lights="head"):
    M = Mesh(); cab = kind == "cab"
    wins = CAB_WINS if cab else MID_WINS
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            door(M, s, CREW, half=0.28, jamb=0.06, single=True, opens=False)   # crew door, plain stainless
            M.box("dark", CREW - 0.28, CREW + 0.28, s * 1.22, s * 1.38, 0.78, 0.82)
        for d in DOORS: door(M, s, d)
        for (a, b), w in sorted(wins.items()):
            side_panel(M, s, a, b, w)
        top_bands(M, s, x_start, END1)
        side_display(M, s)
    K.roof_strip(M, x_start, END1, prof=PROF, zroof=3.37)
    M.quad("dark", A(x_start, -1.35, 1.05), A(END1, -1.35, 1.05), A(END1, 1.35, 1.05), A(x_start, 1.35, 1.05))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 1.44 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, DOORS, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, DOORS, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in DOORS): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights); cab_interior(M)
    under(M, ctype, 0.6 if cab else 0.4)
    roof(M, cab, with_panto)
    return M

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_208_2100": ("cab", "Tc", False, "head"),
    "moha_208_2100": ("mid", "Mp", False, None),
    "moha_209_2100": ("mid", "M", True, None),
    "kuha_209_2100": ("cab", "Tc", False, "tail"),
}
# 6-car set C6xx (Wikipedia): car 1 KuHa 208-2100 at the Chiba end, car 6 KuHa 209-2100 at the Awa-Kamogawa and
# Choshi end, turned round; pantographs on the MoHa 209-2100 (cars 3 and 5)
FORMATION = ["kuha_208_2100", "moha_208_2100", "moha_209_2100", "moha_208_2100", "moha_209_2100", "kuha_209_2100"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pt, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
