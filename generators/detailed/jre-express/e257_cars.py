"""The cars of the E257-500 (Boso) and E257-2000 (Odoriko) sets: fronts, liveries, layouts. e257_500_lowpoly.py and e257_2000_lowpoly.py write the files."""
import sys, os, json
import numpy as np, shapely
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator as Q
import lowpoly_kit as K
from lowpoly_kit import MAT, Mesh, A, rrect, write_glb
from shell import Sheet
from car import Coach, coupler, tris
import e257_front as F
MAT.update({"nosep": dict(c=(28, 29, 33), metal=0.1, rough=0.35), "silver": dict(c=(203, 206, 210), metal=0.2, rough=0.4), "seat": dict(c=(58, 78, 138), metal=0.0, rough=0.85), "seatg": dict(c=(96, 72, 60), metal=0.0, rough=0.8)})
PX = 45.9; XE, XJ = F.XE, F.XJ; CAB_BODY, CAB_LEN, MID_LEN = 20.43, 20.68, 20.5
FRONT = {k: F.make(k) for k in ("sl", "gw")}; NOSE = {k: s.sheet() for k, s in FRONT.items()}
C = Coach(FRONT["gw"].ring(), (1.62, 2.74), dz=(1.10, 2.925), eaves=3.372)
CREW, DOOR = (1.86, 2.477), (2.76, 3.70)
# ---------------- skirt: a thin leaning plate, its lower part folded inwards at the sides
FOLD = .43; SK_Z = (.15, FOLD, .70); _S = FRONT["gw"]
def _sx(t): x = np.interp(t, _S._pt, _S._px); return x * (1 - .35 * np.clip(1 - (x - .35) / .55, 0, 1))
def sk_point(t, z):
    t, z = np.broadcast_arrays(np.asarray(t, float), np.asarray(z, float)); w = 1.322 - np.clip(FOLD - z, 0, 1) * .95; y = np.interp(t, _S._pt, _S._py) / _S._py.max() * w; return np.stack([.012 + (z - .15) * .17 + _sx(t), y, z], -1)
