"""JR East E233-8000 (Nambu Line), simplified low poly, 6-car set -> one .glb per car plus formation.json.

Built on the E233-3000 generator: the same wide 2,950 mm body, doors, windows, cab, interior and roof gear. What
changes is the configuration, read off the K.Y. Chung (Nanyue Express) drawing of the E233-8000 and photos:
  - the Nambu Line livery: below the windows a yellow, orange and brown band (top to bottom), across the door leaves
    too; a yellow band above the windows; on the cab face the same three bands between the corner pillars,
  - the Nambu Line emblem on the cab sides behind the crew door, and the skyline graphic on the cab cars' band,
  - pantograph positions and underfloor equipment from the drawing,
  - red-brown seat cushions with mustard backs (interior photo),
  - 6 cars: KuHa E232-8000 (Tachikawa end) at the front, KuHa E233-8000 (Kawasaki end) at the rear.
usage: python e233_8000_lowpoly.py OUTDIR [car prefixes...]"""
import sys, json
import numpy as np
import e233_3000_lowpoly as B
from lowpoly_kit import (MAT, A, rect, clipz, loft, pw, loop, FLAT, LIN, FLOOR, write_glb)

MAT.update({
    "nyellow": dict(c=(252, 204, 40), metal=0.0, rough=0.45),   # Nambu yellow, between the head-on photo and the drawing
    "norange": dict(c=(228, 104, 32), metal=0.0, rough=0.45),   # orange band
    "nbrown":  dict(c=(80, 34, 22), metal=0.0, rough=0.45),     # thin brown band at the foot of the stripes
    "seat":    dict(c=(150, 52, 40), metal=0.0, rough=0.85),    # red-brown cushions (interior photo)
    "seatback": dict(c=(186, 136, 52), metal=0.0, rough=0.85),  # mustard patterned backs, as one flat colour
    "nlogo_sun": dict(c=(246, 190, 30), metal=0.0, rough=0.5),  # emblem: the yellow sun
    "nlogo_ray": dict(c=(226, 120, 30), metal=0.0, rough=0.5),  # emblem: the orange ring round the sun
})

# ---------- livery ----------
# Band widths from the K.Y. Chung drawing and two photos (they agree): yellow 0.21 m, orange 0.11 m, brown 0.04 m below
# the windows, yellow 0.16 m above them. Heights: the drawing and a side photo put the top of the yellow about 0.13 m
# under the windows, the head-on photo and the front drawing put the foot of the brown about 0.5 m above the black
# under-front; 1.47 to 1.83 m sits between the two on this model's body (see README).
STRIPES = [(1.47, 1.51, "nbrown"), (1.51, 1.62, "norange"), (1.62, 1.83, "nyellow")]
TOP = [(3.05, 3.21, "nyellow")]
B.STRIPES = STRIPES
B.TOP = TOP
B.BANDS = STRIPES + TOP

# ---------- seats: cushion and back in different colours ----------
def bench(M, s, a, b, seat="seat"):
    M.box("seatbase", a, b, s * (LIN - 0.44), s * (LIN - 0.01), FLOOR, 1.50, faces="top")
    M.box(seat, a, b, s * (LIN - 0.52), s * (LIN - 0.01), 1.50, 1.62, faces="top")
    M.box("seatback", a, b, s * (LIN - 0.10), s * (LIN - 0.01), 1.62, 2.06, faces="top")
B.bench = bench

# ---------- cab front: the E233-3000 face with the Nambu bands ----------
xf, hw, hb, panel_w, X1 = B.xf, B.hw, B.hb, B.panel_w, B.X1
R0H, R1H, R2H, BLK, NOSE, WS = B.R0H, B.R1H, B.R2H, B.BLK, B.NOSE, B.WS
ZS0, ZS1 = STRIPES[0][0], STRIPES[-1][1]     # foot and top of the bands on the face

