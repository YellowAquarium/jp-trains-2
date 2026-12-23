"""JR West 223 series, simplified low poly: one generator for the 223-0 (Hanwa line, Kansai Airport and Kishuji
rapids), the 223-2500 (Hanwa line), the 223-2000 (Kyoto, Kobe and Biwako lines, Special Rapid), the 223-1000 (Kobe
and Kyoto lines), the 223-5000 (Marine Liner) and the 223-5500 (Fukuchiyama area) sets.
One .glb per car plus formation.json.
usage: python jrw223_lowpoly.py OUTDIR VARIANT   (VARIANT: 0, 2500, 2000, 1000, 5000 or 5500)

Built with the shared low poly kit at the same detail level as the JR East sets:
- the 2.95 m stainless body (all three), three 1.30 m double doors a side, two air conditioning units on every car;
- the 223 cab: a face that is upright below the windscreens and leans back above them into a rounded roof cap,
  with large rounded corners in plan that the windscreens wrap round; a through door in the middle with the
  destination display above it; rectangular lamp housings low down either side; the anti-fall plates standing out
  at both corners; a silver ledge under the face, the dark under-front with the coupler, and the skirt blocks;
- the side layouts: the 223-0 has a band of four windows between the doors with a small window either side, and two
  small windows at each car end (Tomix drawings); the 223-2500 and 223-2000 have one long band of windows between
  the doors and one window at each car end (Tomix drawing of the MoHa 223-2500, the user's photos);
- the liveries: 223-0 and 223-2500 silver with the blue band under the windows (two blues for the gradation); 223-2000
  silver with brown round the windows, and white, brown, blue and beige bands under them, carried across the cab
  front, where the beige fills the panel round the lamps;
- the 223-1000, 223-5000 and 223-5500: an upright front (XFZ_UP) with the Kobe side livery carried straight across it,
  the long window bands split into four windows; the 1000 with its lamps in a row under the blue line and tail lamp
  slots under a ledge bar, the 5000 and 5500 with a gangway frame round the through door, a door plate, one lamp
  housing a side and no anti-fall plates on the 5000; the 5500 adds two orange lines on the through and crew doors.
In the models x = 0 is the front of the car; car 1 leads the set and the last car is turned round.
"""
import sys, json
import numpy as np
import lowpoly_kit as K

# ---------- body section ----------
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
# 2.95 m over the body (JR West, Wikipedia); roof crest 3.62 m; the side tucks in below the floor line to a sill at 0.95 m
HALF223 = _smooth_arc([(1.40, 0.95), (1.43, 1.05), (1.462, 1.30), (1.475, 1.55), (1.475, 3.10), (1.468, 3.22), (1.44, 3.32),
                       (1.36, 3.42), (1.12, 3.51), (0.70, 3.585), (0.35, 3.612), (0.0, 3.62)], i0=5, sub=2)
SILL = 0.95
K.HALF[:] = HALF223
K.PROF[:] = K.loop(HALF223)
K.HZ = np.array([z for _, z in HALF223[:5]]); K.HY = np.array([y for y, _ in HALF223[:5]])
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, loop, loft, pw, FLOOR, END0, END1, door, end_wall, lining,
                         shell_interior, screen, under, roof_gear, panto, write_glb, side_strip)
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "cabgl":   dict(c=(16, 22, 28), metal=0.3, rough=0.05, alpha=0.82),
    "cabint":  dict(c=(58, 60, 64), metal=0.0, rough=0.8),      # dark cab interior, so the windscreen reads as even glass
    "glass":   dict(c=(40, 52, 54), metal=0.2, rough=0.05, alpha=0.55),
    "frame":   dict(c=(172, 175, 180), metal=0.55, rough=0.35),
    "coupler": dict(c=(112, 112, 114), metal=0.5, rough=0.45),
    "lamphouse": dict(c=(20, 20, 22), metal=0.2, rough=0.3),
    "flap":    dict(c=(52, 54, 58), metal=0.05, rough=0.8),     # anti-fall covers: rubber front edge
    "flap2":   dict(c=(172, 175, 180), metal=0.55, rough=0.35),  # and the silver plate behind it
    "headoff": dict(c=(226, 228, 228), metal=0.3, rough=0.2),
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "seat":    dict(c=(58, 74, 140), metal=0.0, rough=0.85),
})

def hy(z): return float(np.interp(z, [p[1] for p in HALF223], [p[0] for p in HALF223]))

# ---------- the three sets ----------
# side layouts, x from the front of the car (x = 0 coupler face, 20 m over the couplers)
# "0": Tomix side drawings of the 223-0 cars (KuMoHa 223-0, SaHa 223-100, MoHa 223-0, KuHa 222-0), true scale
# "big": Tomix drawing of the MoHa 223-2500 (middle cars), the cab cars from the user's 223-2000 photos
CREW, CREW_H = 1.32, 0.27
NOSE = 1.00
LAYOUT = {
    "0": dict(
        cab_doors=[3.00, 10.00, 17.07],
        cab_wins=[(4.03, 4.58, []), (4.77, 8.24, [0.25, 0.5, 0.75]), (8.42, 8.95, []),
                  (11.10, 11.60, []), (11.79, 15.26, [0.25, 0.5, 0.75]), (15.44, 15.99, [])],
        cab_end=[(18.12, 18.65, []), (18.80, 19.49, [])],
        mid_doors=[3.10, 10.00, 16.90],
        mid_wins=[(0.72, 1.36, []), (1.42, 1.98, []), (4.12, 4.69, []), (4.85, 8.27, [0.25, 0.5, 0.75]), (8.44, 8.98, []),
                  (11.02, 11.56, []), (11.73, 15.15, [0.25, 0.5, 0.75]), (15.31, 15.88, []), (18.02, 18.58, []), (18.64, 19.28, [])]),
    "big": dict(
        cab_doors=[3.00, 10.00, 16.95],
        cab_wins=[(4.40, 8.56, [0.2, 0.4, 0.6, 0.8]), (11.45, 15.55, [0.2, 0.4, 0.6, 0.8])],
        cab_end=[(18.42, 19.42, [])],
        mid_doors=[3.07, 10.00, 16.93],
        mid_wins=[(0.58, 1.58, []), (4.45, 8.56, [0.2, 0.4, 0.6, 0.8]), (11.45, 15.55, [0.2, 0.4, 0.6, 0.8]), (18.42, 19.42, [])]),
}
# 223-1000, 223-5000 and 223-5500: the "big" openings, with each window band in four sashes (photos of sets W3, P5,
# 5007 and F8; the 5000's side windows are the 1000's drop-window type, Japanese Wikipedia)
def _sashes(wins, n=4, gap=0.12):
    out = []
    for a, b, m in wins:
        if b - a < 3: out.append((a, b, m)); continue
        w = (b - a - (n - 1) * gap) / n
        out += [(a + i * (w + gap), a + i * (w + gap) + w, []) for i in range(n)]
    return out
LAYOUT["sash"] = {k: (_sashes(v) if k.endswith("wins") else v) for k, v in LAYOUT["big"].items()}
WIN = (1.88, 2.83)                 # side windows, 0.95 m high (JR West, jrrollingstock)
CABWIN = (1.95, 2.83)              # window in the crew door
PANTO_X = 16.9                     # Tomix drawings: pantograph at the inner end of the KuMoHa and MoHa

