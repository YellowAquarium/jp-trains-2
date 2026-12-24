"""Pictures for the N700S set.
usage: python n700s_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from n700s_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (the same colours: this set keeps its own) and OUT_DIR/flat (no
picture). The set has its own body, so the places of the drawing come straight from the generator instead of being read from the triangles."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit")]
import numpy as np
from types import SimpleNamespace
from PIL import Image, ImageDraw, ImageFont
import n700s_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS, PAD
N, NS = D.N, D.S
WHITE, GREY, LINE, SOFT, HI = (246, 247, 246), (128, 131, 136), (150, 153, 160), (206, 209, 213), (254, 254, 254)
DARK, BLUE = (30, 33, 38), (18, 58, 148)
# ---------------- the nose, unrolled: u runs along it (arc length), v round the section
_d = np.linalg.norm(np.diff(np.concatenate([np.repeat(N.xs[:, None, None], len(N.ts), 1), N.G], -1), axis=0), axis=-1).mean(1); UX = np.r_[0, np.cumsum(_d)]
_e = np.linalg.norm(np.diff(N.G, axis=1), axis=-1); VT = np.r_[0, np.cumsum(np.sort(_e, 0)[len(_e) // 2])]
U = lambda x: np.interp(x, N.xs, UX); V = lambda t: -np.interp(t, N.ts, VT)
def t_at(x, y, z):
    """Place round the section (t) of a point of the nose"""
    i = int(np.clip(np.searchsorted(N.xs, x, "right") - 1, 0, len(N.xs) - 2)); f = np.clip((x - N.xs[i]) / (N.xs[i + 1] - N.xs[i]), 0, 1); P = N.G[i] * (1 - f) + N.G[i + 1] * f
    a, b = P[:-1], P[1:]; d = b - a; q = np.array((abs(y), z)); w = np.clip(((q - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); e = np.hypot(*(a + d * w[:, None] - q).T); j = int(np.argmin(e)); return N.ts[j] + w[j] * (N.ts[j + 1] - N.ts[j])
SEAM = [(.66, 27.6), (.70, 25.4), (.715, 24.0), (.71, 22.9), (.65, 21.4), (.56, 19.6), (.50, 16.8), (.48, 13), (.47, 6), (.47, 0)]
SEAM2 = [(.44, 26.0), (.43, 24.8), (.37, 23.4), (.26, 21.3), (.19, 17.5), (.165, 12), (.16, 0)]
def side_t(x, z): return N.t_of(x, z, 8, 29)
Z0, Z1 = D.GREY_Z, D.ROOF_Z
def nose(sd, no):
    f = -sd; c = K.Chart(*sorted((f * UX[0], f * UX[-1])), V(N.nt), 0, 175, fac="white", bg=WHITE); P = lambda L: [(f * U(x), V(t)) for x, t in L]
    def curve(L, col, w):
        from scipy.interpolate import PchipInterpolator as Q
        s = np.r_[0, np.cumsum(np.hypot(np.diff([U(a) for a, _ in L]), np.diff([V(b) for _, b in L])))]; q = np.linspace(0, s[-1], 80); X = Q(s, [a for a, _ in L])(q); T = Q(s, [b for _, b in L])(q); c.d.line(c.P(P(zip(X, T))), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
    zfill = lambda L, col: c.poly(P([(x, side_t(x, z)) for x, z in D.fine(L, .06)]), col)
    # grey hull
    g = NS.GI; c.rect(-99, V(N.nt), 99, V(g), GREY); c.rect(-99, V(g) - .012, 99, V(g), (84, 87, 93))
    for x in (2.05, 3.9, 4.32, 5.35, 6.35, 7.35, 7.90, 9.2, 10.45): c.vline(f * U(x), (98, 101, 107), .010, V(N.nt), V(g) - .02)
    for x in np.arange(2.3, 10.6, .52): c.disc(f * U(x), V(g) - .10, .012, (92, 95, 101))
    c.rr(*sorted((f * U(5.55), f * U(6.05))), .02, None) if False else c.rr(min(f * U(5.55), f * U(6.05)), V(g) - .13, max(f * U(5.55), f * U(6.05)), V(g) + .015, .03, (150, 153, 158), line=(70, 73, 78), lw=.008)
    zfill([(5.62, .752), (5.98, .752), (5.98, .772), (5.62, .772)], DARK)
    h = f * U(.24), V(t_at(.24, .53, .39)); c.rr(h[0] - .035, h[1] - .05, h[0] + .035, h[1] + .05, .01, DARK)                                             # one of the two holes low in the front
    curve(SEAM, (150, 154, 162), .009); curve(SEAM2, (212, 215, 220), .007)
    # windscreen: tinted pane, darker towards its top edge; set number at its corner
    from shapely.geometry import box
    for q in (D.SH["main"], D.SH["side"]): L = P(D.grow(q, .02).exterior.coords); c.poly(L, (20, 40, 46), 165)
    c.poly(P(D.SH["main"].intersection(box(4.78, 0, 6, 40)).exterior.coords), (14, 26, 34), 215)
    if sd > 0:
        F = ImageFont.truetype(INTER % "Medium", 200); m = Image.new("L", (300, 220), 0); ImageDraw.Draw(m).text((20, 10), "J1", font=F, fill=255); m = m.crop(m.getbbox()); hpx = .085 * c.du * SS; m = m.resize((round(m.width * hpx / m.height), round(hpx)), Image.LANCZOS)
        m = m.rotate(90 - 14 if f < 0 else -90 + 14, expand=True, resample=Image.BICUBIC); x, y = c.P(P([(4.70, 2.85)]))[0]; c.im.paste((186, 238, 220, 255), (round(x - m.width / 2), round(y - m.height / 2)), m)
    # lens: bright rim, dark well behind the lamps
    L = D.SH["lamp"]; c.poly(P(D.grow(L, .02).exterior.coords), (96, 101, 110)); c.poly(P(L.exterior.coords), (168, 178, 190)); c.poly(P(L.intersection(box(1.02, 0, 3, 40)).exterior.coords), (58, 64, 74))
    for x, t in ((1.335, 21.22), (1.15, 20.77)): c.poly(P(D.disc(x, t, .074).exterior.coords), (206, 210, 216))
    a = np.array(c.im); e = PAD * SS; a[:e + 2] = a[e + 2]; a[-e - 2:] = a[-e - 3]; c.im = Image.fromarray(a); c.d = ImageDraw.Draw(c.im); return c          # the middle line: colours carried on past the edge
FX = 7.40                 # from here back the sides are drawn straight on, as the nose is nearly flat there
def flank(sd, no):
    f = -sd; c = K.Chart(*sorted((f * FX, f * D.NOSE_LEN)), Z0, 3.47, 200, fac="white", bg=WHITE); c.rect(-99, Z0, 99, Z0 + .012, (176, 179, 184)); c.hline(.86, SOFT, .008, *sorted((f * 8.6, f * 11)))
    def zline(L, col, w, close=False): L = L + L[:2] if close else L; c.d.line(c.P([(f * x, z) for x, z in L]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
    def zfill(L, col): c.poly([(f * x, z) for x, z in L], col)
    # doors: outline, recess round the window, rails, sills
    R = lambda a, b, z0, z1, r: D.rrect(a, b, z0, z1, r, seg=4)
    zline(R(7.71, 8.29, 1.19, 2.96, .10), LINE, .010, True); zline(R(7.80, 8.20, 2.16, 2.955 - .0, .10), SOFT, .010, True); zline(R(8.70, 9.46, 1.19, 3.16, .10), (120, 124, 131), .012, True)
    zfill([(7.73, 1.185), (8.27, 1.185), (8.27, 1.205), (7.73, 1.205)], DARK); zfill([(8.72, 1.185), (9.44, 1.185), (9.44, 1.205), (8.72, 1.205)], DARK)
    zline(R(7.875, 8.125, 2.235, 2.885, .11), (66, 70, 77), .014, True); zline(R(8.94, 9.22, 2.425, 3.075, .11), (66, 70, 77), .014, True)
    for x in (7.52, 8.47): zline(R(x - .035, x + .035, 1.40, 2.57, .03), (190, 194, 200), .008, True); zfill([(x - .012, 1.44), (x + .012, 1.44), (x + .012, 2.53), (x - .012, 2.53)], (224, 227, 231))
    zfill([(8.36, 2.13), (8.44, 2.03 + .10), (8.44, 2.03 + .13), (8.36, 2.03 + .13)], (128, 131, 137))
    zline([(7.66, 3.02), (8.4, 3.13), (9.0, 3.20), (9.8, 3.235), (10.7, 3.245)], (134, 138, 145), .012)
    zline([(9.6, 3.219), (10.7, 3.232)], HI, .010)
    sign(zfill, lambda x, z, t, h, col: c.text(f * x, z, t, h, INTER % "Bold", col), 9.69, no, sd)
    a, b = D.WIN_Z
    for g, col in ((.034, (196, 200, 206)), (.026, HI), (.010, (70, 74, 80))): zfill(D.rrect(10.35 - g, 10.85 + g, a - g, b + g, D.R_WIN + g, seg=4), col)
    return c
def sign(poly, text, x, no, sd, green=False):
    poly([(x - .10, 2.88), (x + .10, 2.88), (x + .10, 3.13), (x - .10, 3.13)], (28, 72, 160)); text(x, 3.005, str(no), .135 if no < 10 else .105, (250, 250, 250))
    z = 2.72; a = np.radians(np.arange(0, 360, 20)); k = [(x + .062 * np.cos(q), z + .062 * np.sin(q)) for q in a]; poly(k, (206, 56, 52)); poly([(x + .046 * np.cos(q), z + .046 * np.sin(q)) for q in a], (250, 250, 250)); poly([(x - .040, z + .026), (x - .026, z + .040), (x + .040, z - .026), (x + .026, z - .040)], (206, 56, 52)); poly([(x - .034, z - .008), (x + .022, z - .008), (x + .022, z + .008), (x - .034, z + .008)], (60, 63, 70))
    if green:
        for dx, dz in ((-.032, 0), (.032, 0), (0, .032), (0, -.032)): poly([(x + dx + .036 * np.cos(q), 2.55 + dz + .036 * np.sin(q)) for q in a], (64, 158, 84))
# ---------------- side walls
def base(c):
    c.hline(3.245, (134, 138, 145), .012); c.hline(3.232, HI, .010); c.rect(-99, Z0, 99, Z0 + .012, (176, 179, 184)); c.hline(.86, SOFT, .008)
def win_cell(h, w):
    c = K.Chart(-h, h, Z0, Z1, 200, fac="white", bg=WHITE); base(c); a, b = D.WIN_Z
    c.rr(-w / 2 - .034, a - .034, w / 2 + .034, b + .034, D.R_WIN + .03, (196, 200, 206)); c.rr(-w / 2 - .026, a - .026, w / 2 + .026, b + .026, D.R_WIN + .024, HI); c.rr(-w / 2 - .010, a - .010, w / 2 + .010, b + .010, D.R_WIN + .01, (70, 74, 80)); return c
def plain(a, b, sd, marks):
    h = (b - a) / 2; m = (a + b) / 2; f = -sd; c = K.Chart(-h, h, Z0, Z1, 200, fac="white", bg=WHITE); base(c); u = lambda x: (x - m) * f
    for k, x, *r in marks:
        if k == "sign": sign(lambda L, col: c.poly([(u(p), z) for p, z in L], col), lambda p, z, t, q, col: c.text(u(p), z, t, q, INTER % "Bold", col), x, *r)
        elif k == "type": c.text(u(x), 1.20, r[0], .070, INTER % "Medium", (70, 74, 82))
        elif k == "hatch": c.rr(u(x) - .17, .98, u(x) + .17, 1.14, .03, None, line=(196, 199, 205), lw=.008)
        elif k == "lamp": c.disc(u(x), 3.10, .030, (224, 128, 62), (150, 153, 160), .008)
    return c
def leaf(w):
    h = w / 2; c = K.Chart(-h, h, D.DOOR_Z[0], D.DOOR_Z[1], 200, fac="white", bg=WHITE); z0, z1 = D.DOOR_Z; c.hline(3.245, LINE, .01)
    c.d.rounded_rectangle(c.B(-h - .0, z0 - .2, h + .0, z1), radius=.09 * c.du * SS, fill=(*WHITE, 255), outline=(104, 108, 115, 255), width=round(.012 * c.du * SS)); c.rect(-h, z0, h, z0 + .022, DARK); c.rect(-h, z0, -h + .010, z1 - .09, (104, 108, 115)); c.rect(h - .010, z0, h, z1 - .09, (104, 108, 115))
    c.rr(-.170, 2.385, .170, 3.095, .13, (206, 209, 214)); c.rr(-.150, 2.405, .150, 3.075, .12, (58, 62, 69)); c.rr(-.125, 2.43, .125, 3.05, .10, (24, 38, 42)); c.poly([(-.10, 2.80), (.10, 2.92), (.10, 2.98), (-.10, 2.86)], (52, 70, 74)); return c
def skirt(kind):
    c = K.Chart(0, 25, D.LOW[-2][1] - .005, Z0, 105, 150, fac="white", bg=GREY); L, B = (98, 101, 107), (90, 93, 99); c.rect(-1, Z0 - .014, 26, Z0, (84, 87, 93)); c.rect(-1, .2, 26, .235, (104, 107, 113))
    for x in (.55, 1.95, 5.55, 6.55, 7.6, 8.9, 10.5, 11.7, 13.1, 14.8, 16.4, 17.4, 18.45, 19.45, 23.05, 24.45): c.vline(x, L, .014)
    for x in np.arange(.4, 25, .47): c.disc(x, .655, .012, B)
    for a, b in ((7.7, 8.8), (14.95, 16.3)):
        c.rr(a, .29, b, .66, .02, (52, 54, 59), line=(150, 153, 158), lw=.012)
        for x in np.arange(a + .06, b - .02, .075): c.rect(x, .31, x + .032, .64, (104, 107, 113))
        c.vline((a + b) / 2, (128, 131, 136), .03, .29, .66)
    for a in ((9.45, 10.6, 12.2, 13.25) if kind else (9.6, 13.5)): c.rr(a, .50, a + .88, .62, .01, (44, 46, 51)); [c.rect(a + .02, z, a + .86, z + .014, (96, 99, 105)) for z in (.525, .555, .585)]
    for x in (6.05, 11.1, 17.9, 1.2, 23.8): c.rr(x - .14, .33, x + .14, .56, .02, None, line=(92, 95, 101), lw=.012); c.disc(x, .44, .030, (60, 62, 67))
    for x in (3.75, 21.25): c.rr(x - .28, .60, x + .28, .73, .04, (214, 216, 219), line=(84, 87, 93), lw=.010)
    return c
def roof(L):
    """from the wall's top edge (v = 0) to the middle: smooth panels, long joints, a raised strip near each end"""
    v1 = ARC[-1]; c = K.Chart(0, 25, 0, v1, 62, 150, fac="white", bg=(244, 245, 244))
    for v in (.42, .95, 1.22): c.hline(v, (208, 211, 215), .012)
    c.rect(0, .95, 25, 1.22, (228, 230, 230))
    for x in np.arange(3.1, 24, 3.13): c.vline(x, (212, 215, 219), .02)
    for x in (.42, 24.58): c.vline(x, (176, 180, 186), .03)
    for a, b in ((.9, 2.6), (22.4, 24.1)): c.rect(a, .50, b, .90, (226, 228, 228)); c.vline(a, (204, 207, 211), .015, .5, .9); c.vline(b, (204, 207, 211), .015, .5, .9)
    c.rect(0, 0, 25, .10, WHITE); return c
