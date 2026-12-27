"""Pictures for the E5 set.
usage: python e5_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e5_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (the same colours: this set keeps its own) and OUT_DIR/flat (no picture).
The set has its own body, so the places of the drawing come straight from the generator instead of being read from the triangles."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit")]
import numpy as np
from scipy.ndimage import gaussian_filter1d
from types import SimpleNamespace
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box
import e5_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS, PAD
N, SF = D.N, D.SURF
GREEN, PINK, WHITE, SKIRT = D.GREEN, D.PINK, D.WHITE, D.SKIRT
mix = lambda a, b, k: tuple(int(round(p * (1 - k) + q * k)) for p, q in zip(a, b)); GL, GD, WL = mix(GREEN, (255, 255, 255), .30), mix(GREEN, (0, 0, 0), .38), (176, 180, 187); DARK, STRIP = (30, 33, 38), (84, 82, 88)
SETNO, NUM = "U2", dict(zip(range(1, 11), "E523-2 E526-102 E525-2 E526-202 E525-402 E526-302 E525-102 E526-402 E515-2 E514-2".split()))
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
def inside(m, x, t, d):
    """Small step (up is plus) that keeps the corners on the edges of the stripe within their own colour, so that no mixed line shows along them"""
    lo = np.where(x < D.PINKL[0][0], D.GRN, np.interp(x, [q[0] for q in D.PINKL[:-1]], [q[1] for q in D.PINKL[:-1]])); g = np.abs(t - D.GRN) < .02; k = np.abs(t - lo) < .05
    return d * (g if m == "green" else -1. * k if m == "white" else (1. * (k & ~g) - 1. * (g & ~k)) if m == "pink" else 0. * t)
FX = 11.5                 # from here back the sides are drawn straight on, as the nose is nearly flat there
def nose(sd, no):
    f = -sd; c = K.Chart(*sorted((f * UX[0], f * UX[-1])), V(SF.nt), 0, 150, fac="white", bg=WHITE); P = lambda L: [(f * U(x), V(t)) for x, t in L]
    XX = np.linspace(D.XS[0], D.NOSE_LEN, 160); band = lambda t0, t1, col, x0=0, x1=99: c.poly(P([(x, t0) for x in XX if x0 <= x <= x1] + [(x, t1) for x in XX[::-1] if x0 <= x <= x1]), col)
    band(0, D.GRN, GREEN); c.poly(P(D.fine(D.PINKL)), PINK); band(D.BOLT, D.FOOT, SKIRT, 3.38); band(D.FOOT, SF.nt, (74, 76, 81), 1.0)
    def pen(L, col, w): c.d.line(c.P(P(L)), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
    zf = lambda L, col, a=255: c.poly(P([(x, side_t(x, z)) for x, z in D.fine(L, .06)]), col, a); zl = lambda L, col, w: pen([(x, side_t(x, z)) for x, z in D.fine(L, .06)] + [(L[0][0], side_t(*L[0]))], col, w)
    pen(D.SEAM, DARK, .016)                                                                    # edge of the coupler cover
    pen([(D.XS[0], .02), (D.SEAM[0][0], .02)], mix(GREEN, (0, 0, 0), .30), .012); pen([(D.XS[0], SF.nt - .02), (D.SEAM[-1][0], SF.nt - .02)], (150, 154, 161), .012)          # the joint between its halves
    # bolt line, covers over the bogie and the panels behind it
    B = D.BOLT; pen([(3.38, B), (D.NOSE_LEN, B)], (120, 124, 131), .010)
    for x in np.arange(3.5, D.NOSE_LEN, .30): c.disc(f * U(x), V(B + .10), .012, (96, 99, 106))
    for x in (3.38, 4.64, 6.03, 7.31, 7.70, 8.76, 9.82, 10.69, 11.26, 12.42): pen([(x, B), (x, D.FOOT)], (150, 154, 161), .010)
    grille = lambda x0, x1, z0, z1, k: panel_grille(lambda a, b, u, v, col: zf([(a, u), (b, u), (b, v), (a, v)], col), x0, x1, z0, z1, k)
    for a, b, q, r, k in ((5.03, 5.92, .60, .73, 0), (5.03, 5.92, .42, .55, 0), (6.16, 7.14, .60, .73, 0), (7.76, 8.72, .30, .70, 0), (8.82, 9.78, .30, .70, 0), (9.86, 10.64, .28, .72, 1), (10.74, 11.22, .30, .70, 0)): grille(a, b, q, r, k)
    for a, b in ((3.72, 4.30), (6.22, 6.80)): zl([(a, .19), (b, .19), (b, .54), (a, .54)], (150, 154, 161), .012)
    zl([(2.62, .20), (3.26, .20), (3.26, .46), (2.70, .47)], (150, 154, 161), .010); zf([(4.93, .52), (5.03, .52), (5.03, .56), (4.93, .56)], DARK)
    for a in (5.32, 5.86): zl(D.rrect(a, a + (.30 if a < 5.5 else .20), .885, .965, .04, seg=3), (168, 172, 179), .010)
    for q in (D.curve(D.SIDEP, 4),): c.poly(P(D.grow(q, .02).exterior.coords), (22, 34, 46), 175)
    from shapely import affinity
    pane = D.rounded([(x, -t) for x, t in D.PANE[::-1]] + D.PANE[1:-1], .03); c.poly(P(D.grow(pane, .02).exterior.coords), (24, 38, 50), 160); q = list(pane.exterior.coords)[:-1]; k = next(i for i in range(len(q)) if q[i - 1][1] < 0 <= q[i][1]); pen([p for p in q[k:] + q[:k] if p[1] >= 0], (92, 98, 106), .010)
    if sd > 0:                                                                                 # set number, upper corner of the pane on the left as seen from the front
        F = ImageFont.truetype(INTER % "MediumItalic", 200); m = Image.new("L", (420, 220), 0); ImageDraw.Draw(m).text((20, 10), SETNO, font=F, fill=255); m = m.crop(m.getbbox()); h = .16 * c.du * SS; m = m.resize((round(m.width * .062 / .13 * h / m.height), round(h)), Image.LANCZOS)
        m = m.rotate(90, expand=True, resample=Image.BICUBIC); x, y = c.P(P([(6.72, 2.62)]))[0]; c.im.paste((206, 226, 236, 255), (round(x - m.width / 2), round(y - m.height / 2)), m)
    a = np.array(c.im); e = PAD * SS; a[:e + 2] = a[e + 2]; a[-e - 2:] = a[-e - 3]; a[:, :e + 2] = a[:, e + 2:e + 3]; a[:, -e - 2:] = a[:, -e - 3:-e - 2]; c.im = Image.fromarray(a); c.d = ImageDraw.Draw(c.im); return c          # colours carried on past the edges
def panel_grille(rect, x0, x1, z0, z1, k):
    """k 0: rows of fine slots in the panel; 1: dark louvres"""
    if k: rect(x0, x1, z0, z1, (74, 77, 83)); [rect(x0, x1, z, z + .016, (128, 132, 138)) for z in np.arange(z0 + .02, z1 - .01, .042)]
    else:
        for q in np.arange(z0, z1 - .05, .135): [rect(x, x + .016, q + .02, min(q + .115, z1), (170, 174, 180)) for x in np.arange(x0 + .02, x1 - .02, .036)]
def paint_wall(c):
    c.rect(-99, Z0, 99, P0, WHITE); c.rect(-99, P0, 99, P1, PINK); c.rect(-99, P1, 99, 9, GREEN); c.rect(-99, Z0, 99, Z0 + .010, WL)
R_ = lambda a, b, z0, z1, r: D.rrect(a, b, z0, z1, r, seg=4)
def shade(z): return GD if z > P1 else mix(PINK, (0, 0, 0), .3) if z > P0 else WL
def outline(line, L, w):
    """A drawn edge that is dark green on the green, dark pink on the stripe and grey on the white"""
    L = L + L[:1]
    for (a, z0), (b, z1) in zip(L, L[1:]):
        cut = sorted([0, 1] + [(q - z0) / (z1 - z0) for q in (P0, P1) if min(z0, z1) < q < max(z0, z1)]); [line([(a + (b - a) * p, z0 + (z1 - z0) * p), (a + (b - a) * q, z0 + (z1 - z0) * q)], shade(z0 + (z1 - z0) * (p + q) / 2), w) for p, q in zip(cut, cut[1:])]
def leaf_art(poly, line, xc, w, xw=None):
    """A passenger door: window with its rubber, handle, sill"""
    a, b = xc - w / 2, xc + w / 2; xw = xc if xw is None else xw; poly([(a, 1.26), (b, 1.26), (b, 1.285), (a, 1.285)], (120, 124, 131))
    for g, col in ((.030, GD), (.014, DARK), (0, (24, 38, 42))): poly(R_(xw - .195 - g, xw + .195 + g, 2.375 - g, 2.955 + g, .09 + g), col)
    poly([(xw - .15, 2.70), (xw + .15, 2.82), (xw + .15, 2.89), (xw - .15, 2.77)], (48, 66, 72)); line(R_(b - .10, b - .06, 1.52, 1.66, .015) + [R_(b - .10, b - .06, 1.52, 1.66, .015)[0]], WL, .008)
def sign(poly, text, x, no, k):
    """Car number on its grey plate and the no smoking sign, k: +1 when the sign stands on the far side of the plate at higher x"""
    poly([(x - .095, 2.945), (x + .095, 2.945), (x + .095, 3.145), (x - .095, 3.145)], (150, 154, 160)); text(x, 3.045, str(no), .125 if no < 10 else .095, (250, 250, 250)); x += .19 * k; z = 3.045; q = np.radians(np.arange(0, 360, 20)); g = lambda r: [(x + r * np.cos(a), z + r * np.sin(a)) for a in q]
    poly(g(.062), (206, 56, 52)); poly(g(.046), (250, 250, 250)); poly([(x - .034, z - .008), (x + .022, z - .008), (x + .022, z + .008), (x - .034, z + .008)], (60, 63, 70)); poly([(x - .040, z + .026), (x - .026, z + .040), (x + .040, z - .026), (x + .026, z - .040)], (206, 56, 52))
def clover(poly, x, z=3.045):
    q = np.radians(np.arange(0, 360, 20))
    for r, o, col in ((.062, .052, (236, 240, 232)), (.050, .048, (96, 176, 84))): [poly([(x + dx * o + r * np.cos(a), z + dz * o + r * np.sin(a)) for a in q], col) for dx, dz in ((-1, 1), (1, 1), (-1, -1), (1, -1))]
def flank(sd, no):
    """Side of the nose from FX back, with the crew door and the first passenger door"""
    f = -sd; c = K.Chart(*sorted((f * FX, f * D.NOSE_LEN)), Z0, 3.47, 200, fac="white", bg=GREEN); X = np.linspace(FX, D.NOSE_LEN, 40); lo = [(x, N.at(x, D.PNK)[2]) for x in X]; hi = [(x, N.at(x, D.GRN)[2]) for x in X]; poly = lambda L, col: c.poly([(f * x, z) for x, z in L], col)
    poly([(FX - 1, Z0 - .1)] + [(FX - 1, lo[0][1])] + lo + [(20, lo[-1][1]), (20, Z0 - .1)], WHITE); poly([(FX - 1, lo[0][1])] + lo + [(20, lo[-1][1]), (20, hi[-1][1])] + hi[::-1] + [(FX - 1, hi[0][1])], PINK); c.rect(-99, Z0, 99, Z0 + .010, WL)
    line = lambda L, col, w: c.d.line(c.P([(f * x, z) for x, z in L]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve"); text = lambda x, z, t, h, col: c.text(f * x, z, t, h, INTER % "Bold", col)
    a, b = D.CREW_X - .27, D.CREW_X + .27; outline(line, R_(a, b, 1.30, 3.09, .08), .012); poly([(a + .03, 1.27), (b - .03, 1.27), (b - .03, 1.295), (a + .03, 1.295)], DARK)                                     # crew door, its rails, window and handle
    for x in (12.25, 13.13): poly(R_(x - .030, x + .030, 1.46, 2.59, .028), GD); poly(R_(x - .016, x + .016, 1.48, 2.57, .015), (62, 70, 76))
    for g, col in ((.030, GD), (.012, DARK)): poly(R_(D.CREW[0] - g, D.CREW[1] + g, D.CREW[2] - g, D.CREW[3] + g, .09 + g), col)
    poly(R_(12.62, 12.72, 2.21, 2.29, .01), (196, 200, 206)); poly(R_(12.80, 12.90, 2.06, 2.13, .01), (150, 154, 160)); xc, w = D.PASS_X, D.PASS_W; line(R_(xc - w / 2 - .02, xc + w / 2 + .02, 3.235, 3.255, .005), GD, .012); line(R_(a, b, 3.17, 3.19, .005), GD, .010)
    leaf_art(poly, line, xc, w); outline(line, [(xc - w / 2, 1.26), (xc + w / 2, 1.26), (xc + w / 2, 3.17), (xc - w / 2, 3.17)], .014); sign(poly, text, xc + w / 2 + .17, no, 1); hatch(line, 14.78)
    return c
def hatch(line, x):
    q = R_(x - .17, x + .17, 1.40, 1.60, .03); line(q + q[:2], WL, .009)
FLAP = {1: 17.0, 3: 13.5, 5: 15.2, 7: 13.5, 9: 14.9, 10: 17.6, **dict.fromkeys((2, 4, 6, 8), 15.1)}          # a wide flap low on the white side
def win_cell(h, w, flap=None):
    c = K.Chart(-h, h, Z0, Z1, 200, fac="white", bg=GREEN); paint_wall(c); a, b = D.WIN_Z
    for g, col in ((.024, GL), (.016, GD), (.008, (40, 46, 52))): c.rr(-w / 2 - g, a - g, w / 2 + g, b + g, D.R_WIN + g, col)
    if flap is not None:
        line = lambda L, col, q: c.d.line(c.P(L), fill=(*col, 255), width=max(1, round(q * c.du * SS)), joint="curve"); q = R_(flap - .21, flap + .21, 1.40, 1.60, .03); line(q + q[:2], WL, .009); [c.disc(flap + d, 1.50, .016, WL) for d in (-.10, .10)]
    return c
def plain(a, b, sd, marks):
    h = (b - a) / 2; m = (a + b) / 2; f = -sd; c = K.Chart(-h, h, Z0, Z1, 200, fac="white", bg=GREEN); paint_wall(c); u = lambda x: (x - m) * f; poly = lambda L, col: c.poly([(u(p), z) for p, z in L], col); line = lambda L, col, w: c.d.line(c.P([(u(p), z) for p, z in L]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
    for k, x, *r in marks:
        if k == "sign": sign(poly, lambda p, z, t, q, col: c.text(u(p), z, t, q, INTER % "Bold", col), x, *r)
        elif k == "type": K.kise(c, u(x), 1.30, r[0], .070, (70, 74, 82))
        elif k == "hatch": hatch(line, x)
        elif k == "lamp": c.disc(u(x), 3.11, .026, (224, 128, 62), GD, .008)
        elif k == "clover": clover(poly, x)
    return c
def leaf(w, sd):
    h = w / 2; c = K.Chart(-h, h, *D.DOOR_Z, 200, fac="white", bg=GREEN); paint_wall(c); poly = lambda L, col: c.poly(L, col); line = lambda L, col, q: c.d.line(c.P(L), fill=(*col, 255), width=max(1, round(q * c.du * SS)), joint="curve")
    leaf_art(poly, line, 0, w); outline(line, [(-h + .004, 1.262), (h - .004, 1.262), (h - .004, 3.166), (-h + .004, 3.166)], .012); return c
XM = lambda p: (p / 1.5 - 7) / 45.8                      # places along an intermediate car
def skirt(cab, no):
    c = K.Chart(0, 25, D.LOW[-2][1] - .005, Z0, 105, 150, fac="white", bg=SKIRT); L, B = (150, 154, 161), (110, 113, 120); c.rect(-1, Z0 - .012, 26, Z0, (128, 132, 139)); rect = lambda a, b, u, v, col: c.rect(a, u, b, v, col)
    even = no in (2, 4, 6, 8); E = [XM(p) for p in (67, 140, 226, 320, 408, 488, 533, 600, 667, 742, *((838, 915, 955, 1029, 1106) if even else (815, 882, 950, 1015, 1085)), 1150, 1230, 1332, 1416, 1512, 1598, 1630, 1694)]
    for x in E: c.vline(x, L, .012); [c.disc(x + q, z, .012, B) for q in (-.07, .07) for z in (Z0 - .05, .23)]
    for x in np.arange(.4, 25, .43): c.disc(x, Z0 - .05, .011, B); c.disc(x, .215, .011, B)
    dk = {(4, 5), (10, 11), (12, 13), (13, 14), (16, 17)} if even else {(4, 5), (8, 9), (9, 10), (16, 17)}
    for i in range(len(E) - 1):
        a, b = E[i] + .06, E[i + 1] - .06; q = XM(1000)
        if (i, i + 1) in dk: panel_grille(rect, a, b, .28, .72 if i in (4, 16) or even and i == 10 else .54, 1)
        elif i in (0, 5, 6, 7, 10, 11, 14, 19) and b - a > .35: panel_grille(rect, a, b, .28, .70, 0)
        elif i in (2, 17): panel_grille(rect, a + .25 * (i == 2), b, .44, .72, 0)
        elif i in (3, 18): panel_grille(rect, a, b, .60, .74, 0)
        else: c.rr(a + .1, .55, a + .28, .70, .02, None, line=L, lw=.010); c.rect(a + .14, .64, a + .24, .66, DARK)
    for x in (2.50, 5.00, 20.00, 22.50): c.rr(x - .28, .14, x + .28, .54, .01, None, line=L, lw=.012)
    return c
_R = [(D.width(Z1), Z1)] + [p for p in D.UP if p[1] > Z1 + .004]; _R = np.array(_R); ARC = np.r_[0, np.cumsum(np.hypot(*np.diff(_R, axis=0).T))]; ARCY = lambda y: float(np.interp(-y, -_R[:, 0], ARC))
def roof(cab, no):
    """from the wall's top edge (v = 0) to the middle: the dark strips to walk on, a joint near each end"""
    c = K.Chart(0, 25, 0, ARC[-1], 50, 110, fac="white", bg=GREEN); a, b = (15.55 - 1.5, 24.9 - 1.5) if cab else (1.6, 17.3 if no in (3, 7) else 23.4); c.rect(a, ARCY(.56), b, ARCY(.16), STRIP)
    if not cab and no in (3, 7): c.rect(17.9, ARCY(1.12), 24.5, ARCY(.0) + 1, mix(GREEN, (120, 124, 128), .55))
    for x in (.42, 24.58): c.vline(x, GD, .02)
    for x in np.arange(4.4, 24, 4.1): c.vline(x, mix(GREEN, (0, 0, 0), .16), .014)
    c.hline(ARCY(1.30), mix(GREEN, (0, 0, 0), .16), .010); return c