CUR_CAB = False
CAB_ORIG = False     # 223-0: original front as built (user's photo): no anti-fall plates, single round headlamps, low skirt

LIVERY = {
    # 223-0 / 223-2500 (Hanwa): strato blue band under the windows, a gradation shown as two blues; also on the door leaves
    "hanwa": dict(side=[(1.34, 1.56, "w223_blue"), (1.56, 1.74, "w223_blue2")], leaf=[(1.34, 1.56, "w223_blue"), (1.56, 1.74, "w223_blue2")],
                  surround=None, front=[], cols={"w223_blue": (34, 52, 156), "w223_blue2": (112, 132, 208),
                  # dotted fade of the original 223-0 band, shown as three steps towards the silver body (user's photo)
                  "w223_blue_f0": (46, 64, 162), "w223_blue_f1": (62, 80, 170), "w223_blue_f2": (100, 114, 182), "w223_blue_f3": (140, 148, 190),
                  "w223_blue2_f0": (120, 138, 207), "w223_blue2_f1": (130, 146, 206), "w223_blue2_f2": (150, 160, 200), "w223_blue2_f3": (168, 174, 196)}),
    # 223-2000 (Kyoto/Kobe): brown round the windows; white, brown, blue and beige bands under them (user's V8 photo)
    "kobe": dict(side=[(1.52, 1.64, "w223_beige"), (1.64, 1.674, "w223_blue"), (1.674, 1.71, "w223_brown"), (1.71, 1.80, "w223_white")],
                 leaf=[(1.52, 1.64, "w223_beige"), (1.64, 1.674, "w223_blue"), (1.674, 1.71, "w223_brown"), (1.71, 1.80, "w223_white")],
                 surround=(1.81, 2.91, "w223_window"), wrap=True,
                 front=[(1.15, 1.64, "w223_beige"), (1.64, 1.67, "w223_blue"), (1.67, 1.77, "w223_brown"), (1.77, 1.80, "w223_white")],
                 cols={"w223_beige": (196, 178, 138), "w223_blue": (52, 102, 196), "w223_brown": (112, 80, 60),
                       "w223_white": (236, 233, 224), "w223_window": (88, 70, 60)}),
}
# 223-1000, 223-5000, 223-5500: the Kobe side livery, carried straight across the upright front and round its corners:
# the white, brown and blue lines under the windscreens and the beige band under them, silver below (photos of W3,
# 5007 and 5508, the user's Tomix model)
LIVERY["kobe_up"] = dict(LIVERY["kobe"], front=list(LIVERY["kobe"]["side"]), corner="front")
# 223-5500: the same, plus two thin orange lines across the through door and the crew doors (photos of kumoha 5508
# and set F10)
LIVERY["kobe_up_o"] = dict(LIVERY["kobe_up"], cols=dict(LIVERY["kobe"]["cols"], w223_orange=(224, 128, 48)),
                           orange=[(1.50, 1.525), (1.535, 1.56)])

VARIANTS = {
    # 4-car HE set (HE401 to HE409, Tomix): KuMoHa 223-0 leads, SaHa 223-100, MoHa 223-0, KuHa 222-0 (toilet)
    "0": dict(name="223-0", layout="0", livery="hanwa", seats="2+1",
              cars=[("kumoha223_0", "kumoha", dict(pantos=[PANTO_X])),
                    ("saha223_100", "mid", dict(ctype="T")),
                    ("moha223_0", "mid", dict(ctype="M", pantos=[PANTO_X])),
                    ("kuha222_0", "kuha", dict(toilet=True))]),
    # 4-car set of 223-2500 cars (jrrollingstock): KuMoHa 223-2500, SaHa 223-2500, MoHa 223-2500, KuHa 222-2500 (toilet)
    "2500": dict(name="223-2500", layout="big", livery="hanwa", seats="2+2",
                 cars=[("kumoha223_2500", "kumoha", dict(pantos=[PANTO_X])),
                       ("saha223_2500", "mid", dict(ctype="T")),
                       ("moha223_2500", "mid", dict(ctype="M", pantos=[PANTO_X])),
                       ("kuha222_2500", "kuha", dict(toilet=True))]),
    # 8-car W set (Wikipedia) and 4-car V set (user's model set photo), run as a 12-car Special Rapid
    "2000": dict(name="223-2000", layout="big", livery="kobe", seats="2+2",
                 cars=[("kuha222_2000", "kuha", dict(toilet=True)),
                       ("moha223_2000", "mid", dict(ctype="M", pantos=[PANTO_X])),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("moha222_2000", "mid", dict(ctype="M", pantos=[PANTO_X])),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("kumoha223_2000", "kumoha", dict(pantos=[PANTO_X], flip=True)),
                       ("kumoha223_2000", "kumoha", dict(pantos=[PANTO_X], gap=0.0)),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("moha223_2000", "mid", dict(ctype="M", pantos=[PANTO_X])),
                       ("kuha222_2000", "kuha", dict(toilet=True, flip=True))]),
    # 8-car W set (Wikipedia: KuHa 222, MoHa 223, SaHa, SaHa, MoHa 223, SaHa, SaHa, KuMoHa 223); upright front with the
    # emergency through door, the lamps in a row and the tail lamps on the ledge, anti-fall plates (photo of set W3)
    "1000": dict(name="223-1000", layout="sash", livery="kobe_up", seats="2+2", cab="1000",
                 cars=[("kuha222_1000", "kuha", dict(toilet=True)),
                       # turned round so its pantograph sits at the end next to the KuHa (user's Tomix picture, camera-fitted)
                       ("moha223_1000", "mid", dict(ctype="M", pantos=[PANTO_X], flip=True)),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("moha223_1000", "mid", dict(ctype="M", pantos=[PANTO_X])),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("kumoha223_1000", "kumoha", dict(pantos=[PANTO_X], flip=True))]),
    # 2-car P set for the Marine Liner (Wikipedia: KuMoHa 223-5000 and KuHa 222-5000); upright front with a gangway
    # (bellows frame round the through door), lamps and tail lamps together in each housing, no anti-fall plates
    "5000": dict(name="223-5000", layout="sash", livery="kobe_up", seats="2+2", cab="5000",
                 cars=[("kumoha223_5000", "kumoha", dict(pantos=[PANTO_X])),
                       ("kuha222_5000", "kuha", dict(toilet=True, flip=True))]),
    # 2-car F set (Wikipedia: KuMoHa 223-5500 and KuHa 222-5500), the 5000's front (photos of kumoha 5508 and set F10)
    "5500": dict(name="223-5500", layout="sash", livery="kobe_up_o", seats="2+2", cab="5500",
                 cars=[("kumoha223_5500", "kumoha", dict(pantos=[PANTO_X])),
                       ("kuha222_5500", "kuha", dict(toilet=True, flip=True))]),
}

# ---------- cab front ----------
# face position along the car (x) by height: under-front recessed, silver ledge, upright face up to the windscreen
# bottom, windscreen leaning back, rounded roof cap (user's V8 and W15 photos, Tomix 223-0 drawing)
WS0, WS1 = 1.91, 3.40               # windscreen bottom and top (W15 head-on photo, coupler 0.88 m as scale check)
XFZ = [(0.95, 0.50), (1.00, 0.43), (1.06, 0.385), (1.15, 0.335), (1.30, 0.308), (1.45, 0.288), (1.58, 0.275), (WS0, 0.275), (2.35, 0.28),
       (2.50, 0.29), (3.00, 0.34), (WS1, 0.385), (3.46, 0.40), (3.51, 0.43), (3.555, 0.47), (3.59, 0.55), (3.612, 0.66),
       (3.62, 0.78)]
