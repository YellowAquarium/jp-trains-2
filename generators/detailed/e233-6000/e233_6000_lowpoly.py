"""JR East E233-6000 (Yokohama Line), simplified low poly, 8-car set -> one .glb per car plus formation.json.

Built from the E233-3000 generator (wide body, doors, windows, interior, bogies, roof gear and door system), with the
Yokohama Line livery and the cab front details read off photos of the real cars:
  - yellow-green over deep green below the windows and a yellow-green band above them, on every car and door leaf,
  - on the cab front, a two-tone band (yellow-green over deep green) under the black glazed area, taller than on the
    E233-1000, with a plain black strip above it where the real cars carry the line name,
  - a wide grey destination display panel at the top of the black area with the full colour LED in its middle, a square
    red tail lamp either side of the LED and a round headlight near each upper corner.
usage: python e233_6000_lowpoly.py OUTDIR"""
import sys, json
import numpy as np
import e233_3000_lowpoly as B
from e233_3000_lowpoly import (xf, X1, NOSE, R0H, R1H, R2H, hw, panel_w, BLK, hb, WS, XFZ, split_same, quad_nd)
from lowpoly_kit import MAT, Mesh, A, rect, clipz, loft, pw, loop, write_glb, panto as kit_panto

MAT.update({
    "ygreen": dict(c=(150, 205, 80), metal=0.0, rough=0.45),    # Yokohama Line yellow-green, sampled from photos
    "sgreen": dict(c=(0, 136, 96), metal=0.0, rough=0.45),      # deep green under it, sampled from photos
    "dispgrey": dict(c=(70, 76, 78), metal=0.1, rough=0.3),     # grey glazed panel round the destination display
})
# side stripes, measured on your flat side view of car 4 (E233-6013) laid over the model at true scale:
# deep green 1.49 to 1.60 m and yellow-green 1.60 to 1.81 m below the windows, and a yellow-green band 3.05 to 3.19 m
# above them, carried across the door leaves as on the E233-3000
B.STRIPES = [(1.49, 1.60, "sgreen"), (1.60, 1.81, "ygreen")]
B.TOP = [(3.05, 3.19, "ygreen")]
B.BANDS = B.STRIPES + B.TOP

# cab front, measured on a head-on photo of H013 laid over the E233-1000 cab at 120 px per metre
FB, FT = 1.58, 1.83            # front band: deep green 1.44 to FB, yellow-green FB to FT
DISP_PANEL, DISP_LED, DISP_Z = 0.80, 0.56, (3.24, 3.47)
HEAD_U, HEAD_Z, HEAD_R = 0.97, 3.37, 0.075
TAIL_U = 0.69

