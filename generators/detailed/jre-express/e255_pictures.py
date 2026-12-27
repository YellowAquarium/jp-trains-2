"""What is drawn on the front, sides and roof of the 255: the Boso View Express lettering, the VIEW marks, seams, grilles and signs."""
import numpy as np
import e255_cars as D, e255_front as F
from pictures import *
E = lambda g: [list(p.exterior.coords)[:-1] for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == "Polygon"]
INK, WAVE, PALE = (128, 132, 140), (96, 112, 226), (236, 238, 240)
# square letters with cut corners, one unit high: strokes as lines of points
GLYPH = {"V": (.72, [[(0, 1), (0, .42), (.36, 0), (.72, .42), (.72, 1)]]), "I": (.0, [[(0, 0), (0, 1)]]), "E": (.66, [[(.66, 1), (.16, 1), (0, .84), (0, .16), (.16, 0), (.66, 0)], [(0, .5), (.60, .5)]]), "W": (.92, [[(0, 1), (0, .30), (.23, 0), (.46, .30), (.69, 0), (.92, .30), (.92, 1)], [(.46, .30), (.46, .85)]]),
    "O": (.78, [[(.14, 0), (.64, 0), (.78, .14), (.78, .86), (.64, 1), (.14, 1), (0, .86), (0, .14), (.14, 0)]]), "S": (.70, [[(.70, 1), (.13, 1), (0, .88), (0, .62), (.12, .5), (.58, .5), (.70, .38), (.70, .12), (.57, 0), (0, 0)]]), "X": (.70, [[(0, 1), (.70, 0)], [(0, 0), (.70, 1)]]), "P": (.70, [[(0, 0), (0, 1), (.57, 1), (.70, .88), (.70, .56), (.57, .42), (0, .42)]]),
    "R": (.70, [[(0, 0), (0, 1), (.57, 1), (.70, .88), (.70, .56), (.57, .42), (0, .42)], [(.36, .42), (.70, 0)]]), "B": (.84, [[(-.34, 1.42), (.10, 1.42), (.10, .14), (.24, 0), (.70, 0), (.84, .14), (.84, .84), (.70, 1), (.10, 1)]]), " ": (.12, [])}
def word(s, h, w, gap=.26):
    """[(shape)] of a word in those letters, h high, from 0 on, lines w wide, and its length"""
    x = 0; out = []
    for ch in s:
        l, L = GLYPH[ch]; out += [shapely.LineString([((x + a) * h, b * h) for a, b in q]).buffer(w / 2, cap_style="flat", join_style="mitre") for q in L]; x += l + gap
    return out, (x - gap) * h
def wave(l, h, n=3, w=.02):
    """zigzag with rounded turns: n low points between raised ends"""
    P = [(l * k / (2 * n), 0 if k % 2 else h) for k in range(2 * n + 1)]; return shapely.LineString(P).buffer(w * .3).buffer(w * .2)