# seen side-on the face is a forward-pointing wedge: the windscreen rakes back as one straight line from the nose at
# 2.35 m up to the roof (read off the Tomix side photo at 115 px to the metre: 0.29 m at 2.5 m, 0.34 m at 3.0 m,
# 0.385 m at 3.4 m); the face stays upright down to lamp height, then the body curves back under (user's sketch and
# photo of cars 2020 and 3001)
# 223-1000, 5000 and 5500: the face stands upright from the lamps to the top of the windscreens, then rolls over into
# the roof (photos of sets W3, P5 and F8 laid over renders from fitted cameras; Japanese Wikipedia: the 5000's front
# glass is upright); the lower nose curls under as on the other 223s
XFZ_UP = [(0.95, 0.48), (1.00, 0.40), (1.06, 0.335), (1.15, 0.30), (1.30, 0.29), (1.93, 0.285), (3.30, 0.285), (3.40, 0.29),
          (3.46, 0.305), (3.51, 0.33), (3.555, 0.375), (3.59, 0.45), (3.612, 0.55), (3.62, 0.68)]
CAB = None       # None: the 223-0 / 2500 / 2000 cab; "1000", "5000" or "5500": the upright cab
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
KPLAN = 0.045                        # gentle curve of the face across its width (x += KPLAN * u^2)
RCORNER = 0.52                       # plan corner: starts this far in from the body side
def xcorner(z): return min(float(np.interp(z, [1.80, 2.10, 3.30, 3.62], [0.50, 0.60, 0.60, 0.32])), NOSE - 0.03 - xf(z))   # top corners stay round (Tomix POINT 2)   # how far back the corner reaches the side
NSEG = 10
DOOR_U, DOOR_TOP = 0.37, 3.06        # through door (W15 photo: 0.73 m wide, to 3.06 m)
GANG_U = 0.48                         # 223-5000/5500: outer edge of the gangway frame (head-on A02 photo)
DWIN_U, DWIN0, DWIN1 = 0.28, 1.97, 2.93
DISP = (0.32, 3.09, 3.36)            # destination display above the door
GIN = 0.43                           # inner edge of the windscreens
LAMP = (0.58, 1.06, 1.27, 1.52)      # lamp housing: u from, u to, z from, z to (W15 photo)

def hb(z): return hy(z)
def rcorner(z): return float(np.interp(z, [1.80, 2.10], [RCORNER, 0.64]))   # wider wrap round the windscreen (Tomix POINT 2)
def uflat(z): return max(0.0, hb(z) - rcorner(z))
def face_heights(livery):
    Z = set(round(z, 5) for z in [z for _, z in HALF223] + [p[0] for p in XFZ] +
            [WS0, WS1, DOOR_TOP, DWIN0, DWIN1, DISP[1], DISP[2], LAMP[2], LAMP[3], 1.33, 1.52, 1.53] +
            [WS0 + GLASS_R * f for f in (0.05, 0.15, 0.3, 0.5, 0.75, 1.0)] +
            ([round(1.15 + 0.37 * (k + 1) / NSEG, 4) for k in range(NSEG)] if LIVERY[livery].get("wrap") else []) +
            ([round(1.77 - 0.06 * (k + 1) / NSEG, 4) for k in range(NSEG)] if LIVERY[livery].get("wrap") and not LIVERY[livery].get("corner") else []) +
            [b for a in LIVERY[livery]["front"] + LIVERY[livery]["side"] for b in a[:2]])
    return sorted(z for z in Z if SILL - 1e-9 <= z <= 3.62 + 1e-9)
UCOLS = [0.0, DWIN_U, DOOR_U, GIN, LAMP[0], 0.80, 0.90, LAMP[1]]
UCOLS_ORIG = sorted(set(UCOLS + [0.62, 0.68, 0.74, 0.85, 0.95, 1.00]))     # 223-0: finer columns for the glass sweep
def ucols(): return UCOLS_ORIG if CAB_ORIG else UCOLS

def _face_row(z):
    """points of one half row (u >= 0), from the centre line round the corner to x = NOSE on the body side, as
    (x, u, z) with a tag per segment: 'f' flat face, 'c' corner, 's' side"""
    H = hb(z); U1 = uflat(z)
    pts = []; tags = []
    for u in ucols():
        uu = min(u, U1)
        pts.append(np.array((xf(z) + KPLAN * uu * uu, uu, z)))
    tags += ["f"] * (len(ucols()) - 1)
    x1 = xf(z) + KPLAN * U1 * U1
    P0 = np.array((x1, U1, z)); C = np.array((x1, H, z)); E = np.array((xf(z) + xcorner(z), H, z))
    if H - U1 < 1e-6: C = P0.copy(); E = np.array((max(xf(z) + xcorner(z), x1), U1, z))
    for t in np.linspace(0, 1, NSEG + 1)[1:]:
        pts.append((1 - t) ** 2 * P0 + 2 * (1 - t) * t * C + t * t * E)
    tags += ["c"] * NSEG
    pts.append(np.array((NOSE, H, z))); tags.append("s")
    return pts, tags

GLASS_R = 0.40     # all 223 fronts: the lower outer corner of each side windscreen is a large round corner (user's photo)

def face_row(z):
    pts, tags = _face_row(z)
    if WS0 - 1e-9 <= z <= WS0 + GLASS_R + 1e-9:
        # the glass's lower edge runs level, then rounds up smoothly into the pane's outer edge at the end of the
        # corner: rows in this band are lifted onto that arc, so the glass starts on it (no steps, no dip)
        base, _ = _face_row(WS0)
        j0 = len(ucols()) - 1; jE = j0 + NSEG
        d = [0.0]
        for j in range(1, len(base)):
            d.append(d[-1] + float(np.hypot(base[j][0] - base[j - 1][0], base[j][1] - base[j - 1][1])))
        js = next(j for j in range(len(base)) if base[j][1] >= 0.62 - 1e-9)
        for j in range(js + 1, jE + 1):
            sp = min(1.0, (d[j] - d[js]) / (d[jE] - d[js]))
            rise = GLASS_R * (1.0 - np.sqrt(max(0.0, 1.0 - sp * sp)))
            ze = max(z, WS0 + rise)
            if ze > z + 1e-6: pts[j] = _face_row(ze)[0][j]
    return pts, tags

def quad_nd(M, m, a, b, c, d):
    for t in ((a, b, c), (a, c, d)):
        if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-10: M.tri(m, *t)

def face_colour(u, z, tag, k, livery):
    """material of the face quad whose centre is at (u, z); tag/k: segment kind and index within the corner"""
    L = LIVERY[livery]
    if z < 1.06: return "stain"      # the lower nose curls under in silver
    if z < 1.15: return "frame"
    if z > WS1: return "roof" if z > 3.56 else "stain"
    if z > WS0:
        if tag == "s": return "stain"
        if tag == "c":
            return "cabgl"
        if u < DOOR_U:
            if u < DWIN_U and DWIN0 < z < DWIN1: return "cabgl"
            return "black"
        if u < GIN: return "black"
        return "cabgl"
    bands = L["front"] if tag == "f" else (L["side"] if L.get("wrap") else [])
    if tag == "c" and L.get("corner") == "front":
        bands = L["front"]
    elif tag == "c" and L.get("wrap"):     # the deep front panel narrows round the corner into the side band (V8 photo)
        f0 = L["front"][0]; s0 = L["side"][0]
        bands = [(f0[0] + (s0[0] - f0[0]) * (k + 1) / NSEG, s0[1], s0[2])] + list(L["side"][1:])
    for z0, z1, m in bands:
        if z0 <= z <= z1: return m
    return "stain"

