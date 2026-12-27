"""JR West 223 series: one generator for the 223-0 (Hanwa line, Kansai Airport and Kishuji
rapids), the 223-2500 (Hanwa line), the 223-2000 (Kyoto, Kobe and Biwako lines, Special Rapid), the 223-1000 (Kobe
and Kyoto lines), the 223-5000 (Marine Liner) and the 223-5500 (Fukuchiyama area) sets.
One .glb per car plus formation.json, car 1 first. jrw223_textures.py then draws the pictures.
usage: python jrw223_lowpoly.py OUTDIR [VARIANT]   (VARIANT: 0, 2500, 2000, 1000, 5000 or 5500; without it, it is
read from the folder's name, such as 223-2000)

Built with the shared kit:
- the 2.95 m stainless body, three 1.30 m double doors a side, two arched air conditioning units on every car;
- the 223 cab: a face that is upright below the windscreens and leans back above them into a rounded roof cap,
  with large rounded corners in plan that the windscreens wrap round; a through door in the middle with the
  destination display above it; lamp housings low down either side; the anti-fall plates standing out at both
  corners; a silver ledge under the face, the coupler, and the skirt, with open space behind it;
- the side layouts: the 223-0 has a band of four windows between the doors with a small window either side, and two
  small windows at each car end; the later cars have one long band of five windows between the doors and one window
  at each car end (two narrow ones on the 223-1000). The KuHa has its toilet in the right-hand corner of the inner
  end, with a plain wall outside, and a window on the other side;
- the liveries: 223-0 and 223-2500 silver with the blue band under the windows (two blues for the gradation); 223-2000
  silver with brown round the windows, and white, brown, blue and beige bands under them, carried across the cab
  front, where the beige ends above the lamps;
- the 223-1000, 223-5000 and 223-5500: an upright front (XFZ_UP) with the Kobe livery's lines a little lower across it
  and the brown only between windows and doors; the 1000 with its lamps in a row under the blue line and tail lamp
  slots under a ledge bar, the 5000 and 5500 with a gangway frame round the through door, a door plate, one lamp
  housing a side and no anti-fall plates; the 5500 has the plates and two orange lines on the through and crew doors.
In the models x = 0 is the front of the car; car 1 leads the set and the last car is turned round.
"""
import sys, os, re, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texkit"))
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
                         shell_interior, write_glb, side_strip)
import parts
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update(parts.MATS)

MAT.update({
    "cabgl":   dict(c=(16, 22, 28), metal=0.3, rough=0.40, alpha=0.82),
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
    "nose":    dict(MAT["stain"]),                               # the cab shell: silver, on its own material
    "ledge":   dict(c=(172, 175, 180), metal=0.55, rough=0.35),
    "toilet":  dict(c=(226, 224, 216), metal=0.0, rough=0.5),
    "accap":   dict(c=(226, 230, 234), metal=0.0, rough=0.45),
    "horn":    dict(c=(46, 48, 52), metal=0.2, rough=0.6),
})

def hy(z): return float(np.interp(z, [p[1] for p in HALF223], [p[0] for p in HALF223]))

# ---------- the three sets ----------
# side layouts, x from the front of the car (x = 0 coupler face, 20 m over the couplers)
# "0": the 223-0 cars (KuMoHa 223-0, SaHa 223-100, MoHa 223-0, KuHa 222-0)
# "big": the 223-2500 and 223-2000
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
# 223-1000: the long bands of the later cars, with the two narrow windows of the 223-0 at the car ends
_ends = lambda L: [w for w in L if w[1] < 2.2 or w[0] > 17.8]
LAYOUT["1000"] = dict(LAYOUT["big"], cab_end=LAYOUT["0"]["cab_end"],
                      mid_wins=[w for w in LAYOUT["big"]["mid_wins"] if w[1] - w[0] > 3] + _ends(LAYOUT["0"]["mid_wins"]))
# side displays (type of service, destination), x from the left end as you look at either side, and their heights
SIGNS = {"0": ((12.80, 13.28), (13.62, 14.34), 3.01, 3.19), "big": ((12.30, 12.79), (13.08, 13.84), 3.01, 3.22)}
SIGNS["1000"] = SIGNS["big"]
WIN = (1.88, 2.83)                 # side windows, 0.95 m high (JR West, jrrollingstock)
CABWIN = (1.95, 2.83)              # window in the crew door
PANTO_X = 16.95                    # pantograph at the inner end of the KuMoHa and MoHa

CUR_CAB = False
CAB_ORIG = False     # 223-0: original front as built: no anti-fall plates, single round headlamps, low skirt