def nose(B, c, p, S, P, up, sd):
    if B.group == ("band",):                                                 # the band round the side windows
        c.rect(-1, 0, 9, 9, D.MAT["band"]["c"]); [outline(c, r, (16, 17, 20), .016) for q in P["panes"] for r in E(q.buffer(.006))]; return
    dark = B.group is not None                                               # the hood and panel, or everything round them
    if dark: c.rect(-1, 0, 9, 9, D.MAT["nosep"]["c"]) if not up else c.rect(-1, 0, 9, 9, D.MAT["cap"]["c"])
    if dark and not up: B.paint(c, [("cap", P["cap"])])
    if not dark: B.paint(c, [(m, q) for m, q in D.layers(P, "off")[::-1] if m in ("line", "blue")])
    line = lambda pts, col, w: c.d.line(c.P(pts), fill=(*col, 255), width=max(1, round(w * c.du * SS)), joint="curve"); fl = lambda pts, col, w: line([tuple(q) for q in S._see((1, 2), fine_(pts))], col, w)
    if up: return
    for q in P["panes"]: [outline(c, r, (16, 17, 20), .016) for r in E(q.buffer(.006))]
    outline(c, E(P["screen"].buffer(.012))[0], (52, 55, 62), .008); line(F.curve([(0, 3.157), (.54, 3.143), (1.01, 3.129)]), (14, 15, 18), .012)
    for z, a, col in ((1.546, .905, (12, 13, 15)), (1.558, .905, (58, 62, 70)), (1.506, .88, (58, 62, 70))): line([(0, z), (a, z)], col, .007)
    line([(.876, 1.56), (.905, 2.0)], (54, 57, 64), .006); [c.disc(t, 1.527, .007, (92, 96, 104)) for t in np.arange(.08, .88, .16)]
    for q in E(P["lens"].buffer(.004)): outline(c, q, (84, 86, 88), .006)
    line([(.484, 1.318), (.484, 1.498)], (70, 72, 74), .007); [line([(t, 1.292), (t + .001, 1.292)], (96, 98, 102), .010) for t in (.30, .62)]
    for q in P["head"] + P["tail"]: [outline(c, r, (74, 74, 72), .010) for r in E(q.buffer(.010))]
    u = S.t_x(1.38); c.rr(u - .060, 1.527, u + .060, 1.603, .006, (225, 227, 229)); [c.rr(u + a - .022, 1.537, u + a + .022, 1.593, .004, (50, 54, 60)) for a in (-.028, .028)]; c.disc(S.t_x(.71), 1.565, .022, (214, 217, 220)); c.disc(S.t_x(.71), 1.565, .013, (60, 64, 70))
    if sd < 0:                                                               # lettering at the lower right, as one looks at the front
        for q, col in front_text(): [c.poly([tuple(r) for r in S._see((1, 2), g.exterior.segmentize(.03).coords[:-1])], col) for g in split(q)]
def front_text():
    """[(shape over (distance from the middle, height), colour)]"""
    out = []
    L, w = word("BOSO VIEW EXPRESS", .0500, .0085); k = .706 / w; out += [(shapely.affinity.translate(shapely.affinity.scale(q, k, 1, origin=(0, 0)), .012, 1.842), PALE) for q in L]
    out += [(shapely.affinity.translate(wave(.196, .036, 3, .022), .205, 1.796), (70, 130, 236))]; T, w = text("255", .066, 0, 1., "normal"); out += [(shapely.affinity.translate(q, .552, 1.758), (212, 215, 219)) for q in text("255", .066, 0, .163 / w, "normal")[0]]; return out
def view(c, sd, x, z, r):
    """the VIEW mark: the word over a blue wave, the car number beside it on the side of the door, the no-smoking sign under the number"""
    n, right, green = r; u = x * -sd; g = 1 if (right > 0) == (sd < 0) else -1; w = .43; U = u - .33 if g > 0 else u - .33; k = .055                # g: number to the right of the word, as one looks at it
    a = U if g > 0 else U + .20; b = U + .575 if g > 0 else U + .015
    L, wl = word("VIEW", .125, .021, .24); [c.poly([(a + .02 + s * w / wl * .92, z - .055 + v) for s, v in q.exterior.coords[:-1]], INK) for q in L]; q = wave(.46, .062, 3, .032); c.poly([(a + s - .01, z - .165 + v) for s, v in q.exterior.coords[:-1]], WAVE)
    T, tw = text("Boso View Express", .017, 0, 1., "normal"); [c.poly([(a + .06 + s, z - .212 + v) for s, v in q.exterior.coords[:-1]], (222, 164, 92)) for q in T]
    T, tw = text(str(n), .125, 0, 1., "normal"); [c.poly([(b + .043 - tw / 2 + s, z - .055 + v) for s, v in q.exterior.coords[:-1]], INK) for q in T]; zs = z - .135
    if green: K.mark(c, "green_car", b + .043, zs, k, {}); zs -= 2 * k + .015
    sign(c, "smoke", b + .043, zs, k)
def ring_(c, sd, x, z, r): c.disc(x * -sd, z, .022, (214, 217, 220)); c.disc(x * -sd, z, .013, (60, 64, 70))
def post(c, sd, x, z, r): c.rect(x * -sd - .015, D.C.wz[0] - .004, x * -sd + .015, D.C.wz[1] + .004, (164, 168, 172))
def joint(c, sd, x, z, r):
    """joint between two sheets of the wall, above and below the windows"""
    c.vline(x * -sd, SOFT if x > 1 else (222, 168, 36), .006, 2.77, 3.17); c.vline(x * -sd, (37, 64, 170), .006, .93, D.Z0 - .01)
