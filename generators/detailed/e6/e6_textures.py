"""Pictures for the E6 set.
usage: python e6_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e6_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (the same colours: this set keeps its own) and OUT_DIR/flat (no picture).
The set has its own body, so the places of the drawing come straight from the generator instead of being read from the triangles."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit")]
import numpy as np
from scipy.ndimage import gaussian_filter1d
from types import SimpleNamespace
from PIL import Image, ImageDraw, ImageFont
import shapely
from shapely.geometry import box
import e6_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS, PAD
N, SF = D.N, D.SURF
AKANE, SILVER, WHITE, SKIRT = D.AKANE, D.SILVER, D.WHITE, D.SKIRT
mix = lambda a, b, k: tuple(int(round(p * (1 - k) + q * k)) for p, q in zip(a, b)); RD, WL, WD = mix(AKANE, (0, 0, 0), .30), (176, 180, 187), (128, 132, 139); DARK, STRIP = (30, 33, 38), (84, 82, 88)
SETNO, NUM = "Z2", dict(zip(range(11, 18), "E611-2 E628-2 E625-2 E625-102 E627-2 E629-2 E621-2".split()))
Z0, Z1, P0, P1 = D.SKIRT_Z, D.WALLTOP, *D.STRIPE
# ---------------- the nose, unrolled: u runs along it (arc length), v round the section
_d = np.linalg.norm(np.diff(np.concatenate([np.repeat(N.xs[:, None, None], len(N.ts), 1), N.G], -1), axis=0), axis=-1).mean(1); UX = np.r_[0, np.cumsum(_d)]
_e = np.linalg.norm(np.diff(N.G, axis=1), axis=-1); VT = np.r_[0, np.cumsum(np.sort(_e, 0)[int(len(_e) * .6)])]
U = lambda x: np.interp(x, N.xs, UX); V = lambda t: -np.interp(t, N.ts, VT)
def t_at(x, y, z):
    """Place round the section (t) of a point of the nose"""
    i = int(np.clip(np.searchsorted(N.xs, x, "right") - 1, 0, len(N.xs) - 2)); f = np.clip((x - N.xs[i]) / (N.xs[i + 1] - N.xs[i]), 0, 1); P = N.G[i] * (1 - f) + N.G[i + 1] * f
    a, b = P[:-1], P[1:]; d = b - a; q = np.array((abs(y), z)); w = np.clip(((q - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); e = np.hypot(*(a + d * w[:, None] - q).T); j = int(np.argmin(e)); return N.ts[j] + w[j]
side_t = lambda x, z: N.t_of(x, z, 9, D.FOOT)
FX = 10.45                 # from here back the sides are drawn straight on, as the nose is nearly flat there
def nose(sd, no):
    f = -sd; c = K.Chart(*sorted((f * UX[0], f * UX[-1])), V(SF.nt), 0, 150, fac="white", bg=WHITE); P = lambda L: [(f * U(x), V(t)) for x, t in L]
    XX = np.linspace(D.XS[0], D.NOSE_LEN, 160); band = lambda t0, t1, col, x0=0, x1=99: c.poly(P([(x, t0) for x in XX if x0 <= x <= x1] + [(x, t1) for x in XX[::-1] if x0 <= x <= x1]), col)
    for m, q in D.nose_layers("head"):
        if m in ("cover", "silver", "akane"): [c.poly(P(D.fine(list(g.exterior.coords)[:-1])), dict(cover=SKIRT, silver=SILVER, akane=AKANE)[m]) for g in shapely.get_parts(q) if g.geom_type == "Polygon"]
    band(D.FOOT, SF.nt, (74, 76, 81), 1.0)
    def pen(L, col, w): c.d.line(c.P(P(L)), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
    zf = lambda L, col, a=255: c.poly(P([(x, side_t(x, z)) for x, z in D.fine(L, .06)]), col, a); zl = lambda L, col, w: pen([(x, side_t(x, z)) for x, z in D.fine(L, .06)] + [(L[0][0], side_t(*L[0]))], col, w)
    pen(D.SEAM, DARK, .016)                                                                    # edge of the coupler cover
    pen([(D.XS[0], .02), (D.SEAM[0][0], .02)], RD, .012); pen([(D.XS[0], SF.nt - .02), (D.SEAM[-1][0], SF.nt - .02)], (150, 154, 161), .012)          # the joint between its halves
    # bolt line, covers over the bogie and the panels behind it
    pen([(x, side_t(x, Z0)) for x in np.linspace(3.79, D.NOSE_LEN, 90)], (120, 124, 131), .010); L_, B_ = (150, 154, 161), (96, 99, 106)
    for x in np.arange(3.95, D.NOSE_LEN, .30): c.disc(f * U(x), V(side_t(x, Z0 - .05)), .012, B_)
    J, V_, F_, B2 = ((7.74, 8.77, 9.79, 11.15, 12.24, 12.85, 13.72), ((10.14, 11.09, .44, .68), (11.20, 12.18, .44, .68), (12.92, 13.66, .37, .78), (13.79, 14.25, .37, .78)), (), 12.55) if no == 11 else ((7.69, 9.98, 11.07, 12.155, 12.795, 13.925), ((10.05, 11.02, .44, .68), (11.12, 12.10, .44, .68), (12.85, 13.87, .37, .78)), ((8.20, 9.94),), 12.47)
    for x in (3.79, 5.36, 6.44, *J): pen([(x, side_t(x, z)) for z in np.linspace(Z0, .30 if 4.3 < x < 7.3 else .19, 9)], L_, .010)
    for a, b in ((3.79, 5.36), (6.44, 7.74)): pen([(x, side_t(x, .70)) for x in np.linspace(a, b, 12)], L_, .008)
    zl([(4.95, .81), (5.36, .81), (5.36, Z0 - .01), (4.95, Z0 - .01)], L_, .008)
    rc = lambda a, b, u, v, col: zf([(a, u), (b, u), (b, v), (a, v)], col); [panel_grille(rc, a, b, q, w, 1) for a, b, q, w in V_]; [panel_grille(rc, a, b, .27, .84, 0) for a, b in F_]
    zl([(B2 - .11, .52), (B2 + .11, .52), (B2 + .11, .74), (B2 - .11, .74)], L_, .008); zl([(2.47, .20), (3.16, .20), (3.16, .50), (2.60, .52)], L_, .010)
    for q in (D.curve(D.SIDEP, 4),): c.poly(P(D.grow(q, .02).exterior.coords), (22, 34, 46), 175)
    from shapely import affinity
    pane = D.rounded([(x, -t) for x, t in D.PANE[::-1]] + D.PANE[1:-1], .03); c.poly(P(D.grow(pane, .02).exterior.coords), (24, 38, 50), 160); q = list(pane.exterior.coords)[:-1]; k = next(i for i in range(len(q)) if q[i - 1][1] < 0 <= q[i][1]); pen([p for p in q[k:] + q[:k] if p[1] >= 0], (92, 98, 106), .010)
    if sd > 0:                                                                                 # set number, upper corner of the pane on the left as seen from the front
        F = ImageFont.truetype(INTER % "MediumItalic", 200); m = Image.new("L", (420, 220), 0); ImageDraw.Draw(m).text((20, 10), SETNO, font=F, fill=255); m = m.crop(m.getbbox()); h = .16 * c.du * SS; m = m.resize((round(m.width * .062 / .13 * h / m.height), round(h)), Image.LANCZOS)
        m = m.rotate(90, expand=True, resample=Image.BICUBIC); x, y = c.P(P([(5.72, 2.45)]))[0]; c.im.paste((206, 226, 236, 255), (round(x - m.width / 2), round(y - m.height / 2)), m)
    a = np.array(c.im); e = PAD * SS; a[:e + 2] = a[e + 2]; a[-e - 2:] = a[-e - 3]; a[:, :e + 2] = a[:, e + 2:e + 3]; a[:, -e - 2:] = a[:, -e - 3:-e - 2]; c.im = Image.fromarray(a); c.d = ImageDraw.Draw(c.im); return c          # colours carried on past the edges
def panel_grille(rect, x0, x1, z0, z1, k):
    """k 0: rows of fine slots in the panel; 1: dark louvres"""
    if k: rect(x0, x1, z0, z1, (74, 77, 83)); [rect(x0, x1, z, z + .016, (128, 132, 138)) for z in np.arange(z0 + .02, z1 - .01, .042)]
    else:
        for q in np.arange(z0, z1 - .05, .135): [rect(x, x + .016, q + .02, min(q + .115, z1), (170, 174, 180)) for x in np.arange(x0 + .02, x1 - .02, .036)]
def paint_wall(c, at=None):
    """White with the silver stripe; at: (middle of the piece, way along) where the stripe still tapers"""
    c.rect(-99, Z0, 99, 9, WHITE); c.rect(-99, Z0, 99, Z0 + .010, WL)
    if at is None: c.rect(-99, P0, 99, P1, SILVER)
    else: m, f = at; X = np.linspace(D.NOSE_LEN - .05, 18, 60); c.poly([((x - m) * f, D.stripe_at(x, 1)) for x in X] + [((x - m) * f, D.stripe_at(x, 2)) for x in X[::-1]], SILVER); c.poly([((18 - m) * f, P0), (99 * f, P0), (99 * f, P1), ((18 - m) * f, P1)], SILVER)
R_ = lambda a, b, z0, z1, r: D.rrect(a, b, z0, z1, r, seg=4)
def shade(z): return mix(SILVER, (0, 0, 0), .35) if P0 < z < P1 else WL
def outline(line, L, w):
    """A drawn edge, darker where it crosses the stripe"""
    L = L + L[:1]
    for (a, z0), (b, z1) in zip(L, L[1:]):
        cut = sorted([0, 1] + [(q - z0) / (z1 - z0) for q in (P0, P1) if min(z0, z1) < q < max(z0, z1)]); [line([(a + (b - a) * p, z0 + (z1 - z0) * p), (a + (b - a) * q, z0 + (z1 - z0) * q)], shade(z0 + (z1 - z0) * (p + q) / 2), w) for p, q in zip(cut, cut[1:])]
def leaf_art(poly, line, xc, w, xw=None):
    """A passenger door: window with its rubber, handle, sill"""
    a, b = xc - w / 2, xc + w / 2; xw = xc if xw is None else xw; z0, z1 = D.DOOR_Z; poly([(a, z0), (b, z0), (b, z0 + .025), (a, z0 + .025)], (120, 124, 131))
    for g, col in ((.026, WL), (.012, DARK), (0, (24, 38, 42))): poly(R_(xw - .190 - g, xw + .190 + g, 2.36 - g, 2.93 + g, .08 + g), col)
    poly([(xw - .15, 2.68), (xw + .15, 2.80), (xw + .15, 2.87), (xw - .15, 2.75)], (48, 66, 72)); line(R_(b - .10, b - .06, 1.52, 1.66, .015) + [R_(b - .10, b - .06, 1.52, 1.66, .015)[0]], WL, .008)
def sign(poly, text, x, no, k):
    """Car number on its grey plate and the no smoking sign, k: +1 when the sign stands on the far side of the plate at higher x"""
    poly([(x - .095, 2.865), (x + .095, 2.865), (x + .095, 3.055), (x - .095, 3.055)], (150, 154, 160)); text(x, 2.96, str(no), .095, (250, 250, 250)); x += .19 * k; z = 2.96; q = np.radians(np.arange(0, 360, 20)); g = lambda r: [(x + r * np.cos(a), z + r * np.sin(a)) for a in q]
    poly(g(.062), (206, 56, 52)); poly(g(.046), (250, 250, 250)); poly([(x - .034, z - .008), (x + .022, z - .008), (x + .022, z + .008), (x - .034, z + .008)], (60, 63, 70)); poly([(x - .040, z + .026), (x - .026, z + .040), (x + .040, z - .026), (x + .026, z - .040)], (206, 56, 52))
def chair(poly, x, k, z=2.735):
    """Wheelchair sign below the number plate"""
    w = (250, 250, 250); poly([(x - .095, z - .095), (x + .095, z - .095), (x + .095, z + .095), (x - .095, z + .095)], (38, 84, 168)); q = np.radians(np.arange(0, 360, 20)); g = lambda dx, dz, r: [(x + k * dx + r * np.cos(a), z + dz + r * np.sin(a)) for a in q]
    poly(g(-.012, -.028, .046), w); poly(g(-.012, -.028, .032), (38, 84, 168)); poly(g(-.018, .066, .014), w); [poly([(x + k * a, z + b) for a, b in L], w) for L in ([(-.028, .045), (-.012, .045), (-.004, -.012), (-.022, -.012)], [(-.020, -.012), (.032, -.012), (.032, .004), (-.020, .004)], [(.022, -.012), (.038, -.006), (.062, -.062), (.046, -.068)])]
def clover(poly, x, z=2.95):
    q = np.radians(np.arange(0, 360, 20))
    for r, o, col in ((.062, .052, (236, 240, 232)), (.050, .048, (96, 176, 84))): [poly([(x + dx * o + r * np.cos(a), z + dz * o + r * np.sin(a)) for a in q], col) for dx, dz in ((-1, 1), (1, 1), (-1, -1), (1, -1))]
def flank(sd, no):
    """Side of the nose from FX back, with the crew door, its rails and the first windows"""
    f = -sd; c = K.Chart(*sorted((f * FX, f * D.NOSE_LEN)), Z0, 3.12, 200, fac="white", bg=WHITE); X = np.linspace(FX, D.NOSE_LEN, 60); lo = [(x, N.at(x, D.T_D)[2]) for x in X]; hi = [(x, N.at(x, D.T_C)[2]) for x in X]; poly = lambda L, col: c.poly([(f * x, z) for x, z in L], col)
    poly([(FX - 1, lo[0][1])] + lo + [(20, lo[-1][1]), (20, 9), (FX - 1, 9)], SILVER); poly([(FX - 1, hi[0][1])] + hi + [(20, hi[-1][1]), (20, 9), (FX - 1, 9)], AKANE); c.rect(-99, Z0, 99, Z0 + .010, WL); T = np.linspace(D.TAPER[0][0], D.NOSE_LEN + .05, 30); poly([(x, D.stripe_at(x, 1)) for x in T] + [(x, D.stripe_at(x, 2)) for x in T[::-1]], SILVER)
    line = lambda L, col, w: c.d.line(c.P([(f * x, z) for x, z in L]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve"); text = lambda x, z, t, h, col: c.text(f * x, z, t, h, INTER % "Bold", col)
    a, b = D.CREW_X - .285, D.CREW_X + .285; q = R_(a, b, 1.33, 3.03 if N.at(b, D.T_D)[2] > 3.05 else N.at(D.CREW_X, D.T_D)[2] - .03, .07); line(q + q[:2], WD, .012)                                     # crew door, its rails, window and handle
    for x in (10.965, 11.845): q = R_(x - .10, x + .10, 1.42, 2.72, .01); line(q + q[:2], WL, .009); poly(R_(x - .030, x + .030, 1.47, 2.60, .012), WL); poly(R_(x - .022, x + .022, 1.48, 2.59, .01), (62, 66, 72))
    for g, col in ((.026, WL), (.012, DARK)): poly(R_(D.CREW[0] - g, D.CREW[1] + g, D.CREW[2] - g, D.CREW[3] + g, .09 + g), col)
    poly(R_(11.52, 11.68, 1.93, 2.02, .01), (196, 200, 206)); line(R_(11.47, 11.72, 1.86, 2.13, .01) + [R_(11.47, 11.72, 1.86, 2.13, .01)[0]], WL, .008)
    for w in D.layout(no)[1]:
        if w[1] < D.NOSE_LEN: [poly(R_(w[0] - g, w[1] + g, w[2] - g, w[3] + g, D.R_WIN + g), col) for g, col in ((.022, WL), (.010, (40, 46, 52)))]
    return c
def hatch(line, x):
    q = R_(x - .15, x + .15, 1.40, 1.58, .03); line(q + q[:2], WL, .009)
FLAP = {11: 17.10, 12: 12.04, 17: 23.075 - 7.25, **dict.fromkeys((13, 14, 15, 16), 7.25)}          # a wide flap low on the white side
def win_cell(h, w, flap=None, z=D.WIN_Z, at=None, lamp=None):
    c = K.Chart(-h, h, Z0, Z1, 200, fac="white", bg=WHITE); paint_wall(c, at); a, b = z
    for g, col in ((.060 if z != D.WIN_Z else .024, (196, 200, 206)), (.016, WL), (.008, (40, 46, 52))): c.rr(-w / 2 - g, a - g, w / 2 + g, b + g, D.R_WIN + g, col)
    if lamp is not None: c.disc(lamp, 2.93, .026, (224, 128, 62), WL, .008)          # door lamp
    if flap is not None:
        line = lambda L, col, q: c.d.line(c.P(L), fill=(*col, 255), width=max(1, round(q * c.du * SS)), joint="curve"); q = R_(flap - .21, flap + .21, 1.40, 1.60, .03); line(q + q[:2], WL, .009); [c.disc(flap + d, 1.50, .016, WL) for d in (-.10, .10)]
    return c
def plain(a, b, sd, marks, taper=False):
    h = (b - a) / 2; m = (a + b) / 2; f = -sd; c = K.Chart(-h, h, Z0, Z1, 200, fac="white", bg=WHITE); paint_wall(c, (m, f) if taper else None); u = lambda x: (x - m) * f; poly = lambda L, col: c.poly([(u(p), z) for p, z in L], col); line = lambda L, col, w: c.d.line(c.P([(u(p), z) for p, z in L]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
    for k, x, *r in marks:
        if k == "sign": sign(poly, lambda p, z, t, q, col: c.text(u(p), z, t, q, INTER % "Bold", col), x, *r)
        elif k == "type": K.kise(c, u(x), 1.30, r[0], .070, (70, 74, 82))
        elif k == "hatch": hatch(line, x)
        elif k == "lamp": c.disc(u(x), 2.93, .026, (224, 128, 62), WL, .008)
        elif k == "chair": chair(poly, x, f)
        elif k == "clover": clover(poly, x)
    return c
def leaf(w, sd):
    h = w / 2; c = K.Chart(-h, h, *D.DOOR_Z, 200, fac="white", bg=WHITE); paint_wall(c); poly = lambda L, col: c.poly(L, col); line = lambda L, col, q: c.d.line(c.P(L), fill=(*col, 255), width=max(1, round(q * c.du * SS)), joint="curve")
    leaf_art(poly, line, 0, w); z0, z1 = D.DOOR_Z; outline(line, [(-h + .004, z0 + .002), (h - .004, z0 + .002), (h - .004, z1 - .004), (-h + .004, z1 - .004)], .012); return c
RIM, TREAD, BAY = (226, 227, 230), (44, 46, 50), (190, 192, 194)
def tread(w):
    """The black top of a step, as it hangs: fine ribs along it against slipping"""
    z1 = D.STEP_HINGE[1]; c = K.Chart(-w / 2, w / 2, z1 - D.STEP_OUT, z1 - D.STEP_STRIP, 90, 360, fac="step", bg=TREAD)
    for z in np.arange(z1 - D.STEP_OUT + .012, z1, .0115): c.hline(z, (58, 60, 65), .004)
    return c
def rim(w):
    """The light front edge of a step: the joints of its corner pieces, with a screw on either side, and two more between"""
    h = w / 2 - .012; c = K.Chart(-h, h, -.002, D.STEP_T + .002, 240, 700, fac="steprim", bg=RIM)
    for e in (-1, 1): c.vline(e * (h - .075), (150, 152, 156), .005); [c.disc(e * (h - q), .021, .0045, (74, 76, 80)) for q in (.060, .090)]
    [c.disc(x, .021, .0045, (74, 76, 80)) for x in (-.21, .21) if h > .4]; c.hline(0, (176, 178, 182), .006); return c
def bay(w):
    """The back of the recess: two panels with the joint between them, and the drive's shade under the plate"""
    z0, z1 = D.STEP_Z; h = w / 2; c = K.Chart(-h, h, z0, z1, 150, 300, fac="steprim", bg=BAY); c.rect(-9, 1.105, 9, 9, (168, 170, 172)); c.rect(-9, 1.225, 9, 9, (120, 122, 125)); c.hline(1.062, (112, 114, 117), .006); c.hline(z0 + .004, (140, 142, 146), .010)
    for e in (-1, 1): c.vline(e * (h - .055), (134, 136, 139), .005); [c.disc(e * (h - .030), z, .006, (104, 106, 110)) for z in (1.02, 1.16)]
    c.rr(-.06, 1.082, .02, 1.096, .005, (78, 80, 84)); return c
