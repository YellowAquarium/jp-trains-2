"""Pictures for the six JR West 223 sets.
usage: python jrw223_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from jrw223_lowpoly.py and is named after the set (223-2000 and so on). Writes OUT_DIR/full,
OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit")]
import numpy as np
import glbio, setkit as S, texkit as K
from texkit import SS, INTER, Chart, SEAM, SOFT, HI, RUBBER, GLASS, GLASS_A, DARK, SHADE
from PIL import Image, ImageDraw
import jrw223_lowpoly as D

VAR = re.search(r"223-(\d+)", sys.argv[1] if len(sys.argv) > 1 else "223-2000")[1]
V = D.VARIANTS[VAR]; UP = bool(V.get("cab")); HANWA = V["livery"] == "hanwa"
if UP: D.XFZ[:] = D.XFZ_UP; D.WS0, D.WS1, D.KPLAN = 1.93, 3.45, 0.03
STEEL, LEDGE = (192, 196, 202), (170, 174, 180)
# real cars whose numbers the models carry: (numbers in car order, set number shown in the through door's window)
TYPES = {
    "0": ("222-1 223-1 223-101 223-1", ""),
    "2500": ("222-2510 223-2507 223-6 223-2510", ""),
    "2000": ("222-2013 223-2006 223-2031 223-2030 222-2006 223-2029 223-2028 223-3013 222-2006 222-3021 223-2015 223-3006", "W15 V8"),
    "1000": ("222-1005 223-1008 223-1014 223-1013 223-1007 223-1012 223-1011 223-1005", "W3"),
    "5000": ("222-5005 223-5005", "P5"),
    "5500": ("222-5508 223-5508", "F8")}[VAR]

# ---------------------------------------------------------------- side
POST = (30, 32, 35)
def window(c, x0, x1, z0, z1, r, bars=(), frame=True, gasket=0.026, glass=GLASS, ga=GLASS_A, poly=None):
    """black rubber, a slim bright edge, clear pane. The long bands get their posts and the opening sashes"""
    w, g = x1 - x0, gasket; sash = 1.2 < w; band = w > 3
    if frame and z1 - z0 > .8:
        c.rr(x0 - .030, z0 - .030, x1 + .030, z1 + .030, r + .03, SEAM); c.rr(x0 - .023, z0 - .023, x1 + .023, z1 + .023, r + .023, HI)
    c.rr(x0 - .005, z0 - .005, x1 + .005, z1 + .005, r, RUBBER); c.rr(x0 + g, z0 + g, x1 - g, z1 - g, max(r - g, .01), glass, ga)
    if not band: return
    five = w > 3.8; F = (.165, .385, .615, .835) if five else (.25, .5, .75)
    for f in F:
        u = x0 + w * f; c.rect(u - .030, z0 + g, u + .030, z1 - g, POST); c.rect(u - .004, z0 + g, u + .004, z1 - g, (112, 116, 122))
    P = [x0 + g, *(x0 + w * f for f in F), x1 - g]
    for i in ((1, 3) if five else (1, 2)):                         # the two panes that open
        a, b = P[i] + .030, P[i + 1] - .030; zs = z1 - .40 * (z1 - z0) if VAR in ("2000", "2500") else z1 - .46 * (z1 - z0)
        c.rect(a, zs - .022, b, zs + .022, POST); c.rect(a, zs + .010, b, zs + .016, (112, 116, 122))
        for e in (a, b): c.rect(e - .012, zs, e + .012, z1 - g, POST)
        c.rect(a, z1 - g - .018, b, z1 - g, POST)
K.window = window

def paint(c, livs, u0, u1, z0, z1, col):
    """bare metal between the stripes"""
    for a, b in K.Painter.gaps([v for v in livs if v[1] < z1 and v[2] > z0], z0, z1): c.rect(u0, max(a, z0), u1, min(b, z1), col)
def doorway(s, c, way, wins, z0, h, livs, U):
    """a passenger doorway: raised frame with a hood over it, two leaves, narrow windows, rounded sill"""
    J = s.sp.jamb; w = h - J; zb, zt = 1.08, 2.95; lf = s.sp.base["leaf"]
    paint(c, livs, -h, h, z0, 3.10, (196, 200, 205)); paint(c, livs, -w, w, zb, zt, lf)
    for k in (-1, 1):
        a, b = sorted((k * h, k * w)); paint(c, livs, a, b, zb - .03, zt + .02, HI); c.rect(a if k < 0 else b - .007, zb - .03, a + .007 if k < 0 else b, zt + .055, SEAM); c.vline(k * (w - .004), (92, 96, 102), .010, zb, zt)
    c.rect(-h, zt, h, zt + .055, HI); c.hline(zt + .058, SEAM, .009); c.hline(zt - .004, (92, 96, 102), .012, -w, w)
    c.rect(-h, z0, h, zb - .004, (150, 154, 160)); c.rect(-h, zb - .026, h, zb - .004, (212, 215, 219)); c.hline(zb, (84, 87, 93), .009)
    if livs: crest(c, 0, 0, 0, None, -w, w)
    for u0, u1, w0, w1, r, P in wins: window(c, u0, u1, w0, w1, .075, frame=False, gasket=.022); c.rr(u0 - .012, w0 - .012, u1 + .012, w1 + .012, .085, None, line=(150, 154, 160), lw=.007)
    c.vline(0, (58, 61, 66), .012, zb, zt)
    for u in (-.05, .05): c.rr(u - .013, 1.29, u + .013, 1.37, .010, (92, 96, 102))
K.Painter.doorway = doorway
def crewdoor(s, c, way, wins, z0, h, livs, U):
    """crew door: outline, window rubber, handle and lock, rails either side, step"""
    w = h - s.sp.jamb; zt = 2.95; zb = z0 + .10; lf = s.sp.base["leaf"]
    paint(c, livs, -h, h, z0, 3.10, (196, 200, 205)); paint(c, livs, -w, w, zb, zt, lf)
    if livs: crest(c, 0, 0, 0, None, -w, w)
    for u in (-w, w): c.vline(u, (96, 100, 106), .011, zb, zt)
    c.hline(zt, (96, 100, 106), .011, -w, w); c.hline(zb, (96, 100, 106), .011, -w, w); c.rect(-h, zt + .012, h, zt + .034, HI); c.hline(zt + .038, SEAM, .008)
    for u0, u1, w0, w1, r, P in wins: window(c, u0, u1, w0, w1, .06, frame=False, gasket=.024); c.rr(u0 - .013, w0 - .013, u1 + .013, w1 + .013, .07, None, line=(150, 154, 160), lw=.008)
    k = 1 if U(1) > U(0) else -1                                   # the handle is on the edge away from the cab
    for z in (1.585, 1.30): a, b = sorted((k * (w - .02), k * (w - .13))); c.rr(a, z - .035, b, z + .035, .012, (120, 124, 130)); a, b = sorted((k * (w - .03), k * (w - .12))); c.rr(a, z - .012, b, z + .014, .010, (232, 234, 237))
    for u in (-w - .025, w + .025): c.vline(u, (88, 92, 98), .034, 1.20, 2.02); c.vline(u, (236, 238, 241), .017, 1.22, 2.00)
    c.rect(-h, z0, h, z0 + .028, DARK)
K.Painter.crewdoor = crewdoor

# small things on the sides: functions (chart, x, z, size, car)
def beads(c, x, z, k, car):
    for q in (1.215, 1.425, 2.985, 3.055): c.hline(q, (152, 156, 162), .009); c.hline(q + .010, HI, .010)
def lamp(col):
    def f(c, x, z, k, car): c.disc(x, z, .034, (120, 124, 130)); c.disc(x, z, .026, col); c.disc(x - .007, z + .008, .007, (250, 236, 230))
    return f
def switch(c, x, z, k, car): c.rr(x - .036, z - .125, x + .036, z + .125, .012, (206, 209, 213), line=(96, 100, 106), lw=.007); c.disc(x, z + .055, .020, (64, 67, 72)); c.disc(x, z - .055, .020, (64, 67, 72)); c.disc(x, z + .055, .011, (178, 70, 48)); c.disc(x, z - .055, .011, (70, 150, 84))
def grille(c, x, z, k, car):
    c.rr(x - .17, z - .095, x + .17, z + .095, .008, (204, 207, 211), line=(132, 136, 142), lw=.007)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): c.rect(x + i * .105 - .040, z + j * .055 - .017, x + i * .105 + .040, z + j * .055 + .017, (44, 46, 51))
def lettering(c, x, z, k, car): K.kise(c, x, z, car["no"], .072)
def plate(c, x, z, k, car): c.rr(x - .058, z - .036, x + .058, z + .036, .008, (222, 225, 228), line=(120, 124, 130), lw=.006)
def crest(c, x, z, k, car, a=None, b=None, slant=None):
    """the band thins out upwards in rows of dots: deep blue ones that shrink over the light band, and a few pale ones on the steel above it"""
    if not HANWA: return
    a, b = (c.u0, c.u1) if a is None else (a, b); d = .0265
    for i in range(13):
        q = 1.4925 + i * d; f = i / 12; over = q > 1.745; r = d * (.66 - .46 * f / .78 if not over else .40 - .9 * (f - .78)); col = (90, 105, 180) if not over else (156, 168, 212)
        for u in np.arange(a + (i % 2) * d / 2, b + d * .4, d):
            if a + r * .5 <= u <= b - r * .5 and (slant is None or slant(u, q) > r): c.disc(u, q, r, col)
def crest_start(c, x, z, k, car):
    """behind the crew door the band starts on a slant; k: which way the car runs, and the middle of the panel"""
    g, m = np.sign(k), abs(k); crest(c, x, z, 0, car, slant=lambda u, q: m + g * (u - x) - (1.76 + .41 * (q - 1.34) / .40))
_strips = K.Painter.strips
def strips(s):
    _strips(s)
    for sd in (-1, 1):
        for a, b in s.lay.panels[sd]:
            m = (a + b) / 2
            if VAR == "1000" and m > 1.2: s.loose[sd].append((beads, m, 2.0, 0))
            if HANWA and b - a > .3: s.loose[sd].append((crest_start, m, 2.0, -sd * m) if s.car.cab and b < 3 else (crest, m, 2.0, 0))
K.Painter.strips = strips

# ---------------------------------------------------------------- roof, air conditioners, car ends
def roof_piece(s, x0, x1, sec, arc):
    L, A = x1 - x0, arc[-1]; m, e = s.info.get("ribs_from", .05), .05; smooth = s.info.get("smooth", ())      # smooth: stretches without ribs
    def make():
        c = Chart(0, L, 0, A + .005, 62, 220, fac="roof", bg=s.sp.base["roof"]); d = lambda k: tuple(max(0, min(255, q + k)) for q in s.sp.base["roof"])
        for v in np.arange(.30, A + .05, .098):
            for a, b in stretches(m, L - e, [(p - x0, q - x0) for p, q in smooth]): c.rect(a, v, b, v + .020, d(-26)); c.rect(a, v + .020, b, v + .040, d(16))
        c.rect(0, .10, L, .118, d(-30)); c.rect(0, .118, L, .138, d(18))
        for u in s.info.get("vents", ()): c.rect(u - x0 - .11, .44, u - x0 + .11, .50, (112, 116, 122)); c.rect(u - x0 - .11, .50, u - x0 + .11, .512, d(24))
        return c
    return s.chart(("roof", round(L, 2), round(A, 2), m, str(smooth), str(s.info.get("vents"))), make)
def stretches(a, b, holes):
    out, x = [], a
    for p, q in sorted(holes):
        if p > x: out.append((x, min(p, b)))
        x = max(x, q)
    return out + ([(x, b)] if x < b else [])
K.Painter.roof_piece = roof_piece
def ac_piece(s, x0, x1, sec, arc, flip):
    """half a unit between its end caps, unrolled from the foot of the casing to the middle: the steel casing with rows of slots along
    its whole foot, and the arched lid, which has its louvres on the half towards the middle of the car"""
    L, A = x1 - x0, arc[-1]; left = (x0 + x1) / 2 < 10; B = s.sp.base["ac"]; e = 0; ST = (196, 200, 205)
    def make():
        c = Chart(0, L, 0, A, 210, fac="ac", bg=B); X = (lambda u: u) if left else (lambda u: L - u)
        def R(a, v0, b, v1, col): p, q = sorted((X(a), X(b))); c.rect(p, v0, q, v1, col)
        R(0, 0, L, .030, (92, 95, 101)); R(e, .030, L - e, A, ST); R(e, .030, L - e, .185, (170, 174, 179))
        R(e, .190, L - e, .245, (214, 217, 221)); R(e, .184, L - e, .191, (128, 132, 138)); R(e, .245, L - e, .252, (140, 144, 150))      # rolled edge of the lid
        for u in (.006, L - .006): c.vline(X(u), (112, 116, 122), .012, .03, A)
        n = 4; w = (L - 2 * e - .10) / n
        for k in range(n):                                         # three rows of slots in each panel of the casing
            a = e + .05 + k * w
            if k: c.vline(X(a), (132, 136, 142), .007, .035, .185)
            for j in range(3):
                for u in np.arange(a + .06 + (j % 2) * .027, a + w - .07, .054): p, q = sorted((X(u), X(u + .036))); c.rr(p, .066 + j * .034, q, .082 + j * .034, .006, (52, 55, 60))
        for u in (e + .12, L * .47, L - e - .06): c.vline(X(u), (146, 150, 156), .009, .252, A)
        a0, a1 = L * .53, L - e - .12; w = (a1 - a0) / 3; mid = .275 + (A - .295) * .47
        for k in range(3):                                         # louvres in the lid
            for v0, v1 in ((.285, mid - .02), (mid + .02, A - .035)):
                p, q = sorted((X(a0 + k * w + .02), X(a0 + (k + 1) * w - .02))); c.rr(p, v0, q, v1, .012, (160, 164, 170), line=(116, 120, 126), lw=.008)
                for u in np.arange(p + .035, q - .035, .046): c.rect(u, v0 + .03, u + .022, v1 - .03, (62, 65, 70))
        return c
    return s.chart(("ac", round(L, 2), round(A, 2), left), make)
K.Painter.ac_piece = ac_piece
def ac_end(s, w, z0, z1):
    def make():
        c = Chart(-w, w, z0, z1, 170, fac="ac", bg=tuple(max(0, q - 8) for q in s.sp.base["ac"])); c.rect(-9, z0, 9, z0 + .045, (100, 103, 109))
        for u in (-.62, 0, .62): c.disc(u, z0 + .14, .016, (140, 144, 150))
        return c
    return s.chart(("ac_end", round(w, 2), round(z1 - z0, 2)), make)
K.Painter.ac_end = ac_end
def end(s, W, z0, z1, gang):
    def make():
        B = s.sp.base[s.sp.metal]; c = Chart(-W, W, z0, z1, 150, fac=s.sp.metal, bg=B)
        for z in np.arange(z0 + .16, 3.30, .118): c.rect(-9, z, 9, z + .012, (168, 172, 178)); c.rect(-9, z + .012, 9, z + .026, HI)      # pressed ribs right across
        for k in (-1, 1): c.vline(k * (W - .012), SHADE, .024)
        x, a, b = gang; c.rect(-.64, a - .10, .64, b + .20, B); cream = (216, 208, 184); c.rect(-x, a - .12, x, b, cream)
        c.rr(-x + .03, a + .03, x - .03, b - .03, .03, tuple(q + 7 for q in cream), line=(160, 152, 130), lw=.012); c.rr(-x + .06, 1.86, -x + .10, 2.10, .01, (110, 106, 96))
        window(c, -.25, .25, 2.1, 2.8, .07, frame=False, gasket=.03); return c
    return s.chart(("end", round(W, 2), round(z1, 2)), make)
K.Painter.end = end

# ---------------------------------------------------------------- cab
CAR = [None]
def glass_edges(car):
    """the black edge round the cab glass: a ribbon of quads (points x, y, z), 35 mm either side of the glass's outline as measured on the surface"""
    T = car.T[(car.M == "cabgl") & (car.T[..., 0].max(1) < 1.05)]; k = np.round(T * 2000).astype(int); n = {}
    for t, q in zip(T, k):
        for i in range(3):
            a, b = tuple(q[i]), tuple(q[(i + 1) % 3])
            if a != b: n.setdefault((min(a, b), max(a, b)), []).append((a, b, t[i], t[(i + 1) % 3], t[(i + 2) % 3]))
    E = [v[0] for v in n.values() if len(v) == 1]; W, out = {}, []
    for a, b, p, q, o in E:                                         # away from the glass, along its surface
        e = (q - p) / np.linalg.norm(q - p); w = (o - p) - ((o - p) @ e) * e; w = -w / max(np.linalg.norm(w), 1e-9)
        for j in (a, b): W.setdefault(j, []).append(w)
    def at(j):
        m = np.sum(W[j], 0); m = m / max(np.linalg.norm(m), 1e-9); return .035 * m / max(.6, m @ W[j][0])
    for a, b, p, q, o in E: out.append((p - at(a), q - at(b), q + at(b), p + at(a)))
    return out