def sk_normal(t, z):
    e = .004; t, z = np.asarray(t, float), np.asarray(z, float); s = np.where(z >= FOLD - 1e-6, e, -e); m = lambda q: sk_point(np.abs(q), z) * np.where(q[..., None] < 0, [1, -1, 1], [1, 1, 1]); n = np.cross((sk_point(t, z + s) - sk_point(t, z)) * np.sign(s)[..., None], m(t + e) - m(t - e)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
sk_x = lambda x: float(np.interp(x - .06, _sx(_S._pt), _S._pt)); _yy = np.minimum(_S._py, _S._py.max() - 1e-4); sk_y = lambda y: float(np.interp(y / 1.322 * _S._py.max(), _S._py[:np.argmax(_S._py > _S._py.max() - 2e-4)], _S._pt[:np.argmax(_S._py > _S._py.max() - 2e-4)]))
SK = Sheet(sorted({0, .3, .6, .85, 1.0, 1.12, 1.22, 1.32, 1.42, 1.54, 1.68, 1.9, 2.3, 2.7, sk_x(1.61)}), SK_Z, sk_point, sk_normal)
SK_REAR = [(sk_x(1.61), .70), (sk_x(1.61), .585), (sk_x(1.44), .37), (sk_x(1.30), .235), (sk_x(1.18), .165), (sk_x(1.08), .15)]
def _p(L): return [(sk_y(y), z) for y, z in L]
SK_ODO = dict(out=Polygon([(0, .15), (0, .497)] + _p([(.966, .497), (.966, .70)]) + SK_REAR), white=[Polygon(_p([(.966, .8), (.966, .497), (.731, .497), (.907, .325)]) + [(sk_x(1.7), .325), (sk_x(1.7), .8)]), Polygon([(0, .1)] + _p([(.80, .1), (.757, .15), (.60, .285)]) + [(0, .285)])])
SK_BOSO = dict(out=Polygon([(0, .174), (0, .305)] + _p([(.517, .305), (.517, .588), (.96, .588), (.96, .70)]) + SK_REAR[:-1] + [(sk_x(1.12), .174)]), white=[])
def skirt(M, boso):
    q = SK_BOSO if boso else SK_ODO; out = q["out"].buffer(0); w = unary_union(q["white"]) if q["white"] else Polygon()
    for s in (-1, 1):
        L = [("yellow", out)] if boso else [("skirtd", out), ("white", w.intersection(out))]
        if not boso and s < 0: L += [("black", Polygon([(sk_y(y) + .031 * np.cos(a), z + .031 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)])) for y in (1.05, 1.13, 1.205) for z in (.565, .465)]
        SK.paint(M, L, s, out); SK.lay(M, "skirtd", out, s, -.03, True); SK.edge(M, "yellow" if boso else "skirtd", out, s, -.03, 0)
        # what hangs in the open space above the plate
        for y0, y1 in ((.67, .72), (.90, .95)): M.box("black", .34, .42, s * y0, s * y1, .50, C.zb + .02)
        M.box("black", .34, .42, s * .67, s * .95, .82, C.zb + .02); M.box("black", .38, .42, s * .67, s * .95, .50, .56); M.box("equip2", .30, .38, s * .50, s * .60, .74, C.zb + .02); M.box("equip2", .32, .36, s * .53, s * .57, .60, .76); M.box("black", .60, 1.35, s * 1.10, s * 1.14, .60, C.zb + .02); M.box("black", 1.30, 1.36, s * .95, s * 1.14, .60, C.zb + .02)
    M.box("equip2", .30, .36, -.62, .62, .655, .725)
# ---------------- cab
def front(M, kind, lights, boso, moving=False):
    S, N = FRONT[kind], NOSE[kind]; P = SHAPES[kind, boso]; hd, tl = {"head": "head"}.get(lights, "headoff"), {"tail": "tail"}.get(lights, "tailoff")
    for s in (-1, 1):
        if boso: L = [("yellow", P["hood"]), ("nosep", P["frame"]), ("silver", P["panel"]), ("nosep", P["cen"]), ("nosep", P["lens"])]
        else: L = [("blue", P["bumper"]), ("nosep", P["low"]), ("nosep", P["up"]), ("blue", P["stripe"]), ("nosep", P["frame"]), ("nosep", P["lens"])]
        L = [("white", sbox(0, 0, 9, 9)), ("roof", P["grey"])] + L + [(hd, q) for q in P["head"]] + [(tl, q) for q in P["tail"]] + [("nosep", P["cap"])] + [("headoff", q) for q in P["caps"]] + [("cabgl", P["screen"]), ("cabgl", P["win"]), ("nosep", P["post"])]
        if kind == "sl": L.append(("display_front_destination", P["disp"]))
        L += [(None, P["notch"])] + ([(None, P["hole"])] if kind == "gw" else []); N.paint(M, L, s, P["area"]); N.edge(M, "black", P["notch"], s, 0, -.04, True)
        # a frame standing a little proud round the lamps
        for q, m in ((P["lens"], "nosep" if boso else "white"),): r = q.buffer(.030, quad_segs=3).difference(q.buffer(.018, quad_segs=2)); N.raised(M, m, r, s, .006)
        if kind == "sl": P0 = [(.97, 2.215), (0, 2.215)]
        else: P0 = [(1.075, 2.225), (.585, 2.225)]
        m = "steel" if boso else "dark"; n = 8; Y = np.linspace(P0[0][0], P0[1][0], n); T = S._see((1, 2), [(y, P0[0][1]) for y in Y]); R = [A(*(q * (1, s, 1))) for q in S.point(T[:, 0], T[:, 1]) + S.normal(T[:, 0], T[:, 1]) * .045]          # grab bar
        for a, b in zip(R, R[1:]): M.bar(m, a, b, .030, .030)
        for k in ((0, 3) if kind == "sl" else (0, n - 1)): a = S.point(T[k, 0], T[k, 1])[0] * (1, s, 1); M.bar(m, A(*a), R[k], .025, .025)
    ts = np.array([t for t in N.ts if t <= S.t_x(XJ) + 1e-6]); R = [(x, y) for x, y, _ in S.point(ts, C.zb)]; a, zt = P["notch_"]; pts = [(x + .004, y - .003) for x, y in R if y > a + .02]; xa = float(np.interp(a, [y for _, y in R], [x for x, _ in R])); z = C.zb + .012
    for s in (-1, 1): M.holes("black", [(1.0, 0.), (1.0, a), (xa, a)] + pts + [(XJ, 0.)], [], lambda u, v: A(u, s * v, z)); M.quad("black", *(A(x, s * a, q) for x, q in ((xa + .03, C.zb), (1., C.zb), (1., zt), (xa + .03, zt))))
    M.quad("black", *(A(x, y, zt - .002) for x, y in ((.03, -a), (1., -a), (1., a), (.03, a)))); M.quad("black", *(A(1., y, q) for y, q in ((-a, C.zb), (a, C.zb), (a, zt), (-a, zt)))); coupler(M, -.25, .86); skirt(M, boso); wipers(M, S, kind)
    if kind == "gw": hood(M, boso, moving); M.box("equip2", -.30, .06, -.23, .23, .42, .68); M.box("dark", -.312, -.30, -.17, .17, .47, .63); [M.box("equip2", -.10, -.04, s * .15, s * .19, .66, .76) for s in (-1, 1)]          # jumper box under the coupler
    # inside: floor, desk, seat, wall behind the driver
    zf = 1.62; [M.box("floor", *q, zf - .04, zf, faces="top") for q in ([(.42, 1.75, .47, 1.25), (.42, 1.75, -1.25, -.47), (1.75, 2.60, -1.25, 1.25)] if boso else [(.42, 2.60, -1.25, 1.25)])]; M.extrude_xz("desk", [(.42, 2.10), (1.02, 2.10), (1.02, 2.24), (.80, 2.38), (.42, 2.40)], -1.18 if kind == "sl" else .56, 1.18)
    if kind == "gw": M.extrude_xz("desk", [(.42, 2.10), (1.02, 2.10), (1.02, 2.24), (.80, 2.38), (.42, 2.40)], -1.18, -.56); [M.box("lining", .20, 1.75, sd * .50, sd * .53, 1.20, 3.10) for sd in (-1, 1)]
    M.box("seatg", 1.42, 1.86, .52, .98, 2.04, 2.16); M.box("seatg", 1.80, 1.92, .54, .96, 2.14, 2.82); M.box("dark", 1.58, 1.70, .70, .80, zf, 2.04); M.fan("lining", [A(2.60, y, z) for y, z in C.ring()])
def wipers(M, S, kind):
    f = lambda y, z, o: (lambda tv: A(*((S.point(*tv[0])[0] + S.normal(*tv[0])[0] * o) * (1, 1 if y >= 0 else -1, 1))))(S._see((1, 2), [(abs(y), z)]))
    if kind == "sl": W = [((.45, 2.372), (.73, 2.535), (1.10, 2.535), (.63, 2.522)), ((-.43, 2.372), (-.15, 2.535), (.23, 2.532), (-.25, 2.524)), ((-.935, 2.372), (-.63, 2.565), (-.20, 2.560), (-.75, 2.562))]
    else: W = [((.86, 2.40), (.56, 2.84), (.80, 2.56), (.57, 2.95)), ((-.86, 2.40), (-.56, 2.84), (-.80, 2.56), (-.57, 2.95))]
    if kind == "gw" and F.EVEN: W = [((a, 2.355), m, b, c) for (a, _), m, b, c in W]
    for a, m, b0, b1 in W: M.bar("dark", f(*a, .02), f(*m, .035), .030, .018); M.bar("dark", f(*b0, .014), f(*b1, .014), .018, .016); p = f(*a, .012); M.box("dark", p[0] - .012, p[0] + .02, p[1] - .025, p[1] + .025, p[2] - .025, p[2] + .025)
def _ring(M, m, out, inn, x0, x1, front_=True):
    f = lambda P, x: [A(x, u, v) for u, v in P]; M.ring_wall(m, f(out, x0), f(out, x1)); M.ring_wall(m, f(inn, x0), f(inn, x1)); M.holes(m, out, [inn], lambda u, v: A(x0, u, v))
def hood(M, boso, moving):
    """Gangway: a door set back in a deep frame. moving: the hood that joins it to the next set, folded behind its head frame"""
    OUT = lambda d=0.: rrect(-.495 - d, .495 + d, 1.05 - d, 3.20 + d, .11 + d, seg=3); INN = lambda d=0.: rrect(-.365 - d, .365 + d, 1.12 - d, 3.03 + d, .05 + d, seg=3); f = lambda P, x: [A(x, u, v) for u, v in P]; m = "silver" if boso else "nosep"; xb = .16
    M.ring_wall("bellows", f(OUT(), .09), f(OUT(), -.02)); M.holes("bellows", OUT(), [INN(.03)], lambda u, v: A(-.02, u, v)); M.ring_wall("dark", f(INN(.03), -.02), f(INN(.03), xb))
    with (M.part("gangway_head", kind="gangway", ref=A(-.02, 0, 2.1), slide=A(-.335, 0, 0)) if moving else K._nullpart()):
        _ring(M, "nosep", OUT(-.004), INN(), -.085, -.022); M.holes("nosep", OUT(-.004), [INN()], lambda u, v: A(-.022, u, v)); _ring(M, m, INN(.062), INN(), -.108, -.084)
    if moving:
        with M.part("gangway", kind="gangway", ref=A(-.021, 0, 2.1), stretch=11.4):
            Z = [(-.021 - .030 * k / 12, 0. if k % 2 else -.045) for k in range(13)]
            for (xa, da), (xc, dc) in zip(Z, Z[1:]): M.ring_wall("bellows", f(OUT(-.012 + da), xa), f(OUT(-.012 + dc), xc)); M.ring_wall("bellows", f(OUT(-.058 + da * .6), xa), f(OUT(-.058 + dc * .6), xc))
    # the door. On the sets that run coupled it swings inwards, on the hinges at its +y side, into a passage through the cab
    d = "silver" if boso else "nosep"; w = rrect(-.235, .235, 2.06, 2.96, .03, seg=2); g = rrect(-.170, .170, 1.46, 1.905, .012, seg=1); DR = INN(.026 if boso else .03)
    with (M.part("gangway_door", kind="gangway", ref=A(xb + .02, .391, 2.1), doors=True, keys=[(K.DOORS_OPEN * q, 0., 0., 0., 88. * q * q * (3 - 2 * q)) for q in np.linspace(0, 1, 17)] + [(1., 0., 0., 0., 88.)]) if boso else K._nullpart()):
        M.holes(d, DR, [w, g], lambda u, v: A(xb, u, v)); M.ring_wall("rubber", f(w, xb), f(w, xb + .02)); M.fan("cabgl", f(w, xb + .012)); M.fan("display_front_destination", f(g, xb))
        P = [(.27 * np.cos(a), 1.155 + .20 * np.sin(a)) for a in np.linspace(0, np.pi, 11)]; q = "steel" if boso else "equip2"; M.fan(q, [A(xb - .035, u, v) for u, v in P]); M.ring_wall(q, f(P, xb - .035), f(P, xb)); M.box("steel", xb - .05, xb, -.30, -.18, 1.955, 1.985)
        if boso: M.ring_wall(d, f(DR, xb), f(DR, xb + .035)); M.holes("lining", DR, [w], lambda u, v: A(xb + .035, u, v)); M.ring_wall("rubber", f(w, xb + .02), f(w, xb + .035))
    if boso:
        T = rrect(-.465, .465, 1.06, 3.13, .05, seg=2); M.holes("dark", T, [INN(.03)], lambda u, v: A(xb, u, v)); M.ring_wall("lining", f(T, xb), f(T, 1.74)); v = rrect(-.22, .22, 2.0, 2.75, .03, seg=2); M.holes("lining", T, [v], lambda u, z: A(1.74, u, z)); M.fan("cabgl", f(v, 1.74))
# ---------------- liveries of the sides
xo = lambda p: (p - 263) / PX; xr = lambda p: (1222 - p) / PX; xm = lambda p: .25 + (p - 283) / PX; W1, B1, K0, K1, B2 = 1.46, 1.76, 1.76, 2.72, 3.22
def curve(P, n=14): x, z = zip(*P); q = np.linspace(x[0], x[-1], n); return [(float(a), float(b)) for a, b in zip(q, Q(x, z)(q))]
def rband(x0, x1, r=.10): return Polygon(rrect(x0, x1 + 1, K0, K1, r, seg=4)).intersection(sbox(0, 0, x1, 9))
def odoriko_cab(xe):
    low = Polygon([(4.73, .9), *curve([(12.14, .905), (12.46, .98), (12.79, 1.07), (13.12, 1.15), (13.44, 1.24), (13.77, 1.33), (14.10, 1.39), (14.42, 1.44), (14.75, 1.46)]), (xe, W1), (xe, B1), (7.86, B1)]); up = Polygon([*curve([(11.65, 2.72), (12.05, 2.815), (12.46, 2.900), (12.79, 2.965), (13.12, 3.03), (13.44, 3.09), (13.77, 3.14), (14.10, 3.165), (14.42, 3.20), (14.75, 3.22)]), (xe, B2), (xe, K1)])
    return [("band", rband(3.79, xe)), ("blue", unary_union([low, up]))]
def odoriko(a, b): return [("band", sbox(a, K0, b, K1)), ("blue", unary_union([sbox(a, W1, b, B1), sbox(a, K1, b, B2)]))]
def square(x0, big, sd):
    """yellow square with the plain white mark, the right way round on either side"""
    S = .94 if big else .70; z0 = 1.79 if big else 2.05; q = lambda a, b, c, d: sbox(x0 + (a if sd < 0 else 1 - c) * S, z0 + b * S, x0 + (c if sd < 0 else 1 - a) * S, z0 + d * S); m = unary_union([q(.32, .37, .48, .83), q(.48, .37, .68, .64)]); return [("white", m), ("yellow", sbox(x0, z0, x0 + S, z0 + S))]
def boso(a, b, logos, sd=-1): return [p for x, big in logos for p in square(x, big, sd)] + [("band", sbox(a, K0, b, K1)), ("blue", sbox(a, .5, b, K0))]
ODO_DOOR = [("white", sbox(-9, 0, 40, W1)), ("blue", sbox(-9, W1, 40, 9))]; WHITE_DOOR = []; YEL_DOOR = [("yellow", sbox(-9, 0, 40, 9))]
def wpx(starts, w, f): return [tuple(sorted((f(p), f(p + w)))) for p in starts]
def bx(L, f): return [(*sorted((f(a), f(b))), z, k) for a, b, z, k in L]
_c1 = [(497, 519, .30, "b"), (530, 597, .28, "b"), (597, 654, .28, "b"), (654, 709, .28, "b"), (709, 854, .28, "c"), (877, 909, .36, "b"), (916, 958, .30, "b"), (968, 985, .32, "b")]
_c9 = [(500, 517, .30, "b"), (525, 557, .28, "b"), (576, 608, .40, "b"), (631, 777, .28, "c"), (777, 850, .28, "b"), (850, 905, .28, "b"), (921, 987, .28, "b")]
_a = [(500, 517, .30, "b"), (524, 572, .28, "b"), (572, 652, .28, "b"), (665, 810, .28, "c"), (823, 956, .28, "b"), (968, 985, .32, "b")]; _b = [(500, 535, .32, "b"), (538, 579, .28, "b"), (595, 633, .28, "b"), (636, 662, .3, "t"), (665, 810, .28, "c"), (817, 895, .28, "b"), (895, 994, .28, "b")]
_s = [(500, 517, .30, "b"), (524, 554, .28, "b"), (590, 612, .32, "b"), (618, 677, .28, "b"), (709, 854, .28, "c"), (886, 948, .28, "b"), (951, 983, .28, "b")]; _t = [(500, 517, .30, "b"), (529, 559, .28, "b"), (583, 605, .32, "b"), (609, 677, .28, "b"), (709, 854, .28, "c"), (873, 922, .28, "b"), (924, 962, .3, "t"), (968, 985, .32, "b")]
END_BOX = (292, 341, .34, "b"); FAR_BOX = (1144, 1182, .34, "b")
CARS = {
    # ---- E257-2000
    "car01_kuha_e256_2000": dict(cab="sl", lights="head", x=xo, paint=lambda sd: odoriko_cab(CAB_BODY), doors=[(*DOOR, 1, WHITE_DOOR)], wins=wpx([572 + 87 * k for k in range(7)], 71, xo), disp=(491, 520), under=_c1, seats=[(6.80, 19.3)], roof=dict(aerial=[2.90], vent=[4.36]), hatch=[468], blank=[(485, 556)]),
    "car02_moha_e256_2100": dict(kind="a"), "car03_moha_e257_2100": dict(kind="b"), "car06_moha_e257_3000": dict(kind="b"), "car07_moha_e256_2000": dict(kind="a"), "car08_moha_e257_2000": dict(kind="b"),
    "car04_saro_e257_2000": dict(doors=[(xm(867) - .47, xm(867) + .47, -1, ODO_DOOR)], wins=wpx([384 + 53.4 * k for k in range(7)], 38, xm) + wpx([775], 21, xm) + wpx([920 + 87 * k for k in range(3)], 71, xm), disp=(929, 959), under=_s + [END_BOX], seats=[(xm(384) - .15, 9.75, "green"), (xm(920) - .1, 19.75)], roof=dict(aerial=[xm(427)]), closets=[(xm(786), xm(842), 1), (xm(765), xm(842), -1)]),
    "car05_saha_e257_2000": dict(doors=[(xm(428) - .47, xm(428) + .47, 1, ODO_DOOR)], wins=wpx([498], 37, xm) + wpx([572 + 87 * k for k in range(7)], 71, xm), disp=(578, 608), under=_t + [END_BOX], seats=[(xm(572) - .1, 19.75)], roof=dict(), closets=[(.55, xm(400), 1), (.55, xm(400), -1)]),
    "car09_kuha_e257_2100": dict(cab="gw", lights="tail", x=xr, flip=True, paint=lambda sd: odoriko_cab(CAB_BODY), doors=[(*DOOR, 1, WHITE_DOOR), (xr(394) - .47, xr(394) + .47, 1, ODO_DOOR)], wins=wpx([493 + 87 * k for k in range(6)], 71, xr) + wpx([439], 38, xr), disp=(964, 994), under=_c9 + [(292, 341, .34, "b")], seats=[(4.75, 16.2)], roof=dict(aerial=[2.90], vent=[4.36]), closets=[(xr(362), 20.1, 1), (xr(362), 20.1, -1)]),
    # ---- E257-500
    "car01_kuha_e256_500": dict(boso=1, cab="gw", lights="head", x=xo, paint=lambda sd: boso(xo(483), xo(1080), [(xo(445), False), (xo(1124), True)], sd), doors=[(*DOOR, 1, YEL_DOOR)], wins=wpx([485 + 87 * k for k in range(7)], 71, xo), disp=(491, 520), under=_c1, seats=[(4.80, 17.75)], roof=dict(aerial=[2.90], vent=[4.36]), closets=[(18.1, 20.1, 1), (18.1, 20.1, -1)]),
    "car02_moha_e257_1500": dict(boso=1, paint=lambda sd: boso(xm(495), xm(1167), [(xm(324), True)], sd), doors=[(xm(436.5) - .47, xm(436.5) + .47, -1, YEL_DOOR)], wins=wpx([497], 38, xm) + wpx([572 + 87 * k for k in range(7)], 71, xm), disp=(577, 607), under=[(500, 517, .30, "b"), (524, 560, .28, "b"), (563, 630, .28, "b"), (633, 704, .30, "g"), (709, 854, .28, "c"), (858, 936, .28, "b"), (951, 978, .28, "b"), END_BOX, FAR_BOX], seats=[(xm(572) - .1, 19.7)], roof=dict(aerial=[xm(427.5)], vent=[1.55], panto=xm(1043.5)), closets=[(.55, xm(408), 1), (.55, xm(408), -1), (xm(540), xm(568), 1), (xm(540), xm(568), -1)]),
    "car03_moha_e256_500": dict(boso=1, paint=lambda sd: boso(xm(396), xm(1167), [(xm(349), True)], sd), doors=[(xm(314) - .47, xm(314) + .47, 1, YEL_DOOR)], wins=wpx([398] + [485 + 87 * k for k in range(8)], 71, xm), disp=(403, 433), under=[(500, 535, .32, "b"), (538, 585, .28, "b"), (588, 660, .30, "g"), (665, 810, .28, "c"), (817, 895, .28, "b"), (895, 994, .28, "b")], seats=[(xm(398) - .1, 19.7)], roof=dict(), closets=[(1.52, 2.64, 1), (1.52, 2.64, -1)]),
    "car04_moha_e257_500": dict(boso=1, paint=lambda sd: boso(xm(483), xm(1167), [(xm(308), True)], sd), doors=[(xm(394.5) - .47, xm(394.5) + .47, -1, YEL_DOOR)], wins=wpx([485 + 87 * k for k in range(8)], 71, xm), disp=(490, 520), under=[(500, 517, .30, "b"), (524, 572, .28, "b"), (572, 652, .28, "b"), (665, 810, .28, "c"), (823, 892, .28, "b"), (895, 967, .30, "g"), (968, 985, .32, "b"), END_BOX, FAR_BOX], seats=[(xm(485) - .1, 19.7)], roof=dict(aerial=[xm(427.5)], vent=[1.55], panto=xm(1043.5)), closets=[(.55, xm(368), 1), (.55, xm(368), -1)]),
    "car05_kuha_e257_500": dict(boso=1, cab="gw", lights="tail", moving=True, x=xr, flip=True, paint=lambda sd: boso(xr(1001), xr(437), [(xr(1040), False), (xr(351), True)], sd), doors=[(*DOOR, 1, YEL_DOOR), (xr(394) - .47, xr(394) + .47, 1, YEL_DOOR)], wins=wpx([493 + 87 * k for k in range(6)], 71, xr) + wpx([439], 38, xr), disp=(964, 994), under=_c9 + [(292, 341, .34, "b")], seats=[(4.75, 16.2)], roof=dict(aerial=[2.90], vent=[4.36]), closets=[(xr(362), 20.1, 1), (xr(362), 20.1, -1)]),
}
KIND = {"a": dict(doors=[(xm(394.5) - .47, xm(394.5) + .47, -1, ODO_DOOR)], wins=wpx([485 + 87 * k for k in range(8)], 71, xm), disp=(490, 520), under=_a + [END_BOX], seats=[(xm(485) - .1, 19.7)], roof=dict(aerial=[xm(427)]), closets=[(.55, xm(368), 1), (.55, xm(368), -1)]),
        "b": dict(doors=[(xm(314) - .47, xm(314) + .47, 1, ODO_DOOR)], wins=wpx([398] + [485 + 87 * k for k in range(8)], 71, xm), disp=(403, 433), under=_b + [FAR_BOX], seats=[(xm(398) - .1, 19.7)], roof=dict(panto=xm(1045)))}
def plan(name):
    c = dict(CARS[name]); c = {**KIND[c["kind"]], **c} if "kind" in c else c; c.setdefault("cab", None); c.setdefault("x", xm); c.setdefault("boso", 0); c["disps"] = [(*sorted((c["x"](c["disp"][0]), c["x"](c["disp"][1]))), 2.885, 3.055)]; c["body"] = (XJ if c["cab"] else .25, CAB_BODY if c["cab"] else 20.25); c.setdefault("paint", lambda sd: odoriko(.25, 20.25)); return c
def build(name):
    p = plan(name); M = Mesh(); x0, x1 = p["body"]; cab = p["cab"]; wins = sorted(p["wins"]); dom = unary_union([sbox(XJ, C.zb, x1, 2.95), sbox(XE, 2.9, x1, C.eaves)]) if cab else sbox(x0, C.zb, x1, C.eaves)
    for s in (-1, 1): C.wall(M, s, x0, x1, wins, p["doors"], p["paint"](s), dom, CREW if cab else None, p["disps"])
    for a, b, *_ in p["doors"]: C.step(M, a, b)
    for s in (-1, 1):                                                        # the two small lamps behind the side display
        for z, m in ((3.055, "tailoff"), (2.955, "headoff")): e = p["disps"][0][1] + .32; O = shapely.Point(e, z).buffer(.030, quad_segs=3); C.lay(M, m, s, O, .010); M.ring_wall("steel", [A(x, s * C.width(q), q) for x, q in list(O.exterior.coords)[:-1]], [A(x, s * (C.width(q) + .010), q) for x, q in list(O.exterior.coords)[:-1]])
    if cab:
        front(M, cab, p["lights"], p["boso"], p.get("moving", False)); C.step(M, *CREW); C.roof(M, XE, x1); [C.rail(M, s, x, 1.16, 2.40) for s in (-1, 1) for x in (CREW[0] - .075, CREW[1] + .075)]
        # drip rail over the doors
        for s in (-1, 1): y = C.width(2.965); M.box("white", 1.70, 3.86, s * (y - .01), s * (y + .018), 2.955, 2.978)
    else: C.roof(M, x0, x1); C.end_wall(M, x0, -1)
    C.end_wall(M, x1, 1); C.floorpan(M, x0, x1); r0 = 2.62 if cab else x0 + .02; C.room(M, r0, x1 - .02, wins, [d[:2] for d in p["doors"]], (0, 1) if cab else (1, 1))
    for a, b, *g in p["seats"]: C.seats(M, a, b, 1.16 if g else None, bool(g))
    for q in p.get("closets", ()): C.closet(M, *q)
    for a, b in p.get("blank", ()): [M.quad("lining", *(A(x, s * (C.lin - .01), z) for x, z in ((p["x"](a), 1.5), (p["x"](b), 1.5), (p["x"](b), 2.9), (p["x"](a), 2.9)))) for s in (-1, 1)]
    r = p["roof"]; [C.aerial(M, x, zr=float(FRONT["gw"].H(x)) if cab and x < 3 else None) for x in r.get("aerial", ())]; [C.vent(M, x) for x in r.get("vent", ())]
    if "panto" in r: C.panto(M, r["panto"]); C.cable(M, r["panto"] + .75, x1 - .15)
    C.under(M, bx(p["under"], p["x"]), "moha" in name, (3.38, 17.53) if cab else None); return M
SHAPES = {}
def write(files, out, only=()):
    os.makedirs(out, exist_ok=True); form = []; tot = 0
    for name, desc in files:
        p = plan(name)
        if p["cab"] and (p["cab"], p["boso"]) not in SHAPES: SHAPES[p["cab"], p["boso"]] = F.shapes(FRONT[p["cab"]], p["cab"], p["boso"])
        form.append(dict(file=name, flip=bool(p.get("flip")), gap=0.0, length=CAB_LEN if p["cab"] else MID_LEN, doors=[f"door_{q}{k + 1}" for k in range(len(p["doors"])) for q in "LR"], desc=desc))
        if only and name not in only: continue
        n = write_glb(build(name), os.path.join(out, name + ".glb"), name); tot += n; print(f"{name:24s} {n:6d} triangles", flush=True)
    json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1); print("total", tot)