_R = [(D.width(D.ROOF_Z), D.ROOF_Z)] + [p for p in D.UP if p[1] > D.ROOF_Z + .004]; _R = np.array(_R); ARC = np.r_[0, np.cumsum(np.hypot(*np.diff(_R, axis=0).T))]
def hood():
    c = K.Chart(0, D.HOOD, 0, .1, 170, fac="white", bg=(222, 219, 211)); [c.vline(x, (176, 172, 164), .012) for x in (.045, .095, .145)]; c.rect(0, 0, .02, 1, (120, 120, 118)); return c

NUM = dict(zip(range(1, 17), "743-1 747-1 746-501 745-1 745-301 746-1 747-401 735-1 736-1 737-1 746-701 745-601 745-501 746-201 747-501 744-1".split()))
def assign(car, lay, info, log):
    T, M = car.T, car.M; n = lay.n; name = info["name"]; no = int(name[3:5]); cab = no in (1, 16); C = {}; R = [None] * len(T); c_ = T.mean(1); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]
    def chart(k, f):
        if k not in C: C[k] = f()
        return k
    P, dl, win = D.plan(name); inner = lambda x: 1 if x > D.MID_LEN / 2 else -1; marks = {-1: {}, 1: {}}
    def put(x, *m):
        for i, (a, b, w) in enumerate(P):
            if w is None and a + .12 < x < b - .12: [marks[s].setdefault(i, []).append((m[0], x, *m[1:])) for s in (-1, 1)]; return True
    for d, w in dl:                                   # number plate and sign on the side of each door that has room, towards the windows first
        s = -1 if d > (win[0][0] + win[-1][1]) / 2 else 1
        for k in (s, -s):
            if put(d + k * (w / 2 + .20), "sign", no, 1, no in (8, 9, 10)): break
        else: log(f"no room for the number plate at the door at {d:.2f} m")
    x = next((x for x in ([dl[-1][0] - .95] if cab else [dl[0][0] + .85, dl[-1][0] - .85, dl[0][0] + 1.4]) if put(x, "type", NUM[no])), None)
    if x is None:
        for i, (a, b, w) in enumerate(P):
            if w is None and b - a > .5 and put((a + b) / 2, "type", NUM[no]): break
        else: log("no room for the type number")
    off = 2.35 if cab else 0.0; cover = np.isin(M, ["white", "blue", "cover", "cabgl", "lens"]); door = np.isin(car.N, list(car.door)); flat = lambda i, m: (chart("flat_white", lambda: K.Chart(0, .1, 0, .1, 80, fac="white", bg=(240, 241, 240))), None, m)
    W = np.array([[D.width(z) if z >= Z0 else 0 for z in q] for q in Z])
    for i in range(len(T)):
        m = M[i]; x = c_[i, 0]; sd = 1 if c_[i, 1] > 0 else -1
        if m == "dest": q = X[i] * -sd; k = np.isclose(X[i], X[i].max()); big = 1; R[i] = (None, np.stack([(k if sd < 0 else ~k).astype(float), np.isclose(Z[i], Z[i].min(), atol=.01).astype(float)], -1), "display_side_destination"); continue
        if m == "hood" and abs(n[i, 0]) < .3: e = (1 if x > 5 else -1); xe = (D.CAB_LEN if cab else D.MID_LEN) - .25 if e > 0 else .25; R[i] = (chart("hood", hood), np.c_[np.clip((X[i] - xe) * e, 0, D.HOOD), np.full(3, .05)], m); continue
        if m == "hood": R[i] = (chart("hood", hood), np.c_[np.full(3, .19), np.full(3, .05)], m); continue
        if m == "wheel" and abs(n[i, 1]) > .9 and np.ptp(X[i]) > 0:
            bc = min([6.10, 23.60] if cab else [3.75, 21.25], key=lambda q: abs(q - x)); xc = bc + (1.25 if x > bc else -1.25); R[i] = (chart("wheel", lambda: K.Painter.wheel(FAKE) and FAKE.C["wheel"]), np.c_[X[i] - xc, Z[i] - .43] / .46, m); continue
        if not cover[i]: R[i] = (None, None, "glass_inner" if m == "glass" else m); continue
        if cab and X[i].max() <= D.NOSE_LEN + 1e-4 and not door[i] and m != "white" or cab and m == "white" and X[i].max() <= D.NOSE_LEN + 1e-4:
            if m == "blue": R[i] = (None, None, m); continue
            if X[i].min() < N.xs[0] - 1e-4: col = WHITE if m == "white" else GREY; R[i] = (chart(("tip", m), lambda: K.Chart(0, .1, 0, .1, 80, fac="white", bg=col)), None, m); continue
            t = [t_at(*p) for p in T[i]]
            if X[i].min() > FX - 1e-3 and min(t) > 9.99 and max(t) < NS.GI + .01: R[i] = (chart(("flank", sd), lambda: flank(sd, no)), np.c_[-sd * X[i], Z[i]], m); continue
            R[i] = (chart(("nose", sd), lambda: nose(sd, no)), np.c_[-sd * U(X[i]), V(np.array(t))], m); continue
        if m == "blue": R[i] = (None, None, m); continue
        if m == "cover": R[i] = (chart(("skirt", no in (2, 4, 5, 12, 13, 15)), lambda: skirt(no in (2, 4, 5, 12, 13, 15))), np.c_[np.clip(X[i] - off, 0, 25), Z[i]], m); continue
        on = abs(n[i, 1]) > .25 and np.abs(np.abs(Y[i]) - W[i]).max() < .004 and Z[i].min() > Z0 - .01 and Z[i].max() < Z1 + .002
        if m == "white" and on:
            if door[i]: d, w = min(dl, key=lambda q: abs(q[0] - x)); R[i] = (chart(("leaf", w), lambda: leaf(w)), np.c_[(X[i] - d) * -sd, Z[i]], m); continue
            j = next((j for j, (a, b, w) in enumerate(P) if a - 1e-3 <= X[i].min() and X[i].max() <= b + 1e-3), None)
            if j is None or P[j][2] is None and j not in marks[sd]: R[i] = (chart("plain", lambda: plain(0, .1, 1, [])), np.c_[np.zeros(3), Z[i]], m); continue
            a, b, w = P[j]
            if w: h, g = round(max(w[1] - w[0], 0) / 2 + .2, 3), round((w[1] - w[0]) / 2, 3); R[i] = (chart(("win", g), lambda: win_cell(h, 2 * g)), np.c_[(X[i] - (w[0] + w[1]) / 2), Z[i]], m)
            else: R[i] = (chart(("panel", sd, j), lambda: plain(a, b, sd, marks[sd][j])), np.c_[(X[i] - (a + b) / 2) * -sd, Z[i]], m)
            continue
        if m == "white" and n[i, 2] > .15 and abs(n[i, 0]) < .05 and np.ptp(X[i]) > .5 and np.abs(np.interp(np.abs(Y[i]), _R[::-1, 0], _R[::-1, 1]) - Z[i]).max() < .004:
            R[i] = (chart("roof", lambda: roof(25)), np.c_[np.clip(X[i] - off, 0, 25), np.interp(-np.abs(Y[i]), -_R[:, 0], ARC)], m); continue
        R[i] = flat(i, m) if m in ("white", "cover") else (None, None, m)
    return SimpleNamespace(C=C, notes={}), R