def assign(car, lay, info, log):
    T, M = car.T, car.M; n = lay.n; name = info["name"]; no = int(name[3:5]); cab = no in (1, 10); C = {}; R = [None] * len(T); c_ = T.mean(1); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]
    def chart(k, f):
        if k not in C: C[k] = f()
        return k
    P, dl, win = D.plan(name); marks = {-1: {}, 1: {}}; mid = (win[0][0] + win[-1][1]) / 2
    def put(x, *m):
        for i, (a, b, w) in enumerate(P):
            if w is None and a + .16 < x < b - .16: [marks[s].setdefault(i, []).append((m[0], x, *m[1:])) for s in (-1, 1)]; return True
    for d, w in dl:                                   # number plate and sign beside each door, towards the windows
        s = -1 if d > mid and no not in (5, 9) else 1          # on cars 5 and 9 the last door has its plate on the far side
        if cab and d < D.NOSE_LEN: continue
        if not put(d + s * (w / 2 + .17), "sign", no, s) and not put(d - s * (w / 2 + .17), "sign", no, -s): log(f"no room for the number plate at the door at {d:.2f} m")
        h = -1 if d > mid else 1; put(d + h * (w / 2 + .57), "hatch") or put(d - h * (w / 2 + .57), "hatch")
    if no == 9: put(20.2, "clover")
    for x in [(dl[-1][0] - dl[-1][1] / 2 - .55) if not (cab and no == 10) else 24.6, dl[0][0] + .95, dl[-1][0] + .95, 1.0]:
        if put(x, "type", NUM[no]): break
    else: log("no room for the type number")
    off = 1.5 if cab else 0.0; skin = np.isin(M, ["white", "green", "pink", "cover", "cabgl"]); door = np.isin(car.N, list(car.door)); xb = D.CAB_LEN if cab else D.MID_LEN; flat = {m: K.Chart(0, .1, 0, .1, 80, fac="white", bg=q) for m, q in (("white", WHITE), ("green", GREEN), ("pink", PINK), ("cover", SKIRT))}
    for i in range(len(T)):
        m = M[i]; x = c_[i, 0]; sd = 1 if c_[i, 1] > 0 else -1
        def one(): return (chart(("flat", m), lambda: flat[m]), None, m)
        if m == "dest": k = np.isclose(X[i], X[i].max()); R[i] = (None, np.stack([(k if sd < 0 else ~k).astype(float), np.isclose(Z[i], Z[i].min(), atol=.01).astype(float)], -1), "display_side_destination"); continue
        if m == "wheel" and abs(n[i, 1]) > .9 and np.ptp(X[i]) > 0:
            bc = min(D.CAB_BOGIES if cab else D.MID_BOGIES, key=lambda q: abs(q - x)); xc = bc + (1.25 if x > bc else -1.25); R[i] = (chart("wheel", lambda: K.Painter.wheel(FAKE) and FAKE.C["wheel"]), np.c_[X[i] - xc, Z[i] - .43] / .46, m); continue
        if not skin[i]: R[i] = (None, None, "glass_inner" if m == "glass" else m); continue
        if cab and X[i].max() <= D.NOSE_LEN + 1e-4 and Z[i].min() > .10:
            if X[i].min() < N.xs[0] - 1e-4: R[i] = one(); continue
            e = [(p[1], p[2]) for p in T[i]]; t = [t_at(*p) for p in T[i]]; dd = max(np.hypot(*(np.array([abs(p[1]), p[2]]) - N.at(min(p[0], D.NOSE_LEN - 1e-6), min(q, SF.nt - 1e-6))[1:])) for p, q in zip(T[i], t))
            if dd > (.075 if door[i] else .02) or abs(n[i, 0]) > .96 and X[i].min() > 5 and not door[i]: R[i] = one(); continue          # sides of the doorway, plough
            if X[i].min() > FX - 1e-3 and min(t) > 9.5 and max(t) < D.BOLT + .01: R[i] = (chart(("flank", sd), lambda: flank(sd, no)), np.c_[-sd * X[i], Z[i] + inside(m, X[i], np.array(t), .006)], m); continue
            R[i] = (chart(("nose", sd), lambda: nose(sd, no)), np.c_[-sd * U(X[i]), V(np.array(t)) + inside(m, X[i], np.array(t), .008)], m); continue
        if m == "cover": R[i] = (chart("skirt", lambda: skirt(cab, no)), np.c_[np.clip(X[i] - off, 0, 25), Z[i]], m) if X[i].min() > 1 and np.ptp(X[i]) > .01 and x > (D.NOSE_LEN if cab else 0) else one(); continue
        dy = np.abs(np.abs(Y[i]) - [D.width(z) for z in Z[i]]); on = abs(n[i, 1]) > .25 and Z[i].min() > Z0 - .01 and Z[i].max() < Z1 + .002
        if on and door[i]: d, w = min(dl, key=lambda q: abs(q[0] - x)); R[i] = (chart(("leaf", w), lambda: leaf(w, sd)), np.c_[(X[i] - d) * -sd, Z[i]], m); continue
        if on and dy.max() < .004:
            j = next((j for j, (a, b, w) in enumerate(P) if a - 1e-3 <= X[i].min() and X[i].max() <= b + 1e-3), None)
            if j is None or P[j][2] is None and j not in marks[sd]: R[i] = (chart("plain", lambda: plain(0, .1, 1, [])), np.c_[np.zeros(3), Z[i]], m); continue
            a, b, w = P[j]
            if w: h = round((b - a) / 2, 3); g = round((w[1] - w[0]) / 2, 3); q = (w[0] + w[1]) / 2; o = FLAP[no] - q; o = round(o, 3) if abs(o) <= D.CELL + .02 else None; R[i] = (chart(("win", g, o), lambda: win_cell(D.CELL + .01, 2 * g, None if o is None else float(np.clip(o, -.26, .26)))), np.c_[X[i] - q, Z[i]], m)
            else: R[i] = (chart(("panel", sd, j), lambda: plain(a, b, sd, marks[sd][j])), np.c_[(X[i] - (a + b) / 2) * -sd, Z[i]], m)
            continue
        if m == "green" and abs(n[i, 2]) > .15 and abs(n[i, 0]) < .05 and np.ptp(X[i]) > .5 and np.abs(np.interp(np.abs(Y[i]), _R[::-1, 0], _R[::-1, 1]) - Z[i]).max() < .004: R[i] = (chart("roof", lambda: roof(cab, no)), np.c_[np.clip(X[i] - off, 0, 25), np.interp(-np.abs(Y[i]), -_R[:, 0], ARC)], m); continue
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
CARS = {f: dict(name=f) for f, *_ in D.FORMATION}; SKIN = ("white", "green", "pink", "cover", "screen", "cabgl", "head", "headoff", "tail", "tailoff")
def surface(car):
    """Corner directions of the nose, taken from the smooth surface instead of the flat faces"""
    out = np.full(car.T.shape, np.nan)
    if car.T[:, :, 0].max() < 26: return out
    far = car.T[:, :, 0].max(1); k = np.where(np.isin(car.M, SKIN) & (far <= D.NOSE_LEN + 1e-4) & ~((car.M == "cover") & (far < 3.36)))[0]; P = car.T[k].reshape(-1, 3); r = np.full(P.shape, np.nan); F = np.linspace(0, SF.nt, SF.nt * 10 + 1); xr = np.round(P[:, 0], 4); foot = D.FOOT * 10
    for x in np.unique(xr):
        x_ = max(x, .012); a, b = max(x_ - .010, .012), min(x_ + .010, D.NOSE_LEN); c = SF.half(x_, F); dx = (SF.half(b, F) - SF.half(a, F)) / (b - a) * float(np.clip((D.NOSE_LEN - x_) / .5, 0, 1)); dt = np.gradient(c, axis=0); dt[foot] = c[foot] - c[foot - 1]
        q = np.stack([-(dt[:, 0] * dx[:, 1] - dt[:, 1] * dx[:, 0]), -dt[:, 1], dt[:, 0]], -1); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-12; w_ = float(np.interp(x_, [.03, .25], [28, 0])); q = gaussian_filter1d(q, w_, axis=0, mode="nearest") if w_ > .5 else q; j = np.where(xr == x)[0]; w = np.c_[np.abs(P[j, 1]), P[j, 2]]; d = np.linalg.norm(w[:, None] - c[None], axis=2); m = d.argmin(1); v = q[m].copy(); v[:, 1] *= np.where(P[j, 1] < 0, -1, 1)
        v[np.abs(P[j, 1]) < 1e-6, 1] = 0; v /= np.linalg.norm(v, axis=1)[:, None] + 1e-12; v[d.min(1) > .065] = np.nan; r[j] = v
    r[P[:, 0] < D.XS[0] - 1e-4] = (-1, 0, 0); out[k] = r.reshape(-1, 3, 3); return out
SPEC = K.Spec(livery={}, cars=CARS, body=(), leaves=(), nose=SKIN, displays=("dest",), face=None, fac={m: SAME for m in ("white", "green", "pink", "cover")}, base={m: SAME for m in SKIN}); SPEC.surface = surface; SPEC.soft = ("shield", "red", "gasket")
FAKE = _F()
if __name__ == "__main__": S.run(SPEC, sys.argv)
