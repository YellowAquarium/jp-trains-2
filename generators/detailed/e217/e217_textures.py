"""Pictures for the E217 set.
usage: python e217_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e217_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("texkit", "e231-1000")]
import numpy as np
from PIL import Image, ImageDraw
import setkit as S
from setkit import K, INTER
from texkit import SS
from texkit import JP
import e217_lowpoly as D
C = D.C

_mark = K.mark
def mark(c, kind, x, z, k, car):
    """one sign more: the joint between the cab cap and the body, down the side"""
    if kind == "joint": c.vline(x, (120, 124, 130), 0.010, z - k, z + k)
    elif kind == "number" and str(car["number"])[0] == "増":                              # 増1 to 増4
        c.rr(x - 1.45 * k, z - k, x + 1.45 * k, z + k, 0.012, (44, 46, 50)); c.text(x - .52 * k, z, "増", 1.15 * k, JP, K.WHITE); c.text(x + .72 * k, z, car["number"][1], 1.3 * k, INTER % "Bold", K.WHITE)
    else: _mark(c, kind, x, z, k, car)
K.mark = mark
_window = K.window
def window(c, x0, x1, z0, z1, r, *a, **k):
    """the cab side window has its own outline and a black rubber frame"""
    if not (0.68 < x1 - x0 < 0.74 and 0.5 < z1 - z0 < 0.6): return _window(c, x0, x1, z0, z1, r, *a, **k)
    w = [p[0] for p in D.CABWIN]; f = 1 if (x0 + x1) / 2 < 0 else -1; m = (min(w) + max(w)) / 2; q = [((x0 + x1) / 2 + f * (x - m), z) for x, z in D.CABWIN]
    _window(c, x0, x1, z0, z1, r, frame=False, gasket=0.036, poly=np.array(q))
K.window = window

def face(c, car):
    """seen from the front: u to the viewer's right, z up, so u = -y of the model"""
    GD, GR, HI = (128, 132, 138), (172, 176, 182), (246, 248, 250); px = lambda v: max(1, round(v * c.du * SS)); R = c.B
    for k in (-1, 1): c.vline(k * C.DOOR_Y, GD, 0.012, 1.04, 1.91)                       # gangway door below the glass
    for k in (-1, 1):
        a, b = sorted((k * .50, k * 1.6)); c.rect(a, C.STR[0][0], b, C.STR[-1][1], (244, 244, 244))
        for z in (C.STR[1][0], C.STR[2][0]): c.rect(a, z - .003, b, z + .003, (222, 222, 222))
        c.rect(a, C.STR[0][0], b, C.STR[0][0] + .008, (214, 214, 214))
    P = c.P([(-y, z) for y, z in C.GLASS])
    m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(P, fill=255)
    g = Image.new("RGBA", c.im.size, (24, 26, 31, 255)); d = ImageDraw.Draw(g); LN, FR, GL = (70, 74, 82, 255), (98, 103, 111, 255), (20, 30, 35, 188)
    for q in C.SCREENS:
        p = c.P([(-y, z) for y, z in q]); d.polygon(p, fill=GL); d.line(p + p[:2], fill=FR, width=px(.012), joint="curve")
        us = [-y for y, _ in q]; d.polygon(c.P([(-y, max(z, 3.10)) for y, z in q]), fill=(18, 26, 54, 232))      # tinted top of the windscreen
    for q in (C.NUMBER, C.DEST): ys, zs = [p[0] for p in q], [p[1] for p in q]; d.rounded_rectangle(R(-max(ys) - .02, min(zs) - .018, -min(ys) + .02, max(zs) + .018), radius=px(.015), outline=LN, width=px(.008))
    for k in (-1, 1): d.line(c.P([(k * C.DOOR_Y, 1.80), (k * C.DOOR_Y, C.DOOR_Z[1])]), fill=LN, width=px(.012))
    d.line(c.P([(-C.DOOR_Y, C.DOOR_Z[1]), (C.DOOR_Y, C.DOOR_Z[1])]), fill=LN, width=px(.012))
    d.rounded_rectangle(R(-.275, 2.215, .275, 3.145), radius=px(.10), outline=(82, 86, 94, 255), width=px(.014)); d.rounded_rectangle(R(-.215, 2.28, .215, 3.08), radius=px(.05), fill=GL, outline=(150, 154, 160, 255), width=px(.012))
    d.rounded_rectangle(R(-.345, 3.335, .345, 3.505), radius=px(.03), fill=(52, 55, 60, 255), outline=(104, 108, 115, 255), width=px(.010))
    for u in (-.225, 0, .225): d.rounded_rectangle(R(u - .094, 3.351, u + .094, 3.489), radius=px(.04), outline=(130, 134, 140, 255), width=px(.008))
    for k in (-1, 1):
        d.line(c.P([(k * .36, 2.41), (k * 1.245, 2.41)]), fill=(58, 62, 69, 255), width=px(.008))                           # joint under the windscreens
        a, b = sorted((k * .54, k * 1.08)); d.rounded_rectangle(R(a, 2.170, b, 2.195), radius=px(.008), fill=(44, 47, 54, 255), outline=(80, 84, 92, 255), width=px(.006))      # foothold
    d.rounded_rectangle(R(-.07, 2.155, .16, 2.180), radius=px(.01), fill=(60, 63, 70, 255))                                     # door handle
    d.line(P + P[:2], fill=(92, 96, 103, 255), width=px(.016), joint="curve")
    c.im.paste(g, (0, 0), m); c.text(-1.13, 2.53, car["set"], .075, INTER % "Bold", (226, 230, 234), "lm")

