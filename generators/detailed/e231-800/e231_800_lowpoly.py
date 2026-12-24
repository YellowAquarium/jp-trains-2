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
- no roof vents; one arched air conditioning unit per car, off the middle of the roof as on the real cars; a pantograph
  on each MoHa E231-800; two post aerials behind the cab and the flat induction radio plate further back.
In the models x = 0 is the front of the car; car 1 (KuHa E231-800, Nishi-Funabashi end) leads the set.
"""
import sys, json, os
import numpy as np
import lowpoly_kit as K

# ---------- narrow straight-sided body: patch the kit's cross-section before anything uses it ----------
HALF8 = [(1.35, 1.05), (1.39, 1.22), (1.40, 1.55), (1.40, 3.10), (1.36, 3.28), (1.24, 3.41), (0.95, 3.53), (0.52, 3.625), (0.0, 3.655)]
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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texkit"))
from parts import ac_unit, post_aerials, gangway_frame, foot, roof_curve, MATS
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update(MATS)
MAT.update({
    "shell": dict(c=(196, 200, 205), metal=0.45, rough=0.40),  # cab front, bare metal like the sides
    "plate": dict(c=(178, 181, 186), metal=0.2, rough=0.6),
    "sky":   dict(c=(64, 170, 222), metal=0.0, rough=0.45),    # Tozai sky blue (photos, brightened from shade)
    "navy":  dict(c=(30, 70, 150), metal=0.0, rough=0.45),     # blue line
    "cabgl": dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.70),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
})

WIN = (1.86, 2.85)
BANDS = [(1.38, 1.62, "sky"), (1.62, 1.70, "navy")]
TOP = [(3.02, 3.18, "sky")]

def crew_door(M, s, x):
    """Crew door: the whole leaf is sky blue from the band's lower edge up, round its window (photos)."""
    door(M, s, x, half=0.30, jamb=0.06, single=True, leaf_win=(2.05, 2.83), opens=False); cantrail(M, s, x - 0.36, x + 0.36)
    y = s * (FLAT - K.DI + 0.003); w = rrect(x - 0.19, x + 0.19, 2.05, 2.83, K.DOOR_R)
    M.quad("sky", A(x - 0.30, y, 1.38), A(x + 0.30, y, 1.38), A(x + 0.30, y, 1.55), A(x - 0.30, y, 1.55))
    M.holes("sky", rect(x - 0.30, x + 0.30, 1.55, 2.95), [w], lambda u, v: A(u, y, v))
    M.ring_wall("black", [A(u, y, v) for u, v in w], [A(u, s * (FLAT - K.DI - 0.012), v) for u, v in w])      # window rubber

PLATES = {True: (5.03, 14.90), False: (5.0, 14.97)}      # speaker plates in the upper band: cab cars, middle cars
def cantrail(M, s, a, b, plates=()):
    """Upper band, broken at the speaker plates, which stay bare metal."""
    y = s * (FLAT + 0.005); e = [a] + [v for p in plates if a < p < b for v in (p - 0.12, p + 0.12)] + [b]
    for z0, z1, m in TOP:
        ks = [z0] + [k for _, k in HALF8 if z0 < k < z1] + [z1]; half = lambda z: s * (np.interp(z, [k for _, k in HALF8], [h for h, _ in HALF8]) + 0.005)      # follows the wall where it starts to curve
        for u, v in zip(e[::2], e[1::2]):
            for a_, b_ in zip(ks, ks[1:]): M.quad(m, A(u, half(a_), a_), A(v, half(a_), a_), A(v, half(b_), b_), A(u, half(b_), b_))

def side_panel(M, s, a, b, wins, mat="stain", bands=BANDS, plates=()):
    panel(M, s, a, b, wins, WIN, mat=mat, bands=bands); cantrail(M, s, a, b, plates)

def side_display(M, s):
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(9.72, 10.28, 2.995, 3.175)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(9.77, 10.23, 3.04, 3.13)])

# ---------- cab front ----------
KINKS = (1.10, 1.62)
def xf(z):
    if z < 1.10: return -0.018                      # lower lip, a step proud of the panel above it
    if z < 1.62: return 0.0
    return (z - 1.62) * 0.085

