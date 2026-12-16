"""JR East E231-0 (Joban Line suburban), simplified low poly, 15-car set (10-car base + 5-car add-on).
Built from the E231-500 generator: same wide body and doors, with the suburban cab front and the Joban livery
(teal with a yellow-green line below the windows, teal above them), no Green cars. usage: python e231_0_lowpoly.py OUTDIR"""
import sys, json
import e231_500_lowpoly as B
from lowpoly_kit import MAT, write_glb

MAT["green"] = dict(c=(18, 150, 140), metal=0.0, rough=0.5)    # Joban teal (photo at Ueno, side drawing)
MAT["ygreen"] = dict(c=(80, 190, 50), metal=0.0, rough=0.5)    # thin yellow-green line under the teal
B.BANDS[:] = [(1.45, 1.52, "ygreen"), (1.52, 1.75, "green")]
B.TOP[:] = [(2.98, 3.16, "green")]
_cant = B.cantrail
def cantrail(M, s, a, b):
    y = s * (B.FLAT + 0.005)
    M.quad("green", B.A(a, y, 2.98), B.A(b, y, 2.98), B.A(b, y, 3.16), B.A(a, y, 3.16))
B.cantrail = cantrail
# the cab end of the side: the band runs from the front round onto the side and across the crew door (photo)
_panel, _door = B.panel, B.door
def panel(M, s, a, b, windows, win_z, mat="stain", bands=()):
    if mat == "white" and not bands: bands = B.BANDS
    return _panel(M, s, a, b, windows, win_z, mat=mat, bands=bands)
def door(M, s, d, **kw):
    if kw.get("single") and not kw.get("leaf_bands"): kw["leaf_bands"] = [(1.45, 1.52, "ygreen"), (1.52, 1.86, "green")]   # crew door teal below its window (drawing)
    return _door(M, s, d, **kw)
B.panel, B.door = panel, door

# ---------- suburban (E231-0 / -1000) cab front ----------
# Heights read off the user's photo of a Joban set at Ueno, scaled to the 0.93 to 3.46 m face; widths from the
# Bandai box art (head-on). Same face shell as the E231-500 (xf profile, R0H/R1H/R2H), new layout on it:
# a big black glazed area with rounded corners, a white gap, the teal band with the yellow-green line under it,
# a white strip, a full-width black lamp band with the tail (outer) and head (inner) lamps at each end,
# then a white lower panel with a dark grille line, the coupler and the skirt.
from lowpoly_kit import rrect, rect, clipz, loop, A

def _rounded(y0, y1, z0, z1, rb, rt, n=5):
    import math
    pts = []
    for cy, cz, r, a0 in ((y0 + rb, z0 + rb, rb, 180), (y1 - rb, z0 + rb, rb, 270), (y1 - rt, z1 - rt, rt, 0), (y0 + rt, z1 - rt, rt, 90)):
        for k in range(n + 1):
            t = math.radians(a0 + 90 * k / n)
            pts.append((cy + r * math.cos(t), cz + r * math.sin(t)))
    return pts

GL = _rounded(-1.33, 1.33, 1.83, 3.37, 0.20, 0.28)          # black glazed area
LB = _rounded(-1.34, 1.34, 1.16, 1.41, 0.08, 0.08, 3)        # black lamp band

