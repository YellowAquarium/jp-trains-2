"""JR East E231-800 (Chuo-Sobu Line / Tokyo Metro Tozai Line through service), simplified low poly, 10-car set
-> one .glb per car plus formation.json.   usage: python e231_800_lowpoly.py OUTDIR

Built with the shared low poly kit, like the other E231 sets, with these differences for the subway cars:
- narrow body: 2,800 mm wide with straight sides (the other E231 sets are 2,950 mm with a lower tumblehome);
- flat cab front in the 209-1000 style with an emergency gangway door on the co-driver's side (the viewer's left),
  a black upper panel with the door window and the wide windscreen, the Tozai blue band with the lamp housings
  set into it, a silver lower lip and a skirt with a dip in the middle;
- doors and windows measured off the user's side view of a model set: doors at 2.50, 7.50, 12.50 and 17.50 m on
  the middle cars; a crew door, then doorways at 2.92, 7.45, 12.50 and 17.50 m on the cab cars;
- livery: a thin blue line over a sky blue band under the windows, a sky blue band over the windows;
- no roof vents; one air conditioning unit in the middle of the roof; a pantograph on each MoHa E231-800.
In the models x = 0 is the front of the car; car 1 (KuHa E231-800, Nishi-Funabashi end) leads the set.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- narrow straight-sided body: patch the kit's cross-section before anything uses it ----------
HALF8 = [(1.35, 1.05), (1.39, 1.20), (1.40, 1.55), (1.40, 3.10), (1.36, 3.28), (1.24, 3.41), (0.95, 3.53), (0.52, 3.625), (0.0, 3.655)]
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
    "sky":   dict(c=(64, 170, 222), metal=0.0, rough=0.45),    # Tozai sky blue (photos, brightened from shade)
    "navy":  dict(c=(30, 70, 150), metal=0.0, rough=0.45),     # blue line
    "cabgl": dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.70),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
})

WIN = (1.86, 2.85)
BANDS = [(1.38, 1.62, "sky"), (1.62, 1.70, "navy")]
TOP = [(3.02, 3.18, "sky")]
CREW_BANDS = [(1.38, 1.86, "sky")]

def cantrail(M, s, a, b):
    y = s * (FLAT + 0.005)
    for z0, z1, m in TOP: M.quad(m, A(a, y, z0), A(b, y, z0), A(b, y, z1), A(a, y, z1))

def side_panel(M, s, a, b, wins, mat="stain", bands=BANDS):
    panel(M, s, a, b, wins, WIN, mat=mat, bands=bands); cantrail(M, s, a, b)

def side_display(M, s):
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(9.72, 10.28, 2.995, 3.175)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.77, 10.23, 3.04, 3.13)])

# ---------- cab front ----------
KINKS = (1.06, 1.62)
def xf(z):
    if z < 1.06: return (1.06 - z) * 0.50
    if z < 1.62: return 0.0
    return (z - 1.62) * 0.085

# face outline (R0), a ring 0.12 m behind it (R1) and the body section at XN (R2), same point count each
R0H = [(1.31, 0.88), (1.33, 1.05), (1.36, 1.20), (1.37, 1.55), (1.37, 3.10), (1.33, 3.26), (1.235, 3.395), (0.95, 3.48), (0.52, 3.52), (0.0, 3.53)]
R1H = [(1.33, 0.88), (1.345, 1.05), (1.38, 1.20), (1.39, 1.55), (1.39, 3.10), (1.35, 3.27), (1.24, 3.405), (0.95, 3.51), (0.52, 3.58), (0.0, 3.605)]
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
BAND = ((1.22, 1.50, "sky"), (1.50, 1.57, "navy"))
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
    P0 = [A(xf(z), y, z) for y, z in R0]
    P1 = [A(0.12 + xf(z), y, z) for y, z in R1]
    P2 = [A(XN, y, z) for y, z in R2]
    for i in range(len(P1)):
        j = (i + 1) % len(P1)
        M.quad("stain", P0[i], P0[j], P1[j], P1[i])
        M.quad("roof" if min(P1[i][2], P1[j][2]) >= 3.39 else "stain", P1[i], P1[j], P2[j], P2[i])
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
    # Tozai band: thin blue line over sky blue, from pillar to pillar, cut round the lamp housings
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
    SK = [(-1.10, 0.12), (1.10, 0.12), (1.30, 0.30), (1.30, 0.64), (0.78, 0.64), (0.62, 0.50), (-0.62, 0.50), (-0.78, 0.64),
          (-1.30, 0.64), (-1.30, 0.30)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.04, 0.92), (0.16, 1.0), (0.58, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.04, u * 0.92, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.25, 0.60, -1.25, 1.25, 0.62, 0.88)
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
CAB_WINS = {(1.48, 2.22): [], (3.62, 6.75): [(4.42, 5.96, None)], (8.15, 11.80): [(8.96, 11.00, 0.5)],
            (13.20, 16.80): [(13.99, 16.04, 0.5)], (18.20, END1): [(19.03, 19.71, None)]}
MID_DOORS = [2.50, 7.50, 12.50, 17.50]
MID_WINS = {(END0, 1.80): [(0.33, 1.01, None)], (3.20, 6.80): [(3.97, 6.02, 0.5)], (8.20, 11.80): [(8.98, 11.02, 0.5)],
            (13.20, 16.80): [(13.98, 16.03, 0.5)], (18.20, END1): [(18.99, 19.67, None)]}

def build_car(kind, ctype, with_panto=False, lights="head"):
    M = Mesh(); cab = kind == "cab"
    doors, wins = (CAB_DOORS, CAB_WINS) if cab else (MID_DOORS, MID_WINS)
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            side_panel(M, s, XN, CREW - 0.36, [])
            door(M, s, CREW, half=0.30, jamb=0.06, single=True, top_bands=TOP, opens=False, leaf_bands=CREW_BANDS)   # crew door
            M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.38, 0.78, 0.82)      # cab door step
        for d in doors: door(M, s, d, top_bands=TOP)
        for (a, b), w in sorted(wins.items()):
            side_panel(M, s, a, b, w)
        side_display(M, s)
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
    roof_gear(M, cab, ac=(8.2, 11.8), vents=())
    if with_panto: panto(M, 16.6)
    return M

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_e231_800": ("cab", "Tc", False, "head"),
    "moha_e231_800": ("mid", "M", True, None),
    "moha_e230_800": ("mid", "Mp", False, None),
    "saha_e231_800": ("mid", "T", False, None),
    "kuha_e230_800": ("cab", "Tc", False, "tail"),
}
# car 1 (Nishi-Funabashi / Tsudanuma end) to car 10 (Nakano / Mitaka end); car 10 is turned round
FORMATION = ["kuha_e231_800", "moha_e231_800", "moha_e230_800", "saha_e231_800", "moha_e231_800", "moha_e230_800",
             "saha_e231_800", "moha_e231_800", "moha_e230_800", "kuha_e230_800"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pt, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
