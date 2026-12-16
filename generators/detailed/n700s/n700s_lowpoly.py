"""Low poly JR Central N700S (Tokaido J set, 16 cars) for the Japanese Trains mod, Subway Builder 2.

Same style and kit as the earlier low poly sets (lowpoly_kit.py): flat colour panels, see-through side windows with a
basic lit interior, blocky bogies. Units are metres, built Z-up with the car along +X, written to .glb as Y-up.
Cab cars: the nose tip is at x = 0 and the car runs to the coupler face at x = 27.35.
Intermediate cars: coupler face to coupler face, x = 0 to 25.0.
"""
import sys, json, os
import numpy as np
import mapbox_earcut as earcut
from lowpoly_kit import Mesh, A, MAT, rrect, rect, write_glb, panto
import lowpoly_kit as K

# extra materials for this set
MAT.update({
    "white":  dict(c=(243, 244, 242), metal=0.05, rough=0.35),
    "blue":   dict(c=(18, 58, 148), metal=0.05, rough=0.35),
    "screen": dict(c=(20, 27, 36), metal=0.35, rough=0.06),
    "cover":  dict(c=(118, 122, 128), metal=0.2, rough=0.6),
    "under":  dict(c=(70, 72, 77), metal=0.2, rough=0.7),
    "seatg":  dict(c=(122, 98, 80), metal=0.0, rough=0.85),
    "seat":   dict(c=(46, 74, 150), metal=0.0, rough=0.85),
    "carpet": dict(c=(96, 92, 104), metal=0.0, rough=0.9),
})

# ---------------- body cross-section (half, from the bottom centre round to the roof centre) ----------------
# The white shell stops at 0.73 m; below it the grey skirt (see skirt()) runs the whole length of every car.
# Points 0 to 2 are the hidden underside; point 3 is the white/grey line along the side.
HB = [(0.0, 0.72), (1.25, 0.72), (1.50, 0.725), (1.575, 0.73), (1.68, 1.50), (1.68, 2.62), (1.67, 2.95), (1.64, 3.18),
      (1.56, 3.36), (1.40, 3.49), (1.05, 3.57), (0.55, 3.60), (0.0, 3.60)]
HALF_W = 1.68            # 3,360 mm body width
FLAT0, FLAT1 = 1.50, 2.62  # flat (vertical) part of the side wall, where the windows are
WIN_Z = (2.05, 2.57)     # side windows
BAND = (1.785, 1.925)      # Tokaido blue: thick line below the windows
THIN = (1.565, 1.63)     # thin line below it
FLOOR = 1.30
LIN = 1.58               # inside face of the side wall
DOOR_Z = (1.20, 3.15)
DOOR_WIN = (2.38, 2.99)

def hb_roof(h):
    """Body section with the roof lowered to height h (the cab car's front section is 3,500 mm high)."""
    return [(y, z if z <= FLAT1 else FLAT1 + (z - FLAT1) * (h - FLAT1) / (3.60 - FLAT1)) for y, z in HB]

def ring(half, x):
    """Closed loop of 3D points: left side bottom to top, then right side top to bottom."""
    L = [A(x, -y, z) for y, z in half]
    R = [A(x, y, z) for y, z in reversed(half[1:-1])]
    return L + R

# ---------------- nose (dual supreme wing) ----------------
# Half sections at stations along the nose, measured back from the tip. 13 points each, same order as HB.
# Point 4 is the wing edge (widest point low down), 10 to 12 the cab canopy.
def tip_ring(zc=1.00, w=0.30, h=0.18):
    return [(w * np.cos(a), zc + h * np.sin(a)) for a in np.radians(np.linspace(-90, 90, 13))]

NOSE = [
    (0.00, tip_ring(w=0.42, h=0.13, zc=0.86)),
    (0.25, [(0, .42), (.48, .43), (.80, .52), (.97, .70), (1.04, .90), (1.03, 1.04), (.97, 1.13), (.87, 1.19), (.72, 1.23), (.54, 1.25), (.34, 1.26), (.17, 1.265), (0, 1.27)]),
    (0.80, [(0, .24), (.70, .25), (1.05, .37), (1.20, .66), (1.29, .95), (1.27, 1.30), (1.17, 1.52), (1.05, 1.60), (.88, 1.62), (.65, 1.63), (.42, 1.60), (.20, 1.615), (0, 1.62)]),
    (1.60, [(0, .15), (.85, .155), (1.25, .24), (1.38, .55), (1.47, .95), (1.46, 1.40), (1.36, 1.70), (1.24, 1.82), (1.08, 1.85), (.85, 1.86), (.55, 1.82), (.28, 1.86), (0, 1.88)]),
    (3.00, [(0, .11), (.95, .115), (1.38, .21), (1.52, .50), (1.60, 1.00), (1.59, 1.55), (1.49, 1.90), (1.38, 2.06), (1.22, 2.12), (1.00, 2.14), (.62, 2.17), (.30, 2.225), (0, 2.25)]),
    (4.60, [(0, .11), (1.00, .11), (1.44, .23), (1.59, .60), (1.65, 1.10), (1.645, 1.80), (1.57, 2.20), (1.47, 2.38), (1.30, 2.45), (1.05, 2.48), (.74, 2.50), (.50, 2.70), (0, 2.78)]),
    (4.90, [(0, .23), (1.01, .23), (1.45, .33), (1.61, .74), (1.63, 1.12), (1.63, 1.86), (1.58, 2.25), (1.48, 2.45), (1.31, 2.52), (1.07, 2.56), (.76, 2.58), (.51, 2.77), (0, 2.86)]),
    (6.20, [(0, .72), (1.25, .72), (1.50, .725), (1.578, .73), (1.665, 1.55), (1.665, 2.40), (1.63, 2.70), (1.55, 2.90), (1.42, 3.00), (1.20, 3.06), (.85, 3.08), (.55, 3.17), (0, 3.20)]),
    (7.80, [(0, .72), (1.25, .72), (1.50, .725), (1.578, .73), (1.675, 1.55), (1.675, 2.60), (1.655, 2.86), (1.60, 3.04), (1.49, 3.19), (1.29, 3.29), (.95, 3.34), (.50, 3.36), (0, 3.37)]),
    (8.90, hb_roof(3.50)),
    (9.60, hb_roof(3.53)),
    (10.70, hb_roof(3.60)),
]
NOSE_LEN = 10.70

# N700S: sharp edges raised along both sides of the nose (JR Central design sheet: エッジを立てた形状).
# Point 7, the corner where the wing side turns into the nose top, is pushed out so the flat shading shows a crease.
EDGE = {0.25: 0.025, 0.80: 0.05, 1.60: 0.06, 3.00: 0.05, 4.60: 0.025, 4.90: 0.012}
def _edge(sec, d, j=7):
    sec = list(sec); (y6, z6), (y8, z8) = sec[j - 1], sec[j + 1]
    n = np.array([z8 - z6, -(y8 - y6)]); n = n / np.linalg.norm(n)
    if n[0] + n[1] < 0: n = -n
    y, z = sec[j]; sec[j] = (y + n[0] * d, z + n[1] * d)
    return sec