LIVERY = {
    # 223-0 / 223-2500 (Hanwa): strato blue band under the windows, a gradation shown as two blues; also on the door leaves
    "hanwa": dict(side=[(1.34, 1.48, "w223_blue"), (1.48, 1.74, "w223_blue2")], leaf=[(1.34, 1.48, "w223_blue"), (1.48, 1.74, "w223_blue2")],
                  surround=None, front=[], cols={"w223_blue": (34, 52, 156), "w223_blue2": (112, 132, 208),
                  # dotted fade of the original 223-0 band, shown as three steps towards the silver body
                  "w223_blue_f0": (46, 64, 162), "w223_blue_f1": (62, 80, 170), "w223_blue_f2": (100, 114, 182), "w223_blue_f3": (140, 148, 190),
                  "w223_blue2_f0": (120, 138, 207), "w223_blue2_f1": (130, 146, 206), "w223_blue2_f2": (150, 160, 200), "w223_blue2_f3": (168, 174, 196)}),
    # 223-2000 (Kyoto/Kobe): brown round the windows; white, brown, blue and beige bands under them
    "kobe": dict(side=[(1.41, 1.64, "w223_beige"), (1.64, 1.674, "w223_blue"), (1.674, 1.71, "w223_brown"), (1.71, 1.80, "w223_white")],
                 leaf=[(1.41, 1.64, "w223_beige"), (1.64, 1.674, "w223_blue"), (1.674, 1.71, "w223_brown"), (1.71, 1.80, "w223_white")],
                 surround=(1.81, 2.91, "w223_window"), wrap=True,
                 front=[(1.50, 1.64, "w223_beige"), (1.64, 1.67, "w223_blue"), (1.67, 1.77, "w223_brown"), (1.77, 1.80, "w223_white")],
                 cols={"w223_beige": (196, 178, 138), "w223_blue": (52, 102, 196), "w223_brown": (112, 80, 60),
                       "w223_white": (236, 233, 224), "w223_window": (88, 70, 60)}),
}
# 223-1000, 223-5000, 223-5500: the lines of the Kobe side livery run a little lower across the upright front, with a
# thinner white one and a narrower beige band that ends above the lamps; they rise to the side's heights round the corners
# the brown stands in blocks between windows and doors only
UP_FRONT = lambda z: [(z, 1.64, "w223_beige"), (1.64, 1.685, "w223_blue"), (1.685, 1.73, "w223_brown"), (1.73, 1.765, "w223_white")]
LIVERY["kobe_up"] = dict(LIVERY["kobe"], front=UP_FRONT(1.545), surround=(1.845, 2.875, "w223_window"), blocks=True)
# 223-5500: the same, plus two thin orange lines across the through door and the crew doors
LIVERY["kobe_up_g"] = dict(LIVERY["kobe_up"], front=UP_FRONT(1.515))      # over the lamps of the gangway fronts
LIVERY["kobe_up_o"] = dict(LIVERY["kobe_up_g"], cols=dict(LIVERY["kobe"]["cols"], w223_orange=(224, 128, 48)),
                           orange=[(1.465, 1.485), (1.495, 1.515)], orange_crew=[(1.335, 1.355), (1.365, 1.385)])

# cars from the front of the set. flip: turned round. panto: pantograph at the car's x = 20 end; base: bare pantograph
# base at the other end. post: aerial post on the roof (x). grille: small grille above the side near the cab
MOTOR = dict(ctype="M", pantos=[PANTO_X], base=True)
VARIANTS = {
    # 4-car HE set: KuHa 222-0 (toilet), MoHa 223-0, SaHa 223-100, KuMoHa 223-0
    "0": dict(name="223-0", layout="0", livery="hanwa", seats="2+1",
              cars=[("kuha222_0", "kuha", dict(toilet=True, post=2.7)),
                    ("moha223_0", "mid", dict(MOTOR, flip=True)),
                    ("saha223_100", "mid", dict(ctype="T", flip=True)),
                    ("kumoha223_0", "kumoha", dict(MOTOR, flip=True, post=2.74, grille=True))]),
    # 4-car HE set of 223-2500 cars, with a SaHa of the 223-0 in it
    "2500": dict(name="223-2500", layout="big", livery="hanwa", seats="2+2",
                 cars=[("kuha222_2500", "kuha", dict(toilet=True, post=2.7)),
                       ("moha223_2500", "mid", dict(MOTOR, flip=True)),
                       ("saha223_0", "mid", dict(ctype="T", flip=True, layout="0")),
                       ("kumoha223_2500", "kumoha", dict(MOTOR, flip=True, post=2.74, grille=True))]),
    # 8-car W set and 4-car V set, run as a 12-car Special Rapid; both have the KuHa in front
    "2000": dict(name="223-2000", layout="big", livery="kobe", seats="2+2",
                 cars=[("kuha222_2000", "kuha", dict(toilet=True, post=2.7)),
                       ("moha223_2000", "mid", dict(MOTOR)),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("moha222_2000", "mid", dict(MOTOR)),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("saha223_2000", "mid", dict(ctype="T")),
                       ("kumoha223_2000", "kumoha", dict(MOTOR, flip=True, post=10.0, grille=True)),
                       ("kuha222_2000", "kuha", dict(toilet=True, post=2.7)),
                       ("moha222_2000", "mid", dict(MOTOR, flip=True)),
                       ("saha223_2000", "mid", dict(ctype="T", flip=True)),
                       ("kumoha223_2000", "kumoha", dict(MOTOR, flip=True, post=10.0, grille=True))]),
    # 8-car W set (Wikipedia: KuHa 222, MoHa 223, SaHa, SaHa, MoHa 223, SaHa, SaHa, KuMoHa 223); upright front with the
    # emergency through door, the lamps in a row and the tail lamps on the ledge, anti-fall plates
    "1000": dict(name="223-1000", layout="1000", livery="kobe_up", seats="2+2", cab="1000",
                 cars=[("kuha222_1000", "kuha", dict(toilet=True, post=2.7)),
                       # turned round so its pantograph sits at the end next to the KuHa
                       ("moha223_1000", "mid", dict(MOTOR, flip=True)),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("moha223_1000", "mid", dict(MOTOR)),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("saha223_1000", "mid", dict(ctype="T")),
                       ("kumoha223_1000", "kumoha", dict(MOTOR, flip=True, post=2.7))]),
    # 2-car P set for the Marine Liner (Wikipedia: KuHa 222-5000 and KuMoHa 223-5000); upright front with a gangway
    # (bellows frame round the through door), lamps and tail lamps together in each housing, no anti-fall plates
    "5000": dict(name="223-5000", layout="big", livery="kobe_up_g", seats="2+2", cab="5000",
                 cars=[("kuha222_5000", "kuha", dict(toilet=True)),
                       ("kumoha223_5000", "kumoha", dict(MOTOR, flip=True, grille=True))]),
    # 2-car F set (Wikipedia: KuHa 222-5500 and KuMoHa 223-5500), the 5000's front
    "5500": dict(name="223-5500", layout="big", livery="kobe_up_o", seats="2+2", cab="5500",
                 cars=[("kuha222_5500", "kuha", dict(toilet=True)),
                       ("kumoha223_5500", "kumoha", dict(MOTOR, flip=True, grille=True))]),
}