def build_cab(M, lights):
    # corner rings split at every height where the face strips or the face's setback change, as in the E233-3000 fix of
    # 20 December: otherwise a straight ring edge spans a bend in the face and leaves a slit at the top corners
    zs = set([z for _, z in R0H] + [z for z, _ in BLK] + [z for z, _ in XFZ] + [1.24, 1.43, 1.44, FB, FT, WS[0], WS[1], 3.27])
    zs = [z for z in zs if 1.05 < z < 3.585]
    R0, R1, R2 = (loop(h) for h in split_same((R0H, R1H, R2H), zs))
    P0 = [A(xf(z), y, z) for y, z in R0]; P1 = [A(X1(z), y, z) for y, z in R1]; P2 = [A(NOSE, y, z) for y, z in R2]
    n = len(P0); assert len(P1) == n and len(P2) == n
    for i in range(n):   # plain white cab corners (the stripes stop at the body seam, as on the real car)
        j = (i + 1) % n
        for Pa, Pb in ((P0, P1), (P1, P2)):
            zmin = min(Pa[i][2], Pa[j][2])
            m = "cap" if zmin >= 3.42 else ("white" if zmin >= 1.44 else "lowface")
            quad_nd(M, m, Pa[i], Pa[j], Pb[j], Pb[i])
    M.holes("lowface", [(-1.38, 1.05), (1.38, 1.05), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(NOSE, u, v))
    D = 0.05
    Z = sorted(set([z for _, z in R0H] + [z for z, _ in BLK] + [z for z, _ in XFZ if 1.05 < z < 3.585] + [1.24, 1.43, 1.44, FB, FT, WS[0], WS[1], 3.27]))
    P = lambda y, z, e=0.0: A(xf(z) + e, y, z)
    def strip(m, ya, yb, za, zb, e=0.0):
        M.quad(m, P(ya[0], za, e), P(yb[0], za, e), P(yb[1], zb, e), P(ya[1], zb, e))
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        if zb <= 1.44:
            strip("lowface", (-oa, -ob), (oa, ob), za, zb)
        elif zb <= FT + 1e-9:   # the two-tone band runs across the dark panel only, between the white pillars
            ia, ib = panel_w(za), panel_w(zb)
            for sg in (-1, 1): strip("white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
            strip("ygreen" if za >= FB - 1e-9 else "sgreen", (-ia, -ib), (ia, ib), za, zb)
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
    w0 = panel_w(FT)
    M.quad("black", P(-w0, FT), P(w0, FT), P(w0, FT, D), P(-w0, FT, D))
    behind = lambda u, v: P(u, v, D + 0.03)     # behind the glass, in front of the backing
    front = lambda u, v: P(u, v, D - 0.006)     # just in front of the glass
    ang = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    # dark grey panel on the glass holding the destination display and the tail lamps (head-on photo, H013)
    M.fan("dispgrey", [P(u, v, D - 0.004) for u, v in rect(-DISP_PANEL, DISP_PANEL, DISP_Z[0], DISP_Z[1])])
    # full colour LED destination display in the middle of that panel
    M.fan("led_o", [P(u, v, D - 0.008) for u, v in rect(-DISP_LED, DISP_LED, DISP_Z[0] + 0.03, DISP_Z[1] - 0.03)])
    for sg in (-1, 1):
        # round headlight near each upper corner of the black band, square red tail lamp inboard of it (tail photo, H017)
        M.fan("head" if lights == "head" else "headoff", [front(sg * HEAD_U + HEAD_R * np.cos(t), HEAD_Z + HEAD_R * np.sin(t)) for t in ang])
        M.fan("tail" if lights == "tail" else "tailoff", [P(u, v, D - 0.008) for u, v in rect(sg * TAIL_U - 0.055, sg * TAIL_U + 0.055, HEAD_Z - 0.065, HEAD_Z + 0.065)])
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


B.build_cab = build_cab        # the cab cars built by the E233-3000 generator now get this front

# pantographs, measured on your side view of car 4 (E233-6013): frames centred 2.70 m from each end of the car. The main
# one stands at the front (Hachioji) end of the car; car 4's spare at the other end is folded down (English Wikipedia: one
# of car 4's two is a spare). Each has its knee towards the nearer car end, as on the E233-5000.
PANTO, SPARE = 2.70, 17.30

def panto_e233_6000(M, px, raised=True):
    """The kit's pantograph, mirrored along the car when it stands in the front half, so the knee points to the car end."""
    if px >= 10.0:
        return kit_panto(M, px, raised)
    P = Mesh(); kit_panto(P, 20.0 - px, raised)
    mir = lambda p: np.array((20.0 - p[0], p[1], p[2]))
    for m, L in P.t.items():
        for a, b, c in L: M.tri(m, mir(a), mir(c), mir(b))     # b and c swapped to keep the faces facing out
B.panto = panto_e233_6000

def wimax_antennas(M):
    """Two short white antennas on the roof centre line near the gangway end of the KuHa E232 (car 1), for the on-board
    information system (Japanese Wikipedia: E233-5000 and later; positions read off your photo of the model set)."""
    top = 3.65
    for x in (15.6, 16.6):
        M.box("white", x - 0.05, x + 0.05, -0.05, 0.05, top - 0.02, top + 0.16)
        M.box("white", x - 0.07, x + 0.07, -0.07, 0.07, top + 0.16, top + 0.19)

def kuha_e232():
    M = B.build_cab_car("tail", False, False); wimax_antennas(M); return M

# front to rear: car 8 (KuHa E233-6000, Hachioji end) to car 1 (KuHa E232-6000, Higashi-Kanagawa end), English Wikipedia
FORMATION = [
    ("car08_kuha_e233_6000", lambda: B.build_cab_car("head", False, False), False),
    ("car07_moha_e233_6400", lambda: B.build_mid("M", (PANTO,)), False),
    ("car06_moha_e232_6400", lambda: B.build_mid("Mp"), False),
    ("car05_saha_e233_6000", lambda: B.build_mid("T"), False),
    ("car04_moha_e233_6000", lambda: B.build_mid("M", (PANTO, SPARE)), False),
    ("car03_moha_e232_6000", lambda: B.build_mid("Mp"), False),
    ("car02_saha_e233_6200", lambda: B.build_mid("T"), False),
    ("car01_kuha_e232_6000", kuha_e232, True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; man = []
    for name, fn, flip in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.0)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