EDGE, PANEL, LINE = (20, 22, 25), (30, 33, 39), (74, 79, 88)
def seams(c, col, w, *L):
    for a, b in zip(L, L[1:]): c.line(*a, *b, col, w)
def face(c, car):
    """seen from the front: u to the viewer's right, z up"""
    G = D.MAT["cabgl"]["c"]; W0, W1 = D.WS0, D.WS1; d = ImageDraw.Draw(c.im); a = round(D.MAT["cabgl"]["alpha"] * 255)
    c.rect(-9, 1.06, 9, 1.15, LEDGE); c.rect(-9, 1.140, 9, 1.152, HI); c.rect(-9, 1.055, 9, 1.064, (122, 126, 132))
    c.rect(-9, W0, 9, W1, PANEL)                                    # glazed front between the two windscreens
    for k in (-1, 1): d.rectangle(c.B(k * D.GIN, W0, k * .60, W1), fill=(*G, a)); d.rectangle(c.B(k * .60, W0, k * 2, W1), fill=(*STEEL, 255))
    if CAR[0] is not None:                                          # the windscreens' round lower corners: glass only where the glass is
        for t in CAR[0].T[(CAR[0].M == "cabgl") & (CAR[0].T[..., 0].max(1) < 1.05)]:
            if np.abs(t[:, 1]).min() > .40: P = c.P([(-p[1], p[2]) for p in t]); d.polygon(P, fill=(*G, a), outline=(*G, a))
        for r in glass_edges(CAR[0]):
            if min(abs(p[1]) for p in r) > D.DWIN_U + .03: d.polygon(c.P([(-p[1], p[2]) for p in r]), fill=(*EDGE, 255))
    for k in (-1, 1): c.rect(k * D.GIN - .012, W0, k * D.GIN + .012, W1, EDGE)
    o, t = D.DOOR_U, D.DOOR_TOP; dw, d0, d1 = D.DWIN_U, D.DWIN0, D.DWIN1; z0 = 1.15
    if UP:                                                          # inside the gangway frame
        c.rect(-o, 1.90, o, t, (64, 68, 75))
    for k in (-1, 1):
        c.vline(k * o, (104, 108, 114), .011, z0, W0); c.vline(k * (o + .012), HI, .010, z0, W0); c.vline(k * o, LINE, .020, W0, t)
    c.rect(-o - .01, t - .008, o + .01, t + .012, LINE)
    if UP or VAR == "0": c.rect(-o + .012, 1.840, o - .012, W0 + .01, (64, 68, 75) if UP else PANEL); d0 = 1.875
    else: c.rect(-o + .012, 1.855, o - .012, W0 + .01, PANEL); c.hline(1.852, (120, 124, 130), .009, -o + .012, o - .012); d0 = 1.90      # the dark door panel and its window reach lower than the screens
    c.rr(-dw - .035, d0 - .035, dw + .035, d1 + .035, .045, (14, 15, 18), line=(86, 91, 100), lw=.009); d.rounded_rectangle(c.B(-dw, d0, dw, d1), radius=.03 * c.du * SS, fill=(*G, a)); c.rect(-dw + .004, d0 + .02, dw - .004, D.DWIN0 + .004, (15, 20, 25)) if d0 < D.DWIN0 else None
    c.rr(-dw - .002, d0 - .002, dw + .002, d1 + .002, .03, None, line=(50, 54, 62), lw=.008)
    c.line(.02, d1 - .02, -.17, d1 - .30, (12, 13, 15), .020); c.line(-.13, d1 - .20, -.21, d1 - .42, (12, 13, 15), .012)      # wiper of the door window
    if car.get("set"): c.text(dw - .045, (2.005 if VAR == "2500" else 1.945) if VAR != "2000" else 1.965, car["set"], .050, INTER % "Medium", (222, 226, 230), "rm")
    c.rr(-o + .02, 3.10 if not UP else 3.125, o - .02, W1 - .045, .02, (15, 17, 20), line=(70, 74, 82), lw=.007)               # surround of the display
    for k in (-1, 1):                                               # second display and set number, unlit behind the glass
        d.rectangle(c.B(k * .54, 3.13, .98 * k if k < 0 or UP else 1.17, 3.30), fill=(9, 11, 14, 236), outline=(44, 50, 58, 255), width=max(1, round(.006 * c.du * SS)))
    c.rr(-.17, 1.80, .17, 1.835, .012, (120, 124, 130)) if VAR not in ("5000", "5500") else c.rr(-.33, 1.80, -.22, 1.835, .01, (206, 209, 213), line=(70, 74, 80), lw=.006)
    if VAR == "0":
        for k in (-1, 1): c.rr(k * .65 - .15, 1.075, k * .65 + .15, 1.135, .02, (40, 42, 46))
