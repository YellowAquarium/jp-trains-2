"""The drawn front shared by the 209-2100 and 209-3000. Seen from the front: u to the viewer's right, z up, so u = -y of the model."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", d) for d in ("texkit", "e231-800")]
import numpy as np
from PIL import Image, ImageDraw
import setkit as S
from setkit import K, INTER
from texkit import SS
import e209_narrow as N
G = N.G

def set_number(c, car): pass                          # each set's own card in the windscreen
def face(c, car):
    GR, GD, HI = (178, 182, 188), (146, 150, 156), (250, 251, 252); px = lambda v: max(1, round(v * c.du * SS))
    c.hline(1.094, GD, 0.012); c.hline(1.108, HI, 0.010); c.hline(1.022, GR, 0.012); c.hline(0.925, GR, 0.010)      # steps of the lower lip
    c.rr(-0.075, 1.040, 0.075, 1.060, 0.006, (70, 74, 80))
    P = c.P([(-y, z) for y, z in N.BLACK]); c.d.line(P + P[:2], fill=(120, 124, 130, 255), width=px(0.020), joint="curve")      # rubber round the black panel
    m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(P, fill=255)
    g = Image.new("RGBA", c.im.size, (26, 28, 33, 255)); d = ImageDraw.Draw(g); R = c.B; LN = (66, 70, 77, 255); gl = (20, 30, 35, 188)
    top = [(-y, z) for y, z in G.section(G.SM, 0.180, 1.0) if z > 2.9 and y < 1.212]; Q = [(-1.212, 2.175), (-1.212, top[0][1])] + top; Q += [(-u, z) for u, z in Q[::-1]]
    d.polygon(c.P(Q), fill=(13, 15, 20, 255)); d.line(c.P(Q + Q[:2]), fill=(92, 97, 105, 255), width=px(0.012), joint="curve")      # one sheet of glass up to the arched edge
    d.rectangle(R(-1.200, 2.187, 1.200, 3.08), fill=gl); d.rectangle(R(-1.200, 2.985, 1.200, 3.08), fill=(20, 32, 78, 225)); d.rectangle(R(-1.200, 3.08, 1.200, 3.10), fill=(17, 25, 56, 255))
    for q in (N.DEST, N.NUMBER) + ((N.EXTRA,) if N.HAS_EXTRA else ()):
        ys, zs = [p[0] for p in q], [p[1] for p in q]; d.rounded_rectangle(R(-max(ys) - 0.025, min(zs) - 0.02, -min(ys) + 0.025, max(zs) + 0.02), radius=px(0.02), outline=LN, width=px(0.009))
    d.rounded_rectangle(R(-1.215, 1.962, 1.215, 1.984), radius=px(0.008), fill=(40, 43, 50, 255), outline=(70, 74, 82, 255), width=px(0.005))      # ledge under the glass
    d.ellipse(R(0.44 - 0.018, 2.075 - 0.018, 0.44 + 0.018, 2.075 + 0.018), outline=(96, 100, 108, 255), width=px(0.008))            # washer nozzle
    y0, y1, z0, z1 = N.LBOX
    for k in (-1, 1):
        a, b = sorted((k * (y0 - 0.045), k * (y1 + 0.045))); d.rounded_rectangle(R(a, z0 - 0.022, b, z1 + 0.018), radius=px(0.03), outline=(74, 78, 85, 255), width=px(0.008))
        for u in (y0 - 0.024, y1 + 0.024):
            for z in (z0 + 0.02, z1 - 0.02): d.ellipse(R(k * u - 0.006, z - 0.006, k * u + 0.006, z + 0.006), fill=(112, 116, 122, 255))
        a, b = sorted((k * y0, k * y1)); d.rounded_rectangle(R(a, z0, b, z1), radius=px(0.02), fill=(38, 41, 46, 255), outline=(118, 122, 128, 255), width=px(0.010))
        for q in (N.HEAD, N.TAIL): a, b = sorted((k * q[0], k * q[1])); d.rounded_rectangle(R(a - 0.008, q[2] - 0.008, b + 0.008, q[3] + 0.008), radius=px(0.03), outline=(88, 92, 98, 255), width=px(0.007))
    c.im.paste(g, (0, 0), m)
    if N.BAND:                                         # stripes: light shading only, the colour is their material's
        z0, z1 = N.BAND[0][0], N.BAND[-1][1]; c.rr(-N.BAND_U, z0, N.BAND_U, z1, 0.02, (242, 242, 242))
        for z, k in ((z0 + 0.004, 214), (z1 - 0.004, 250)): c.rect(-N.BAND_U + 0.02, z - 0.004, N.BAND_U - 0.02, z + 0.004, (k,) * 3)
        for z, *_ in N.BAND[1:]: c.rect(-N.BAND_U, z - 0.003, N.BAND_U, z + 0.003, (222,) * 3)
    set_number(c, car)

def bars(w, h):
    """where the pane bar of a side window stands: the generator marks a window split at one or two thirds by 2 or 4 mm of extra width"""
    return {2: (1 / 3,), 4: (2 / 3,), 6: (0.5,)}.get(round((w * 1000) % 10), ())

def spec(names, car, livery, **k):
    return K.Spec(livery=livery, cars={f: car(i + 1) for i, f in enumerate(names)}, nose=("white",), face=face, face_box=(-1.42, 1.42, 0.86, 3.66), face_depth=0.26, bars=bars, **k)
