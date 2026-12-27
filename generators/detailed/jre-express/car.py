"""Bodies, doors, interiors and running gear for the JR East limited express sets. A set gives its own cross section and measurements to Coach.
Units are metres, built Z-up, x along the car, rail top at z = 0."""
import numpy as np, shapely
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import lowpoly_kit as K
from lowpoly_kit import MAT, Mesh, A, rrect
MAT.update({
    "white": dict(c=(243, 244, 241), metal=0.0, rough=0.40), "endg": dict(c=(200, 202, 204), metal=0.05, rough=0.5), "roof": dict(c=(142, 145, 149), metal=0.12, rough=0.7), "roofw": dict(c=(243, 244, 241), metal=0.0, rough=0.45),
    "band": dict(c=(24, 24, 26), metal=0.1, rough=0.30), "glass": dict(c=(46, 60, 60), metal=0.2, rough=0.05, alpha=0.45), "cabgl": dict(c=(18, 32, 50), metal=0.3, rough=0.05, alpha=0.80),
    "display_front_destination": dict(c=(18, 19, 22), metal=0.1, rough=0.25), "display_side_destination": dict(c=(18, 19, 22), metal=0.1, rough=0.25),
    "steel": dict(c=(196, 199, 203), metal=0.45, rough=0.35), "coupler": dict(c=(92, 84, 80), metal=0.4, rough=0.5), "bellows": dict(c=(52, 53, 57), metal=0.0, rough=0.9), "reveal": dict(c=(150, 153, 157), metal=0.1, rough=0.5),
    "seatbase": dict(c=(120, 122, 126), metal=0.3, rough=0.5), "lining": dict(c=(232, 230, 224), metal=0.0, rough=0.65), "ceiling": dict(c=(246, 245, 240), metal=0.0, rough=0.7), "floor": dict(c=(128, 122, 114), metal=0.0, rough=0.85),
    "antenna": dict(c=(214, 217, 220), metal=0.3, rough=0.4), "skirtd": dict(c=(46, 48, 53), metal=0.1, rough=0.6), "black": dict(c=(24, 25, 28), metal=0.1, rough=0.7), "headoff": dict(c=(206, 211, 216), metal=0.4, rough=0.15)})
def polys(g): return [p for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == "Polygon" and p.area > 1e-7]
def tris(g):
    for p in polys(g):
        for t in shapely.constrained_delaunay_triangles(p).geoms: c = list(t.exterior.coords)[:3]; yield c if t.exterior.is_ccw else c[::-1]
