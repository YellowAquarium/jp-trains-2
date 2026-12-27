"""Pictures for the Odakyu 4000 set.
usage: python odakyu_4000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from odakyu_4000_lowpoly.py. Writes OUT_DIR/full (the blue kept, as in the repo), OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import odakyu_4000_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS, SEAM, HI, SHADE, DARK
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
C = D.C
POST, CHIN, ROOF, INK, BLUE = (212, 213, 210), (190, 191, 189), (184, 186, 188), (38, 104, 176), (30, 125, 195)
# set 4053: car 1 to car 10 (4gousya.net)
NUMBERS = "4553 4503 4403 4453 4353 4303 4203 4103 4003 4053".split()

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; w = C.W; LINE = (92, 95, 98); f, t = C.FOLD, C.TOPB
    c.rect(-9, 0, 9, f, CHIN); c.rect(-9, f - .008, 9, f, (222, 223, 221))
    for k in (-1, 1): c.poly([(k * C.low_w(C.ZB), 0), (k * C.low_w(C.ZB), C.ZB), (k * w, f), (k * w, 4), (k * 2, 4), (k * 2, 0)], POST)
    # the skirt: two seams and the lid of the locker on the viewer's right with its four catches
    S_ = (204, 206, 209); c.rect(-9, 0, 9, .938, S_)
    for u in (-.447, .447): c.rect(u - .004, 0, u + .004, .548, (140, 144, 149)); c.rect(u + .004, 0, u + .012, .548, (222, 224, 226))
    c.rr(.765, .567, 1.098, .846, .012, (208, 210, 213), line=(140, 144, 149), lw=.007)
    for u in (.835, 1.030):
        for z in (.567, .846): c.rr(u - .018, z - .028, u + .018, z + .028, .005, (188, 191, 195), line=(128, 132, 137), lw=.006)
    c.poly([(-1.268, 1.066), (-1.258, 1.066 + .02), (-.508, 1.088), (-.508, 1.066)], (222, 224, 224)); c.rect(-1.262, 1.088, -.508, 1.098, LINE); c.rect(-1.262, 1.056, -.508, 1.064, (150, 152, 151))     # sill of the emergency door
    c.poly([(-.520, 1.09), (-.508, 1.09), (-.508, f), (-.520, f)], LINE)
    F = [(-y, z) for y, z in C.C.outline.exterior.coords[:-1]]; m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); d.polygon(c.P(list(Polygon(F).buffer(.006, join_style="mitre").exterior.coords)[:-1]), fill=255)       # a little over the edge, so no light line shows along it
    d.rectangle(R(-9, 0, 9, t - .004), fill=0)
    for q in C.HOUSE: d.polygon(c.P([(-y, z) for y, z in q.buffer(.004).exterior.coords[:-1]]), fill=255)
    g = Image.new("RGBA", c.im.size, (23, 25, 29, 255)); d = ImageDraw.Draw(g); LN, FR, GL, DK, SILL = (60, 64, 71, 255), (84, 88, 96, 255), (20, 32, 38, 176), (10, 11, 13, 255), (196, 200, 204, 255)
    box = lambda u0, z0, u1, z1, r, **k: d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(r), **k)
    poly = lambda P, **k: d.polygon(c.P(P), **k)
    # windscreen with its frame and sun blind, the display above it
    box(-.455, 2.080, 1.232, 3.355, .02, outline=LN, width=px(.007)); box(-.425, 2.100, 1.212, 3.045, .025, fill=GL, outline=(48, 52, 60, 255), width=px(.007))
    box(-.405, 2.900, 1.195, 3.030, .012, fill=(190, 200, 202, 92)); d.rectangle(R(-.405, 2.878, 1.195, 2.900), fill=(206, 214, 214, 130))
    d.rectangle(R(-.336 - .014, 3.072 - .014, .957 + .014, 3.325 + .014), outline=LN, width=px(.008))
    # emergency door, its window and its outline
    d.line(c.P([(-.516, t), (-.516, 3.42)]), fill=DK, width=px(.018)); d.line(c.P([(-.500, t), (-.500, 3.42)]), fill=(78, 83, 91, 255), width=px(.006)); d.line(c.P([(-1.243, t), (-1.243, 3.36)]), fill=DK, width=px(.010))
    P = [(-1.182, 2.095), (-1.180, 3.262), (-.582, 3.308), (-.582, 2.095)]; Q = [(-1.206, 2.070), (-1.204, 3.284), (-.558, 3.332), (-.558, 2.070)]
    d.line(c.P(Q + Q[:2]), fill=FR, width=px(.009)); poly(P, fill=GL); poly([(-1.182, 2.900), (-1.180, 3.262), (-.582, 3.308), (-.582, 2.900)], fill=(24, 28, 33, 236)); d.line(c.P(P + P[:2]), fill=(48, 52, 60, 255), width=px(.007))
    for a, b in ((-1.212, -.560), (-.470, 1.240)): d.rectangle(R(a, 2.056, b, 2.074), fill=SILL); d.rectangle(R(a, 2.048, b, 2.056), fill=DK)
    d.ellipse(R(.635, 2.018, .665, 2.048), fill=(150, 146, 138, 255))
    # lamp housings: glossy cover, a ring round each lamp
    for q in C.HOUSE:
        k = 1 if q.centroid.x < 0 else -1; L = [(-y, z) for y, z in q.buffer(-.006).exterior.coords]; d.line(c.P(L), fill=(70, 75, 83, 255), width=px(.007))
        for u, z, r in ((.997, 1.419, .064), (.853, 1.391, .064)): d.ellipse(R(k * u - r, z - r, k * u + r, z + r), fill=(38, 41, 47, 255), outline=(88, 93, 101, 255), width=px(.007))
        for u, z in ((1.120, 1.505), (.905, 1.518), (1.115, 1.320), (.700, 1.318)): d.ellipse(R(k * u - .006, z - .006, k * u + .006, z + .006), fill=(92, 96, 104, 255))
    c.im.paste(g, (0, 0), m)
    # the emergency door's outline runs down through the blue as shading only
    for u in (-.514, -1.243): c.d.rectangle(R(u - .005, f, u + .005, t), fill=(70, 70, 70, 255)); c.ld.rectangle(R(u - .005, f, u + .005, t), fill=255)
    c.text(-.885, 1.853, car["front_no"], .116, INTER % "Bold", (236, 238, 238), "mm", bold=2)

# --- small things on the sides
def plate_no(c, x, z, k, car): c.rr(x - k, z - k, x + k, z + k, .008, (246, 247, 247), line=(150, 154, 160), lw=.006); c.text(x, z, car["number"], 1.15 * k, INTER % "SemiBold", (40, 42, 46))
def body_no(c, x, z, k, car): c.text(x, z, car["body_no"], k, INTER % "SemiBold", INK)
def grille(c, x, z, k, car):
    c.rr(x - .118, z - .082, x + .118, z + .082, .02, (216, 219, 222), line=(140, 144, 150), lw=.007); c.rr(x - .085, z - .052, x + .085, z + .052, .008, (184, 188, 193))
    for u in np.arange(-.07, .08, .02): c.rect(x + u - .004, z - .046, x + u + .004, z + .046, (158, 162, 168))
def cover(c, x, z, k, car): c.rr(x - .108, z - .124, x + .108, z + .124, .008, (206, 209, 213), line=(116, 120, 126), lw=.008); c.poly([(x - .022, z - .050), (x + .022, z - .050), (x, z - .088)], (196, 58, 52))
def door_lamp(c, x, z, k, car): c.rr(x - .026, z - .070, x + .026, z + .070, .025, (112, 24, 26), line=(70, 20, 22), lw=.008); c.rect(x - .012, z - .02, x - .002, z + .045, (196, 90, 88))
def dome(c, x, z, k, car): c.disc(x, z, .038, (44, 46, 50), (24, 25, 28), .008); c.disc(x - .010, z + .012, .009, (128, 134, 140))
def priority(c, x, z, k, car):
    c.rr(x - k, z - k, x + k, z + k, .010, (44, 58, 150)); c.disc(x - .1 * k, z + .52 * k, .17 * k, (248, 248, 248)); c.line(x - .16 * k, z + .30 * k, x - .10 * k, z - .22 * k, (248,) * 3, .22 * k); c.line(x - .10 * k, z - .22 * k, x + .42 * k, z - .22 * k, (248,) * 3, .20 * k); c.line(x + .40 * k, z - .22 * k, x + .40 * k, z - .66 * k, (248,) * 3, .18 * k)

_doorway, _crewdoor = K.Painter.doorway, K.Painter.crewdoor
PLATE = (158, 166, 174)
def doorway(s, c, way, wins, z0, h, livs, U):
    """the leaves as the kit draws them, then the bare frame round them with its thin outline, and the sill plate"""
    w = h - s.sp.jamb; top = 2.969; _doorway(s, c, way, wins, z0, h, livs, U)
    for k in (-1, 1): c.rect(k * w, z0, k * h, top + .06, (212, 215, 219)); c.vline(k * (h - .004), SEAM, .008, z0, top + .056); c.vline(k * (w + .012), HI, .014, 1.12, top); c.vline(k * (w + .002), (112, 116, 122), .008, 1.10, top)
    c.rect(-h, top, h, top + .056, (178, 185, 192)); c.hline(top + .056, SEAM, .008); c.hline(top + .046, HI, .010)
    c.rect(-h, 1.018, h, 1.080, PLATE); c.hline(1.016, SEAM, .008); c.hline(1.074, (222, 226, 230), .010)
def crewdoor(s, c, way, wins, z0, h, livs, U):
    w = h - s.sp.jamb; top = 2.969; B = s.sp.base["leaf"]
    c.rect(-h, z0, h, top + .06, (206, 209, 213)); c.rect(-w, 1.08, w, top, B)
    for k in (-1, 1): c.vline(k * (h - .004), SEAM, .008, z0, top + .056); c.rect(k * w, 1.10, k * (w + .030), top, (118, 122, 128)); c.rect(k * (w + .034), 1.10, k * (w + .050), top, HI)
    c.rect(-h, top, h, top + .056, (178, 185, 192)); c.hline(top + .056, SEAM, .008); c.rect(-h, 1.018, h, 1.112, PLATE); c.hline(1.016, SEAM, .008); c.hline(1.106, (222, 226, 230), .010)
    for tri, *_ in livs:
        for t in tri: P = c.P([(U(x), z) for x, z in t]); c.d.polygon(P, fill=(255,) * 4, outline=(255,) * 4); c.ld.polygon(P, fill=255, outline=255)
    for u0, u1, w0, w1, r, P in wins: K.window(c, u0, u1, w0, w1, r, poly=P)
    e = getattr(s, "hinge", 1); c.disc(e * (w - .10), 1.925, .030, (186, 190, 194), (96, 100, 106), .007); c.rr(e * (w - .13) - .055, 1.822, e * (w - .13) + .055, 1.846, .010, (238, 240, 242), line=(110, 114, 120), lw=.006)
    c.rr(-.15, 1.165, .15, 1.240, .010, (150, 154, 160), line=(96, 100, 106), lw=.008); c.rect(-.13, 1.182, .13, 1.196, (70, 73, 78)); c.rect(-.13, 1.210, .13, 1.224, (70, 73, 78)); c.rect(-9, z0, 9, z0 + .02, SHADE)
_gaps = K.Painter.gaps
def gaps(livs, z0, z1): return _gaps(livs, z0, min(z1, 3.025))         # the wall above the doors is one smooth sheet, without joints beside the doorways
K.Painter.doorway, K.Painter.crewdoor, K.Painter.lines, K.Painter.gaps = doorway, crewdoor, (1.824, 2.985), staticmethod(gaps)

def car(f):
    n = int(f[3:5]); cab = "kuha" in f; o = 9.95 if cab else 10.02; sg = [(plate_no, 19.44, 2.79, .062), (priority, 18.43, 2.79, .070)] if cab else [(plate_no, 19.50, 2.79, .062), (plate_no, .50, 2.79, .062), (priority, 18.49, 2.79, .070)]
    M = [*sg, (body_no, o + .10, 1.248, .085), (door_lamp, o - .71, 3.092, .07), (dome, o + .68, 3.085, .04)] + [(grille, o + q, 3.120, .1) for q in (-4.80, 4.80)] + [(cover, o + q, 1.306, .12) for q in (-3.99, 5.59)]
    if cab: M += [("wheelchair", 4.070, 2.826, .077), ("pushchair", 4.070, 2.640, .077)]
    d = dict(number=str(n), body_no=NUMBERS[n - 1], front_no=NUMBERS[n - 1], buttons=0, marks=M, ribs_from=1.45 if cab else .25, edge_strip=False, ac=dict(mesh_end="rear" if cab else "front")); return d
SPEC = K.Spec(livery={"iblue": K.GREY1}, cars={f: car(f) for f, *_ in D.FORMATION}, nose=("white", "lowface", "skirt"), jamb=.072, plate_w=.24, base={"white": POST, "cap": BLUE, "lowface": CHIN, "skirt": (204, 206, 209), "roof": ROOF, "ac": (182, 183, 184), "gutter": (166, 168, 170), "roofbox": (178, 180, 181), "carrier": (186, 188, 190)},
              fac={"cap": BLUE, "white": (250, 250, 248), "lowface": (250, 250, 248), "skirt": (250, 250, 248), "roof": (226, 228, 230)}, face=face, face_box=(-1.46, 1.46, .10, 3.62), face_depth=.47, bars=lambda w, h: (.36,) if w > 1.5 else ())
def surface(car):
    """the corner posts, the chin and the cap shade as one soft surface, and so do the skirt's rounded lower edges; the fold of the skirt stays crisp"""
    out = np.full(car.T.shape, np.nan); M0 = car.M; car.M = np.where(np.isin(M0, ["cap", "iblue"]), "white", M0); n = K.smooth(car, SPEC, 34); car.M = M0; f = np.isin(car.M, ["lowface", "white", "iblue", "cap", "skirt", "roof"]) & (car.T[:, :, 0].max(1) < 1.45); out[f] = n[f]
    V = car.T.reshape(-1, 3); h = 1e-3; P = np.array([(C.C.X(y, z), C.C.X(y + h, z) - C.C.X(y - h, z), C.C.X(y, z + h) - C.C.X(y, z - h)) if x < .5 else (9, 0, 0) for x, y, z in V]); on = (np.abs(P[:, 0] - V[:, 0]).reshape(-1, 3) < .004).all(1)
    q = np.c_[-np.ones(len(V)), P[:, 1:] / (2 * h)]; q = (q / np.linalg.norm(q, axis=1, keepdims=True)).reshape(-1, 3, 3); g = on & np.isin(car.M, ["black", "cabgl", "led_o", "head", "tail", "headoff", "tailoff"]); out[g] = q[g]          # glass, lamps and display follow the curve of the front
    N = np.cross(car.T[:, 1] - car.T[:, 0], car.T[:, 2] - car.T[:, 0]); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); g = (car.M == "stain") & (np.abs(N[:, 1]) > .9999); out[g] = N[g][:, None]          # the side walls are flat right up to the cab
    return out
SPEC.surface = surface;
if __name__ == "__main__": S.run(SPEC, sys.argv)