def corner_colour(z, t, livery):
    """223-2000 (wrap livery): colour on the cab corner at height z, a fraction t of the way round it. Every band edge
    runs smoothly from its height on the front to its height on the side (the deep beige panel narrowing to the side
    band, the front's brown band thinning to the side's brown line), so the edges are straight lines across the corner
    rather than steps (W15 and V8 photos)"""
    L = LIVERY[livery]
    if z < 1.06: return "stain"
    if z < 1.15: return "frame"
    for (f0, f1, m), (s0, s1, _) in zip(L["front"], L["side"]):
        if f0 + (s0 - f0) * t <= z <= f1 + (s1 - f1) * t: return m
    return "stain"

def build_face(M, livery):
    Z = face_heights(livery)
    rows = []
    for z in Z:
        pts, tags = face_row(z)
        rows.append((pts, tags))
    def mir(p): return np.array((p[0], -p[1], p[2]))
    for (ra, tg), (rb, _) in zip(rows, rows[1:]):
        zc = (ra[0][2] + rb[0][2]) / 2
        kc = 0
        for j in range(len(ra) - 1):
            tag = tg[j]; k = kc if tag == "c" else 0
            if tag == "c": kc += 1
            uc = (ra[j][1] + ra[j + 1][1] + rb[j][1] + rb[j + 1][1]) / 4
            m = face_colour(uc, zc, tag, k, livery)
            smooth = (tag == "c" and LIVERY[livery].get("wrap") and not LIVERY[livery].get("corner") and zc < WS0)
            for f in (lambda p: A(p[0], -p[1], p[2]), lambda p: A(p[0], p[1], p[2])):   # y = -u (right half), then left
                a, b, c, d = f(ra[j]), f(ra[j + 1]), f(rb[j + 1]), f(rb[j])
                if smooth:     # colour each triangle on its own, so band edges follow the diagonal (no staircase)
                    # split along the edge's own diagonal: rising edges (the beige panel's lower edge) run from the
                    # inner bottom corner to the outer top one, falling edges (the brown band's top) the other way
                    falling = 1.70 < zc < 1.78
                    tris = (((a, b, d), 1 / 3), ((b, c, d), 2 / 3)) if falling else (((a, b, c), 2 / 3), ((a, c, d), 1 / 3))
                    for tri, fr in tris:
                        zt = sum(p[2] for p in tri) / 3
                        mt = corner_colour(zt, (k + fr) / NSEG, livery)
                        if np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])) > 1e-10: M.tri(mt, *tri)
                else:
                    quad_nd(M, m, a, b, c, d)
    # underside of the nose at the sill: closes the face to the body
    pts, _ = rows[0]
    outline = [(p[0], -p[1]) for p in pts] + [(p[0], p[1]) for p in reversed(pts[1:])]
    outline = [q for i, q in enumerate(outline) if i == 0 or np.hypot(q[0] - outline[i - 1][0], q[1] - outline[i - 1][1]) > 1e-6]
    M.holes("dark", outline, [], lambda u, v: A(u, v, SILL))
    return rows

