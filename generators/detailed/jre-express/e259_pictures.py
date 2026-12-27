"""What is drawn on the front and sides of the E259: the N'EX lettering, the aircraft, seams and signs."""
import numpy as np
import e259_cars as D, e259_front as F
from pictures import *
E = lambda g: [list(p.exterior.coords)[:-1] for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == "Polygon"]
RED, CAP, INK, NEXW, NEXG = (208, 28, 44), (46, 51, 59), (44, 47, 54), (238, 239, 236), (108, 114, 122)
def text(s, cap, slant=0., wide=1., weight="bold"):
    """outlines of a line of text with capitals cap high, baseline at 0, from 0 on: [polygon], and its length"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    f = FontProperties(family="Liberation Sans", weight=weight); k = cap / TextPath((0, 0), "H", size=1., prop=f).get_extents().height; t = TextPath((0, 0), s, size=k, prop=f); g = shapely.Polygon()
    for q in t.to_polygons(closed_only=True):
        if len(q) > 3: g = g.symmetric_difference(shapely.Polygon(q).buffer(0))
    return [shapely.Polygon([(x * wide + slant * z, z) for x, z in p]) for q in split(g) for p in E(q)], t.get_extents().x1 * wide
def nex(h, L, slant=0.):
    """the N'EX lettering, h high and L long: [strokes], red diamond"""
    k = L / 1.34; v = h / .37; P = lambda *q: shapely.Polygon([(a * k + slant * b * v, b * v) for a, b in q])
    n = [P((0, 0), (.080, 0), (.080, .37), (0, .37)), P((.290, 0), (.372, 0), (.372, .37), (.290, .37)), P((0, .37), (.095, .37), (.372, 0), (.277, 0)), P((.395, .37), (.473, .37), (.395, .288))]
    e = [P((.496, 0), (.577, 0), (.577, .37), (.496, .37)), P((.496, .295), (.865, .295), (.865, .37), (.496, .37)), P((.496, .152), (.865, .152), (.865, .224), (.496, .224)), P((.496, 0), (.865, 0), (.865, .078), (.496, .078))]
    x = [P((.865, .37), (.968, .37), (1.34, 0), (1.237, 0)), P((.865, 0), (.968, 0), (1.34, .37), (1.237, .37))]; return n + e + x, P((1.047, .185), (1.1025, .130), (1.158, .185), (1.1025, .240))