def side(c):
    """the cab seen from the side: x along the car, z up"""
    c.rect(-9, 1.06, 9, 1.15, LEDGE); c.rect(-9, 1.140, 9, 1.152, HI); c.rect(-9, 1.055, 9, 1.064, (122, 126, 132))
    G = D.MAT["cabgl"]; d = ImageDraw.Draw(c.im)
    for t in CAR[0].T[(CAR[0].M == "cabgl") & (CAR[0].T[..., 0].max(1) < 1.05)]: P = c.P(t[:, [0, 2]].tolist()); d.polygon(P, fill=(*G["c"], round(G["alpha"] * 255)), outline=(*G["c"], round(G["alpha"] * 255)))
    for r in glass_edges(CAR[0]):
        if min(abs(p[1]) for p in r) > .5: d.polygon(c.P([(p[0], p[2]) for p in r]), fill=(*EDGE, 255))
_assign = K.assign
def assign(car, lay, info, log):
    CAR[0] = car; p, R = _assign(car, lay, info, log)
    if not car.cab: return p, R
    n = np.abs(lay.n); T = car.T; key = None
    for i in np.where(np.isin(car.M, ("nose", "ledge", "cabgl")) & (T[..., 0].max(1) < 1.02) & (n[:, 1] > .30))[0]:
        if R[i] is not None and R[i][0] == "face": continue
        if car.M[i] == "cabgl" and np.abs(T[i][:, 1]).min() < .35: continue
        key = key or p.chart("cabside", lambda: (lambda c: (side(c), c)[1])(Chart(.20, 1.03, .92, 3.64, 296, fac="nose", bg=STEEL)))
        R[i] = (key, np.c_[T[i][:, 0], T[i][:, 2]], car.M[i])
    return p, R
