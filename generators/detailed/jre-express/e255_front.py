"""The cab front of the 255: an upright black panel between broad white corners, under a dark hood that runs into the roof."""
import numpy as np
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from shell import Shell, _arc
# half a cross section: foot, tuck, side leaning in, the crease, the slanting strip under the roof, roof
SIDE = [(1.295, .905), (1.340, .985), (1.385, 1.09), (1.425, 1.20), (1.455, 1.315), (1.472, 1.43), (1.475, 1.54), (1.4690, 1.68), (1.4422, 1.95), (1.4125, 2.25), (1.3777, 2.60), (1.3479, 2.90), (1.3200, 3.18)]
BODY = [(1.3200, 3.18), (1.2425, 3.281), (1.1645, 3.382), (1.0865, 3.483), (.994, 3.602), (.90, 3.624), (.75, 3.647), (.55, 3.669), (.30, 3.685), (0., 3.690)]
CAB = [(1.3200, 3.18), (1.2425, 3.262), (1.1645, 3.342), (1.0865, 3.420), (.994, 3.510), (.90, 3.555), (.75, 3.598), (.55, 3.637), (.30, 3.666), (0., 3.678)]
FACE = [(.060, .905), (.045, 1.00), (.030, 1.10), (.015, 1.20), (.004, 1.35), (0, 1.50), (0, 1.93), (.020, 2.17), (.036, 2.36), (.050, 2.55), (.072, 2.85), (.088, 3.04), (.110, 3.18)]
NOSE = [(.110, 3.18), (.145, 3.275), (.190, 3.355), (.250, 3.420), (.330, 3.472), (.430, 3.510), (.560, 3.541), (.75, 3.573), (.99, 3.602), (1.25, 3.628), (1.50, 3.648)]
TOP = [(1.50, 3.648), (1.75, 3.664), (2.0, 3.676), (2.3, 3.686), (2.6, 3.690), (3.4, 3.690)]
PLAN = [(0, 0), (.010, .20), (.034, .36), (.064, .47), (.120, .611), (.158, .680), (.205, .745), (.280, .805), (.380, .860), (.500, .908), (.680, .953), (.90, .977), (1.2, .993), (1.5, 1.)]
XE = 2.42; XJ = 1.55                                # end of the cab block above the crease and below it
REACH = [(0, 1.50), (.15, 1.51), (.30, 1.56), (.45, 1.68), (.60, 1.88), (.80, 2.17), (1, XE)]
def make():
    S = Shell(SIDE, FACE, PLAN, NOSE, TOP, CAB, BODY, XE, REACH, turn=(.08, .45), blend=(1.0, 2.3), soft=.02, wide=1.2, flow=.06, ease=(.45, 1.45, .11), fair=[(0, .015), (.25, .03), (.5, .07), (1, .14)])
    S.even = True; te = S.te
    S.ts = sorted({0, .19, .37, .53, .67, .79, .89, .97, 1.04, 1.11, 1.18, 1.25, 1.32, 1.40, 1.48, 1.56, 1.66, 1.78, 1.93, 2.10, S.t_x(XJ), 2.55, 2.85, te})
    S.vs = [S.zb, .985, 1.04, 1.09, 1.145, 1.20, 1.255, 1.315, 1.37, 1.43, 1.485, 1.54, 1.68, 1.95, 2.25, 2.60, 2.80, 2.95, 3.06, 3.13, 3.18] + [round(3.18 + u, 4) for u in (.02, .04, .07, .10, .14, .18, .22, .26, .30, .34, .38, .43, .48, .53, .58, .64, .71, .80, .90, 1.)]
    return S
# ---- places on the surface, as (t, v), and lines in space
def curve(P, d=.02):
    """even line of points through places on the surface"""
    P = np.array(P, float); L = np.hypot(*np.diff(P, axis=0).T).sum(); return [tuple(map(float, q)) for q in _arc(P, max(8, int(L / d)))]
def track(S, P, d=.012):
    """places under an even line of points (x, y, z) in space"""
    from scipy.ndimage import gaussian_filter1d as blur
    from scipy.interpolate import PchipInterpolator as Q
    P = np.array(P, float); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, c[-1], int(c[-1] / d)); t = S.tv(np.stack([Q(c, P[:, k])(q) for k in range(3)], -1))[0]; e = 12; w = blur(np.r_[2 * t[0] - t[e:0:-1], t, 2 * t[-1] - t[-2:-e - 2:-1]], 3, axis=0)[e:-e]; return [tuple(map(float, r)) for r in w[::3]] + [tuple(map(float, w[-1]))]