TYPES = dict(zip("p4 p3 p2 p1 11 10 09 08 07 06 05 04 03 02 01".split(), "E217-2026 E217-2052 E216-2052 E216-2007 E217-46 E217-46 E217-46 E216-1046 E217-2091 E217-2092 E217-46 E216-46 E217-2091 E216-2091 E216-2067".split()))      # one basic and one add-on set, KATO formation chart
def car(f):
    n = f[3:5] if f[3] != "_" else f[4:6]; add = n[0] == "p"; no = ("増" + n[1]) if add else str(int(n))
    d = dict(number=no, type_no=TYPES[n], set="Y-126" if add else "Y-46", buttons=0, ac=dict(mesh_end="front"), type_x=10.0)
    if "kuha" in f: d.update(ribs_from=2.35, ac=dict(mesh_end="rear"), hatches=(5.69, 15.83), marks=[("number", 18.42, 2.78, .08), ("wheelchair", 18.415, 2.60, .075), ("pushchair", 18.585, 2.60, .075), ("joint", .872, 1.66, .73), ("joint", .872, 3.055, .045)])
    elif "saro" in f:
        d.update(plates={-1: (2.99, 16.97), 1: (3.03, 17.01)}, hatches=(2.02, 17.98), ac=dict(mesh=0.42, fans=1, mesh_end="outer"), tall=3.525, type_at=(2.98, 1.27), buttons=0, density=235, edge_strip=False,
                 marks=[q for k in (1, -1) for q in (("number", 10 - k * 5.20, 2.90, 0.065), ("green_car", 10 - k * 4.94, 2.84, 0.135), ("panel", 10 - k * 4.94, 1.20, 0))])
    else: d.update(hatches=(5.89, 15.85), marks=[("number", 18.33, 2.78, .08)])
    return d
bars = lambda w, h: {2: (.32,), 4: (.69,)}.get(round(w * 1000) % 10, ()) if w > 1.9 else ()
taper = lambda x: 0.95 + 0.05 * np.clip(np.asarray(x, float) / 1.43, 0, 1)
SPEC = K.Spec(livery={"blue": K.GREY1, "cream": K.GREY2}, cars={f: car(f) for f, *_ in D.FORMATION}, nose=("shell",), shoulder_from=3.19, base={"shell": K.BASE["stain"]}, fac={"shell": K.FAC["stain"]},
              face=face, face_box=(-1.45, 1.45, 0.90, 3.66), face_depth=.66, taper=taper, bars=bars)
if __name__ == "__main__": S.run(SPEC, sys.argv)