# Cab canopy (raised cab): points 8 to 11 give a valley inside the wing edge and a narrower, steeper-sided canopy,
# so the cab stands clear of the nose as in the head-on photos and the N700S CG. The centre line (point 12), the
# wing edge (point 7) and everything below it are unchanged, so the side and front outlines stay as fitted.
# Cab canopy (raised cab), reshaped 14 December: the canopy is a separate pod that stands clear of the nose.
# Each entry gives points 8 to 11 (valley outer slope, valley floor, canopy side, canopy shoulder) and the centre line
# height (point 12). The valleys either side are deep troughs below the wing shoulder, the canopy sides rise steeply out
# of them, and the centre line dips slightly ahead of the canopy and swells at the canopy front (3.3 to 4.3 m), as on the
# Kamome side photo (measured on its overlay: up to 0.07 m lower ahead of 3.7 m, up to 0.09 m higher at 4 to 6 m), so the pod reads as rising out of the nose. Points 0 to 7 (wing edge and below) are unchanged.
CANOPY = {
    0.80: ([(.80, 1.64), (.44, 1.555), (.24, 1.585), (.11, 1.597)], 1.60),
    1.60: ([(1.08, 1.845), (.64, 1.64), (.36, 1.77), (.18, 1.825)], 1.84),
    2.20: ([(1.15, 1.94), (.72, 1.65), (.40, 1.88), (.20, 1.965)], 1.99),
    3.00: ([(1.18, 2.03), (.80, 1.68), (.46, 1.97), (.24, 2.14)], 2.18),
    3.40: ([(1.20, 2.09), (.88, 1.71), (.64, 2.06), (.36, 2.29)], 2.33),
    3.80: ([(1.23, 2.16), (.95, 1.75), (.77, 2.20), (.46, 2.45)], 2.49),
    4.20: ([(1.26, 2.24), (1.00, 1.81), (.83, 2.37), (.51, 2.65)], 2.70),
    4.60: ([(1.29, 2.31), (1.04, 1.87), (.86, 2.46), (.55, 2.77)], 2.84),
    4.90: ([(1.31, 2.38), (1.06, 1.93), (.87, 2.55), (.57, 2.85)], 2.92),
    5.40: ([(1.35, 2.56), (1.10, 2.07), (.89, 2.72), (.59, 2.98)], 3.04),
    6.20: ([(1.41, 2.88), (1.16, 2.37), (.92, 2.96), (.62, 3.16)], 3.21),
    7.00: ([(1.46, 3.03), (1.22, 2.63), (.95, 3.14), (.62, 3.30)], 3.33),
    7.80: ([(1.50, 3.16), (1.29, 2.90), (.98, 3.27), (.60, 3.36)], 3.38),
    8.90: ([(1.55, 3.29), (1.37, 3.25), (1.04, 3.44), (.56, 3.48)], 3.50),
}
# Refit 14 December (third pass) to the user's N700 references: the N700-7000 front and side drawing, the 3dexport
# "Shinkansen N700" previews and the FlatPyramid N700 previews. DRAW is the top line measured on the drawing (83.5 px/m,
# rail top and nose tip as datum). The centre line and the canopy follow it; the dips either side of the canopy are kept
# but made shallow, as on the 3dexport top view, so the canopy reads as a gentle raised pod round the windscreen.
DRAW = [(0.51, 1.58), (0.99, 1.76), (1.59, 1.92), (2.19, 2.04), (2.79, 2.16), (3.39, 2.27), (3.99, 2.49), (4.59, 2.69),
        (5.18, 2.90), (5.78, 3.09), (6.38, 3.20), (6.98, 3.27), (7.58, 3.32), (8.18, 3.37), (8.78, 3.42), (9.20, 3.46)]
def _draw_top(x): return float(np.interp(x, [a for a, _ in DRAW], [b for _, b in DRAW]))
def DIP(x): return float(np.interp(x, [0.8, 2.2, 3.4, 4.6, 6.2, 8.9], [0.30, 0.45, 0.80, 0.90, 0.80, 0.50]))   # share of the earlier dip depth kept: deep beside the windscreen, as on the 3dexport top view, shallow towards the tip
for _x in list(CANOPY):
    (_p8, _p9, _p10, _p11), _c = CANOPY[_x]
    _n = min(_draw_top(_x), 3.50) if _x < 8.9 else _c
    _dz = _n - _c
    _p10 = (_p10[0], min(_p10[1] + _dz, _n - 0.10)); _p11 = (_p11[0], min(_p11[1] + _dz, _n - 0.03))
    _rim = min(_p8[1], _p10[1])
    _p9 = (_p9[0], _rim - DIP(_x) * max(0.0, min(_p8[1], CANOPY[_x][0][2][1]) - CANOPY[_x][0][1][1]))
    CANOPY[_x] = ([_p8, _p9, _p10, _p11], _n)