# The shell: a flat face inside an even rim that turns smoothly into the sides and the roof. OUT is the body section with extra
# points on its straight pieces, so the last ring meets the body without a gap; The rings run from the face back to the body (see build_cab).
# SM: the cab cap, fuller at the shoulders than the roof behind it, so it stands a little proud there (front photo).
CAP = [(1.40, 3.10), (1.398, 3.20), (1.380, 3.295), (1.335, 3.385), (1.255, 3.455), (1.13, 3.508), (0.95, 3.552), (0.72, 3.594), (0.40, 3.638), (0.0, 3.655)]
def _shoulder(n=13):
    """The body section above the straight side, and the cap, with the same number of points."""
    B = np.array([p for p in HALF8 if p[1] >= 3.10 - 1e-9]); C = np.array(CAP); arc = lambda P: np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    b, c = arc(B), arc(C); t = np.unique(np.round(np.r_[b / b[-1], np.linspace(0, 1, n)], 4)); t = t[np.r_[True, np.diff(t) > 0.02]]; t[-1] = 1
    from scipy.interpolate import PchipInterpolator as Q
    return np.c_[np.interp(t * b[-1], b, B[:, 0]), np.interp(t * b[-1], b, B[:, 1])], np.c_[Q(c, C[:, 0])(t * c[-1]), Q(c, C[:, 1])(t * c[-1])]
ON, SM = _shoulder()
BOT = 0.90                                             # lower edge of the body
LOW = [(1.35, BOT), (1.35, 1.05), (1.39, 1.22), (1.40, 1.55)]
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

def section(up, inset=0.0, top=1.2):
    """Half outline of the shell, drawn in by `inset` at the sides and `top` times as much over the roof."""
    out = [(y - inset, z) for y, z in LOW]; up = np.asarray(up)
    n = np.gradient(up, axis=0); n = np.c_[n[:, 1], -n[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; n[0] = (1, 0); n[-1] = (0, 1)
    k = inset * (1 + (top - 1) * n[:, 1:2] ** 2); return split_at(out + [tuple(p) for p in up - n * k])

# +y is the viewer's left when looking at the front (the side with the gangway door)
_b = [(1.22, 1.74), (1.276, 1.763), (1.30, 1.82)] + [p for p in section(SM, 0.10, 1.15) if p[1] > 1.9]       # the glass follows the shell at an even distance
BLACK = loop(_b)
DOORWIN = rrect(0.62, 1.21, 2.15, 2.96, 0.05)           # window in the gangway door
SCREEN = rrect(-1.24, 0.50, 2.13, 2.99, 0.06)           # windscreen in front of the driver
DEST = rect(-0.43, 0.39, 3.12, 3.36)                    # destination display
NUMBER = rect(0.66, 1.06, 3.14, 3.32)                   # train number display
BOX = {s: rrect(*sorted((s * 0.62, s * 1.23)), 1.25, 1.53, 0.04) for s in (-1, 1)}   # lamp housings
BAND = ((1.22, 1.50, "sky"), (1.50, 1.57, "navy"))
BAND_U = 1.31
DOOR_U = (0.56, 1.27)                                   # gangway door edges, seen as seams below the black panel
DOOR_Z0 = 1.13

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

SKIRT = [(-1.10, 0.085), (1.10, 0.085), (1.30, 0.275), (1.30, 0.62), (0.78, 0.62), (0.62, 0.48), (-0.62, 0.48), (-0.78, 0.62),
         (-1.30, 0.62), (-1.30, 0.275)]      # outline of the skirt
RIM = [(0.0, 0.060), (0.012, 0.036), (0.040, 0.015), (0.085, 0.003), (0.140, 0.0)]      # (distance behind the face, inset)
def build_cab(M, lights):
    R0 = loop(section(SM, RIM[0][1])); rings = [[A(d + xf(z), y, z) for y, z in loop(section(SM, i))] for d, i in RIM]
    rings.append([A(XN, y, z) for y, z in loop(section(SM))]); rings.append([A(XN, y, z) for y, z in loop(section(ON))])      # small step down to the roof
    for P, Q in zip(rings, rings[1:]):
        for i in range(len(P)): j = (i + 1) % len(P); M.quad("shell" if j else "black", P[i], P[j], Q[j], Q[i])      # the last one is the underside
    # closes the underside between the face lip and the body bottom
    M.holes("stain", [(-1.35, BOT), (1.35, BOT), (1.35, 1.05), (-1.35, 1.05)], [], lambda u, v: A(XN, u, v))
    face = lambda u, v: A(xf(v), u, v)
    notch = [(0.36, BOT), (0.36, 0.98), (0.32, 1.02), (-0.32, 1.02), (-0.36, 0.98), (-0.36, BOT)]
    outline = R0 + notch
    for z0, z1, hs in ((BOT, 1.10, []), (1.10, 1.62, [BOX[-1], BOX[1]]), (1.62, 9.0, [BLACK])):
        poly = clip_poly(outline, zmin=z0 if z0 > BOT else None, zmax=z1 if z1 < 9 else None)
        M.holes("shell", poly, hs, face)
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
        for za, zb in ((DOOR_Z0, 1.62), (1.62, 1.735)): M.fan("dark", [sx(uu, vv) for uu, vv in rect(u - 0.005, u + 0.005, za, zb)])
    M.fan("dark", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.005, DOOR_U[1] + 0.005, DOOR_Z0 - 0.010, DOOR_Z0)])
    # the door's inner edge carries on up the black panel, between the door window and the windscreen (photo)
    M.fan("equip", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.005, DOOR_U[0] + 0.005, 1.77, 3.49)])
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
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.76, 0.885, faces="top")
    M.box("equip2", -0.04, 0.07, -0.22, 0.22, 0.72, 0.94)
    for sg in (-1, 1): M.box("dark", 0.07, 0.30, sg * 0.20, sg * 0.34, 0.80, 0.88)
    # skirt with the dip in the middle of its top edge
    SK = SKIRT
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.14, 0.92), (0.26, 1.0), (0.66, 1.0))]
    M.holes("white", SK, [], lambda u, v: A(0.14, u * 0.92, v))
    M.ring_wall("white", RR[0], RR[1]); M.ring_wall("white", RR[1], RR[2])
    M.box("black", 0.27, 0.64, -1.25, 1.25, 0.60, 0.92)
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