K.assign = assign

# ---------------------------------------------------------------- the cars
def car(f, i):
    kind, opts = V["cars"][i][1:]; cab = kind != "mid"; lay = opts.get("layout", V["layout"]); no = TYPES[0].split()[i]
    doors = D.LAYOUT[lay]["cab_doors" if cab else "mid_doors"]; M = {-1: [], 1: []}; end = 20
    for s in (-1, 1):
        X = lambda x: x if s < 0 else end - x                      # x from the left end as you look at either side
        L = M[s]; L += [(lettering, 14.15 if cab else 13.35, 1.215, 0), (lamp((206, 52, 36)), X(5.42), 3.06, 0), (lamp((238, 236, 226)), X(7.40), 3.06, 0)]
        for d in doors:                                            # push buttons at the left of every doorway
            x = d + s * .80
            if not (cab and x < 1.7): L.append((switch, x, 2.22 if x < 17.6 or not opts.get("toilet") else 2.22, 0))
        if opts.get("grille"): L.append((grille, 4.05, 3.10, 0))
        if cab: L.append((plate, 2.05, 1.13, 0))
    sm = []
    if opts.get("base"): sm.append((.9 if cab else 2.0, 5.2))
    if opts.get("pantos"): sm.append((14.9, 19.4))
    for x0, x1 in (((5.15, 7.55), (12.45, 14.85)) if VAR == "1000" else ((5.0, 8.2), (11.8, 15.0))): sm.append((x0 + .1, x1 - .1))
    sets = TYPES[1].split(); return dict(number=str(i + 1), no=no, set=(sets[0] if i < 8 else sets[-1]) if sets else "", side_marks=M, buttons=0, plates=(), hatches=(), ribs_from=1.25 if cab else .05, smooth=tuple(sm), vents=tuple(8.75 + .46 * k for k in range(6)) if opts.get("pantos") else ())
