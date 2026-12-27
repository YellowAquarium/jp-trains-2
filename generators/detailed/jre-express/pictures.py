"""Pictures for the JR East limited express sets: pieces that every set shares, and the step that gives each triangle its place in the picture.
A set makes a Book: which materials the player may recolour, what is drawn on the nose, and the signs on the sides."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texkit")]
import numpy as np, shapely
from types import SimpleNamespace
from PIL import Image, ImageDraw
import setkit as S
from setkit import K, INTER
from texkit import SS, PAD
SAME = (250, 250, 248); WHITE = (243, 244, 241); BAND, BLACK = (24, 24, 26), (28, 29, 33)
SEAM, SOFT, HI = (168, 171, 175), (214, 216, 217), (249, 249, 247); DARK, STEEL, RUB = (38, 39, 42), (196, 199, 203), (30, 30, 32)
LSEAM, LSOFT = (176, 176, 176), (226, 226, 226)                              # the same lines on a colour the player may change
def outline(c, P, col, w): c.d.line(c.P(list(P) + list(P)[:2]), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve")
def bleed(c):
    """colours carried on past the edge of the piece, so nothing shows at its joints"""
    for n in ("im", "liv"):
        a = np.array(getattr(c, n)); e = PAD * SS; a[:e] = a[e]; a[-e:] = a[-e - 1]; a[:, :e] = a[:, e:e + 1]; a[:, -e:] = a[:, -e - 1:-e]; setattr(c, n, Image.fromarray(a))
    c.d = ImageDraw.Draw(c.im); c.ld = ImageDraw.Draw(c.liv); return c
def fill(c, g, col, f=lambda u, v: (u, v), liv=False):
    """a shapely shape in one colour; liv: under a colour the player may change, where the picture stays white"""
    for p in shapely.get_parts(shapely.get_parts(g)):
        if p.geom_type != "Polygon": continue
        P = [f(*q) for q in p.exterior.coords]; c.poly(P, (255, 255, 255) if liv else col); c.ld.polygon(c.P(P), fill=255 if liv else 0)
        for r in p.interiors: raise ValueError("cut shapes with holes first")
class Book:
    """D: the module with the cars (plan, build, FRONT, C ...). livery {material: (name, grey)}. nose(kind, chart_lower, chart_upper): draws the front.
    signs(name): [(kind, x, z, side or 0, *more)] on the sides; ink: colour of the type and number"""
    density = 190
    def __init__(s, D, livery, colours, numbers, nose, signs, front_of, shapes_of, type_at, ink=(44, 46, 50), skirt=None, extra={}, sided=False, own={}, blank_ends=False, more=None, lines={}, apart=()):
        s.apart, s.group = apart, None                                       # groups of materials on the front that get a drawing of their own, so that no colour runs over a border
        s.lines = lines                                                      # {material: (seam, soft)} colours of the lines drawn on it
        s.more = more                                                        # more(book, car, plan, i, normal): place of a triangle of a part that only this set has, as (key, draw, places), or None
        s.sided, s.own, s.white_ends = sided, own, blank_ends                 # sided: the two halves of the front carry different pictures; own {sign: draw(chart, side, x, z, more)}
        s.D, s.livery, s.colours, s.numbers, s.nose, s.signs, s.front_of, s.shapes_of, s.type_at, s.ink, s.skirt = D, livery, colours, numbers, nose, signs, front_of, shapes_of, type_at, ink, skirt; s.C = D.C
        fac = {m: SAME for m in ("white", "nosep", "silver", "band", "endg")}; fac.update({m: SAME for m in colours if m not in livery}); fac.update(roof=(170, 173, 176))
        s.spec = K.Spec(livery=livery, cars={n: dict(name=n) for n in numbers}, body=("white", *colours, "band", "nosep", "silver"), leaves=(), nose=("roof",), displays=("display_front_destination", "display_side_destination"), face=None, fac=fac, base={"white": WHITE, "band": BAND, "nosep": BLACK, "silver": (203, 206, 210), "roof": (142, 145, 149), "endg": (200, 202, 204), **colours}, **extra); s.spec.soft = ("skirtd",)
        s.spec.surface = s.surface; K.assign, K.Layout, K.tidy = s.assign, lambda car: SimpleNamespace(n=K.normals(car.T)[0]), lambda car, log: car.drop(K.normals(car.T)[1] < 1e-9); K.seat_parts = K.hang_parts = K.front_displays = lambda car, log: None
        s.cover = ["white", "nosep", "silver", "band", "skirtd", *colours]
    def run(s, argv): S.run(s.spec, argv)
    # ---- pieces
    def chart(s, u0, u1, z0, z1, d=None, d2=None, bg=WHITE, fac="white"): return K.Chart(u0, u1, z0, z1, d or s.density, d2, fac=fac, bg=bg)
    def paint(s, c, paints, f=lambda u, v: (u, v)):
        for m, g in list(paints)[::-1]:                                      # the first ones lie on top, as on the car
            for p in split(g): fill(c, p, s.spec.base[m], f, m in s.livery)
    def side(s, name, sd):
        """the whole side of a car as seen from outside"""
        D, C = s.D, s.C; p = D.plan(name); f = -sd; x0, x1 = (D.XJ if p["cab"] else p["body"][0]), p["body"][1]; c = s.chart(*sorted((x0 * f, x1 * f)), C.zb, C.eaves); u = lambda x, z=0: x * f; P = lambda x, z: (x * f, z)
        s.paint(c, p["paint"](sd), P); on = lambda x, z: any(m in s.livery and g.contains(shapely.Point(x, z)) for m, g in p["paint"](sd)); band = next((g for m, g in p["paint"](sd) if m == "band"), None)
        def tone(x, z, k, plain):
            m = next((m for m, g in p["paint"](sd) if g.contains(shapely.Point(x, z))), None) if s.lines else None; return s.lines[m][k] if m in s.lines else plain
        def vline(x, z0, z1, w=.006, soft=True):
            for a in np.arange(z0, z1, .06): c.vline(u(x), tone(x, a + .03, int(soft), (LSOFT if soft else LSEAM) if on(x, a + .03) else (SOFT if soft else SEAM)), w, a, min(a + .06, z1))
        def rr(a, b, z0, z1, r, col, lcol, w):
            """rounded outline, darker or lighter where it crosses a coloured area"""
            q = shapely.Polygon(K_rr(a, b, z0, z1, r)); L = list(q.exterior.segmentize(.05).coords)
            for m, n in zip(L, L[1:]): v = ((m[0] + n[0]) / 2, (m[1] + n[1]) / 2); c.line(*P(*m), *P(*n), tone(*v, 0, lcol if on(*v) else col), w)
        c.hline(C.zb + .012, (150, 153, 157), .010); W = p["wins"]
        for w in W: a, b = w[:2]; z0, z1 = w[2] if len(w) > 2 else C.wz; q = sorted((u(a), u(b))); c.rr(q[0] - .020, z0 - .020, q[1] + .020, z1 + .020, C.wr + .018, (72, 75, 80)); c.rr(q[0] - .012, z0 - .012, q[1] + .012, z1 + .012, C.wr + .010, (14, 14, 16))
        for d in p["disps"]: q = sorted((u(d[0]), u(d[1]))); c.rr(q[0] - .024, d[2] - .024, q[1] + .024, d[3] + .024, .035, (120, 124, 129)); c.rr(q[0] - .014, d[2] - .014, q[1] + .014, d[3] + .014, .028, (22, 23, 26)); c.ld.rectangle(c.B(q[0] - .024, d[2] - .024, q[1] + .024, d[3] + .024), fill=0) if on((d[0] + d[1]) / 2, d[2]) else None
        for a, b, *_ in p["doors"]: rr(a - .022, b + .022, C.dz[0] - .022, C.dz[1] + .020, .06, SEAM, LSEAM, .010); vline(a - .035, C.dz[0], C.dz[1], .005); vline(b + .035, C.dz[0], C.dz[1], .005)
        if p["cab"]:
            a, b = D.CREW; rr(a - .018, b + .018, C.dz[0] - .018, C.dz[1] + .016, .06, SEAM, LSEAM, .009); q = sorted((u(a + .115), u(b - .115))); c.rr(q[0] - .030, C.crew_win[0] - .030, q[1] + .030, C.crew_win[1] + .030, .07, (150, 153, 157)); c.rr(q[0] - .020, C.crew_win[0] - .020, q[1] + .020, C.crew_win[1] + .020, .06, RUB)
            v = u(b - .10)
            for z in (1.86, 1.47): c.rr(v - .062, z - .058, v + .062, z + .058, .018, (150, 153, 157)); c.rr(v - .052, z - .050, v + .052, z + .046, .014, (92, 95, 100)); c.rect(v - .050, z + .012, v + .050, z + .046, (196, 199, 203))
            c.disc(u(a + .09), 1.95, .013, (120, 123, 128))
        for k, x, z, side_, *r in s.signs(name):
            if side_ and side_ != sd: continue
            if k in s.own: s.own[k](c, sd, x, z, r)
            elif k == "flap": q = sorted((u(x), u(x + r[0]))); (outline(c, [(q[0] + .02, z), (q[1] - .02, z), (q[1], z + .02), (q[1], z + r[1] - .02), (q[1] - .02, z + r[1]), (q[0] + .02, z + r[1]), (q[0], z + r[1] - .02), (q[0], z + .02)], LSEAM if on(x, z) else SEAM, .008), [c.disc(q[0] + a, z + r[1] / 2, .009, LSEAM if on(x, z) else SEAM) for a in (.04, q[1] - q[0] - .04)])
            elif k == "lamp": c.disc(u(x), z, .034, (150, 153, 157)); c.disc(u(x), z, .024, r[0]); c.ld.ellipse(c.B(u(x) - .034, z - .034, u(x) + .034, z + .034), fill=0) if on(x, z) else None
            elif k == "seam": vline(x, C.zb + .02, C.eaves)
            else: sign(c, k, u(x), z, r[0] if r else .078); c.ld.rectangle(c.B(u(x) - .09, z - .20 if k == "green" else z - .085, u(x) + .09, z + .085), fill=0) if on(x, z) else None
        x, z = s.type_at(name); K.kise(c, u(x), z, s.numbers[name], .078, s.ink); return bleed(c)
    def leaf(s, name, i, sd):
        """a door leaf: rubber on the closing edge, window rubber"""
        a, b, sl, mats = s.D.plan(name)["doors"][i]; C = s.C; m0 = (a + b) / 2; f = -sd; h = (b - a) / 2; c = s.chart(-h, h, *C.dz); P = lambda x, z: ((x - m0) * f, z)
        s.paint(c, mats, P); e = -sl * h * f; q = sorted((e, e - np.sign(e) * .034)); c.rect(q[0], C.dz[0], q[1], C.dz[1], RUB); c.ld.rectangle(c.B(q[0], C.dz[0], q[1], C.dz[1]), fill=0); wx = C.dwin_dx(sl) * f; w, z0, z1, r = C.dwin
        lv = lambda z: any(m in s.livery and g.contains(shapely.Point(m0, z)) for m, g in mats)
        ln = next((s.lines[m] for m, g in mats if m in s.lines and g.contains(shapely.Point(m0, 2.2))), None)
        for d, col in (((.028, ln[0]),) if ln else ((.040, SEAM), (.032, HI))) + ((.018, RUB),):
            c.rr(wx - w - d, z0 - d, wx + w + d, z1 + d, r + d, (LSEAM if col == SEAM else (255, 255, 255)) if lv(2.2) and col != RUB else col)
            if col == RUB: c.ld.rounded_rectangle(c.B(wx - w - d, z0 - d, wx + w + d, z1 + d), radius=(r + d) * c.du * SS, fill=0)
        if ln: return bleed(c)
        g = LSEAM if lv(1.3) else SEAM; c.hline(C.dz[0] + .03, g, .008); hx = e * .80; c.rr(hx - .030, 1.95, hx + .030, 2.10, .02, LSEAM if lv(2.) else SEAM); return bleed(c)
    def roof(s, L):
        G = s.spec.base["roof"]; a, b = tuple(q - 15 for q in G), tuple(q + 14 for q in G); c = K.Chart(0, L, 0, s.C.grey + .02, 60, 110, fac="roof", bg=G)
        for x in np.arange(.7, L, 1.25): c.vline(x, a, .024); c.vline(x + .022, b, .014)
        c.hline(s.C.grey - .035, a, .014); c.hline(s.C.grey - .018, b, .010); c.hline(.44, a, .010); c.hline(.455, b, .008); return bleed(c)
    def end(s):
        C = s.C; G = s.spec.base["white" if s.white_ends else "endg"]; a, b = tuple(q - 26 for q in G), tuple(q + 18 for q in G); W = C.y.max(); c = K.Chart(-W, W, C.zb, C.crown, 120, fac="white", bg=G)
        for u in (-1.22, -.80, .80, 1.22): c.vline(u, a, .010, C.zb + .12, 3.05); c.vline(u + .011, b, .008, C.zb + .12, 3.05)
        for z in (1.42, 2.05, 2.68): [c.rect(k * .66, z, k * 1.38, z + .010, a) for k in (-1, 1)]
        c.rr(-1.16, 1.12, -.84, 1.34, .02, None, line=a, lw=.010); c.rr(.90, 2.15, 1.16, 2.55, .02, None, line=a, lw=.010); return bleed(c)
    def box(s, w, h, m, kind):
        B = s.spec.base["equip" if m == "equip" else "equip2"]; c = K.Chart(0, w, 0, h, 110, fac=m, bg=B); a = tuple(q - 18 for q in B); b = tuple(q + 24 for q in B)
        if kind == "cool":                                                   # cooling unit: a round fan at either end, louvres between
            for u in (w * .13, w * .87): c.rr(u - .24, h * .16, u + .24, h * .88, .02, tuple(q - 8 for q in B), line=a, lw=.010); c.disc(u, h * .52, .20, (26, 27, 29), b, .012); [c.rect(u - np.sqrt(max(.19 ** 2 - (z - h * .52) ** 2, 0)), z, u + np.sqrt(max(.19 ** 2 - (z - h * .52) ** 2, 0)), z + .012, (88, 91, 96)) for z in np.arange(h * .52 - .17, h * .52 + .18, .032)]; c.disc(u, h * .52, .035, (88, 91, 96))
            for u in (w * .27, w * .73): c.vline(u, a, .012); c.vline(u + .012, b, .008)
        elif kind == "grid":
            c.rect(.03, .04, w - .03, h - .04, (28, 29, 32)); [c.rect(.03, z, w - .03, z + .013, (86, 89, 94)) for z in np.arange(.06, h - .05, .032)]
        else:
            n = max(1, round(w / .62)); p = w / n
            for k in range(n):
                x = k * p; c.rr(x + .03, .035, x + p - .03, h - .05, .02, None, line=a, lw=.012); c.rr(x + .038, .043, x + p - .038, h - .058, .018, None, line=b, lw=.006); c.rect(x + p / 2 - .035, h - .09, x + p / 2 + .035, h - .065, (150, 152, 156))
                for q in (.09, p - .09): c.rect(x + q - .02, .02, x + q + .02, .045, b)
                if k % 3 == 1: c.rr(x + p / 2 - .06, h * .42, x + p / 2 + .06, h * .42 + .05, .004, (206, 206, 202))
        c.rect(0, h - .02, w, h, a); return bleed(c)
    # ---- every triangle gets its place
    def assign(s, car, lay, info, log):
        T, M, n = car.T, car.M, lay.n; name = info["name"]; D, C = s.D, s.C; p = D.plan(name); cab = p["cab"]; X, Y, Z = T[..., 0], T[..., 1], T[..., 2]; c_ = T.mean(1); L, R = {}, [None] * len(T); fr = s.front_of(p) if cab else None
        def ch(k, f):
            if k not in L: L[k] = f()
            return k
        x0, x1 = p["body"]; cover = np.isin(M, s.cover); Wd = np.interp(Z, C.z, C.y); door = np.isin(car.N, list(car.door)); names = [q.get("name", "") for q in car.js["nodes"]]; other = np.isin(car.N, [i for i, q in enumerate(names) if q.startswith("gangway") and not q.startswith("gangway_door") or q.startswith("front_door")])
        TV = np.full((len(T), 3, 2), np.nan); ds = np.full((len(T), 3), 9.)
        if cab: k = cover & (X.max(1) < D.XE + 1e-3) & (Z.min(1) > C.zb - 1e-3) & ~door & ~other & ((X.max(1) < D.XJ + 1e-3) | (Z.min(1) > fr.sh - 1e-3)); q = T[k].reshape(-1, 3).copy(); q[:, 1] = np.abs(q[:, 1]); tv, d = fr.tv(q); TV[k] = tv.reshape(-1, 3, 2); ds[k] = d.reshape(-1, 3)
        for m_ in ("display_front_destination", "display_side_destination"):
            k = np.where(M == m_)[0]
            for sd in (-1, 1):
                for g in ([k] if "front" in m_ and sd > 0 else [] if "front" in m_ else [k[c_[k, 1] * sd > 0]]):
                    if not len(g): continue
                    q = Y[g] * -1 if "front" in m_ else X[g] * -sd
                    for i in g: v = Y[i] * -1 if "front" in m_ else X[i] * -sd; R[i] = (None, np.c_[(v - q.min()) / np.ptp(q), (Z[g].max() - Z[i]) / np.ptp(Z[g])], m_)
        wheels = {i: (X[g].min() + X[g].max()) / 2 for g in car.groups((M == "wheel") & (np.abs(n[:, 1]) > .9)) for i in g}      # the middle of every wheel, from the wheel itself
        for i in range(len(T)):
            if R[i] is not None: continue
            m, x = M[i], c_[i, 0]; sd = 1 if c_[i, 1] > 0 else -1; ny = abs(n[i, 1])
            if other[i]: R[i] = (None, None, m); continue
            if m == "wheel" and ny > .9: xc = wheels[i]; R[i] = (ch("wheel", lambda: K.Painter.wheel(_F(s.spec))), np.c_[X[i] - xc, Z[i] - .43] / .46, m); continue
            if s.more and (q := s.more(s, car, p, i, n[i])): R[i] = (ch(q[0], q[1]), q[2], m); continue
            if m in ("equip", "equip2") and ny > .9 and hi(Z[i]) < C.zb + .05 and np.abs(np.abs(Y[i]) - np.array([[1.14], [1.12], [1.165]])).max(1).min() < 1e-3 and np.ptp(X[i]) > .2:
                w, h = round(float(np.ptp(X[i])), 2), round(float(np.ptp(Z[i])), 2); kd = "grid" if abs(abs(Y[i, 0]) - 1.12) < 1e-3 or abs(abs(Y[i, 0]) - 1.165) < 1e-3 else "cool" if w > 3 else "box"; R[i] = (ch(("box", w, h, m, kd), lambda: s.box(w, h, m, kd)), np.c_[(X[i] - X[i].min()) if sd < 0 else (X[i].max() - X[i]), Z[i] - Z[i].min()], m); continue
            if m == "roof" and n[i, 2] > .3 and np.ptp(X[i]) > 5: R[i] = (ch("roof", lambda: s.roof(D.CAB_BODY - D.XE if cab else x1 - x0)), np.c_[X[i] - (D.XE if cab else x0), np.abs(Y[i])], m); continue
            if m == ("white" if s.white_ends else "endg") and abs(n[i, 0]) > .99 and np.ptp(Y[i]) > .05: R[i] = (ch("end", s.end), np.c_[Y[i] * (1 if x > 10 else -1), Z[i]], m); continue
            if not cover[i]: R[i] = (None, None, "glass_inner" if m == "glass" else m); continue
            if np.isfinite(TV[i]).all() and ds[i].max() < .02 and abs(n[i] * (1, sd, 1) @ fr.normal(*TV[i].mean(0)).ravel()) > .7:
                up = TV[i][:, 1].mean() > fr.sh + 1e-4; TV[i][:, 1] = (np.maximum if up else np.minimum)(TV[i][:, 1], fr.sh); gr = next((q for q in s.apart if m in q), None); k = ("nose", bool(up), sd if s.sided else 0) + ((gr,) if s.apart else ()); R[i] = (ch(k, lambda: s.nose_chart(p, fr, up, sd, gr)), TV[i], m); continue
            if s.skirt and cab and m not in s.skirt.plain and hi(Z[i]) < C.zb - .02 and X[i].max() < 1.8 and np.isfinite(q := s.skirt.uv(T[i])).all(): R[i] = (ch("skirt", s.skirt.chart), q, m); continue
            off = Wd[i] - np.abs(Y[i])
            if ny > .4 and hi(Z[i]) < C.eaves + 1e-3 and X[i].min() > (D.XJ if cab else x0) - 1e-3:
                if door[i] and np.abs(off - C.di).max() < .006:
                    j = min(range(len(p["doors"])), key=lambda q: abs(sum(p["doors"][q][:2]) / 2 - x)); a, b, sl, mats = p["doors"][j]; key = ("leaf", sl * sd, tuple(q for q, _ in mats), round(b - a, 3)); R[i] = (ch(key, lambda: s.leaf(name, j, sd)), np.c_[(X[i] - (a + b) / 2) * -sd, Z[i]], m); continue
                if not door[i] and np.abs(off).max() < .030: R[i] = (ch(("side", sd), lambda: s.side(name, sd)), np.c_[X[i] * -sd, Z[i]], m); continue
            R[i] = (None, None, m)
        return SimpleNamespace(C=L, notes={}), R
    def nose_chart(s, p, fr, up, sd=0, group=None):
        """the front unrolled: across it the way round the plan, upwards the height, or the way up the arc above the shoulder"""
        c = s.chart(0, fr.te if up else fr.t_x(s.D.XJ), fr.sh if up else fr.zb, fr.vf if up else fr.sh, 190, 330 if up else 190); P = s.shapes_of(p); s.group = group; s.nose(s, c, p, fr, P, up, *([sd] if s.sided else [])); a = np.array(c.im); return bleed(c)
    def surface(s, car):
        """Corner directions of the shell and the sides, taken from the smooth surface instead of the flat faces"""
        out = np.full(car.T.shape, np.nan); T = car.T; D, C = s.D, s.C; k = np.isin(car.M, [*s.cover, "roof", "cabgl", "glass", "display_front_destination", "display_side_destination", "headoff", "head", "tail", "tailoff"]) & (T[:, :, 2].min(1) > C.zb - 1e-4); n, _ = K.normals(T); cab = car.cab; fr = s.front_of(None)
        if cab:
            f8 = next((s.front_of(D.plan(q)) for q in s.numbers if q == s._name(car)), fr); f = k & (T[:, :, 0].max(1) <= D.XE + 1e-4); q = f8.normals(s._crisp(T[f], T[f], fr.sh).reshape(-1, 3)).reshape(-1, 3, 3); q[np.abs((q * n[f][:, None]).sum(-1)).min(1) < .75] = np.nan; out[f] = q
        f = k & (T[:, :, 0].min(1) >= (D.XJ if cab else 0) - 1e-4) & (np.abs(n[:, 0]) < .02) & ~(cab & (hasattr(D, "CREASE") or hasattr(D, "CRISP")) & (T[:, :, 0].max(1) <= D.XE + 1e-4) & (T[:, :, 2].min(1) >= fr.sh - 1e-3)); P = T[f].copy(); P[..., 0] = D.XE - .02; d = np.interp(P[..., 2], C.z, C.y) - np.abs(P[..., 1]); d = np.where(np.abs(d) < .075, d, 0); P[..., 1] += np.sign(P[..., 1]) * d
        if cab and hasattr(D, "CREASE"): P[..., 2] = np.where((T[f][..., 2].max(1) < fr.sh + 1e-3)[:, None] & (P[..., 2] > D.CREASE), D.CREASE, P[..., 2]); P[..., 1] = np.sign(P[..., 1]) * np.interp(P[..., 2], C.z, C.y)      # the shoulder of the cab is an edge
        P = s._crisp(P, T[f], fr.sh, not cab)
        q = fr.normals(P.reshape(-1, 3)).reshape(-1, 3, 3); q[..., 0] = 0; q /= np.linalg.norm(q, axis=-1, keepdims=True); q[np.abs((q * n[f][:, None]).sum(-1)).min(1) < .75] = np.nan; out[f] = np.where(np.isfinite(q), q, out[f]); return out * np.where((out * n[:, None]).sum(-1) < 0, -1, 1)[..., None]
    def _crisp(s, P, T, sh, all_=False):
        """D.CRISP = (x, x, z, z): between the two places along the car the crease under the roof turns from round to a sharp edge: each side of it then takes its direction from beyond the two heights"""
        if not hasattr(s.D, "CRISP"): return P
        x0, x1, lo, hi_ = s.D.CRISP; w = np.ones(P.shape[:2]) if all_ else np.clip((T[..., 0] - x0) / (x1 - x0), 0, 1); w = w * w * (3 - 2 * w); up = (T[..., 2].min(1) > sh - 1e-3)[:, None]; dn = (T[..., 2].max(1) < sh + 1e-3)[:, None]; z = P[..., 2]
        z1 = np.where(up, np.maximum(z, hi_), np.where(dn & (z > sh - .25), np.minimum(z, lo), z)); z1 = z + (z1 - z) * w; Q = P.copy(); g = np.sign(P[..., 1]); Q[..., 1] = np.where(z1 != z, P[..., 1] + g * (np.interp(z1, s.C.z, s.C.y) - np.interp(z, s.C.z, s.C.y)), P[..., 1]); Q[..., 2] = z1; return Q
    def _name(s, car): return car.js["nodes"][0]["name"]
hi = lambda a: float(a.max())
def split(g):
    """a shape as pieces without holes"""
    out = []
    for p in shapely.get_parts(shapely.get_parts(g)):
        if p.geom_type != "Polygon": continue
        if not p.interiors: out.append(p); continue
        x = p.interiors[0].centroid.x; b = p.bounds; out += split(p.intersection(shapely.box(b[0] - 1, b[1] - 1, x, b[3] + 1))) + split(p.intersection(shapely.box(x, b[1] - 1, b[2] + 1, b[3] + 1)))
    return out
def K_rr(a, b, z0, z1, r): return list(shapely.box(a, z0, b, z1).buffer(-r, join_style=2).buffer(r, quad_segs=4).exterior.coords)[:-1]
class _F:
    def __init__(s, sp): s.sp = sp
    def chart(s, k, f): return f()
def sign(c, kind, x, z, k):
    """square signs beside the doors, all of one size"""
    if kind == "smoke":
        c.rr(x - k, z - k, x + k, z + k, .012, (250, 250, 250), line=(200, 60, 56), lw=.007); c.disc(x, z, .72 * k, None, (206, 34, 40), .17 * k); c.line(x - .46 * k, z - .04 * k, x + .46 * k, z - .04 * k, (60, 62, 66), .16 * k); c.line(x - .48 * k, z + .48 * k, x + .48 * k, z - .48 * k, (206, 34, 40), .16 * k)
    elif kind == "green": K.mark(c, "green_car", x, z, k, {})
    else: K.mark(c, kind, x, z, k, {})
def text(s, cap, slant=0., wide=1., weight="bold"):
    """outlines of a line of text with capitals cap high, baseline at 0, from 0 on: [polygon], and its length"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    f = FontProperties(family="Liberation Sans", weight=weight); k = cap / TextPath((0, 0), "H", size=1., prop=f).get_extents().height; t = TextPath((0, 0), s, size=k, prop=f); g = shapely.Polygon()
    for q in t.to_polygons(closed_only=True):
        if len(q) > 3: g = g.symmetric_difference(shapely.Polygon(q).buffer(0))
    return [shapely.Polygon([(x * wide + slant * z, z) for x, z in p]) for q in split(g) for p in [list(q.exterior.coords)[:-1]]], t.get_extents().x1 * wide
