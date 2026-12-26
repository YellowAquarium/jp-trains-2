"""Pictures for the E233-2000 set.
usage: python e233_2000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_2000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import e233_2000_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
C = D.C
STEEL, PALE, WHITE = (200, 203, 207), (229, 232, 234), (242, 243, 242)
# numbers of set 1 of Matsudo (4gousya.net)
TYPES = "E232-2001 E232-2201 E233-2201 E233-2001 E232-2001 E233-2001 E233-2201 E232-2401 E233-2401 E233-2001".split(); SET = "1"

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; b0, b1 = C.BAND; w = C.W; LINE = (96, 100, 106)
    c.rect(-9, 0, 9, b0, STEEL); c.rect(-9, b0 - .010, 9, b0, (158, 162, 167)); c.rect(-9, 0, 9, C.Z0, PALE)
    for k in (-1, 1): c.poly([(k * w, b0), (k * 2, b0), (k * 2, 4), (k * w, 4)], WHITE)
    c.rect(-1.236, C.Z0 + .012, -.472, C.Z0 + .024, LINE); c.rect(-.484, C.Z0 + .012, -.472, b0, LINE); c.rect(-1.248, C.Z0 + .012, -1.236, b0, LINE)              # emergency door in the silver panel
    [c.rect(k * 1.19 - .004, 0, k * 1.19 + .004, C.Z0 - .045, (150, 154, 160)) for k in (-1, 1)]; [c.rect(*sorted((k * 1.19, k * 1.40))[:1], C.Z0 - .053, *sorted((k * 1.19, k * 1.40))[1:], C.Z0 - .045, (150, 154, 160)) for k in (-1, 1)]; c.rr(-.085, C.Z0 - .016, .085, C.Z0 - .002, .004, (52, 55, 60))
    F = [(-y, z) for y, z in C.C.outline.exterior.coords[:-1]]; m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); d.polygon(c.P(list(Polygon(F).buffer(.006, join_style="mitre").exterior.coords)[:-1]), fill=255)       # a little over the edge, so no light line shows along it
    d.rectangle(R(-9, 0, 9, b1), fill=0)
    for q in C.HOUSE: d.polygon(c.P([(max(-w, min(w, -y)), z) for y, z in q.exterior.coords[:-1]]), fill=255)
    g = Image.new("RGBA", c.im.size, (23, 26, 31, 255)); d = ImageDraw.Draw(g); LN, FR, GL, DK = (62, 66, 74, 255), (90, 95, 104, 255), (20, 32, 38, 188), (11, 12, 15, 255)
    box = lambda u0, z0, u1, z1, r, **k: d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(r), **k)
    d.rectangle(R(-9, 3.115, 9, 3.123), fill=LN)                                                                                       # joint between the header and the panel below
    box(-.79, 3.150, .79, 3.442, .02, fill=(15, 17, 21, 255), outline=(66, 70, 78, 255), width=px(.007)); d.rectangle(R(-.486 - .012, 3.205 - .012, .486 + .012, 3.400 + .012), outline=LN, width=px(.008))
    for k in (-1, 1): d.rectangle(R(*sorted((k * .605, k * .745))[:1], 3.195, *sorted((k * .605, k * .745))[1:], 3.385), outline=(54, 58, 65, 255), width=px(.006))
    box(-.455, 2.095, 1.236, 3.105, .045, fill=(16, 18, 22, 255), outline=FR, width=px(.010)); box(-.395, 2.125, 1.225, 3.082, .030, fill=GL, outline=(50, 54, 62, 255), width=px(.007))      # windscreen and its frame
    box(-.385, 2.900, 1.215, 3.072, .02, fill=(16, 25, 52, 235))                                                                                     # sun blind
    d.rectangle(R(-1.241, 0, -.472, 3.072), fill=(20, 23, 28, 255)); d.line(c.P([(-1.241, b1), (-1.241, 3.068), (-.478, 3.068), (-.478, b1)]), fill=DK, width=px(.014))
    d.line(c.P([(-1.228, b1), (-1.228, 3.054), (-.492, 3.054), (-.492, b1)]), fill=(74, 79, 88, 255), width=px(.006))                                                                       # emergency door
    box(-1.229, 1.840, -.488, 3.046, .02, outline=FR, width=px(.010)); box(-1.212, 2.158, -.505, 3.033, .030, fill=GL, outline=(50, 54, 62, 255), width=px(.007)); box(-1.204, 2.880, -.513, 3.025, .02, fill=(16, 25, 52, 235))
    d.rectangle(R(-1.096 - .012, 1.957 - .012, -.632 + .012, 2.085 + .012), outline=LN, width=px(.008))
    d.ellipse(R(.33, 2.025, .37, 2.065), fill=(62, 66, 74, 255)); d.rectangle(R(-.41, 1.925, 1.20, 1.932), fill=DK)
    box(-.286, 2.888, -.072, 3.035, .008, fill=(214, 226, 236, 255))                                                                          # set number: a card in the windscreen, small figures on the door
    for q in C.HOUSE:                                                                                                                     # lamp housings: glossy box, matt strip outside it
        k = -1 if q.centroid.x > 0 else 1; z0, z1 = C.LAMP; d.rectangle(R(*sorted((k * 1.10, k * w))[:1], z0, *sorted((k * 1.10, k * w))[1:], z1), fill=(38, 41, 48, 255)); d.line(c.P([(k * 1.10, z0), (k * 1.10, z1)]), fill=DK, width=px(.008))
        a, b = sorted((k * .775, k * 1.030)); box(a, z0 + .022, b, z1 - .028, .05, fill=(12, 13, 16, 255), outline=(98, 102, 110, 255), width=px(.007))
        for u, z in ((.80, z1 - .016), (1.075, z1 - .020), (1.075, z0 + .020), (.735, z0 + .020)): d.ellipse(R(k * u - .006, z - .006, k * u + .006, z + .006), fill=(96, 100, 108, 255))
    c.im.paste(g, (0, 0), m)
    c.text(-.179, 2.960, SET, .105, INTER % "SemiBold", (24, 28, 36), "mm"); c.text(-1.03, 2.222, SET, .062, INTER % "Medium", (226, 230, 234), "mm")

def car(f):
    n = int(f[3:5]); wc = lambda x: [("wheelchair", x, 2.652, .078)] if n in (2, 9) else []
    if "kuha" in f: d = dict(plates=(5.15, 14.74), ribs_from=.62, hatches=(5.97, 15.54), type_at=(9.95, 1.235), ac=dict(mesh_end="rear"), marks=[("number", 18.04, 2.83, .078), *wc(18.04)])
    else: d = dict(plates=(5.20, 14.79), hatches=(6.02, 15.60), type_at=(10.0, 1.235), ac=dict(mesh_end="front"), marks=[("number", 18.10, 2.83, .078), *wc(18.10)])
    d.update(number=str(n), type_no=TYPES[n - 1], set=SET, buttons=0); return d
SPEC = K.Spec(livery={"emerald": K.GREY1}, cars={f: car(f) for f, *_ in D.FORMATION}, nose=("cabwhite", "white", "lowface"), shoulder_from=3.34, plate_w=.28, base={"cabwhite": PALE, "white": WHITE, "lowface": STEEL, "cap": (60, 62, 68)},
              fac={"cabwhite": (250, 250, 248), "white": (250, 250, 248), "lowface": (250, 250, 248), "cap": (84, 87, 94)}, face=face, face_box=(-1.40, 1.40, .84, 3.60), face_depth=.40, bars=lambda w, h: (.36,) if w > 1.5 else (), taper=lambda x: np.where(np.asarray(x, float) < C.XW - 1e-6, 1., D.S / 1.475))
def surface(car):
    """the posts, the beam and the skirt shade as one soft surface"""
    out = np.full(car.T.shape, np.nan); n = K.smooth(car, SPEC, 40); f = np.isin(car.M, ["lowface", "cabwhite", "white", "cap"]) & (car.T[:, :, 0].max(1) < 1.0); out[f] = n[f]; return out
SPEC.surface = surface
if __name__ == "__main__": S.run(SPEC, sys.argv)