def build_cab(M, lights):
    # corner rings split at every height where the face strips or the face's setback change (the E233-5000 fix of
    # 20 December), so no straight ring edge spans a bend in the face and leaves a slit at the corners
    zs = set([z for _, z in R0H] + [z for z, _ in BLK] + [z for z, _ in B.XFZ] + [1.24] + [b[0] for b in STRIPES] + [ZS1, WS[0], WS[1], 3.27])
    zs = [z for z in zs if 1.05 < z < 3.585]
    R0, R1, R2 = (loop(h) for h in B.split_same((R0H, R1H, R2H), zs))
    P0 = [A(xf(z), y, z) for y, z in R0]; P1 = [A(X1(z), y, z) for y, z in R1]; P2 = [A(NOSE, y, z) for y, z in R2]
    n = len(P0); assert len(P1) == n and len(P2) == n
    for i in range(n):   # plain white cab corners: the bands stop at the pillars and start again on the body side
        j = (i + 1) % n
        for Pa, Pb in ((P0, P1), (P1, P2)):
            zmin = min(Pa[i][2], Pa[j][2])
            m = "cap" if zmin >= 3.42 else ("white" if zmin >= ZS0 else "lowface")
            B.quad_nd(M, m, Pa[i], Pa[j], Pb[j], Pb[i])
    M.holes("lowface", [(-1.38, 1.05), (1.38, 1.05), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(NOSE, u, v))
    D = 0.05
    Z = sorted(set([z for _, z in R0H] + [z for z, _ in BLK] + [z for z, _ in B.XFZ if 1.05 < z < 3.585] + [1.24] + [b[0] for b in STRIPES] + [ZS1, WS[0], WS[1], 3.27]))
    P = lambda y, z, e=0.0: A(xf(z) + e, y, z)
    def strip(m, ya, yb, za, zb, e=0.0):
        M.quad(m, P(ya[0], za, e), P(yb[0], za, e), P(yb[1], zb, e), P(ya[1], zb, e))
    def band(z):
        for z0, z1, m in STRIPES:
            if z0 - 1e-6 <= z < z1 - 1e-6: return m
        return STRIPES[-1][2]
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(R0H, za), hw(R0H, zb)
        if zb <= ZS0 + 1e-6:
            strip("lowface", (-oa, -ob), (oa, ob), za, zb)
        elif zb <= ZS1 + 1e-6:   # the three bands run across the dark panel only, between the white pillars
            ia, ib = panel_w(za), panel_w(zb)
            for sg in (-1, 1): strip("white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
            strip(band(za), (-ia, -ib), (ia, ib), za, zb)
        elif zb <= 3.52:   # white pillars and light grey cap round the recessed black glazed area
            ia, ib = hb(za), hb(zb)
            for sg in (-1, 1):
                strip("cap" if za >= 3.38 else "white", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
                M.quad("black", P(sg * ia, za), P(sg * ib, zb), P(sg * ib, zb, D), P(sg * ia, za, D))
            strip("cabgl", (-ia, -ib), (ia, ib), za, zb, D)
            if za >= WS[1] - 1e-6 or zb <= WS[0] + 1e-6:
                strip("black", (-ia, -ib), (ia, ib), za, zb, D + 0.05)
        else:
            strip("cap", (-oa, -ob), (oa, ob), za, zb)
    w0 = panel_w(ZS1)
    M.quad("black", P(-w0, ZS1), P(w0, ZS1), P(w0, ZS1, D), P(-w0, ZS1, D))
    behind = lambda u, v: P(u, v, D + 0.03)
    front = lambda u, v: P(u, v, D - 0.006)
    for sg in (-1, 1):
        ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        M.fan("head" if lights == "head" else "headoff", [front(sg * 0.92 + 0.07 * np.cos(t), 3.32 + 0.07 * np.sin(t)) for t in ang])
        M.fan("tail" if lights == "tail" else "tailoff", [front(sg * 0.75 + 0.04 * np.cos(t), 3.32 + 0.04 * np.sin(t)) for t in ang[::2]])
    M.fan("black", [P(u, v, D - 0.004) for u, v in rect(-0.50, 0.50, 3.22, 3.42)])
    M.fan("led_o", [P(u, v, D - 0.008) for u, v in rect(-0.45, 0.45, 3.245, 3.395)])
    M.fan("lcd", [behind(-u, v) for u, v in rect(-1.14, -0.68, 2.18, 2.34)])
    e = D - 0.015
    for (u0, v0), (u1, v1) in (((-0.78, 2.35), (-0.10, 2.35)), ((-0.05, 2.35), (0.58, 2.35)),
                               ((-0.47, 2.35), (0.23, 2.08)), ((0.03, 2.35), (0.84, 2.08)), ((0.88, 2.08), (1.23, 2.97))):
        M.bar("dark", P(-u0, v0, e), P(-u1, v1, e), 0.03, 0.015)
    # bumper, under-front and coupler: as on the E233-3000
    bump = [(-1.40, 1.20), (1.40, 1.20), (1.38, 1.04), (1.33, 0.97), (-1.33, 0.97), (-1.38, 1.04)]
    bfx = pw([(0.97, 0.0), (1.08, -0.085), (1.20, -0.085)])
    loft(M, "lowface", clipz(bump, 1.08, None), bfx, lambda z: 0.55, kinks=())
    loft(M, "leaf", clipz(bump, None, 1.08), bfx, lambda z: 0.55, kinks=())
    M.box("black", 0.0, 0.62, -1.29, 1.29, 0.70, 0.97)
    hump = [(-0.50, 0.96), (0.50, 0.96), (0.42, 1.07), (0.33, 1.12), (-0.33, 1.12), (-0.42, 1.07)]
    loft(M, "black", hump, lambda z: -0.10, lambda z: 0.20)
    M.box("coupler", -0.27, -0.08, -0.15, 0.15, 0.74, 1.02)
    M.box("dark", -0.08, 0.40, -0.07, 0.07, 0.83, 0.93, faces="top")
    for sg in (-1, 1): M.box("dark", -0.16, 0.0, sg * 0.20, sg * 0.26, 0.76, 0.90)
    # skirt: the E233-3000 skirt, white as on the drawing, with the grey plate between the two blocks
    sk = SKIRT
    fxs = pw([(0.16, -0.05), (0.22, -0.09), (0.46, -0.08), (0.70, 0.15)])
    bxs = pw([(0.16, 0.65), (0.58, 0.95), (0.70, 0.95)])
    for sg in (-1, 1):
        loft(M, "white", sk, fxs, lambda z: 0.35, s=sg, kinks=(0.22, 0.46))
        loft(M, "white", clipz(sk, None, 0.52), lambda z: 0.35, lambda z: 0.62, s=sg)
        loft(M, "white", clipz(sk, 0.20, None), lambda z: 0.62, bxs, s=sg, kinks=(0.58,))
    M.box("coupler", 0.08, 0.30, -0.36, 0.36, 0.16, 0.48, faces="top")   # dark plate seen between the blocks
    for v0, v1 in ((0.492, 0.523), (0.555, 0.585)):
        M.fan("black", [A(fxs(v) - 0.006, -u, v) for u, v in rect(0.80, 1.03, v0, v1)])
    M.box("black", fxs(0.72) - 0.02, 0.30, -1.03, -0.92, 0.65, 0.72)

SKIRT = [(0.69, 0.70), (0.47, 0.51), (0.36, 0.38), (0.33, 0.16), (1.05, 0.16), (1.28, 0.37), (1.28, 0.70)]
B.build_cab = build_cab

# ---------- Nambu Line emblem on the cab sides, between the crew door and the first passenger door ----------
# measured off the drawing: a half disc 0.66 m wide, top 2.91 m, centred 2.55 m behind the nose, over a 0.08 m base
EMB_X, EMB_R, EMB_ZB, EMB_Z0 = 2.55, 0.33, 2.58, 2.50
MAT["nlogo_green"] = dict(c=(170, 200, 60), metal=0.0, rough=0.5)

def emblem(M, s):
    """White outline; rings of orange, yellow-green and yellow round a pale sun; a dark brown skyline across the foot
    and a white lettering strip under it (plain white). Flat layers a few millimetres off the side."""
    y = lambda k: s * (FLAT + 0.004 + 0.0015 * k)
    f = lambda u, v, k: A(u, y(k), v)
    def dome(r, k, m, zb=EMB_ZB, z0=None, n=14):
        pts = [(EMB_X + r * np.cos(t), zb + r * np.sin(t)) for t in np.linspace(0, np.pi, n + 1)]
        if z0 is not None: pts = [(EMB_X - r, z0), (EMB_X + r, z0)] + pts
        else: pts = pts[::-1][::-1]
        M.fan(m, [f(u, v, k) for u, v in pts])
    dome(EMB_R, 0, "white", z0=EMB_Z0)
    dome(EMB_R - 0.025, 1, "nlogo_ray")
    dome(EMB_R - 0.055, 2, "nlogo_green")
    dome(EMB_R - 0.085, 3, "nlogo_sun")
    dome(0.10, 4, "white", zb=EMB_ZB + 0.03, n=8)
    w = EMB_R - 0.03; z0 = EMB_ZB - 0.035
    sky = [(EMB_X - w, z0), (EMB_X + w, z0), (EMB_X + w, z0 + 0.06), (EMB_X + 0.20, z0 + 0.06), (EMB_X + 0.20, z0 + 0.09),
           (EMB_X + 0.15, z0 + 0.09), (EMB_X + 0.15, z0 + 0.065), (EMB_X + 0.02, z0 + 0.065), (EMB_X + 0.02, z0 + 0.075),
           (EMB_X - 0.10, z0 + 0.075), (EMB_X - 0.10, z0 + 0.11), (EMB_X - 0.14, z0 + 0.11), (EMB_X - 0.14, z0 + 0.07),
           (EMB_X - 0.22, z0 + 0.07), (EMB_X - 0.22, z0 + 0.10), (EMB_X - 0.25, z0 + 0.10), (EMB_X - 0.25, z0 + 0.06),
           (EMB_X - w, z0 + 0.06)]
    M.holes("nbrown", sky, [], lambda u, v: f(u, v, 5))

# skyline graphic on the yellow band of the cab cars, between the 2nd and 3rd passenger doors (drawing, photos)
SKY_X0, SKY_X1 = 8.35, 11.65
SKYLINE = [(0.00, 0.06), (0.10, 0.06), (0.10, 0.13), (0.16, 0.13), (0.16, 0.08), (0.27, 0.08), (0.27, 0.17), (0.31, 0.17),
           (0.31, 0.10), (0.44, 0.10), (0.44, 0.07), (0.55, 0.07), (0.55, 0.12), (0.60, 0.12), (0.60, 0.05), (0.72, 0.05),
           (0.72, 0.09), (0.80, 0.09), (0.80, 0.04), (1.00, 0.04)]
def skyline(M, s):
    z0 = STRIPES[-1][0]
    y = s * (FLAT + 0.009)            # in front of the bands, which stand 5 mm off the side
    pts = [(SKY_X0, z0), (SKY_X1, z0)] + [(SKY_X0 + (SKY_X1 - SKY_X0) * u, z0 + h) for u, h in reversed(SKYLINE)]
    M.holes("nbrown", pts, [], lambda u, v: A(u, y, v))

# underfloor equipment, measured off the drawing: (x0, x1, bottom height) with x from the end of the car nearer the
# front of the train (cab cars: from the nose); car 6 isn't drawn and copies car 1
UNDER = {
    "Tc": [(5.04, 5.41, 0.50), (5.81, 5.98, 0.70), (6.07, 6.64, 0.45), (6.75, 7.08, 0.55), (7.19, 12.89, 0.44), (13.22, 14.17, 0.42), (14.41, 15.01, 0.44)],
    "M":  [(5.26, 6.69, 0.44), (7.06, 11.24, 0.44), (11.75, 12.89, 0.55), (13.00, 14.72, 0.42)],
    "M4": [(5.26, 6.71, 0.44), (7.06, 7.96, 0.42), (8.16, 11.24, 0.42), (11.75, 12.89, 0.55), (13.00, 14.72, 0.42)],
    "Mp": [(4.82, 4.99, 0.70), (5.26, 5.59, 0.53), (7.13, 11.13, 0.42), (11.75, 12.89, 0.55), (12.98, 14.72, 0.42)],
    "Mp5": [(4.75, 4.93, 0.70), (5.26, 5.59, 0.53), (11.77, 12.89, 0.55), (13.00, 14.72, 0.53)],
}
CUR = {"under": "Tc"}
def under(M, ctype, x0=0.4):
    for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
    for k, (a, b, z0) in enumerate(UNDER[CUR["under"]]):
        M.box("equip" if k % 2 == 0 else "equip2", a, b, -1.16, 1.16, z0, 0.98)
    for bc in (3.1, 16.9): B.bogie(M, bc, ctype in ("M", "Mp"))
B.under = under

def roof(M, cab, pantos):
    """Roof gear as on the E233-3000; a roof vent that would sit under a pantograph moves clear of it."""
    vents = [v if all(abs(v - p) > 1.3 for p in pantos) else (v + 1.6 if v < 10 else v - 1.6) for v in (3.2, 16.8)]
    B.roof_gear(M, cab, vents=tuple(vents))
    for k, px in enumerate(pantos):
        B.panto(M, px, raised=(k == 0))
B.roof = roof

def build_cab_car(lights):
    CUR["under"] = "Tc"
    M = B.build_cab_car(lights, False, False)
    for s in (-1, 1): emblem(M, s); skyline(M, s)
    return M

def build_mid(ctype, under_key, pantos=()):
    CUR["under"] = under_key
    return B.build_mid(ctype, pantos)

PAN0, PAN1 = 2.50, 17.50     # pantograph centres on the drawing

# ---------- 6-car set, front (Tachikawa end, car 6) to rear (Kawasaki end, car 1) ----------
# car 2 carries two pantographs, one at each end; the one at the Kawasaki end is a spare and is folded down (Japanese
# Wikipedia; the drawing shows both up). Car 4 has one, at the Tachikawa end (drawing).
FORMATION = [
    ("car06_kuha_e232_8000", lambda: build_cab_car("head"), False),
    ("car05_moha_e232_8200", lambda: build_mid("Mp", "Mp5"), False),
    ("car04_moha_e233_8200", lambda: build_mid("M", "M4", (PAN0,)), False),
    ("car03_moha_e232_8000", lambda: build_mid("Mp", "Mp"), False),
    ("car02_moha_e233_8000", lambda: build_mid("M", "M", (PAN0, PAN1)), False),
    ("car01_kuha_e233_8000", lambda: build_cab_car("tail"), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; only = sys.argv[2:]; man = []
    for name, fn, flip in FORMATION:
        man.append(dict(file=name, flip=flip, gap=0.0))
        if only and not any(name.startswith(o) for o in only): continue
        n = write_glb(fn(), f"{OUT}/{name}.glb", name); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
