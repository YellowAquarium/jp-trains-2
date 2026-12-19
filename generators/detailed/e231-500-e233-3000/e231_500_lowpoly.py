"""JR East E231-500 (Yamanote Line), simplified low poly, 11-car set -> one .glb per car type plus formation.json.
usage: python e231_500_lowpoly.py OUTDIR
Car types: kuha_e231_500 (cab, head), kuha_e230_500_tail (cab, tail), moha_e231_500 (motor with pantograph),
moha_e230_500 (motor), saha_e231_500 (trailer)."""
import sys, json
import numpy as np
from lowpoly_kit import (rrect, WIN_R, MAT, Mesh, A, rect, clipz, loop, HALF, PROF, FLAT, FLOOR, LIN, END0, END1, CEIL_LOOP, XSECT,
                         side_strip, roof_strip, panel, door, end_wall, lining, shell_interior, bench, screen, under,
                         roof_gear, panto, write_glb)

MAT["green"] = dict(c=(108, 178, 50), metal=0.0, rough=0.5)
MAT["lamp_o"] = dict(c=(170, 110, 40), metal=0.0, rough=0.4)
MAT["lamp_r"] = dict(c=(150, 40, 36), metal=0.0, rough=0.4)

WIN = (1.86, 2.85)
BANDS = [(1.40, 1.72, "green")]
TOP = [(3.00, 3.14, "green")]

def cantrail(M, s, a, b):
    y = s * (FLAT + 0.005)
    M.quad("green", A(a, y, 3.00), A(b, y, 3.00), A(b, y, 3.14), A(a, y, 3.14))

def side_extras(M, s, XN):
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(9.72, 10.28, 2.985, 3.155)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.77, 10.23, 3.03, 3.11)])
    M.fan("lamp_o", [A(u, y, v) for u, v in rect(9.19, 9.29, 3.03, 3.11)])
    M.fan("lamp_r", [A(u, y, v) for u, v in rect(10.66, 10.76, 3.03, 3.11)])
    M.box("stain", XN + 0.05, END1 - 0.05, s * 1.43, s * 1.47, 3.27, 3.30, faces="top")

# ---------- cab front ----------
def xf(z):
    if z < 1.06: return (1.06 - z) * 0.50
    if z < 1.82: return 0.0
    return (z - 1.82) * 0.085

R0H = [(1.34, 0.93), (1.38, 1.30), (1.40, 1.55), (1.40, 3.10), (1.34, 3.26), (1.20, 3.36), (0.95, 3.42), (0.52, 3.45), (0.0, 3.46)]
R1H = [(1.36, 0.93), (1.41, 1.30), (1.455, 1.55), (1.455, 3.12), (1.40, 3.29), (1.27, 3.40), (0.98, 3.49), (0.54, 3.55), (0.0, 3.57)]
R2H = [(1.37, 0.93)] + HALF[1:]
XN = 0.40

# The face bends where xf() changes slope (1.06 and 1.82 m). The corner behind the face has to bend at the same heights,
# or its front edge cuts straight across the bend and leaves a slit (up to about 4 cm) between face and corner, with the
# dark cab inside showing through. So the outline and both rings behind it get extra points at those heights.
KINKS = (1.06, 1.82)

def split_at(half, zs=KINKS):
    out = [half[0]]
    for (y0, z0), (y1, z1) in zip(half, half[1:]):
        for z in (zs if z1 > z0 else reversed(zs)):
            if min(z0, z1) + 1e-6 < z < max(z0, z1) - 1e-6:
                f = (z - z0) / (z1 - z0); out.append((y0 + (y1 - y0) * f, z))
        out.append((y1, z1))
    return out

def clip_poly(poly, zmin=None, zmax=None):
    """clipz without repeated points (the outline already has points at the clip heights)"""
    out = []
    for p in clipz(poly, zmin, zmax):
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
    return out