def jack(c, sd, x, z, r): u = x * -sd; c.poly([(u - .028, z + .008), (u + .028, z + .008), (u, z + .062)], (206, 212, 226)); c.poly([(u - .028, z - .008), (u + .028, z - .008), (u, z - .062)], (206, 212, 226))
def slim(c, sd, x, z, r):
    """rubber round the narrow window, with a rain strip over it"""
    a, b = sorted((D.NARROW[0] * -sd, D.NARROW[1] * -sd)); z1 = D.NARROW[2][1]; c.rect(a - .03, z1 + .035, b + .03, z1 + .050, (60, 50, 30))
def signs(name):
    p = D.plan(name); n = int(name[3:5]); L = [("view", x, 2.61, 0, n, 1 if any(0 < a - x < .9 for a, *_ in p["doors"]) else -1, p.get("green")) for x, _ in p["view"]]
    for x in p["hatch"]: L.append(("flap", x, 1.085, 0, .52, .205))
    w = sorted(q for q in p["wins"] if len(q) < 3); L += [("post", (q[1] + r[0]) / 2, 0, 0) for q, r in zip(w, w[1:]) if r[0] - q[1] < .1]; a, b = p["body"]
    if p["cab"]: L += [("ring", b - .22, 1.565, 0), ("jack", b - .30, 1.17, 0)]
    else: L += [("ring", b - .20, 1.565, 0), ("jack", a + (.055 if p.get("panto") else .13), 1.17, 0)] + ([("slim", 4.5, 2.3, 0)] if p.get("green") else [])
    return L + [("joint", x, 0, 0) for x in ((9.6, 14.3) if p["cab"] else (.69, 6.1, 10.2, 14.4))]
def unit_side(w):
    """one side of the cooling unit: two rows of dark openings at the gangway end, covers with bolts and handles further on; w: 1 when the gangway is at the left"""
    B_ = D.MAT["unit"]["c"]; c = K.Chart(0, 5.1, 0, .45, 190, fac="unit", bg=B_); a = tuple(q - 26 for q in B_); h = tuple(q + 20 for q in B_); X = lambda d: d if w else 5.1 - d
    def r(x0, x1, z0, z1, col): q = sorted((X(x0), X(x1))); c.rect(q[0], z0, q[1], z1, col)
    r(0, 5.1, .188, .196, a); r(0, 5.1, .197, .202, h); [r(x, x + .012, 0, .45, a) for x in (1.93, 3.83)]; [r(x + .012, x + .018, 0, .45, h) for x in (1.93, 3.83)]; r(3.84, 5.1, 0, .45, tuple(q + 24 for q in B_)); r(4.2, 5.1, .188, .194, a)
    for x in (.14, .58, 1.02, 1.46):
        r(x, x + .36, .240, .385, (70, 62, 56)); [r(x, x + .36, z, z + .007, (98, 89, 80)) for z in np.arange(.250, .383, .020)]; r(x + .176, x + .184, .240, .385, (58, 48, 42))
    for x in (.12, .56, 1.10, 1.54): r(x, x + .30, .045, .150, (60, 54, 50)); [r(x, x + .30, z, z + .006, (84, 76, 70)) for z in (.075, .105, .130)]
    for x in np.arange(.30, 3.8, .62): c.disc(X(x), .214, .009, h); c.disc(X(x + .2), .022, .009, h)
    r(2.30, 2.78, .060, .066, a); r(2.30, 2.78, .140, .146, a); [r(x, x + .006, .060, .146, a) for x in (2.30, 2.774)]; [r(x, x + .05, .092, .110, (40, 40, 44)) for x in (2.18, 2.86, 3.30, 3.62)]; [r(x, x + .07, .120, .160, (46, 44, 46)) for x in (4.02, 4.52)]; return bleed(c)