G = [("livery_stripe", 48), ("livery_stripe_2", 128), ("livery_stripe_3", 88), ("livery_stripe_4", 68), ("livery_stripe_5", 196), ("livery_stripe_6", 160)]; g = lambda i, v=None: (G[i][0], (v or G[i][1],) * 3)
if VAR == "0":
    LIVERY = {"w223_blue": g(0), "w223_blue2": g(1), "w223_blue_f0": g(0, 64), "w223_blue2_f0": g(1, 128), "w223_blue_f1": g(2, 80), "w223_blue2_f1": g(2, 80), "w223_blue_f2": g(3, 120), "w223_blue2_f2": g(3, 120), "w223_blue_f3": g(4, 160), "w223_blue2_f3": g(4, 160)}
elif HANWA: LIVERY = {"w223_blue": g(0), "w223_blue2": g(1)}
else: LIVERY = {"w223_window": g(0), "w223_beige": g(1), "w223_brown": g(2), "w223_blue": g(3), "w223_white": g(4), **({"w223_orange": g(5)} if VAR == "5500" else {})}
def surface(car):
    """the whole cab shades as one soft surface, whatever the colours on it"""
    out = np.full(car.T.shape, np.nan); f = np.isin(car.M, ("nose", "ledge", "cabgl", "black", "roof", "stain", *LIVERY)) & (car.T[..., 0].max(1) < 1.02) & (car.T[..., 2].min(1) > .94)
    if f.any(): keep = car.M; car.M = keep.copy(); car.M[f] = "nose"; n = K.smooth(car, SPEC, 34); car.M = keep; out[f] = n[f]
    return out