_E = dict(a=[1.20, 2.75, 3.83, 5.12], b=[15.39, 16.68, 17.77, 19.32]); _M = {     # joints between the covers, dark louvres (from, to, lower, upper), fine slots, small doors: along the car
    12: ([5.72, 6.64, 7.15, 8.22, 8.86, 10.02, 10.97, 11.41, 12.27, 13.41, 13.86, 14.48], [(10.10, 10.90, .37, .78), (11.47, 12.20, .37, .78), (12.34, 13.34, .37, .78)], [(5.16, 6.60), (7.19, 9.98), (11.00, 11.38), (13.90, 15.35)], [6.90, 13.63]),
    13: ([5.72, 6.70, 7.16, 8.28, 9.34, 10.02, 10.87, 12.00, 13.40, 13.86], [(7.24, 8.21, .44, .68), (8.33, 9.30, .44, .68), (10.07, 10.81, .37, .78), (10.93, 11.94, .37, .78)], [(5.16, 6.66), (9.38, 9.98), (12.04, 13.36), (13.90, 15.35)], [6.93, 13.63]),
    15: ([5.72, 6.70, 7.16, 8.28, 9.34, 10.02, 10.87, 12.01, 12.30, 13.60], [(7.24, 8.21, .44, .68), (8.33, 9.30, .44, .68), (10.07, 10.81, .37, .78), (10.93, 11.94, .37, .78)], [(5.16, 6.66), (9.38, 9.98), (12.34, 15.35)], [6.93, 12.15]),
    16: ([5.72, 6.64, 6.98, 8.00, 8.70, 10.05, 10.87, 11.40, 12.27, 13.41, 13.86], [(10.12, 10.81, .37, .78), (11.47, 12.20, .37, .78), (12.34, 13.34, .37, .78)], [(5.16, 6.60), (7.02, 10.00), (10.91, 11.36), (13.90, 15.35)], [6.81, 13.63])}; _M[14] = _M[13]