def unit_top():
    B_ = D.MAT["ac"]["c"]; c = K.Chart(0, 5.1, 0, .77, 110, fac="ac", bg=B_); a = tuple(q - 24 for q in B_); h = tuple(q + 16 for q in B_); dk = (66, 63, 64)
    for x in (1.93, 3.83): c.vline(x, a, .014); c.vline(x + .014, h, .008)
    for x0, x1 in ((.10, 1.86), (2.02, 3.78), (3.95, 4.62)): c.rect(x0, .50, x1, .62, dk)
    c.rr(.45, -.4, 1.35, .26, .16, (92, 84, 78), line=a, lw=.014); [c.vline(x, (70, 63, 58), .010, 0, .24) for x in np.arange(.52, 1.32, .075)]; [c.rect(.48, z, 1.32, z + .008, (70, 63, 58)) for z in np.arange(.03, .24, .055)]
    c.rr(3.98, -.4, 4.50, .40, .03, None, line=a, lw=.010); return bleed(c)
def bar_front():
    """foot of the bar under the windscreen, with the name of the railway on it"""
    c = K.Chart(-.9, .9, 1.988, 2.026, 260, fac="bar", bg=D.MAT["bar"]["c"]); w = text("EAST JAPAN RAILWAY COMPANY", .022, 0, 1.)[1]; [c.poly([(.012 + u, 1.996 + v) for u, v in q.exterior.coords[:-1]], PALE) for q in text("EAST JAPAN RAILWAY COMPANY", .022, 0, .500 / w)[0]]; return bleed(c)
def more(B, car, p, i, n):
    m = car.M[i]; T = car.T[i]
    if m == "bar": return "bar", bar_front, np.c_[-T[:, 1], T[:, 2]]
    if m not in ("unit", "ac"): return None
    cab = p["cab"]; d = (p["body"][1] - T[:, 0]) if cab else (T[:, 0] - p["body"][0]); y = np.abs(T[:, 1]); sd = 1 if T[:, 1].mean() > 0 else -1
    if m == "ac": return ("ac", unit_top, np.c_[d, y])
    if abs(n[0]) > .9: return None
    s = np.interp(-y, [-.988, -.905, -.765], [.050, .191, .404]); w = (sd < 0) != bool(cab); return (("unit", w), lambda: unit_side(w), np.c_[d if w else 5.1 - d, s])
DARK = ("cap", "nosep")
NUM = dict(zip(D.CARS, ("254-2", "254-4", "255-4", "255-2", "254-2", "255-2", "254-3", "255-3", "255-2")))
def _skirt():
    def draw(c):
        c.rect(-1, 0, 9, 9, D.BLUE); a, b = D.JOINT; c.d.line(c.P([a, b]), fill=(24, 38, 110, 255), width=round(.010 * c.du * SS))
    return SkirtPiece(D.SK, D.sk_point, draw)
def type_at(name): p = D.plan(name); return ({"car01_kuha_254": 19.72, "car09_kuha_255": 17.10}[name] if p["cab"] else 19.42, 1.105)
def book():
    B = Book(D, {}, {"blue": D.BLUE, "yellow": D.YELLOW, "line": D.LINE, "cap": D.MAT["cap"]["c"]}, NUM, nose, signs, lambda p: D.FRONT, lambda p: D.SH, type_at, ink=(222, 225, 230), skirt=_skirt(), sided=True, own=dict(view=view, joint=joint, post=post, ring=ring_, jack=jack, slim=slim), more=more, apart=(DARK, ("band",)), lines={"yellow": ((196, 146, 26), (222, 168, 36)), "line": ((26, 29, 33), (30, 33, 38)), "blue": ((30, 52, 142), (37, 64, 170))})
    B.spec.base["nosep"] = D.MAT["nosep"]["c"]; B.spec.base["band"] = D.MAT["band"]["c"]; B.spec.base["white"] = D.WHITE; B.spec.base["roof"] = D.MAT["roof"]["c"]; B.spec.fac.update(unit=SAME, ac=SAME, bar=SAME); B.spec.base.update(bar=D.MAT["bar"]["c"], unit=D.MAT["unit"]["c"], ac=D.MAT["ac"]["c"]); return B
