"""The cars of the 255 (Boso View Express): front, skirt, liveries, layouts, roofs. jre255_lowpoly.py writes the files."""
import os, json
import numpy as np, shapely
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import lowpoly_kit as K
from lowpoly_kit import MAT, Mesh, A, rrect, write_glb
from shell import seal, Sheet
from car import Coach, coupler, tris
import e255_front as F
WHITE, BLUE, YELLOW, LINE = (240, 240, 235), (46, 79, 202), (250, 192, 44), (40, 44, 50)
MAT.update({"white": dict(c=WHITE, metal=0.0, rough=0.38), "blue": dict(c=BLUE, metal=0.0, rough=0.35), "yellow": dict(c=YELLOW, metal=0.0, rough=0.42), "line": dict(c=LINE, metal=0.05, rough=0.4), "roof": dict(c=(116, 114, 114), metal=0.0, rough=0.85), "band": dict(c=(32, 36, 42), metal=0.1, rough=0.30),
            "cap": dict(c=(38, 41, 50), metal=0.25, rough=0.26), "nosep": dict(c=(28, 30, 34), metal=0.15, rough=0.32), "cabgl": dict(c=(22, 30, 38), metal=0.3, rough=0.05, alpha=0.74), "lampblk": dict(c=(20, 21, 22), metal=0.2, rough=0.2), "bar": dict(c=(34, 37, 42), metal=0.15, rough=0.4), "lens": dict(c=(150, 148, 142), metal=0.2, rough=0.4), "unit": dict(c=(96, 100, 116), metal=0.15, rough=0.55), "reveal": dict(c=(34, 34, 36), metal=0.0, rough=0.7), "ac": dict(c=(112, 106, 104), metal=0.1, rough=0.7),
            "seat": dict(c=(108, 66, 58), metal=0.0, rough=0.85), "seatg": dict(c=(74, 84, 104), metal=0.0, rough=0.75)})
XE, XJ = F.XE, F.XJ; CAB_BODY, CAB_LEN, MID_LEN = 20.75, 21.0, 20.5; Z0, Z1 = 1.507, 1.623     # the dark line between the colours
FRONT = F.make(); NOSE = FRONT.sheet(); SH = F.shapes(FRONT); SLOPE = 3.18
C = Coach(FRONT.ring(), (1.70, 3.10), eaves=SLOPE, grey=.996, floor=1.13, lin=1.265, wz=(1.955, 2.680), wr=.03, dz=(1.10, 3.005), dwin=(.235, 1.905, 2.820, .055), di=.030, crew_win=(2.185, 2.805), pitch=.97, wb=1.05, bogies=(3.05, 17.45), top=2.90, gw=.42, gtop=2.95, door_r=.075)
_low, _mid = sbox(-9, 0, 40, Z0), sbox(-9, Z0, 40, Z1); LEAF = [("blue", _low), ("line", _mid), ("yellow", sbox(-9, Z1, 40, 9))]; C.crew_mats = LEAF[:2]; C.crew_in = .065; C.sill = .008; C.leaf_back = True
CREW, DW = (1.677, 2.190), .485
# ---------------- skirt: a plough with an edge down its middle, narrower towards the rail
_px, _py = (0, .036, .092, .150, .230, .345, .500, .800, 1.150, 1.500), (0, .320, .570, .740, .890, 1.035, 1.140, 1.236, 1.285, 1.296); FOOT = .063
def _plan():
    from scipy.interpolate import PchipInterpolator as Q
    c = np.r_[0, np.cumsum(np.hypot(np.diff(_px), np.diff(_py)))]; t = np.linspace(0, c[-1], 700); return t, Q(c, _px)(t), Q(c, _py)(t)