_C = dict(b1=([15.28, 16.02, 17.02, 18.00, 19.36, 20.40, 21.83], [(13.79, 14.80, .37, .78), (15.32, 15.96, .37, .78)], [(21.90, 22.32)], [15.07]))
_T = lambda q: 23.075 - q
_C17 = ([_T(q) for q in (1.20, 2.75, 3.83, 5.12, 5.72, 6.40, 7.09, 7.78, 8.28, 9.15)], [(_T(b), _T(a), .37, .78) for a, b in ((6.45, 7.05), (8.33, 9.09))], [(_T(b), _T(a)) for a, b in ((5.16, 6.36), (7.13, 7.74), (.55, 1.10))], [_T(8.03)])
def skirt(cab, no):
    c = K.Chart(0, 24, D.LOW[-2][1] - .005, Z0, 105, 150, fac="white", bg=SKIRT); L, B = (150, 154, 161), (110, 113, 120); c.rect(-1, Z0 - .012, 26, Z0, (128, 132, 139)); rect = lambda a, b, u, v, col: c.rect(a, u, b, v, col)
    E, dk, fi, sm = (_C["b1"] if no == 11 else _C17) if cab else _M[no]; bg = (18.24, 21.56) if cab else None; E = E if cab else _E["a"] + E + _E["b"]; over = lambda x: any(b - D.WELL < x < b + D.WELL for b in (D.CAB_BOGIES if cab else D.MID_BOGIES))
    for x in E: c.vline(x, L, .012); [c.disc(x + q, z, .012, B) for q in (-.07, .07) for z in ((Z0 - .05, .23) if not over(x) else (Z0 - .05, .74, .60))]
    for x in np.arange(.4, 23, .43): c.disc(x, Z0 - .05, .011, B); over(x) or c.disc(x, .215, .011, B)
    for b in D.CAB_BOGIES if cab else D.MID_BOGIES: [c.rect(b + q, .697, b + w, .705, L) for q, w in ((-1.97, -.42), (.66, 1.96))]
    for a, b, u, v in dk: panel_grille(rect, a, b, u, v, 1)
    for a, b in fi: panel_grille(rect, a, b, .27, .84, 0)
    for x in sm: c.rr(x - .11, .52, x + .11, .74, .02, None, line=L, lw=.010); c.rect(x - .05, .66, x + .05, .68, DARK)
    return c
