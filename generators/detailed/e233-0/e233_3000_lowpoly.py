"""JR East E233-3000 (Tokaido / Ueno-Tokyo Line, Shonan livery), simplified low poly, 15-car set
(10-car base set + 5-car add-on set) -> one .glb per car plus formation.json.
usage: python e233_3000_lowpoly.py OUTDIR"""
import sys, json
import numpy as np
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loft, pw, loop, HALF, PROF, FLAT, FLOOR, LIN, END0, END1, CARLEN, CEIL_LOOP, XSECT, HZ, oy,
                         side_strip, roof_strip, panel, door, end_wall, lining, shell_interior, bench, screen, under,
                         roof_gear, panto, bogie, write_glb)

MAT.update({
    "orange": dict(c=(245, 150, 38), metal=0.0, rough=0.45),   # Shonan orange, sampled from your photo
    "sgreen": dict(c=(22, 168, 90), metal=0.0, rough=0.45),    # Shonan green, sampled from your photo
    "gseat":  dict(c=(70, 78, 92), metal=0.0, rough=0.85),
    "toilet": dict(c=(222, 222, 216), metal=0.0, rough=0.5),
    "cap":     dict(c=(208, 210, 212), metal=0.1, rough=0.5),
    "lowface": dict(c=(186, 190, 196), metal=0.45, rough=0.40),   # stainless bumper below the stripes
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "coupler": dict(c=(112, 112, 114), metal=0.5, rough=0.45),
    "cabgl":   dict(c=(10, 20, 28), metal=0.3, rough=0.05, alpha=0.84),     # near black cab glazing, as in your photo
    "headoff": dict(c=(232, 236, 238), metal=0.3, rough=0.2),     # white headlamp lens
})
WIN = (2.00, 2.92)
STRIPES = [(1.44, 1.68, "sgreen"), (1.68, 1.78, "orange")]
BANDS = STRIPES + [(3.07, 3.24, "sgreen")]
TOP = [(3.07, 3.24, "sgreen")]

def door233(M, s, d, half=0.65, single=False, opens=True, slide=-1):
    x0, x1 = d - half, d + half
    wins = [(x0 + 0.11, x1 - 0.11)] if single else [(d - 0.52, d - 0.14), (d + 0.14, d + 0.52)]
    door(M, s, d, half=half, single=single, leaf_win=(2.02, 2.90), leaf_bands=STRIPES, top_bands=TOP, wins=wins,
         opens=opens, slide=slide)

def side_extras(M, s, XN, big=True):
    """Side destination display above the middle window. The commuter cars get the larger two line display
    (about 0.80 m by 0.14 m lit, in a black frame that cuts into the top stripe); the Green cars keep the small one."""
    y = s * (FLAT + 0.008)
    if big:
        M.fan("black", [A(u, y, v) for u, v in rect(9.56, 10.44, 2.94, 3.12)])
        M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.60, 10.40, 2.96, 3.10)])
    else:
        M.fan("black", [A(u, y, v) for u, v in rect(9.72, 10.28, 2.96, 3.06)])
        M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.77, 10.23, 2.98, 3.04)])
    M.box("stain", XN + 0.05, END1 - 0.05, s * 1.43, s * 1.47, 3.27, 3.30, faces="top")

def seats(M, s, a2, b2, doors, semi, between_doors):
    """Long benches, or a facing bay of four seat pairs in the middle when the car has semi cross seating."""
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
        lining(M, s, x0, x1, doors, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, x0) + 0.10, b - 0.10
            if toilet and s < 0 and b2 > 18.0: b2 = 17.6
            if b2 - a2 < 0.6: continue
            between = any(abs(a - (d + 0.70)) < 0.1 for d in doors) and any(abs(b - (d - 0.70)) < 0.1 for d in doors)
            seats(M, s, a2, b2, doors, semi, between)
    if toilet:
        M.box("toilet", 18.0, END1 - 0.05, -LIN, -0.05, FLOOR, 3.0)

