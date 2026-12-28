"""Pictures for the Keikyu New 1000 set.
usage: python keikyu_1000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from keikyu_1000_lowpoly.py. Writes OUT_DIR/full (the red and white kept, as in the repo), OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import keikyu_1000_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS, SEAM, HI, SHADE
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
C = D.C
SKIRT, ROOF, INK = (206, 208, 212), (190, 188, 183), (24, 27, 33)

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; pts = lambda q: [(-y, z) for y, z in (q.exterior.coords[:-1] if hasattr(q, "exterior") else q)]
    # the skirt: a lid on each side with hinges and catches, joints in the bar below the opening
    c.rect(-9, 0, 9, .937, SKIRT); LN_, HL_ = (138, 142, 148), (226, 228, 231)
    for k in (-1, 1):
        L = [(k * .668, .902), (k * 1.085, .902), (k * 1.085, .330), (k * 1.010, .248), (k * .668, .248)]; c.d.line(c.P(L + L[:2]), fill=LN_ + (255,), width=px(.007), joint="curve")
        c.rect(k * .413 - .003, 0, k * .413 + .003, .335, LN_)
        for z in (.806, .362): c.rr(k * .672 - .024, z - .046, k * .672 + .024, z + .046, .005, (196, 198, 202), line=(140, 143, 149), lw=.006); c.rect(k * .672 - .003, z - .046, k * .672 + .003, z + .046, (140, 143, 149))
        for z in (.800, .362): c.rr(k * 1.100 - .045, z - .015, k * 1.100 + .045, z + .015, .005, (120, 112, 104), line=(84, 78, 74), lw=.005); c.rect(k * 1.115 - .012, z - .028, k * 1.115 + .012, z + .028, (104, 97, 91))
        for u in (.690, 1.150): c.disc(k * u, .880, .011, (168, 166, 164), LN_, .004)
    # the red and white: joints of the emergency door and the lower edge of the shell as shading only
    def shade(u0, z0, u1, z1, g): c.d.rectangle(R(u0, z0, u1, z1), fill=(g, g, g, 255)); c.ld.rectangle(R(u0, z0, u1, z1), fill=255)
    f = C.ZW; shade(-.441, 1.104, -.431, f, 62); shade(-.431, 1.104, -.426, f, 214); shade(-1.262, 1.104, -1.240, f, 78); shade(-1.250, 1.100, -.431, 1.109, 62); shade(-1.250, 1.090, -.431, 1.098, 226); shade(-9, C.FOOT - .02, 9, C.FOOT + .010, 150)
    for q in C.NUM: g = q.buffer(.0035); c.poly(pts(g), INK); [c.d.polygon(c.P(pts(Polygon(h).buffer(-.0035))), fill=(255,) * 4) for h in q.interiors]
    for q in C.NUM: c.ld.polygon(c.P(pts(q.buffer(.0035))), fill=0); [c.ld.polygon(c.P(pts(Polygon(h).buffer(-.0035))), fill=255) for h in q.interiors]
    # the black half
    m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); d.polygon(c.P(pts(C.C.outline.buffer(.006, join_style="mitre"))), fill=255); d.rectangle(R(-9, 0, 9, f - .003), fill=0)
    for q in C.LAMP: d.polygon(c.P(pts(Polygon(q).buffer(.004))), fill=255)
    BK, LN, FR, GL, DK = (27, 29, 34, 255), (62, 65, 71, 255), (86, 88, 92, 255), (22, 32, 38, 176), (9, 10, 12, 255)
    g = Image.new("RGBA", c.im.size, BK); d = ImageDraw.Draw(g); box = lambda u0, z0, u1, z1, r, **k: d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(r), **k); poly = lambda q, **k: d.polygon(c.P(q), **k); line = lambda q, col, w: d.line(c.P(q), fill=col, width=px(w), joint="curve")
    # emergency door: its outline, the window with a wide frame and a sun blind
    line([(-.437, f), (-.441, 3.018)], DK, .016); line([(-.424, f), (-.428, 3.018)], LN, .005); line([(-1.243, f), (-1.250, 3.017), (-.441, 3.021)], DK, .014)
    P, Q = pts(C.DOORWIN), [(-1.215, 2.030), (-1.212, 2.978), (-.474, 2.992), (-.486, 2.034)]
    line(Q + Q[:2], FR, .010); poly(P, fill=GL); line(P + P[:2], (56, 58, 63, 255), .010); poly([(-1.181, 2.720), (-1.177, 2.943), (-.506, 2.958), (-.512, 2.722)], fill=(16, 20, 26, 236))
    # windscreen
    P, Q = pts(C.SCREEN), [(-.389, 2.040), (-.387, 3.017), (1.292, 3.024), (1.262, 2.052)]
    line(Q + Q[:2], FR, .010); poly(P, fill=GL); line(P + P[:2], (56, 58, 63, 255), .010); poly([(-.352, 2.725), (-.352, 2.992), (1.280, 3.005), (1.262, 2.742)], fill=(16, 20, 26, 236))
    for u, z in ((-.62, 2.055), (1.02, 2.000), (1.215, 2.100)): d.ellipse(R(u - .012, z - .012, u + .012, z + .012), fill=(120, 118, 114, 255))
    # display behind one pane, headlamps and lower lamps
    box(-.873, 3.055, .873, 3.341, .050, fill=(20, 24, 30, 255), outline=LN, width=px(.010)); box(-.885, 3.043, .885, 3.353, .060, outline=DK, width=px(.006))
    for q in C.DEST: u = [p[0] for p in pts(q)]; box(min(u) - .008, 3.068, max(u) + .008, 3.328, .026, outline=(46, 52, 62, 255), width=px(.006))
    for k in (-1, 1):
        box(*sorted((k * .955, k * 1.207))[:1], 3.046, sorted((k * .955, k * 1.207))[1], 3.262, .050, fill=(44, 45, 49, 255), outline=(92, 92, 94, 255), width=px(.008))
        a, b = sorted((k * .671, k * 1.117)); box(a, 1.202, b, 1.436, .104, fill=(18, 19, 22, 255), outline=(104, 106, 110, 255), width=px(.012)); box(a + .012, 1.214, b - .012, 1.424, .094, outline=(8, 8, 10, 255), width=px(.010))
        a, b = sorted((k * .760, k * .925)); box(a - .008, 1.250, b + .008, 1.388, .022, outline=(74, 72, 74, 255), width=px(.007)); a, b = sorted((k * .993, k * 1.063)); box(a - .006, 1.254, b + .006, 1.382, .010, outline=(74, 72, 70, 255), width=px(.006))
    c.im.paste(g, (0, 0), m); c.ld.bitmap((0, 0), m, fill=0)
    for u in np.arange(-1.055, -.995, .0117): [c.rect(k * abs(u) - .0015, 1.262, k * abs(u) + .0015, 1.374, (150, 142, 128)) for k in (-1, 1)]

# --- small things on the sides
def sign(c, x, z, k, car): c.rr(x - .45 * k, z - k, x + .45 * k, z + k, .008, (246, 247, 247), line=(170, 174, 180), lw=.004); c.poly([(x - .30 * k, z + .05 * k), (x + .18 * k, z + .90 * k), (x + .18 * k, z + .05 * k)], (38, 52, 104)); c.disc(x, z - .22 * k, .13 * k, (38, 52, 104)); c.rect(x - .25 * k, z - .80 * k, x + .25 * k, z - .48 * k, (120, 126, 140))
def speaker(c, x, z, k, car):
    c.d.rounded_rectangle(c.B(x - .085, z - .085, x + .085, z + .085), radius=2, outline=(150,) * 3 + (255,), width=3); c.d.ellipse(c.B(x - .06, z - .06, x + .06, z + .06), outline=(176,) * 3 + (255,), width=3)
def door_lamp(c, x, z, k, car): c.rr(x - .034, z - .066, x + .034, z + .066, .032, (100, 40, 44), line=(60, 50, 50), lw=.008); c.rect(x - .014, z - .02, x - .004, z + .035, (220, 200, 200))
def dome(c, x, z, k, car): c.disc(x, z, .030, (120, 112, 110), (70, 60, 60), .007)

_doorway, _crewdoor = K.Painter.doorway, K.Painter.crewdoor
FRAME, TOP_, SILL = (198, 201, 205), 2.955, 1.136
def spandrel(c, w, top, r, col, line):
    """rounded upper corners of the opening"""
    a = np.linspace(0, np.pi / 2, 9)
    for k in (-1, 1): P = [(k * (w - r + r * np.cos(t)), top - r + r * np.sin(t)) for t in a]; c.poly(P + [(k * w, top)], col); c.d.line(c.P(P), fill=tuple(line) + (255,), width=max(1, round(.012 * c.du * SS)))
def doorway(s, c, way, wins, z0, h, livs, U):
    """the leaves as the kit draws them, then the bare frame round them and the plate with the step below"""
    w = h - s.sp.jamb; _doorway(s, c, way, wins, z0, h, livs, U)
    for u0, u1, w0, w1, r, P in wins: K.window(c, u0, u1, w0, w1, r)
    c.rect(-.008, z0, .008, TOP_, (30, 31, 34)); spandrel(c, w, TOP_, .10, FRAME, (96, 98, 103))
    for k in (-1, 1): c.rect(k * w, z0, k * h, 2.985, FRAME); c.vline(k * (h - .004), SEAM, .008, z0, 2.985); c.vline(k * (w + .020), HI, .024, SILL, TOP_); c.vline(k * (w + .003), (104, 107, 113), .008, SILL, TOP_); c.vline(k * (w + .066), (182, 185, 190), .030, SILL, TOP_)
    c.rect(-h, TOP_, h, 2.985, (184, 188, 193)); c.rect(-h, z0 - .01, h, SILL, (172, 175, 180)); c.hline(SILL - .006, (236, 238, 240), .016, -w, w); c.hline(SILL - .020, (108, 110, 114), .008, -w, w); c.vline(-h + .004, SEAM, .008, z0, SILL); c.vline(h - .004, SEAM, .008, z0, SILL)
def wall_lines(c, u0, u1, z0, B):
    """the plain wall beside the crew door, with the same pressed lines as the panel next to it"""
    c.rect(u0, z0, u1, 1.162, tuple(min(255, q + 12) for q in B)); c.rect(u0, 1.118, u1, 1.126, (188, 192, 198)); c.rect(u0, 1.822, u1, 1.830, SEAM); c.rect(u0, 1.832, u1, 1.844, HI); c.rect(u0, z0, u1, z0 + .025, SHADE)
def nojoint(c, x, z, k, car):
    """no joint between the wall beside the crew door and the panel with the lettering"""
    B = SPEC.base["stain"]; c.rect(x - .045, 1.798, x + .045, 1.852, B); e = c.u1 if abs(c.u1 - x) < abs(c.u0 - x) else c.u0; c.rect(e, *((2.656, e - .012, 2.693) if e > 0 else (2.480, e + .012, 2.518)), B); wall_lines(c, x - .045, x + .045, c.v0, B)
def joint(c, x, z, k, car): e = c.u0 if abs(c.u0 - x) < abs(c.u1 - x) else c.u1; c.vline(e, SHADE, .02, 1.800, 2.984)
def crewdoor(s, c, way, wins, z0, h, livs, U):
    w, H, B = h - s.sp.jamb, h, s.sp.base["leaf"]; h = w + D.CJ
    M_ = s.sp.base["stain"]; c.rect(-H, z0, H, 2.985, M_); wall_lines(c, -H, H, z0, M_); c.rect(-h, z0, h, 2.985, FRAME); c.rect(-w, 1.08, w, TOP_, B)
    for tri, *_ in livs:
        for t in tri: P = c.P([(U(x), z) for x, z in t]); c.d.polygon(P, fill=(255,) * 4, outline=(255,) * 4); c.ld.polygon(P, fill=255, outline=255)
    for z, g in ((1.166, 214), (1.593, 232), (1.601, 214), (1.709, 232), (1.717, 214), (1.793, 232)): c.rect(-H, z - .004, -h, z + .004, (g,) * 3); c.rect(h, z - .004, H, z + .004, (g,) * 3)
    for k in (-1, 1): c.vline(k * (h - .004), SEAM, .008, z0, 2.985); c.rect(k * w, SILL, k * (w + .014), TOP_, (92, 95, 100)); c.rect(k * (w + .020), SILL, k * (w + .034), TOP_, HI)
    c.rect(-h, TOP_, h, 2.985, (184, 188, 193)); c.rect(-h, z0 - .01, h, SILL, (172, 175, 180)); c.hline(SILL - .006, (214, 208, 180), .016, -w, w); c.hline(SILL - .020, (108, 110, 114), .008, -w, w)
    for u0, u1, w0, w1, r, P in wins: K.window(c, u0, u1, w0, w1, r, poly=P)
    e = getattr(s, "hinge", 1); c.disc(e * (w - .085), 1.850, .024, (196, 199, 203), (96, 100, 106), .006); c.rr(e * (w - .105) - .062, 1.838, e * (w - .105) + .062, 1.862, .010, (238, 240, 242), line=(110, 114, 120), lw=.005)
    for z in (1.800, 1.440): c.unlivery(e * (w - .085) - .014, z - .030, e * (w - .085) + .014, z + .030); c.rr(e * (w - .085) - .014, z - .030, e * (w - .085) + .014, z + .030, .006, (206, 209, 213), line=(110, 114, 120), lw=.005)
    c.unlivery(-.17, 1.176, .17, 1.268); c.rr(-.17, 1.176, .17, 1.268, .008, (178, 181, 186), line=(96, 100, 106), lw=.008); c.rect(-.145, 1.196, .145, 1.212, (62, 64, 69)); c.rect(-.145, 1.230, .145, 1.246, (62, 64, 69))
_gaps = K.Painter.gaps
def gaps(livs, z0, z1): return _gaps(livs, z0, min(z1, 2.99))         # the wall above the doors is one smooth sheet, without joints beside the doorways
K.Painter.doorway, K.Painter.crewdoor, K.Painter.lines, K.Painter.gaps = doorway, crewdoor, (1.826, 2.990), staticmethod(gaps)

def car(f):
    n = int(f[3:5]); cab = f.endswith("c"); M = [(sign, 13.55, 2.800, .092), (speaker, 5.38, 3.130, .1), (speaker, 12.63, 3.130, .1), (door_lamp, 11.05, 3.105, .07), (dome, 12.40, 3.085, .04)]
    if cab: M += [(nojoint, 1.800, 1.5, .04), (joint, 2.880, 2.2, .04), ("wheelchair", 4.445, 2.795, .088), ("pushchair", 4.445, 2.610, .076)]
    return dict(number=str(n), buttons=0, marks=M, ribs_from=17., edge_strip=False, ac=dict(mesh_end="rear"))
SPEC = K.Spec(livery={"kqred": K.GREY1, "kqwhite": K.GREY2}, cars={f: car(f) for f, *_ in D.FORMATION}, nose=("skirt",), jamb=D.JAMB, plate_w=.24, base={"skirt": SKIRT, "roof": ROOF, "ac": (180, 176, 169), "gutter": (92, 90, 88), "roofbox": (196, 197, 198), "carrier": (150, 146, 140), "roll": (214, 216, 219)},
              fac={"skirt": (250, 250, 248), "roof": (230, 228, 224), "ac": (222, 219, 213)}, face=face, face_box=(-1.46, 1.46, .12, 3.56), face_depth=.72, bars=lambda w, h: (.5,) if w > 2 else ())
def surface(car):
    """the shell shades as one soft surface; glass, lamps and display follow the curve of the front, and the side walls stay flat right up to the cab"""
    out = np.full(car.T.shape, np.nan); M0 = car.M; car.M = np.where(np.isin(M0, ["kqwhite"]), "kqred", M0); n = K.smooth(car, SPEC, 34); car.M = M0; low = car.T[:, :, 0].max(1) < 1.02; f = np.isin(car.M, ["kqred", "kqwhite", "skirt", "roof"]) & low; out[f] = n[f]
    V = car.T.reshape(-1, 3); h = 1e-3; X = C.C.X; P = np.array([(X(y, z), X(y + h, z) - X(y - h, z), X(y, z + h) - X(y, z - h)) if x < .82 else (9, 0, 0) for x, y, z in V]); on = (np.abs(P[:, 0] - V[:, 0]).reshape(-1, 3) < .004).all(1)
    q = np.c_[-np.ones(len(V)), P[:, 1:] / (2 * h)]; q = (q / np.linalg.norm(q, axis=1, keepdims=True)).reshape(-1, 3, 3); g = on & np.isin(car.M, ["black", "cabgl", "led_o", "head", "tail", "headoff", "tailoff", "lamp", "kqred", "kqwhite"]); out[g] = q[g]
    N = np.cross(car.T[:, 1] - car.T[:, 0], car.T[:, 2] - car.T[:, 0]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); g = np.isin(car.M, ["stain", "kqred", "kqwhite"]) & (np.abs(N[:, 1]) > .9999) & (car.T[:, :, 0].max(1) > 1.01); out[g] = N[g][:, None]
    return out
SPEC.surface = surface
if __name__ == "__main__": S.run(SPEC, sys.argv)
