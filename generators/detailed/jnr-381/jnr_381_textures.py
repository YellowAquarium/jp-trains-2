"""Pictures for the JNR 381 set.
usage: python jnr_381_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from jnr_381_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (the same colours: this set keeps its own) and OUT_DIR/flat (no
picture). The set has its own body, so the places of the drawing come straight from the generator instead of being read from the triangles."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit")]
import numpy as np
from types import SimpleNamespace
from PIL import Image, ImageDraw
import jnr_381_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS, PAD
N, NS = D.N, D.S
CREAM, RED = (236, 212, 172), (166, 30, 40)
SEAM, SOFT, HI = (196, 170, 130), (218, 193, 152), (246, 228, 196)          # joints, faint joints and highlights on cream
RSEAM, RHI = (118, 18, 27), (190, 58, 64); GREY, DARK, STEEL = (150, 155, 163), (40, 38, 38), (198, 201, 205)
Z0, Z1 = D.ZB, D.SH; TJ = float(NS.t_x(D.X_JOIN)); BAND, WZ = D.BAND, D.WZ
def chart(u0, u1, z0, z1, d, d2=None, bg=CREAM): return K.Chart(u0, u1, z0, z1, d, d2, fac="cream", bg=bg)
def outline(c, P, col, w): c.d.line(c.P(list(P) + list(P)[:2]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
def bleed(c):
    """colours carried on past the edge of the piece, so nothing shows at its joints"""
    a = np.array(c.im); e = PAD * SS; a[:e] = a[e]; a[-e:] = a[-e - 1]; a[:, :e] = a[:, e:e + 1]; a[:, -e:] = a[:, -e - 1:-e]; c.im = Image.fromarray(a); c.d = ImageDraw.Draw(c.im); return c
# ---------------- the nose, unrolled: t round the plan, z up. Both halves use the same piece
def nose(gang):
    c = chart(0, TJ, Z0, Z1, 190); Q = D.Q; L = lambda g: list(g.exterior.coords)[:-1]; tx, ty = lambda x: float(NS.t_x(x)), lambda y, z: float(NS.t_y(y, z))
    c.vline(tx(2.12), SOFT, .008, 1.02, Z1)
    for g in (Q["panel"], Q["band"], Q["foot"]): c.poly(L(g), RED)
    outline(c, L(Q["panel"]), RSEAM, .007)
    for g in Q["lines"]: c.poly(L(g), CREAM)
    # louvre in the red panel
    P = lambda x0, z0, x1, z1: [(tx(x0), z0), (tx(x1), z0), (tx(x1), z1), (tx(x0), z1)]
    c.poly(P(.805, 1.285, 1.185, 1.715), RSEAM); c.poly(P(.815, 1.295, 1.175, 1.705), RED)
    for z in np.arange(1.315, 1.69, .037): c.poly(P(.835, z, 1.155, z + .017), (70, 12, 18)); c.poly(P(.835, z + .017, 1.155, z + .024), RHI)
    # round the lamps: a dark joint where each ring meets the shell
    for y, z, r in ((1.0, 1.839, .146), (1.0, 1.438, .116)): c.poly(L(D.disc(y, z, r, 36)), RSEAM)
    c.poly(L(D.disc(1.0, 2.222, .158, 36)), SEAM)
    for y in (.665, 1.135): c.disc(ty(y, 2.85), 2.848, .010, SEAM)
    z = 2.80; c.poly(L(NS.face([(.665, z - .004), (1.135, z - .004), (1.135, z + .012), (.665, z + .012)])), SEAM)
    # foot: weld line, bolts, holes for the ledge
    c.hline(Z0 + .006, (128, 24, 32), .012, tx(.345), TJ); c.hline(Z0 + .006, SEAM, .012, 0, tx(.345)); c.poly(L(NS.face([(.54, .900), (1.11, .900), (1.11, .915), (.54, .915)])), SEAM)
    if not gang: outline(c, [(-.2, 1.722), (ty(.30, 1.72), 1.722), (ty(.368, 1.79), 1.79), (ty(.368, 2.23), 2.23), (ty(.30, 2.30), 2.30), (-.2, 2.30)], SEAM, .008)
    else: outline(c, L(D.sym(.578, .985, 2.938, .12)), SEAM, .009); outline(c, L(D.sym(.262, 1.70, 2.215, .06)), SEAM, .008); [c.disc(ty(.50, z), z, .012, SEAM) for z in (1.25, 1.75, 2.25, 2.72)]
    a = np.array(c.im); e = PAD * SS; a[:, :e + 2] = a[:, e + 2:e + 3]; c.im = Image.fromarray(a); return bleed(c)
# ---------------- sides
def base(c):
    c.rect(-99, Z0, 99, D.SKIRT[1], RED); c.rect(-99, BAND[0], 99, BAND[1], RED); c.rect(-99, Z0, 99, Z0 + .012, RSEAM); c.hline(D.SKIRT[1] - .004, RSEAM, .007); c.hline(BAND[0] + .004, RSEAM, .007); c.hline(BAND[1] - .004, RSEAM, .007)
    c.hline(1.36, SOFT, .005); return c
def frame(c, x0, x1, z0, z1, r=D.WR):
    """pressed frame round a window: shade, bright edge, black rubber"""
    c.rr(x0 - .052, z0 - .052, x1 + .052, z1 + .052, r + .05, RSEAM); c.rr(x0 - .044, z0 - .044, x1 + .044, z1 + .044, r + .042, RHI); c.rr(x0 - .034, z0 - .034, x1 + .034, z1 + .034, r + .032, RED)
    c.rr(x0 - .020, z0 - .020, x1 + .020, z1 + .020, r + .018, (214, 216, 219)); c.rr(x0 - .007, z0 - .007, x1 + .007, z1 + .007, r + .006, DARK)
def win_cell(h, w, z0, z1): c = base(chart(-h, h, Z0, Z1, 190)); frame(c, -w / 2, w / 2, z0, z1); return bleed(c)
def plain(a, b, sd, marks):
    m = (a + b) / 2; f = -sd; c = base(chart(-(b - a) / 2, (b - a) / 2, Z0, Z1, 190)); u = lambda x: (x - m) * f
    for k, x, *r in marks:
        if k == "type": K.kise(c, u(x), 1.115, r[0], .078, (52, 46, 40))
        elif k == "plate":                                          # steel cover strip at the car end, with two rows of rivets
            x1 = r[0]; q = sorted((u(x), u(x1))); c.rect(q[0], .88, q[1], 2.27, STEEL); c.rect(q[0], .88, q[1], .89, (120, 124, 130)); c.rect(q[0], 2.262, q[1], 2.27, (232, 234, 237)); w = q[1] - q[0]
            for z in np.arange(.94, 2.24, .098): [c.disc(q[0] + w * g, z, .008, (112, 116, 122)) for g in (.24, .74)]
            c.vline(q[0] + w * .5, (150, 154, 160), .006, .88, 2.27); e = u(x1); c.vline(e, (96, 90, 84), .008, .88, 2.27)
        elif k == "cover": c.rr(u(x) - .235, .990, u(x) + .235, 1.215, .05, None, line=SEAM, lw=.009); [c.disc(u(x) + p, z, .010, SEAM) for p in (-.19, .19) for z in (1.03, 1.175)]
        elif k == "flap": c.rr(u(x) - .09, 1.29, u(x) + .09, 1.47, .02, None, line=SEAM, lw=.008); c.poly([(u(x) - .03, 1.41), (u(x) + .03, 1.41), (u(x), 1.36)], DARK)
        elif k == "lamp": c.disc(u(x), 2.845, .030, (150, 122, 88)); c.disc(u(x), 2.845, .020, (226, 150, 70))
        elif k == "rim": x0, x1, z0, z1 = r; q = sorted((u(x0), u(x1))); c.rr(q[0] - .03, z0 - .03, q[1] + .03, z1 + .03, .06, RSEAM if z0 < BAND[1] else SEAM)
        elif k == "seam": c.vline(u(x), SOFT, .007, D.SKIRT[1], BAND[0]); c.vline(u(x), SOFT, .007, BAND[1], Z1); c.vline(u(x), RSEAM, .006, *BAND)
        elif k == "doorframe":                                      # pressed edge above and beside a doorway
            x0, x1 = r; q = sorted((u(x0), u(x1))); [c.vline(v, SEAM, .010, .96, 2.88) for v in (q[0] - .012, q[1] + .012)]
    return bleed(c)
def leaf(w, sd, slide):
    """door leaf: black rubber on its closing edge, step edge, window rubber, handle"""
    h = w / 2; c = base(chart(-h, h, D.DZ[0], D.DZ[1], 190)); f = -sd; e = f * slide * -h; c.rect(-h, D.DZ[0], h, D.DZ[0] + .02, (120, 100, 78)); c.rect(-h, D.DZ[0], h, D.SKIRT[1], CREAM)
    q = sorted((e, e - np.sign(e) * .030)); c.rect(q[0], D.DZ[0], q[1], D.DZ[1], DARK); a, b = -h + .09, h - .09; c.rr(a - .020, 1.855, b + .020, 2.735, .115, DARK); c.rr(a - .012, 1.863, b + .012, 2.727, .108, (92, 92, 94)); c.rr(a - .006, 1.869, b + .006, 2.721, .10, DARK)
    c.rect(-h + (.0 if e > 0 else .03), 1.772, h - (.03 if e > 0 else 0), 1.788, (196, 60, 66)); return bleed(c)
def crew(sd):
    x0, x1, g = D.CREW; m = (x0 + x1) / 2; f = -sd; c = base(chart((x0 - x1) / 2, (x1 - x0) / 2, D.DZ[0], D.DZ[1], 190)); u = lambda x: (x - m) * f; q = sorted((u(g[0]), u(g[1])))
    c.rr(q[0] - .024, g[2] - .024, q[1] + .024, g[3] + .024, .115, (206, 209, 213)); c.rr(q[0] - .010, g[2] - .010, q[1] + .010, g[3] + .010, .108, DARK)
    v = u(x1 - .075); c.rr(v - .045, 1.675, v + .045, 1.700, .010, STEEL); c.disc(v, 1.60, .014, (110, 112, 116)); v = u(x0 + .34); c.rr(v - .085, 1.08, v + .085, 1.21, .01, SEAM)
    for z in (1.10, 1.13, 1.16): c.rect(v - .07, z, v + .07, z + .014, (90, 76, 58))
    return bleed(c)
# ---------------- roof, ends, equipment
_R = np.array([p for p in D.UP if p[1] >= D.GUT[1] - .03]); ARC = np.r_[0, np.cumsum(np.hypot(*np.diff(_R, axis=0).T))]
def roof(kind):
    G = (126, 129, 133); c = K.Chart(0, 20.8, 0, ARC[-1], 52, 110, fac="roof", bg=G); L, H = (108, 111, 115), (139, 142, 146)
    for x in np.arange(.65, 20.8, 1.30): c.vline(x, L, .022); c.vline(x + .02, H, .014)
    c.hline(.40, L, .012); c.hline(.415, H, .008); c.hline(1.12, L, .012)
    if kind == "M380":                                             # light insulating coat under the pantographs
        for a, b in ((.9, 5.3), (15.5, 19.9)): c.rect(a, .42, b, 9, (146, 149, 152)); [c.vline(x, (128, 131, 135), .018, .42, 9) for x in np.arange(a, b + .01, .88)]
    return c
def end():
    c = chart(-1.46, 1.46, Z0, 3.40, 125); c.rect(-9, Z0, 9, D.SKIRT[1], CREAM)
    for u in (-1.02, .84, 1.02, -.84): c.vline(u, SOFT, .010, .9, 3.1)
    for s in (-1, 1): c.rect(s * 1.34, .88, s * 1.45, 2.27, STEEL); [c.disc(s * 1.39, z, .009, (112, 116, 122)) for z in np.arange(.94, 2.24, .13)]
    for z in np.arange(1.75, 2.35, .055): c.rect(.62, z, .80, z + .026, (150, 128, 96))
    c.rr(-.98, 1.15, -.66, 1.55, .02, None, line=SEAM, lw=.010); return bleed(c)
def skirt(old):
    c = K.Chart(0, NS.sk_x(1.17), .20, .77, 170, fac="skirt", bg=GREY); y, x = NS.sk_y, NS.sk_x; E = (104, 109, 117); f = NS.FOLD
    c.rect(-1, f - .005, 9, f + .005, E); c.rect(-1, .755, 9, .79, (112, 117, 125)); c.rect(-1, 0, 9, f - .005, (138, 143, 151))
    if old: return bleed(c)
    for a, b in ((y(.47), y(.95)), (x(.83), x(1.02))): outline(c, [(a, f + .02), (b, f + .02), (b, .745), (a, .745)], E, .009); [c.disc(q, z, .012, (222, 224, 227)) for q in (a + .035,) for z in (.535, .70)]
    for t in np.arange(y(.5), x(1.1), .16): c.disc(t, f - .035, .008, E)
    return bleed(c)
def box_(w, h, big):
    B = K.BASE["equip" if big else "equip2"]; c = K.Chart(0, w, 0, h, 110, fac="equip" if big else "equip2", bg=B); a = tuple(q - 18 for q in B); b = tuple(q + 24 for q in B); n = max(1, round(w / .62)); p = w / n
    for k in range(n):
        x = k * p; c.rr(x + .03, .035, x + p - .03, h - .05, .02, None, line=a, lw=.012); c.rr(x + .038, .043, x + p - .038, h - .058, .018, None, line=b, lw=.006); c.rect(x + p / 2 - .035, h - .09, x + p / 2 + .035, h - .065, (150, 152, 156))
        for q in (.09, p - .09): c.rect(x + q - .02, .02, x + q + .02, .045, b)
        if k % 3 == 1: c.rr(x + p / 2 - .06, h * .42, x + p / 2 + .06, h * .42 + .05, .004, (206, 206, 202))
    c.rect(0, h - .02, w, h, a); return bleed(c)
def grille(w, h):
    c = K.Chart(0, w, 0, h, 110, fac="equip", bg=(96, 99, 104)); c.rect(.05, .04, w - .05, h - .04, (30, 31, 34))
    for z in np.arange(.055, h - .05, .030): c.rect(.05, z, w - .05, z + .013, (82, 85, 90))
    c.vline(w / 2, (104, 107, 112), .030, .04, h - .04); return bleed(c)
NUM = {"car1_kuha_381": "381-138", "car2_moha_380": "380-71", "car3_moha_381": "381-71", "car4_saha_381": "381-231", "car5_moha_380": "380-66", "car6_kumoha_381": "381-507", "spare_kuha_381_0_gangway": "381-1"}
def pieces(name):
    """the side cut up: (from, to, None, or the window in it), and the signs on each plain piece"""
    p = D.plan(name); cab = D.KIND[name] in D.CAB; x0, x1 = (D.X_JOIN, D.BODY) if cab else (D.M0, D.M1); ds = sorted(list(p["doors"]) + ([D.CREW[:2]] if cab else [])); cuts = [x0] + [v for d in ds for v in d] + [x1]; P = []
    for a, b in zip(cuts[::2], cuts[1::2]): P += D.pieces(a, b, p["wins"])
    return P, p, cab, x0, x1
def assign(car, lay, info, log):
    T, M = car.T, car.M; n = lay.n; name = info["name"]; C = {}; R = [None] * len(T); c_ = T.mean(1); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]; kind = D.KIND[name]; gang = "gangway" in name; old = kind == "rear" and not gang
    def ch(k, f):
        if k not in C: C[k] = f()
        return k
    P, p, cab, x0, x1 = pieces(name); marks = {}; doors = p["doors"]
    def put(x, *m):
        for i, (a, b, w) in enumerate(P):
            if w is None and a - 1e-6 <= x <= b + 1e-6: marks.setdefault(i, []).append((m[0], x, *m[1:])); return True
        return False
    for xe in ((x1,) if cab else (x0, x1)): g = -1 if xe == x1 else 1; put(xe + g * .001, "plate", xe + g * .115)
    d = doors[0]
    if cab and kind == "front": put(3.62, "cover"); put(5.02, "lamp")
    elif kind == "rear": put(19.5, "cover"); put(19.0, "lamp")
    else: put(D.M0 + (1.62 if kind != "M381" else 1.0), "cover")
    dd = p["disp"]; put((dd[0] + dd[1]) / 2, "rim", *dd)
    TX = 10.65; W = min((w for w in P if w[2] is not None), key=lambda w: abs((w[0] + w[1]) / 2 - TX)); WT, WF = W[2], min((w for w in P if w[2] is not None and w is not W), key=lambda w: abs((w[0] + w[1]) / 2 - TX + 2.4))[2]       # the window cells that carry the number and the filler flap
    cover = np.isin(M, ["cream", "red"]); door = np.isin(car.N, list(car.door)); Wd = np.array([[D.width(z) if z >= Z0 - 1e-6 else 0 for z in q] for q in Z]); xr = 0 if cab else D.M0
    k = M == "display_front_destination"; fy0, fy1, fz0, fz1 = (Y[k].min(), Y[k].max(), Z[k].min(), Z[k].max()) if k.any() else (0, 1, 0, 1)
    for i in range(len(T)):
        m = M[i]; x = c_[i, 0]; sd = 1 if c_[i, 1] > 0 else -1; hi = Z[i].max()
        if m.startswith("display"):
            if "front" in m: R[i] = (None, np.c_[(fy1 - Y[i]) / (fy1 - fy0), (fz1 - Z[i]) / (fz1 - fz0)], m)
            else: a, b, z0, z1 = p["disp"]; q = (X[i] - a - .018) / (b - a - .036); R[i] = (None, np.c_[q if sd < 0 else 1 - q, (z1 - .018 - Z[i]) / (z1 - z0 - .036)], m)
            continue
        if m == "wheel" and abs(n[i, 1]) > .9:
            bc = min([3.05, 17.45] if cab else [D.M0 + 3.3, D.M1 - 3.3], key=lambda q: abs(q - x)); xc = bc + (D.WB if x > bc else -D.WB); R[i] = (ch("wheel", lambda: K.Painter.wheel(FAKE) and FAKE.C["wheel"]), np.c_[X[i] - xc, Z[i] - .43] / .46, m); continue
        if m in ("equip", "equip2") and abs(n[i, 1]) > .9 and np.abs(np.abs(Y[i]) - 1.10).max() < 1e-3 and np.ptp(X[i]) > .5:
            w, h = round(float(np.ptp(X[i])), 2), round(float(np.ptp(Z[i])), 2); R[i] = (ch(("box", w, h, m), lambda: box_(w, h, m == "equip")), np.c_[(X[i] - X[i].min()) if sd < 0 else (X[i].max() - X[i]), Z[i] - Z[i].min()], m); continue
        if m == "grille": w, h = round(float(np.ptp(X[i])), 2), round(float(np.ptp(Z[i])), 2); R[i] = (ch(("gr", w, h), lambda: grille(w, h)), np.c_[X[i] - X[i].min(), Z[i] - Z[i].min()], "equip"); continue
        if m == "roof" and n[i, 2] > .15 and abs(n[i, 0]) < .01 and np.ptp(X[i]) > 5: R[i] = (ch("roof", lambda: roof(kind)), np.c_[np.clip(X[i] - xr, 0, 20.8), np.interp(-np.abs(Y[i]), -_R[:, 0], ARC)], m); continue
        if m in ("skirt", "skirtd") and cab and hi < .78 and X[i].max() < 1.2 and np.isfinite(q := sk_uv(T[i])).all(): 
            if m == "skirt": R[i] = (ch("skirt", lambda: skirt(old)), q, m); continue
        if not cover[i]: R[i] = (None, None, "glass_inner" if m == "glass" else m); continue
        if cab and X[i].max() <= D.X_JOIN + 1e-4 and hi <= D.SH + 1e-5:
            t = np.array([nose_t(*v) for v in T[i]])
            if np.isfinite(t).all() and abs(n[i] * (1, sd, 1) @ NS.normal(np.array([t.mean()]), np.array([Z[i].mean()]))[0]) > .8: R[i] = (ch("nose", lambda: nose(gang)), np.c_[t, Z[i]], "cream"); continue
        if abs(n[i, 0]) > .99 and abs(x - (x1 if x > 10 else x0)) < 1e-3 and (not cab or x > 10): R[i] = (ch("end", end), np.c_[Y[i] * (1 if x > 10 else -1), Z[i]], "cream"); continue
        if abs(n[i, 1]) > .5 and hi < D.SH + 1e-4 and X[i].min() > (D.X_JOIN if cab else 0) - 1e-4 and m != "reveal":
            off = Wd[i] - np.abs(Y[i])
            if np.abs(off - D.DI).max() < .004:                      # door leaves
                if cab and D.CREW[0] - .01 < x < D.CREW[1] + .01: R[i] = (ch(("crew", sd), lambda: crew(sd)), np.c_[(X[i] - sum(D.CREW[:2]) / 2) * -sd, Z[i]], "cream"); continue
                sl = p.get("slide", 1); R[i] = (ch(("leaf", -sd * sl), lambda: leaf(d[1] - d[0], sd, sl)), np.c_[(X[i] - (d[0] + d[1]) / 2) * -sd, Z[i]], "cream"); continue
            if np.abs(off).max() < .004:
                j = next((j for j, (a, b, w) in enumerate(P) if a - 1e-3 <= x <= b + 1e-3), None)
                if j is not None and (P[j][2] is None or np.ptp(X[i]) > 1e-6):
                    a, b, w = P[j]
                    if w is not None and (X[i].min() < a - 1e-3 or X[i].max() > b + 1e-3): w = None; j = None
                    if j is not None and w is not None:
                        z = w[2] if len(w) > 2 else WZ; e = w is WT or w is WF; h = round(max((w[0] + w[1]) / 2 - a, b - (w[0] + w[1]) / 2, (w[1] - w[0]) / 2 + .06), 3); m0 = (w[0] + w[1]) / 2; g = round(w[1] - w[0], 3)
                        def cell(h=h, g=g, z=z, w=w, m0=m0):
                            c = win_cell(h, g, *z)
                            if w is WT: K.kise(c, 0, 1.115, NUM[name], .078, (52, 46, 40))
                            if w is WF: c.rr(-.09, 1.29, .09, 1.47, .02, None, line=SEAM, lw=.008); c.poly([(-.03, 1.41), (.03, 1.41), (0, 1.36)], DARK)
                            return c
                        R[i] = (ch(("win", g, h, z, "t" if w is WT else "f" if w is WF else ""), cell), np.c_[(X[i] - m0) * -sd, Z[i]], "cream"); continue
                    if j is not None and X[i].min() >= a - 1e-3 and X[i].max() <= b + 1e-3:
                        R[i] = (ch(("panel", sd, j), lambda: plain(a, b, sd, marks[j])) if j in marks else ch("bare", lambda: bleed(base(chart(-.05, .05, Z0, Z1, 190)))), np.c_[(X[i] - (a + b) / 2) * -sd if j in marks else np.zeros(3), Z[i]], "cream"); continue
                R[i] = (ch("bare", lambda: bleed(base(chart(-.05, .05, Z0, Z1, 190)))), np.c_[np.zeros(3), Z[i]], "cream"); continue
        R[i] = (None, None, m)
    return SimpleNamespace(C=C, notes={}), R
def _row(z):
    j = int(np.clip(np.searchsorted(N.vs, z, "right") - 1, 0, len(N.vs) - 2)); f = (z - N.vs[j]) / (N.vs[j + 1] - N.vs[j]); return N.G[:, j] * (1 - f) + N.G[:, j + 1] * f
def _on(P, ts, x, y, tol=.004):
    a, b = P[:-1, :2], P[1:, :2]; d = b - a; q = np.array((x, abs(y))); w = np.clip(((q - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); e = np.hypot(*(a + d * w[:, None] - q).T); j = int(np.argmin(e)); return ts[j] + w[j] * (ts[j + 1] - ts[j]) if e[j] < tol else np.nan
def nose_t(x, y, z): return _on(_row(z), N.ts, x, y)
def sk_uv(P):
    G = D.SK; out = []
    for x, y, z in P: j = int(np.clip(np.searchsorted(G.vs, z, "right") - 1, 0, len(G.vs) - 2)); f = (z - G.vs[j]) / (G.vs[j + 1] - G.vs[j]); out.append((_on(G.G[:, j] * (1 - f) + G.G[:, j + 1] * f, G.ts, x, y), z))
    return np.array(out)
SAME = (250, 250, 248)
class _F:
    def __init__(s): s.C = {}; s.sp = SPEC
    def chart(s, k, f): s.C.setdefault(k, None); s.C[k] = f(); return k
def lay(car): n, _ = K.normals(car.T); return SimpleNamespace(n=n)
def tidy(car, log): car.drop(K.normals(car.T)[1] < 1e-9)
K.assign = assign; K.Layout = lay; K.tidy = tidy; K.seat_parts = K.hang_parts = K.front_displays = lambda car, log: None
CARS = {f: dict(name=f) for f, *_ in D.FORMATION + D.SPARE}
def surface(car):
    """Corner directions of the cab shell and the sides, taken from the smooth surface instead of the flat faces"""
    out = np.full(car.T.shape, np.nan); T = car.T; k = np.isin(car.M, ["cream", "red"]) & (T[:, :, 2].min(1) > D.ZB - 1e-4); n, _ = K.normals(T); cab = car.cab
    if cab: f = k & (T[:, :, 0].max(1) <= NS.XE + 1e-4); q = NS.normals(T[f].reshape(-1, 3)).reshape(-1, 3, 3); q[np.abs((q * n[f][:, None]).sum(-1)).min(1) < .75] = np.nan; out[f] = q
    f = k & (T[:, :, 0].min(1) >= (D.X_JOIN if cab else 0) - 1e-4) & (np.abs(n[:, 0]) < .02); P = T[f].copy(); P[..., 0] = 2.7; d = np.array([[D.width(z) - abs(y) for y, z in q[:, 1:]] for q in P]); d = np.where(np.abs(d - D.DI) < .004, D.DI, 0); P[..., 1] += np.sign(P[..., 1]) * d
    q = NS.normals(P.reshape(-1, 3)).reshape(-1, 3, 3); q[..., 0] = 0; q /= np.linalg.norm(q, axis=-1, keepdims=True); q[np.abs((q * n[f][:, None]).sum(-1)).min(1) < .75] = np.nan; out[f] = np.where(np.isfinite(q), q, out[f])
    w = K.smooth(car, SPEC, 62); f = (car.M == "cabroof") | (car.M == "roof") & cab & (T[:, :, 0].max(1) < 4.2); out[f] = w[f]
    s = np.where((out * n[:, None]).sum(-1) < 0, -1, 1); return out * s[..., None]
SPEC = K.Spec(livery={}, cars=CARS, body=("cream", "red"), leaves=(), nose=("cabroof", "roof", "skirt", "skirtd", "steel", "chrome"), displays=("display_front_destination", "display_side_destination"), face=None, fac={"cream": SAME, "skirt": (196, 201, 209)}, base={"cream": CREAM, "red": RED, "cabroof": (98, 100, 104), "skirt": GREY, "skirtd": (44, 45, 48), "steel": STEEL, "chrome": (214, 217, 220)})
SPEC.surface = surface
FAKE = _F()
if __name__ == "__main__": S.run(SPEC, sys.argv)
