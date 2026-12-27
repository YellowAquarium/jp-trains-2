"""The cars of the E259 Narita Express: front with the two gangway leaves, liveries, layouts. e259_lowpoly.py writes the files."""
import os, json
import numpy as np, shapely
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import lowpoly_kit as K
from lowpoly_kit import MAT, Mesh, A, rrect, write_glb
from shell import seal, Sheet
from car import Coach, coupler, tris
import e259_front as F
MAT.update({"white": dict(c=(242, 243, 240), metal=0.0, rough=0.38), "red": dict(c=(208, 28, 44), metal=0.0, rough=0.40), "roof": dict(c=(142, 90, 88), metal=0.0, rough=0.75), "cap": dict(c=(46, 51, 59), metal=0.3, rough=0.28), "nosep": dict(c=(38, 43, 52), metal=0.15, rough=0.30),
            "cabgl": dict(c=(26, 36, 42), metal=0.3, rough=0.05, alpha=0.72), "lampblk": dict(c=(22, 23, 26), metal=0.2, rough=0.2), "skirtd": dict(c=(44, 48, 57), metal=0.15, rough=0.45), "antenna": dict(c=(112, 114, 119), metal=0.2, rough=0.5),
            "seat": dict(c=(72, 80, 100), metal=0.0, rough=0.85), "seatg": dict(c=(112, 76, 54), metal=0.0, rough=0.7)})
XE, XJ = F.XE, F.XJ; CAB_BODY, CAB_LEN, MID_LEN = 21.0, 21.25, 20.5; ZG = 1.806       # foot of the window band
FRONT = F.make(); NOSE = FRONT.sheet(); SH = F.shapes(FRONT)
C = Coach(FRONT.ring(), (1.66, 3.06), eaves=3.14, grey=1.06, floor=1.14, lin=1.36, wz=(1.832, 2.590), wr=.02, dz=(1.15, 3.0), dwin=(.23, 1.815, 2.785, .035), di=.05, crew_win=(2.17, 2.765), pitch=1.02, wb=1.05, bogies=(3.19, 17.31), top=2.95, gw=.42, gtop=2.95, door_r=.10)
CREW, DW = (2.44, 3.06), .4675
# ---------------- skirt: white wings above and below a dark lip that runs round the front
_S = FRONT; _t = np.arange(0, _S.te, .005); _P = _S.point(_t, np.full(len(_t), _S.zb)); _X, _Y = _P[:, 0] - _P[0, 0], _P[:, 1] / _P[:, 1].max(); SK_Z = (.15, .33, .37, .60, .85); TS = _S.t_x(1.45)
def sk_point(t, z):
    t, z = np.broadcast_arrays(np.asarray(t, float), np.asarray(z, float)); w = 1.345 - (.85 - z) * .19; return np.stack([np.interp(z, (.15, .33, .37, .85), (-.035, -.035, -.010, .045)) + np.interp(t, _t, _X), np.interp(t, _t, _Y) * w, z], -1)