def build_cab(M, lights):
    R0, R1, R2 = loop(split_at(R0H)), loop(split_at(R1H)), loop(split_at(R2H))
    assert len(R0) == len(R1) == len(R2)
    P0 = [A(xf(z), y, z) for y, z in R0]
    P1 = [A(0.12 + xf(z), y, z) for y, z in R1]
    P2 = [A(XN, y, z) for y, z in R2]
    M.ring_wall("white", P0, P1)
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        M.quad("roof" if min(P1[i][2], P1[j][2]) >= 3.39 else "white", P1[i], P1[j], P2[j], P2[i])
    M.holes("white", [(-1.37, 0.93), (1.37, 0.93), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v)
    # coupler notch under the face, as on the real car
    notch = [(0.36, 0.93), (0.36, 1.00), (0.32, 1.03), (-0.32, 1.03), (-0.36, 1.00), (-0.36, 0.93)]
    face_outline = R0 + notch
    black = [(-1.37, 1.84), (1.37, 1.84), (1.37, 3.12), (1.30, 3.22), (1.12, 3.29), (0.60, 3.34), (0.0, 3.355),
             (-0.60, 3.34), (-1.12, 3.29), (-1.30, 3.22), (-1.37, 3.12)]
    # angular headlight housings: square outer corners, the inner top corner cut at an angle
    hl = [[(s * y, z) for y, z in [(0.56, 1.13), (1.24, 1.13), (1.27, 1.16), (1.27, 1.35), (1.24, 1.38), (0.72, 1.38)]] for s in (-1, 1)]
    for z0, z1 in ((0.93, 1.06), (1.06, 1.82), (1.82, 3.46)):
        poly = clip_poly(face_outline, zmin=z0 if z0 > 0.93 else None, zmax=z1 if z1 < 3.46 else None)
        hs = [h for h in [black] + hl if min(v for _, v in h) >= z0 and max(v for _, v in h) <= z1]
        M.holes("white", poly, hs, face)
    for (y0, z0), (y1, z1) in zip(notch, notch[1:]):
        M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    D = 0.05
    # black glazed area: one recessed sheet of tinted glass, with the desk and lower panel seen behind it
    M.ring_wall("white", [face(u, v) for u, v in black], [A(xf(v) + D, u, v) for u, v in black])
    M.holes("cabgl", black, [], lambda u, v: A(xf(v) + D, u, v))
    M.holes("black", clipz(black, zmax=2.10), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    M.holes("desk", clipz(black, zmin=2.95), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    g = lambda u, v, e=0.04: A(xf(v) + D + e, u, v)
    M.fan("led_o", [g(u, v) for u, v in rect(-0.42, 0.42, 3.10, 3.20)])
    M.fan("led_o", [g(u, v) for u, v in rect(0.82, 1.13, 3.08, 3.17)])
    for wy in (0.10, -0.62):   # windscreen wipers, parked at an angle
        M.bar("dark", g(wy, 2.18, -0.012), g(wy + 0.62, 2.24, -0.012), 0.03, 0.02)
    M.holes("green", [(-1.37, 1.48), (-1.32, 1.43), (1.32, 1.43), (1.37, 1.48), (1.37, 1.83), (-1.37, 1.83)], [],
            lambda u, v: A(xf(v) - 0.004, u, v))
    lit = lights == "head"
    for k, s in enumerate((-1, 1)):
        h = hl[k]
        M.ring_wall("black", [face(u, v) for u, v in h], [A(xf(v) + 0.07, u, v) for u, v in h]); M.fan("black", [A(xf(v) + 0.07, u, v) for u, v in h])
        ha, hb = sorted((s * 0.93, s * 1.19)); ta, tb = sorted((s * 0.64, s * 0.89))
        M.fan("head" if lit else "headoff", [A(xf(v) + 0.06, u, v) for u, v in rrect(ha, hb, 1.19, 1.31, 0.03, 1)])
        tail = [(ta + (0.04 if s < 0 else 0), 1.19), (tb, 1.19), (tb, 1.31), (ta + (0 if s < 0 else 0.04), 1.31)]
        M.fan("tailoff" if lit else "tail", [A(xf(v) + 0.06, u, v) for u, v in tail])
    M.box("white", 0.00, 0.07, -1.28, 1.28, 1.045, 1.07)
    # coupler and its cover
    M.box("black", 0.30, 0.32, -0.36, 0.36, 0.70, 1.05)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.80, 0.94, faces="top")
    M.box("equip2", -0.06, 0.05, -0.22, 0.22, 0.76, 0.98)
    for sg in (-1, 1): M.box("dark", 0.05, 0.30, sg * 0.20, sg * 0.34, 0.88, 0.96)   # air hoses
    # skirt (snow plough) with its two notches either side of the coupler
    SK = [(-1.15, 0.12), (1.15, 0.12), (1.32, 0.34), (1.32, 0.48), (0.90, 0.48), (0.87, 0.51), (0.87, 0.62),
          (0.55, 0.62), (0.55, 0.43), (-0.55, 0.43), (-0.55, 0.62), (-0.87, 0.62), (-0.87, 0.51), (-0.90, 0.48), (-1.32, 0.48), (-1.32, 0.34)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.02, 0.90), (0.16, 1.0), (0.58, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.02, u * 0.90, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.25, 0.60, -1.25, 1.25, 0.62, 1.05)
    for yb in (-0.9, 0.9): M.box("dark", 0.55, 0.85, yb - 0.06, yb + 0.06, 0.60, 1.05)

def cab_interior(M, XP=1.45):
    M.quad("floor", A(0.10, -1.34, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(0.10, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.30, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.30, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.24, FLOOR), (0.85, FLOOR), (0.85, 1.95), (0.62, 2.10), (0.24, 2.04)], -1.25, 1.25)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)

# ---------- whole car ----------
CAB_DOORS = [3.10, 7.47, 12.53, 17.57]
CAB_WINS = {(1.42, 2.40): [], (3.80, 6.77): [(4.57, 5.99, None)], (8.17, 11.83): [(8.95, 10.99, 0.38)],
            (13.23, 16.87): [(14.0, 16.05, 0.38)], (18.27, END1): [(19.07, 19.72, None)]}
MID_DOORS = [2.43, 7.47, 12.53, 17.57]
MID_WINS = {(END0, 1.73): [(0.30, 0.93, None)], (3.13, 6.77): [(3.89, 5.99, 0.38)], (8.17, 11.83): [(8.95, 10.99, 0.38)],
            (13.23, 16.87): [(14.0, 16.11, 0.38)], (18.27, END1): [(19.07, 19.70, None)]}

def build_car(kind, ctype, with_panto=False, lights="head"):
    M = Mesh(); cab = kind == "cab"
    doors, wins = (CAB_DOORS, CAB_WINS) if cab else (MID_DOORS, MID_WINS)
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            panel(M, s, XN, 0.66, [], WIN, mat="white"); cantrail(M, s, XN, 0.66)
            door(M, s, 1.04, half=0.32, jamb=0.06, single=True, top_bands=TOP, opens=False)   # crew door
            M.box("dark", 0.74, 1.34, s * 1.22, s * 1.40, 0.78, 0.82)      # cab door step
        for d in doors: door(M, s, d, top_bands=TOP)
        for (a, b), w in sorted(wins.items()):
            panel(M, s, a, b, w, WIN, bands=BANDS); cantrail(M, s, a, b)
        side_extras(M, s, x_start)
    if cab:
        roof_strip(M, XN, 0.66, side_mat="white"); roof_strip(M, 0.66, END1)
    else:
        roof_strip(M, END0, END1)
    M.quad("dark", A(x_start, -1.30, 1.05), A(END1, -1.30, 1.05), A(END1, 1.30, 1.05), A(x_start, 1.30, 1.05))
    end_wall(M, END1, 1)
    if not cab: end_wall(M, END0, -1)
    # interior
    xi0 = 1.47 if cab else END0 + 0.02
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
    roof_gear(M, cab)
    if with_panto: panto(M, 3.4)
    if cab:   # the cab end narrows slightly towards the front
        M.mapped(lambda p: A(p[0], p[1] * (0.95 + 0.05 * min(1.0, max(0.0, p[0]))), p[2]))
    return M

CARS = {
    "kuha_e231_500": ("cab", "Tc", False, "head"),
    "kuha_e230_500_tail": ("cab", "Tc", False, "tail"),
    "moha_e231_500": ("mid", "M", True, None),
    "moha_e230_500": ("mid", "Mp", False, None),
    "saha_e231_500": ("mid", "T", False, None),
}
# 11 cars, front to rear. flip = car is turned round (cab at the rear end).
FORMATION = ["kuha_e231_500", "saha_e231_500", "moha_e231_500", "moha_e230_500", "saha_e231_500", "moha_e231_500",
             "moha_e230_500", "saha_e231_500", "moha_e231_500", "moha_e230_500", "kuha_e230_500_tail"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    counts = {}
    for fn, (kind, ctype, pt, lights) in CARS.items():
        counts[fn] = write_glb(build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn)
        print(fn, counts[fn], "tris")
    man = [dict(file=f, flip=(i == len(FORMATION) - 1), gap=0.0) for i, f in enumerate(FORMATION)]
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