# ---------- cab front ----------
# face position along the car (x) by height: under-front recessed, silver ledge, upright face up to the windscreen
# bottom, windscreen leaning back, rounded roof cap
WS0, WS1 = 1.91, 3.40               # windscreen bottom and top
XFZ = [(0.95, 0.50), (1.00, 0.43), (1.06, 0.385), (1.15, 0.335), (1.30, 0.308), (1.45, 0.288), (1.58, 0.275), (WS0, 0.275), (2.35, 0.28),
       (2.50, 0.29), (3.00, 0.34), (WS1, 0.385), (3.46, 0.40), (3.51, 0.43), (3.555, 0.47), (3.59, 0.55), (3.612, 0.66),
       (3.62, 0.78)]
# seen side-on the face is a forward-pointing wedge: the windscreen rakes back as one straight line from the nose at
# 2.35 m up to the roof (0.29 m at 2.5 m, 0.34 m at 3.0 m,
# 0.385 m at 3.4 m); the face stays upright down to lamp height, then the body curves back under
# 223-1000, 5000 and 5500: the face stands upright from the lamps to the top of the windscreens, then rolls over into
# the roof (Japanese Wikipedia: the 5000's front
# glass is upright); the lower nose curls under as on the other 223s
XFZ_UP = [(0.95, 0.48), (1.00, 0.40), (1.06, 0.335), (1.15, 0.30), (1.30, 0.29), (1.93, 0.285), (3.30, 0.285), (3.40, 0.29),
          (3.46, 0.305), (3.51, 0.33), (3.555, 0.375), (3.59, 0.45), (3.612, 0.55), (3.62, 0.68)]
CAB = None       # None: the 223-0 / 2500 / 2000 cab; "1000", "5000" or "5500": the upright cab
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
KPLAN = 0.045                        # gentle curve of the face across its width (x += KPLAN * u^2)
RCORNER = 0.52                       # plan corner: starts this far in from the body side
def xcorner(z): return min(float(np.interp(z, [1.80, 2.10, 3.30, 3.62], [0.50, 0.60, 0.60, 0.32])), NOSE - 0.03 - xf(z))   # top corners stay round   # how far back the corner reaches the side
NSEG = 10
DOOR_U, DOOR_TOP = 0.37, 3.06        # through door (0.73 m wide, to 3.06 m)
GANG_U = 0.48                         # 223-5000/5500: outer edge of the gangway frame
DWIN_U, DWIN0, DWIN1 = 0.28, 1.97, 2.93
DISP = (0.32, 3.09, 3.36)            # destination display above the door
GIN = 0.43                           # inner edge of the windscreens
LAMP = (0.58, 1.06, 1.27, 1.52)      # lamp housing: u from, u to, z from, z to

def hb(z): return hy(z)
def rcorner(z): return float(np.interp(z, [1.80, 2.10], [RCORNER, 0.64]))   # wider wrap round the windscreen
def uflat(z): return max(0.0, hb(z) - rcorner(z))
def slopes(livery):
    """(height on the front, height on the side) of the band edges that change height round the corner"""
    L = LIVERY[livery]
    if not L.get("wrap"): return []
    e = [(a[i], b[i]) for a, b in zip(L["front"], L["side"]) for i in (0, 1)]
    return sorted({p for p in e if abs(p[0] - p[1]) > 0.01})
