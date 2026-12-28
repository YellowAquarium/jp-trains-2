"""Pictures for the E131-800 (set N1).
usage: python e131_800_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e131_800_lowpoly.py. Writes OUT_DIR/full (Senseki colours), OUT_DIR/base (recolourable, as in the repo) and OUT_DIR/flat (no picture)."""
import sys, e131_textures as T, e131_800_lowpoly as D, e131_800_cab as C
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * T.SS)); R = c.B; pts = lambda q: [(-y, z) for y, z in (q.exterior.coords[:-1] if hasattr(q, "exterior") else q)]
    shade = lambda q, g: c.d.polygon(c.P(q), fill=tuple(int(v * g / 255) for v in T.WHITE) + (255,)); c.rect(-9, 0, 9, 9, T.WHITE)
    for k in (-1, 1):
        shade([(k * 1.222, C.ZB), (k * 1.252, 1.030), (k * 1.268, 1.036), (k * 1.312, 1.036), (k * 1.294, C.ZB)], 180); shade([(k * 1.222, C.ZB), (k * 1.252, 1.030), (k * 1.262, 1.030), (k * 1.236, C.ZB)], 136); shade([(k * 1.252, 1.036), (k * 1.312, 1.036), (k * 1.310, 1.023), (k * 1.249, 1.023)], 144)          # hollow at the outer corner of the band
    c.rect(-.080, 1.083, .080, 1.099, (24, 26, 30))                                                                 # slot over the coupler
    m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); d.polygon(c.P(pts(Polygon(C.C.outline).buffer(.004, join_style="mitre"))), fill=255); d.rectangle(R(-9, 0, 9, C.LEDGE - .001), fill=0)
    for y, z, _ in D.S.dots:
        for s in (-1, 1): d.polygon(c.P(pts(C.disc(s * y, z, D.S.r - .0005, 28))), fill=0)
    BK, LN, DK = (25, 27, 31, 255), (56, 59, 65, 255), (9, 10, 12, 255); GL, SMOKE, RIM = (24, 37, 43, 176), (17, 24, 31, 236), (112, 117, 125, 255)
    g = Image.new("RGBA", c.im.size, BK); d = ImageDraw.Draw(g); poly = lambda q, **k: d.polygon(c.P(q), **k); line = lambda q, col, w: d.line(c.P(q), fill=col, width=px(w), joint="curve"); box = lambda u0, z0, u1, z1, r, **k: d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(r), **k)
    ring = C.C.outline.buffer(-.042, join_style="round")
    for k, Q in zip((-1, 1), C.SIDE):                                                                                 # side panes: a black border, a dark strip along the top
        o = pts(ring.intersection(C.sbox(*((.514, 1.915, 9, 9) if k < 0 else (-9, 1.915, -.514, 9))))); poly(o, fill=(18, 21, 25, 255)); poly(pts(Q), fill=GL); poly(pts(Q.intersection(C.sbox(-9, 2.900, 9, 9))), fill=SMOKE); line(o + o[:2], (74, 78, 85, 255), .009); line([(k * .514, 1.915), (k * 1.290, 1.915)], RIM, .010)
        d.ellipse(R(k * 1.070 - .078, 3.102, k * 1.070 + .078, 3.258), fill=(36, 41, 47, 255), outline=(98, 104, 112, 255), width=px(.009)); a, b = sorted((k * .815, k * .965)); box(a, 3.135, b, 3.263, .030, fill=(12, 14, 17, 255), outline=(66, 71, 78, 255), width=px(.007))
        line([(k * .470, 1.873), (k * .470, 3.460)], (13, 14, 17, 255), .010); line([(k * .470, 1.873), (k * 1.352, 1.873)], (13, 14, 17, 255), .008)           # joints of the frame between the panes
        for z in np.arange(1.98, 3.42, .16): d.ellipse(R(k * .492 - .005, z - .005, k * .492 + .005, z + .005), fill=(70, 74, 80, 255))
    line([(-.470, 1.873), (.470, 1.873)], (13, 14, 17, 255), .008); a = [(-.416, 1.915), (.416, 1.915), (.416, 3.425), (0., 3.450), (-.416, 3.425)]; poly(a, fill=(18, 21, 25, 255)); line(a + a[:2], (74, 78, 85, 255), .009); line(a[:2], RIM, .010)
    d.rectangle(R(-.375, 2.040, .375, 3.000), fill=GL); box(-.306, 3.192, .306, 3.414, .006, fill=(19, 21, 25, 255), outline=(66, 71, 78, 255), width=px(.007))
    for a, b in ((-1.292, -.474), (-.355, .355), (.474, 1.292)): box(a, 1.180, b, 1.252, .026, fill=DK, outline=(50, 53, 59, 255), width=px(.006))               # three long hollows along the foot of the panel
    c.im.paste(g, (0, 0), m); c.ld.bitmap((0, 0), m, fill=0); c.text(-1.195, 2.110, car["set"], .085, T.INTER % "Medium", (214, 221, 226), "lm")
    u0, u1, z0, z1 = .832, 1.182, 2.072, 2.166; w = .010; col = (206, 213, 216)
    for q in ((u0, z0, u1, z0 + w), (u0, z1 - w, u1, z1), (u0, z0, u0 + w, z1), (u1 - w, z0, u1, z1)): c.rect(*q, col)
    c.text((u0 + u1) / 2, (z0 + z1) / 2, car["plate"], .074, T.INTER % "Medium", col, "mm")
CARS = {"car01_kuha_e130_800": "クハE130-801", "car02_moha_e130_800": "モハE130-801", "car03_saha_e131_800": "サハE131-801", "car04_kumoha_e131_800": "クモハE131-801"}
SPEC = T.spec(D.S, {f: T.car(f, t[-8:], "N1", plate="ID-151") for f, t in CARS.items()}, face=face)
if __name__ == "__main__": T.S.run(SPEC, sys.argv)