def sk_normal(t, z):
    e = .004; t, z = np.asarray(t, float), np.asarray(z, float); s = np.where(z > .84, -e, e); m = lambda q: sk_point(np.abs(q), z) * np.where(q[..., None] < 0, [1, -1, 1], [1, 1, 1]); n = np.cross((sk_point(t, z + s) - sk_point(t, z)) * np.sign(s)[..., None], m(t + e) - m(t - e)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
_m = int(np.argmax(_Y > .9995)); sk_y = lambda y, z: float(np.interp(y / (1.345 - (.85 - z) * .19), _Y[:_m], _t[:_m])); sk_x = lambda x: float(np.interp(x - .02, _X, _t))
SK = Sheet(sorted({0, .3, .55, .72, .86, .98, 1.08, 1.18, 1.28, 1.38, 1.48, 1.60, 1.75, 1.95, TS}), SK_Z, sk_point, sk_normal)
_q = lambda L: [(sk_y(y, z), z) for y, z in L]
def _curve(P, n=6):
    """smooth line through the points (t, z)"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        k = [np.linalg.norm(q) ** .5 + 1e-9 for q in (b - a, c - b, d - c)]; m1 = (c - b) + k[1] * ((b - a) / k[0] - (c - a) / (k[0] + k[1])); m2 = (c - b) + k[1] * ((d - c) / k[2] - (d - b) / (k[1] + k[2]))
        out.append((2 * u**3 - 3 * u**2 + 1) * b + (u**3 - 2 * u**2 + u) * m1 + (3 * u**2 - 2 * u**3) * c + (u**3 - u**2) * m2)
    return [tuple(q) for q in np.vstack(out + [P[-1:]])]
# the lines between the colours, each one curve: inner edge of the upper wing, lip under the upper wing, lip over the lower wing
_IN = _q([(.665, .85)]) + _curve(_q([(.655, .52), (.640, .455), (.605, .397), (.565, .345)])); _HI = _curve(_q([(.565, .345), (.72, .350), (.86, .395), (1.00, .475), (1.12, .565)]) + [(sk_x(.66), .70), (sk_x(.93), .835)])
_LO = _curve(_q([(.70, .15), (.84, .185), (1.00, .285), (1.13, .395)]) + [(sk_x(.70), .488), (sk_x(.95), .575)])
UP = Polygon(_IN + _HI[1:] + [(sk_x(.93), .85)]).buffer(0)          # upper wing, white
LOW = Polygon(_LO + [(sk_x(.93), .53), (sk_x(.70), .37), (sk_x(.50), .235), (sk_x(.38), .15)]).buffer(0)     # lower wing, white
_k = min(range(len(_HI)), key=lambda i: abs(_HI[i][1] - .60)); LIP = Polygon([(0, .15)] + _LO + _HI[_k::-1] + [(0, .345)]).buffer(.0005)
SKIRT = unary_union([UP, LOW, LIP]).buffer(0)
def skirt(M):
    for s in (-1, 1):
        SK.paint(M, [("skirtd", SKIRT), ("white", UP), ("white", LOW)], s, SKIRT); SK.lay(M, "skirtd", SKIRT, s, -.03, True); SK.edge(M, "skirtd", SKIRT, s, -.03, 0)
        M.box("black", .16, .24, s * .70, s * .76, .48, C.zb + .02); M.box("equip2", .20, .28, s * .50, s * .60, .74, C.zb + .02); M.box("equip2", .22, .26, s * .53, s * .57, .60, .76)
    M.box("equip2", .20, .27, -.68, .68, .655, .725); M.box("equip", .98, 1.74, -1.14, 1.14, .32, C.zb + .02)
# ---------------- the two leaves in front of the gangway. Each hangs on two arms of one length, on pivots inside the front: so it lifts straight out of the front, hangs in the
# gap for a moment, swings aside and stands outside, beside the gangway, square to the track. In plan, for the leaf at +y; the other one is its mirror image
OUTSIDE = (-.0875, .470)                                # metres that a leaf ends up out of the front, and away from the middle
_d = np.hypot(*OUTSIDE); LINK = np.array([OUTSIDE[0] / 2 + .10 * OUTSIDE[1] / _d, OUTSIDE[1] / 2 - .10 * OUTSIDE[0] / _d])            # from the pin on the leaf to the pivot, with the leaf shut: the same for both arms, (x, y)
_a = np.arctan2(OUTSIDE[0] - LINK[0], OUTSIDE[1] - LINK[1]) - np.arctan2(-LINK[0], -LINK[1]); SWING = float(np.degrees(_a % (2 * np.pi)))        # degrees that they turn, first out of the front and then aside
# pivot (x, y, z), then the bow that takes the arm round the edge of the opening: its radius about the pivot, and where it begins and ends, in degrees before the pin.
# The pins stand so close behind the leaf that nothing of the arms shows past it from the side, once it is open
ARMS = dict(top=((.184, .476, 2.85), .155, 10.6, 2.8), low=((.120, .526, 1.95), .120, 24.5, 15.4))
def _turn(p, a): a = np.radians(a); return np.array([np.cos(a) * p[0] + np.sin(a) * p[1], np.cos(a) * p[1] - np.sin(a) * p[0]])           # (x, y) turned from the middle outwards, by way of the front
def _off(q): return _turn(-LINK, SWING * q)             # from a pivot to the pin of its arm, (x, y), once it has turned by the share q
def _swing():
    """[(time from 0 to 1, share of the swing)]: out, a short halt, aside; it springs back twice, less each time, as it settles"""
    out = []; s = lambda v: v * v * (3 - 2 * v)
    for t in np.r_[np.linspace(0, 1, 49), np.linspace(1, 1 / K.DOORS_OPEN, 21)[1:]]:
        a = .30 * s(min(t / .17, 1)) + .05 * min(max((t - .10) / .32, 0), 1); w = max(t - .40, 0) / .60; b = min(t, 1) - 1; w = min(w, 1); q = a + (1 - a) * w * w * (1.7 - .7 * w); u = max(t - 1, 0) * K.DOORS_OPEN / (1 - K.DOORS_OPEN)
        if t > 1: q = 1 - (.036 * np.sin(np.pi * u / .58) if u < .58 else .008 * np.sin(np.pi * (u - .58) / .42))
        out.append((float(t * K.DOORS_OPEN), float(q)))
    return out
SWINGS = _swing()
_ty = lambda y, z: float(np.interp(y, FRONT.point(np.linspace(0, 2.2, 89), np.full(89, z))[:, 1], np.linspace(0, 2.2, 89)))       # place on the front at y
def _arm(M, s, key):
    (px, py, pz), r, l1, l2 = ARMS[key]; P = np.array([px, py]); tip = P - LINK; u = -LINK / np.hypot(*LINK)          # as it stands with the leaf shut
    L = np.array([P] + [P + _turn(u, -q) * r for q in np.linspace(l1, l2, 4)] + [tip])
    for _ in range(2): L = np.r_[L[:1], np.stack([.75 * L[:-1] + .25 * L[1:], .25 * L[:-1] + .75 * L[1:]], 1).reshape(-1, 2)[1:-1], L[-1:]]          # an even bend in place of corners
    line = shapely.LineString(L).simplify(.0015).buffer(.012, quad_segs=2).union(shapely.Point(*P).buffer(.020, quad_segs=2)).union(shapely.Point(*tip).buffer(.017, quad_segs=2)).simplify(.001); O = list(line.exterior.coords)[:-1]
    with M.part(f"gangway_arm_{key}_{'L' if s < 0 else 'R'}", kind="gangway", doors=True, ref=A(px, s * py, pz), keys=[(t, 0., 0., 0., -s * SWING * q) for t, q in SWINGS]):
        for z in (pz - .012, pz + .012): M.holes("equip2", O, [list(h.coords)[:-1] for h in line.interiors], lambda u, v: A(u, s * v, z))
        M.ring_wall("equip2", [A(u, s * v, pz - .012) for u, v in O], [A(u, s * v, pz + .012) for u, v in O])
def gangway(M):
    S, N = FRONT, NOSE; g = F.GATE; leaf = SH["gate"].buffer(-.008, join_style=2).union(sbox(0, F.GATE["z0"] + .008, .1, F.GATE["z1"] - .008)).intersection(sbox(.0008, 0, 9, 9))
    for s, n in ((-1, "L"), (1, "R")):
        with M.part(f"gangway_door_{n}", kind="gangway", doors=True, ref=A(0, 0, 2.1), keys=[(t, *(_off(q) - _off(0)) * (1, s), 0., 0.) for t, q in SWINGS]):
            N.lay(M, "nosep", leaf, s); N.lay(M, "black", leaf, s, -.028, True); N.edge(M, "steel", leaf, s, -.028, -.010); N.edge(M, "nosep", leaf, s, -.010, 0)
            for (px, py, pz), *_ in ARMS.values():      # brackets for the tips of the arms: a web behind the leaf, with the pin at its end
                y = py - LINK[1]; xp = px - LINK[0]; x = float(S.point(_ty(y, pz), pz).ravel()[0]) + .026; a, b = sorted((s * (y - .011), s * (y + .011)))
                for z in (pz - .030, pz + .016): M.box("equip2", x, xp + .012, a, b, z, z + .014)
                M.prism("steel", "z", xp, s * y, .009, pz - .034, pz + .034, n=8)
        for key in ARMS: _arm(M, s, key)
        for (px, py, pz), *_ in ARMS.values():          # pivots, held from the side of the opening
            M.prism("steel", "z", px, s * py, .012, pz - .05, pz + .05, n=8); a, b = sorted((s * (py - .018), s * .642)); [M.box("equip2", px - .010, px + .030, a, b, z, z + .012) for z in (pz - .048, pz + .036)]
    # the bellows, folded behind a frame. They come out of one of two coupled trains alone, and the frame meets the folded one of the other train
    out = lambda d=0.: rrect(-.415 - d, .415 + d, 1.175 - d, 3.12 + d, .10 + d, seg=3); f = lambda P, x: [A(x, u, v) for u, v in P]; X0, D = .40, .135; X1 = X0 - D; GAP = .54; reach = GAP + 2 * (X1 - .025) - .003
    with M.part("gangway", kind="gangway", ref=A(X0 - .001, 0, 2.1), stretch=1 + reach / (D - .002), tuck=True):
        Z = [(X0 - .001 - (D - .002) * k / 14, 0. if k % 2 else -.040) for k in range(15)]
        for (xa, da), (xc, dc) in zip(Z, Z[1:]): M.ring_wall("bellows", f(out(da), xa), f(out(dc), xc)); M.ring_wall("bellows", f(out(-.075 + da * .5), xa), f(out(-.075 + dc * .5), xc))
    for d in (.003, -.097): M.ring_wall("bellows", f(out(d), X1), f(out(d), X0 - .001))          # the sleeve that holds them
    with M.part("gangway_head", kind="gangway", ref=A(X1, 0, 2.1), slide=A(-reach, 0, 0)):
        o, i = out(.004), out(-.092); M.ring_wall("equip2", f(o, X1 - .025), f(o, X1)); M.ring_wall("equip2", f(i, X1 - .025), f(i, X1)); [M.holes("equip2", o, [i], lambda u, v, x=x: A(x, u, v)) for x in (X1 - .025, X1)]
    # room behind the leaves: dark lining of the cheeks where the side windows show it (further down the walls below close the room), back wall with the inner door
    for s in (-1, 1): N.lay(M, "black", SH["area"].intersection(sbox(g["t"], 1.50, S.t_x(XJ), S.sh + .10).union(sbox(g["t"], S.sh, 1.75, S.sh + .45))).difference(SH["win"].buffer(.02)).difference(SH["screen"].buffer(.02)).difference(SH["lens"].buffer(.02)), s, -.022, True)
    w = rrect(-.24, .24, 1.95, 2.80, .04, seg=2); P = [(-.62, 1.02), (.62, 1.02), (.62, 3.24), (-.62, 3.24)]; M.holes("black", P, [w], lambda u, v: A(X0, u, v)); M.fan("cabgl", f(w, X0 + .01)); M.box("dark", X0 + .05, X0 + .06, -.42, .42, 1.02, 3.2)
    P = [(.325, 0), (.330, .40), (.350, .66), (.52, .78), (1.10, .95), (1.10, 0)]; [M.holes("black", [(x, q * y) for x, y in P], [], lambda u, v: A(u, v, 3.268)) for q in (-1, 1)]          # shelf under the windscreen
    # black cheeks of the opening, from its edge in the skin straight back to the wall
    v = np.linspace(1.02, g["z1"] + .01, 16); q = S.point(np.full(len(v), g["t"] + .003), v); q[:, 0] += .003
    for s in (-1, 1):
        for a, b in zip(q * (1, s, 1), q[1:] * (1, s, 1)):
            c = (A(*a), A(*b), A(X0 + .05, *b[1:]), A(X0 + .05, *a[1:])); M.quad("black", *(c if s > 0 else c[::-1]))
def front(M, lights):
    S, N, P = FRONT, NOSE, SH; hd, tl = {"head": "head"}.get(lights, "headoff"), {"tail": "tail"}.get(lights, "tailoff")
    for s in (-1, 1):
        L = [("white", sbox(0, 0, 9, 9)), ("roof", ROOFTOP), ("cap", P["cap"]), ("nosep", P["panel"]), ("cap", P["win"])] + [("cabgl", q) for q in P["panes"]] + [("cap", P["bar"]), ("cabgl", P["screen"]), ("black", P["line"]), ("lampblk", P["lens"].buffer(.014, quad_segs=3))] + [(hd, q) for q in P["head"]] + [(tl, q) for q in P["tail"]] + [(None, P["notch"]), (None, P["gate"])]
        N.paint(M, L, s, P["area"]); N.edge(M, "black", P["notch"], s, 0, -.05, True); N.edge(M, "black", P["gate"], s, 0, -.016)
    z = C.zb + .012; ts = np.array([t for t in N.ts if t <= S.t_x(XJ) + 1e-6]); R = [(x, y) for x, y, _ in S.point(ts, C.zb)]; a, zt = .395, 1.08; pts = [(x + .004, y - .003) for x, y in R if y > a + .02]; xa = float(np.interp(a, [y for _, y in R], [x for x, _ in R]))
    for s in (-1, 1): M.holes("black", [(1.0, 0.), (1.0, a), (xa, a)] + pts + [(XJ, 0.)], [], lambda u, v: A(u, s * v, z)); M.quad("black", *(A(x, s * a, q) for x, q in ((xa + .05, C.zb), (1., C.zb), (1., zt), (xa + .05, zt))))
    M.quad("black", *(A(x, y, zt) for x, y in ((.06, -a), (1., -a), (1., a), (.06, a)))); M.quad("black", *(A(1., y, q) for y, q in ((-a, C.zb), (a, C.zb), (a, zt), (-a, zt)))); coupler(M, -.25, .84); M.box("equip2", -.30, .06, -.21, .21, .42, .66); M.box("dark", -.312, -.30, -.15, .15, .47, .61); [M.box("equip2", -.11, -.045, s * .13, s * .165, .64, .72) for s in (-1, 1)]
    for y0, y1 in ((.004, .110), (-.110, -.004)): M.box("steel", .015, .046, y0, y1, 1.094, 1.110)
    skirt(M); gangway(M); wipers(M)
    inner = sbox(.02, 3.32, S.te - .02, S.vf - .01).union(sbox(1.75, S.sh, S.te - .02, 3.4)).difference(unary_union([q.buffer(.015) for q in (P["screen"], *P["panes"])]))      # dark lining of the cab, seen through the glass
    for s in (-1, 1): N.lay(M, "dark", inner, s, -.018, True); N.lay(M, "white", sbox(S.t_x(XJ) + .005, S.sh - .03, S.te, S.sh), s, -.004)          # and a strip behind the joint over the doors
    # inside: floor, desk, seat, wall behind the driver
    zf = 1.98; M.box("floor", .95, 3.0, -1.22, 1.22, zf - .04, zf, faces="top"); M.extrude_xz("desk", [(.72, 2.55), (1.30, 2.55), (1.30, 2.72), (1.08, 2.88), (.72, 2.92)], -.95, .95); M.box("seatg", 1.80, 2.24, .28, .74, 2.40, 2.52); M.box("seatg", 2.18, 2.30, .30, .72, 2.50, 3.22); M.box("dark", 1.96, 2.08, .46, .56, zf, 2.40); M.fan("lining", [A(3.05, y, z) for y, z in C.ring()]); M.holes("lining", [(-.9, C.top), (.9, C.top), (.86, 3.68), (.6, 3.80), (-.6, 3.80), (-.86, 3.68)], [], lambda u, v: A(3.05, u, v))
def wipers(M):
    S = FRONT; f = lambda y, z, o: (lambda tv: A(*((S.point(*tv[0])[0] + S.normal(*tv[0])[0] * o) * (1, 1 if y >= 0 else -1, 1))))(S._see((1, 2), [(abs(y), z)]))
    for a, m, b0, b1 in (((.50, 3.305), (.62, 3.44), (.60, 3.38), (.72, 3.66)), ((-.10, 3.310), (.20, 3.400), (-.15, 3.392), (.46, 3.402)), ((-.60, 3.310), (-.25, 3.420), (-.62, 3.385), (-.02, 3.440))):
        M.bar("dark", f(*a, .02), f(*m, .035), .028, .018); M.bar("dark", f(*b0, .014), f(*b1, .014), .018, .016); p = f(*a, .012); M.box("dark", p[0] - .012, p[0] + .02, p[1] - .025, p[1] + .025, p[2] - .025, p[2] + .025)
# ---------------- roof: red shoulders from the window band on, a dull red top
ROOFTOP = FRONT.plan([(4.23, -.1), (4.23, 1.06), (5.6, 1.06), (5.6, -.1)], .1)           # behind the dark cab top
def roof(M, x0, x1, xw=None):
    P = [p for p in C.sec if p[1] >= C.eaves - 1e-6]
    for sd in (-1, 1):
        for (ya, za), (yb, zb) in zip(P, P[1:]):
            for a, b, m in ([(x0, xw, "white"), (xw, x1, "red")] if xw and ya > C.grey + 1e-3 else [(x0, x1, "red" if ya > C.grey + 1e-3 else "roof")]): q = [A(a, sd * ya, za), A(b, sd * ya, za), A(b, sd * yb, zb), A(a, sd * yb, zb)]; M.quad(m, *(q if sd < 0 else q[::-1]))
def aerial(M, x): z = C.crown; M.prism("red", "z", x, 0., .16, z - .02, z + .025, n=14); M.prism("antenna", "z", x, 0., .075, z + .025, z + .05, n=12); M.prism("antenna", "z", x, 0., .052, z + .05, z + .27, n=12); M.prism("antenna", "z", x, 0., .044, z + .27, z + .30, n=12)
# ---------------- layouts
PX = 45.95; xg = lambda p: (p - 237) / PX; xh = lambda p: (1248 - p) / PX; xm = lambda p: .25 + (p - 283) / PX
def panes(a, b, pillars, w=.33): e = [a + .02] + [v for p in pillars for v in (p - w / 2, p + w / 2)] + [b - .02]; return list(zip(e[::2], e[1::2]))
CREASE = 2.92; LEAF = []; _mid = panes(3.22, 17.28, [5.15, 7.19, 9.24, 11.28, 13.33, 15.37]); FAR = [(284, 341, .29, "b")]
_ma = dict(under=[(505, 634, .29, "b"), (637, 665, .30, "t"), (669, 813, .29, "c"), (817, 890, .29, "b"), (893, 979, .29, "b")], roof=dict(panto=[(2.86, False, True)], box=[8.24], aerial=[10.26])); _mb = dict(under=[(509, 617, .29, "b"), (623, 648, .30, "t"), (654, 799, .29, "c"), (801, 824, .40, "b"), (826, 979, .29, "b")], roof=dict(box=[2.60], aerial=[10.26]))
KIND = {
    "kuro": dict(cab=1, x=xg, doors=[(3.795 - DW, 3.795 + DW, 1, LEAF)], band=(6.79, 14.65), wins=panes(6.79, 14.65, [8.97, 11.28, 13.59]), disp=(6.84, 7.38), lamp=7.79, under=[(497, 527, .30, "t"), (545, 696, .29, "b"), (700, 845, .29, "c"), (853, 880, .29, "b"), (885, 917, .29, "b"), (921, 957, .29, "b"), (963, 988, .30, "t"), (1144, 1195, .29, "b")], seats=[(6.9, 14.6, "green")], roof=dict(aerial=[5.51, 8.51, 11.51, 14.52], box=[18.65]), closets=[(17.4, 20.3, 1), (17.4, 20.3, -1)], part=[(4.45, 1), (6.72, 1), (14.75, 1)]),
    "kuha": dict(cab=1, x=xh, doors=[(3.79 - DW, 3.79 + DW, 1, LEAF), (18.46 - DW, 18.46 + DW, -1, LEAF)], band=(6.15, 16.14), wins=panes(6.15, 16.14, [8.07, 10.12, 12.17, 14.22]), disp=(6.20, 6.74), lamp=7.20, under=[(947, 969, .30, "t"), (789, 940, .29, "b"), (640, 785, .29, "c"), (604, 632, .29, "b"), (567, 600, .29, "b"), (527, 563, .29, "b"), (498, 523, .30, "t"), (290, 341, .29, "b")], seats=[(6.25, 16.1)], roof=dict(aerial=[5.50, 8.50, 11.50], box=[18.65]), closets=[(19.1, 20.6, 1), (19.1, 20.6, -1)], part=[(4.45, 1), (6.08, 1), (16.24, 1)]),
    "m3": {**_ma, "roof": dict(panto=[(2.86, False, True), (17.64, True, False)], box=[8.24], aerial=[10.26]), "seats": [(3.3, 16.2)]}, "m1": _ma, "m2": _mb}
CARS = {}
for u, n0 in ((1, 1), (2, 7)):
    for k, (nm, kd) in enumerate((("kuha_e258", "kuha"), ("moha_e258", "m2"), ("moha_e259", "m1"), ("moha_e258_500", "m2"), ("moha_e259_500", "m3"), ("kuro_e259", "kuro"))): CARS[f"car{n0 + k:02d}_{nm}"] = dict(kind=kd, unit=u)
LIGHTS = {"car12_kuro_e259": "head", "car01_kuha_e258": "tail"}
def plan(name):
    c = {**dict(doors=[(.91 - DW, .91 + DW, 1, LEAF), (19.59 - DW, 19.59 + DW, -1, LEAF)], band=(3.22, 17.28), wins=_mid, disp=(16.68, 17.22), lamp=16.25, seats=[(3.3, 17.2)], cab=0, x=xm, part=[(3.14, 1), (17.36, 1)]), **KIND[CARS[name]["kind"]], **CARS[name]}; a, b = c["band"]
    c.update(disps=[(*c["disp"], 2.885, 3.020)], body=(XJ if c["cab"] else .25, CAB_BODY if c["cab"] else 20.25), lights=LIGHTS.get(name, "off"), flip="kuha" in name, paint=lambda sd: [("band", sbox(a, ZG, b, C.eaves))]); return c
def build(name):
    p = plan(name); M = Mesh(); x0, x1 = p["body"]; cab = p["cab"]; wins = sorted(p["wins"]); sh = FRONT.sh; dom = unary_union([sbox(XJ, C.zb, x1, sh), sbox(XE, sh - .1, x1, C.eaves)]) if cab else sbox(x0, C.zb, x1, C.eaves)
    for s in (-1, 1): C.wall(M, s, x0, x1, wins, p["doors"], p["paint"](s), dom, CREW if cab else None, p["disps"])
    for a, b, *_ in p["doors"]: C.step(M, a, b)
    for s in (-1, 1):
        for z, m, e in ((2.965, "tailoff", p["lamp"]), (2.870, "headoff", p["lamp"] + .03)): O = shapely.Point(e, z).buffer(.026, quad_segs=3); C.lay(M, m, s, O, .008); M.ring_wall("steel", [A(x, s * C.width(q), q) for x, q in list(O.exterior.coords)[:-1]], [A(x, s * (C.width(q) + .008), q) for x, q in list(O.exterior.coords)[:-1]])
    if cab: front(M, p["lights"]); C.step(M, *CREW); roof(M, XE, x1, p["band"][0]); [C.rail(M, s, x, 1.20, 2.42, d=.035) for s in (-1, 1) for x in (CREW[0] - .075, CREW[1] + .075)]
    else: roof(M, x0, x1); C.end_wall(M, x0, -1, "white")
    C.end_wall(M, x1, 1, "white"); C.floorpan(M, x0, x1); r0 = 3.07 if cab else x0 + .02; C.room(M, r0, x1 - .02, wins, [d[:2] for d in p["doors"]], (0, 1) if cab else (1, 1))
    for x, _ in p["part"]: M.holes("lining", C.ring(), [rrect(-.42, .42, C.floor + .002, 2.85, .02)], lambda u, v: A(x, u, v))
    for a, b, *g in p["seats"]: C.seats(M, a, b, 1.16 if g else None, bool(g))
    for q in p.get("closets", ()): C.closet(M, *q)
    r = p["roof"]; [aerial(M, x) for x in r.get("aerial", ())]; [C.vent(M, x, .40, .19) for x in r.get("box", ())]
    for x, turned, up in r.get("panto", ()): C.panto(M, x, turned, up); C.cable(M, x + (.75 if turned else -.75), (x1 - .15) if turned else (x0 + .15))
    C.under(M, [(*sorted((p["x"](a), p["x"](b))), z, k) for a, b, z, k in p["under"]], "moha" in name, (3.92, 18.05) if cab else None); return M
def write(files, out, only=()):
    os.makedirs(out, exist_ok=True); form = []; tot = 0
    for name, gap, desc in files:
        p = plan(name); form.append(dict(file=name, flip=p["flip"], gap=gap, length=CAB_LEN if p["cab"] else MID_LEN, doors=[f"door_{q}{k + 1}" for k in range(len(p["doors"])) for q in "LR"], desc=desc))
        if only and name not in only: continue
        M = build(name); seal(M); n = write_glb(M, os.path.join(out, name + ".glb"), name); tot += n; print(f"{name:24s} {n:6d} triangles", flush=True)
    json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1); print("total", tot)