# ---------- cab front, traced at true scale from the reference drawing (side and front views) ----------
# xf(z): how far the face sits back from its foremost point, read off the side view
XFZ = [(1.05, 0.07), (1.24, 0.07), (1.30, 0.04), (1.43, 0.02), (1.55, 0.01), (1.61, 0.0), (2.04, 0.0), (2.35, 0.03), (2.65, 0.07),
       (2.96, 0.13), (3.27, 0.20), (3.45, 0.25), (3.51, 0.28), (3.58, 0.31), (3.66, 0.40), (3.69, 0.44)]
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
NOSE = 0.50
# half widths of the face (R0), of the ring part way round the corner (R1) and of the body (R2), read off the front view
R2H = [(1.38, 1.05), (1.42, 1.30), (1.475, 1.55), (1.475, 1.61), (1.475, 2.04), (1.475, 2.35), (1.475, 2.65), (1.475, 2.96)] + HALF[3:]
# Rounded cab corners (20 December, from your photo of the top corner): the face's outer edge (R0) is the body section
# (R2) moved inwards by ROUND everywhere, so the face never sticks out past the body, and the corner between them is one
# rounded edge, swept the same way all the way round from the bottom of the pillar, over the top corner, to the roof.
ROUND = 0.07      # how far the flat face stops short of the body side; also the size of the rounded edge
ROUND_TOP = (0.05, 0.04, 0.04, 0.05, 0.05)   # the same over the top corner (body points at 3.28, 3.41, 3.53, 3.625 and the roof
                                             # centre): smaller there, so the glazing still holds the headlights high in its top
                                             # corners, where the E233-6000 photo puts them
SIDE = 0.08       # how far back along the side the rounding ends (the rest of the nose side is straight)
NSEG = 6          # flat facets across the rounded edge
def pillar(z):    # least width of the flat white pillar (cap at the top) round the glazed area: 10 cm down the sides, 6 cm at the top
    return float(np.interp(z, [3.10, 3.30], [0.10, 0.06]))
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
# the bottom two points (the bumper end of the pillar) are as traced; from 1.55 m up the face is the body section moved in
# by ROUND (ROUND_TOP over the top corner)
R0H = [(1.36, 1.05), (1.40, 1.30)] + _offset_in(R2H[1:], [ROUND] * (len(R2H) - 1 - len(ROUND_TOP)) + list(ROUND_TOP))[1:]
def hw(H, z): return float(np.interp(z, [p[1] for p in H], [p[0] for p in H]))
# black glazed area: tapers from 1.32 m (top) to 1.17 m (stripes) half width, curved top under the roof cap
def panel_w(z): return 1.17 + (min(z, 3.30) - 1.80) * 0.10
BLK = [(3.30, 1.32), (3.38, 1.29), (3.45, 1.20), (3.50, 0.85), (3.52, 0.0)]
def hb(z):
    h = panel_w(z) if z <= 3.30 else float(np.interp(z, [p[0] for p in BLK], [p[1] for p in BLK]))
    return max(0.0, min(h, hw(R0H, z) - pillar(z)))    # keeps a white pillar (cap at the top) round the glazing, as in your photo
WS = (2.45, 3.05)      # see-through windscreen band; above it the lamps and the destination display, below it the dark lower panel

# front destination display (half width, bottom, top of the lit panel; half width, bottom, top of its black frame)
# and the tail lamp offset from the centre line. One display for every E233 set (20 December): your depot line-up
# photo shows them all the same size; the size is the one measured on the E233-7000 photo (1.34 m lit, 1.42 m framed).
# The tail lamps sit just outboard of the frame, as on the E233-7000.
DEST = (0.67, 3.13, 3.39)
DEST_FRAME = (0.71, 3.10, 3.42)
TAIL_U = 0.785

def split_same(halves, zs):
    """Adds a point at each height in zs to every half ring (a copy of the point where a ring already has one there),
    so the rings keep the same number of points and their edges follow the face's own breaks in height and setback."""
    halves = [list(h) for h in halves]
    for z in sorted(zs):
        for h in halves:
            for i in range(len(h) - 1):
                (y0, z0), (y1, z1) = h[i], h[i + 1]
                if abs(z0 - z) < 1e-9: h.insert(i + 1, (y0, z0)); break
                if z0 < z < z1: h.insert(i + 1, (y0 + (y1 - y0) * (z - z0) / (z1 - z0), z)); break
    return halves