_R = [(D.width(Z1), Z1)] + [p for p in D.UP if p[1] > Z1 + .004]; _R = np.array(_R); ARC = np.r_[0, np.cumsum(np.hypot(*np.diff(_R, axis=0).T))]; ARCY = lambda y: float(np.interp(-y, -_R[:, 0], ARC))
def roof(cab, no):
    """from the wall's top edge (v = 0) to the middle: the silver line, the pink-red with the grey mats to walk on near the car ends, a joint near each end"""
    c = K.Chart(0, 24, 0, ARC[-1], 50, 110, fac="white", bg=AKANE); c.rect(-1, -1, 25, float(np.interp(D.PINK_Z, _R[:, 1], ARC)), SILVER); g = (150, 153, 160); m = ARCY(1.02)
    for a, b in ([(19.2, 22.55)] if no == 11 else [(23.075 - 1.85, 22.55)] if cab else [(.52, 1.85)] * (no != 16) + [(18.65, 19.98)] * (no != 12)): c.rect(a, m, b, ARC[-1] + 1, g)
    if no in (12, 16): c.rect(14.9 if no == 12 else .4, ARCY(.84), 20.1 if no == 12 else 5.6, ARC[-1] + 1, g)
    if not cab: c.rect(2.0 if no != 16 else 5.8, ARCY(.40), 18.5 if no != 12 else 14.7, ARCY(.16), STRIP)
    e = float(np.interp(D.PINK_Z, _R[:, 1], ARC)) + .01; V = lambda x, col, w: c.rect(x - w / 2, e, x + w / 2, ARC[-1] + 1, col)
    for x in ((22.6,) if cab else (.42, 20.08)): V(x, RD, .02)
    for x in np.arange(16.6 if cab else 4.4, 22, 4.1): V(x, mix(AKANE, (0, 0, 0), .16), .014)
    c.hline(ARCY(1.13), mix(AKANE, (0, 0, 0), .16), .010); return c