def radio_plate(M, x0=4.15, x1=5.65, w=0.62):
    """Flat induction radio aerial for the subway line, on the roof behind the cab, with a short post in the middle."""
    z = roof_curve(HALF8)(0) + 0.012; b = [A(x, y, foot(HALF8, w)) for x, y in ((x0, -w), (x1, -w), (x1, w), (x0, w))]; t = [A(p[0], p[1], z) for p in b]
    M.ring_wall("plate", b, t); M.fan("plate", t); xc = (x0 + x1) / 2
    M.prism("dark", "z", xc, 0.0, 0.055, z - 0.01, z + 0.16, n=8); M.prism("dark", "z", xc, 0.0, 0.028, z + 0.16, z + 0.27, n=6)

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
            side_panel(M, s, XN, CREW - 0.36, [], bands=())           # the band starts behind the crew door
            crew_door(M, s, CREW)
            M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.38, 0.78, 0.82)      # cab door step
        for d in doors: door(M, s, d); cantrail(M, s, d - 0.70, d + 0.70)
        for (a, b), w in sorted(wins.items()):
            side_panel(M, s, a, b, w, plates=PLATES[cab])
        side_display(M, s)
        M.quad("stain", A(x_start, s * 1.35, BOT), A(END1, s * 1.35, BOT), A(END1, s * 1.35, 1.05), A(x_start, s * 1.35, 1.05))      # sill below the doors
    for xe in ((END1,) if cab else (END0, END1)): M.quad("stain", A(xe, -1.35, BOT), A(xe, 1.35, BOT), A(xe, 1.35, 1.05), A(xe, -1.35, 1.05))
    roof_strip(M, x_start, END1, prof=PROF)
    M.quad("dark", A(x_start, -1.35, 1.05), A(END1, -1.35, 1.05), A(END1, 1.35, 1.05), A(x_start, 1.35, 1.05))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 1.52 if cab else END0 + 0.07
    shell_interior(M, xi0, END1 - 0.07, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.07, doors, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights); cab_interior(M)
    under(M, ctype, 0.6 if cab else 0.4)
    ac_unit(M, *((8.70, 12.87) if cab else (7.13, 11.30)), HALF8, width=1.08, case=0.17, height=0.37, steps=((0.88, 0.36), (0.66, 0.70), (0.36, 0.92)))
    if cab:
        post_aerials(M, HALF8, thick=(1.40, 0.57), thin=(1.40, -0.54))
        radio_plate(M)
    else: gangway_frame(M, END0, -1)
    gangway_frame(M, END1, 1)
    if with_panto: panto(M, 17.26)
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