def _base_at(x):
    for (xa, ha), (xb, hb) in zip(NOSE, NOSE[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            return [(ya + (yb - ya) * t, za + (zb - za) * t) for (ya, za), (yb, zb) in zip(ha, hb)]
    return NOSE[-1][1]
_xs = sorted(set([x for x, _ in NOSE]) | set(CANOPY))
NOSE = [(x, _base_at(x)) for x in _xs]
NOSE = [(x, h[:8] + CANOPY[x][0] + [(0.0, CANOPY[x][1])] if x in CANOPY else h) for x, h in NOSE]
_EX = sorted(EDGE)
NOSE = [(x, _edge(h, float(np.interp(x, _EX, [EDGE[k] for k in _EX]))) if 0.25 <= x <= 4.90 else h) for x, h in NOSE]

# Grey lower hull: on the low nose, point 3 is moved onto the white/grey line (0.78 m behind the tip, 0.74 m at 4.6 m),
# so everything below point 3 is grey on every section, nose and body alike.
GREY_J = 3
def _grey_line(sec, z):
    sec = list(sec)
    for (ya, za), (yb, zb) in zip(sec[2:5], sec[3:5]):
        if za <= z <= zb:
            sec[3] = (ya + (yb - ya) * (z - za) / (zb - za), z); break
    return sec
# Nose structure, 14 December (eighth change), from the user's breakdown of the N700 nose: an arched lower shell (red)
# with a wine-glass upper part (green) standing out of it. The glass is a cup round the cab, full roof width at the back,
# narrowing to a stem down the centre line to the tip; its edge (point 7) is the V crease. The shell runs from the skirt
# up and over to that edge on a convex arc (points 4 to 6), so in plan the shell seen from above is one teardrop, narrow
# beside the cab and widening to the full width of the tip. Where they meet, the glass steps up out of the shell
# (point 8 is its shoulder). Inside the cup the canopy rises with a shallow dip either side; ahead of it the stem is a
# low dome.
# Tenth change, 14 December, from the user's red lines on the wireframe comparisons and the N700S photo. Two feature
# lines, each one smooth curve: U, the roof shoulder edge, runs nearly level from the body and falls in one long curve
# round the side of the nose, staying wide; L, the wing crease, starts behind the cab door, arches over the lamp and
# runs down to the tip, below and outside U. The tip is a wide, rounded end, and the white/grey line is level at 0.73 m
# all the way to the tip.
def _pchip1(xk, yk):
    xk = np.asarray(xk, float); yk = np.asarray(yk, float)
    h = np.diff(xk); d = np.diff(yk) / h; m = np.zeros_like(yk)
    for i in range(1, len(xk) - 1):
        if d[i - 1] * d[i] > 0:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = d[0]; m[-1] = d[-1]
    def f(x):
        x = float(np.clip(x, xk[0], xk[-1])); i = int(np.clip(np.searchsorted(xk, x) - 1, 0, len(xk) - 2))
        hh = h[i]; t = (x - xk[i]) / hh
        return float((2*t**3 - 3*t**2 + 1) * yk[i] + (t**3 - 2*t**2 + t) * hh * m[i] + (-2*t**3 + 3*t**2) * yk[i + 1] + (t**3 - t**2) * hh * m[i + 1])
    return f
UY = _pchip1([0.25, 0.5, 1, 2, 3, 4, 5, 5.8, 6.6, 7.4, 8.4, 10.7], [0.78, 0.86, 1.03, 1.18, 1.28, 1.32, 1.34, 1.40, 1.52, 1.62, 1.64, 1.64])   # inner edge of the rounded corner; out at the wall from the crew door back
UZ = _pchip1([0.25, 0.5, 1, 2, 3, 4, 5, 5.8, 6.4, 7.0, 7.6, 8.4, 9.0, 10.7], [1.14, 1.34, 1.62, 1.85, 2.04, 2.12, 2.20, 2.28, 2.42, 2.70, 2.98, 3.12, 3.17, 3.18])   # flat top of the hood and wings; drops ahead of the crew door
DU = _pchip1([0.25, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10.7], [0.12, 0.12, 0.17, 0.26, 0.37, 0.43, 0.40, 0.31, 0.25, 0.24, 0.42])   # U below the centre line
LZ = _pchip1([0.25, 0.5, 1, 2, 3, 4, 5, 6, 6.8, 8, 9.0, 9.6, 10.2, 10.7], [0.90, 0.98, 1.08, 1.18, 1.30, 1.42, 1.58, 1.80, 1.96, 2.00, 2.06, 2.18, 2.40, 2.62])   # lower edge of the full wing flank, under the lamp
LY = _pchip1([0.25, 0.5, 1, 2, 3, 4, 5, 6.5, 10.7], [0.90, 1.04, 1.22, 1.42, 1.52, 1.58, 1.61, 1.65, 1.66])
CZ = _pchip1([0.25, 0.5, 1, 2, 3, 4, 6, 7.6, 10.7], [1.12, 1.28, 1.45, 1.62, 1.75, 1.85, 1.98, 2.05, 2.10])   # lower edge of the narrow cheek face: from ahead of the crew door, nearly level, closing on the shoulder line at the tip
ZBOT = _pchip1([0.25, 0.6, 1.2, 3.0, 4.6], [0.30, 0.20, 0.14, 0.11, 0.11])   # hull bottom, straight until it lifts at the tip
GREY_Z = 0.73
CUP_DIP = 0.04
def _ss(u): u = float(np.clip(u, 0.0, 1.0)); return u * u * (3 - 2 * u)
def _glass(sec, x):
    sec = list(sec); zt = sec[12][1]; k = list(sec)
    y4, z4 = sec[4]
    # Rounded box, after the three-quarter photo: a vertical side up to L, a rounded corner from L to U, then a broad,
    # gently crowned top. From the crew door back the side is a flat vertical wall right up to a softly rounded roof edge.
    ww = _ss((x - 6.2) / 1.2)
    zU = min(UZ(x), zt - 0.08)
    yU = UY(x)
    yL, zL = y4 - 0.02, LZ(x)
    c5 = (yL, zL)
    zC = min(CZ(x), zU - 0.02)
    c6 = (yU + (yL - yU) * 0.35, zC)                                 # lower edge of the narrow, steep cheek face; the full flank runs from here out and down to L
    yUw = y4 - 0.07                                                  # on the wall: roof edge rounded off over about 0.15 m
    yU = yU + (yUw - yU) * ww
    c6 = (c6[0] + (y4 - 0.01 - c6[0]) * ww, c6[1] + (zU - 0.16 - c6[1]) * ww)
    k[5], k[6], k[7] = c5, c6, (yU, zU)
    sh = (yU - 0.16 + 0.04 * (1 - ww), zU + 0.03 + 0.02 * ww)   # just inside the roof edge, continuing the flat top
    sp = [sh] + [(sh[0] * f, zt - (zt - sh[1]) * f ** 1.4) for f in (0.66, 0.40, 0.18)]   # ahead of the cab: crowned hood with a soft central ridge
    y10, z10 = sec[10]
    dip = (sh[0] + 0.45 * (y10 - sh[0]), min(sh[1], z10) - CUP_DIP)
    cp = [sh, dip, sec[10], sec[11]]                 # round the cab: shallow dip, then the canopy
    w = _ss((x - 3.0) / 1.2)
    for j in range(4):
        (ya, za), (yb, zb) = sp[j], cp[j]
        k[8 + j] = (ya + (yb - ya) * w, za + (zb - za) * w)
    f = 1.0 - _ss((x - 8.7) / (NOSE_LEN - 8.7))      # fades into the body section over 8.7 m to the end of the nose
    return [(a + (c - a) * f, b + (d - b) * f) for (a, b), (c, d) in zip(sec, k)]
_nose_half0 = None
CREW_X, PASS_X = 8.00, 9.05     # crew door and front passenger door centres
NOSE_X = [0.0, 0.015, 0.05, 0.10, 0.17, 0.25, 0.34, 0.44, 0.55, 0.70, 0.85, 1.00, 1.20, 1.40] + [round(1.6 + 0.2 * i, 2) for i in range(38)] + [9.20, 9.40, 9.55, 9.62, 9.80, 10.00, 10.20, 10.45, 10.70]
SKIRT_END = 10.70      # the nose skirt covers the front bogie and runs into the body skirt at the end of the nose
ZB = [(3.0, 0.11), (4.6, 0.11), (7.45, 0.12), (9.6, 0.155), (10.7, 0.20)]
SKIRT = [(0.0, 0.20), (1.40, 0.24), (1.52, 0.45), (1.575, 0.73)]   # body skirt, bottom centre to the white/grey line

_NK = np.array([x for x, _ in NOSE]); _NV = np.array([h for _, h in NOSE], float)
def _pchip_d(xk, yk):
    h = np.diff(xk); d = np.diff(yk, axis=0) / h[:, None, None]
    m = np.zeros_like(yk)
    for i in range(1, len(xk) - 1):
        a, b = d[i - 1], d[i]; w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            hm = (w1 + w2) / (w1 / a + w2 / b)
        m[i] = np.where(a * b > 0, hm, 0.0)
    m[0] = d[0]; m[-1] = d[-1]
    return m
_NM = _pchip_d(_NK[1:], _NV[1:])
def _nose_table(x):
    if x <= NOSE[0][0]: return NOSE[0][1]
    if x < NOSE[1][0]:     # rounded tip: the section grows like a cap, not linearly
        t = (x / NOSE[1][0]) ** 0.5
        return [(ya + (yb - ya) * t, za + (zb - za) * t) for (ya, za), (yb, zb) in zip(NOSE[0][1], NOSE[1][1])]
    xk = _NK[1:]
    if x >= xk[-1]: return NOSE[-1][1]
    i = int(np.searchsorted(xk, x) - 1); h = xk[i + 1] - xk[i]; t = (x - xk[i]) / h
    v0, v1, m0, m1 = _NV[1 + i], _NV[2 + i], _NM[i], _NM[i + 1]
    v = (2*t**3 - 3*t**2 + 1) * v0 + (t**3 - 2*t**2 + t) * h * m0 + (-2*t**3 + 3*t**2) * v1 + (t**3 - t**2) * h * m1
    return [tuple(p) for p in v]

def _full_half(x):
    h = _nose_table(x)
    if 4.6 < x <= SKIRT_END:      # skirt over the front bogie, blending from the low nose into the body skirt
        zb = float(np.interp(x, [p[0] for p in ZB], [p[1] for p in ZB]))
        s = min(max((x - 4.6) / (SKIRT_END - 4.6), 0.0), 1.0)
        h = [(0.0, zb), (1.00 + 0.40 * s, zb + 0.04 * s), (1.44 + 0.08 * s, zb + 0.12 + 0.13 * s)] + h[3:]
    elif x <= 4.6:
        zb = ZBOT(x)
        h = [(0.0, zb), (h[1][0], zb + 0.005), (h[2][0], max(h[2][1], zb + 0.09))] + h[3:]
    if x < NOSE_LEN: h = _glass(h, x)
    h = _grey_line(h, GREY_Z)
    w = 0.5 * (1.0 - _ss((x - 0.25) / 0.5))   # soften the section a little near the tip, keeping it boxy
    if w > 0:
        for _ in range(1):
            g = [h[j] if j in (0, 1, 2, 3, 12) else
                 ((h[j - 1][0] + 2 * h[j][0] + h[j + 1][0]) / 4, (h[j - 1][1] + 2 * h[j][1] + h[j + 1][1]) / 4) for j in range(13)]
            h = [(a + (c - a) * w, b + (d - b) * w) for (a, b), (c, d) in zip(h, g)]
    return h
TIP_L, TIP_SY, TIP_SZ = 0.55, 0.18, 0.24   # tip rounding: length (m) and end size as a share of the section at TIP_L
_H25 = None
def nose_half(x):
    """Half section at x. Ahead of 0.25 m the 0.25 m section shrinks towards the tip on a rounded profile, about the
    white/grey line, so the tip is a wide, rounded end and the grey line stays level."""
    global _H25
    if x >= TIP_L: return _full_half(x)
    if _H25 is None: _H25 = _full_half(TIP_L)
    u = max(x, 0.0) / TIP_L
    e = (max(0.0, 1.0 - (1.0 - u) ** 2)) ** 0.5     # quarter ellipse: the end is rounded in plan and in side view
    sy, sz = TIP_SY + (1 - TIP_SY) * e, TIP_SZ + (1 - TIP_SZ) * e     # closes to a small rounded end, no single point
    return [(y * sy, GREY_Z + (z - GREY_Z) * sz) for y, z in _H25]

class Surface:
    """Grid of rings (stations along x, 26 points round each ring) that the nose mesh is built from.
    Each cell is split NT times across the section on its bilinear patch, so twisted cells don't show as a saw-tooth of
    light and dark triangles. Decals (windscreen, blue lines, lamps, door outlines) are cut to the same sub-cells."""
    NT = 2
    def __init__(self, xs, half_fn, sx=1.0):
        self.xs = list(xs); self.sx = sx
        self.H = [half_fn(x) for x in xs]
    def P(self, i, side, j):
        y, z = self.H[i][j]
        return A(self.sx * self.xs[i], side * y, z)
    def Q(self, i, side, j, s, u):
        """Point on cell (i, j) at sub-row s (0..NT) and x fraction u (0 or 1)."""
        v = s / self.NT
        a = self.P(i + u, side, j); b = self.P(i + u, side, j + 1)
        return a + (b - a) * v
    def corners(self, i, side, j, s):
        return self.Q(i, side, j, s, 0), self.Q(i, side, j, s + 1, 0), self.Q(i, side, j, s, 1), self.Q(i, side, j, s + 1, 1)
    def build(self, M, mat="white", cap=True, lower=("cover", GREY_J)):
        n = len(self.xs)
        for i in range(n - 1):
            for side in (-1, 1):
                for j in range(12):
                    m = lower[0] if j < lower[1] else mat
                    for s in range(self.NT):
                        a, b, d, c = self.corners(i, side, j, s)
                        if side < 0: M.quad(m, a, b, c, d)
                        else: M.quad(m, a, d, c, b)
        if cap:     # the flat front of the tip, filled with strips across it rather than a fan from one point
            for j in range(12):
                m = lower[0] if j < lower[1] else mat
                a, b = self.P(0, -1, j), self.P(0, -1, j + 1)
                c, d = self.P(0, 1, j + 1), self.P(0, 1, j)
                if j == 0: M.tri(m, a, b, c)
                elif j == 11: M.tri(m, a, b, d)
                else: M.quad(m, a, b, c, d)
    def pos(self, x, t, side):
        """Point on the faceted surface at station position x and section position t (0 to 12)."""
        xs = self.xs
        x = min(max(x, xs[0]), xs[-1]); t = min(max(t, 0.0), 12.0)
        i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)); j = int(np.clip(np.floor(t), 0, 11))
        u = (x - xs[i]) / (xs[i + 1] - xs[i]); w = (t - j) * self.NT
        s = int(np.clip(np.floor(w), 0, self.NT - 1)); v = w - s
        p00, p01, p10, p11 = self.corners(i, side, j, s)
        if u >= v: return p00 + u * (p10 - p00) + v * (p11 - p10)     # sub-cells are split along p00-p11
        return p00 + v * (p01 - p00) + u * (p11 - p01)
    def at(self, x, t, side):
        """Point and outward normal. The normal comes from the surface around the point, not from one facet, so decal
        pieces on neighbouring facets meet without a crack."""
        p = self.pos(x, t, side)
        ex, et = 0.06, 0.15
        dx = self.pos(x + ex, t, side) - self.pos(x - ex, t, side)
        dt = self.pos(x, t + et, side) - self.pos(x, t - et, side)
        nrm = np.cross(dx, dt) * (-side)
        if t >= 11.999: nrm[1] = 0.0     # on the centre line both halves share one normal, so decals meet without a seam
        nrm = nrm / (np.linalg.norm(nrm) + 1e-12)
        return p, nrm
    def decal(self, M, mat, poly, side, off=0.012):
        """poly: outline in (x, t) space. Cut to the sub-cells, each piece laid flat on its facet."""
        xs = self.xs; N = self.NT
        for i in range(len(xs) - 1):
            for j in range(12):
                for s in range(N):
                    t0, t1 = j + s / N, j + (s + 1) / N
                    piece = clip_rect(poly, xs[i], xs[i + 1], t0, t1)
                    if len(piece) < 3: continue
                    idx = earcut.triangulate_float64(np.array(piece, float), np.array([len(piece)], np.uint32))
                    P = []
                    for x, t in piece:
                        p, n = self.at(min(max(x, xs[i]), xs[i + 1]), min(max(t, t0 + 1e-9), t1 - 1e-9), side)
                        P.append(p + n * off)
                    for k in range(0, len(idx), 3):
                        a, b, c = P[idx[k]], P[idx[k + 1]], P[idx[k + 2]]
                        M.tri(mat, a, b, c)