SPEC = K.Spec(livery=LIVERY, cars={f"car{i + 1:02d}_{c[0]}": car(c[0], i) for i, c in enumerate(V["cars"])}, nose=("nose", "ledge"),
              base={"nose": STEEL, "ledge": LEDGE, "roof": (166, 169, 174), "ac": (222, 225, 228), "stain": (196, 200, 205), "leaf": (188, 192, 198)}, fac={"nose": (236, 239, 243), "ledge": (236, 239, 243), "roof": (208, 211, 216), "ac": (250, 250, 250)},
              face=face, face_box=(-1.48, 1.48, .93, 3.63), face_depth=.50)
SPEC.surface = surface; SPEC.soft = ("accap", "frame") if VAR == "0" else ("accap",)      # the rounded skirt of the 223-0
def tidy(path):
    """drops the few triangles without an area that the cutting leaves behind"""
    js, b = glbio.read_glb(path); b = bytearray(b)
    for m in js["meshes"]:
        for q in m["primitives"]:
            if "indices" not in q: continue
            P = glbio.get_accessor(js, b, q["attributes"]["POSITION"]); a = js["accessors"][q["indices"]]; v = js["bufferViews"][a["bufferView"]]; t = {5123: np.uint16, 5125: np.uint32}[a["componentType"]]
            o = v.get("byteOffset", 0) + a.get("byteOffset", 0); I = np.frombuffer(bytes(b), t, a["count"], o).reshape(-1, 3); T = P[I.astype(int)]; k = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9
            if not k.all(): J = I[k].astype(t).tobytes(); b[o:o + len(J)] = J; a["count"] = int(k.sum()) * 3; v["byteLength"] = len(J) + a.get("byteOffset", 0)
    glbio.write_glb(path, js, b)
if __name__ == "__main__":
    S.run(SPEC, sys.argv); out, only = sys.argv[2], sys.argv[3:]
    for f in glob.glob(os.path.join(out, "*", "*.glb")):
        if not only or os.path.basename(f)[:-4] in only: tidy(f)
