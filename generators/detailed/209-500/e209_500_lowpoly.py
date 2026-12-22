"""JR East 209-500 (Keiyo Line, 10 cars), simplified low poly.
Built from the E231-0 generator (same 2.95 m wide body, doors and face shell, as the 209-500 was the wide body
forerunner of the E231), with the 209-500 changes: one deep band on the front and below the windows and a deep band
above them, a plain stainless crew door, a fixed single pane window in the middle of each car side, no side destination
display, the 209-500 lower front (white shelf, corner lamp boxes, a white skirt with a deep middle cut-out) and the
Keiyo red livery. Car order and pantograph cars follow the user's model set photo (pantographs on cars 3 and 8).
usage: python e209_500_lowpoly.py OUTDIR"""
import sys, json
import numpy as np
import e231_0_lowpoly as C
B = C.B
from lowpoly_kit import MAT, write_glb, rrect, rect, clipz, loop, A

MAT["green"] = dict(c=(204, 28, 44), metal=0.0, rough=0.5)     # Keiyo red (photo at the platform)
RED = (1.46, 1.82)                       # front and lower side band, read off the front drawing and the platform photo
B.BANDS[:] = [(RED[0], RED[1], "green")]
B.TOP[:] = [(2.97, 3.20, "green")]       # band above the windows, from the cant rail to the roof edge (platform photo)
def cantrail(M, s, a, b):
    y = s * (B.FLAT + 0.005)
    M.quad("green", A(a, y, 2.97), A(b, y, 2.97), A(b, y, 3.20), A(a, y, 3.20))
B.cantrail = cantrail
C.CREW_BANDS = []                        # crew door is bare stainless on the 209-500 (platform photo)
def side_extras(M, s, XN):               # no side destination display; only the gutter along the roof edge
    M.box("stain", XN + 0.05, B.END1 - 0.05, s * 1.43, s * 1.47, 3.27, 3.30, faces="top")
B.side_extras = side_extras
# 209-500 side windows: two pane drop windows between the outer doors, a fixed single pane in the middle
B.CAB_WINS[(8.17, 11.83)] = [(8.95, 10.99, None)]
B.MID_WINS[(8.17, 11.83)] = [(8.95, 10.99, None)]

# Smoother roof and cab top corners: the roof profile and the three rings of the cab corner each get a Catmull-Rom
# curve through their original points from the cant rail (3.10 m) up, with every segment split in three, so the
# roof and the face's top corners read as curves rather than five flat facets. The curve passes through the
# original points, so roof gear, gutters and the face layout keep their places.
import lowpoly_kit as K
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
HALF = _smooth_arc(K.HALF)
K.HALF = HALF; K.PROF = K.loop(HALF); B.HALF = HALF; B.PROF = K.PROF
K.roof_strip.__defaults__ = tuple(K.PROF if isinstance(d, list) and d is not None and len(d) > 4 and isinstance(d[0], tuple) else d
                                  for d in K.roof_strip.__defaults__)
K.end_wall.__defaults__ = (K.PROF, K.end_wall.__defaults__[1])
B.R0H = _smooth_arc(B.R0H); B.R1H = _smooth_arc(B.R1H); B.R2H = [(1.37, 0.93)] + HALF[1:]
assert len(B.R0H) == len(B.R1H) == len(B.R2H)

STRIPE = ((RED[0], RED[1], "green"),)
C.STRIPE = STRIPE
SPLIT_Z = sorted(set(C.KINKS) | {RED[0], RED[1]})
_split = lambda half, zs=SPLIT_Z: C._split(half, zs)
_clip, _corner_mat, GL, LB = C._clip, C._corner_mat, C.GL, C.LB