def build_cab(M, lights):
    xf, XN = B.xf, B.XN
    R0, R1, R2 = loop(B.R0H), loop(B.R1H), loop(B.R2H)
    P0 = [A(xf(z), y, z) for y, z in R0]
    P1 = [A(0.12 + xf(z), y, z) for y, z in R1]
    P2 = [A(XN, y, z) for y, z in R2]
    M.ring_wall("white", P0, P1)
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        M.quad("roof" if min(P1[i][2], P1[j][2]) >= 3.39 else "white", P1[i], P1[j], P2[j], P2[i])
    M.holes("white", [(-1.37, 0.93), (1.37, 0.93), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v)
    notch = [(0.36, 0.93), (0.36, 1.00), (0.32, 1.03), (-0.32, 1.03), (-0.36, 1.00), (-0.36, 0.93)]
    outline = R0 + notch
    for z0, z1, hs in ((0.93, 1.06, []), (1.06, 1.82, [LB]), (1.82, 3.46, [GL])):
        poly = clipz(outline, zmin=z0 if z0 > 0.93 else None, zmax=z1 if z1 < 3.46 else None)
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
    # teal band with the yellow-green line, wrapping onto the sides of the face
    M.holes("green", [(-1.40, 1.52), (1.40, 1.52), (1.40, 1.75), (-1.40, 1.75)], [], lambda u, v: A(xf(v) - 0.004, u, v))
    M.holes("ygreen", [(-1.40, 1.45), (1.40, 1.45), (1.40, 1.52), (-1.40, 1.52)], [], lambda u, v: A(xf(v) - 0.004, u, v))
    # lamp band: set in a little, lamp boxes framed and set in further
    M.ring_wall("black", [face(u, v) for u, v in LB], [A(xf(v) + 0.03, u, v) for u, v in LB])
    BOX = {s: [(s * y, z) for y, z in rect(0.70, 1.28, 1.20, 1.38)] for s in (-1, 1)}
    M.holes("black", LB, [BOX[-1], BOX[1]], lambda u, v: A(xf(v) + 0.03, u, v))
    lit = lights == "head"
    for s in (-1, 1):
        box = BOX[s]
        M.fan("black", [A(xf(v) + 0.075, u, v) for u, v in box])
        M.ring_wall("dark", [A(xf(v) + 0.025, u, v) for u, v in box], [A(xf(v) + 0.07, u, v) for u, v in box])
        ha, hb = sorted((s * 0.74, s * 0.98)); ta, tb = sorted((s * 1.02, s * 1.24))
        M.fan("head" if lit else "headoff", [A(xf(v) + 0.06, u, v) for u, v in rrect(ha, hb, 1.23, 1.35, 0.02, 1)])
        M.fan("tailoff" if lit else "tail", [A(xf(v) + 0.06, u, v) for u, v in rect(ta, tb, 1.23, 1.35)])
    M.box("dark", -0.012, 0.0, -0.95, 0.95, 1.07, 1.09)    # grille line on the lower panel
    # coupler and its cover, skirt as on the E231-500
    M.box("black", 0.30, 0.32, -0.36, 0.36, 0.70, 1.05)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.80, 0.94, faces="top")
    M.box("equip2", -0.06, 0.05, -0.22, 0.22, 0.76, 0.98)
    for sg in (-1, 1): M.box("dark", 0.05, 0.30, sg * 0.20, sg * 0.34, 0.88, 0.96)
    SK = [(-1.15, 0.12), (1.15, 0.12), (1.32, 0.34), (1.32, 0.48), (0.90, 0.48), (0.87, 0.51), (0.87, 0.62),
          (0.55, 0.62), (0.55, 0.43), (-0.55, 0.43), (-0.55, 0.62), (-0.87, 0.62), (-0.87, 0.51), (-0.90, 0.48), (-1.32, 0.48), (-1.32, 0.34)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.02, 0.90), (0.16, 1.0), (0.58, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.02, u * 0.90, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.25, 0.60, -1.25, 1.25, 0.62, 1.05)
    for yb in (-0.9, 0.9): M.box("dark", 0.55, 0.85, yb - 0.06, yb + 0.06, 0.60, 1.05)

B.build_cab = build_cab

CARS = {   # file: (kind, ctype, pantograph, lights)
    "kuha_e231_0": ("cab", "Tc", False, "head"),
    "kuha_e230_0_tail": ("cab", "Tc", False, "tail"),
    "moha_e231_0": ("mid", "M", True, None),
    "moha_e230_0": ("mid", "Mp", False, None),
    "saha_e231_0": ("mid", "T", False, None),
}
# front to rear: 10-car base set, then the 5-car add-on set (car types assumed, see README)
BASE = ["kuha_e231_0", "saha_e231_0", "moha_e231_0", "moha_e230_0", "saha_e231_0", "saha_e231_0",
        "moha_e231_0", "moha_e230_0", "saha_e231_0", "kuha_e230_0_tail"]
ADD = ["kuha_e231_0", "moha_e231_0", "moha_e230_0", "saha_e231_0", "kuha_e230_0_tail"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    for fn, (kind, ctype, pt, lights) in CARS.items():
        print(fn, write_glb(B.build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
    man = [dict(file=f, flip=(i == 9), gap=0.0) for i, f in enumerate(BASE)]
    man += [dict(file=f, flip=(i == 4), gap=(0.4 if i == 0 else 0.0)) for i, f in enumerate(ADD)]
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