_t, _X, _Y = _plan()
def sk_point(t, z): t, z = np.broadcast_arrays(np.asarray(t, float), np.asarray(z, float)); return np.stack([.052 - (.905 - z) * .185 + np.interp(t, _t, _X), np.interp(t, _t, _Y) * np.interp(z, (.06, .48, .905), (.872, .947, 1.)), z], -1)
def sk_normal(t, z):
    e = .012; t, z = np.asarray(t, float), np.asarray(z, float); s = np.where(z > .88, -e, e); a, b = np.maximum(t - e, 0), np.minimum(t + e, _t[-1]); n = np.cross((sk_point(t, z + s) - sk_point(t, z)) * np.sign(s)[..., None], sk_point(b, z) - sk_point(a, z)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
def sk_at(z, x=None, y=None): p = sk_point(_t, np.full(len(_t), z)); return (float(np.interp(x, p[:, 0], _t)) if x is not None else float(np.interp(y, p[:, 1], _t)), z)
SK = Sheet(sorted({0, .20, .40, .55, .70, .84, .98, 1.12, 1.26, 1.40, 1.55, 1.75, 2.0, 2.25, float(_t[-1])}), (FOOT, .20, .34, .48, .62, .76, .905), sk_point, sk_normal)
SKIRT = Polygon([(0, FOOT)] + [sk_at(z, x=x) for x, z in ((.737, FOOT), (1.085, .48), (1.452, .905))] + [sk_at(.905, x=.355), sk_at(.606, x=.355), sk_at(.606, y=.700), sk_at(.455, y=.575), (0, .455)]).buffer(0)
JOINT = [sk_at(z, y=.299) for z in (FOOT, .455)]
def skirt(M):
    for s in (-1, 1):
        SK.paint(M, [("blue", SKIRT)], s, SKIRT); SK.lay(M, "skirtd", SKIRT, s, -.03, True); SK.edge(M, "blue", SKIRT, s, -.03, 0)
        # brackets, hoses and boxes in the opening above the plate
        M.box("equip2", .24, .34, s * .40, s * .54, .62, .84); [M.box("dark", .236, .243, s * .43, s * .51, z, z + .012) for z in np.arange(.68, .80, .026)]; M.box("equip2", .28, .32, s * .44, s * .50, .84, C.zb + .02); M.box("black", .46, .52, s * .84, s * .92, .48, C.zb + .02); M.box("equip2", .40, .50, s * .70, s * .80, .66, .78)
    M.box("equip2", .22, .30, -.62, .62, .555, .625); M.box("black", .62, .70, -.95, .95, .40, C.zb + .02)
# ---------------- cab
def _ledge(M, s):
    """step over the coupler: flat on top, with a lip, and drawn back into the front underneath and at its outer end"""
    S = FRONT; ts = np.linspace(.360, 1.045, 14); L = []
    for t in ts:
        a, b = S.point(t, 1.094).ravel(), S.point(t, .975).ravel(); y = a[1]; k = np.clip((y - .86) / .11, 0, 1); d = .086 * (1 - .62 * k * k); L.append([a + (.01, 0, 0), a + (-d, .02 * k, 0), a + (-d, .02 * k, -.052 + .012 * k), b + (.01, 0, 0)])
    f = lambda p: A(p[0], s * p[1], p[2])
    for p, q in zip(L, L[1:]):
        for i in range(3): c = [f(p[i]), f(p[i + 1]), f(q[i + 1]), f(q[i])]; M.quad("blue", *(c if s < 0 else c[::-1]))
    for e, g in ((L[0], 1), (L[-1], -1)): c = [f(p) for p in e]; M.quad("blue", *(c if g * s > 0 else c[::-1]))
def _bar(M):
    """the wide bar under the windscreen that the wipers rest in"""
    S = FRONT; Y = np.r_[np.linspace(0, .80, 9), .806, .85, .896]; zs = (1.988, 2.026, 2.074, 2.192); fr = lambda y: -.092 + .205 * (y / .896) ** 2
    back = lambda y, z: float(S.point(*S._see((1, 2), [(y, z)])[0]).ravel()[0]) + .004
    for s in (-1, 1):
        f = lambda x, y, z: A(x, s * y, z)
        for a, b in zip(Y, Y[1:]):
            xa, xb = fr(a), fr(b); g = b <= .8061
            for z0, z1, d in ((zs[0], zs[1], 0), (zs[1], zs[2], .035 if g else 0), (zs[2], zs[3], 0)): c = [f(xa + d, a, z0), f(xb + d, b, z0), f(xb + d, b, z1), f(xa + d, a, z1)]; M.quad("dark" if d else "bar" if z0 == zs[0] else "nosep", *(c[::-1] if s > 0 else c))
            if g:
                for z in zs[1:3]: M.quad("dark", f(xa, a, z), f(xb, b, z), f(xb + .035, b, z), f(xa + .035, a, z))
            for z in (zs[0], zs[3]): M.quad("nosep", f(xa, a, z), f(xb, b, z), f(back(b, z), b, z), f(back(a, z), a, z))
        y = .806; M.quad("dark", f(fr(y), y, zs[1]), f(fr(y) + .035, y, zs[1]), f(fr(y) + .035, y, zs[2]), f(fr(y), y, zs[2])); y = Y[-1]; M.quad("nosep", f(fr(y), y, zs[0]), f(back(y - .004, zs[0]) + .01, y, zs[0]), f(back(y - .004, zs[3]) + .01, y, zs[3]), f(fr(y), y, zs[3]))
def layers(P, lights):
    hd, tl = {"head": "head"}.get(lights, "headoff"), {"tail": "tail"}.get(lights, "tailoff")
    return [("white", sbox(0, 0, 9, 9)), ("line", P["line"]), ("blue", P["blue"]), ("roof", P["roof"]), ("cap", P["cap"]), ("nosep", P["panel"]), ("band", P["win"])] + [("cabgl", q) for q in P["panes"]] + [("cabgl", P["screen"]), ("lampblk", P["lens"]), ("lens", P["oval"])] + [(hd, q) for q in P["head"]] + [(tl, q) for q in P["tail"]] + [(None, P["notch"])]
def front(M, lights):
    S, N, P = FRONT, NOSE, SH
    for s in (-1, 1): N.paint(M, layers(P, lights), s, P["area"]); N.edge(M, "black", P["notch"], s, 0, -.05, True); _ledge(M, s)
    _bar(M); skirt(M); z = C.zb + .012; ts = np.array([t for t in N.ts if t <= S.t_x(XJ) + 1e-6]); R = [(x, y) for x, y, _ in S.point(ts, C.zb)]; a, zt = .335, 1.013; pts = [(x + .004, y - .003) for x, y in R if y > a + .02]; xa = float(np.interp(a, [y for _, y in R], [x for x, _ in R]))
    for s in (-1, 1): M.holes("black", [(1.0, 0.), (1.0, a), (xa, a)] + pts + [(XJ, 0.)], [], lambda u, v: A(u, s * v, z)); M.quad("black", *(A(x, s * a, q) for x, q in ((xa + .05, C.zb), (1., C.zb), (1., zt), (xa + .05, zt))))
    M.quad("black", *(A(x, y, zt) for x, y in ((.09, -a), (1., -a), (1., a), (.09, a)))); M.quad("black", *(A(1., y, q) for y, q in ((-a, C.zb), (a, C.zb), (a, zt), (-a, zt)))); coupler(M, -.25, .80); M.box("coupler", .0, .10, -.27, .27, .60, .64); [M.box("coupler", .0, .10, s * .20, s * .27, .60, .96) for s in (-1, 1)]; M.box("coupler", .0, .10, -.27, .27, .93, .97)
    M.box("steel", .030, .052, -.095, .095, 1.030, 1.050)                                              # hand hold over the coupler
    inner = sbox(.02, 3.10, S.te - .02, S.vf - .01).difference(P["screen"].buffer(.015))
    for s in (-1, 1): N.lay(M, "dark", inner, s, -.018, True); N.lay(M, "white", sbox(S.t_x(XJ) + .005, S.sh - .03, S.te, S.sh), s, -.004)
    f = lambda y, z, o: (lambda tv: A(*((S.point(*tv[0])[0] + S.normal(*tv[0])[0] * o) * (1, 1 if y >= 0 else -1, 1))))(S._see((1, 2), [(abs(y), z)]))
    for a, m, b0, b1 in (((.60, 2.205), (.28, 2.262), (.52, 2.236), (-.10, 2.290)), ((-.12, 2.205), (-.44, 2.262), (-.20, 2.236), (-.80, 2.288))): M.bar("dark", f(*a, .02), f(*m, .035), .026, .018); M.bar("dark", f(*b0, .014), f(*b1, .014), .018, .016)
    zf = 1.62; M.fan("skirtd", [A(2.375, y, z) for y, z in C.ring()]); M.box("floor", .42, 2.36, -1.22, 1.22, zf - .04, zf, faces="top"); M.extrude_xz("desk", [(.36, 2.06), (1.0, 2.06), (1.0, 2.18), (.80, 2.30), (.36, 2.32)], -1.02, 1.02); M.box("seatg", 1.30, 1.74, .30, .78, 2.02, 2.14); M.box("seatg", 1.68, 1.80, .32, .76, 2.12, 2.84); M.box("dark", 1.46, 1.58, .49, .59, zf, 2.02); M.holes("lining", [(y * .985, z - .02 * (z > 3)) for y, z in C.out if z > 1.2], [], lambda u, v: A(2.38, u, v))
# ---------------- roof
CR = C.crown; US = [(.988, 3.598), (.905, 3.712), (.765, 3.872), (.60, 3.925), (.32, 3.962), (0., 3.975)]        # section of the cooling unit
def roof(M, x0, x1, yel):
    """slanting strips in the colours of the wall below them, grey top"""
    P = [p for p in C.sec if p[1] >= C.eaves - 1e-6]; X = sorted({x0, x1, *(v for q in yel for v in q if x0 < v < x1)})
    for sd in (-1, 1):
        for (ya, za), (yb, zb) in zip(P, P[1:]):
            for a, b in (zip(X, X[1:]) if ya > C.grey + 1e-3 else [(x0, x1)]): m = "roof" if ya <= C.grey + 1e-3 else "yellow" if any(u <= (a + b) / 2 <= v for u, v in yel) else "white"; q = [A(a, sd * ya, za), A(b, sd * ya, za), A(b, sd * yb, zb), A(a, sd * yb, zb)]; M.quad(m, *(q if sd < 0 else q[::-1]))
def unit(M, xe, g):
    """cooling unit over the end of a car: closed at the gangway (xe), running down into the roof at the other end (direction g)"""
    X = lambda d: xe + g * d; ring = lambda d, h=0.: [(X(d), y, z - h * (z - 3.598) / .377) for y, z in US]; a, b = ring(.04), ring(3.86); T = [(X(5.0 - .46 * k), y, z - .03 * k) for k, (y, z) in zip((0, .5, 1, 1, 1, 1), US)]; base = [(X(5.0), .988, 3.598), (X(5.06), .975, 3.602), (X(5.08), .765, C.ztop(.765) - .004), (X(5.09), .60, C.ztop(.60) - .004), (X(5.10), .32, C.ztop(.32) - .004), (X(5.10), 0., CR - .004)]
    T[1] = (X(4.80), .905, 3.700); T[2] = (X(4.56), .765, 3.850)
    for s in (-1, 1):
        f = lambda p: A(p[0], s * p[1], p[2]); q = lambda m, *c: M.quad(m, *([f(p) for p in c] if s * g < 0 else [f(p) for p in c[::-1]]))
        for P, R in ((a, b), (b, T)):
            for i in range(len(US) - 1): q("unit" if i < 2 else "ac", P[i], R[i], R[i + 1], P[i + 1])
        for i in range(2, len(US) - 1): q("skirtd", T[i], base[i], base[i + 1], T[i + 1])
        q("skirtd", T[1], base[1], base[2], T[2]); M.tri("skirtd", *([f(T[1]), f(T[0]), f(base[1])] if s * g > 0 else [f(T[1]), f(base[1]), f(T[0])])); c = [(X(.04), 0., 3.60)] + [(x, y, z) for x, y, z in a]
        for i in range(1, len(c) - 1): t = [f(c[0]), f(c[i]), f(c[i + 1])]; M.tri("black", *(t if s * g > 0 else t[::-1]))
        q("black", (X(.04), .940, 3.545), (X(5.0), .940, 3.545), (X(5.0), .988, 3.598), (X(.04), .988, 3.598))          # lips below its foot, inside the roof: nothing shows through the joint
        q("black", (X(.04), 0., 3.60), (X(5.0), 0., 3.60), (X(5.0), .90, 3.545), (X(.04), .90, 3.545)); w = [(X(3.90), 0., 3.60)] + [(X(3.90), y * .985, z - .012) for x, y, z in b]          # a floor and a wall inside it
        for i in range(1, len(w) - 1): M.tri("black", *[f(w[k]) for k in (0, i, i + 1)])
        for i in range(len(base) - 1): q("black", *[(X(5.02) if j else p[0], p[1] * (.95 if j else 1), p[2] - (.05 if j else 0)) for p, j in ((base[i], 0), (base[i], 1), (base[i + 1], 1), (base[i + 1], 0))])
        for d in (1.95, 3.86): M.box("dark", *sorted((X(d) - .035, X(d) + .035)), *sorted((s * .52, s * .58)), 3.925, 3.945)          # hinges of the covers
def slots(M, x, g=1):
    for s in (-1, 1):
        for k in range(3):
            z = 3.425 + .043 * k; y = lambda q: float(np.interp(q, C.z, C.y)) + .003; a, b = sorted((x + g * .05 * k, x + g * (.05 * k + .50))); q = [A(a, s * y(z), z), A(b, s * y(z), z), A(b, s * y(z + .016), z + .016), A(a, s * y(z + .016), z + .016)]; M.quad("dark", *(q if s < 0 else q[::-1]))
def lozenge(M, px):
    """diamond pantograph on four insulators, raised"""
    zb = CR + .19; b = lambda p, q, w, t=None: M.bar("panto", p, q, w, t or w)
    for dx in (-.63, .63):
        for sd in (-1, 1): z = C.ztop(.55) - .01; [M.prism("insul", "z", px + dx, sd * .55, r, a, c, n=10) for r, a, c in ((.050, z, zb - .02), (.075, z + .045, z + .070), (.075, z + .100, z + .125), (.075, z + .152, z + .166))]
        M.box("panto", px + dx - .04, px + dx + .04, -.60, .60, zb - .02, zb + .04)
    for sd in (-1, 1): M.box("panto", px - .70, px + .70, sd * .40, sd * .46, zb, zb + .05)
    kz, hz, kx = 4.28, 4.88, 1.04
    for g in (-1, 1):
        for sd in (-1, 1): b((px + g * .36, sd * .40, zb + .06), (px + g * kx, sd * .56, kz), .045); b((px + g * kx, sd * .56, kz), (px + g * .05, sd * .40, hz), .034)
        b((px + g * kx, -.58, kz), (px + g * kx, .58, kz), .034); b((px + g * .36, -.44, zb + .06), (px + g * .36, .44, zb + .06), .050); b((px + g * .60, -.46, (zb + kz) / 2 + .02), (px + g * kx, .56, kz), .022)
        M.box("dark", px + g * .16 - .03, px + g * .16 + .03, -.62, .62, hz + .05, hz + .09); [(M.bar("panto", (px + g * .16, sd * .62, hz + .07), (px + g * .16, sd * .88, hz - .05), .03, .025), b((px + g * .05, sd * .40, hz), (px + g * .16, sd * .40, hz + .055), .026)) for sd in (-1, 1)]
    b((px + .05, -.42, hz), (px + .05, .42, hz), .030); b((px - .05, -.42, hz), (px - .05, .42, hz), .030); M.prism("equip2", "x", 0., zb + .06, .045, px - .37, px + .37, n=8)
    for sd in (-1, 1): M.box("steel", px - 1.10, px + 1.45, *sorted((sd * .30, sd * .33)), CR + .02, CR + .05); [M.box("steel", px + d - .03, px + d + .03, *sorted((sd * .29, sd * .34)), C.ztop(.34) - .01, CR + .022) for d in (-1.0, .02, 1.35)]
def drum(M, x, y=.34, h=.36): z = C.ztop(y); M.prism("antenna", "z", x, y, .125, z - .02, z + h, n=16)
def aerial(M, x, y=-.58): z = C.ztop(y); M.prism("antenna", "z", x, y, .115, z - .03, z + .07, n=14); M.prism("dark", "z", x, y, .075, z + .07, z + .13, n=12); M.prism("antenna", "z", x, y, .060, z + .13, z + .19, n=12); M.prism("dark", "z", x, y, .025, z + .19, z + .25, n=8)
def barrier(M, xe, g):
    """yellow boards that close the gap between two cars, beside the gangway"""
    for s in (-1, 1): M.box("yellow", *sorted((xe - g * .01, xe + g * .185)), *sorted((s * 1.245, s * 1.285)), 1.30, 2.43)
# ---------------- layouts
PITCH = 1.94; CRISP = (XJ, XE, 3.08, 3.28)
def panes(a, b, mull, wide=.33, mid=.045):
    """window panes of a band from a to b: mullions between the seat bays, and a thin post in the middle of each"""
    e = [a + .055] + [v for m in mull for v in (m - wide / 2, m + wide / 2)] + [b - .055]; out = []
    for p, q in zip(e[::2], e[1::2]): c = (p + q) / 2; out += [(p, c - mid / 2), (c + mid / 2, q)] if q - p > 1.0 else [(p, q)]
    return out
def door(c, sl): return (c - DW, c + DW, sl, LEAF)
_k = lambda b, n, p=PITCH: [b - p * k for k in range(n, 0, -1)]; NARROW = (4.21, 4.74, (1.965, 2.690))
_um = [(5.25, 6.10, .24, "b"), (7.0, 9.0, .36, "t"), (9.4, 10.3, .18, "b"), (11.8, 14.1, .17, "c")]; _up = [(5.05, 5.90, .24, "b"), (6.10, 8.20, .36, "t"), (8.50, 10.30, .30, "g"), (10.40, 11.85, .14, "b"), (12.10, 13.50, .14, "b"), (13.75, 15.20, .20, "b")]; _us = [(5.1, 5.95, .24, "b"), (6.9, 8.6, .36, "t"), (9.25, 10.2, .17, "b"), (11.8, 12.5, .26, "b")]
_a = dict(door=2.81, yel=4.43, band=(4.52, 19.62), rear=19.59, mull=_k(19.81, 7), view=4.0, disp=4.79, lamp=6.69, slot=8.9, hatch=1.41); _b = {**_a, "door": 3.31, "hatch": 1.93, "view": 2.52}
KIND = {"a": _a, "p": dict(door=1.67, run=.92, yel=3.20, band=(3.28, 19.62), rear=19.59, mull=_k(19.81, 8), view=2.68, disp=4.52, lamp=6.30, slot=8.6, hatch=.37, panto=17.51), "b": _b, "g": dict(door=3.13, yel=5.60, band=(5.68, 18.98), rear=18.95, mull=[7.85, 10.10, 12.20, 14.40, 16.70], view=2.36, disp=6.36, lamp=4.45, slot=8.8, hatch=1.80, green=1)}
CARS = {"car01_kuha_254": dict(cab=1, kind="k1", under=[(6.4, 7.0, .30, "b"), (7.4, 8.4, .36, "t"), (9.2, 10.2, .22, "b"), (11.0, 11.6, .26, "b"), (12.6, 14.6, .20, "c")], seats=[(4.75, 20.2)]), "car02_moha_254": dict(kind="a", under=_um, seats=[(4.6, 19.6)], closet=1), "car03_moha_255": dict(kind="p", under=_up, seats=[(3.4, 19.6)]), "car04_saro_255": dict(kind="g", under=_us, seats=[(5.8, 18.9, "green")], closet=1), "car05_saha_254": dict(kind="b", under=_us, seats=[(4.6, 19.6)], closet=1),
        "car06_saha_255": dict(kind="a", under=_us, seats=[(4.6, 19.6)]), "car07_moha_254": dict(kind="a", under=_um, seats=[(4.6, 19.6)], closet=1), "car08_moha_255": dict(kind="p", under=_up, seats=[(3.4, 19.6)]), "car09_kuha_255": dict(cab=1, kind="k9", under=[(6.0, 7.6, .30, "b"), (7.9, 9.9, .20, "b"), (10.0, 11.4, .36, "t"), (11.6, 13.0, .24, "b"), (13.3, 14.9, .26, "b")], seats=[(4.7, 17.5)], closet=1)}
def plan(name):
    c = dict(cab=0, name=name, **{k: v for k, v in CARS[name].items() if k != "cab"}); c["cab"] = CARS[name].get("cab", 0); k = c["kind"]
    if k == "k1": c.update(doors=[door(3.0, 1)], yellow=[(XE, 4.60), (20.10, CAB_BODY)], bands=(4.70, 20.12), mull=_k(20.14, 7), view=[(3.92, 0)], disp=(4.95, 5.55), lamp=6.75, slot=(12.15, 1), hatch=[3.83])
    elif k == "k9": c.update(doors=[door(3.0, 1), door(18.60, 1)], yellow=[(XE, 4.60), (17.60, CAB_BODY)], bands=(4.62, 17.58), mull=_k(17.79, 6), view=[(3.92, 0), (19.55, 0)], disp=(15.45, 16.05), lamp=14.15, slot=(12.95, -1), hatch=[3.83])
    else: q = KIND[k]; c.update(run=q.get("run"), doors=[door(q["door"], -1)], yellow=[(.25, q["yel"]), (q["rear"], 20.25)], bands=q["band"], mull=q["mull"], view=[(q["view"], 0)], disp=(q["disp"], q["disp"] + .60), lamp=q["lamp"], slot=(q["slot"], 1), hatch=[q["hatch"]], panto=q.get("panto"), green=q.get("green"))
    a, b = c["bands"]; w = panes(a, b, c["mull"]) + ([NARROW] if k == "g" else []); c["wins"] = w; yl = [("yellow", sbox(u, Z1, v, 9)) for u, v in c["yellow"]]; band = sbox(a, 1.905, b, 2.730)
    c.update(x=lambda q: q, disps=[(*c["disp"], 2.900, 3.090)], body=(XJ if c["cab"] else .25, CAB_BODY if c["cab"] else 20.25), lights={"k1": "head", "k9": "tail"}.get(k, "off"), flip=k == "k9", paint=lambda sd: [("blue", _low), ("line", _mid), ("band", band)] + yl); return c
def build(name):
    p = plan(name); M = Mesh(); x0, x1 = p["body"]; cab = p["cab"]; wins = sorted(p["wins"]); sh = FRONT.sh; dom = unary_union([sbox(XJ, C.zb, x1, sh)]) if cab else sbox(x0, C.zb, x1, C.eaves)
    C.run = p.get("run")                                    # on cars 3 and 8 the door stands so near the end that its leaf has less room
    for s in (-1, 1): C.wall(M, s, x0, x1, wins, p["doors"], p["paint"](s), dom, CREW if cab else None, p["disps"])
    for a, b, *_ in p["doors"]: C.step(M, a - .05, b + .05)
    for s in (-1, 1):
        for z, m, e in ((3.076, "tailoff", p["lamp"]), (2.938, "headoff", p["lamp"] + .04)): O = shapely.Point(e, z).buffer(.026, quad_segs=3); C.lay(M, m, s, O, .008); M.ring_wall("steel", [A(x, s * C.width(q), q) for x, q in list(O.exterior.coords)[:-1]], [A(x, s * (C.width(q) + .008), q) for x, q in list(O.exterior.coords)[:-1]])
    if cab: front(M, p["lights"]); C.step(M, *CREW); roof(M, XE, x1, p["yellow"]); [C.rail(M, s, x, 1.236, 2.41, d=.040) for s in (-1, 1) for x in (CREW[0] - .055, CREW[1] + .055)]; aerial(M, 2.33); unit(M, x1, -1); drum(M, 15.30); C.vent(M, 9.4, .85, .36)
    else: roof(M, x0, x1, p["yellow"]); C.end_wall(M, x0, -1, "yellow"); barrier(M, x0, -1); unit(M, x0, 1); C.vent(M, 10.20 if p.get("panto") else 9.95, .80, .36, "equip2")
    C.end_wall(M, x1, 1, "yellow"); barrier(M, x1, 1); slots(M, *p["slot"]); C.floorpan(M, x0, x1); r0 = 2.40 if cab else x0 + .02; C.room(M, r0, x1 - .02, wins, [d[:2] for d in p["doors"]], (0, 1) if cab else (1, 1))
    if p.get("panto"): lozenge(M, p["panto"]); drum(M, 19.50, .30, .40); C.cable(M, p["panto"] + .75, x1 - .15)
    a, b = p["bands"]
    for x in (a - .06, b + .06): M.holes("lining", C.ring(), [rrect(-.42, .42, C.floor + .002, 2.85, .02)], lambda u, v: A(x, u, v))
    for a, b, *g in p["seats"]: C.seats(M, a, b, 1.16 if g else None, bool(g))
    if p.get("closet"): q = p["doors"][-1]; [C.closet(M, *((q[1] + .16, x1 - .45) if cab else (.50, q[0] - .16)), s) for s in (-1, 1)]
    C.under(M, p["under"], "moha" in name, (3.45, 17.85) if cab else None); return M
def write(files, out, only=()):
    os.makedirs(out, exist_ok=True); form = []; tot = 0
    for name, gap, desc in files:
        p = plan(name); form.append(dict(file=name, flip=p["flip"], gap=gap, length=CAB_LEN if p["cab"] else MID_LEN, doors=[f"door_{q}{k + 1}" for k in range(len(p["doors"])) for q in "LR"], desc=desc))
        if only and name not in only: continue
        M = build(name); seal(M); n = write_glb(M, os.path.join(out, name + ".glb"), name); tot += n; print(f"{name:24s} {n:6d} triangles", flush=True)
    json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1); print("total", tot)
