"""Pictures for the E231-800 set: what the texture kit can't read from the model itself.
usage: python e231_800_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e231_800_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texkit"))
import setkit as S
from setkit import K, SS, INTER, Image, ImageDraw
import numpy as np
import e231_800_lowpoly as G

EDGES = ((1.225, 214), (1.50, 206), (1.565, 232))      # height and shade of the thin lines along the band's edges
def set_number(c, car): c.text(-1.165, 2.225, car["set"], 0.062, INTER % "Medium", (226, 230, 232), "lm")      # in the gangway door window

def face(c, car):
    """E231-800 front, seen from the front: u to the viewer's right, z up. The gangway door is on the viewer's left."""
    GR, GD, HI = (150, 154, 160), (112, 116, 122), (232, 235, 239)
    for z, k in EDGES: c.rect(-1.31, z - 0.004, 1.31, z + 0.004, (k,) * 3)     # edges of the band
    c.hline(1.094, GD, 0.012); c.hline(1.108, HI, 0.010); c.hline(0.925, GR, 0.010)
    P = c.P([(-y, z) for y, z in G.BLACK]); w = lambda v: max(1, round(v * c.du * SS))
    for v, k in ((0.034, GR), (0.022, (70, 73, 78))): c.d.line(P + P[:2], fill=k + (255,), width=w(v), joint="curve")      # rubber round the black panel
    for k in (-1, 1): c.rr(k * 0.605, 1.235, k * 1.245, 1.545, 0.05, (60, 63, 68)); c.rr(k * 0.612, 1.242, k * 1.238, 1.538, 0.045, (20, 21, 24)); c.unlivery(k * 0.605, 1.235, k * 1.245, 1.545)
    m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(P, fill=255)
    g = Image.new("RGBA", c.im.size, (26, 29, 36, 255)); d = ImageDraw.Draw(g); R = c.B; LN = (62, 65, 71, 255)
    gl, FR = (20, 30, 35, 188), (96, 101, 109, 255)
    top = [(u, z) for u, z in ((-y, z) for y, z in G.section(G.SM, 0.125, 1.15)) if z > 2.9]                          # upper edge of the glazing
    def pane(u0, u1, z0, z1=None):
        """One sheet of glass in its thin frame; without z1 it runs up to the arched top edge."""
        us = np.linspace(u0, u1, 24); f = lambda u: z1 if z1 else float(np.interp(abs(u), [-a for a, _ in top[::-1]][::1], [q for _, q in top[::-1]])) if abs(u) <= max(-a for a, _ in top) else top[0][1]
        Q = [(u0, z0)] + [(u, f(u)) for u in us] + [(u1, z0)]; d.polygon(c.P(Q), fill=(13, 15, 21, 255)); d.line(c.P(Q + Q[:2]), fill=FR, width=w(0.012), joint="curve")
    pane(-1.235, -0.585, 3.045); pane(-1.235, -0.595, 2.125, 3.005); pane(-0.515, 1.262, 2.105)                       # over the gangway door, in the door, windscreen
    d.rounded_rectangle(R(-1.21, 2.15, -0.62, 2.96), radius=w(0.05), fill=gl); d.rounded_rectangle(R(-0.50, 2.13, 1.24, 2.99), radius=w(0.06), fill=gl)
    d.rectangle(R(-0.50, 2.90, 1.24, 2.99), fill=(20, 32, 78, 225)); d.rectangle(R(-0.50, 2.99, 1.255, 3.04), fill=(17, 25, 56, 255))      # blue sun band over the windscreen
    d.line(c.P([(-1.262, 1.77), (-1.262, 3.025), (-0.548, 3.025)]), fill=LN, width=w(0.009))                          # gangway door
    d.line(c.P([(-0.548, 1.77), (-0.548, 3.50)]), fill=FR, width=w(0.011))
    d.rounded_rectangle(R(-0.47, 3.08, 0.43, 3.395), radius=w(0.03), outline=LN, width=w(0.008)); d.rounded_rectangle(R(-1.095, 3.105, -0.625, 3.355), radius=w(0.03), outline=LN, width=w(0.008))      # display windows
    for a, b in ((-1.19, -0.63), (-0.50, 1.20)): d.rounded_rectangle(R(a, 1.955, b, 1.985), radius=w(0.01), fill=(44, 48, 56, 255), outline=(66, 70, 78, 255), width=w(0.005))    # grab rails under the glass
    d.rounded_rectangle(R(-0.66, 1.83, -0.61, 1.93), radius=w(0.01), fill=(120, 124, 130, 255))                       # door handle
    c.im.paste(g, (0, 0), m)
    set_number(c, car)

# numbers of set K1, 4gousya.net
TYPES = "E231-801 E231-801 E230-801 E231-801 E231-802 E230-802 E231-802 E231-803 E230-803 E230-801".split()
NAMES = "car01_kuha_e231_800 car02_moha_e231_800 car03_moha_e230_800 car04_saha_e231_800 car05_moha_e231_800 car06_moha_e230_800 car07_saha_e231_800 car08_moha_e231_800 car09_moha_e230_800 car10_kuha_e230_800".split()
def car(n):
    cab = n in (1, 10); x = 18.33 if cab else 18.39
    d = dict(number=str(n), type_no=TYPES[n - 1], set="K1", type_x=9.85 if cab else 9.95, buttons=0, plates=G.PLATES[cab],
             ac=dict(mesh_end="rear" if cab else "front"), marks=[("number", x, 2.78, 0.075)], ribs_from=0.55 if cab else 0.25)
    if n in (2, 9): d["marks"] += [("pushchair", x - 0.085, 2.60, 0.075), ("wheelchair", x + 0.085, 2.60, 0.075)]     # wheelchair spaces, cars 2 and 9
    h = (4.40, 13.97) if cab else (4.15, 14.10)                                 # service hatches, under the left end of the window on either side
    d["side_marks"] = {-1: [("hatch", q, 1.255, 0.12) for q in h], 1: [("hatch", q, 1.255, 0.12) for q in ((5.98, 15.86) if cab else (5.90, 15.85))]}
    return d
SPEC = K.Spec(livery={"sky": K.GREY1, "navy": K.GREY2}, cars={f: car(i + 1) for i, f in enumerate(NAMES)}, nose=("shell",), base={"shell": K.BASE["stain"]}, fac={"shell": K.FAC["stain"]},
              face=face, face_box=(-1.42, 1.42, 0.86, 3.66), face_depth=0.30, bars=lambda w, h: (0.36,) if w > 1.7 else ())
if __name__ == "__main__": S.run(SPEC, sys.argv)