def round_(g, r, n=4): return g.buffer(-r, join_style=2).buffer(r, quad_segs=n)
SIDE_ = [(.640, 1.268), (.700, 1.2705), (.767, 1.286), (.822, 1.322), (.864, 1.372), (.893, 1.432), (.905, 1.520), (.914, 1.60), (.925, 1.70), (.934, 1.95), (.946, 2.206), (.976, 2.62), (1.004, 2.96), (1.015, 3.125)]      # side of the black panel
EDGE = [(.245, .896, 3.128), (.265, .898, 3.18), (.302, .897, 3.240), (.36, .891, 3.305), (.43, .884, 3.360), (.52, .880, 3.408), (.70, .880, 3.474), (.85, .882, 3.508), (1.0, .886, 3.534), (1.3, .900, 3.563), (1.7, .935, 3.586), (2.02, .962, 3.596), (2.24, .978, 3.603), (2.42, .990, 3.604)]       # and of the hood
HOOD, SILL = 3.131, 2.196                           # lower edge of the hood at the side, foot of the windscreen
LAMPS, LW, LZ = (0., .288), .096, (1.342, 1.474)
def rect(a, b, c, d): return [(a, c), (b, c), (b, d), (a, d)]
def shapes(S):
    P = {}; zb = S.zb; P["area"] = sbox(0, zb, S.t_x(XJ), S.sh).union(sbox(0, S.sh, S.te, S.vf)); side = curve(SIDE_); L = track(S, EDGE); i = next(k for k, q in enumerate(L) if q[1] > side[-1][1] + .012); front = S.before(2.24, 1200)
    over = Polygon([(0, 1.268)] + side + L[i:] + [(9, L[-1][1]), (9, 9), (0, 9)]).buffer(0); dark = over.intersection(front); P["dark"] = dark; hood = Polygon(curve([(0, 3.159), (.30, 3.155), (.54, 3.145), (.80, 3.137), (1.02, HOOD), (1.10, HOOD)]) + [(9, HOOD), (9, 9), (0, 9)]); P["cap"] = dark.intersection(hood); P["panel"] = dark.difference(hood)
    P["roof"] = over.intersection(sbox(0, S.sh, S.te, S.vf)).difference(front)
    P["screen"] = Polygon(curve([(.880, SILL), (.905, 2.45), (.935, 2.80), (.958, 3.060)]) + curve([(.950, 3.088), (.60, 3.104), (.30, 3.112), (0, 3.116)]) + [(0, SILL)]).buffer(0)
    P["win"] = round_(Polygon([(1.36, 2.186), (S.t_x(1.455), 2.190), (S.t_x(1.455), 2.812), (1.75, 2.834), (1.40, 2.838)]).buffer(0), .05).union(round_(Polygon([(1.085, 2.184), (1.51, 2.182), (1.562, 2.838), (1.138, 2.838)]), .075))
    P["panes"] = [round_(Polygon([(1.106, 2.206), (1.492, 2.204), (1.538, 2.814), (1.158, 2.816)]), .06), S.side(rect(.752, 1.000, 2.228, 2.772), .1, .03), S.side(rect(1.045, 1.418, 2.228, 2.772), .1, .03)]
    P["lens"] = Polygon([(0, 1.316)] + curve([(.620, 1.316), (.690, 1.3185), (.753, 1.334), (.807, 1.380), (.846, 1.450), (.855, 1.500)]) + [(0, 1.500)]).buffer(0)
    P["head"] = [S.face(rect(-.2, LW, *LZ), .04, .03).intersection(sbox(0, 0, 9, 9)), S.face(rect(LAMPS[1] - LW, LAMPS[1] + LW, *LZ), .04, .03)]; P["tail"] = [S.face(rect(.600, .750, 1.352, 1.464), .04, .03)]
    P["oval"] = S.face([(-.3, 3.212)] + [(.084 + .050 * np.cos(q), 3.262 + .050 * np.sin(q)) for q in np.linspace(-np.pi / 2, np.pi / 2, 15)] + [(-.3, 3.312)], .02).intersection(sbox(0, 0, 9, 9)); P["blue"] = sbox(0, 0, 9, 1.507); P["line"] = sbox(0, 1.507, 9, 1.623)
    P["notch"] = S.face([(-.4, zb - .1), (.335, zb - .1), (.335, .965), (.322, .995), (.292, 1.008), (.242, 1.013), (-.4, 1.013)], .04).intersection(sbox(0, zb, 9, 9)); return P
