"""JR East 209-3000 (Hachiko and Kawagoe lines, 4 cars), simplified low poly
-> one .glb per car plus formation.json.   usage: python e209_3000_lowpoly.py OUTDIR

Built with the shared low poly kit, from the E231-800 generator's narrow body, with the 209-3000's own parts:
- narrow body: 2,800 mm wide with straight sides, the roof curve smoothed (Catmull-Rom through the kit's points);
- the 209-0 style cab front: a white FRP face with a rounded edge all round, a large black panel with rounded corners
  holding the one-piece windscreen (destination and train number displays behind its top edge), the orange over
  yellow-green band across the black panel and the two lamp boxes under it (headlight inside, tail lamp outside),
  a white lower lip with the coupler notch, and a silver skirt plate hung low in front of the bogie;
- doors and windows measured off the user's side views of a 4-car model set (door pitch 4.82 m): middle cars doors at
  2.77, 7.59, 12.41 and 17.23 m; cab cars a crew door at 0.98 m, then doorways at 2.80, 7.62, 12.44 and 17.26 m;
- two pane windows between the doors (one pane split by a transom, as in the photo), a small window at each car end;
- livery: orange over yellow-green below the windows (also on the crew door), broken at the doors, and a yellow-green
  band along the top of the sides;
- one AU720A air conditioner in the middle of the roof, no roof vents; a PS28 diamond pantograph on the MoHa 209-3000.
In the models x = 0 is the front of the car. Car 1 (KuHa 208-3000, Hachioji end) leads; car 4 (KuHa 209-3000,
Kawagoe end) is turned round.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- narrow straight-sided body with a smoothed roof curve; patch the kit's section in place ----------
HALF8 = [(1.35, 1.05), (1.39, 1.20), (1.40, 1.55), (1.40, 3.10), (1.36, 3.28), (1.24, 3.41), (0.95, 3.53), (0.52, 3.625), (0.0, 3.655)]

def smooth_arc(half, i0=3, sub=3):
    """Catmull-Rom curve through half[i0:], each segment split in `sub`; the original points stay on the curve"""
    pts = [np.array(p, float) for p in half[i0:]]
    ext = [2 * pts[0] - pts[1]] + pts + [np.array((-pts[-2][0], pts[-2][1]))]     # mirror at the centre line
    out = [tuple(half[k]) for k in range(i0)]
    for k in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[k - 1], ext[k], ext[k + 1], ext[k + 2]
        for j in range(sub):
            t = j / sub
            q = 0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
            out.append((round(float(q[0]), 5), round(float(q[1]), 5)))
    out.append(tuple(half[-1]))
    return out

HALF = smooth_arc(HALF8)
K.HALF[:] = HALF
K.PROF[:] = K.loop(HALF)                  # in place: roof_strip and end_wall hold this list as their default
K.HZ = np.array([z for _, z in HALF[:4]]); K.HY = np.array([y for y, _ in HALF[:4]])
K.FLAT = 1.40
K.LIN = 1.33
K.CEIL[:] = [(K.LIN, K.LTOP), (1.16, 3.28), (0.80, 3.40), (0.0, 3.45)]
K.CEIL_LOOP[:] = K.loop(K.CEIL)
K.XSECT[:] = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR)] + [(y, z) for y, z in K.CEIL] + [(-y, z) for y, z in reversed(K.CEIL[:-1])]

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, clipz, loop, FLOOR, END0, END1, roof_strip, panel, door,
                         end_wall, lining, shell_interior, bench, screen, under, roof_gear, write_glb)
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "horange": dict(c=(244, 98, 24), metal=0.0, rough=0.45),     # orange band (photos)
    "hgreen":  dict(c=(122, 200, 66), metal=0.0, rough=0.45),    # yellow-green band (photos)
    "frp":     dict(c=(238, 239, 236), metal=0.0, rough=0.45),   # white FRP cab
    "cabgl":   dict(c=(14, 20, 26), metal=0.3, rough=0.05, alpha=0.72),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
    "skirt":   dict(c=(150, 154, 158), metal=0.45, rough=0.45),  # silver skirt plate
    "dest":    dict(c=(150, 152, 150), emissive=0.6),          # destination roller sign, white on black
    "numplate": dict(c=(70, 120, 200), metal=0.0, rough=0.5),    # train number card behind the windscreen
})

WIN = (1.90, 2.88)
BANDS = [(1.55, 1.63, "hgreen"), (1.63, 1.82, "horange")]
TOP = (3.08, 3.27, "hgreen")
TRANSOM = 2.37            # transom across the openable pane (photo)

def _prof_y(z):
    zs = [p[1] for p in HALF]; ys = [p[0] for p in HALF]
    return float(np.interp(z, zs, ys))

def top_band(M, s, a, b, off=0.005):
    """yellow-green band along the top of the side, following the curve of the section above the cant rail"""
    z0, z1, m = TOP
    zs = [z0] + [z for _, z in HALF if z0 < z < z1] + [z1]
    for za, zb in zip(zs, zs[1:]):
        ya, yb = s * (_prof_y(za) + off), s * (_prof_y(zb) + off)
        M.quad(m, A(a, ya, za), A(b, ya, za), A(b, yb, zb), A(a, yb, zb))

def side_panel(M, s, a, b, wins):
    panel(M, s, a, b, wins, WIN, bands=BANDS)
    top_band(M, s, a, b)
    for w in wins:                         # transom across the pane nearer x = 0 on the two pane windows
        if w[2] is None: continue
        xm = w[0] + (w[1] - w[0]) * w[2]
        y = s * (FLAT - 0.025)
        M.quad("reveal", A(w[0] + 0.02, y, TRANSOM - 0.025), A(xm, y, TRANSOM - 0.025), A(xm, y, TRANSOM + 0.025), A(w[0] + 0.02, y, TRANSOM + 0.025))

def door_top(M, s, d, half=0.65, jamb=0.05):
    top_band(M, s, d - half - jamb, d + half + jamb)

# ---------- cab front ----------
ZK = 1.22                                   # below this the face is upright, above it it leans back a little
LEAN = 0.035
def xf(z): return max(0.0, z - ZK) * LEAN
XN = 0.40                                   # where the white cab shell meets the stainless side
RF = 0.09                                   # radius of the rounded edge round the face
NF = 4                                      # facets in the rounded edge

SEC = [(1.34, 0.90)] + HALF                 # cab section: the body section carried down to the lip

def _normals(half):
    P = np.array(half, float); N = []
    for i in range(len(P)):
        a = P[max(i - 1, 0)]; b = P[min(i + 1, len(P) - 1)]
        if i == 0: N.append(np.array((1.0, 0.0))); continue          # bottom: the lip stays level
        if i == len(P) - 1: N.append(np.array((0.0, 1.0))); continue # top of the centre line
        t = b - a; n = np.array((t[1], -t[0])); N.append(n / np.linalg.norm(n))
    return N

def split_at(half, zs=(ZK,)):
    """insert points at the heights zs; points may carry extra values after (y, z), which are interpolated too"""
    out = [tuple(half[0])]
    for p, q in zip(half, half[1:]):
        z0, z1 = p[1], q[1]
        for z in (zs if z1 > z0 else reversed(zs)):
            if min(z0, z1) + 1e-6 < z < max(z0, z1) - 1e-6:
                f = (z - z0) / (z1 - z0); out.append(tuple(a + (b - a) * f for a, b in zip(p, q)))
        out.append(tuple(q))
    return out

def rf(z):
    """radius of the rounded edge: 9 cm down the sides, easing to 5 cm over the top so the black panel fits"""
    return RF if z < 3.10 else (RF_TOP if z > 3.30 else RF + (RF_TOP - RF) * (z - 3.10) / 0.20)
RF_TOP = 0.05

def cab_rings():
    """(y, z, set-back) half rings of the rounded edge, face outline first, ending on the full body section;
    each point sits at x = xf(z) + set-back"""
    N = _normals(SEC)
    rings = []
    for k in range(NF + 1):
        th = np.pi / 2 * k / NF
        half = []
        for p, n in zip(SEC, N):
            r = rf(p[1]); ins = r * (1 - np.sin(th))
            half.append((float(p[0] - n[0] * ins), float(p[1] - n[1] * ins), r * (1 - np.cos(th))))
        half[-1] = (0.0,) + half[-1][1:]
        rings.append(split_at(half))
    return rings

RINGS = cab_rings()
# +u is the viewer's left when looking at the front (the side where the train number display sits)
def _rounded(y0, y1, z0, z1, rb, rt, n=6):
    pts = []
    for cy, cz, r, a0 in ((y0 + rb, z0 + rb, rb, 180), (y1 - rb, z0 + rb, rb, 270), (y1 - rt, z1 - rt, rt, 0), (y0 + rt, z1 - rt, rt, 90)):
        for k in range(n + 1):
            t = np.radians(a0 + 90 * k / n)
            pts.append((cy + r * np.cos(t), cz + r * np.sin(t)))
    return pts
BLACK = _rounded(-1.25, 1.25, 1.25, 3.42, 0.16, 0.30)          # black panel (front photo, 280 px per metre)
SCREEN = _rounded(-1.19, 1.19, 2.20, 3.38, 0.03, 0.26)         # one-piece windscreen
LBOX = {s: rrect(*sorted((s * 0.49, s * 1.05)), 1.27, 1.52, 0.03) for s in (-1, 1)}   # lamp boxes
BAND = ((1.55, 1.64, "hgreen"), (1.64, 1.84, "horange"))
BAND_U = 1.22
DB = 0.03                                   # the black panel is set back this far in the white frame (photos)
NOTCH = [(0.33, 0.90), (0.33, 0.97), (0.30, 1.00), (-0.30, 1.00), (-0.33, 0.97), (-0.33, 0.90)]

def _clip(poly, zmin=None, zmax=None):
    out = []
    for p in clipz(poly, zmin, zmax):
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
    return out

def build_cab(M, lights):
    loops = [[(-p[0],) + tuple(p[1:]) for p in h] + [tuple(p) for p in reversed(h[:-1])] for h in RINGS]
    n = len(loops[0])
    assert all(len(l) == n for l in loops)
    PR = [[A(xf(z) + back, y, z) for y, z, back in l] for l in loops]
    PR.append([A(XN, y, z) for y, z in loop(split_at(SEC))])
    assert len(PR[-1]) == n
    for P0, P1 in zip(PR, PR[1:]):
        for i in range(n):
            j = (i + 1) % n
            M.quad("frp", P0[i], P0[j], P1[j], P1[i])
    # the underside between the lip and the body bottom, and under the cab end
    M.holes("frp", [(-1.34, 0.90), (1.34, 0.90), (1.35, 1.05), (-1.35, 1.05)], [], lambda u, v: A(XN, u, v))
    M.quad("dark", A(0.0, -1.25, 0.90), A(0.0, 1.25, 0.90), A(XN, 1.34, 0.90), A(XN, -1.34, 0.90))
    face = lambda u, v: A(xf(v), u, v)
    outline = [(y, z) for y, z, _ in loops[0]]
    # the outline runs from the -u bottom corner up and over to the +u bottom corner; close it round the coupler notch
    outline = outline + NOTCH
    for z0, z1, hs in ((0.90, ZK, []), (ZK, 3.70, [BLACK])):
        poly = _clip(outline, zmin=z0 if z0 > 0.90 else None, zmax=z1 if z1 < 3.70 else None)
        M.holes("frp", poly, hs, face)
    for (y0, z0), (y1, z1) in zip(NOTCH, NOTCH[1:]):
        M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    # black panel, set back in the white frame, with the windscreen and the lamp boxes
    M.ring_wall("frp", [face(u, v) for u, v in BLACK], [A(xf(v) + DB, u, v) for u, v in BLACK])
    fb = lambda u, v: A(xf(v) + DB, u, v)
    M.holes("black", BLACK, [SCREEN, LBOX[-1], LBOX[1]], fb)
    D = 0.035
    M.ring_wall("black", [fb(u, v) for u, v in SCREEN], [A(xf(v) + DB + D, u, v) for u, v in SCREEN])
    M.holes("cabgl", SCREEN, [], lambda u, v: A(xf(v) + DB + D, u, v))
    # behind the top of the windscreen: a black display panel with the destination and train number displays
    g = lambda u, v, e: A(xf(v) + DB + D + e, u, v)
    M.fan("black", [g(u, v, 0.06) for u, v in rect(-1.20, 1.20, 3.12, 3.40)])
    M.fan("dest", [g(u, v, 0.055) for u, v in rect(-0.31, 0.30, 3.15, 3.40)])      # destination roller sign
    M.fan("led_o", [g(u, v, 0.055) for u, v in rect(0.61, 0.95, 3.27, 3.38)])      # train number
    M.fan("numplate", [g(u, v, 0.05) for u, v in rect(0.77, 0.98, 2.66, 2.78)])    # set number card
    for wy in (-0.95, -0.15):     # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.31, -0.012), g(wy + 0.78, 2.24, -0.012), 0.03, 0.02)
    # orange over yellow-green band across the black panel
    for z0, z1, m in BAND:
        M.holes(m, rect(-BAND_U, BAND_U, z0, z1), [], lambda u, v: A(xf(v) + DB - 0.003, u, v))
    # lamp boxes: set in and framed, headlight inside, tail lamp outside
    lit = lights == "head"
    for s in (-1, 1):
        box = LBOX[s]
        M.ring_wall("dark", [fb(u, v) for u, v in box], [A(xf(v) + DB + 0.05, u, v) for u, v in box])
        M.fan("black", [A(xf(v) + DB + 0.05, u, v) for u, v in box])
        ha, hb = sorted((s * 0.53, s * 0.77)); ta, tb = sorted((s * 0.81, s * 1.01))
        M.fan("head" if lit else "headoff", [A(xf(v) + DB + 0.045, u, v) for u, v in rrect(ha, hb, 1.31, 1.48, 0.03, 1)])
        M.fan("tailoff" if lit else "tail", [A(xf(v) + DB + 0.045, u, v) for u, v in rrect(ta, tb, 1.33, 1.46, 0.02, 1)])
    # seam over the lower lip, and the small grille in the middle of it
    sx = lambda u, v: A(xf(v) - 0.003, u, v)
    for a, b in ((-1.27, -0.33), (0.33, 1.27)):
        M.fan("dark", [sx(uu, vv) for uu, vv in rect(a, b, 1.065, 1.078)])
    M.fan("black", [sx(uu, vv) for uu, vv in rect(-0.09, 0.09, 1.035, 1.055)])
    # coupler and its cover
    M.box("black", 0.30, 0.32, -0.33, 0.33, 0.62, 1.00)
    M.box("dark", 0.05, 0.40, -0.13, 0.13, 0.74, 0.88, faces="top")
    M.box("equip2", -0.04, 0.07, -0.22, 0.22, 0.70, 0.92)
    for sg in (-1, 1): M.box("dark", 0.07, 0.30, sg * 0.20, sg * 0.34, 0.82, 0.90)
    # dark under-front behind the lip, hangers and the silver skirt plate low down
    M.box("black", 0.30, 0.62, -1.25, 1.25, 0.55, 0.90)
    for yb in (-1.18, -0.45, 0.45, 1.18): M.box("dark", 0.16, 0.28, yb - 0.04, yb + 0.04, 0.30, 0.90)
    SK = [(-1.12, 0.07), (1.12, 0.07), (1.27, 0.19), (1.27, 0.31), (-1.27, 0.31), (-1.27, 0.19)]
    RR = [[A(x, y * sc, z) for y, z in SK] for x, sc in ((0.08, 0.97), (0.14, 1.0), (0.40, 1.0))]
    M.holes("skirt", SK, [], lambda u, v: A(0.08, u * 0.97, v))
    M.ring_wall("skirt", RR[0], RR[1]); M.ring_wall("skirt", RR[1], RR[2])
    M.holes("skirt", SK, [], lambda u, v: A(0.40, u, v))

def cab_interior(M, XP=1.50):
    M.quad("floor", A(0.10, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.10, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.30, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.30, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    # driver's desk right across the cab (the 209-0 front has no gangway door)
    M.extrude_xz("desk", [(0.20, FLOOR), (0.80, FLOOR), (0.80, 1.98), (0.58, 2.12), (0.20, 2.06)], -1.25, 1.25)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)

def panto_diamond(M, px, raised=True):
    """PS28 lozenge pantograph: base frame on four insulators, two diamond frames, pan head with horns."""
    zb = 3.62
    for dx in (-0.55, 0.55):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.55 - 0.07, s * 0.55 + 0.07, zb, zb + 0.17, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.68, px + 0.68, s * 0.50, s * 0.62, zb + 0.17, zb + 0.22)
    for dx in (-0.55, 0.55): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.62, 0.62, zb + 0.17, zb + 0.22)
    kx, kz, hx, hz = (0.70, 4.36, 0.16, 4.94) if raised else (0.95, 3.98, 0.18, 4.10)
    for s in (-1, 1):
        y = s * 0.42
        for sg in (-1, 1):
            M.bar("panto", (px + sg * 0.22, y, zb + 0.24), (px + sg * kx, y, kz), 0.045, 0.045)
            M.bar("panto", (px + sg * kx, y, kz), (px + sg * hx, y, hz), 0.035, 0.035)
    for sg in (-1, 1): M.bar("panto", (px + sg * kx, -0.42, kz), (px + sg * kx, 0.42, kz), 0.04, 0.04)
    M.box("dark", px - hx - 0.05, px + hx + 0.05, -0.62, 0.62, hz, hz + 0.06)
    for s in (-1, 1): M.bar("dark", (px, s * 0.62, hz + 0.03), (px, s * 0.85, hz - 0.12), 0.05, 0.04)

def side_display(M, s):
    """small destination display high on the side over the middle window (model set), on the yellow-green band,
    with the door indicator lamp just beside it (photo)"""
    y = s * (_prof_y(3.10) + 0.008)
    M.box("black", 9.70, 10.30, s * FLAT, y, 2.99, 3.17)
    M.fan("led_o", [A(u, y + s * 0.001, v) for u, v in rect(9.75, 10.25, 3.03, 3.13)])
    side_lamp(M, s, 10.42)

def side_lamp(M, s, x):
    y = s * (FLAT + 0.012)
    M.box("dark", x - 0.05, x + 0.05, s * FLAT, y, 2.96, 3.06)
    yl = y + s * 0.001
    M.fan("tailoff", [A(x - 0.035, yl, 2.98), A(x + 0.035, yl, 2.98), A(x + 0.035, yl, 3.04), A(x - 0.035, yl, 3.04)])

# ---------- whole car ----------
PITCH = 4.82
CREW = 0.98
CAB_DOORS = [2.80, 7.62, 12.44, 17.26]
MID_DOORS = [2.77, 7.59, 12.41, 17.23]
def wins_for(doors, cab):
    w = {}
    if cab: w[(CREW + 0.30 + 0.06, doors[0] - 0.70)] = []
    else: w[(END0, doors[0] - 0.70)] = [(0.71, 1.35, None)]
    for a, b in zip(doors, doors[1:]):
        c = (a + b) / 2
        w[(a + 0.70, b - 0.70)] = [(c - 0.98, c + 0.98, 0.5)]
    w[(doors[-1] + 0.70, END1)] = [(18.65, 19.29, None)]
    return w
CAB_WINS, MID_WINS = wins_for(CAB_DOORS, True), wins_for(MID_DOORS, False)
CREW_BANDS = BANDS

def build_car(kind, ctype, with_panto=False, lights="head"):
    M = Mesh(); cab = kind == "cab"
    doors, wins = (CAB_DOORS, CAB_WINS) if cab else (MID_DOORS, MID_WINS)
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            side_panel(M, s, XN, CREW - 0.36, [])
            door(M, s, CREW, half=0.30, jamb=0.06, single=True, opens=False, leaf_bands=CREW_BANDS,
                 leaf_win=(1.90, 2.80))                                                     # crew door
            door_top(M, s, CREW, half=0.30, jamb=0.06)
            M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.38, 0.78, 0.82)      # cab door step
        for d in doors:
            door(M, s, d); door_top(M, s, d)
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
    if with_panto: panto_diamond(M, 3.40)
    return M

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_208_3000": ("cab", "Tc", False, "head"),
    "moha_208_3000": ("mid", "Mp", False, None),
    "moha_209_3000": ("mid", "M", True, None),
    "kuha_209_3000": ("cab", "Tc", False, "tail"),
}
# car 1 (KuHa 208-3000, Hachioji end) to car 4 (KuHa 209-3000, Kawagoe end); car 4 is turned round, so the
# pantograph at x = 3.40 on car 3 sits at its car 2 end
FORMATION = ["kuha_208_3000", "moha_208_3000", "moha_209_3000", "kuha_209_3000"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pt, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
