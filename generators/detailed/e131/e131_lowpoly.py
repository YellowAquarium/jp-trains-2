"""JR East E131 series, simplified low poly: one generator for the E131-0 (Boso), E131-500 (Sagami line),
E131-600 (Utsunomiya and Nikko lines) and E131-200 (Chuo, Shinonoi and Shinetsu lines round Nagano) sets.
One .glb per car plus formation.json.   usage: python e131_lowpoly.py OUTDIR VARIANT   (VARIANT: 0, 500, 600 or 200)

All four use the same body and cab, built from the user's K.Y. Chung drawing of the E131-0 (side views of both cars
and the front view) with the shared low poly kit:
- the wide (2.95 m) stainless body of the E233 family, with a smooth roof curve from the top of the side to the crest;
- the E131 cab: a white frame round a black panel set back 3.5 cm, with rounded corners; the white frame carries on
  round the cab corner as one rounded edge (as on the E233 sets) onto the side; in the black panel two windscreens
  either side of a central through door in a silver frame, the destination display above the door, the headlights
  and tail lamps high up behind the dark top of the windscreens, wipers, and the dot pattern below each windscreen;
  white blocks under the panel either side of the door, then the dark under-front with the coupler and a black skirt;
- cab cars: cab side window, crew door just behind it, then four double doors; the window between the first and
  second doorway is small, the other two are large two-pane windows; the KuMoHa E131 has a small window at its inner
  end, the KuHa E130 has none there where it has its toilet (not on the E131-500, which has no toilet);
- middle cars: four double doors, a large window between each pair and a small window at each end;
- the livery: a thin band over a deeper band under the windows (broken at the doors), and a band over a thin line
  along the top of the side; the dots on the front in the same two colours (two other colours on the E131-500 and -200,
  where the dots form a pyramid).
In the models x = 0 is the front of the car; car 1 leads the set and the last car is turned round.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- wide body, smooth roof ----------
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
# 2.95 m over the body, 3.62 m to the roof (Wikipedia); the roof curve read off the drawing's front view
# the side carries on below the floor line to a sill at 0.92 m (drawing)
HALF131 = _smooth_arc([(1.405, 0.92), (1.43, 1.05), (1.462, 1.30), (1.475, 1.55), (1.475, 3.10), (1.468, 3.22), (1.44, 3.32),
                       (1.36, 3.42), (1.12, 3.51), (0.70, 3.585), (0.35, 3.612), (0.0, 3.62)], i0=5, sub=2)
SILL = 0.92
K.HALF[:] = HALF131
K.PROF[:] = K.loop(HALF131)
K.HZ = np.array([z for _, z in HALF131[:5]]); K.HY = np.array([y for y, _ in HALF131[:5]])
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, loop, loft, pw, FLOOR, END0, END1, panel, door,
                         end_wall, lining, shell_interior, bench, screen, under, roof_gear, panto, write_glb)
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "lowface": dict(c=(214, 216, 216), metal=0.1, rough=0.45),
    "cabgl":   dict(c=(14, 20, 26), metal=0.3, rough=0.05, alpha=0.70),
    "headoff": dict(c=(226, 228, 228), metal=0.3, rough=0.2),
    "frame":   dict(c=(172, 175, 180), metal=0.55, rough=0.35),    # silver frame round the through door
    "coupler": dict(c=(112, 112, 114), metal=0.5, rough=0.45),
    "skirt":   dict(c=(40, 42, 46), metal=0.15, rough=0.7),
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "seat":    dict(c=(52, 92, 168), metal=0.0, rough=0.85),
})

# ---------- the four sets ----------
# livery colours: "e131_thin" is the thin band at the top of the lower band and the wide band along the top of the
# side; "e131_thick" is the deeper band under it and the thin line along the very top; "e131_dot1" and "e131_dot2"
# are the two dot colours on the front ("dot1" the edge colour)
VARIANTS = {
    "0": dict(name="E131-0", thin=(240, 212, 28), thick=(34, 168, 222), dot1=(240, 212, 28), dot2=(34, 168, 222),
              dots="diagonal", seat=(52, 92, 168),
              # 2-car sets (Wikipedia, 4gousya): car 1 KuMoHa E131, car 2 KuHa E130 (toilet)
              cars=[("kumoha_e131", "kumoha", dict(pantos=[(17.2, True)])),
                    ("kuha_e130", "kuha", dict(toilet=True))]),
    "500": dict(name="E131-500", thin=(96, 156, 222), thick=(72, 204, 214), dot1=(240, 242, 240), dot2=(72, 204, 214),
                dots="pyramid", seat=(40, 112, 176),
                # 4-car sets (Wikipedia): car 1 KuHa E130-500 (Chigasaki end), MoHa E130-500, SaHa E131-500, KuMoHa E131-500
                cars=[("kuha_e130_500", "kuha", dict(toilet=False)),
                      ("moha_e130_500", "mid", dict(pantos=[(3.0, True)], ctype="M")),
                      ("saha_e131_500", "mid", dict(pantos=[], ctype="T")),
                      ("kumoha_e131_500", "kumoha", dict(pantos=[(17.2, True)]))]),
    "600": dict(name="E131-600", thin=(240, 196, 30), thick=(130, 66, 38), dot1=(240, 196, 30), dot2=(186, 92, 58),
                dots="diagonal", seat=(52, 92, 168),
                # 3-car sets (Wikipedia, tetsudo.com): car 1 KuMoHa E131-600 (Kuroiso end) with two pantographs: the
                # main one at its inner end as on the E131-0 and the frost pantograph over the cab ("front pan"), shown
                # lowered; MoHa E131-600 (one pantograph, motors on one bogie); KuHa E130-600 (toilet)
                cars=[("kumoha_e131_600", "kumoha", dict(pantos=[(17.2, True), (2.4, False)])),
                      ("moha_e131_600", "mid", dict(pantos=[(3.0, True)], ctype="M")),
                      ("kuha_e130_600", "kuha", dict(toilet=True))]),
    "200": dict(name="E131-200", thin=(104, 124, 214), thick=(34, 192, 188), dot1=(240, 242, 240), dot2=(34, 192, 188),
                dots="pyramid", seat=(40, 112, 176),
                # 3-car sets (4gousya, user's drawing): car 1 KuMoHa E131-200, MoHa E131-200 (no pantograph in the
                # drawing), KuHa E130-200 (toilet, and a flat roof box beside the air conditioning unit in the drawing)
                cars=[("kumoha_e131_200", "kumoha", dict(pantos=[(17.2, True)])),
                      ("moha_e131_200", "mid", dict(pantos=[], ctype="M")),
                      ("kuha_e130_200", "kuha", dict(toilet=True, roofbox=True))]),
}

WIN = (1.90, 2.88)                                   # side window bottom and top (drawing)
CABWIN = (2.12, 2.74)                                # cab side window
BANDS = [(1.41, 1.645, "e131_thick"), (1.645, 1.755, "e131_thin")]  # under the windows (drawing)
TOP = [(3.005, 3.10, "e131_thin"), (3.10, 3.19, "e131_thick")]      # along the top of the side (drawing)

def hy(z): return float(np.interp(z, [p[1] for p in HALF131], [p[0] for p in HALF131]))

def top_bands(M, s, a, b, disp):
    spans = [(a, b)]
    if a < disp[0] - 0.04 and b > disp[1] + 0.04: spans = [(a, disp[0] - 0.04), (disp[1] + 0.04, b)]
    for z0, z1, m in TOP:
        zs = [z0] + [z for _, z in HALF131 if z0 < z < z1] + [z1]
        for za, zb in zip(zs, zs[1:]):
            ya, yb = s * (hy(za) + 0.005), s * (hy(zb) + 0.005)
            for x0, x1 in spans: M.quad(m, A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))

def side_display(M, s, disp):
    x0, x1, z0, z1 = disp
    y = lambda z, e: s * (hy(z) + e)
    M.quad("black", A(x0, y(z0, .007), z0), A(x1, y(z0, .007), z0), A(x1, y(z1, .007), z1), A(x0, y(z1, .007), z1))
    a, b = z0 + 0.035, z1 - 0.035
    M.quad("lcd", A(x0 + .04, y(a, .010), a), A(x1 - .04, y(a, .010), a), A(x1 - .04, y(b, .010), b), A(x0 + .04, y(b, .010), b))

# ---------- cab front ----------
# u = metres right of the centre line as you face the front, so y = -u. The face is upright up to 3.20 m, then leans
# back into the roof (side view of the drawing).
XFZ = [(1.05, 0.0), (3.20, 0.0), (3.38, 0.035), (3.48, 0.07), (3.55, 0.11), (3.59, 0.16), (3.62, 0.24)]
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
NOSE = 0.32          # where the white rounded corner meets the stainless side (drawing: 0.32 m)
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

# black panel (front view of the drawing): half width 1.345 m, from 1.16 to 3.50 m, top corners 0.30 m
BW, BZ0, BZ1, BRB, BRT = 1.345, 1.16, 3.50, 0.05, 0.30
def hb(z):
    if z < BZ0 - 1e-9 or z > BZ1 + 1e-9: return 0.0
    if z < BZ0 + BRB: h = BW - BRB + np.sqrt(max(0.0, BRB ** 2 - (BZ0 + BRB - z) ** 2))
    elif z > BZ1 - BRT: h = BW - BRT + np.sqrt(max(0.0, BRT ** 2 - (z - (BZ1 - BRT)) ** 2))
    else: h = BW
    return min(h, hw(R0H, z) - 0.05)        # keeps a white edge where the body narrows at the bottom
# windscreens: from 1.88 m to 3.46 m, outer edge 3.5 cm inside the panel, top outer corners 0.26 m; inner edge 0.47 m
GZ0, GZ1, GR, GIN = 1.88, 3.46, 0.26, 0.47
def hg(z):
    if z < GZ0 - 1e-9 or z > GZ1 + 1e-9: return 0.0
    h = hb(z) - 0.035
    if z > GZ1 - GR: h = min(h, BW - 0.035 - GR + np.sqrt(max(0.0, GR ** 2 - (z - (GZ1 - GR)) ** 2)))
    return max(h, 0.0)
SEE = 2.96            # above this the windscreens are dark, with the lamps behind them
D = 0.035             # how far the black panel is set back from the white frame
DOOR_U, DOOR_TOP = 0.34, 3.06          # through door leaf: half width and top
FRAME_U, FRAME_TOP = 0.43, 3.14        # its silver frame

def face_heights():
    arc_b = [BZ0 + BRB - BRB * np.cos(t) for t in np.linspace(0, np.pi / 2, 4)]
    arc_t = [BZ1 - BRT + BRT * np.sin(t) for t in np.linspace(0, np.pi / 2, 9)]
    arc_g = [GZ1 - GR + GR * np.sin(t) for t in np.linspace(0, np.pi / 2, 8)]
    Z = set(round(z, 5) for z in [z for _, z in R0H] + arc_b + arc_t + arc_g + [p[0] for p in XFZ if p[0] <= R0H[-1][1]]
            + [SILL, 1.05, BZ0, GZ0, SEE, DOOR_TOP, 3.20])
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

def arc_pts(cu, cz, r, a0, a1, n):
    return [(cu + r * np.cos(t), cz + r * np.sin(t)) for t in np.linspace(a0, a1, n)]

def disc(M, m, P, u, z, r, e, n=10):
    M.fan(m, [P(u + r * np.cos(t), z + r * np.sin(t), e) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])

def dot_layout(kind):
    """(u, z, colour 1 or 2) of the dots on the left half of the front (u < 0); the right half is the mirror image"""
    out = []
    if kind == "diagonal":
        # E131-0 drawing and the E131-600 photos: 4 rows, 0.135 m apart across and 0.085 m apart down, every other
        # row offset by half a step; colour 1 along the top row and the diagonal towards the door, colour 2 inside
        U = [-1.171, -1.037, -0.898, -0.764]; H = 0.0685
        rows = [(1.66, [(u, 1) for u in U]),
                (1.575, [(u + H, 2) for u in U[:3]] + [(-0.694, 1)]),
                (1.49, [(u, 2) for u in U] + [(-0.625, 1)]),
                (1.405, [(u + H, 2) for u in U] + [(-0.556, 1)])]
        for z, L in rows: out += [(u, z, c) for u, c in L]
    else:
        # E131-500 photo and E131-200 drawing: a pyramid of 15 dots, colour 1 on the top two rows, colour 2 below
        cu, du, dz = -0.885, 0.165, 0.08
        for k in range(5):
            z = 1.30 + (4 - k) * dz
            for j in range(k + 1):
                u = cu + (j - k / 2) * du
                c = 1 if k < 2 else 2
                out.append((u, z, c))
    return out

def build_cab(M, lights, dots):
    Z = face_heights()
    half = corner_rows(Z)
    mirror = lambda row: [np.array((p[0], -p[1], p[2])) for p in row]
    rows = [mirror(r) for r in half] + [r for r in reversed(half[:-1])]
    for i in range(len(rows) - 1):
        for c in range(len(rows[i]) - 1):
            quad_nd(M, "white", *(np.asarray(A(*q), float) for q in (rows[i][c], rows[i + 1][c], rows[i + 1][c + 1], rows[i][c + 1])))
    # underside of the nose at the sill
    lo_l, lo_r = half[0], mirror(half[0])
    outline = [(p[0], p[1]) for p in lo_r] + [(NOSE, -R2H[0][0]), (NOSE, R2H[0][0])] + [(p[0], p[1]) for p in reversed(lo_l)]
    M.holes("dark", outline, [], lambda u, v: A(u, v, SILL))

    P = lambda u, z, e=0.0: A(xf(z) + e, -u, z)
    def strip(m, ua, ub, za, zb, e=0.0):     # ua, ub: (u at za, u at zb) for the low and high u edges
        if abs(ua[0] - ub[0]) < 1e-9 and abs(ua[1] - ub[1]) < 1e-9: return
        quad_nd(M, m, P(ua[0], za, e), P(ua[1], zb, e), P(ub[1], zb, e), P(ub[0], za, e))
    def both(m, a, b, za, zb, e=0.0):        # a, b: (u at za, u at zb), 0 <= a <= b, drawn on both halves
        strip(m, a, b, za, zb, e); strip(m, (-b[0], -b[1]), (-a[0], -a[1]), za, zb, e)
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        if za < BZ0 - 1e-9:     # under the panel: white either side of the door frame, black in the middle
            both("white", (GIN, GIN), (oa, ob), za, zb); strip("black", (-GIN, -GIN), (GIN, GIN), za, zb); continue
        if zb > BZ1 + 1e-9:
            strip("white", (-oa, -ob), (oa, ob), za, zb); continue
        ia, ib = hb(za), hb(zb)
        both("white", (ia, ib), (oa, ob), za, zb)
        for sg in (-1, 1):
            M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
        ga, gb = hg(za), hg(zb)
        glass = za >= GZ0 - 1e-9 and zb <= GZ1 + 1e-9 and min(ga, gb) > GIN
        if glass:
            both("black", (ga, gb), (ia, ib), za, zb, D)
            both("cabgl", (GIN, GIN), (ga, gb), za, zb, D)
            if za >= SEE - 1e-9: both("black", (GIN, GIN), (ga, gb), za, zb, D + 0.07)
            both("black", (DOOR_U, DOOR_U), (GIN, GIN), za, zb, D)
        else:
            both("black", (DOOR_U, DOOR_U), (ia, ib), za, zb, D)
        if zb > DOOR_TOP + 1e-9: strip("black", (-DOOR_U, -DOOR_U), (DOOR_U, DOOR_U), za, zb, D)
    # top and bottom walls of the recess
    for z in (BZ0, BZ1):
        w = hb(z)
        if w > 0: M.quad("black", P(-w, z), P(w, z), P(w, z, D), P(-w, z, D))
    # windscreen sides and bottom ledge, so the glass sits in an opening
    for sg in (-1, 1):
        M.quad("black", P(sg * GIN, GZ0, D), P(sg * hg(GZ0 + 1e-6), GZ0, D), P(sg * hg(GZ0 + 1e-6), GZ0, D + 0.07), P(sg * GIN, GZ0, D + 0.07))
    # through door: black leaf set back behind the panel, with its window, handle and the silver frame round it
    leaf_out = rect(-DOOR_U, DOOR_U, BZ0, DOOR_TOP)
    dwin = rrect(-0.23, 0.23, 1.78, 2.79, 0.08)
    e_leaf = D + 0.015
    M.holes("black", leaf_out, [dwin], lambda u, v: P(u, v, e_leaf))
    M.fan("cabgl", [P(u, v, e_leaf - 0.002) for u, v in dwin])
    for u in (-DOOR_U, DOOR_U):   # reveal between the panel and the leaf
        M.quad("black", P(u, BZ0, D), P(u, DOOR_TOP, D), P(u, DOOR_TOP, e_leaf), P(u, BZ0, e_leaf))
    M.quad("black", P(-DOOR_U, DOOR_TOP, D), P(DOOR_U, DOOR_TOP, D), P(DOOR_U, DOOR_TOP, e_leaf), P(-DOOR_U, DOOR_TOP, e_leaf))
    M.box("frame", e_leaf - 0.05, e_leaf - 0.002, 0.24, 0.29, 1.79, 1.83)      # handle (u -0.27, drawing)
    rf = 0.10; ri = 0.06
    fr = ([(-FRAME_U, BZ0)] + arc_pts(-FRAME_U + rf, FRAME_TOP - rf, rf, np.pi, np.pi / 2, 5)
          + arc_pts(FRAME_U - rf, FRAME_TOP - rf, rf, np.pi / 2, 0, 5) + [(FRAME_U, BZ0), (DOOR_U, BZ0)]
          + arc_pts(DOOR_U - ri, DOOR_TOP - ri, ri, 0, np.pi / 2, 4) + arc_pts(-DOOR_U + ri, DOOR_TOP - ri, ri, np.pi / 2, np.pi, 4)
          + [(-DOOR_U, BZ0)])
    M.holes("frame", fr, [], lambda u, v: P(u, v, D - 0.012))
    # the door's inner top corners: black fillers behind the rounded frame
    # destination display above the door (drawing: 0.58 m by 0.21 m)
    M.fan("black", [P(u, v, D - 0.004) for u, v in rect(-0.35, 0.35, 3.17, 3.48)])
    M.fan("lcd", [P(u, v, D - 0.007) for u, v in rect(-0.29, 0.29, 3.25, 3.45)])
    # headlights and the three small tail lamps behind the dark top of the windscreens (drawing, photos)
    for sg in (-1, 1):
        disc(M, "head" if lights == "head" else "headoff", P, sg * 1.08, 3.22, 0.065, D + 0.05)
        for du, dz in ((-0.14, 3.26), (-0.17, 3.205), (-0.11, 3.205)):
            disc(M, "tail" if lights == "tail" else "tailoff", P, sg * (1.08 + du), dz, 0.022, D + 0.05, n=6)
    # dots under the windscreens
    for u, z, c in dot_layout(dots):
        for sg in (-1, 1):
            disc(M, "e131_dot1" if c == 1 else "e131_dot2", P, sg * u, z, 0.036 if dots == "diagonal" else 0.042, D - 0.003, n=10)
    # wipers parked from a pivot under each windscreen up towards the door (drawing)
    for sg in (-1, 1):
        M.bar("dark", P(sg * 0.97, 1.82, D - 0.012), P(sg * 0.53, 2.33, D - 0.012), 0.03, 0.015)
    # under the front: dark frame, coupler, electric coupler box, hoses
    M.box("black", 0.05, 0.62, -1.22, 1.22, 0.74, SILL)
    
    M.box("coupler", -0.25, -0.05, -0.15, 0.15, 0.72, 0.98)
    M.box("dark", -0.05, 0.40, -0.07, 0.07, 0.80, 0.90, faces="top")
    M.box("coupler", -0.02, 0.30, -0.16, 0.16, 0.36, 0.66)
    for sg in (-1, 1):
        M.box("dark", -0.12, 0.05, sg * 0.20, sg * 0.26, 0.72, 0.86)
        M.box("equip2", 0.10, 0.30, sg * 0.60, sg * 0.80, 0.76, SILL)
    # black skirt: a block either side, sloping back towards the bottom with chamfered outer corners, joined across
    # the top behind the coupler (drawing, photo)
    fx = pw([(0.16, 0.20), (0.45, 0.03), (0.73, 0.03)])
    for sg in (-1, 1):
        sk = [(0.55, 0.73), (1.31, 0.73), (1.31, 0.38), (1.06, 0.16), (0.62, 0.16), (0.55, 0.26)]
        if sg < 0: sk = [(-u, v) for u, v in reversed(sk)]
        loft(M, "skirt", sk, fx, lambda z: 0.40, s=-1, kinks=(0.45,))
    M.box("skirt", 0.12, 0.40, -0.55, 0.55, 0.60, 0.73)

def cab_interior(M, XP=2.12):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.40, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.40, y1, z1))
    win, dr = rrect(-1.05, -0.45, 2.05, 2.75, WIN_R), [(-0.35, FLOOR), (0.35, FLOOR), (0.35, 2.95), (-0.35, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(-0.2, 0.2, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    for a, b in ((-1.25, -0.45), (0.45, 1.25)):
        M.extrude_xz("desk", [(0.20, FLOOR), (0.80, FLOOR), (0.80, 2.02), (0.58, 2.16), (0.20, 2.12)], a, b)
    M.box("dark", 0.95, 1.30, -1.05, -0.65, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -1.05, -0.65, 1.62, 2.35)

# ---------- roof ----------
def roof(M, cab, pantos, roofbox=False, ac=(8.54, 12.67)):
    # air conditioning unit (drawings: 8.5 to 12.7 m from the x = 0 end on every car) on a low base
    M.box("ac", ac[0] + 0.05, ac[1] - 0.05, -1.0, 1.0, 3.50, 3.61, faces="top")
    roof_gear(M, False, ac=ac, vents=(), z=3.60)
    if cab:    # aerials and the horn cover on the front of the roof (drawing)
        M.prism("equip2", "z", 0.70, 0.0, 0.09, 3.56, 3.70, n=8)
        M.prism("equip2", "z", 0.70, 0.0, 0.14, 3.70, 3.74, n=8)
        for xa, hgt in ((1.10, 0.30), (6.15, 0.24), (7.76, 0.30)):
            M.prism("equip2", "z", xa, 0.0, 0.03, 3.60, 3.60 + hgt, n=6)
            M.prism("equip2", "z", xa, 0.0, 0.07, 3.60, 3.65, n=6)
    if roofbox:    # flat roof box beside the air conditioning unit (E131-200 KuHa drawing)
        M.box("ac", 12.85, 17.05, -0.95, 0.95, 3.55, 3.78, faces="top")
        for xg in np.arange(13.05, 16.9, 0.48):
            M.quad("grille", A(xg, -0.955, 3.60), A(xg + 0.30, -0.955, 3.60), A(xg + 0.30, -0.955, 3.74), A(xg, -0.955, 3.74))
            M.quad("grille", A(xg, 0.955, 3.60), A(xg + 0.30, 0.955, 3.60), A(xg + 0.30, 0.955, 3.74), A(xg, 0.955, 3.74))
    for px, raised in pantos:
        panto(M, px, raised=raised)
        if raised: M.box("equip2", px + (1.2 if px > 10 else -1.9), px + (1.9 if px > 10 else -1.2), -0.30, 0.30, 3.58, 3.70, faces="top")

# ---------- whole car ----------
CREW = 1.70
CAB_DOORS = [3.71, 7.32, 12.26, 17.20]          # drawing, measured from the front of the cab
MID_DOORS = [2.66, 7.55, 12.45, 17.34]          # E131-200 middle car drawing (symmetric)
LARGE = 0.37                                    # the bar in the large windows, as a fraction from the low x end

def car_windows(kind, toilet):
    if kind in ("kumoha", "kuha"):
        w = {(NOSE, CREW - 0.38): [(0.40, 1.22, 0.5) + CABWIN], (CREW + 0.38, CAB_DOORS[0] - 0.70): [],
             (CAB_DOORS[0] + 0.70, CAB_DOORS[1] - 0.70): [(5.11, 5.92, None)],
             (CAB_DOORS[1] + 0.70, CAB_DOORS[2] - 0.70): [(8.77, 10.83, LARGE)],
             (CAB_DOORS[2] + 0.70, CAB_DOORS[3] - 0.70): [(13.70, 15.78, LARGE)],
             (CAB_DOORS[3] + 0.70, END1): [] if toilet else [(18.71, 19.48, None)]}
        return CAB_DOORS, w
    w = {(END0, MID_DOORS[0] - 0.70): [(0.50, 1.28, None)],
         (MID_DOORS[0] + 0.70, MID_DOORS[1] - 0.70): [(4.08, 6.13, LARGE)],
         (MID_DOORS[1] + 0.70, MID_DOORS[2] - 0.70): [(8.95, 11.05, LARGE)],
         (MID_DOORS[2] + 0.70, MID_DOORS[3] - 0.70): [(13.87, 15.92, LARGE)],
         (MID_DOORS[3] + 0.70, END1): [(18.72, 19.50, None)]}
    return MID_DOORS, w

def build_car(kind, opts, lights, dots):
    M = Mesh(); cab = kind in ("kumoha", "kuha")
    toilet = opts.get("toilet", False)
    doors, wins = car_windows(kind, toilet)
    x_start = NOSE if cab else END0
    disp = (9.55, 10.07, 3.02, 3.19) if cab else (9.75, 10.27, 3.02, 3.19)
    for s in (-1, 1):
        if cab:
            door(M, s, CREW, half=0.33, jamb=0.05, single=True, opens=False)   # crew door, plain stainless
        for d in doors: door(M, s, d)
        for (a, b), w in sorted(wins.items()):
            panel(M, s, a, b, w, WIN, bands=BANDS)
        top_bands(M, s, x_start, END1, disp)
        side_display(M, s, disp)
    K.roof_strip(M, x_start, END1, prof=PROF, zroof=3.36)
    M.quad("dark", A(x_start, -1.405, SILL), A(END1, -1.405, SILL), A(END1, 1.405, SILL), A(x_start, 1.405, SILL))
    for s in (-1, 1):     # the side below the floor line, down to the sill
        M.quad("stain", A(x_start, s * 1.405, SILL), A(END1, s * 1.405, SILL), A(END1, s * 1.43, 1.05), A(x_start, s * 1.43, 1.05))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 2.14 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + (tuple(w[3:5]) if len(w) > 3 else WIN) for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, doors, [w for w in winlist if w[0] > xi0])
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            if cab and toilet and a > CAB_DOORS[3] and s > 0:
                # toilet room at the inner end of the KuHa E130 (one side), a plain box inside
                M.box("lining", a2, END1 - 0.04, 0.05, LIN - 0.01, FLOOR, 2.40, faces="all"); continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights, dots); cab_interior(M)
    ctype = {"kumoha": "M", "kuha": "Tc"}.get(kind, opts.get("ctype", "T"))
    under(M, ctype, 0.6 if cab else 0.4)
    roof(M, cab, opts.get("pantos", []), opts.get("roofbox", False), ac=(8.54, 12.67))
    return M

if __name__ == "__main__":
    OUT, VAR = sys.argv[1], sys.argv[2]
    V = VARIANTS[VAR]
    MAT.update({"e131_thin": dict(c=V["thin"], metal=0.0, rough=0.45), "e131_thick": dict(c=V["thick"], metal=0.0, rough=0.45),
                "e131_dot1": dict(c=V["dot1"], metal=0.0, rough=0.4), "e131_dot2": dict(c=V["dot2"], metal=0.0, rough=0.4),
                "seat": dict(c=V["seat"], metal=0.0, rough=0.85)})
    man = []
    n = len(V["cars"])
    for i, (t, kind, opts) in enumerate(V["cars"], 1):
        lights = "head" if i == 1 else "tail"
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, opts, lights, V["dots"]), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == n), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