SAME = (250, 250, 248)
class _F:
    def __init__(s): s.C = {}; s.sp = SPEC
    def chart(s, k, f): s.C.setdefault(k, None); s.C[k] = f(); return k
def lay(car):
    n, _ = K.normals(car.T); return SimpleNamespace(n=n)
K.assign = assign; K.Layout = lay; K.seat_parts = K.hang_parts = K.front_displays = lambda car, log: None
def tidy(car, log): car.drop(K.normals(car.T)[1] < 1e-9)
K.tidy = tidy
CARS = {f: dict(name=f) for f, *_ in D.FORMATION}
def S_normals(car):
    """Corner directions of the nose, taken from the smooth surface instead of the flat faces"""
    out = np.full(car.T.shape, np.nan)
    top = (car.T[:, :, 2].min(1) > 3.61) & (car.M == "white"); hull = (car.M == "cover") & (car.T[:, :, 0].max(1) < 4.36) & (car.T[:, :, 0].max() > 26)
    for k, a in ((top, 8), (hull, 66)): out[k] = K.smooth(car, SPEC, a)[k]                 # roof covers: flat plates with edges; the hull under the nose: rounded all the way
    if car.T[:, :, 0].max() < 26: return out                        # only the cab cars have a nose
    k = np.isin(car.M, SKIN) & (car.T[:, :, 0].max(1) <= D.NOSE_LEN + 1e-4) & (car.T[:, :, 2].min(1) > D.GREY_Z - 1e-4); out[k] = NS.normals(car.T[k].reshape(-1, 3)).reshape(-1, 3, 3); return out
SKIN = ("white", "blue", "cover", "frame", "screen", "cabgl", "lens", "head", "headoff", "tail")
SPEC = K.Spec(livery={}, cars=CARS, body=(), leaves=(), nose=SKIN, displays=("dest",), face=None, fac={m: SAME for m in ("white", "cover", "lens", "hood")}, base={m: SAME for m in SKIN})
SPEC.surface = lambda car: S_normals(car)
FAKE = _F()
if __name__ == "__main__": S.run(SPEC, sys.argv)