def clip_rect(poly, x0, x1, t0, t1):
    P = list(poly)
    for keep, inter in (
        (lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))),
        (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0]))),
        (lambda p: p[1] >= t0, lambda a, b: (a[0] + (b[0] - a[0]) * (t0 - a[1]) / (b[1] - a[1]), t0)),
        (lambda p: p[1] <= t1, lambda a, b: (a[0] + (b[0] - a[0]) * (t1 - a[1]) / (b[1] - a[1]), t1))):
        out = []
        for k in range(len(P)):
            a, b = P[k], P[(k + 1) % len(P)]
            ka, kb = keep(a), keep(b)
            if ka: out.append(a)
            if ka != kb: out.append(inter(a, b))
        P = out
        if len(P) < 3: return []
    # drop repeated points
    Q = []
    for p in P:
        if not Q or abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1]) > 1e-9: Q.append(p)
    if len(Q) > 2 and abs(Q[0][0] - Q[-1][0]) + abs(Q[0][1] - Q[-1][1]) < 1e-9: Q.pop()
    return Q if len(Q) >= 3 else []

def mesh_half(x):
    """Section of the faceted nose mesh at x: straight between the stations it is built from, so decals sit where the mesh is."""
    xs = NOSE_X
    if x <= xs[0] or x >= xs[-1]: return nose_half(min(max(x, xs[0]), xs[-1]))
    i = int(np.searchsorted(xs, x)) - 1; u = (x - xs[i]) / (xs[i + 1] - xs[i])
    return [(ya + (yb - ya) * u, za + (zb - za) * u) for (ya, za), (yb, zb) in zip(nose_half(xs[i]), nose_half(xs[i + 1]))]