def face_heights(livery):
    Z = set(round(z, 5) for z in [z for _, z in HALF223] + [p[0] for p in XFZ] +
            [WS0, WS1, DOOR_TOP, DWIN0, DWIN1, DISP[1], DISP[2], LAMP[2], LAMP[3], 1.33, 1.52, 1.53] +
            [WS0 + GLASS_R * f for f in (0.05, 0.15, 0.3, 0.5, 0.75, 1.0)] +
            [round(f + (e - f) * (k + 1) / NSEG, 4) for f, e in slopes(livery) for k in range(NSEG)] +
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

GLASS_R = 0.40     # all 223 fronts: the lower outer corner of each side windscreen is a large round corner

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
    if z < 1.06: return "nose"      # the lower nose curls under in silver
    if z < 1.15: return "ledge"
    if z > WS1: return "nose"      # the cap over the windscreens, up to the roof's straight front edge
    if z > WS0:
        if tag == "s": return "nose"
        if tag == "c":
            return "cabgl"
        if u < DOOR_U:
            if u < DWIN_U and DWIN0 < z < DWIN1: return "cabgl"
            return "black"
        if u < GIN: return "black"
        return "cabgl"
    bands = L["front"] if tag == "f" else (L["side"] if L.get("wrap") else [])
    if tag == "c" and L.get("wrap"):     # the front band widens round the corner into the side band
        f0 = L["front"][0]; s0 = L["side"][0]
        bands = [(f0[0] + (s0[0] - f0[0]) * (k + 1) / NSEG, s0[1], s0[2])] + list(L["side"][1:])
    for z0, z1, m in bands:
        if z0 <= z <= z1: return m
    return "nose"

def corner_colour(z, t, livery):
    """wrap liveries: colour on the cab corner at height z, a fraction t of the way round it. Every band edge
    runs smoothly from its height on the front to its height on the side (the beige band widening to the side
    band, the front's brown band thinning to the side's brown line), so the edges are straight lines across the corner
    rather than steps"""
    L = LIVERY[livery]
    if z < 1.06: return "nose"
    if z < 1.15: return "ledge"
    for (f0, f1, m), (s0, s1, _) in zip(L["front"], L["side"]):
        if f0 + (s0 - f0) * t <= z <= f1 + (s1 - f1) * t: return m
    return "nose"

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
            smooth = tag == "c" and LIVERY[livery].get("wrap") and zc < WS0
            for f in (lambda p: A(p[0], -p[1], p[2]), lambda p: A(p[0], p[1], p[2])):   # y = -u (right half), then left
                a, b, c, d = f(ra[j]), f(ra[j + 1]), f(rb[j + 1]), f(rb[j])
                if smooth:     # colour each triangle on its own, so band edges follow the diagonal (no staircase)
                    # split along the edge's own diagonal: falling edges (the bottom of the beige band) run from the inner
                    # top corner to the outer bottom one, rising ones the other way
                    falling = any(e < zc < f for f, e in slopes(livery))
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
    # the outlines of the through door and its window are drawn in the picture
    M.box("frame", P(0.0, 1.62, 0.02)[0] - 0.01, P(0.0, 1.62, 0.02)[0] + 0.005, -0.18, 0.18, 1.80, 1.83)        # handle bar
    # destination display above the door
    dsp = (DISP[0], 3.15, 3.37) if CAB else DISP    # upright cabs: the sign sits higher
    decal("led_o", rect(-dsp[0] + 0.04, dsp[0] - 0.04, dsp[1] + 0.06, dsp[2] - 0.06), 0.006)
    # lamp housings with two lamps each, the tail lamps along the bottom of the housing
    # renewed 223-0 and 223-2500: a small pair of lamps out by the corners,
    # 1.45 m up; the 223-2000 keeps the wide housings
    if CAB_ORIG:      # single large round headlamp low in each corner, tail lamp on the bumper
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
    if CAB in ("5000", "5500"):    # one housing a side: two head lamps over a red tail lamp strip
        for sg in (-1, 1):
            u0, u1, z0, z1 = 0.57, 1.09, 1.215, 1.50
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
    if CAB == "1000":    # a dark band a side holding two separate lamps; the tail lamps are slots in the ledge
        for sg in (-1, 1):
            u0, u1, z0, z1 = 0.54, 1.12, 1.36, 1.54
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
    # wipers parked across the bottom of each windscreen, pivot low on the outer side
    for sg in (-1, 1):
        M.bar("horn", P(sg * 1.10, 1.98, 0.03), P(sg * 0.62, 2.50, 0.03), 0.03, 0.015)
    # anti-fall covers at both corners (fitted from 2015): flat rubber flaps, rectangular with rounded corners in side
    # view, standing forward of the face along the body side and curving in with the taper of the lower body
    # (the 223-5500 has them too by 2025; the 223-5000 had none in 2021)
    for sg in ((-1, 1) if not CAB_ORIG and CAB != "5000" else ()):
        side_flap(M, sg)
    if CAB in ("5000", "5500"):    # gangway: a raised stainless frame round the through door, for the bellows
        for sg in (-1, 1):
            xa = xf(2.0) - 0.06
            M.box("frame", xa, xa + 0.07, sg * (DOOR_U + 0.035), sg * GANG_U, 1.15, DOOR_TOP - 0.02)
        M.box("frame", xf(3.1) - 0.06, xf(3.1) + 0.01, -GANG_U, GANG_U, DOOR_TOP - 0.02, DOOR_TOP + 0.05)
        # raised stainless plate on the lower part of the through door
        M.box("frame", xf(1.4) - 0.035, xf(1.4) + 0.01, -0.30, 0.30, 1.24, 1.45)
        for z0, z1 in LIVERY[livery].get("orange", ()):      # 223-5500: two thin orange lines across the door
            decal("w223_orange", [(-DOOR_U + 0.01, z0), (DOOR_U - 0.01, z0), (DOOR_U - 0.01, z1), (-DOOR_U + 0.01, z1)], 0.010)
    # under the front: blocks for the coupler, which coupler.py replaces with the real one, and its draft gear; open space round them
    M.box("coupler", 0.00, 0.22, -0.15, 0.15, 0.74, 1.00)
    M.box("dark", 0.59, 1.10, -0.16, 0.16, 0.80, SILL)
    M.box("coupler", 0.20, 0.595, -0.17, 0.17, 0.42, 0.82)
    M.box("dark", 0.17, 0.23, -0.27, 0.27, 0.78, 0.82)
    for sg in (-1, 1):
        M.box("dark", 0.12, 0.30, sg * 0.20, sg * 0.26, 0.72, 0.88)
        if CAB_ORIG:      # the low skirt hangs on two brackets a side
            M.box("dark", 0.63, 0.71, sg * 0.58, sg * 0.66, 0.40, SILL); M.box("dark", 0.76, 0.84, sg * 1.06, sg * 1.13, 0.40, SILL)
    # skirt: one smooth silver plate either side of the coupler, from just under the ledge down to the lip, its
    # bottom angled back, with a low raised panel on each half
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
    leaning back a little at the top"""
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
                                          # about 0.4 m showing ahead of the corner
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
    in the middle and rising towards the ends (about 0.17 m above the rail in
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
    M.fan("cabint", [A(x, y, FLOOR) for x, y in ((0.55, -1.02), (0.84, -1.30), (XP, -1.30), (XP, 1.30), (0.84, 1.30), (0.55, 1.02))])      # floor, clear of the round corners
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("cabint", A(0.75, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.75, y1, z1))
    win, dr = rrect(-1.05, -0.45, 2.05, 2.75, WIN_R), [(-0.35, FLOOR), (0.35, FLOOR), (0.35, 2.95), (-0.35, 2.95)]
    M.holes("cabint", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("cabint", [A(XP, u, v) for u, v in win])     # back window shut off: the bright saloon showed through
    M.fan("cabint", [A(XP + 0.012, u, v) for u, v in K.XSECT])     # one whole sheet behind, so that no light comes through the joints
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
        if livery == "hanwa" and CUR_CAB and a < 2.4:      # the blue band starts as a straight slanted edge behind the crew door
            xs = lambda z, e: min(b, max(a, 1.76 + 0.41 * (z - 1.34) / 0.40 + e))
            zs = [z0] + [float(z) for z in K.HZ if z0 + 1e-6 < z < z1 - 1e-6] + [z1]
            for za, zb in zip(zs, zs[1:]):
                ya, yb = s * (K.oy(za) + 0.005), s * (K.oy(zb) + 0.005)
                for e0, e1, f in ((0, 0.10, "_f3"), (0.10, 0.20, "_f2"), (0.20, 9, "_f1")) if CAB_ORIG else ((0, 9, ""),):      # 223-0: three steps towards the silver body
                    P = [A(xs(za, e0), ya, za), A(xs(za, e1), ya, za), A(xs(zb, e1), yb, zb), A(xs(zb, e0), yb, zb)]
                    for t in ((0, 1, 2), (0, 2, 3)):
                        if np.linalg.norm(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])) > 1e-6: M.tri(m + f, *(P[k] for k in t))
            continue
        side_strip(M, m, s, a, b, z0, z1, off=0.005)
    if L.get("blocks"):    # brown blocks beside the windows
        z0, z1, m = L["surround"]; x = a + 0.03
        if a > 17 or b < 2.5 and not CUR_CAB: return       # none at the car ends
        for w in [w for w in wins] + [(b + 0.04, b + 0.04)]:
            if w[0] - 0.07 > x + 0.1: M.quad(m, *(A(u, s * (FLAT + 0.005), v) for u, v in ((x, z0), (w[0] - 0.07, z0), (w[0] - 0.07, z1), (x, z1))))
            x = w[1] + 0.07
    elif L["surround"]:      # brown film round the windows, with the windows cut out of it
        z0, z1, m = L["surround"]
        M.holes(m, [(a, z0), (b, z0), (b, z1), (a, z1)], [rrect(w[0] - 0.02, w[1] + 0.02, WIN[0] - 0.02, WIN[1] + 0.02, WIN_R) for w in wins],
                lambda u, v: A(u, s * (FLAT + 0.005), v))

def side_display(M, s, x0, x1, z0, z1):
    """blank display panel in the band above the windows"""
    y = lambda z, e: s * (hy(z) + e)
    M.quad("black", A(x0, y(z0, .005), z0), A(x1, y(z0, .005), z0), A(x1, y(z1, .005), z1), A(x0, y(z1, .005), z1))
    a, b = z0 + 0.02, z1 - 0.02
    M.quad("led_o", A(x0 + .02, y(a, .008), a), A(x1 - .02, y(a, .008), a), A(x1 - .02, y(b, .008), b), A(x0 + .02, y(b, .008), b))

def cross_seats(M, a, b, single_side=None, sides=(-1, 1)):
    """transverse seat rows (cushion and back) either side of the aisle; single_side: side with one seat (2+1)"""
    n = int((b - a) // 0.91)
    if n < 1: return
    x0 = a + ((b - a) - n * 0.91) / 2
    for i in range(n):
        xa = x0 + i * 0.91
        back_at_low = (i % 2 == 0)
        for s in sides:
            yi = 0.30 if s != single_side else 0.72
            M.box("seatbase", xa + 0.12, xa + 0.79, s * yi, s * (LIN - 0.02), FLOOR, 1.56, faces="top")
            M.box("seat", xa + 0.12, xa + 0.79, s * yi, s * (LIN - 0.02), 1.56, 1.62, faces="top")
            xb = xa + 0.10 if back_at_low else xa + 0.73
            M.box("seat", xb, xb + 0.08, s * yi, s * (LIN - 0.02), 1.62, 2.28, faces="top")

def build_car(kind, opts, lights, V):
    global CUR_CAB
    M = Mesh(); cab = kind in ("kumoha", "kuha"); CUR_CAB = cab
    lay = LAYOUT[opts.get("layout", V["layout"])]; livery = V["livery"]; L = LIVERY[livery]
    toilet = opts.get("toilet", False)
    if cab:
        doors = lay["cab_doors"]; wins = list(lay["cab_wins"]) + list(lay["cab_end"])
    else:
        doors = lay["mid_doors"]; wins = sorted(lay["mid_wins"])
    side_wins = lambda s: [w for w in wins if not (toilet and s > 0 and w[0] > doors[-1])]      # plain wall outside the toilet
    x_start = NOSE if cab else END0
    # side walls: split between the doors (and the crew door)
    edges = [x_start] + ([CREW - CREW_H - 0.05, CREW + CREW_H + 0.05] if cab else [])
    for d in doors: edges += [d - 0.70, d + 0.70]
    edges += [END1]
    spans = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2) if edges[i + 1] - edges[i] > 1e-3]
    for s in (-1, 1):
        if cab:
            door(M, s, CREW, half=CREW_H, jamb=0.05, single=True, opens=False, leaf_win=CABWIN, wins=[(CREW - CREW_H + 0.07, CREW + CREW_H - 0.07)],
                 leaf_bands=[] if livery == "hanwa" else [(z0, z1, m) for z0, z1, m in L["leaf"]])
            for z0, z1 in L.get("orange_crew", ()):       # 223-5500: two orange lines on the crew door too, lower down
                K.side_strip(M, "w223_orange", s, CREW - CREW_H, CREW + CREW_H, z0, z1, inset=K.DI - 0.006)
        for d in doors:
            fade = "_f0" if (CAB_ORIG and cab and d < 3.5) else ""
            door(M, s, d, leaf_win=WIN, leaf_bands=[(z0, z1, m + fade) for z0, z1, m in L["leaf"]])
        for a, b in spans:
            wall(M, s, a, b, [w for w in side_wins(s) if w[0] > a and w[1] < b], livery)
        *S, z0, z1 = SIGNS[opts.get("layout", V["layout"])]
        for a, b in S: side_display(M, s, *((a, b) if s < 0 else (20 - b, 20 - a)), z0, z1)
    K.roof_strip(M, x_start, END1, prof=PROF, zroof=3.36)
    M.quad("dark", A(x_start, -hy(SILL), SILL), A(END1, -hy(SILL), SILL), A(END1, hy(SILL), SILL), A(x_start, hy(SILL), SILL))
    for s in (-1, 1):     # the side below the floor line, down to the sill
        M.quad("stain", A(x_start, s * hy(SILL), SILL), A(END1, s * hy(SILL), SILL), A(END1, s * hy(1.05), 1.05), A(x_start, s * hy(1.05), 1.05))
    end_wall(M, END1, 1, prof=PROF); parts.gangway_frame(M, END1, 1)
    if not cab: end_wall(M, END0, -1, prof=PROF); parts.gangway_frame(M, END0, -1)
    xi0 = 2.04 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, doors, gang0=not cab)
    single = -1 if V["seats"] == "2+1" else None
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, doors, [(w[0], w[1]) + WIN for w in side_wins(s) if w[0] > xi0])
    for a, b in spans:
        a2, b2 = max(a, xi0) + 0.10, b - 0.10
        if b2 - a2 < 0.8: continue
        if cab and toilet and a > doors[-1]:
            parts.toilet(M, 1, a2 - 0.02, END1 - 0.05, FLOOR, top=2.97, wall=1.34)        # in the right-hand corner, clear of the gangway door
            if V["seats"] == "2+1": cross_seats(M, a2, b2, sides=(-1,))                  # a bay facing it; wheelchair space on the later cars
            continue
        cross_seats(M, a2, b2, single)
    if cab:
        build_cab(M, lights, livery); cab_interior(M)
    ctype = {"kumoha": "M", "kuha": "Tc"}.get(kind, opts.get("ctype", "T"))
    under223(M, ctype, 0.7 if cab else 0.4)
    roof(M, cab, opts)
    return M

# underfloor boxes by car type: (x from, x to, bottom, material); "tank": a long round tank
UNDER = {
    "M": [(5.32, 8.02, 0.34, "equip"), (8.16, 8.86, 0.40, "equip2"), (8.96, 10.36, 0.32, "equip"), (10.42, 11.12, 0.38, "equip2"), (11.18, 12.56, 0.32, "equip"), (12.66, 14.62, 0.36, "equip"), (14.74, 15.24, 0.40, "equip2")],
    "T": [(5.10, 5.44, 0.58, "equip2"), (5.80, 7.08, 0.38, "equip"), (7.80, 8.55, 0.50, "equip2"), (9.05, 10.00, 0.46, "equip"), (12.18, 14.10, 0.38, "equip"), (14.62, 14.94, 0.58, "equip2")],
    "Tc": [(5.98, 6.67, 0.44, "equip"), (8.98, 9.28, 0.62, "equip2"), (9.32, 10.30, 0.40, "equip2"), (10.72, 13.30, 0.38, "equip"), (13.46, 14.09, 0.36, "equip2"), (14.72, 15.06, 0.58, "equip2")]}
TANK = {"T": (10.55, 11.98), "Tc": (6.93, 8.40)}
def under223(M, ctype, x0):
    for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
    for a, b, z, m in UNDER[ctype]: M.box(m, a, b, -1.16, 1.16, z, 0.985)
    if ctype in TANK:
        a, b = TANK[ctype]
        for s in (-1, 1):
            M.prism("equip2", "x", s * 0.84, 0.70, 0.22, a, b, n=10, rot=np.pi / 10)
            for x in (a + 0.25, b - 0.31): M.box("dark", x, x + 0.06, s * 0.70, s * 0.98, 0.86, 0.985)
    for bc in (3.1, 16.9): K.bogie(M, bc, ctype == "M")

# air conditioner: half its outline, (y, height above the roof's centre line): a low upright casing, then one arch
AC_PROFILE = [(1.00, 0.095), (0.955, 0.150), (0.86, 0.198), (0.73, 0.245), (0.58, 0.284), (0.40, 0.315), (0.20, 0.334), (0.0, 0.340)]
ROOF_HALF = HALF223[4:]
def ac223(M, x0, x1, width=1.02, cap=0.34, lean=0.15):
    """air conditioner: the casing with its arched lid, and at each end a light cap that leans back and rounds over into the lid"""
    zf = parts.foot(ROOF_HALF, width); P = [(width, zf)] + [(y, 3.62 + h) for y, h in AC_PROFILE]; P = [(-y, z) for y, z in P] + [(y, z) for y, z in P[::-1][1:]]
    zt = max(z for _, z in P); a, b = x0 + cap, x1 - cap
    for p, q in zip(P, P[1:]): M.quad("ac", A(a, *p), A(b, *p), A(b, *q), A(a, *q))
    def inset(d):                  # the outline drawn in by d, the foot stays down on the roof
        out = []
        for i, (y, z) in enumerate(P):
            t = np.subtract(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)]); n = np.array((t[1], -t[0])) / np.hypot(*t)      # points inwards
            y2, z2 = y + n[0] * d, z + n[1] * d; out.append((y2, z if i in (0, len(P) - 1) else z2))
        return out
    for x, s in ((x0, 1), (x1, -1)):
        R = [[A(x + s * (dx + lean * (z - zf) / (zt - zf)), y, z) for y, z in inset(d)] for dx, d in ((0.0, 0.075), (0.012, 0.040), (0.040, 0.012), (0.085, 0.0))]
        R.append([A(x + s * cap, y, z) for y, z in P])
        for p, q in zip(R, R[1:]): M.ring_wall("accap", p, q, closed=False)
        M.fan("accap", R[0])
def bar(M, m, a, b, w): M.bar(m, a, b, w, w)
def panto223(M, px):
    """diamond pantograph with crossed lower arms on a frame that stands on four insulators"""
    zi = parts.foot(ROOF_HALF, 0.63)
    for dx in (-0.72, 0.72):
        for s in (-1, 1): M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.56 - 0.07, s * 0.56 + 0.07, zi, 3.82, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.86, px + 0.86, s * 0.51, s * 0.61, 3.82, 3.88)
    for dx in (-0.72, -0.30, 0.30, 0.72): M.box("panto", px + dx - 0.04, px + dx + 0.04, -0.60, 0.60, 3.825, 3.885)
    zk, zh, kx, hx = 4.43, 4.90, 0.98, 0.17
    for d, yl in ((-1, 0.42), (1, 0.35)):
        for s in (-1, 1):
            bar(M, "panto", (px - d * 0.30, s * yl, 3.88), (px + d * kx, s * yl, zk), 0.045)          # lower arms, crossing
            bar(M, "panto", (px + d * kx, s * 0.46, zk), (px + d * hx, s * 0.27, zh), 0.032)          # upper arms
        bar(M, "panto", (px + d * kx, -0.48, zk), (px + d * kx, 0.48, zk), 0.040)
        bar(M, "panto", (px + d * kx, -0.46, zk), (px + d * (kx + hx) / 2, 0.365, (zk + zh) / 2), 0.020)
        bar(M, "panto", (px + d * kx, 0.46, zk), (px + d * (kx + hx) / 2, -0.365, (zk + zh) / 2), 0.020)
        M.box("dark", px + d * hx - 0.035, px + d * hx + 0.035, -0.62, 0.62, 4.945, 4.985)            # contact strips with their horns
        for s in (-1, 1): bar(M, "panto", (px + d * hx, s * 0.61, 4.962), (px + d * hx, s * 0.93, 4.80), 0.030)
    for s in (-1, 1): bar(M, "panto", (px - hx - 0.03, s * 0.27, zh + 0.02), (px + hx + 0.03, s * 0.27, zh + 0.02), 0.045); bar(M, "panto", (px, s * 0.27, zh), (px, s * 0.27, 4.95), 0.03)

def roof(M, cab, opts):
    # two air conditioning units on every car; the 223-1000 has shorter ones, set a little closer to the car ends
    for x0, x1 in (((5.15, 7.55), (12.45, 14.85)) if CAB == "1000" else ((5.0, 8.2), (11.8, 15.0))):
        ac223(M, x0, x1)
    r = parts.roof_curve(ROOF_HALF)
    if cab:    # horn on the driver's side
        parts._rings(M, "horn", 1.62, -0.79, [(0.085, r(0.88) - 0.03), (0.085, r(0.79) + 0.05), (0.045, r(0.79) + 0.06), (0.045, r(0.79) + 0.11), (0.075, r(0.79) + 0.12), (0.075, r(0.79) + 0.17)], 10)
    if opts.get("post"): parts._rings(M, "horn", opts["post"], 0.0, [(0.085, 3.59), (0.080, 3.67), (0.062, 3.68), (0.052, 3.82), (0.036, 3.86)], 10)
    if opts.get("base"):     # bare pantograph base: two rails with a foot at each end
        for s in (-1, 1):
            z = parts.foot(ROOF_HALF, 0.70)
            M.box("roof", 2.15, 4.15, s * 0.50, s * 0.70, z, 3.635, faces="top")
            for x in (2.25, 3.75): M.box("equip2", x, x + 0.30, s * 0.54, s * 0.66, 3.63, 3.685, faces="top")
    for px in opts.get("pantos", []):
        panto223(M, px)
        M.box("equip2", px - 1.40, px - 1.18, -0.13, 0.13, 3.59, 3.70, faces="top"); parts._rings(M, "horn", px - 1.29, 0.0, [(0.08, 3.69), (0.08, 3.97)], 8)     # arrester
        M.box("equip2", px + 1.55, px + 2.15, -0.26, 0.26, 3.74, 3.85)                                                                                       # box on two legs
        for x in (px + 1.62, px + 2.00): M.box("dark", x, x + 0.08, -0.22, 0.22, 3.585, 3.745, faces="top")

if __name__ == "__main__":
    OUT = sys.argv[1]; VAR = sys.argv[2] if len(sys.argv) > 2 else re.search(r"223-(\d+)", OUT)[1]
    os.makedirs(OUT, exist_ok=True)
    CAB_ORIG = VAR == "0"
    V = VARIANTS[VAR]
    CAB = V.get("cab")
    if CAB:
        XFZ[:] = XFZ_UP; WS0, WS1, KPLAN = 1.93, 3.45, 0.03
    MAT.update({k: dict(c=v, metal=0.0, rough=0.45) for k, v in LIVERY[V["livery"]]["cols"].items()})
    if V["livery"] != "hanwa": MAT["seat"] = dict(c=(122, 88, 64), metal=0.0, rough=0.85)      # brown seats on the Kobe line cars, dark blue on the Hanwa line
    if V["livery"] == "kobe":   # tinted, heat-absorbing glass
        MAT["glass"] = dict(c=(34, 36, 34), metal=0.2, rough=0.05, alpha=0.70)
    man = []
    n = len(V["cars"])
    for i, (t, kind, opts) in enumerate(V["cars"], 1):
        lights = "head" if i == 1 else ("tail" if i == n else "off")
        fn = f"car{i:02d}_{t}"
        flip = opts.get("flip", False)
        print(fn, write_glb(build_car(kind, opts, lights, V), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=flip, gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