def quad_nd(M, m, a, b, c, d):
    """quad without the zero area triangle a repeated point would give"""
    for t in ((a, b, c), (a, c, d)):
        if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-10: M.tri(m, *t)

def corner_rows(Zs):
    """One row per height in Zs (the face strips' own heights, so the face edge and the corner share every point):
    the face edge point F on R0, the matching body point on R2 (same place along the outline), and between them one
    rounded edge: a curve from F out to the body line, turning back along the nose side, then straight to the body."""
    zr = [p[1] for p in R0H]
    rows = []
    for z in Zs:
        if z < zr[0] - 1e-9 or z > zr[-1] + 1e-9: continue
        k = min(max(i for i in range(len(zr)) if zr[i] <= z + 1e-12), len(zr) - 2)
        t = 0.0 if zr[k + 1] == zr[k] else (z - zr[k]) / (zr[k + 1] - zr[k])
        y0 = R0H[k][0] + t * (R0H[k + 1][0] - R0H[k][0])
        y2, z2 = (R2H[k][0] + t * (R2H[k + 1][0] - R2H[k][0]), R2H[k][1] + t * (R2H[k + 1][1] - R2H[k][1]))
        F = np.array((xf(z), y0, z)); K = np.array((xf(z2), y2, z2)); E = np.array((xf(z2) + SIDE, y2, z2))
        pts = [(1 - u) ** 2 * F + 2 * (1 - u) * u * K + u * u * E for u in np.linspace(0, 1, NSEG + 1)]
        rows.append(pts + [np.array((NOSE, y2, z2))])
    return rows

def face_heights():
    Z = sorted(set([z for _, z in R0H] + [z for z, _ in BLK] + [z for z, _ in XFZ if 1.05 < z < 3.585] + [1.24, 1.43, 1.44, 1.68, 1.78, WS[0], WS[1], 3.27]))
    return [z for z in Z if z <= R0H[-1][1] + 1e-9]

def round_corner(M, Z, mat):
    """The rounded cab corner, up the left side, over the top and down the right, one row per face height in Z.
    mat(zlow, zhigh) gives the material between two rows (their heights at the face edge)."""
    half = corner_rows(Z)
    mirror = lambda row: [np.array((p[0], -p[1], p[2])) for p in row]
    rows = [mirror(r) for r in half] + [r for r in reversed(half[:-1])]
    n = len(rows)
    for i in range(n):
        j = (i + 1) % n
        za, zb = rows[i][0][2], rows[j][0][2]
        m = mat(min(za, zb), max(za, zb))
        for c in range(len(rows[i]) - 1):
            quad_nd(M, m, *(np.asarray(A(*q), float) for q in (rows[i][c], rows[j][c], rows[j][c + 1], rows[i][c + 1])))