def build_cab(M, lights, livery):
    build_face(M, livery)
    P = lambda u, z, e=0.0: A(xf(z) + KPLAN * u * u - e, -u, z)     # point on the face, e metres in front of it
    kz = [p[0] for p in XFZ]
    def decal(m, poly, e):
        # cut into narrow upright strips as well as at the profile heights, so each piece follows the face's curve
        # across its width (a wide flat piece would sink into the face in the middle and leave a gap or a sliver)
        poly = K.insert_z(list(poly), kz)
        zs = [None] + kz + [None]
        for z0, z1 in zip(zs, zs[1:]):
            piece = K.clipz(poly, z0, z1)
            if len(piece) < 3: continue
            us = [p[0] for p in piece]; du = max(us) - min(us)
            n = max(1, int(np.ceil(du / 0.06))) if KPLAN * (du / 2) ** 2 > 0.3 * e else 1    # only where it would sink
            cuts = list(np.linspace(min(us), max(us), n + 1))
            for a0, a1 in zip(cuts, cuts[1:]):
                sw = K.clipz([(v, u) for u, v in piece], a0 - 1e-9 if a0 == cuts[0] else a0, a1 + 1e-9 if a1 == cuts[-1] else a1)
                strip = [(u, v) for v, u in sw]
                strip = [q for i, q in enumerate(strip) if i == 0 or np.hypot(q[0] - strip[i - 1][0], q[1] - strip[i - 1][1]) > 1e-7]
                if len(strip) >= 3: M.holes(m, strip, [], lambda u, v: P(u, v, e))
    # through door: silver frame outline and the gap lines; window frame
    for sg in (-1, 1):
        decal("frame", [(sg * DOOR_U, 1.15), (sg * (DOOR_U + 0.035), 1.15), (sg * (DOOR_U + 0.035), DOOR_TOP), (sg * DOOR_U, DOOR_TOP)][::sg], 0.006)
    decal("frame", [(-DOOR_U - 0.035, DOOR_TOP), (DOOR_U + 0.035, DOOR_TOP), (DOOR_U + 0.035, DOOR_TOP + 0.03), (-DOOR_U - 0.035, DOOR_TOP + 0.03)], 0.006)
    for sg in (-1, 1):
        decal("dark", [(sg * DWIN_U, DWIN0), (sg * (DWIN_U + 0.03), DWIN0), (sg * (DWIN_U + 0.03), DWIN1), (sg * DWIN_U, DWIN1)][::sg], 0.004)
    decal("dark", [(-DWIN_U - 0.03, DWIN1), (DWIN_U + 0.03, DWIN1), (DWIN_U + 0.03, DWIN1 + 0.03), (-DWIN_U - 0.03, DWIN1 + 0.03)], 0.004)
    decal("dark", [(-DWIN_U - 0.03, DWIN0 - 0.03), (DWIN_U + 0.03, DWIN0 - 0.03), (DWIN_U + 0.03, DWIN0), (-DWIN_U - 0.03, DWIN0)], 0.004)
    M.box("frame", P(0.0, 1.62, 0.02)[0] - 0.01, P(0.0, 1.62, 0.02)[0] + 0.005, -0.18, 0.18, 1.80, 1.83)        # handle bar
    # destination display above the door
    dsp = (DISP[0], 3.15, 3.37) if CAB else DISP    # upright cabs: the sign sits higher (photos of 5007 and W3, camera-fitted)
    decal("lcd", rect(-dsp[0], dsp[0], dsp[1], dsp[2]), 0.004)
    decal("led_o", rect(-dsp[0] + 0.04, dsp[0] - 0.04, dsp[1] + 0.06, dsp[2] - 0.06), 0.006)
    # lamp housings with two lamps each, the tail lamps along the bottom of the housing (2022 photo)
    # renewed 223-0 and 223-2500 (photo of HE413, Tomix POINT 2 drawing): a small pair of lamps out by the corners,
    # 1.45 m up (lined up on the drawing overlay); the 223-2000 keeps the wide housings of the W15 photo
    if CAB_ORIG:      # single large round headlamp low in each corner, tail lamp on the bumper (user's photo, fitted camera)
        for sg in (-1, 1):
            ring = [(sg * (1.00 + 0.165 * np.cos(t)), 1.42 + 0.165 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
            if sg < 0: ring = ring[::-1]
            decal("lamphouse", ring, 0.014)
            rr = K.insert_z(list(ring), kz)
            M.ring_wall("lamphouse", [P(u, v, 0.014) for u, v in rr], [P(u, v, -0.02) for u, v in rr])
            lit = "head" if lights == "head" else "headoff"
            pts = [(sg * (1.00 + 0.13 * np.cos(t)), 1.42 + 0.13 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)]
            decal(lit, pts if sg > 0 else pts[::-1], 0.02)
            tl = "tail" if lights == "tail" else "tailoff"
            tp = [(sg * 0.52, 1.085), (sg * 0.78, 1.085), (sg * 0.78, 1.125), (sg * 0.52, 1.125)]
            decal(tl, tp if sg > 0 else tp[::-1], 0.012)
    if CAB in ("5000", "5500"):    # one housing a side: two head lamps over a red tail lamp strip (photos of 5007 and 5508)
        for sg in (-1, 1):
            u0, u1, z0, z1 = 0.57, 1.09, 1.215, 1.50      # camera-fitted 5007 and 5508 photos and the head-on A02 photo
            hp = rrect(u0, u1, z0, z1, 0.06) if sg > 0 else [(-u, v) for u, v in reversed(rrect(u0, u1, z0, z1, 0.06))]
            decal("lamphouse", hp, 0.012)
            hp = K.insert_z(list(hp), kz)
            M.ring_wall("lamphouse", [P(u, v, 0.012) for u, v in hp], [P(u, v, -0.02) for u, v in hp])
            for uc in (0.72, 0.94):
                lit = "head" if lights == "head" else "headoff"
                pts = [(sg * (uc + 0.075 * np.cos(t)), 1.41 + 0.065 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
                decal(lit, pts if sg > 0 else pts[::-1], 0.016)
            tl = "tail" if lights == "tail" else "tailoff"
            tp = [(sg * 0.63, 1.25), (sg * 1.03, 1.25), (sg * 1.03, 1.29), (sg * 0.63, 1.29)]
            decal(tl, tp if sg > 0 else tp[::-1], 0.016)
    if CAB == "1000":    # a dark band a side holding two separate lamps; the tail lamps are slots in the ledge (photo of W3)
        for sg in (-1, 1):
            u0, u1, z0, z1 = 0.54, 1.12, 1.36, 1.54      # W3 photo and the Tomix model, cameras fitted on the face and the side
            hp = rrect(u0, u1, z0, z1, 0.05) if sg > 0 else [(-u, v) for u, v in reversed(rrect(u0, u1, z0, z1, 0.05))]
            decal("lamphouse", hp, 0.012)
            hp = K.insert_z(list(hp), kz)
            M.ring_wall("lamphouse", [P(u, v, 0.012) for u, v in hp], [P(u, v, -0.02) for u, v in hp])
            for uc in (0.69, 0.91):
                lit = "head" if lights == "head" else "headoff"
                lp = rrect(uc - 0.11, uc + 0.11, 1.385, 1.515, 0.05)
                decal(lit, lp if sg > 0 else [(-u, v) for u, v in reversed(lp)], 0.016)
            tl = "tail" if lights == "tail" else "tailoff"
            sl = rrect(0.60, 0.94, 1.10, 1.20, 0.04)      # the slot under the ledge bar, with the tail lamp in it
            decal("lamphouse", sl if sg > 0 else [(-u, v) for u, v in reversed(sl)], 0.008)
            tp = rrect(0.63, 0.91, 1.125, 1.175, 0.02)
            decal(tl, tp if sg > 0 else [(-u, v) for u, v in reversed(tp)], 0.012)
        decal("frame", [(-0.94, 1.225), (0.94, 1.225), (0.94, 1.275), (-0.94, 1.275)], 0.010)    # the ledge bar, to where the corner starts
    renewed = livery == "hanwa"
    lamp, ucs, zc, rl = (((0.80, 1.16, 1.33, 1.53), (0.905, 1.055), 1.445, 0.055) if renewed else
                         (LAMP, (0.72, 0.90), 1.425, 0.062))
    for sg in ((-1, 1) if not CAB_ORIG and not CAB else ()):
        u0, u1, z0, z1 = lamp
        eh = 0.014 if renewed else 0.012        # out by the corner the face curves away, so stand a little proud
        hp = rrect(u0, u1, z0, z1, 0.05) if sg > 0 else [(-u, v) for u, v in reversed(rrect(u0, u1, z0, z1, 0.05))]
        decal("lamphouse", hp, eh)
        hp = K.insert_z(list(hp), kz)
        M.ring_wall("lamphouse", [P(u, v, eh) for u, v in hp], [P(u, v, -0.02) for u, v in hp])   # closes the slit where the face curves away
        for uc in ucs:
            lit = "head" if lights == "head" else "headoff"
            pts = [(sg * (uc + rl * np.cos(t)), zc + rl * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)]
            if sg < 0: pts = pts[::-1]
            decal(lit, pts, eh + 0.004)
        tl = "tail" if lights == "tail" else "tailoff"
        tz = z0 + 0.025
        tp = [(sg * u0 + sg * 0.06, tz), (sg * u1 - sg * 0.06, tz), (sg * u1 - sg * 0.06, tz + 0.03), (sg * u0 + sg * 0.06, tz + 0.03)]
        decal(tl, tp if sg > 0 else tp[::-1], eh + 0.004)
    # wipers parked across the bottom of each windscreen, pivot low on the outer side (W15 photo)
    for sg in (-1, 1):
        M.bar("dark", P(sg * 1.10, 1.98, 0.03), P(sg * 0.62, 2.50, 0.03), 0.03, 0.015)
    # anti-fall covers at both corners (fitted from 2015): flat rubber flaps, rectangular with rounded corners in side
    # view, standing forward of the face along the body side and curving in with the taper of the lower body
    # (user's photo of the 223-2000 model; height and reach from the V8 and W15 photos)
    # (the 223-5500 has them too by 2025, photo of set F10; the 223-5000 still has none, photo of 5002 in 2021)
    for sg in ((-1, 1) if not CAB_ORIG and CAB != "5000" else ()):
        side_flap(M, sg)
    if CAB in ("5000", "5500"):    # gangway: a raised stainless frame round the through door, for the bellows
        for sg in (-1, 1):
            xa = xf(2.0) - 0.06
            M.box("frame", xa, xa + 0.07, sg * (DOOR_U + 0.035), sg * GANG_U, 1.15, DOOR_TOP + 0.05)
        M.box("frame", xf(3.1) - 0.06, xf(3.1) + 0.01, -GANG_U, GANG_U, DOOR_TOP - 0.02, DOOR_TOP + 0.05)
        # raised stainless plate on the lower part of the through door (photos of 5007 and 5508)
        M.box("frame", xf(1.4) - 0.035, xf(1.4) + 0.01, -0.30, 0.30, 1.24, 1.45)
        for z0, z1 in LIVERY[livery].get("orange", ()):      # 223-5500: two thin orange lines across the door
            decal("w223_orange", [(-DOOR_U + 0.01, z0), (DOOR_U - 0.01, z0), (DOOR_U - 0.01, z1), (-DOOR_U + 0.01, z1)], 0.010)
    # under the front: dark frame, coupler, electric coupler box, hoses
    if CAB_ORIG: M.box("dark", 0.80, 1.05, -1.20, 1.20, 0.60, SILL)     # recessed, so the gear reads as open (user's photo)
    elif CAB in ("5000", "5500"):     # kept behind the curved skirt's ends, which lean back to 0.553 m at this height
        M.box("black", 0.60, 0.85, -1.20, 1.20, 0.66, SILL)
    else: M.box("black", 0.55, 0.85, -1.25, 1.25, 0.66, SILL)
    M.box("coupler", 0.00, 0.22, -0.15, 0.15, 0.74, 1.00)
    M.box("dark", 0.22, 0.55, -0.07, 0.07, 0.82, 0.92, faces="top")
    M.box("coupler", 0.20, 0.50, -0.17, 0.17, 0.42, 0.70)
    for sg in (-1, 1):
        M.box("dark", 0.12, 0.30, sg * 0.20, sg * 0.26, 0.72, 0.88)
    # skirt: one smooth silver plate either side of the coupler, from just under the ledge down to the lip, its
    # bottom angled back, with a low raised panel on each half (HE413 and W15 photos, Tomix side photo)
    if CAB_ORIG:
        orig_skirt(M)
        return
    if CAB in ("5000", "5500"):
        gang_skirt(M)
        return
    for sg in (-1, 1):
        sk = [(0.33, 0.95 if not CAB_ORIG else 0.62), (1.22, 0.95 if not CAB_ORIG else 0.62), (1.22, 0.30), (0.33, 0.30)]
        if sg < 0: sk = [(-u, v) for u, v in reversed(sk)]
        loft(M, "frame", sk, pw([(0.30, 0.57), (0.95, 0.50)]), lambda z: 0.84, s=-1, kinks=())
        if CAB_ORIG: continue          # original skirt: a low plate only, the coupler and gear open above it
        pn = [(0.68, 0.52), (1.12, 0.52), (1.12, 0.90), (0.68, 0.90)]
        if sg < 0: pn = [(-u, v) for u, v in reversed(pn)]
        loft(M, "frame", pn, pw([(0.52, 0.524), (0.90, 0.483)]), lambda z: 0.70, s=-1, kinks=())
    lip = [(-1.26, 0.20), (1.26, 0.20), (1.30, 0.30), (-1.30, 0.30)]
    loft(M, "frame", lip, pw([(0.20, 0.61), (0.30, 0.57)]), lambda z: 0.84, s=-1, kinks=())
    for sg in (-1, 1):
        sp = ([(0.50, 0.95), (0.95, 0.95), (0.95, 0.30), (0.72, 0.22), (0.60, 0.30)] if not CAB_ORIG else
              [(0.55, 0.62), (0.95, 0.62), (0.95, 0.30), (0.72, 0.22), (0.60, 0.30)])
        M.extrude_xz("frame", sp, sg * 1.22, sg * 1.31)

def orig_skirt(M, z0=0.26, z1=0.56, t=0.06):
    """original 223-0 skirt: one low silver plate right across the front, rounding back into the sides in plan,
    leaning back a little at the top (user's photo)"""
    def ring(r, lean, z):      # plan line of the plate: corner arcs of radius r centred 0.92 m back, 0.92 m out
        L = [A(0.92 + lean - r * np.cos(a), -(0.92 + r * np.sin(a)), z) for a in np.linspace(0.5 * np.pi, 0.0, 6)]
        R = [A(0.92 + lean - r * np.cos(a), (0.92 + r * np.sin(a)), z) for a in np.linspace(0.0, 0.5 * np.pi, 6)]
        return L + R
    R0, R1 = 0.34, 0.34 - t
    lo_o, hi_o = ring(R0, 0.0, z0), ring(R0, 0.04, z1)
    lo_i, hi_i = ring(R1, 0.0, z0), ring(R1, 0.04, z1)
    for a_, b_ in ((lo_o, hi_o), (hi_i, lo_i), (hi_o, hi_i), (lo_i, lo_o)):
        for i in range(len(a_) - 1):
            M.quad("frame", a_[i], a_[i + 1], b_[i + 1], b_[i])
    for i in (0, len(lo_o) - 1):
        M.quad("frame", lo_o[i], hi_o[i], hi_i[i], lo_i[i])

FLAP = (0.00, 0.68, 1.24, 2.37, 0.12)     # x front, x back (inside the corner), z bottom, z top, corner radius;
                                          # about 0.4 m showing ahead of the corner (Tomix side photo, 115 px to the metre)
def flap_u(z): return min(1.40, hy(z) - 0.075)
def corner_x(u, z):
    """x of the cab face/corner surface at (u, z), read off the face row"""
    pts, _ = face_row(z)
    us = [p[1] for p in pts]; xs = [p[0] for p in pts]
    for i in range(len(us) - 1):
        if us[i] <= u <= us[i + 1] and us[i + 1] > us[i]:
            f = (u - us[i]) / (us[i + 1] - us[i]); return xs[i] + f * (xs[i + 1] - xs[i])
    return xs[-1]

def gang_skirt(M):
    """223-5000/5500 skirt: the same plates either side of the coupler, but the bottom edge is one smooth curve, lowest
    in the middle and rising towards the ends (photos of 5508 and 5007, camera-fitted: about 0.17 m above the rail in
    the middle and 0.32 m at the ends)"""
    zb = lambda u: 0.17 + 0.15 * (u / 1.26) ** 2            # bottom of the lip
    us = list(np.linspace(-1.26, 1.26, 15))
    lip = [(u, zb(u)) for u in us] + [(u, zb(u) + 0.10) for u in reversed(us)]
    loft(M, "frame", lip, pw([(0.15, 0.62), (0.45, 0.555)]), lambda z: 0.84, s=-1, kinks=())
    for sg in (-1, 1):
        ub = [0.33 + (1.22 - 0.33) * i / 6 for i in range(7)]
        sk = [(0.33, 0.95), (1.22, 0.95)] + [(u, zb(u) + 0.10) for u in reversed(ub)]
        if sg < 0: sk = [(-u, v) for u, v in reversed(sk)]
        loft(M, "frame", sk, pw([(0.25, 0.565), (0.30, 0.57), (0.95, 0.50)]), lambda z: 0.84, s=-1, kinks=())
        pn = [(0.68, 0.56), (1.12, 0.56), (1.12, 0.90), (0.68, 0.90)]
        if sg < 0: pn = [(-u, v) for u, v in reversed(pn)]
        loft(M, "frame", pn, pw([(0.56, 0.521), (0.90, 0.483)]), lambda z: 0.70, s=-1, kinks=())
        sp = [(0.50, 0.95), (0.95, 0.95), (0.95, 0.42), (0.72, 0.34), (0.60, 0.40)]     # the skirt's ends, turning back
        M.extrude_xz("frame", sp, sg * 1.22, sg * 1.31)

def side_flap(M, sg, t=0.07):
    x0, x1, z0, z1, r = FLAP
    # front edge straight with rounded corners; the back edge follows the cab corner so the plate meets the body
    arc = lambda cx, cz, a0, a1: [(cx + r * np.cos(a), cz + r * np.sin(a)) for a in np.linspace(a0, a1, 4)]
    back = [(corner_x(flap_u(z), z) + 0.03, z) for z in np.linspace(z1, z0, 12)]
    out = arc(x0 + r, z0 + r, np.pi, 1.5 * np.pi) + back[::-1] + arc(x0 + r, z1 - r, 0.5 * np.pi, np.pi)
    zs = sorted(set([round(z, 4) for z in np.arange(z0, 1.62, 0.06)] + [p[1] for p in HALF223 if z0 < p[1] < z1]))
    out = K.insert_z(out, zs)
    def f(e):
        return lambda x, z: A(x, -sg * (flap_u(z) + e), z)
    cuts = [None] + zs + [None]
    sw = lambda P: [(b, a) for a, b in P]
    XS = x0 + 0.17                     # dark rubber edge in front of this, silver plate behind
    for xa, xb, m in ((None, XS, "flap"), (XS, None, "flap2")):
        part = sw(K.clipz(sw(out), xa, xb))
        part = K.insert_z(part, zs)
        for a, b in zip(cuts, cuts[1:]):
            piece = K.clipz(part, a, b)
            if len(piece) >= 3:
                for e in (t / 2, -t / 2): M.holes(m, piece, [], f(e))
    for i in range(len(out)):
        (xa, za), (xb, zb) = out[i], out[(i + 1) % len(out)]
        m = "flap" if (xa + xb) / 2 < XS else "flap2"
        M.quad(m, f(t / 2)(xa, za), f(t / 2)(xb, zb), f(-t / 2)(xb, zb), f(-t / 2)(xa, za))

def sweep(M, m, path, w, t):
    """continuous strip along a path in an x-z plane: width w across the path in that plane, thickness t across it
    (no gaps at the bends, unlike separate bars)"""
    rings = []
    for i, p in enumerate(path):
        a = path[max(i - 1, 0)]; b = path[min(i + 1, len(path) - 1)]
        d = b - a; d = d / np.linalg.norm(d)
        n = np.array((-d[2], 0.0, d[0]))
        yv = np.array((0.0, 1.0, 0.0))
        rings.append([p + n * w / 2 + yv * t / 2, p - n * w / 2 + yv * t / 2, p - n * w / 2 - yv * t / 2, p + n * w / 2 - yv * t / 2])
    for r0, r1 in zip(rings, rings[1:]): M.ring_wall(m, r0, r1)
    M.fan(m, rings[0]); M.fan(m, rings[-1])

def cab_interior(M, XP=2.02):
    M.quad("cabint", A(0.45, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.45, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("cabint", A(0.75, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.75, y1, z1))
    win, dr = rrect(-1.05, -0.45, 2.05, 2.75, WIN_R), [(-0.35, FLOOR), (0.35, FLOOR), (0.35, 2.95), (-0.35, 2.95)]
    M.holes("cabint", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("cabint", [A(XP, u, v) for u, v in win])     # back window shut off: the bright saloon showed through
    M.holes("cabint", dr, [], lambda u, v: A(XP + 0.02, u, v))     # back door shut, no window to the bright saloon
    for a, b in ((-1.25, -0.45), (0.45, 1.25)):
        M.extrude_xz("desk", [(0.55, FLOOR), (1.05, FLOOR), (1.05, 2.02), (0.85, 2.16), (0.55, 2.12)], a, b)
    M.box("dark", 1.20, 1.55, -1.05, -0.65, FLOOR, 1.62, faces="top")
    M.box("seat", 1.50, 1.58, -1.05, -0.65, 1.62, 2.35)

# ---------- side ----------
def wall(M, s, a, b, wins, livery, mat="stain"):
    """side wall from x = a to b with window bands (x0, x1, mullion fractions); livery bands painted on"""
    L = LIVERY[livery]
    side_strip(M, mat, s, a, b, 1.05, 1.55)
    holes = [rrect(w[0], w[1], WIN[0], WIN[1], WIN_R) for w in wins]
    M.holes(mat, [(a, 1.55), (b, 1.55), (b, 3.10), (a, 3.10)], holes, lambda u, v: A(u, s * FLAT, v))
    for w, h in zip(wins, holes):
        M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        for f in w[2]:
            xm = w[0] + (w[1] - w[0]) * f
            M.quad("reveal", A(xm - 0.03, s * (FLAT - 0.025), WIN[0]), A(xm + 0.03, s * (FLAT - 0.025), WIN[0]),
                   A(xm + 0.03, s * (FLAT - 0.025), WIN[1]), A(xm - 0.03, s * (FLAT - 0.025), WIN[1]))
    for z0, z1, m in L["side"]:
        if CAB_ORIG and CUR_CAB and a < 2.4:      # the blue fade starts as a straight slanted edge behind the crew door
            xs = lambda z: max(a, 1.85 + 0.45 * (z - 1.34) / 0.40)                     # (user's photo)
            zs = [z0] + [float(z) for z in K.HZ if z0 + 1e-6 < z < z1 - 1e-6] + [z1]
            for za, zb in zip(zs, zs[1:]):
                if xs(za) < b and xs(zb) < b:
                    ya, yb = s * (K.oy(za) + 0.005), s * (K.oy(zb) + 0.005)
                    M.quad(m + "_f3", A(xs(za), ya, za), A(b, ya, za), A(b, yb, zb), A(xs(zb), yb, zb))
            continue
        if CAB_ORIG and CUR_CAB and a < 4.0:      # the fade carries on past the first door in two more steps
            x1 = min(b, a + 0.40); x2 = min(b, a + 0.80)
            side_strip(M, m + "_f1", s, a, x1, z0, z1, off=0.005)
            if x2 > x1: side_strip(M, m + "_f0", s, x1, x2, z0, z1, off=0.005)
            if x2 < b: side_strip(M, m, s, x2, b, z0, z1, off=0.005)
            continue
        side_strip(M, m, s, a, b, z0, z1, off=0.005)
    if L["surround"]:      # brown film round the windows, with the windows cut out of it
        z0, z1, m = L["surround"]
        M.holes(m, [(a, z0), (b, z0), (b, z1), (a, z1)], [rrect(w[0] - 0.02, w[1] + 0.02, WIN[0] - 0.02, WIN[1] + 0.02, WIN_R) for w in wins],
                lambda u, v: A(u, s * (FLAT + 0.005), v))

def side_display(M, s, x0, x1, z0=3.00, z1=3.16):
    y = lambda z, e: s * (hy(z) + e)
    M.quad("black", A(x0, y(z0, .007), z0), A(x1, y(z0, .007), z0), A(x1, y(z1, .007), z1), A(x0, y(z1, .007), z1))
    a, b = z0 + 0.03, z1 - 0.03
    M.quad("led_o", A(x0 + .04, y(a, .010), a), A(x1 - .04, y(a, .010), a), A(x1 - .04, y(b, .010), b), A(x0 + .04, y(b, .010), b))

def cross_seats(M, a, b, single_side=None):
    """transverse seat rows (cushion and back) either side of the aisle; single_side: side with one seat (2+1)"""
    n = int((b - a) // 0.91)
    if n < 1: return
    x0 = a + ((b - a) - n * 0.91) / 2
    for i in range(n):
        xa = x0 + i * 0.91
        back_at_low = (i % 2 == 0)
        for s in (-1, 1):
            yi = 0.30 if s != single_side else 0.72
            M.box("seatbase", xa + 0.12, xa + 0.79, s * yi, s * (LIN - 0.02), FLOOR, 1.56, faces="top")
            M.box("seat", xa + 0.12, xa + 0.79, s * yi, s * (LIN - 0.02), 1.56, 1.62, faces="top")
            xb = xa + 0.10 if back_at_low else xa + 0.73
            M.box("seat", xb, xb + 0.08, s * yi, s * (LIN - 0.02), 1.62, 2.28, faces="top")

def build_car(kind, opts, lights, V):
    global CUR_CAB
    M = Mesh(); cab = kind in ("kumoha", "kuha"); CUR_CAB = cab
    lay = LAYOUT[V["layout"]]; livery = V["livery"]; L = LIVERY[livery]
    toilet = opts.get("toilet", False)
    if cab:
        doors = lay["cab_doors"]; wins = list(lay["cab_wins"]) + ([] if toilet else list(lay["cab_end"]))
    else:
        doors = lay["mid_doors"]; wins = list(lay["mid_wins"])
    x_start = NOSE if cab else END0
    # side walls: split between the doors (and the crew door)
    edges = [x_start] + ([CREW - CREW_H - 0.05, CREW + CREW_H + 0.05] if cab else [])
    for d in doors: edges += [d - 0.70, d + 0.70]
    edges += [END1]
    spans = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2) if edges[i + 1] - edges[i] > 1e-3]
    for s in (-1, 1):
        if cab:
            door(M, s, CREW, half=CREW_H, jamb=0.05, single=True, opens=False, leaf_win=CABWIN, wins=[(CREW - CREW_H + 0.07, CREW + CREW_H - 0.07)],
                 leaf_bands=[] if CAB_ORIG else [(z0, z1, m) for z0, z1, m in L["leaf"]])
            for z0, z1 in L.get("orange", ()):       # 223-5500: the orange lines carry on across the crew door
                K.side_strip(M, "w223_orange", s, CREW - CREW_H, CREW + CREW_H, z0, z1, inset=K.DI - 0.006)
        for d in doors:
            fade = "_f2" if (CAB_ORIG and cab and d < 3.5) else ""
            door(M, s, d, leaf_win=WIN, leaf_bands=[(z0, z1, m + fade) for z0, z1, m in L["leaf"]])
        for a, b in spans:
            wall(M, s, a, b, [w for w in wins if w[0] > a and w[1] < b], livery)
        side_display(M, s, 12.80, 13.30) if not cab else side_display(M, s, 12.95, 13.45)
    K.roof_strip(M, x_start, END1, prof=PROF, zroof=3.36)
    M.quad("dark", A(x_start, -hy(SILL), SILL), A(END1, -hy(SILL), SILL), A(END1, hy(SILL), SILL), A(x_start, hy(SILL), SILL))
    for s in (-1, 1):     # the side below the floor line, down to the sill
        M.quad("stain", A(x_start, s * hy(SILL), SILL), A(END1, s * hy(SILL), SILL), A(END1, s * hy(1.05), 1.05), A(x_start, s * hy(1.05), 1.05))
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 2.04 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for w in wins]
    single = -1 if V["seats"] == "2+1" else None
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, doors, [w for w in winlist if w[0] > xi0])
    for a, b in spans:
        a2, b2 = max(a, xi0) + 0.10, b - 0.10
        if b2 - a2 < 0.8: continue
        if cab and toilet and a > doors[-1]:
            M.box("lining", a2, END1 - 0.04, 0.05, LIN - 0.01, FLOOR, 2.40, faces="all")   # toilet room at the inner end
            continue
        cross_seats(M, a2, b2, single)
    if cab:
        build_cab(M, lights, livery); cab_interior(M)
    ctype = {"kumoha": "M", "kuha": "Tc"}.get(kind, opts.get("ctype", "T"))
    under(M, ctype, 0.7 if cab else 0.4)
    roof(M, cab, opts.get("pantos", []))
    return M

AC_HALF = [(1.00, 3.54), (1.00, 3.70), (0.90, 3.82), (0.55, 3.88), (0.0, 3.89)]
def ac_unit(M, a0, a1):
    """low rounded air conditioning shroud with sloped ends, fan grilles on top and louvres along the sides (V8 photo)"""
    prof = loop(AC_HALF)
    def ring(x, k):
        return [A(x, y * (0.80 + 0.20 * k), 3.54 + (z - 3.54) * (0.55 + 0.45 * k)) for y, z in prof]
    R = [ring(a0, 0.0), ring(a0 + 0.22, 1.0), ring(a1 - 0.22, 1.0), ring(a1, 0.0)]
    for r0, r1 in zip(R, R[1:]): M.ring_wall("ac", r0, r1, closed=False)
    M.fan("ac", R[0]); M.fan("ac", R[-1])
    for xc in (a0 + 0.85, a1 - 0.85):
        M.fan("grille", [A(xc + 0.34 * np.cos(t), 0.34 * np.sin(t), 3.895) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    for sg in (-1, 1):
        for xg in np.arange(a0 + 0.45, a1 - 0.45, 0.30):
            M.quad("grille", A(xg, sg * 1.004, 3.58), A(xg + 0.18, sg * 1.004, 3.58), A(xg + 0.18, sg * 1.004, 3.68), A(xg, sg * 1.004, 3.68))

def roof(M, cab, pantos):
    # two air conditioning units on every car (Tomix drawings: about 5.0 to 8.2 m and 11.8 to 15.0 m)
    # the 223-1000 has shorter units (about 2.4 m), set a little closer to the car ends (user's Tomix picture, camera-fitted)
    for ac in (((5.15, 7.55), (12.45, 14.85)) if CAB == "1000" else ((5.0, 8.2), (11.8, 15.0))):
        ac_unit(M, *ac)
    if cab:    # radio aerial and horn cover on the front of the roof (W15 photo, Tomix drawing)
        M.prism("dark", "z", 1.15, 0.0, 0.10, 3.58, 3.80, n=6)
        M.prism("equip2", "z", 2.70, 0.30, 0.03, 3.60, 3.90, n=6)
        M.prism("equip2", "z", 2.70, 0.30, 0.07, 3.60, 3.65, n=6)
    for px in pantos:
        panto(M, px, raised=True)
        M.box("equip2", px - 1.45, px - 1.15, -0.25, 0.25, 3.58, 3.78, faces="top")     # arrester (Tomix drawing)
        M.box("equip2", px + 1.30, px + 1.90, -0.30, 0.30, 3.58, 3.70, faces="top")

if __name__ == "__main__":
    OUT, VAR = sys.argv[1], sys.argv[2]
    CAB_ORIG = VAR == "0"
    V = VARIANTS[VAR]
    CAB = V.get("cab")
    if CAB:
        XFZ[:] = XFZ_UP; WS0, WS1, KPLAN = 1.93, 3.45, 0.03
    MAT.update({k: dict(c=v, metal=0.0, rough=0.45) for k, v in LIVERY[V["livery"]]["cols"].items()})
    if V["livery"] == "kobe":   # tinted, heat-absorbing glass (photos: the 223-2000 windows read dark)
        MAT["glass"] = dict(c=(34, 36, 34), metal=0.2, rough=0.05, alpha=0.70)
    man = []
    n = len(V["cars"])
    for i, (t, kind, opts) in enumerate(V["cars"], 1):
        lights = "head" if i == 1 else ("tail" if i == n else "off")
        fn = f"car{i:02d}_{t}"
        flip = opts.get("flip", i == n)
        print(fn, write_glb(build_car(kind, opts, lights, V), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=flip, gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
