"""Pictures for the E131-1000 (set T1).
usage: python e131_1000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e131_1000_lowpoly.py. Writes OUT_DIR/full (Tsurumi colours), OUT_DIR/base (recolourable, as in the repo) and OUT_DIR/flat (no picture)."""
import sys, e131_1000_lowpoly as D, e131_textures as T, e131_1000_cab as C
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * T.SS)); R = c.B; pts = lambda q: [(-y, z) for y, z in (q.exterior.coords[:-1] if hasattr(q, "exterior") else q)]
    def shade(q, g): c.d.polygon(c.P(q), fill=(g, g, g, 255)); c.ld.polygon(c.P(q), fill=255)                          # darker places on the blue
    for k in (-1, 1): shade([(k * 1.190, C.ZB), (k * 1.196, 1.012), (k * 1.302, 1.020), (k * 1.290, C.ZB)], 172); shade([(k * 1.190, C.ZB), (k * 1.196, 1.012), (k * 1.208, 1.012), (k * 1.204, C.ZB)], 126); shade([(k * 1.196, 1.018), (k * 1.302, 1.024), (k * 1.302, 1.010), (k * 1.194, 1.004)], 136)          # hollow at the outer corner of the block
    m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); d.polygon(c.P(pts(Polygon(C.C.outline).buffer(.004, join_style="mitre"))), fill=255); d.rectangle(R(-9, 0, 9, C.LEDGE - .001), fill=0); d.rectangle(R(-C.GAP + .001, 1.0, C.GAP - .001, C.LEDGE + .01), fill=255)
    for y, z, _ in D.S.dots:
        for s in (-1, 1): d.polygon(c.P(pts(C.disc(s * y, z, D.S.r - .0005, 28))), fill=0)
    BK, DK, JOINT, RIM = (25, 27, 31, 255), (9, 10, 12, 255), (12, 13, 16, 255), (98, 103, 112, 255); GL, SMOKE = (24, 37, 43, 176), (17, 24, 31, 236)
    g = Image.new("RGBA", c.im.size, BK); d = ImageDraw.Draw(g); poly = lambda q, **k: d.polygon(c.P(q), **k); line = lambda q, col, w: d.line(c.P(q), fill=col, width=px(w), joint="curve"); box = lambda u0, z0, u1, z1, r, **k: d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(r), **k)
    ring, pane = C.C.outline.buffer(-.016, join_style="round"), C.C.outline.buffer(-.056, join_style="round")
    for k, Q in zip((-1, 1), C.SCREENS):
        part = lambda q, u, z: pts(q.intersection(C.sbox(*((u, z, 9, 9) if k < 0 else (-9, z, -u, 9)))))
        o = part(ring, .386, 1.870); poly(o, fill=(46, 48, 55, 255)); line(o + o[:2], (84, 88, 97, 255), .009)                      # frame of the windscreen, with its screws
        o = part(pane, .434, 1.928); poly(o, fill=(15, 18, 22, 255)); poly(pts(Q), fill=GL); poly(pts(Q.intersection(C.sbox(-9, 2.990, 9, 9))), fill=SMOKE); line(o + o[:2], RIM, .009); line([(k * .434, 1.928), (k * 1.244, 1.928)], (132, 136, 146, 255), .010)
        for z in np.arange(1.96, 3.42, .155): d.ellipse(R(k * .409 - .005, z - .005, k * .409 + .005, z + .005), fill=(104, 108, 116, 255))
        for z in np.arange(1.96, 3.05, .155): d.ellipse(R(k * 1.264 - .005, z - .005, k * 1.264 + .005, z + .005), fill=(104, 108, 116, 255))
        for u in np.arange(.50, 1.22, .175): d.ellipse(R(k * u - .005, 1.894, k * u + .005, 1.904), fill=(104, 108, 116, 255))
        d.ellipse(R(k * .996 - .078, 3.102, k * .996 + .078, 3.258), fill=(36, 41, 47, 255), outline=(98, 104, 112, 255), width=px(.009)); a, b = sorted((k * .731, k * .881)); box(a, 3.130, b, 3.258, .030, fill=(12, 14, 17, 255), outline=(66, 71, 78, 255), width=px(.007))
        a, b = sorted((k * .428, k * 1.236)); box(a, 1.182, b, 1.256, .026, fill=DK, outline=(50, 53, 59, 255), width=px(.006))
        line([(k * .381, 1.10), (k * .381, 3.47)], JOINT, .010); line([(k * .286, 1.24), (k * .286, 2.94)], (18, 20, 23, 255), .007)
    box(-.356, 3.168, .356, 3.484, .010, fill=(30, 32, 37, 255), outline=(78, 82, 90, 255), width=px(.009)); box(-.316, 3.206, .316, 3.448, .006, fill=(19, 21, 25, 255), outline=(118, 122, 131, 255), width=px(.010)); line([(-.381, 3.134), (.381, 3.134)], (6, 7, 8, 255), .012); line([(-.381, 3.124), (.381, 3.124)], (58, 61, 67, 255), .005)
    h = pts(C.HOLE); line(h + h[:2], (50, 53, 59, 255), .008); box(-.166, 2.096, .166, 2.922, .086, fill=(28, 30, 34, 255)); box(-.143, 2.119, .143, 2.899, .070, fill=(26, 38, 45, 168), outline=(120, 125, 133, 255), width=px(.009))
    c.im.paste(g, (0, 0), m); c.ld.bitmap((0, 0), m, fill=0); c.text(-1.122, 2.110, car["set"], .085, T.INTER % "Medium", (214, 221, 226), "lm")
CARS = {"car01_kumoha_e131_1000": ("E131-1001", 1, True), "car02_moha_e131_1000": ("E131-1001", 2, True), "car03_kuha_e130_1000": ("E130-1001", 3, True)}
def marks(f, n):
    """car number, wheelchair and pushchair signs; on the middle car the number stands at one end and the signs at the other"""
    w, p = T.SIGN, .166
    if "ku" in f.split("_")[1]: return [("number", 17.800, 2.824, w), ("wheelchair", 17.800, 2.655, w), ("pushchair", 17.966, 2.655, w)]
    return [("number", 18.010, 2.800, w), ("wheelchair", 1.980, 2.800, w), ("pushchair", 1.814, 2.800, w)]
def car(f, type_no, n, frame):
    d = T.car(f, type_no, "T1", signs=False, frame=frame and "ku" in f.split("_")[1], number=str(n), type_at=(9.74 if "ku" in f.split("_")[1] else 10.0, 1.235)); H = {-1: (5.55, 13.785), 1: (5.55, 15.52)} if "ku" in f.split("_")[1] else {-1: (4.374, 14.008), 1: (5.992, 15.626)}
    for s, q in d["side_marks"].items(): q[:] = [m for m in q if m[0] is not T.hatch] + [(T.hatch, x, 1.25, .1) for x in H[s]] + marks(f, n)
    return d
SPEC = T.spec(D.S, {f: car(f, *a) for f, a in CARS.items()}, face=face)
if __name__ == "__main__": T.S.run(SPEC, sys.argv)