def build_cab(M, lights):
    Z = face_heights()
    # plain white rounded corners (the stripes stop at the body seam, as on the real car)
    round_corner(M, Z, lambda za, zb: "cap" if za >= 3.38 - 1e-9 else ("white" if za >= 1.44 else "lowface"))
    M.holes("lowface", [(-1.38, 1.05), (1.38, 1.05), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(NOSE, u, v))
    D = 0.05
    P = lambda y, z, e=0.0: A(xf(z) + e, y, z)
    def strip(m, ya, yb, za, zb, e=0.0):
        M.quad(m, P(ya[0], za, e), P(yb[0], za, e), P(yb[1], zb, e), P(ya[1], zb, e))
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        if zb <= 1.44:
            strip("lowface", (-oa, -ob), (oa, ob), za, zb)
        elif zb <= 1.78:   # the stripes run across the dark panel only, between the white pillars
            ia, ib = panel_w(za), panel_w(zb)
            for sg in (-1, 1): strip("white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
            strip("orange" if za >= 1.68 else "sgreen", (-ia, -ib), (ia, ib), za, zb)
        elif zb <= 3.52:   # white pillars and light grey cap round the recessed black glazed area
            ia, ib = hb(za), hb(zb)
            for sg in (-1, 1):
                strip("cap" if za >= 3.38 else "white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
                M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
            strip("cabgl", (-ia, -ib), (ia, ib), za, zb, D)
            if za >= WS[1]:
                strip("black", (-ia, -ib), (ia, ib), za, zb, D + 0.05)
            elif zb <= WS[0]:
                strip("black", (-ia, -ib), (ia, ib), za, zb, D + 0.05)
        else:
            strip("cap", (-oa, -ob), (oa, ob), za, zb)
    w0 = panel_w(1.78)
    M.quad("black", P(-w0, 1.78), P(w0, 1.78), P(w0, 1.78, D), P(-w0, 1.78, D))
    behind = lambda u, v: P(u, v, D + 0.03)     # behind the glass, in front of the backing
    front = lambda u, v: P(u, v, D - 0.006)     # just in front of the glass
    for sg in (-1, 1):
        # round headlight and small tail lamp set straight into the black glazed band, no housing
        ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        M.fan("head" if lights == "head" else "headoff", [front(sg * 0.92 + 0.07 * np.cos(t), 3.32 + 0.07 * np.sin(t)) for t in ang])
        M.fan("tail" if lights == "tail" else "tailoff", [front(sg * TAIL_U + 0.04 * np.cos(t), 3.32 + 0.04 * np.sin(t)) for t in ang[::2]])
    # destination display: top centre of the black band, between the headlights, at their height (your photo)
    M.fan("black", [P(u, v, D - 0.004) for u, v in rect(-DEST_FRAME[0], DEST_FRAME[0], DEST_FRAME[1], DEST_FRAME[2])])
    M.fan("led_o", [P(u, v, D - 0.008) for u, v in rect(-DEST[0], DEST[0], DEST[1], DEST[2])])
    # small display on the lower panel (left as you face the car); y = -(distance right of centre as you face it)
    M.fan("lcd", [behind(-u, v) for u, v in rect(-1.14, -0.68, 2.18, 2.34)])
    # windscreen wipers, read off the front view (u = metres right of centre as you face the car)
    e = D - 0.015
    for (u0, v0), (u1, v1) in (((-0.78, 2.35), (-0.10, 2.35)), ((-0.05, 2.35), (0.58, 2.35)),
                               ((-0.47, 2.35), (0.23, 2.08)), ((0.03, 2.35), (0.84, 2.08)), ((0.88, 2.08), (1.23, 2.97))):
        M.bar("dark", P(-u0, v0, e), P(-u1, v1, e), 0.03, 0.015)
    # bumper under the face: light grey top band, stainless lower band, rounded lower corners
    bump = [(-1.40, 1.20), (1.40, 1.20), (1.38, 1.04), (1.33, 0.97), (-1.33, 0.97), (-1.38, 1.04)]
    bfx = pw([(0.97, 0.0), (1.08, -0.085), (1.20, -0.085)])
    loft(M, "lowface", clipz(bump, 1.08, None), bfx, lambda z: 0.55, kinks=())
    loft(M, "leaf", clipz(bump, None, 1.08), bfx, lambda z: 0.55, kinks=())
    # black under-front with the rounded coupler cover rising into the bumper
    M.box("black", 0.0, 0.62, -1.29, 1.29, 0.70, 0.97)
    hump = [(-0.50, 0.96), (0.50, 0.96), (0.42, 1.07), (0.33, 1.12), (-0.33, 1.12), (-0.42, 1.07)]
    loft(M, "black", hump, lambda z: -0.10, lambda z: 0.20)
    M.box("coupler", -0.27, -0.08, -0.15, 0.15, 0.74, 1.02)      # coupler head
    M.box("dark", -0.08, 0.40, -0.07, 0.07, 0.83, 0.93, faces="top")
    for sg in (-1, 1): M.box("dark", -0.16, 0.0, sg * 0.20, sg * 0.26, 0.76, 0.90)   # air hoses
    # skirt (white): sloped front, centre opening for the coupler, step cut in its top edge (side view), chamfered lower corners
    sk = [(0.69, 0.70), (0.47, 0.51), (0.36, 0.38), (0.33, 0.16), (1.05, 0.16), (1.28, 0.37), (1.28, 0.70)]
    fxs = pw([(0.16, -0.05), (0.22, -0.09), (0.46, -0.08), (0.70, 0.15)])
    bxs = pw([(0.16, 0.65), (0.58, 0.95), (0.70, 0.95)])
    for sg in (-1, 1):
        loft(M, "white", sk, fxs, lambda z: 0.35, s=sg, kinks=(0.22, 0.46))
        loft(M, "white", clipz(sk, None, 0.52), lambda z: 0.35, lambda z: 0.62, s=sg)
        loft(M, "white", clipz(sk, 0.20, None), lambda z: 0.62, bxs, s=sg, kinks=(0.58,))
    M.box("coupler", 0.08, 0.30, -0.36, 0.36, 0.16, 0.48, faces="top")   # grey plate seen through the opening
    # "=" marks and the small box above them, on the right of the skirt as you face the car
    for v0, v1 in ((0.492, 0.523), (0.555, 0.585)):
        M.fan("black", [A(fxs(v) - 0.006, -u, v) for u, v in rect(0.80, 1.03, v0, v1)])
    M.box("black", fxs(0.72) - 0.02, 0.30, -1.03, -0.92, 0.65, 0.72)

def cab_interior(M, XP):
    M.quad("floor", A(0.10, -1.34, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(0.10, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(NOSE, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(NOSE, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.24, FLOOR), (0.85, FLOOR), (0.85, 2.05), (0.62, 2.20), (0.24, 2.14)], -1.25, 1.25)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)

def roof(M, cab, pantos):
    roof_gear(M, cab)
    for k, px in enumerate(pantos):
        panto(M, px, raised=(k == 0))   # second pantograph is carried folded down

# ---------- cars ----------
def build_cab_car(lights, semi, toilet):
    M = Mesh()
    doors = [3.82, 7.47, 12.52, 17.55]
    wins = {(NOSE, 1.42): [(0.60, 1.31, None, 2.47, 2.98)], (2.15, 3.12): [], (4.52, 6.82): [(5.24, 6.00, None)],
            (8.17, 11.82): [(8.96, 11.04, None)], (13.22, 16.85): [(14.00, 16.08, None)], (18.25, END1): [(19.04, 19.75, None)]}
    for s in (-1, 1):
        door233(M, s, 1.78, half=0.315, single=True, opens=False)   # crew door
        for d in doors: door233(M, s, d)
        for (a, b), w in sorted(wins.items()): panel(M, s, a, b, w, WIN, bands=BANDS)
        side_extras(M, s, NOSE)
    roof_strip(M, NOSE, END1)
    M.quad("dark", A(0.05, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(0.05, 1.30, 1.05))
    end_wall(M, END1, 1)
    interior(M, 2.17, doors, dict(sorted(wins.items())[1:]), True, semi, toilet)
    build_cab(M, lights)
    cab_interior(M, 2.15)
    under(M, "Tc", 0.6)
    roof(M, True, [])
    return M

def build_mid(ctype, pantos=(), semi=False, toilet=False):
    M = Mesh()
    doors = [2.45, 7.48, 12.52, 17.55]
    wins = {(END0, 1.75): [(0.25, 0.96, None)], (3.15, 6.78): [(3.92, 6.00, None)], (8.18, 11.82): [(8.96, 11.04, None)],
            (13.22, 16.85): [(14.00, 16.08, None)], (18.25, END1): [(19.04, 19.75, None)]}
    for s in (-1, 1):
        for d in doors: door233(M, s, d)
        for (a, b), w in sorted(wins.items()): panel(M, s, a, b, w, WIN, bands=BANDS)
        side_extras(M, s, END0)
    roof_strip(M, END0, END1)
    M.quad("dark", A(END0, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(END0, 1.30, 1.05))
    end_wall(M, END1, 1); end_wall(M, END0, -1)
    interior(M, END0 + 0.02, doors, wins, False, semi, toilet)
    under(M, ctype)
    roof(M, False, pantos)
    return M

# Green car (SaRo, bilevel): tall roof, lowered floor between the bogies, single doors near each end
GH = [(1.475, 3.40), (1.43, 3.62), (1.30, 3.82), (1.00, 3.98), (0.55, 4.05), (0.0, 4.07)]
GTOP = [(-y, z) for y, z in GH] + [(y, z) for y, z in reversed(GH[:-1])]
XL0, XL1 = 4.75, 15.25

def build_green(mirror=False, toilet=False):
    M = Mesh()
    ends_w = [(1.48, 2.36), (2.44, 3.31)]; ends_w2 = [(16.73, 17.58), (17.69, 18.52), (18.65, 19.48)]
    upper = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30), (13.50, 14.26)]
    lower = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30)]
    dA, dB = 4.12, 15.92
    for s in (-1, 1):
        y = s * FLAT
        f = lambda u, v, y=y: A(u, y, v)
        for a, b, ws in ((END0, dA - 0.53, ends_w), (dB + 0.53, END1, ends_w2)):
            side_strip(M, "stain", s, a, b, 1.05, 1.55)
            holes = [rrect(w0, w1, WIN[0], WIN[1], WIN_R) for w0, w1 in ws]
            M.holes("stain", [(a, 1.55), (b, 1.55), (b, 3.40), (a, 3.40)], holes, f)
            for h in holes:
                M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            for z0, z1, m in BANDS: side_strip(M, m, s, a, b, z0, z1, off=0.005)
        for d in (dA, dB):
            door233(M, s, d, half=0.48, single=True, slide=1 if d < 10 else -1)   # leaf slides towards the middle of the car, clear of the windows
            M.quad("stain", A(d - 0.53, y, 3.10), A(d + 0.53, y, 3.10), A(d + 0.53, y, 3.40), A(d - 0.53, y, 3.40))
        a, b = dA + 0.53, dB - 0.53
        hl = [rrect(w0, w1, 1.13, 1.95, WIN_R) for w0, w1 in lower] + [rrect(w0, w1, 2.76, 3.28, WIN_R) for w0, w1 in upper]
        outline = [(a, 1.05), (XL0, 1.05), (XL0 + 0.35, 0.49), (XL1 - 0.35, 0.49), (XL1, 1.05), (b, 1.05), (b, 3.40), (a, 3.40)]
        M.holes("stain", outline, hl, f)
        for h in hl:
            M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        yo = s * (FLAT + 0.005)
        M.quad("orange", A(a, yo, 2.47), A(b, yo, 2.47), A(b, yo, 2.59), A(a, yo, 2.59))
        M.quad("sgreen", A(a, yo, 2.07), A(b, yo, 2.07), A(b, yo, 2.45), A(a, yo, 2.45))
        side_extras(M, s, END0, big=False)
    M.quad("dark", A(END0, -1.30, 1.05), A(XL0, -1.30, 1.05), A(XL0, 1.30, 1.05), A(END0, 1.30, 1.05))
    M.quad("dark", A(XL1, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(XL1, 1.30, 1.05))
    M.quad("dark", A(XL0 + 0.35, -FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49), A(XL1 - 0.35, FLAT, 0.49), A(XL0 + 0.35, FLAT, 0.49))
    M.quad("stain", A(XL0, -FLAT, 1.05), A(XL0, FLAT, 1.05), A(XL0 + 0.35, FLAT, 0.49), A(XL0 + 0.35, -FLAT, 0.49))
    M.quad("stain", A(XL1, -FLAT, 1.05), A(XL1, FLAT, 1.05), A(XL1 - 0.35, FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.6 else "stain", A(END0, y0, z0), A(END1, y0, z0), A(END1, y1, z1), A(END0, y1, z1))
    gprof = [(-1.30, 1.05), (-1.42, 1.30), (-1.475, 1.55)] + GTOP + [(1.475, 1.55), (1.42, 1.30), (1.30, 1.05)]
    end_wall(M, END0, -1, prof=gprof); end_wall(M, END1, 1, prof=gprof)
    for xa_, xb_ in ((0.5, 1.9), (18.1, 19.5)):
        M.box("ac", xa_, xb_, -0.85, 0.85, 4.05, 4.20, faces="top"); M.quad("grille", A(xa_ + 0.1, -0.7, 4.205), A(xb_ - 0.1, -0.7, 4.205), A(xb_ - 0.1, 0.7, 4.205), A(xa_ + 0.1, 0.7, 4.205))
    # interior: two decks in the middle, single deck over the bogies
    LF, UF = 0.62, 2.30
    M.quad("floor", A(XL0 + 0.35, -1.34, LF), A(XL1 - 0.35, -1.34, LF), A(XL1 - 0.35, 1.34, LF), A(XL0 + 0.35, 1.34, LF))
    M.box("floor", XL0 + 0.6, XL1 - 0.6, -LIN, LIN, UF - 0.12, UF)
    for xa_, xb_ in ((END0, XL0 + 0.35), (XL1 - 0.35, END1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("ceiling", A(END0, y0 * 0.95, z0 - 0.08), A(END1, y0 * 0.95, z0 - 0.08), A(END1, y1 * 0.95, z1 - 0.08), A(END0, y1 * 0.95, z1 - 0.08))
    for s in (-1, 1):
        y = s * LIN
        M.holes("lining", [(END0, FLOOR), (XL0, FLOOR), (XL0 + 0.35, LF), (XL1 - 0.35, LF), (XL1, FLOOR), (END1, FLOOR), (END1, 3.35), (END0, 3.35)],
                [rrect(w0, w1, WIN[0], WIN[1], WIN_R) for w0, w1 in ends_w + ends_w2] + hl + [rect(d - 0.48, d + 0.48, FLOOR + 0.01, 2.95) for d in (dA, dB)],
                lambda u, v, y=y: A(u, y, v))
        rows = [(x, LF) for x in np.arange(XL0 + 0.75, XL1 - 1.2, 0.97)] + [(x, UF) for x in np.arange(XL0 + 0.85, XL1 - 1.1, 0.97)] + \
               [(x, FLOOR) for x in list(np.arange(END0 + 0.9, dA - 0.7, 0.97)) + list(np.arange(dB + 0.75, END1 - 0.5, 0.97))]
        for x, fl in rows:   # one block per pair of seats (2+2 layout)
            M.box("gseat", x, x + 0.50, s * 0.32, s * 1.26, fl + 0.10, fl + 0.44, faces="top")
            M.box("gseat", x + 0.48, x + 0.60, s * 0.32, s * 1.26, fl + 0.44, fl + 1.12, faces="top")
    for fl, zc in ((LF, UF - 0.14), (UF, 3.90)):
        for s in (-1, 1):
            M.quad("lightstrip", A(XL0 + 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.45, zc - 0.01), A(XL0 + 0.6, s * 0.45, zc - 0.01))
    if toilet:
        M.box("toilet", 18.3, END1 - 0.05, -LIN, -0.05, FLOOR, 3.2)
    M.box("black", 0.6, XL0, -1.18, 1.18, 0.98, 1.05); M.box("black", XL1, 19.6, -1.18, 1.18, 0.98, 1.05)
    M.box("equip", 0.9, 1.9, -1.1, 1.1, 0.62, 0.98); M.box("equip2", 18.2, 19.2, -1.1, 1.1, 0.62, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, False)
    if mirror:
        M.mapped(lambda p: A(CARLEN - p[0], -p[1], p[2]))
    return M

# front to rear: cars 15 to 11 are the add-on set, 10 to 1 the base set (car 10's cab meets car 11's cab, 0.72 m gap)
FORMATION = [
    ("car15_kuha_e233_3500", lambda: build_cab_car("head", True, False), False),
    ("car14_saha_e233_3000", lambda: build_mid("T", (), True), False),
    ("car13_moha_e233_3600", lambda: build_mid("M", (3.4, 16.6)), False),
    ("car12_moha_e232_3600", lambda: build_mid("Mp"), False),
    ("car11_kuha_e232_3500", lambda: build_cab_car("off", False, True), True),
    ("car10_kuha_e233_3000", lambda: build_cab_car("off", True, True), False),
    ("car09_moha_e233_3200", lambda: build_mid("M", (3.4,), True), False),
    ("car08_moha_e232_3000", lambda: build_mid("Mp"), False),
    ("car07_moha_e233_3400", lambda: build_mid("M", (3.4,)), False),
    ("car06_moha_e232_3800", lambda: build_mid("Mp", (), False, True), False),
    ("car05_saro_e233_3000", lambda: build_green(False, True), False),
    ("car04_saro_e232_3000", lambda: build_green(True, False), False),
    ("car03_moha_e233_3000", lambda: build_mid("M", (3.4, 16.6)), False),
    ("car02_moha_e232_3400", lambda: build_mid("Mp", (), True), False),
    ("car01_kuha_e232_3000", lambda: build_cab_car("tail", True, True), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for name, fn, flip in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.72 if name.startswith("car10") else 0.0)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