def t_of_z(half, z, j0=1, j1=8):
    """Section position t (0 to 12) of height z on the side of a half section."""
    zz = [half[j][1] for j in range(j0, j1 + 1)]
    return float(np.interp(z, zz, np.arange(j0, j1 + 1)))

def smooth(pts, n=6):
    """Rounded polygon through control points (closed Chaikin corner cutting)."""
    P = [tuple(p) for p in pts]
    for _ in range(2):
        Q = []
        for k in range(len(P)):
            a, b = np.array(P[k]), np.array(P[(k + 1) % len(P)])
            Q += [tuple(0.75 * a + 0.25 * b), tuple(0.25 * a + 0.75 * b)]
        P = Q
    return P

# ---------------- body pieces on the constant section ----------------
def side_band_t(z):
    """t on the body section for a height z on the side."""
    return t_of_z(HB, z, 1, 8)

def _cut(x0, x1, doors):
    """x0 to x1 split round the door openings: (a, b, inside a door)."""
    cuts = [(x0, x1)]
    for da, db in sorted(doors):
        nxt = []
        for a, b in cuts:
            if db <= a or da >= b: nxt.append((a, b)); continue
            if da > a: nxt.append((a, da))
            if db < b: nxt.append((db, b))
        cuts = nxt
    out = [(a, b, False) for a, b in cuts] + [(max(da, x0), min(db, x1), True) for da, db in doors if db > x0 and da < x1]
    return sorted(out)

def _yz(half, j, z):
    (ya, za), (yb, zb) = half[j], half[j + 1]
    return float(np.interp(z, [za, zb], [ya, yb]))

def body_shell(M, x0, x1, windows, half=HB, mat="white", doors=()):
    """Constant-section body from x0 to x1: strips round the section, the flat side wall with window holes,
    blue lines, window reveals and glass. doors: (xa, xb) openings left out of the side wall from DOOR_Z[0] to
    DOOR_Z[1], filled by the door leaves (see door())."""
    z0, z1 = DOOR_Z
    def strip(side, xa, xb, P, Q):
        a, b, c, d = A(xa, side * P[0], P[1]), A(xa, side * Q[0], Q[1]), A(xb, side * Q[0], Q[1]), A(xb, side * P[0], P[1])
        if side < 0: M.quad(mat, a, b, c, d)
        else: M.quad(mat, a, d, c, b)
    for side in (-1, 1):
        for j in range(12):
            (ya, za), (yb, zb) = half[j], half[j + 1]
            if abs(za - FLAT0) < 1e-6 and abs(zb - FLAT1) < 1e-6: continue
            for xa, xb, isdoor in _cut(x0, x1, doors):
                if not isdoor or zb <= z0 or za >= z1:
                    strip(side, xa, xb, (ya, za), (yb, zb)); continue
                if za < z0: strip(side, xa, xb, (ya, za), (_yz(half, j, z0), z0))
                if zb > z1: strip(side, xa, xb, (_yz(half, j, z1), z1), (yb, zb))
        holes = [rrect(a, b, WIN_Z[0], WIN_Z[1], 0.11, seg=1) for a, b in windows]
        for xa, xb, isdoor in _cut(x0, x1, doors):
            if isdoor: continue
            hs = [rrect(a, b, WIN_Z[0], WIN_Z[1], 0.11, seg=1) for a, b in windows if xa < (a + b) / 2 < xb]
            M.holes(mat, [(xa, FLAT0), (xb, FLAT0), (xb, FLAT1), (xa, FLAT1)], hs, lambda u, v, s=side: A(u, s * HALF_W, v))
        y = side * (HALF_W + 0.006)
        for za, zb in (BAND, THIN):
            for xa, xb, isdoor in _cut(x0, x1, doors):
                if not isdoor: M.quad("blue", A(xa, y, za), A(xb, y, za), A(xb, y, zb), A(xa, y, zb))
        for h in holes:
            M.ring_wall("reveal", [A(u, side * HALF_W, v) for u, v in h], [A(u, side * LIN, v) for u, v in h])
            M.fan("glass", [A(u, side * (HALF_W - 0.04), v) for u, v in h])

# door section: the side profile from the bottom of the door to its top
_DJ = [3, 4, 5, 6]
DOOR_PROF = [(_yz(HB, 3, DOOR_Z[0]), DOOR_Z[0])] + [HB[j] for j in (4, 5, 6)] + [(_yz(HB, 6, DOOR_Z[1]), DOOR_Z[1])]
WALL_T = 0.10      # side wall thickness at the door reveals
PLUG = 0.06        # the leaf steps in this far before it slides

def door_slide(xa, xb, windows, x_lo, x_hi, others=()):
    """Way the leaf slides (+1 or -1 along the car): the side where its pocket clears the windows, the other doors
    and the car end; if both are clear, towards the middle of the car."""
    w = xb - xa
    def clash(a, b):
        c = sum(max(0.0, min(b, wb) - max(a, wa)) for wa, wb in list(windows) + list(others))
        return c + max(0.0, x_lo - a) * 10 + max(0.0, b - x_hi) * 10
    lo, hi = clash(xa - w, xa), clash(xb, xb + w)
    if abs(lo - hi) < 1e-9: return 1 if (xa + xb) / 2 < (x_lo + x_hi) / 2 else -1
    return -1 if lo < hi else 1

