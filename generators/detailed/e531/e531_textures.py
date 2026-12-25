"""Pictures for the E531 set.
usage: python e531_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e531_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base and OUT_DIR/flat (no picture). The Joban blue stays in the base
version, on its own material "blue"."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "texkit"), os.path.join(HERE, "..", "e231-1000")]
import e531_lowpoly as D
import setkit as S
from setkit import K, INTER
from texkit import SS
from PIL import Image, ImageDraw
C = D.C; STEEL = (196, 200, 205)

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    px = lambda v: max(1, round(v * c.du * SS)); R = c.B; b0, b1 = C.BLUE
    c.rect(-9, 0, 9, b0, STEEL); c.rect(-9, 1.176, 9, 1.196, (232, 235, 238)); c.rect(-9, 1.160, 9, 1.176, (112, 116, 122)); c.rect(-9, 0, 9, 1.160, (184, 188, 194)); c.rect(-9, b0 - .010, 9, b0, (150, 154, 160))      # stainless foot with its step
    c.rr(-.085, 1.115, .085, 1.140, .006, (52, 55, 60))
    for k in (-1, 1): c.poly([(k * .927, b0), (k * 2, b0), (k * 2, b1), (k * 1.332, b1)], (250, 250, 250))
    c.rect(-1.36, b1 - .012, 1.36, b1, (206, 208, 208))
    P = c.P([(-y, z) for y, z in C.PANEL]); m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(P, fill=255)
    g = Image.new("RGBA", c.im.size, (24, 26, 31, 255)); d = ImageDraw.Draw(g); LN, FR, GL = (62, 66, 74, 255), (98, 103, 111, 255), (20, 32, 38, 188)
    u0, u1, z0, z1 = -1.288, 1.288, 2.32, 3.115
    d.rounded_rectangle(R(u0, z0, u1, z1), radius=px(.03), fill=GL, outline=FR, width=px(.012)); d.rectangle(R(-.62, 2.80, 1.13, z1 - .012), fill=(16, 25, 52, 235))      # windscreen with its sun blind
    d.line(c.P([(-1.332, 2.158), (1.332, 2.158)]), fill=FR, width=px(.010)); d.line(c.P([(-1.332, 2.305), (1.332, 2.305)]), fill=LN, width=px(.008))
    d.rounded_rectangle(R(-1.24, 2.055, 1.24, 2.080), radius=px(.008), fill=(52, 56, 63, 255))
    d.rounded_rectangle(R(-.823, 3.146, .823, 3.395), radius=px(.02), fill=(17, 19, 23, 255), outline=(82, 86, 94, 255), width=px(.009))
    for q in (C.NUMBER, C.DEST): ys, zs = [p[0] for p in q], [p[1] for p in q]; d.rectangle(R(-max(ys) - .012, min(zs) - .012, -min(ys) + .012, max(zs) + .012), outline=LN, width=px(.008))
    for k in (-1, 1):
        a, b = sorted((k * .658, k * .802)); d.rounded_rectangle(R(a, 3.218, b, 3.387), radius=px(.01), outline=(96, 100, 107, 255), width=px(.008))
        d.ellipse(R(k * .955 - .068, 3.222, k * .955 + .068, 3.358), fill=(44, 47, 53, 255), outline=(124, 128, 134, 255), width=px(.012))
    d.line(P + P[:2], fill=(70, 74, 81, 255), width=px(.014), joint="curve"); c.im.paste(g, (0, 0), m); c.text(-1.24, 3.005, car["set"], .078, INTER % "Medium", (226, 230, 234), "lm")

TYPES = dict(zip(("%02d" % i for i in range(1, 16)), "E530-25 E530-25 E531-1025 E530-25 E531-25 E530-2025 E530-2025 E531-2025 E531-41 E531-25 E530-2001 E530-1001 E531-1 E531-2 E531-1001".split()))      # sets K425 and K451
def car(f):
    n = int(f[3:5]); d = dict(number=str(n), type_no=TYPES[f[3:5]], set="K425" if n <= 10 else "K451", buttons=1, ac=dict(mesh_end="rear"))
    if "kuha" in f: d.update(plates=(5.51, 14.525), ribs_from=.62, hatches=(5.49, 13.86), type_at=(9.78, 1.224), marks=[("number", 17.66 if n in (1, 10, 11) else 18.02, 2.885, .070)] + ([("wheelchair", 17.655, 2.70, .070), ("pushchair", 17.83, 2.70, .070)] if n in (1, 10, 11) else []))
    elif "saro" in f:
        d.update(plates={-1: (2.99, 16.97), 1: (3.03, 17.01)}, hatches=(2.02, 17.98), ac=dict(mesh=.42, fans=1, mesh_end="outer"), tall=3.525, type_at=(2.98, 1.27), buttons="outer", density=235, edge_strip=False,
                 marks=[q for k in (1, -1) for q in (("number", 10 - k * 5.20, 2.90, .065), ("green_car", 10 - k * 4.94, 2.84, .135), ("panel", 10 - k * 4.94, 1.20, 0))])
    else: d.update(plates=(5.08, 14.92), hatches=(5.89, 15.85), type_at=(10.0, 1.224), marks=[("number", 1.74, 2.885, .070)])
    return d
SPEC = K.Spec(livery={"blue": ("blue", (4, 88, 168))}, cars={f: car(f) for f, *_ in D.FORMATION}, nose=("cabwhite", "lowface"), shoulder_from=3.392, plate_w=.28,
              base={"cabwhite": (240, 242, 241), "lowface": STEEL, "bogie": (134, 136, 141), "equip": (108, 110, 115), "equip2": (126, 128, 133)}, fac={"cabwhite": (250, 250, 248), "lowface": (250, 250, 248), "bogie": (176, 178, 183), "equip": (160, 162, 167), "equip2": (176, 178, 183)},
              face=face, face_box=(-1.45, 1.45, .90, 3.60), face_depth=.42, bars=lambda w, h: (.18, .82) if w > 1.9 else (.5,) if h < .9 and w > 1.5 else (.22,) if w > 1.5 else ())
if __name__ == "__main__": S.run(SPEC, sys.argv)