def build_cab(M, lights):
    xf, XN = B.xf, B.XN
    R0, R1, R2 = loop(_split(B.R0H)), loop(_split(B.R1H)), loop(_split(B.R2H))
    assert len(R0) == len(R1) == len(R2)
    P0 = [A(xf(z), y, z) for y, z in R0]
    P1 = [A(0.12 + xf(z), y, z) for y, z in R1]
    P2 = [A(XN, y, z) for y, z in R2]
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        M.quad(_corner_mat(P0[i][2], P0[j][2]), P0[i], P0[j], P1[j], P1[i])
        M.quad("roof" if min(P1[i][2], P1[j][2]) >= 3.39 else _corner_mat(P1[i][2], P1[j][2]), P1[i], P1[j], P2[j], P2[i])
    # the stripe on the corner, raised to meet the face stripe (4 mm proud of the face) and the side stripe (5 mm proud
    # of the side), so there is no step between them for the white underneath to show through
    sg = lambda p: 1.0 if p[1] > 0 else -1.0
    Q0 = [A(p[0] - 0.004, p[1], p[2]) for p in P0]
    Q1 = [A(p[0] - 0.003, p[1] + sg(p) * 0.003, p[2]) for p in P1]
    Q2 = [A(p[0], p[1] + sg(p) * 0.005, p[2]) for p in P2]
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        m = _corner_mat(P0[i][2], P0[j][2], None)
        if m:
            M.quad(m, Q0[i], Q0[j], Q1[j], Q1[i]); M.quad(m, Q1[i], Q1[j], Q2[j], Q2[i])
    M.holes("white", [(-1.37, 0.93), (1.37, 0.93), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v)
    notch = [(0.36, 0.93), (0.36, 1.00), (0.32, 1.03), (-0.32, 1.03), (-0.36, 1.00), (-0.36, 0.93)]
    outline = R0 + notch
    for z0, z1, hs in ((0.93, 1.06, []), (1.06, 1.82, [LB]), (1.82, 3.46, [GL])):
        poly = _clip(outline, zmin=z0 if z0 > 0.93 else None, zmax=z1 if z1 < 3.46 else None)
        M.holes("white", poly, hs, face)
    for (y0, z0), (y1, z1) in zip(notch, notch[1:]):
        M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    # glazed area: tinted glass set in, with the panel under the windscreen, the desk and the displays behind it
    D = 0.04
    M.ring_wall("white", [face(u, v) for u, v in GL], [A(xf(v) + D, u, v) for u, v in GL])
    M.holes("cabgl", GL, [], lambda u, v: A(xf(v) + D, u, v))
    M.holes("black", clipz(GL, zmax=2.14), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    M.holes("desk", clipz(GL, zmin=3.00), [], lambda u, v: A(xf(v) + D + 0.05, u, v))
    g = lambda u, v, e=0.035: A(xf(v) + D + e, u, v)
    # +y is the driver's left, so the viewer's right is -y
    M.fan("led_o", [g(u, v) for u, v in rect(-0.42, 0.34, 3.08, 3.24)])     # destination
    M.fan("led_o", [g(u, v) for u, v in rect(0.72, 1.12, 3.08, 3.20)])      # train number
    M.fan("black", [g(u, v, 0.03) for u, v in rect(-1.22, -0.74, 3.06, 3.26)])
    for wy in (-0.70, 0.05):    # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.20, -0.012), g(wy + 0.62, 2.13, -0.012), 0.03, 0.02)
    M.box("dark", 0.0, 0.03, -1.10, 1.10, 1.95, 1.97)     # trim strip under the windscreen
    # teal band with the yellow-green line, cut to the face outline; the corner pieces carry it on round to the side
    for za, zb, m in STRIPE:
        M.holes(m, _clip(R0, za, zb), [], lambda u, v: A(xf(v) - 0.004, u, v))
    # lamp band: set in a little, lamp boxes framed and set in further
    M.ring_wall("black", [face(u, v) for u, v in LB], [A(xf(v) + 0.03, u, v) for u, v in LB])
    BOX = {s: [(s * y, z) for y, z in rect(0.56, 1.22, 1.20, 1.38)] for s in (-1, 1)}
    M.holes("black", LB, [BOX[-1], BOX[1]], lambda u, v: A(xf(v) + 0.03, u, v))
    lit = lights == "head"
    for s in (-1, 1):
        box = BOX[s]
        M.fan("black", [A(xf(v) + 0.075, u, v) for u, v in box])
        M.ring_wall("dark", [A(xf(v) + 0.025, u, v) for u, v in box], [A(xf(v) + 0.07, u, v) for u, v in box])
        ha, hb = sorted((s * 0.61, s * 0.86)); ta, tb = sorted((s * 0.90, s * 1.16))   # 209-500 lamp boxes (front drawing)
        M.fan("head" if lit else "headoff", [A(xf(v) + 0.06, u, v) for u, v in rrect(ha, hb, 1.23, 1.35, 0.02, 1)])
        M.fan("tailoff" if lit else "tail", [A(xf(v) + 0.06, u, v) for u, v in rect(ta, tb, 1.23, 1.35)])
    M.box("dark", -0.012, 0.0, -0.95, 0.95, 1.07, 1.09)    # grille line on the lower panel

    # 209-500 lower front (platform photo and the front drawings): a white shelf either side of the coupler just under
    # the face, a lamp box at each lower corner (white, with a grey lens on the outer end) and a small white plate
    # hanging under it, the coupler set back, and a white skirt whose top steps down to a deep cut-out in the middle
    for sg in (-1, 1):
        a, b = sorted((sg * 0.42, sg * 1.00))
        M.box("white", 0.03, 0.22, a, b, 0.86, 0.93)
        a, b = sorted((sg * 1.02, sg * 1.24))
        M.box("white", 0.02, 0.20, a, b, 0.86, 0.94)
        a, b = sorted((sg * 1.24, sg * 1.30))
        M.box("dark", 0.03, 0.19, a, b, 0.875, 0.925)
        a, b = sorted((sg * 1.03, sg * 1.10))
        M.box("white", 0.05, 0.10, a, b, 0.74, 0.86)
    M.box("black", 0.30, 0.32, -0.36, 0.36, 0.62, 0.93)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.74, 0.86, faces="top")
    M.box("equip2", -0.02, 0.10, -0.24, 0.24, 0.70, 0.90)
    for sg in (-1, 1): M.box("dark", 0.08, 0.30, sg * 0.20, sg * 0.34, 0.78, 0.86)
    SK = [(-1.12, 0.12), (1.12, 0.12), (1.31, 0.30), (1.31, 0.62), (0.98, 0.62), (0.66, 0.40), (-0.66, 0.40),
          (-0.98, 0.62), (-1.31, 0.62), (-1.31, 0.30)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.10, 0.92), (0.24, 1.0), (0.58, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.10, u * 0.92, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.32, 0.60, -1.25, 1.25, 0.62, 0.93)
    for yb in (-0.9, 0.9): M.box("dark", 0.55, 0.85, yb - 0.06, yb + 0.06, 0.55, 0.93)

B.build_cab = build_cab

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_209_500": ("cab", "Tc", False, "head"),
    "kuha_208_500": ("cab", "Tc", False, "tail"),
    "moha_209_500": ("mid", "M", True, None),
    "moha_208_500": ("mid", "Mp", False, None),
    "saha_209_500": ("mid", "T", False, None),
}
FORMATION = ["kuha_209_500", "saha_209_500", "moha_209_500", "moha_208_500", "saha_209_500", "saha_209_500",
             "saha_209_500", "moha_209_500", "moha_208_500", "kuha_208_500"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pt, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(B.build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