JET = [(0, 0), (.62, .052), (.985, .335), (1.0, .185), (.865, .040), (1.0, .040), (1.0, -.040), (.865, -.040), (1.0, -.185), (.985, -.335), (.62, -.052)]          # seen from above, nose at 0
def nose(B, c, p, S, P, up, sd):
    B.paint(c, [("cap", P["win"]), ("cap", P["cap"]), ("nosep", P["panel"]), ("roof", D.ROOFTOP)])
    line = lambda pts, col, w: c.d.line(c.P(pts), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve"); fr = lambda pts: [tuple(q) for q in S._see((1, 2), fine_(pts))]
    if up:
        for q in E(P["win"]): outline(c, q, (30, 32, 36), .014)
        for q in P["panes"]: [outline(c, r, (22, 23, 26), .022) for r in E(q.buffer(.008))]
        for q in E(P["screen"].buffer(.014)): outline(c, q, (24, 26, 30), .024)
        line(F.curve([(0, 3.660), (.45, 3.647), (.82, 3.620), (1.08, 3.588), (1.24, 3.556), (1.36, 3.516)]), (66, 72, 82), .010); line(F.curve([(0, F.SILL), (.60, F.SILL), (.77, F.SILL)]), (14, 14, 16), .024)
        line(F.curve(F.ARCH[10:]), (150, 153, 157), .006)
        # the name on the cab side, in red, from the rear forward on one side and from the front back on the other
        T, w0 = text("Narita Express", .082, .18, 1., "normal"); T = text("Narita Express", .082, .18, .81 / w0, "normal")[0]; N, dia = nex(.178, .70, .22); U, w1 = text("SERIES E259", .068, .18, 1., "normal"); U = text("SERIES E259", .068, .18, .61 / w1, "normal")[0]; x0, zb, x9 = 2.56, 3.243, 4.96; parts = [(T, 0.), (N, .94), (U, 1.77)]
        for G, a in parts:
            for g in G:
                q = [(x0 + a + u, zb + v) if sd < 0 else (x9 - a - u, zb + v) for u, v in g.exterior.segmentize(.04).coords[:-1]]; c.poly([tuple(r) for r in S._see((0, 2), q)], RED)
        g = [(x0 + .94 + u, zb + v) if sd < 0 else (x9 - .94 - u, zb + v) for u, v in dia.exterior.coords[:-1]]; c.poly([tuple(r) for r in S._see((0, 2), g)], (150, 20, 34))
    else:
        g = F.GATE; pts = [(g["t"], g["z0"]), (g["t"], S.sh)]; line([(g["t"], g["z0"]), (g["t"], S.sh)], (22, 25, 31), .010); line([(0, g["z0"]), (g["t"], g["z0"])], (22, 25, 31), .010); line([(0, 1.13), (0, S.sh)], (14, 16, 20), .012); line([(.007, 1.17), (.007, S.sh)], (62, 68, 78), .005)
        for q in E(P["lens"].buffer(.020, quad_segs=3)): outline(c, q, (150, 153, 157), .008)
        if sd > 0:
            L, dia = nex(.370, 1.340); f = lambda q: [tuple(r) for r in S._see((1, 2), [(.230 + v, 1.311 + u) for u, v in q.exterior.segmentize(.05).coords[:-1]])]; [c.poly(f(q), NEXW) for q in L]; c.poly(f(dia), (214, 34, 44))
            c.poly([tuple(r) for r in S._see((1, 2), [(.52, 2.657), (0, 2.690), (0, 2.632)])], NEXG)
        else:
            z = lambda s, w: (s * 1.135 - .52, 2.660 + w * 1.12); j = shapely.Polygon([z(*q) for q in JET]).intersection(shapely.box(0, 0, 9, 9)); [c.poly([tuple(r) for r in S._see((1, 2), list(shapely.Polygon(q).exterior.segmentize(.05).coords)[:-1])], NEXG) for q in E(j)]
            for s, cap, y, zz, wd in (("JR", .076, .452, 1.352, 1.22), ("EAST JAPAN RAILWAY COMPANY", .018, .125, 1.312, 1.13)):
                for q in text(s, cap, 0, wd)[0]: c.poly([tuple(r) for r in S._see((1, 2), [(y + u, zz + v) for u, v in q.exterior.coords[:-1]])], (150, 155, 162))
def fine_(P, d=.05):
    out = []
    for a, b in zip(P, P[1:]): n = max(1, int(np.ceil(np.hypot(a[0] - b[0], a[1] - b[1]) / d))); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out + [P[-1]]
def signs(name):
    p = D.plan(name); L = []; kd = p["kind"]; f = p["x"]; q = {"kuro": [(440, 466)], "kuha": [(1019, 1044), (428, 453)]}.get(kd, [(341, 366), (1118, 1143)])
    for a, b in q: a, b = sorted((f(a), f(b))); L.append(("flap", a, 1.17, 0, b - a, .20))
    for a, b, sl, _ in p["doors"]:
        x = b + .20 if (sl > 0) else a - .20; L.append(("smoke", x, 2.80, 0))
        if kd == "kuro": L.append(("green", x, 2.80 - .178, 0))
        if kd == "m3" and sl > 0: L.append(("wheelchair", x, 2.80 - .178, 0))
    if kd in ("kuro", "kuha"): L.append(("nexjet", *((17.58, 2.285, 0, 1.80, 1.20, 1.11) if kd == "kuro" else (19.22, 2.270, 0, .92, .62, .59))))
    return L
def nexjet(c, sd, x, z, r):
    """grey aircraft and the lettering on the rear ends of the cab cars; it always flies to the left as one looks at the side"""
    l, w, n = r; u0 = min(x * -sd, (x + l + .05 + n) * -sd); c.poly([(u0 + s * l, z + v * w / .67) for s, v in JET], INK); a = u0 + l + .05; L, dia = nex(n * .30, n)
    for q, col in [(q, INK) for q in L] + [(dia, (206, 34, 40))]: c.poly([(a + u, z - n * .13 + v) for u, v in q.exterior.coords[:-1]], col)
    for q in text("Narita Express", n * .062, .1, 1.)[0]: c.poly([(a + u, z + n * .22 + v) for u, v in q.exterior.coords[:-1]], INK)
NUM = {k: "E25" + {"kuha": "8-16", "kuro": "9-16", "m1": "9-16", "m2": "8-16", "m3": "9-516"}[v["kind"]] for k, v in D.CARS.items()}
for k in NUM: n = 16 if D.CARS[k]["unit"] == 1 else 17; NUM[k] = NUM[k][:5] + str(n + (500 if "500" in k else 0))
def _skirt():
    def draw(c):
        c.rect(-1, 0, 9, 9, D.MAT["skirtd"]["c"])
        for t in np.arange(.10, .62, .16): c.disc(t, .245, .010, (84, 89, 98))
    return SkirtPiece(D.SK, D.sk_point, draw, plain=("white",))          # the wings are cut into the skirt, so their edges stay sharp
def book():
    B = Book(D, {"red": ("livery_stripe", (110, 110, 110))}, {"red": RED, "cap": CAP}, NUM, nose, signs, lambda p: D.FRONT, lambda p: D.SH, lambda n: (10.3, 1.24) if not D.plan(n)["cab"] else (12.4, 1.24), ink=(96, 100, 106), skirt=_skirt(), extra={}, sided=True, own={"nexjet": nexjet}, blank_ends=True)
    B.spec.base["nosep"] = (38, 43, 52); B.spec.base["roof"] = D.MAT["roof"]["c"]; B.spec.base["skirtd"] = (44, 48, 57); B.spec.fac["skirtd"] = SAME; return B
