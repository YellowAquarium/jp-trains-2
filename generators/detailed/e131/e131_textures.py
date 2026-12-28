"""Pictures for the wide E131 sets (-0, -200, -500, -600, -800). The sets' own scripts (e131_0_textures.py and the like) add their numbers and signs."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit"), os.path.join(HERE, "..", "e231-1000")]
import numpy as np
import e131_lowpoly as E
import setkit as S
from setkit import K, INTER
from texkit import SS, SEAM, SOFT, HI, SHADE, RUBBER
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
C = E.C; WHITE = (242, 243, 242)
def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; pts = lambda q: [(-y, z) for y, z in (q.exterior.coords[:-1] if hasattr(q, "exterior") else q)]; blue = car.get("frame")
    def shade(q, g):
        """a darker or lighter place on the frame, which is white or carries the livery colour"""
        c.d.polygon(c.P(q), fill=(g, g, g, 255) if blue else tuple(int(v * g / 255) for v in WHITE) + (255,)); blue and c.ld.polygon(c.P(q), fill=255)
    if not blue: c.rect(-9, 0, 9, 9, WHITE)
    for k in (-1, 1):
        shade([(k * 1.228, C.ZB), (k * 1.257, 1.012), (k * 1.272, 1.018), (k * 1.312, 1.018), (k * 1.294, C.ZB)], 176); shade([(k * 1.228, C.ZB), (k * 1.257, 1.012), (k * 1.268, 1.012), (k * 1.244, C.ZB)], 132); shade([(k * 1.257, 1.018), (k * 1.312, 1.018), (k * 1.310, 1.004), (k * 1.254, 1.004)], 140)          # hollow at the outer corner of the block
    # the black panel, with the outlines of the windscreens, the display and the slot under the dots
    m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); P = Polygon(C.C.outline).buffer(.004, join_style="mitre"); d.polygon(c.P(pts(P)), fill=255); d.rectangle(R(-9, 0, 9, C.LEDGE - .001), fill=0); d.rectangle(R(-C.GAP, 1.0, C.GAP, C.LEDGE + .01), fill=255)
    for y, z, _ in E_.dots:
        for s in (-1, 1): d.polygon(c.P(pts(C.disc(s * y, z, E_.r - .0005, 28))), fill=0)
    BK, LN, FR, DK = (25, 27, 31, 255), (52, 55, 61, 255), (74, 78, 86, 255), (9, 10, 12, 255); GL = (24, 37, 43, 176)
    g = Image.new("RGBA", c.im.size, BK); d = ImageDraw.Draw(g); poly = lambda q, **k: d.polygon(c.P(q), **k); line = lambda q, col, w: d.line(c.P(q), fill=col, width=px(w), joint="curve"); box = lambda u0, z0, u1, z1, r, **k: d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(r), **k)
    ring = C.C.outline.buffer(-.022, join_style="round")
    for k, Q in zip((-1, 1), C.SCREENS):
        o = pts(ring.intersection(C.sbox(*((.461, 1.870, 9, 9) if k < 0 else (-9, 1.870, -.461, 9))))); line(o + o[:2], LN, .010); q = pts(Q); poly(q, fill=GL); line(q + q[:2], (88, 93, 101, 255), .012)
        top = pts(Q.intersection(C.sbox(-9, 2.99, 9, 9))); poly(top, fill=(17, 24, 31, 236)); line(q + q[:2], (88, 93, 101, 255), .009)
        line([(k * .515, 1.930), (k * 1.295, 1.930)], (128, 133, 141, 255), .010)                                                    # bright lower edge of the glass
        a, b = sorted((k * .52, k * 1.250)); box(a, 1.186, b, 1.236, .022, fill=DK, outline=(44, 47, 53, 255), width=px(.006))
        d.ellipse(R(k * 1.077 - .078, 3.095, k * 1.077 + .078, 3.251), fill=(36, 41, 47, 255), outline=(98, 104, 112, 255), width=px(.009)); a, b = sorted((k * .815, k * .965)); box(a, 3.140, b, 3.268, .030, fill=(12, 14, 17, 255), outline=(66, 71, 78, 255), width=px(.007))
    box(-.350, 3.169, .350, 3.487, .012, fill=(19, 21, 25, 255), outline=LN, width=px(.009)); box(-.318, 3.200, .318, 3.435, .006, outline=(112, 117, 125, 255), width=px(.010))
    # the gangway door: window, joint, and the round hatch at its foot with hinges
    box(-.226, 1.796, .226, 2.911, .082, outline=(60, 63, 69, 255), width=px(.012)); box(-.200, 1.822, .200, 2.885, .060, fill=(26, 38, 45, 168), outline=(96, 101, 109, 255), width=px(.010))
    a = np.linspace(0, np.pi, 25); H = [(.300 * np.cos(t), 1.175 + .285 * np.sin(t)) for t in a]; poly(H, fill=(33, 36, 41, 255)); line(H + [H[0]], (12, 13, 15, 255), .008); box(-.085, 1.430, .085, 1.462, .004, fill=(98, 98, 96, 255))
    for u in (-.205, -.150, .150, .205): d.ellipse(R(u - .012, 1.190, u + .012, 1.214), fill=(150, 153, 158, 255)); line([(u, 1.200), (u + .008, 1.262)], (92, 95, 100, 255), .010)
    line([(-.345, 1.150), (-.345, 3.03)], (10, 11, 13, 255), .008)
    c.im.paste(g, (0, 0), m); c.ld.bitmap((0, 0), m, fill=0); c.text(-1.195, 2.108, car["set"], .085, INTER % "Medium", (214, 221, 226), "lm")

# --- small things on the sides
def button(c, x, z, k, car):
    c.rr(x - .026, 2.105, x + .026, 2.205, .006, (150, 154, 160), line=(104, 108, 114), lw=.006); c.disc(x, 2.030, .040, (236, 178, 32), (120, 92, 30), .006); c.disc(x, 2.030, .018, (206, 209, 213), (140, 110, 40), .004)
def hatch(c, x, z, k, car): c.rr(x - .110, 1.125, x + .110, 1.385, .014, None, line=(112, 116, 122), lw=.009); c.rr(x - .028, 1.150, x + .028, 1.200, .005, (60, 63, 68))
def plate(c, x, z, k, car): c.rr(x - .128, 3.022, x + .128, 3.158, .012, (198, 201, 206), line=(104, 108, 114), lw=.010); [c.vline(x + a, (172, 176, 182), .006, 3.040, 3.140) for a in np.arange(-.09, .10, .03)]
def crewdoor(s, c, way, wins, z0, h, livs, U):
    """crew door in its recess: hand rails in the jambs, dark above them, a foot step below"""
    w, B = h - s.sp.jamb, s.sp.base["stain"]; T_ = 2.955
    c.rect(-h, z0, h, 9, B); c.rect(-h, z0, h, 2.985, (188, 192, 198)); c.vline(-h + .004, SEAM, .008, z0, 2.985); c.vline(h - .004, SEAM, .008, z0, 2.985); c.hline(2.985 - .004, SEAM, .008, -h, h)
    c.rr(-w, 1.085, w, T_, .012, s.sp.base["leaf"], line=SEAM, lw=.010); c.rect(-w + .01, 1.095, w - .01, 1.325, (158, 162, 167)); c.hline(1.325, SEAM, .007, -w, w); c.rect(-h, z0, h, 1.085, (178, 181, 186)); c.hline(1.088, HI, .012, -h, h); c.hline(1.073, (104, 108, 114), .008, -h, h)
    for k in (-1, 1): a, b = sorted((k * w, k * .246)); c.rect(a, 1.325, b, 2.40, (150, 154, 160)); c.rect(a, 2.400, b, T_, (84, 87, 92)); c.vline(k * .246, SEAM, .007, 1.095, T_)
    for z in (1.150, 1.235): c.rr(-.135, z - .030, .135, z + .030, .008, (70, 73, 78), line=(120, 124, 130), lw=.006); c.rect(-.12, z - .026, .12, z - .016, (172, 175, 180))
    for u0, u1, w0, w1, r, P in wins: K.window(c, u0, u1, w0, w1, r, frame=False, gasket=.022, poly=P)
    w = .262; c.rr(w - .085, 1.720, w - .045, 1.900, .010, (214, 217, 220), line=(108, 112, 118), lw=.006); c.rr(w - .160, 1.842, w - .055, 1.864, .008, (238, 240, 242), line=(108, 112, 118), lw=.005); c.disc(w - .065, 1.760, .012, (60, 63, 68))
def roof_piece(s, x0, x1, sec, arc):
    """smooth roof with ribbed mats down the middle"""
    mats = [(max(a - x0, 0), min(b - x0, x1 - x0)) for a, b in s.info.get("mats", ()) if b > x0 and a < x1]; L_, A_ = x1 - x0, arc[-1]
    def make():
        c = K.Chart(0, L_, 0, A_ + .005, 62, 220, fac="roof", bg=s.sp.base["roof"]); d = lambda k: tuple(max(0, q + k) for q in s.sp.base["roof"]); c.hline(.012, d(-22), .012)
        for a, b in mats:
            c.rect(a, A_ - .80, b, 9, d(-13)); c.rect(a, A_ - .80, b, A_ - .79, d(-30))
            for v in np.arange(A_ - .775, A_ + .01, .042): c.rect(a + .03, v, b - .03, v + .012, d(-25)); c.rect(a + .03, v + .012, b - .03, v + .020, d(-4))
            for u in (a, b): c.rect(u - .012, A_ - .80, u + .012, 9, d(-30))
        return c
    return s.chart(("roof", round(L_, 2), round(A_, 2), tuple(round(v, 2) for m in mats for v in m)), make)
K.Painter.crewdoor, K.Painter.roof_piece = crewdoor, roof_piece

SIGN, PITCH = .078, .176
def car(f, type_no, set_, n=None, signs=True, frame=False, mats=None, **k):
    """n: car number above the wheelchair and pushchair signs, where the set shows one"""
    cab = "ku" in f.split("_")[1]; D = E.CAB_DOORS if cab else E.DOORS; x = 18.10 if cab else 18.31; ends = E.P_ + .14; pl = (5.51, 14.66) if cab else (5.08, 14.97)
    M = {s: [(button, d - s * ends, 2.03, .04) for d in D] + [(plate, q, 3.09, .1) for q in pl] + [(hatch, q, 1.25, .1) for q in ((5.52, 13.80 if s < 0 else 15.52) if cab else (3.95, 13.90) if s < 0 else (6.10, 16.05))] for s in (-1, 1)}
    if signs:
        for s in (-1, 1): M[s] += [("wheelchair", x - PITCH / 2, 2.680, SIGN), ("pushchair", x + PITCH / 2, 2.680, SIGN)]
    if n:
        for s in (-1, 1): M[s] += [("number", x - PITCH / 2, 2.680 + PITCH, SIGN)]
    d = dict(number=str(n or ""), type_no=type_no, set=set_, buttons=0, side_marks=M, frame=frame, edge_strip=False, type_at=(9.755 if cab else 10.0, 1.235), ac=dict(mesh_end="rear" if cab else "front"),
             mats=mats if mats is not None else [(2.10, 5.80), (6.48, 8.33), (13.05, 19.30)] if cab else [(.45, 7.00), (11.80, 19.55)])
    d.update(k); return d
def spec(e, cars, **k):
    """e: the set's E131 from e131_lowpoly.py"""
    global E_
    E_ = e; soft = ("white", "e131_thick", "skirt")
    p = K.Spec(livery={"e131_thick": K.GREY1, "e131_thin": K.GREY2, "e131_dot1": ("livery_dot", (200, 200, 200)), "e131_dot2": ("livery_dot_2", (110, 110, 110))}, cars=cars, nose=("white", "skirt"), jamb=E.J, shoulder_from=3.33, plate_w=.28,
                  base={"white": WHITE, "skirt": tuple(E.MAT["skirt"]["c"]), "rbox": (168, 171, 176), "roof": (122, 125, 131)}, fac={"white": (250, 250, 248), "roof": (176, 179, 186)}, face=k.pop("face", face), face_box=(-1.45, 1.45, .90, 3.60), face_depth=.42, bars=lambda w, h: (.37,) if w > 1.9 else (.5,) if w > .77 and h < .7 else (), **k)
    def surface(car):
        """the frame shades as one soft surface with the front; glass, dots and lamps follow the curve of the front; the sides stay flat right up to the cab"""
        out = np.full(car.T.shape, np.nan); n = K.smooth(car, p, 50); low = car.T[:, :, 0].max(1) < E.C.XW + .01; f = np.isin(car.M, soft) & low; out[f] = n[f]; f = car.M == "skirt"; out[f] = K.smooth(car, p, e.skirt.crease)[f]
        X = e.shape.C.X; V = car.T.reshape(-1, 3); h = 1e-3; Q = np.array([(X(y, z), X(y + h, z) - X(y - h, z), X(y, z + h) - X(y, z - h)) if x < .2 and z > C.LEDGE + .003 else (9, 0, 0) for x, y, z in V]); on = (np.abs(Q[:, 0] - V[:, 0]).reshape(-1, 3) < .004)
        q = np.c_[-np.ones(len(V)), Q[:, 1:] / (2 * h)]; q = (q / np.linalg.norm(q, axis=1, keepdims=True)).reshape(-1, 3, 3); g = (on.sum(1) == 3) & np.isin(car.M, ["black", "cabgl", "led_o", "head", "tail", "headoff", "tailoff", "e131_dot1", "e131_dot2"]); out[g] = q[g]
        return out
    p.surface = surface; return p
