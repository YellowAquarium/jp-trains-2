"""Pictures for the E235 family. The sub-classes' own scripts add their numbers and colours."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit"), os.path.join(HERE, "..", "e231-1000")]
import numpy as np
from scipy.spatial import cKDTree
import e235_lowpoly as E, e235_cab as C
import setkit as S
from setkit import K, INTER
from texkit import SS, PAD, HI, SEAM, SOFT, SHADE, DARK, Chart
from PIL import Image, ImageDraw, ImageEnhance
from shapely.geometry import Polygon
P = K.Painter; P.lines = (1.800, 3.044)                        # the two pressed lines along the side: under the windows and over the doors

# ---- what differs from the kit's drawing: tones of the side, the doors' bright frames, a roof without ribs, the air conditioner's lid
_side = P.side_piece
def side_piece(s, sd, a, b, way=None):
    n = set(s.C); r = _side(s, sd, a, b, way)
    if r[0] not in n:                                           # a new piece: the side is a little lighter under the lower line and along the roof edge
        c = s.C[r[0]]; q = np.asarray(c.im).copy(); m = np.asarray(c.liv) == 0; h = np.arange(q.shape[0]); y0, y1 = c.Y(P.lines[0]), c.Y(P.lines[1])
        if way is None or not way[2]:
            for k in ((h > y0), (h < y1)): t = q[k]; f = m[k] & (t[..., :3].min(-1) > 150); t[f, :3] = np.minimum(255, t[f, :3].astype(int) + 9); q[k] = t
            c.im = Image.fromarray(q); c.d = ImageDraw.Draw(c.im)
    return r
P.side_piece = side_piece
_way = P.doorway
def doorway(s, c, way, wins, z0, h, livs, U):
    _way(s, c, way, wins, z0, h, livs, U); w = h - s.sp.jamb; zb, zt = 1.080, 3.025; c.d.rectangle(c.B(-h, z0 + .025, -w - .001, zt + .012), fill=(196, 200, 205, 255)); c.d.rectangle(c.B(w + .001, z0 + .025, h, zt + .012), fill=(196, 200, 205, 255))
    c.rect(-w, z0 + .025, w, zb - .004, (196, 200, 205))
    for u in (-w - .024, w + .024): c.vline(u, (240, 243, 246), .026, zb - .03, zt + .012)                                                    # pressed frame round the doorway
    c.rect(-w - .037, zt + .004, w + .037, zt + .018, (240, 243, 246)); c.rect(-w - .037, zb - .034, w + .037, zb - .014, (236, 239, 243)); c.hline(zb - .008, DARK, .010, -w, w)
    for u in (-h + .004, h - .004): c.vline(u, SOFT, .008, z0 + .03, 9)
P.doorway = doorway
_crew = P.crewdoor
def crewdoor(s, c, way, wins, z0, h, livs, U):
    """the handrails are part of the shape here, so the drawn ones go"""
    _crew(s, c, way, wins, z0, h, livs, U); w = h - s.sp.jamb
    for u in (-w - .025, w + .025): c.vline(u, s.sp.base[s.sp.metal], .046, 1.24, 2.56)
P.crewdoor = crewdoor
def roof_piece(s, x0, x1, sec, arc):
    """smooth roof: sheets with a seam every few metres and slightly darker strips with a rough surface along the middle"""
    L_, A_ = x1 - x0, arc[-1]; pads = s.info.get("pads", ())
    def make():
        c = Chart(0, L_, 0, A_ + .005, 62, 220, fac="roof", bg=s.sp.base["roof"]); d = lambda k: tuple(max(0, q + k) for q in s.sp.base["roof"]); c.rect(-9, 0, 99, .20, d(8)); c.hline(.20, d(-18), .014)
        for a, b in pads: c.rr(a - x0, A_ - .74, b - x0, 9, .05, d(-10), line=d(-24), lw=.014); [c.rect(a - x0 + .06, v, b - x0 - .06, v + .016, d(-20)) for v in np.arange(A_ - .69, A_, .055)]
        for x in np.arange(2.45, L_ - .5, 2.45): c.vline(x, d(-16), .035, 0, 9)
        return c
    return s.chart(("roof", round(L_, 2), round(A_, 2), pads), make)
P.roof_piece = roof_piece
def ac_piece(s, x0, x1, sec, arc, flip):
    """low casing with holes along the foot, then the arched lid: two rows of six grilles over its rear half and three long slots at the top"""
    W, A_ = x1 - x0, arc[-1]; case = float(arc[2]); B = s.sp.base["ac"]; up = lambda k: tuple(max(0, min(255, q + k)) for q in B)
    short = W < 3; g = lambda u: W - u                           # g: distance from the grilles' end
    def make():
        c = Chart(0, W, 0, A_, 200, fac="ac", bg=B); c.rect(0, 0, W, .035, DARK); c.rect(0, .035, W, case, (214, 217, 222)); c.hline(case, SEAM, .012); c.hline(case + .012, HI, .010)
        for a, b in ((.12, .42), (W - 2.02, W - 1.62), (W - 1.52, W - .92), (W - .82, W - .16)) if not short else ((g(.10), g(1.00)), (g(1.16), g(1.50))):
            a, b = min(a, b), max(a, b)
            for j in range(2):
                for u in np.arange(a + (j % 2) * .025, b, .050): c.disc(u, .066 + j * .045, .016, (62, 65, 70))
        for u in (1.05, 1.60) if not short else (g(1.08), g(1.60)): c.vline(u, SOFT, .008, .04, case)
        n = 6; x = W - 2.02; w = 1.84 / n
        if short: n = 4; w = .31; x = min(g(.10), g(.10 + n * w))
        for v0, v1 in ((case + .075, case + .245), (case + .285, case + .455)):
            for i in range(n):
                a, b = x + i * w + .012, x + (i + 1) * w - .012; c.rr(a, v0, b, v1, .012, (60, 63, 68), line=up(-46), lw=.010)
                for u in np.arange(a + .040, b - .01, .040): c.vline(u, up(-28), .012, v0 + .008, v1 - .008)
                for v in np.arange(v0 + .040, v1 - .01, .040): c.hline(v, up(-28), .010, a + .008, b - .008)
        if short:                                               # the Green cars' unit: grilles by the outer end, a plain lid beside the raised roof
            for u in (.05, W - .05): c.vline(u, SEAM, .010, case, 9); c.vline(u + .011, HI, .008, case, 9)
            return c
        for i in range(3): a = x + .10 + i * .62; c.rr(a, A_ - .13, a + .42, 9, .02, (70, 73, 79), line=up(-46), lw=.012); [c.hline(v, up(-30), .010, a + .02, a + .40) for v in np.arange(A_ - .105, A_, .034)]
        for u in (.05, W * .335, W - 2.10, W - .05): c.vline(u, SEAM, .010, case, 9); c.vline(u + .011, HI, .008, case, 9)
        c.rr(.35, case + .12, 1.05, 9, .05, None, line=SOFT, lw=.010)
        return c
    return s.chart(("ac", round(W, 2), round(A_, 2)), make)
P.ac_piece = ac_piece

_assign = K.assign
def assign(car, lay, info, log):
    """the frame and the dots take plain paint: the squares are cut in the shape itself, so the picture has no edges there to blur"""
    p, R = _assign(car, lay, info, log); f = car.cab & np.isin(car.M, list(car.spec.livery)) & (car.T[..., 0].max(1) < C.XW + .01)
    return p, [p.flat(car.M[i]) if f[i] else r for i, r in enumerate(R)]
K.assign = assign

# ---- signs
def plate(c, x, z, k, car): c.rr(x - .145, z - .085, x + .145, z + .085, .012, (178, 182, 188), line=(140, 144, 150), lw=.008); [c.rect(x - .115, v, x + .115, v + .010, (150, 154, 160)) for v in np.arange(z - .055, z + .06, .024)]
def plate_on(c, x, z, k, car): c.rr(x - .150, z - .062, x + .150, z + .062, .012, (178, 182, 188), line=(140, 144, 150), lw=.008); [c.rect(x - .120, v, x + .120, v + .010, (150, 154, 160)) for v in np.arange(z - .042, z + .045, .021)]          # the same, lower, where it interrupts a stripe
def button(c, x, z, k, car): c.rr(x - .030, z - .055, x + .030, z + .035, .008, (236, 190, 44), line=(150, 128, 60), lw=.006); c.disc(x, z - .012, .017, (250, 250, 246), (170, 150, 90), .005); c.rr(x - .030, z + .075, x + .030, z + .150, .008, (168, 173, 180), line=(140, 145, 152), lw=.006)
def number_plus(c, x, z, k, car):
    """number of a car in the set coupled behind: a small sign with one more letter in front"""
    w = 1.55 * k; c.rr(x - w, z - k, x + w, z + k, .012, (44, 46, 50)); c.text(x - .60 * k, z, car["number"][0], 1.25 * k, K.JP, (255, 255, 255)); c.text(x + .72 * k, z, car["number"][1:], 1.3 * k, INTER % "Bold", (255, 255, 255))
def lamp(c, x, z, k, car): c.disc(x, z, .022, (150, 34, 30), (92, 96, 102), .008)

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; w, z0, z1 = C.SCREEN; LN, FR = (58, 62, 70, 255), (92, 97, 106, 255)
    I = [(-y, z) for y, z in C.outline(C.BAND)]; I = I + [(-u, z) for u, z in I[-2::-1]]; m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(c.P(list(Polygon(I).buffer(.008, join_style="mitre").exterior.coords)[:-1]), fill=255); q = np.asarray(m).copy(); q[int(c.Y(C.Z_CREAM)):] = 0; m = Image.fromarray(q)
    g = Image.new("RGBA", c.im.size, (22, 24, 28, 255)); d = ImageDraw.Draw(g)
    d.rectangle(R(-9, C.BAR[0], 9, C.BAR[1]), fill=(104, 109, 117, 255)); d.rectangle(R(-9, C.BAR[1] - .012, 9, C.BAR[1]), fill=(150, 155, 163, 255)); d.rectangle(R(-9, C.BAR[0], 9, C.BAR[0] + .010), fill=(60, 64, 71, 255))
    d.rectangle(R(-1.375, z0 - .105, 1.375, C.BAR[0] - .004), fill=(36, 39, 45, 255)); [d.line(c.P([(k * 1.375, z0 - .105), (k * w, z0)]), fill=LN, width=px(.010)) for k in (-1, 1)]; d.line(c.P([(-1.375, z0 - .105), (1.375, z0 - .105)]), fill=LN, width=px(.012))       # windscreen frame with its sloping foot
    d.rectangle(R(-w, z0, w, z1), fill=(20, 32, 38, 188)); d.rectangle(R(-w, 3.045, w, z1), fill=(17, 26, 50, 226)); d.rectangle(R(-w, z0, w, z1), outline=FR, width=px(.009))
    d.line(c.P([(-.965, 2.062), (.99, 2.062)]), fill=(8, 9, 11, 255), width=px(.022)); d.line(c.P([(-.965, 2.075), (.99, 2.075)]), fill=LN, width=px(.006))
    for u in (.222, .838, .930): d.ellipse(R(u - .020, 2.105, u + .020, 2.145), fill=(150, 154, 160, 255))
    d.rounded_rectangle(R(-.735, 3.300 + .006, .735, 3.566), radius=px(.012), fill=(14, 16, 20, 255), outline=(52, 56, 63, 255), width=px(.006))
    a, b, z2, z3 = C.LAMP
    for k in (-1, 1): d.rounded_rectangle(R(k * a - k * .012, z2 - .012, k * b + k * .012, z3 + .012), radius=px(.010), fill=(40, 43, 49, 255), outline=(104, 108, 115, 255), width=px(.007))
    ys, zs = [p[0] for p in C.NUMBER], [p[1] for p in C.NUMBER]; d.rectangle(R(-max(ys) - .010, min(zs) - .010, -min(ys) + .010, max(zs) + .010), outline=(44, 54, 84, 255), width=px(.006))
    c.rect(-9, 0, 9, 9, (22, 24, 28)); c.unlivery(-9, 0, 9, 9); c.im.paste(g, (0, 0), m)
    if car.get("set"): c.text(-1.245, 2.335, car["set"], .070, INTER % "Medium", (232, 235, 239), "lm")

SIGN = .078                                                # half width of the square signs beside the doors, 0.178 from one centre to the next
def car(f, n, type_no, set_, wheelchair=(), **k):
    """n: car number; signs and hatches stand in different places on the two sides"""
    cab = "kuha" in f; X = 0 if cab else .27; m = lambda x: 20.0 - x; pl = E.PLATES["cab" if cab else "mid"]; c = 9.75 if cab else 10.0
    d = dict(number=str(n), type_no=type_no, set=set_, buttons=0, plates=(), type_at=(c, 1.180), ac=dict(mesh_end="rear"), edge_strip=False)
    sm = {-1: [("hatch", x, 1.265, .12) for x in ((5.53, 14.04) if cab else (4.22, 14.04))], 1: [("hatch", x, 1.265, .12) for x in ((5.55, 15.42) if cab else (6.05, 15.83))]}
    marks = [(plate, x, 3.190, 0) for x in pl] + [(lamp, c - .72, 3.150, 0), (lamp, c + .72, 3.150, 0)]
    if cab: marks += [("number", 18.02, 2.832, SIGN), ("wheelchair", 18.02, 2.654, SIGN), ("pushchair", 18.198, 2.654, SIGN)]
    else: marks += [("number", 1.73, 2.832, SIGN), ("wheelchair", 18.27, 2.832, SIGN), ("pushchair", 18.448, 2.832, SIGN)]
    a0, a1 = E.AC["cab" if cab else "mid"]; e0 = 2.20 if cab else 1.20
    d.update(marks=marks, side_marks=sm, pads=((e0, a0 - .60), (a1 + .80, 18.4))); d.update(k); return d
def surface(car, sp):
    """the frame shades as one soft surface: the rim by itself, and behind it the directions that the shape gives"""
    out = np.full(car.T.shape, np.nan)
    if not car.cab: return out
    n = K.smooth(car, sp, 62); f = np.isin(car.M, ["frame"]) & (car.T[:, :, 0].max(1) < C.XW + .01) & (car.T[:, :, 0].min(1) < .37); out[f] = n[f]; Q = C.cheek_shade(); hit = 0; tree = cKDTree(np.array(list(Q))); W = np.array(list(Q.values()))
    for i in np.where(f)[0]:
        q = [W[k] if e < 2e-3 else None for e, k in zip(*tree.query(car.T[i]))]
        if all(v is not None for v in q): out[i] = q; hit += 1
        else:                                               # beside the opening for the coupler a corner can lie between two columns
            k = [v for v in q if v is not None]
            if k and car.T[i, :, 0].max() > .0365 and np.abs(car.T[i, :, 1]).max() < .5 and car.T[i, :, 2].max() < 1.2: out[i] = [v if v is not None else k[0] for v in q]
    assert hit > 150, hit; return out
def spec(livery, cars, **k):
    p = K.Spec(livery=livery, cars=cars, nose=("fface", "fgrey"), shoulder_from=3.389, base={"fface": (22, 24, 28), "fgrey": (104, 109, 117), "skirt": (58, 62, 70)}, fac={"fface": (250, 250, 250), "fgrey": (250, 250, 250), "skirt": (84, 88, 96)}, face=face, face_box=(-1.50, 1.50, .93, 3.72), face_depth=.12,
               bars=lambda w, h: (.37,) if w > 1.2 else (), **k)
    p.soft = ("skirt",); p.surface = lambda car: surface(car, p); return p