def door(M, side, xc, w, slide, xoff=0.008):
    """Plug door: the leaf fills the opening flush with the side (white, blue lines, small window); the dark outline,
    reveals, header and sill stay with the body. The leaf steps in PLUG and slides into the side wall."""
    x0, x1 = xc - w / 2, xc + w / 2
    z0, z1 = DOOR_Z
    g = 0.022
    y = side * (HALF_W + xoff)
    for a, b in ((x0 - g, x0), (x1, x1 + g)):
        M.quad("dark", A(a, y, z0), A(b, y, z0), A(b, y, z1), A(a, y, z1))
    for j in (1, 2, 3):      # the outline down the curved lower part of the section
        (ya, za), (yb, zb) = HB[j], HB[j + 1]
        if zb <= z0 + 1e-6: continue
        za2 = max(za, z0); ya2 = float(np.interp(za2, [za, zb], [ya, yb]))
        for a, b in ((x0 - g, x0), (x1, x1 + g)):
            M.quad("dark", A(a, side * (ya2 + xoff), za2), A(b, side * (ya2 + xoff), za2), A(b, side * (yb + xoff), zb), A(a, side * (yb + xoff), zb))
    # reveals at both sides, the header and the sill
    for xe in (x0, x1):
        for (ya, za), (yb, zb) in zip(DOOR_PROF, DOOR_PROF[1:]):
            M.quad("reveal", A(xe, side * ya, za), A(xe, side * yb, zb), A(xe, side * (yb - WALL_T), zb), A(xe, side * (ya - WALL_T), za))
    yt, yb_ = DOOR_PROF[-1][0], DOOR_PROF[0][0]
    M.quad("reveal", A(x0, side * yt, z1), A(x1, side * yt, z1), A(x1, side * (yt - WALL_T), z1), A(x0, side * (yt - WALL_T), z1))
    M.quad("floor", A(x0, side * yb_, z0), A(x1, side * yb_, z0), A(x1, side * (yb_ - WALL_T), z0), A(x0, side * (yb_ - WALL_T), z0))
    M.quad("floor", A(x0, side * (yb_ - WALL_T), z0), A(x1, side * (yb_ - WALL_T), z0), A(x1, side * (yb_ - WALL_T), FLOOR), A(x0, side * (yb_ - WALL_T), FLOOR))
    with K.leaf(M, side, x0, x1, slide, group=("door", side, round(xc, 3)), y=HALF_W, plug=PLUG, zc=(z0 + z1) / 2):
        for (ya, za), (yb, zb) in zip(DOOR_PROF, DOOR_PROF[1:]):
            a, b, c, d = A(x0, side * ya, za), A(x0, side * yb, zb), A(x1, side * yb, zb), A(x1, side * ya, za)
            if side < 0: M.quad("white", a, b, c, d)
            else: M.quad("white", a, d, c, b)
        yy = side * (HALF_W + 0.006)
        for za, zb in (BAND, THIN):
            M.quad("blue", A(x0, yy, za), A(x1, yy, za), A(x1, yy, zb), A(x0, yy, zb))
        M.quad("dark", A(x0, y, z1 - g), A(x1, y, z1 - g), A(x1, y, z1), A(x0, y, z1))
        wx0, wx1 = xc - 0.11, xc + 0.11
        M.quad("screen", A(wx0, y, DOOR_WIN[0]), A(wx1, y, DOOR_WIN[0]), A(wx1, y, DOOR_WIN[1]), A(wx0, y, DOOR_WIN[1]))

def vestibule(M, doors, x_lo, x_hi, rooms):
    """Plain vestibule behind each pair of doors (floor, flat ceiling, end panels) so the open doorway shows an
    inside. rooms: x ranges already fitted out by interior(); the vestibule stops at them."""
    yi = DOOR_PROF[-1][0] - WALL_T
    yf = DOOR_PROF[0][0] - WALL_T
    for xc, w in doors:
        a, b = max(x_lo, xc - w / 2 - 0.25), min(x_hi, xc + w / 2 + 0.25)
        ends = [a, b]
        for ra, rb in rooms:
            assert rb <= xc - w / 2 or ra >= xc + w / 2, ("door inside the saloon", xc)
            if ra < b and rb > a:
                if ra >= xc: b = min(b, ra); ends[1] = None
                else: a = max(a, rb); ends[0] = None
        M.quad("floor", A(a, -yf, FLOOR), A(b, -yf, FLOOR), A(b, yf, FLOOR), A(a, yf, FLOOR))
        M.quad("ceiling", A(a, -yi, DOOR_Z[1]), A(a, yi, DOOR_Z[1]), A(b, yi, DOOR_Z[1]), A(b, -yi, DOOR_Z[1]))
        for xe in ends:
            if xe is None: continue
            M.quad("lining", A(xe, -LIN, FLOOR), A(xe, LIN, FLOOR), A(xe, LIN, DOOR_Z[1]), A(xe, -LIN, DOOR_Z[1]))

def passenger_doors(M, doors, windows, x_lo, x_hi, rooms):
    """doors: (centre, width) of each pair of doors (one on each side, at the same place)."""
    spans = [(xc - w / 2, xc + w / 2) for xc, w in doors]
    for xc, w in doors:
        xa, xb = xc - w / 2, xc + w / 2
        slide = door_slide(xa, xb, windows, x_lo, x_hi, [sp for sp in spans if sp != (xa, xb)])
        for side in (-1, 1): door(M, side, xc, w, slide)
    vestibule(M, doors, x_lo, x_hi, rooms)

def end_wall(M, xe, sgn, half=HB):
    """Car end: section closed off, with a rubber full-width gangway hood."""
    R = [(-y, z) for y, z in half] + [(y, z) for y, z in reversed(half[1:-1])]
    M.holes("white", R, [], lambda u, v: A(xe, u, v))
    xh = xe + sgn * 0.12
    hood = [(-1.32, 1.02), (1.32, 1.02), (1.48, 1.40), (1.50, 2.90), (1.25, 3.32), (0.0, 3.42), (-1.25, 3.32), (-1.50, 2.90), (-1.48, 1.40)]
    M.holes("rubber", hood, [], lambda u, v: A(xh, u, v))
    M.ring_wall("rubber", [A(xe, u, v) for u, v in hood], [A(xh, u, v) for u, v in hood])

# ---------------- running gear ----------------
WB = 1.25          # half wheelbase (2,500 mm)
WR = 0.43          # wheel radius (860 mm wheels)
def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.55, 0.62), (bc - 0.70, 0.62), (bc - 0.50, 0.50), (bc + 0.50, 0.50), (bc + 0.70, 0.62),
                               (bc + 1.55, 0.62), (bc + 1.55, 0.82), (bc - 1.55, 0.82)], s * 0.98, s * 1.12)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, WR + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR, s * 0.68), rim(WR, s * 0.805))   # 1,435 mm gauge: back to back 1,360 mm, 125 mm wide
            M.fan("wheel", rim(WR, s * 0.805))
            M.fan("wheel", rim(WR + 0.03, s * 0.68))
            M.box("dark", wx - 0.18, wx + 0.18, s * 0.92, s * 1.18, 0.32, 0.56)
        M.box("rubber", bc - 0.30, bc + 0.30, s * 0.85, s * 1.25, 0.82, 0.95, faces="top")
    M.box("bogie", bc - 0.30, bc + 0.30, -0.98, 0.98, 0.52, 0.72)
    for wx in (bc - WB, bc + WB):
        M.prism("wheel", "y", wx, WR, 0.09, -0.98, 0.98, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.45, bc + side * 0.95, -0.50, 0.50, 0.30, 0.60)

def _strip(M, mat, x0, x1, prof):
    """Strips along x through a profile given bottom to top on the +y side, mirrored to both sides."""
    for side in (-1, 1):
        for (ya, za), (yb, zb) in zip(prof, prof[1:]):
            a, b, c, d = A(x0, side * ya, za), A(x0, side * yb, zb), A(x1, side * yb, zb), A(x1, side * ya, za)
            if side < 0: M.quad(mat, a, b, c, d)
            else: M.quad(mat, a, d, c, b)

WELL = [(1.47, 0.32), (1.52, 0.45), (1.575, 0.73)]   # skirt over a bogie: stops 0.32 m above the rail, open underneath
def skirt(M, x0, x1, bcs):
    """Grey skirt the whole length of the car, flush with the body below the white/grey line at 0.73 m.
    It closes underneath between the bogies and stays open over each bogie so the wheels show below it."""
    cuts = sorted([v for bc in bcs for v in (bc - 1.75, bc + 1.75)] + [x0, x1])
    cuts = [min(max(v, x0), x1) for v in cuts]
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-3: continue
        well = any(bc - 1.75 - 1e-6 <= (a + b) / 2 <= bc + 1.75 + 1e-6 for bc in bcs)
        if well:
            _strip(M, "cover", a, b, WELL)
            M.quad("under", A(a, -1.55, 0.715), A(b, -1.55, 0.715), A(b, 1.55, 0.715), A(a, 1.55, 0.715))
        else:
            _strip(M, "under", a, b, [SKIRT[0], SKIRT[1]])
            _strip(M, "cover", a, b, SKIRT[1:])
            for xe in (a, b):      # closing faces where the skirt meets a bogie opening or the car end
                R = [(-1.575, 0.73), (-1.52, 0.45), (-1.40, 0.24), (0.0, 0.20), (1.40, 0.24), (1.52, 0.45), (1.575, 0.73)]
                M.holes("under", R, [], lambda u, v, xe=xe: A(xe, u, v))