def assign(car, lay, info, log):
    T, M = car.T, car.M; n = lay.n; name = info["name"]; no = int(name[3:5]); cab = no in (11, 17); C = {}; R = [None] * len(T); c_ = T.mean(1); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]
    def chart(k, f):
        if k not in C: C[k] = f()
        return k
    P, dl, win = D.plan(name); marks = {-1: {}, 1: {}}; mid = (win[0][0] + win[-1][1]) / 2
    def put(x, *m):
        for i, (a, b, w) in enumerate(P):
            if w is None and a + .16 < x < b - .16: [marks[s].setdefault(i, []).append((m[0], x, *m[1:])) for s in (-1, 1)]; return True
    for d, w in dl:                                   # number plate and sign beside each door, towards the windows where the display leaves room, and the small flap on its other side
        s = 1 if not cab or no == 11 else -1; k = d + s * (w / 2 + .17); put(k, "sign", no, s) or put(d - s * (w / 2 + .17), "sign", no, -s) or log(f"no room for the number plate at the door at {d:.2f} m")
        h = -1 if not cab else 1; put(d + h * (w / 2 + .75), "hatch") or put(d + h * (w / 2 + .45), "hatch")
    if no == 12: put(dl[0][0] + dl[0][1] / 2 + .17, "chair")
    if no == 11: put(dl[0][0] - dl[0][1] / 2 - .35, "clover")
    lamp = {11: 14.76, 12: 11.08, 13: 4.31, 17: 23.075 - 8.24}.get(no, 11.19)
    for x in ({11: (22.25, 20.3), 17: (22.0, 20.4), 12: (5.6,)}.get(no, (19.2,))):
        if put(x, "type", NUM[no]): break
    else: log("no room for the type number")
    off = 0.0; skin = np.isin(M, ["white", "akane", "silver", "cover", "cabgl"]); door = np.isin(car.N, list(car.door)); xb = D.CAB_LEN if cab else D.MID_LEN; flat = {m: K.Chart(0, .1, 0, .1, 80, fac="white", bg=q) for m, q in (("white", WHITE), ("akane", AKANE), ("silver", SILVER), ("cover", SKIRT), ("step", TREAD), ("steprim", RIM))}; bays = [(d, D.STEP_W[w]) for d, w in dl] + [(D.CREW_X, D.CREW_STEP)] * cab
    for i in range(len(T)):
        m = M[i]; x = c_[i, 0]; sd = 1 if c_[i, 1] > 0 else -1
        def one(): return (chart(("flat", m), lambda: flat[m]), None, m)
        if m == "dest": k = np.isclose(X[i], X[i].max()); R[i] = (None, np.stack([(k if sd < 0 else ~k).astype(float), np.isclose(Z[i], Z[i].min(), atol=.01).astype(float)], -1), "display_side_destination"); continue
        if m == "wheel" and abs(n[i, 1]) > .9 and np.ptp(X[i]) > 0:
            bc = min(D.CAB_BOGIES if cab else D.MID_BOGIES, key=lambda q: abs(q - x)); xc = bc + (1.25 if x > bc else -1.25); R[i] = (chart("wheel", lambda: K.Painter.wheel(FAKE) and FAKE.C["wheel"]), np.c_[X[i] - xc, Z[i] - .43] / .46, m); continue
        if m in ("step", "steprim"):                      # the steps and their recesses, as they are with the doors shut
            d, w = min(bays, key=lambda q: abs(q[0] - x)); u = (X[i] - d) * -sd; yh, zh = D.STEP_HINGE; y = np.abs(Y[i])
            if m == "step" and abs(n[i, 1]) > .9 and np.abs(y - yh).max() < .002: R[i] = (chart(("tread", w), lambda: tread(w)), np.c_[u, Z[i]], m)
            elif m == "steprim" and abs(n[i, 2]) > .99 and np.abs(Z[i] - zh + D.STEP_OUT).max() < .002: R[i] = (chart(("rim", w), lambda: rim(w)), np.c_[u, yh - y], m)
            elif m == "steprim" and abs(n[i, 1]) > .9 and np.abs(y - D.width(D.STEP_Z[1]) + D.STEP_DEEP).max() < .002: R[i] = (chart(("bay", w), lambda: bay(w)), np.c_[u, Z[i]], m)
            else: R[i] = one()
            continue
        if not skin[i]: R[i] = (None, None, "glass_inner" if m == "glass" else m); continue
        if cab and X[i].max() <= D.NOSE_LEN + 1e-4 and Z[i].min() > .10:
            if X[i].min() < N.xs[0] - 1e-4: R[i] = one(); continue
            e = [(p[1], p[2]) for p in T[i]]; t = [t_at(*p) for p in T[i]]; dd = max(np.hypot(*(np.array([abs(p[1]), p[2]]) - N.at(min(p[0], D.NOSE_LEN - 1e-6), min(q, SF.nt - 1e-6))[1:])) for p, q in zip(T[i], t))
            if dd > (.075 if door[i] else .02) or abs(n[i, 0]) > .96 and X[i].min() > 5 and not door[i]: R[i] = one(); continue          # sides of the doorway, plough
            if X[i].min() > FX - 1e-3 and min(t) > D.T_D - .5 and Z[i].min() > Z0 - .003 and Z[i].max() < 3.115: R[i] = (chart(("flank", sd), lambda: flank(sd, no)), np.c_[-sd * X[i], Z[i]], m); continue
            R[i] = (chart(("nose", sd), lambda: nose(sd, no)), np.c_[-sd * U(X[i]), V(np.array(t))], m); continue
        if m == "cover": R[i] = (chart("skirt", lambda: skirt(cab, no)), np.c_[np.clip(X[i] - off, 0, 24), Z[i]], m) if not door[i] and X[i].min() > .3 and np.ptp(X[i]) > .01 and x > (D.NOSE_LEN if cab else 0) else one(); continue
        dy = np.abs(np.abs(Y[i]) - [D.width(z) for z in Z[i]]); on = abs(n[i, 1]) > .25 and Z[i].min() > Z0 - .01 and Z[i].max() < Z1 + .002
        if on and door[i] and m != "cover": d, w = min(dl, key=lambda q: abs(q[0] - x)); R[i] = (chart(("leaf", w), lambda: leaf(w, sd)), np.c_[(X[i] - d) * -sd, Z[i]], m); continue
        if on and dy.max() < .004:
            j = next((j for j, (a, b, w) in enumerate(P) if a - 1e-3 <= X[i].min() and X[i].max() <= b + 1e-3), None)
            if j is None or P[j][2] is None and j not in marks[sd] and not (cab and P[j][0] < 17.0): R[i] = (chart("plain", lambda: plain(0, .1, 1, [])), np.c_[np.zeros(3), Z[i]], m); continue
            a, b, w = P[j]
            if w: h = round((b - a) / 2, 3); g = round((w[1] - w[0]) / 2, 3); q = (w[0] + w[1]) / 2; o = FLAP[no] - q; o = round(o, 3) if abs(o) <= D.CELL + .02 else None; tp = cab and a < 17.0; la = round(lamp - q, 3) if abs(lamp - q) < D.CELL else None; R[i] = (chart(("win", g, o, la, w[2], round(q, 3) if tp else None), lambda: win_cell(D.CELL + .01, 2 * g, None if o is None else float(np.clip(o, -.26, .26)), tuple(w[2:]), (q, 1) if tp else None, la)), np.c_[X[i] - q, Z[i]], m)
            else: R[i] = (chart(("panel", sd, j), lambda: plain(a, b, sd, marks[sd].get(j, []), cab and a < 17.0)), np.c_[(X[i] - (a + b) / 2) * -sd, Z[i]], m)
            continue
        if m in ("akane", "silver") and abs(n[i, 2]) > .15 and abs(n[i, 0]) < .05 and np.ptp(X[i]) > .5 and np.abs(np.interp(np.abs(Y[i]), _R[::-1, 0], _R[::-1, 1]) - Z[i]).max() < .004: R[i] = (chart("roof", lambda: roof(cab, no)), np.c_[np.clip(X[i] - off, 0, 24), np.interp(-np.abs(Y[i]), -_R[:, 0], ARC)], m); continue
        R[i] = one()
    return SimpleNamespace(C=C, notes={}), R