class Coach:
    """sec: half section [(y, z)] from the foot to the middle of the roof (the last section of the cab shell). flat: heights between which the side is
    one straight piece. eaves: where the wall ends and the roof starts. grey: half width of the grey roof."""
    def __init__(s, sec, flat, eaves=3.35, grey=1.147, floor=1.13, lin=1.36, wz=(1.81, 2.68), wr=.06, dz=(1.10, 2.95), dwin=(.23, 1.62, 2.80, .09), di=.05, crew_win=(2.10, 2.76), body=(.25, 20.25), pitch=.96, wb=1.075, bogies=(3.18, 17.32), top=3.0, gw=.42, gtop=2.95, door_r=.05):
        s.sec = [p for p in sec if not flat[0] + .01 < p[1] < flat[1] - .01]; s.z, s.y = np.array([p[1] for p in s.sec]), np.array([p[0] for p in s.sec]); s.zb = s.sec[0][1]; s.eaves = min((z for _, z in s.sec if z > eaves - .04), key=lambda z: abs(z - eaves)); s.grey = grey
        s.floor, s.lin, s.wz, s.wr, s.dz, s.dwin, s.di, s.crew_win, s.body, s.pitch, s.wb, s.bogies, s.top, s.gw, s.gtop, s.door_r = floor, lin, wz, wr, dz, dwin, di, crew_win, body, pitch, wb, bogies, top, gw, gtop, door_r; s.crown = s.sec[-1][1]
    run = None              # how far a leaf slides; without it, its own width and 3 cm
    sill = 0.               # how far the frame of the gangway door stands in from the floor and the ceiling
    leaf_back = False                                       # leaves with a lining on their inside
    crew_mats, crew_in = (), .115                         # colours of the crew door, and how far its window stays from the edges
    def width(s, z): return float(np.interp(z, s.z, s.y))
    def ztop(s, y): k = s.z >= s.eaves - 1e-6; return float(np.interp(-abs(y), -s.y[k], s.z[k]))
    def rows(s, z0, z1, extra=()): q = sorted({round(float(z), 4) for z in (*s.z, *extra) if z0 + .004 < z < z1 - .004}); return [z0, *q, z1]
    def lay(s, M, m, sd, g, off=0., z0=None, z1=None):
        """a flat shape (x, z) laid on the curved side"""
        if g.is_empty: return
        b = g.bounds; R = s.rows(max(b[1], z0 or s.zb), min(b[3], z1 or s.eaves))
        for a, c in zip(R, R[1:]):
            ya, yc = s.width(a), s.width(c)
            for t in tris(g.intersection(sbox(-9, a, 40, c))): t = t if sd < 0 else t[::-1]; M.tri(m, *(A(u, sd * (ya + (yc - ya) * (v - a) / (c - a) + off), v) for u, v in t))
    def skin(s, M, sd, dom, paints, base="white"):
        rest = dom
        for m, g in paints: s.lay(M, m, sd, rest.intersection(g)); rest = rest.difference(g)
        s.lay(M, base, sd, rest)
    def wall(s, M, sd, x0, x1, wins, doors, paints, dom=None, crew=None, disps=()):
        """Side wall: doorways and windows cut out, colours cut along their borders. doors [(x0, x1, slide, [(material, shape round the door)])]"""
        dom = dom or sbox(x0, s.zb, x1, s.eaves); D = [Polygon(rrect(a, b, *s.dz, s.door_r, seg=3)) for a, b, *_ in doors] + ([Polygon(rrect(*crew, *s.dz, s.door_r, seg=3))] if crew else [])
        H = [rrect(w[0], w[1], *(w[2] if len(w) > 2 else s.wz), s.wr, seg=3) for w in wins]; S = [Polygon(rrect(*d, .02, seg=1)) for d in disps]; s.skin(M, sd, dom.difference(unary_union(D + [Polygon(h) for h in H] + S)), paints)
        f = lambda u, v, o=0.: A(u, sd * (s.width(v) + o), v); lin = lambda u, v: A(u, sd * s.lin, v)
        for h in H: M.ring_wall("rubber", [f(*p) for p in h], [f(*p, -.022) for p in h]); M.ring_wall("lining", [f(*p, -.022) for p in h], [lin(*p) for p in h]); s.lay(M, "glass", sd, Polygon(h), -.012)
        for d in disps: s.lay(M, "display_side_destination", sd, Polygon(rrect(*d, .02, seg=1)))
        for a, b, sl, mats in doors: s.door(M, sd, a, b, sl, mats)
        if crew: s.door(M, sd, *crew, 0, s.crew_mats, crew=True)
    def door(s, M, sd, x0, x1, slide, mats, crew=False):
        """Recessed leaf that follows the curve of the side. crew: stays shut"""
        out = rrect(x0, x1, *s.dz, s.door_r, seg=3); di = .022 if crew else s.di; f = lambda u, v, o=0.: A(u, sd * (s.width(v) + o), v); xm = (x0 + x1) / 2; hw = (x1 - x0) / 2
        w = rrect(x0 + s.crew_in, x1 - s.crew_in, *s.crew_win, .05, seg=3) if crew else rrect(xm - s.dwin[0] + s.dwin_dx(slide), xm + s.dwin[0] + s.dwin_dx(slide), *s.dwin[1:3], s.dwin[3], seg=3); W = Polygon(w)
        with (K.leaf(M, sd, x0, x1, slide, group=("door", sd, round(xm, 3)), y=s.width(2.) - di, travel=s.run or 2 * hw + .03) if not crew else K._nullpart()):
            rest = Polygon(out).difference(W); g = rest
            for m, q in mats: s.lay(M, m, sd, g.intersection(q), -di, *s.dz); g = g.difference(q)
            s.lay(M, "white", sd, g, -di, *s.dz); s.lay(M, "glass" if not crew else "cabgl", sd, W, -di - .008); M.ring_wall("rubber", [f(u, v, -di) for u, v in w], [f(u, v, -di - .03) for u, v in w])
            if s.leaf_back and not crew: s._back(M, sd, rest, di + .032)
        P = [p for a, b in zip(out, out[1:] + out[:1]) for p in s._cut(a, b)]; M.ring_wall("reveal", [f(*p) for p in P], [f(u, v, -di - .02) for u, v in P])
    def _back(s, M, sd, g, d):
        R = s.rows(*s.dz)
        for a, c in zip(R, R[1:]):
            for t in tris(g.intersection(sbox(-9, a, 40, c))): M.tri("lining", *(A(u, sd * (s.width(v) - d), v) for u, v in (t if sd > 0 else t[::-1])))
    def dwin_dx(s, slide): return -slide * .10                      # the window sits towards the closing edge
    def _cut(s, a, b):
        if abs(a[1] - b[1]) < .3: return [a]
        q = [z for z in s.z if min(a[1], b[1]) + .004 < z < max(a[1], b[1]) - .004]; q = q if a[1] < b[1] else q[::-1]; return [a] + [(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]), float(z)) for z in q]
    def step(s, M, x0, x1, z=None):
        z = z or s.dz[0]; y = s.width(z - .03)
        for sd in (-1, 1): M.box("steel", x0 + .05, x1 - .05, sd * (y - .02), sd * (y + .03), z - .055, z - .02)
    def rail(s, M, sd, x, z0, z1, m="steel", d=.045, w=.030):
        zs = s.rows(z0, z1); P = [A(x, sd * (s.width(z) + d), z) for z in zs]
        for p, q in zip(P, P[1:]): M.bar(m, p, q, w, .022)
        for z in (z0 + .012, z1 - .012): y = s.width(z); M.box(m, x - w / 2, x + w / 2, sd * (y - .01), sd * (y + d + .008), z - .014, z + .014)
    def roof(s, M, x0, x1, xw=None):
        """white shoulder, grey roof from grey inwards; xw: the shoulder starts there instead"""
        P = [p for p in s.sec if p[1] >= s.eaves - 1e-6]; Y = [p[0] for p in P]
        for sd in (-1, 1):
            for (ya, za), (yb, zb) in zip(P, P[1:]): q = [A(x0, sd * ya, za), A(x1, sd * ya, za), A(x1, sd * yb, zb), A(x0, sd * yb, zb)]; M.quad("white" if ya > s.grey + 1e-3 else "roof", *(q if sd < 0 else q[::-1]))
    @property
    def out(s): return [(-y, z) for y, z in s.sec] + [(y, z) for y, z in s.sec[-2::-1]]
    def end_wall(s, M, xe, sg, m="endg", hood=.23):
        gw = rrect(-s.gw, s.gw, s.floor + s.sill, s.gtop - s.sill, .06); M.holes(m, s.out, [gw], lambda u, v: A(xe, u, v)); xd = xe - sg * .06; gl = rrect(-.22, .22, 2., 2.72, .07)
        M.holes("lining", gw, [gl], lambda u, v: A(xd, u, v)); M.fan("glass", [A(xd, u, v) for u, v in gl]); M.ring_wall("lining", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
        r = lambda d: rrect(-.56 - d, .56 + d, 1.02 - d, 3.05 + d, .10 + d, seg=3); n = max(3, round(hood / .06)); P = r(0); Z = [(k * hood / n, .07 if k % 2 == 0 else .035) for k in range(n + 1)]; Z[-1] = (hood, .07)
        for (a, da), (b, db) in zip(Z, Z[1:]): M.ring_wall("bellows", [A(xe + sg * a, u, v) for u, v in r(da)], [A(xe + sg * b, u, v) for u, v in r(db)])
        M.holes("bellows", r(.07), [P], lambda u, v: A(xe + sg * hood, u, v)); M.ring_wall("bellows", [A(xe + sg * hood, u, v) for u, v in P], [A(xe, u, v) for u, v in P])
        for sd in (-1, 1): [M.box(m, *sorted((xe, xe + sg * .04)), sd * 1.17, sd * 1.20, z, z + .55) for z in (1.35, 2.20)]
        if sg > 0 or True: M.box("coupler", *sorted((xe - sg * .30, xe + sg * .25)), -.11, .11, .72, .90); M.box("dark", *sorted((xe - sg * .304, xe - sg * .02)), -.55, .55, .76, s.zb + .02)
    def floorpan(s, M, x0, x1): z = s.zb + .012; y = s.width(z) - .002; M.quad("black", A(x0, -y, z), A(x1, -y, z), A(x1, y, z), A(x0, y, z))
    # ---- interior
    def ring(s): c = [(1.22, s.floor), (s.lin - .005, 1.46), (s.lin, s.top), (1.18, s.top + .14)]; return [(-y, z) for y, z in c] + [(y, z) for y, z in c[::-1]]
    def room(s, M, x0, x1, wins=(), doors=(), ends=(0, 0)):
        """Floor, linings, ceiling. ends: 0 closed, 1 with an opening, None no wall"""
        f, L, t = s.floor, s.lin, s.top; M.quad("floor", A(x0, -1.22, f), A(x1, -1.22, f), A(x1, 1.22, f), A(x0, 1.22, f)); M.quad("ceiling", A(x0, -1.18, t + .14), A(x1, -1.18, t + .14), A(x1, 1.18, t + .14), A(x0, 1.18, t + .14))
        for sd in (-1, 1):
            M.quad("ceiling", A(x0, sd * L, t), A(x1, sd * L, t), A(x1, sd * 1.18, t + .14), A(x0, sd * 1.18, t + .14)); H = [rrect(w[0], w[1], *(w[2] if len(w) > 2 else s.wz), s.wr, seg=3) for w in wins if w[0] > x0 and w[1] < x1]; D = [d for d in doors if x0 < d[0] and d[1] < x1]; xs = [x0] + [v for d in D for v in d[:2]] + [x1]
            for a, b in zip(xs[::2], xs[1::2]): M.holes("lining", [(a, 1.46), (b, 1.46), (b, t), (a, t)], [h for h in H if a < h[0][0] < b], lambda u, v: A(u, sd * L, v)); M.quad("lining", A(a, sd * 1.22, f), A(b, sd * 1.22, f), A(b, sd * L, 1.46), A(a, sd * L, 1.46))
            for a, b in D: M.quad("lining", A(a, sd * L, s.dz[1] + .01), A(b, sd * L, s.dz[1] + .01), A(b, sd * L, t), A(a, sd * L, t)); M.quad("floor", A(a, sd * 1.22, f), A(b, sd * 1.22, f), A(b, sd * 1.30, f), A(a, sd * 1.30, f))
            M.quad("lightstrip", A(x0 + .3, sd * .55, t + .135), A(x1 - .3, sd * .55, t + .135), A(x1 - .3, sd * .80, t + .135), A(x0 + .3, sd * .80, t + .135))
        for x, e in ((x0, ends[0]), (x1, ends[1])):
            if e is not None: M.holes("lining", s.ring(), [rrect(-.42, .42, f + .002, 2.90, .02)] if e else [], lambda u, v, x=x: A(x, u, v))
    def seats(s, M, x0, x1, pitch=None, green=False):
        """rows of two either side of the aisle; green: one seat on one side"""
        p = pitch or s.pitch; m = "seatg" if green else "seat"
        for k in range(int((x1 - x0 - .62) / p + 1e-6) + 1):
            xr = x0 + .05 + k * p
            for sd in (-1, 1):
                yi = .80 if green and sd > 0 else .37; ya, yb = sd * (s.lin - .06), sd * yi; M.box("seatbase", xr, xr + .50, sd * 1.21, yb, s.floor, s.floor + .30, faces="top"); M.box(m, xr, xr + .52, ya, yb, s.floor + .30, s.floor + .44, faces="top"); M.box(m, xr + .46, xr + .60, ya, yb, s.floor + .44, s.floor + 1.12, faces="top"); M.box("seatbase", xr + .47, xr + .605, ya, yb, s.floor + 1.12, s.floor + 1.19, faces="top")
    def closet(s, M, x0, x1, sd):
        """washroom beside the gangway: walls from the side to the aisle, clear of doors and gangway"""
        f = s.floor; c = [(sd * 1.22, f), (sd * (s.lin - .008), 1.46), (sd * (s.lin - .008), s.top), (sd * 1.18, s.top + .135), (sd * .46, s.top + .135), (sd * .46, f)]
        for x in (x0, x1): M.fan("lining", [A(x, y, z) for y, z in c])
        M.quad("lining", A(x0, sd * .46, f), A(x1, sd * .46, f), A(x1, sd * .46, s.top + .135), A(x0, sd * .46, s.top + .135))
    # ---- running gear
    def bogie(s, M, bc, motored):
        WB, R0 = s.wb, .43
        for sd in (-1, 1):
            M.extrude_xz("bogie", [(bc - 1.42, .60), (bc - .66, .60), (bc - .46, .46), (bc + .46, .46), (bc + .66, .60), (bc + 1.42, .60), (bc + 1.42, .72), (bc + .70, .74), (bc + .5, .68), (bc - .5, .68), (bc - .70, .74), (bc - 1.42, .72)], sd * .92, sd * 1.03)
            for wx in (bc - WB, bc + WB):
                ang = np.linspace(0, 2 * np.pi, 20, endpoint=False) + np.pi / 20; rim = lambda r, y: [A(wx + r * np.cos(t), y, R0 + r * np.sin(t)) for t in ang]
                M.ring_wall("wheel", rim(R0, sd * .50), rim(R0, sd * .62)); M.fan("wheel", rim(R0, sd * .62)); M.fan("wheel", rim(R0 + .03, sd * .50)); M.box("equip2", wx - .15, wx + .15, sd * .90, sd * 1.06, .30, .57); M.prism("bogie", "y", wx, R0, .105, sd * 1.055, sd * 1.10, n=10)
                for d in (-.24, .24): M.prism("equip2", "z", wx + d, sd * 1.0, .055, .50, .66, n=8)
            M.box("rubber", bc - .27, bc + .27, sd * .74, sd * 1.12, .70, .92, faces="top"); M.bar("equip2", (bc + .62, sd * 1.09, .56), (bc - .25, sd * 1.09, .70), .06, .06); M.prism("equip2", "y", bc - .28, .56, .10, sd * 1.03, sd * 1.09, n=10)
        M.box("bogie", bc - .28, bc + .28, -1.08, 1.08, .60, .72); M.box("bogie", bc - .25, bc + .25, -.92, .92, .46, .60)
        for wx in (bc - WB, bc + WB): M.prism("wheel", "y", wx, R0, .08, -.92, .92, n=8, caps=False)
        if motored: [M.box("dark", bc + q * .20, bc + q * .90, -.45, .45, .30, .66) for q in (-1, 1)]
    def under(s, M, boxes, motored, bogies=None):
        """boxes [(x0, x1, foot, kind)]: b box, c cooling unit, g three louvred crates, t tank along the car, r round tank end"""
        zt = s.zb + .02
        for a, c, zb, k in boxes:
            zb -= .07
            if k in "bcr": M.box("equip" if c - a > .75 else "equip2", a, c, -1.14, 1.14, zb, zt)
            if k == "c": [M.box("equip2", (a + c) / 2 - .36, (a + c) / 2 + .36, sd * 1.14, sd * 1.165, zb + .10, zb + .52) for sd in (-1, 1)]
            if k == "g":
                w = (c - a) / 3; M.box("equip2", a, c, -1.05, 1.05, .70, zt); [M.box("equip2", a + i * w + .025, a + (i + 1) * w - .025, -1.12, 1.12, zb, .70) for i in range(3)]
            if k == "t":
                for sd in (-1, 1): M.prism("equip2", "x", sd * .86, .58, .19, a, c, n=12); M.box("dark", (a + c) / 2 - .06, (a + c) / 2 + .06, sd * .80, sd * .92, .74, zt)
        for bc in bogies or s.bogies: s.bogie(M, bc, motored)
    # ---- roof parts
    def aerial(s, M, x, h=.30, zr=None):
        z = s.crown if zr is None else zr; M.prism("antenna", "z", x, 0., .085, z - .02, z + .03, n=10); M.prism("antenna", "z", x, 0., .045, z + .03, z + h - .02, n=10); M.prism("antenna", "z", x, 0., .030, z + h - .02, z + h, n=10)
    def vent(s, M, x, l=.62, w=.36, m="antenna"):
        """low box with a lid on two feet"""
        z = s.ztop(w) - .01; t = s.crown; P = rrect(-l / 2 + .06, l / 2 - .06, -w + .05, w - .05, .05, seg=2); L = rrect(-l / 2, l / 2, -w, w, .07, seg=2); f = lambda q, v: [A(x + u, y, v) for u, y in q]
        M.ring_wall(m, f(P, z), f(P, t + .15)); M.holes(m, L, [], lambda u, y: A(x + u, y, t + .15)); M.ring_wall(m, f(L, t + .15), f(L, t + .20)); T = rrect(-l / 2 + .04, l / 2 - .04, -w + .04, w - .04, .05, seg=2); M.ring_wall(m, f(L, t + .20), f(T, t + .23)); M.holes(m, T, [], lambda u, y: A(x + u, y, t + .23))
    def panto(s, M, px, turned=False, up=True):
        """single arm pantograph on four insulators; up: raised, otherwise folded"""
        g = -1 if turned else 1; X = lambda d: px + g * d; zb = s.crown + .20; b = lambda m, p, q, w, t: M.bar(m, (X(p[0]), p[1], p[2]), (X(q[0]), q[1], q[2]), w, t)
        for dx in (-.48, .48):
            for sd in (-1, 1): z = s.ztop(.48) - .01; [M.prism("insul", "z", X(dx), sd * .48, r, a, c, n=10) for r, a, c in ((.060, z, zb - .02), (.080, z + .045, z + .07), (.080, z + .105, z + .13))]
        for sd in (-1, 1): M.box("panto", px - .62, px + .62, sd * .44, sd * .52, zb - .02, zb + .05)
        for dx in (-.48, .48): M.box("panto", X(dx) - .04, X(dx) + .04, -.52, .52, zb - .015, zb + .045)
        M.box("panto", *sorted((X(-.45), X(.30))), -.16, .16, zb + .045, zb + .17); knee, head = ((-.86, 0, 4.17), (.42, 0, 4.86)) if up else ((-1.02, 0, zb + .20), (.42, 0, zb + .30))
        b("panto", (.36, 0, zb + .12), knee, .10, .09); b("panto", (.10, 0, zb + .10), (-.98, 0, 4.10 if up else zb + .13), .035, .035)
        for sd in (-1, 1): b("panto", (knee[0], sd * .05, knee[2]), (head[0], sd * .30, head[2]), .035, .035)
        M.box("panto", *sorted((X(head[0] - .03), X(head[0] + .03))), -.42, .42, head[2] - .02, head[2] + .02)
        for dx in (-.14, .14):
            M.box("dark", *sorted((X(head[0] + dx - .03), X(head[0] + dx + .03))), -.62, .62, head[2] + .05, head[2] + .09)
            for sd in (-1, 1): b("panto", (head[0] + dx, sd * .42, head[2]), (head[0] + dx, sd * .42, head[2] + .06), .03, .03); b("panto", (head[0] + dx, sd * .62, head[2] + .07), (head[0] + dx, sd * .86, head[2] - .04), .03, .025)
    def cable(s, M, xa, xb, y=.36):
        z = s.ztop(y) + .045; n = max(2, int(abs(xb - xa) / 1.1)); M.bar("panto", (xa, y, z), (xb, y, z), .035, .035); [M.box("panto", x - .03, x + .03, y - .05, y + .05, z - .06, z + .01) for x in np.linspace(xa, xb, n + 1)[1:-1]]
def coupler(M, x=-.25, z=.86, m="coupler"):
    """tight lock coupler head with its drawbar"""
    M.box(m, x + .06, x + .36, -.17, .17, z - .15, z + .15); M.box("dark", x + .05, x + .062, -.13, .13, z - .115, z + .115); M.box(m, x + .36, x + 1.5, -.09, .09, z - .08, z + .08); M.box(m, x + .10, x + .30, -.12, .12, z + .15, z + .18)
    P = [(x + .06, .115), (x - .06, .085), (x - .06, -.01), (x + .06, -.05)]; M.holes(m, P, [], lambda u, v: A(u, v, z + .075)); M.holes(m, P, [], lambda u, v: A(u, v, z - .075)); M.ring_wall(m, [A(u, v, z - .075) for u, v in P], [A(u, v, z + .075) for u, v in P])