# ---------------- interior ----------------
CEIL = [(LIN, 2.72), (1.42, 3.06), (0.95, 3.24), (0.0, 3.30)]
def interior(M, x0, x1, windows, rows, green=False, pitch=1.04):
    M.quad("carpet" if green else "floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    C = [(-y, z) for y, z in CEIL] + [(y, z) for y, z in reversed(CEIL[:-1])]
    for (ya, za), (yb, zb) in zip(C, C[1:]):
        M.quad("ceiling", A(x0, ya, za), A(x1, ya, za), A(x1, yb, zb), A(x0, yb, zb))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.2, s * 0.55, 3.27), A(x1 - 0.2, s * 0.55, 3.27), A(x1 - 0.2, s * 0.85, 3.235), A(x0 + 0.2, s * 0.85, 3.235))
        holes = [rrect(a, b, WIN_Z[0], WIN_Z[1], 0.11, seg=1) for a, b in windows if a > x0 and b < x1]
        M.holes("lining", [(x0, FLOOR), (x1, FLOOR), (x1, 2.72), (x0, 2.72)], holes, lambda u, v, s=s: A(u, s * LIN, v))
    for xe in (x0, x1):
        R = [(-LIN, FLOOR), (LIN, FLOOR), (LIN, 2.72), (1.42, 3.06), (0.95, 3.24), (0.0, 3.30), (-0.95, 3.24), (-1.42, 3.06), (-LIN, 2.72)]
        M.holes("lining", R, [], lambda u, v, xe=xe: A(xe, u, v))
    blocks = [(-1.45, -0.35), (0.35, 1.45)] if green else [(-1.52, -0.08), (0.48, 1.52)]
    for k in range(rows):
        xr = x0 + 0.25 + k * pitch
        if xr + pitch > x1 + 0.05: break
        for y0, y1 in blocks:
            mat = "seatg" if green else "seat"
            M.box(mat, xr, xr + 0.62, y0, y1, FLOOR, FLOOR + 0.45, faces="top")
            M.box(mat, xr + 0.55, xr + 0.72, y0, y1, FLOOR + 0.45, FLOOR + 1.12, faces="top")

# ---------------- cars ----------------
CAB_LEN = 27.35
MID_LEN = 25.0
BODY_GAP = 0.25          # coupler face to body end
PITCH = 1.04
WW = 0.50                # standard window width
WWG = 0.64               # Green car window width

def wins(x0, n, pitch=PITCH, w=WW):
    return [(x0 + k * pitch - w / 2, x0 + k * pitch + w / 2) for k in range(n)]

LAMP_DX = 0.30   # headlamps 0.7 to 1.5 m behind the tip, as on the N700 drawing
LAMP_DT = -1.3   # and lower on the section, about 1.3 m above the rail and 1.05 m out from the centre line
def LTS(t): return 6.85 + LAMP_DT + (t - 6.85) * 0.6   # lens 40% narrower across the section
def build_cab(lamps, rows, cab_doors=True):
    """lamps 'head' or 'tail'. rows: seat rows (one window each). Nose at x = 0."""
    M = Mesh()
    xs = NOSE_X
    S = Surface(xs, nose_half)
    S.build(M)
    # windscreen on the cab canopy
    for side in (-1, 1):
        S.decal(M, "screen", smooth([(3.90, 12.4), (3.92, 11.70), (4.05, 11.10), (4.30, 10.75), (4.80, 10.55), (5.40, 10.55), (5.85, 10.70), (6.02, 11.20), (6.05, 12.4)]), side)   # 3.9 to 6.0 m (N700 drawing)
    # headlamps (N700S): a larger lens, pointed at the front, on the nose edge, with two round lamps inside it
    lit = "head" if lamps == "head" else "headoff"
    for side in (-1, 1):
        # lens placed by height on the section, at the N700 drawing's lamp: 0.7 to 1.5 m behind the tip, 1.23 to 1.43 m high
        def lt(x, z): return t_of_z(mesh_half(x), z, 1, 8)
        lens = [(0.70, 1.31), (0.85, 1.26), (1.10, 1.235), (1.35, 1.225), (1.50, 1.25), (1.49, 1.32), (1.36, 1.37), (1.10, 1.38), (0.86, 1.36)]
        S.decal(M, "screen", smooth([(x, lt(x, z)) for x, z in lens]), side, off=0.012)
        for xc, zc in ((1.33, 1.28), (1.18, 1.32)):      # the two round lamps at the wide rear end of the lens
            ring = [(xc + 0.065 * np.cos(a), lt(xc, zc + 0.03 * np.sin(a))) for a in np.radians(np.arange(0, 360, 45))]
            S.decal(M, lit, ring, side, off=0.02)
        if lamps == "tail":
            S.decal(M, "tail", smooth([(x, lt(x, z)) for x, z in [(0.80, 1.36), (0.95, 1.30), (1.05, 1.33), (0.95, 1.39)]]), side, off=0.026)
    # Tokaido blue on the nose
    for side in (-1, 1):
        def tz(x, z): return t_of_z(mesh_half(x), z)
        # The thick line runs on over both doors and narrows to a point 5.8 m behind the tip, under the back of the
        # windscreen, as on the Series N700 side drawing (measured 14 December); the thin line stops at the front passenger door
        XS = [7.96, 7.6, 7.2, 6.8, 6.4, 6.0]
        XE = 5.80
        def zc(x): return 1.855 - (1.855 - 1.835) * (7.96 - x) / (7.96 - XE)   # just below the wing crease, along it
        def hz(x): return 0.07 * (x - XE) / (7.96 - XE)
        up = [(x, tz(x, zc(x) + hz(x))) for x in XS]; lo = [(x, tz(x, zc(x) - hz(x))) for x in XS]
        # vertices every 0.1 m, so the line keeps its height across the faceted nose
        def zc2(x): return zc(x) if x < 7.96 else 1.855
        def hz2(x): return hz(x) if x < 7.96 else 0.07
        BX = [float(v) for v in np.round(np.arange(8.6, XE + 0.05, -0.1), 3)]
        band = [(x, tz(x, zc2(x) + hz2(x))) for x in BX] + [(XE, tz(XE, zc(XE)))] + [(x, tz(x, zc2(x) - hz2(x))) for x in BX[::-1]]
        S.decal(M, "blue", band, side)
        TX = [8.95]
        thin = [(x, tz(x, THIN[1])) for x in TX] + [(8.70, tz(8.70, 1.68)), (8.40, tz(8.40, 1.70))] + [(x, tz(x, THIN[0])) for x in TX[::-1]]
        S.decal(M, "blue", thin, side)
        # behind 8.6 m (8.95 m for the thin line) the lines are on the flat side wall: drawn as strips on it, so they
        # stay straight where the nose blends into the body
        for (xa, xb), (za, zb) in (((8.6, NOSE_LEN), BAND), ((8.95, NOSE_LEN), THIN)):
            yw = 1.68 + 0.012
            a, b, c, d = A(xa, side * yw, za), A(xa, side * yw, zb), A(xb, side * yw, zb), A(xb, side * yw, za)
            if side < 0: M.quad("blue", a, b, c, d)
            else: M.quad("blue", a, d, c, b)
        # crew door and the front passenger door, both in the tapering part of the nose
        if cab_doors:
            for xc, w, dz, wz in ((CREW_X, 0.58, (1.20, 2.94), (2.15, 2.76)), (PASS_X, 0.76, DOOR_Z, DOOR_WIN)):
                x0, x1 = xc - w / 2, xc + w / 2
                g = 0.022
                # each corner takes its own section position, so the outline stays straight on the tapering side
                for xa, xb in ((x0 - g, x0), (x1, x1 + g)):
                    S.decal(M, "dark", [(xa, tz(xa, dz[0])), (xb, tz(xb, dz[0])), (xb, tz(xb, dz[1])), (xa, tz(xa, dz[1]))], side, off=0.016)
                S.decal(M, "dark", [(x0, tz(x0, dz[1] - 0.03)), (x1, tz(x1, dz[1] - 0.03)), (x1, tz(x1, dz[1])), (x0, tz(x0, dz[1]))], side, off=0.016)
                xa, xb = xc - 0.10, xc + 0.10
                S.decal(M, "screen", [(xa, tz(xa, wz[0])), (xb, tz(xb, wz[0])), (xb, tz(xb, wz[1])), (xa, tz(xa, wz[1]))], side, off=0.016)
    # body behind the nose
    x0 = NOSE_LEN; x1 = CAB_LEN - BODY_GAP
    win = wins(10.60, rows, 1.023)
    rear_door = 10.60 + (rows - 1) * 1.023 + 1.15
    body_shell(M, x0, x1, win, doors=[(rear_door - 0.38, rear_door + 0.38)])
    passenger_doors(M, [(rear_door, 0.76)], win, x0, x1, [(10.0, rear_door - 0.55)])
    end_wall(M, x1, 1)
    interior(M, 10.0, rear_door - 0.55, win, rows, pitch=1.023)
    # cab interior seen through the doors is not modelled; a dark bulkhead closes the saloon at the front
    bcs = (6.10, 6.10 + 17.5)
    for bc in bcs: bogie(M, bc, False)
    skirt(M, SKIRT_END, x1, [bc for bc in bcs if bc + 1.75 > SKIRT_END])
    # front skirt underside and coupler cover line
    return M, rear_door