def fine_(P, d=.05):
    out = []
    for a, b in zip(P, P[1:]): n = max(1, int(np.ceil(np.hypot(a[0] - b[0], a[1] - b[1]) / d))); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out + [P[-1]]
class SkirtPiece:
    """picture of the skirt: sheet from shell.Sheet, draw(chart) adds the lines; faces of the materials in plain get no picture"""
    def __init__(s, sheet, point, draw, du=170, plain=()): s.sheet, s.draw, s.du, s.plain = sheet, draw, du, plain; from scipy.spatial import cKDTree; t = np.arange(0, sheet.ts[-1], .01); z = np.arange(sheet.vs[0], sheet.vs[-1] + 1e-9, .01); s.tt, s.zz = np.meshgrid(t, z, indexing="ij"); s.P = point(s.tt, s.zz).reshape(-1, 3); s.tree = cKDTree(s.P)
    def uv(s, T): d, i = s.tree.query(T * (1, 1, 1) if T[:, 1].mean() > 0 else T * (1, -1, 1)); q = np.c_[s.tt.flat[i], T[:, 2]]; q[d > .02] = np.nan; return q
    def chart(s): c = K.Chart(0, s.sheet.ts[-1], s.sheet.vs[0], s.sheet.vs[-1], s.du, fac="white", bg=(255, 255, 255)); s.draw(c); return bleed(c)