SAME = (250, 250, 248)
class _F:
    def __init__(s): s.C = {}; s.sp = SPEC
    def chart(s, k, f): s.C.setdefault(k, None); s.C[k] = f(); return k
def lay(car): return SimpleNamespace(n=K.normals(car.T)[0])
K.assign = assign; K.Layout = lay; K.seat_parts = K.hang_parts = K.front_displays = lambda car, log: None
def tidy(car, log): car.drop(K.normals(car.T)[1] < 1e-9)
K.tidy = tidy
CARS = {f: dict(name=f) for f, *_ in D.FORMATION}; SKIN = ("white", "akane", "silver", "cover", "screen", "cabgl", "head", "headoff", "tail", "tailoff")
def surface(car):
    """Corner directions of the skin, taken from the smooth surface instead of the flat faces: the nose from its own shape, the rest from the body section"""
    out = np.full(car.T.shape, np.nan); F = np.linspace(0, SF.nt, SF.nt * 10 + 1); foot = D.FOOT * 10; cab = car.T[:, :, 0].max() > 22; end = D.NOSE_LEN if cab else -9; skin = np.isin(car.M, SKIN); far = car.T[:, :, 0].max(1)
    def put(k, X, tol):
        P = car.T[k].reshape(-1, 3); r = np.full(P.shape, np.nan); xr = X(P)
        for x in np.unique(xr):
            x_ = float(np.clip(x, .012, D.NOSE_LEN)); a, b = max(x_ - .010, .012), min(x_ + .010, D.NOSE_LEN); c = SF.half(x_, F); dx = (SF.half(b, F) - SF.half(a, F)) / (b - a) * float(np.clip((D.NOSE_LEN - x_) / .5, 0, 1)); dt = np.gradient(c, axis=0); dt[foot] = c[foot] - c[foot - 1]
            q = np.stack([-(dt[:, 0] * dx[:, 1] - dt[:, 1] * dx[:, 0]), -dt[:, 1], dt[:, 0]], -1); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-12; w_ = float(np.interp(x_, [.03, .25], [28, 0])); q = gaussian_filter1d(q, w_, axis=0, mode="nearest") if w_ > .5 else q; j = np.where(xr == x)[0]; w = np.c_[np.abs(P[j, 1]), P[j, 2]]; d = np.linalg.norm(w[:, None] - c[None], axis=2); m = d.argmin(1); v = q[m].copy(); v[:, 1] *= np.where(P[j, 1] < 0, -1, 1)
            v[np.abs(P[j, 1]) < 1e-6, 1] = 0; v /= np.linalg.norm(v, axis=1)[:, None] + 1e-12; v[d.min(1) > tol] = np.nan; r[j] = v
        return P, r
    if cab:
        k = np.where(skin & (far <= end + 1e-4))[0]; P, r = put(k, lambda P: np.round(P[:, 0], 4), .065); r[P[:, 0] < D.XS[0] - 1e-4] = (-1, 0, 0); out[k] = r.reshape(-1, 3, 3)
    n = lay(car).n; k = np.where(np.isin(car.M, ("white", "akane", "silver", "cover")) & (far > end + 1e-4) & (np.abs(n[:, 0]) < .1))[0]; P, r = put(k, lambda P: np.full(len(P), D.NOSE_LEN), .008); r = r.reshape(-1, 3, 3); fl = car.T[k]; dl = np.isin(car.N[k], list(car.door)) & (car.M[k] != "cover")
    if dl.any():                                          # the door leaves lie a little behind the side: the same directions
        q = car.T[k].copy(); q[..., 1] += np.sign(q[..., 1]) * D.DI; T_ = car.T; car.T = T_.copy(); car.T[k] = q; _, z = put(k, lambda P: np.full(len(P), D.NOSE_LEN), .008); car.T = T_; r[dl] = z.reshape(-1, 3, 3)[dl]
    bad = np.isnan(r).any((1, 2)) | ((r.mean(1) * n[k]).sum(1) ** 2 < .8); r[bad] = np.nan; out[k] = r; return out
SPEC = K.Spec(livery={}, cars=CARS, body=(), leaves=(), nose=SKIN, displays=("dest",), face=None, fac={m: SAME for m in ("white", "akane", "silver", "cover", "step", "steprim")}, base={m: SAME for m in (*SKIN, "step", "steprim")}); SPEC.surface = surface; SPEC.soft = ("shield", "red", "gasket", "steprim")
FAKE = _F()
if __name__ == "__main__": S.run(SPEC, sys.argv)