def build_mid(rows, green=False, doors=2, toilet=0.0, pantos=()):
    """Intermediate car, x = 0 to 25.0. rows: seat rows; toilet: length of the toilet block at the far end."""
    M = Mesh()
    x0, x1 = BODY_GAP, MID_LEN - BODY_GAP
    pitch = 1.16 if green else PITCH
    w = WWG if green else WW
    d0 = x0 + 0.95
    w0 = d0 + 0.95
    win = wins(w0 + pitch / 2 - 0.1, rows, pitch, w)
    last = win[-1][1] if win else w0
    d1 = min(x1 - 0.95, last + 0.75) if toilet == 0 else last + 0.80
    door_list = [d0, d1] if doors == 2 else [d1]
    body_shell(M, x0, x1, win, doors=[(d - 0.38, d + 0.38) for d in door_list])
    passenger_doors(M, [(d, 0.76) for d in door_list], win, x0, x1, [(w0 - 0.45, last + 0.30)])
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    interior(M, w0 - 0.45, last + 0.30, win, rows, green=green, pitch=pitch)
    bcs = (3.75, MID_LEN - 3.75)
    for bc in bcs: bogie(M, bc, True)
    skirt(M, x0, x1, bcs)
    for px in pantos:
        panto(M, px, raised=True)
        for s in (-1, 1):   # side shields beside the pantograph
            M.quad("white", A(px - 1.3, s * 1.18, 3.56), A(px + 1.3, s * 1.18, 3.56), A(px + 1.1, s * 1.12, 3.98), A(px - 1.1, s * 1.12, 3.98))
    return M

def build_mid_layout(car, green=False, pantos=(), wide=()):
    """Intermediate car laid out from K.Y.Chung's 16-car side drawing (n700_layout16.json):
    door centres and window spans in metres from the car-1 end. wide: door centres that are 1.0 m wide."""
    L = LAYOUT[str(car)]
    M = Mesh()
    x0, x1 = BODY_GAP, MID_LEN - BODY_GAP
    pitch = 1.16 if green else PITCH
    win = [(a, b) for a, b, h in L["wins"]]
    main = [(a, b) for a, b, h in L["wins"] if h >= 25 and (b - a) > (0.58 if green else 0.45)]
    dl = [(d, 1.00 if any(abs(d - w) < 0.05 for w in wide) else 0.76) for d in L["doors"]]
    body_shell(M, x0, x1, win, doors=[(d - w / 2, d + w / 2) for d, w in dl])
    passenger_doors(M, dl, win, x0, x1, [(main[0][0] - 0.30, main[-1][1] + 0.30)])
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    interior(M, main[0][0] - 0.30, main[-1][1] + 0.30, win, len(main), green=green, pitch=pitch)
    bcs = (3.75, MID_LEN - 3.75)
    for bc in bcs: bogie(M, bc, True)
    skirt(M, x0, x1, bcs)
    for px in pantos:
        panto(M, px, raised=True)
        for s in (-1, 1):   # pantograph fairing beside the pantograph
            M.quad("white", A(px - 3.2, s * 1.18, 3.56), A(px + 3.2, s * 1.18, 3.56), A(px + 2.5, s * 1.12, 3.98), A(px - 2.5, s * 1.12, 3.98))
    return M

LAYOUT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "n700_layout16.json")))

# J set: car 1 (Hakata end) leads with headlamps on, car 16 (Tokyo end) at the rear, turned round, tail lamps on.
FORMATION = [
    ("car01_743", lambda: build_cab("head", 13)[0], False, CAB_LEN),
    ("car02_747", lambda: build_mid_layout(2), False, MID_LEN),
    ("car03_746_500", lambda: build_mid_layout(3), False, MID_LEN),
    ("car04_745", lambda: build_mid_layout(4), False, MID_LEN),
    ("car05_745_300", lambda: build_mid_layout(5, pantos=(MID_LEN - 6.7,)), False, MID_LEN),
    ("car06_746", lambda: build_mid_layout(6), False, MID_LEN),
    ("car07_747_400", lambda: build_mid_layout(7, wide=(21.775,)), False, MID_LEN),
    ("car08_735", lambda: build_mid_layout(8, green=True), False, MID_LEN),
    ("car09_736", lambda: build_mid_layout(9, green=True), False, MID_LEN),
    ("car10_737", lambda: build_mid_layout(10, green=True), False, MID_LEN),
    ("car11_746_700", lambda: build_mid_layout(11, wide=(21.753,)), False, MID_LEN),
    ("car12_745_600", lambda: build_mid_layout(12, pantos=(6.7,)), False, MID_LEN),
    ("car13_745_500", lambda: build_mid_layout(13), False, MID_LEN),
    ("car14_746_200", lambda: build_mid_layout(14), False, MID_LEN),
    ("car15_747_500", lambda: build_mid_layout(15), False, MID_LEN),
    ("car16_744", lambda: build_cab("tail", 15)[0], True, CAB_LEN),
]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []; tot = 0
    for name, fn, flip, ln in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name, generator="JP Trains low poly builder (N700S)")
        tot += n
        man.append(dict(file=name, flip=flip, gap=0.0, length=round(ln, 3))); print(name, n, "tris")
    print("total", tot)
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
