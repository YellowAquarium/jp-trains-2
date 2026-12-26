"""Pictures for the E233 family (all sub-classes but the -2000). The sets' own scripts add their numbers and colours."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit"), os.path.join(HERE, "..", "e231-1000")]
import numpy as np
import e233_lowpoly as E, e233_cab as C
import setkit as S
from setkit import K, INTER
from texkit import SS
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
DISPLAYS, PANEL, SET_AT = (), .71, (-1.10, 2.475)                                                                                          # outlines of the front displays where a set's differ from the family's
STEEL, WHITE = (200, 203, 207), (242, 243, 242)

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; b0, b1 = C.BAND
    c.rect(-9, 0, 9, b0, STEEL); c.rect(-9, b0 - .010, 9, b0, (152, 156, 161)); c.poly([(-1.16, 1.183), (-.9, 1.178), (.9, 1.178), (1.16, 1.183), (.9, 1.194), (-.9, 1.194)], (232, 235, 238)); c.poly([(-1.18, 1.166), (-1.0, 1.158), (1.0, 1.158), (1.18, 1.166), (1.0, 1.170), (-1.0, 1.170)], (150, 154, 160))
    c.rr(-.085, 1.122, .085, 1.146, .006, (52, 55, 60))                                           # slot in the lip over the coupler
    for k in (-1, 1): c.poly([(k * C.glass(b0), b0), (k * 2, b0), (k * 2, 4), (k * C.glass(3.4), 4), (k * C.glass(3.4), 3.4)], WHITE)
    F = [(-y, z) for y, z in C.C.outline.exterior.coords[:-1]]; m = Image.new("L", c.im.size, 0); d = ImageDraw.Draw(m); d.polygon(c.P(list(Polygon(F).buffer(.006, join_style="mitre").exterior.coords)[:-1]), fill=255)       # a little over the edge, so no light line shows along it
    d.rectangle(R(-9, 0, 9, b1), fill=0)
    g = Image.new("RGBA", c.im.size, (22, 24, 28, 255)); d = ImageDraw.Draw(g); LN, FR, GL = (58, 62, 70, 255), (92, 97, 106, 255), (20, 32, 38, 188)
    q = c.P(list(C.SCREEN.exterior.coords)[:-1]); d.polygon(q, fill=GL); w = lambda z: C.glass(z) - .022
    d.polygon(c.P([(-.55, 2.88), (w(2.88) - .02, 2.88), (w(3.12) - .02, 3.12), (-.55, 3.12)]), fill=(16, 25, 52, 235))                                                                                   # windscreen, its sun blind down
    d.line(q + q[:2], fill=FR, width=px(.010), joint="curve"); d.line(c.P([(-w(2.105), 2.105), (w(2.105), 2.105)]), fill=FR, width=px(.012)); d.line(c.P([(-w(2.085), 2.085), (w(2.085), 2.085)]), fill=(12, 13, 16, 255), width=px(.010))
    d.rounded_rectangle(R(-1.125, 1.985, 1.125, 2.012), radius=px(.008), fill=(50, 54, 61, 255)); d.ellipse(R(.36, 2.045, .40, 2.085), fill=(60, 64, 72, 255))
    d.rounded_rectangle(R(-PANEL, 3.150, PANEL, 3.470), radius=px(.02), fill=(16, 18, 22, 255), outline=(66, 70, 78, 255), width=px(.007))
    for q in DISPLAYS or (C.NUMBER, C.DEST): ys, zs = [p[0] for p in q], [p[1] for p in q]; d.rectangle(R(-max(ys) - .012, min(zs) - .012, -min(ys) + .012, max(zs) + .012), outline=LN, width=px(.008))
    for k in (-1, 1): d.ellipse(R(k * .947 - .074, 3.255, k * .947 + .074, 3.403), fill=(44, 47, 53, 255), outline=(116, 120, 127, 255), width=px(.010))
    c.text(*SET_AT, car["set"], .085, INTER % "Medium", (226, 230, 234), "lm", im=g) if "im" in c.text.__code__.co_varnames else None
    c.im.paste(g, (0, 0), m)
    if "im" not in c.text.__code__.co_varnames: c.text(*SET_AT, car["set"], .085, INTER % "Medium", (226, 230, 234), "lm")

SIGN, PITCH = .078, .178                                   # half width of the square signs beside the last door, and from one centre to the next: a gap of 2 cm
def signs(x, pushchair=False, z=2.822):
    """wheelchair sign under the car number, with the pushchair sign beside it on the window's side. z: middle of the car number"""
    return [("wheelchair", x, z - PITCH, SIGN)] + ([("pushchair", x + PITCH, z - PITCH, SIGN)] if pushchair else [])

def car(f, n, type_no, set_, marks=(), buttons=0, **k):
    """n: car number shown inside the windows' line; x of the marks from the front of the car"""
    if "kuha" in f: d = dict(plates=(5.53, 14.70), ribs_from=.62, hatches=(5.43, 15.50), type_at=(9.755, 1.235), ac=dict(mesh_end="rear"), marks=[("number", 18.02, 2.822, SIGN), *marks])
    else: d = dict(plates=(5.08, 14.97), hatches=(5.92, 15.80), type_at=(10.0, 1.235), ac=dict(mesh_end="front"), marks=[("number", 18.27, 2.822, SIGN), *marks])
    d.update(number=str(n), type_no=type_no, set=set_, buttons=buttons, **k); return d
def surface(car, sp):
    """the lip, the corner recesses and the skirt shade as one soft surface"""
    out = np.full(car.T.shape, np.nan); n = K.smooth(car, sp, 62); f = np.isin(car.M, ["lowface", "cabwhite", "white", "cap"]) & (car.T[:, :, 0].max(1) < 1.0); out[f] = n[f]; return out
def spec(livery, cars, displays=None, panel=.71, set_at=(-1.10, 2.475), **k):
    """panel: half width of the glazed panel round the front displays; set_at: where the set number stands in the windscreen"""
    global DISPLAYS, PANEL, SET_AT
    DISPLAYS, PANEL, SET_AT = tuple(v for q, v in (displays or {}).items() if q != "tail"), panel, set_at
    p = K.Spec(livery=livery, cars=cars, nose=("cabwhite", "white", "lowface"), shoulder_from=3.34, plate_w=.28, base={"cabwhite": (242, 243, 242), "white": (242, 243, 242), "lowface": STEEL, "cap": (60, 62, 68)},
                  fac={"cabwhite": (250, 250, 248), "white": (250, 250, 248), "lowface": (250, 250, 248), "cap": (84, 87, 94)}, face=face, face_box=(-1.45, 1.45, .90, 3.60), face_depth=.42, bars=lambda w, h: (.35,) if w > 1.9 else (.5,) if w > 1.5 else (), **k)
    p.surface = lambda car: surface(car, p); return p
