"""What is drawn on the fronts and sides of the two E257 sets."""
import numpy as np
import e257_cars as D, e257_front as F
from pictures import *
E = lambda g: [list(p.exterior.coords)[:-1] for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == "Polygon"]
def nose(B, c, p, S, P, up):
    boso, kind = p["boso"], p["cab"]; liv = B.livery; area = shapely.box(0, 0, 9, 9); fc = lambda pts: E(S.face(pts))[0]
    if boso: L = [("yellow", P["hood"]), ("nosep", P["frame"]), ("silver", P["panel"]), ("nosep", P["cen"]), ("nosep", P["lens"])]
    else: L = [("blue", P["bumper"]), ("nosep", P["low"]), ("nosep", P["up"]), ("blue", P["stripe"]), ("nosep", P["frame"]), ("nosep", P["lens"])]
    L += [("nosep", P["cap"])]; B.paint(c, L[::-1])
    GL, G2 = (66, 69, 75), (92, 95, 101); line = lambda pts, col, w: c.d.line(c.P(pts), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve"); fl = lambda pts, col, w: line([tuple(q) for q in S._see((1, 2), F_fine(pts))], col, w)
    for q in E(P["win"].buffer(.026, quad_segs=2)): c.poly(q, SEAM); 
    for q in E(P["win"].buffer(.018, quad_segs=2)): c.poly(q, RUB)
    for q in E(P["screen"].buffer(.012)): outline(c, q, GL, .010)
    for q in E(P["lens"].buffer(.040, quad_segs=3)): outline(c, q, SEAM if not boso else (150, 153, 158), .006)
    for q in E(P["cap"].buffer(.018)): outline(c, q, (112, 115, 121), .012)
    if boso:
        for q in E(P["panel"]): outline(c, q, (120, 123, 128), .010)
        y = .515; fl([(y, 1.16), (y, 2.36)], (140, 143, 148), .009); fl([(y + .02, 1.62), (1.10, 1.62)], (176, 179, 183), .006); fl([(.56, 2.30), (1.27, 2.30)], (176, 179, 183), .006); c.hline(1.047, LSEAM, .008, 0, S.t_x(.45))
        for q in P["tail"]: [outline(c, r, (110, 113, 118), .010) for r in E(q.buffer(.012))]
    elif kind == "sl":
        fl([(0, 3.262), (.45, 3.252), (.9, 3.225), (1.262, 3.186)], GL, .010); fl([(0, 1.937), (1.17, 1.937)], G2, .008); fl([(.80, 1.53), (.76, 1.475), (.69, 1.435), (0, 1.432)], G2, .008); fl([(0, 1.150), (.765, 1.150)], GL, .006)
        for q in E(P["disp"].buffer(.022)): outline(c, q, G2, .012)
        fl([(0, 1.078), (.085, 1.078)], (150, 153, 157), .022); [c.disc(*S._see((1, 2), [(y, 2.352)])[0], .016, LSEAM) for y in (.37, .56)]; c.hline(1.047, (150, 153, 157), .010, 0, S.t_x(.42))
    else:
        fl([(.505, 1.12), (.505, 3.21)], GL, .010); fl([(.505, 3.225), (.9, 3.205), (1.31, 3.155)], GL, .010); fl([(.505, 1.93), (1.12, 1.93)], G2, .010); fl([(.505, 1.945), (1.12, 1.945)], GL, .006); fl([(.505, 2.10), (1.25, 2.10)], (44, 46, 51), .006); c.hline(1.047, (150, 153, 157), .010, 0, S.t_x(.42))
    if not up: c.vline(S.t_x(1.68), SOFT, .006, 1.05, 3.0)
def F_fine(P, d=.05):
    out = []
    for a, b in zip(P, P[1:]): n = max(1, int(np.ceil(np.hypot(a[0] - b[0], a[1] - b[1]) / d))); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out + [P[-1]]
def shapes_of(p):
    k = p["cab"], p["boso"]
    if k not in D.SHAPES: D.SHAPES[k] = F.shapes(D.FRONT[p["cab"]], *k)
    return D.SHAPES[k]
def front_of(p): return D.FRONT[p["cab"] if p and p["cab"] else "gw"]
def signs(name):
    p = D.plan(name); x = p["x"]; boso = p["boso"]; L = []; G = {"a": [340], "b": [343]}.get(D.CARS[name].get("kind"), {"car01_kuha_e256_2000": [440], "car04_saro_e257_2000": [813], "car05_saha_e257_2000": [457], "car09_kuha_e257_2100": [1019, 340], "car01_kuha_e256_500": [440], "car02_moha_e257_1500": [382], "car03_moha_e256_500": [343], "car04_moha_e257_500": [340], "car05_kuha_e257_500": [1019, 340]}.get(name, []))
    for q in G: a, b = sorted((x(q), x(q + 26))); L.append(("flap", a, 1.13, 0, b - a, .165))
    for a, b, sl, _ in p["doors"]:
        q = b + .155; L.append(("smoke", q, 2.90 if p["cab"] and not boso and a < 4 else 2.64 if boso else 2.61, 0))
        if name in ("car05_saha_e257_2000", "car02_moha_e257_1500"): L.append(("wheelchair", q, (2.64 if boso else 2.61) - .178, 0))
    if "saro" in name: L.append(("green", D.xm(904), 2.27, 0, .125))
    return L
def type_at(name):
    p = D.plan(name)
    if p["boso"]: return {"car01_kuha_e256_500": (19.22, 1.36), "car02_moha_e257_1500": (1.62, 1.36), "car03_moha_e256_500": (2.18, 1.36), "car04_moha_e257_500": (1.27, 1.36), "car05_kuha_e257_500": (19.45, 1.36)}[name]
    return (15.2 if p["cab"] else 10.3, 1.20)
def _skirt(boso):
    def draw(c):
        q = D.SK_BOSO if boso else D.SK_ODO
        if not boso:
            c.rect(-1, 0, 9, 9, (50, 52, 57)); [c.poly(r, WHITE) for w in q["white"] for r in E(w.buffer(0))]; [c.vline(D.sk_y(y), (30, 31, 35), .009) for y in (.55,)]; c.vline(D.sk_x(1.0), SOFT, .006, .34, .7)
        else: c.ld.rectangle([0, 0, *c.im.size], fill=255); [c.vline(t, LSEAM, .009) for t in (D.sk_y(.517), D.sk_x(.95))]; c.hline(D.FOLD, LSOFT, .010)
        for t in np.arange(D.sk_y(.62), D.sk_x(1.3), .33): c.disc(t, .245, .012, LSEAM if boso else (92, 95, 101))
    return SkirtPiece(D.SK, D.sk_point, draw)
def book(livery, colours, numbers, boso):
    B = Book(D, livery, colours, numbers, nose, signs, front_of, shapes_of, type_at, skirt=_skirt(boso)); B.spec.fac["skirtd"] = SAME; B.spec.base["skirtd"] = (46, 48, 53); return B
