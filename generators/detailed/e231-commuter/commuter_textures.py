"""What the pictures of the E231 family's commuter cars share: the drawn front (one-piece black glazing in a painted shell).
face(...) returns the drawing function for one set; its measures come from that set's own photos."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", d) for d in ("texkit", "e231-1000")]
import numpy as np
from PIL import Image, ImageDraw
import setkit as S
from setkit import K, INTER
from texkit import SS
import e231_shell as shell

taper = lambda x: 0.95 + 0.05 * np.clip(np.asarray(x, float) / 1.43, 0, 1)
def grow(P, d):
    """the glass outline moved outwards by d (inwards if negative)"""
    P = np.asarray(P, float); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); n = np.c_[t[:, 1], -t[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; return [tuple(q) for q in P + n * d]

def face(stripes, lamps, band, sun=(2.87, 3.06), panel=2.13, step=1.062, set_at=(0.95, 2.965), set_col=(150, 190, 236), dest=(-0.42, 0.42, 3.10, 3.33), number=(0.74, 1.14, 3.13, 3.29), extra=None):
    """stripes: heights where paint meets the shell; lamps: outer box of a lamp pair (y0, y1, z0, z1) and the line between them; band: z0, z1 of the black lamp band.
    y is to the driver's left here as in the model; the drawing is seen from the front, so it runs the other way."""
    def draw(c, car):
        GR, GD = (178, 182, 188), (150, 154, 160); b0, b1 = band
        for z in stripes: c.rect(-1.33, z - 0.004, 1.33, z + 0.004, (222, 224, 228))
        c.hline(step, GD, 0.012); c.hline(step + 0.014, (250, 251, 252), 0.014); c.hline(step - 0.03, GR, 0.010); c.hline(0.945, GR, 0.012)
        c.rr(-1.352, b0 - 0.022, 1.352, b1 + 0.022, 0.10, (246, 247, 249)); c.rr(-1.340, b0 - 0.010, 1.340, b1 + 0.010, 0.09, (120, 123, 128)); c.rr(-1.330, b0, 1.330, b1, 0.08, (20, 21, 24))
        y0, y1, z0, z1, ym = lamps
        for k in (-1, 1):
            c.rr(k * y0, z0, k * y1, z1, 0.02, (36, 38, 42), line=(84, 87, 92), lw=0.008); c.rect(k * ym - 0.004, z0, k * ym + 0.004, z1, (70, 73, 78))
            for u in (y0 - 0.025, y1 + 0.022):
                for z in (z0 + 0.03, z1 - 0.03): c.disc(k * u, z, 0.007, (110, 112, 116))
        GL = shell.GL; c.poly(grow(GL, 0.022), (246, 247, 249)); c.poly(grow(GL, 0.010), (96, 99, 104))                     # glazing seal
        m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(c.P(grow(GL, 0.003)), fill=255); c.ld.polygon(c.P(grow(GL, 0.022)), fill=0)
        g = Image.new("RGBA", c.im.size, (14, 15, 18, 255)); d = ImageDraw.Draw(g); R = c.B; px = lambda w: max(1, round(w * c.du * SS))
        d.rounded_rectangle(R(-1.290, panel, 1.290, 3.075), radius=0.05 * c.du * SS, fill=(20, 30, 35, 188))               # windscreen
        d.rectangle(R(-1.290, sun[0], 1.290, sun[1]), fill=(20, 32, 78, 225)); d.rectangle(R(-1.290, sun[0] - 0.015, 1.290, sun[0]), fill=(20, 32, 60, 205))
        d.rectangle(R(-1.290, sun[1], 1.290, 3.075), fill=(14, 15, 18, 255)); d.rectangle(R(-1.20, 1.935, 1.20, 1.943), fill=(48, 50, 54, 255))      # fine joint in the lower panel
        for q in (dest, number): d.rounded_rectangle(R(-q[1] - 0.03, q[2] - 0.022, -q[0] + 0.03, q[3] + 0.022), radius=0.015 * c.du * SS, outline=(52, 55, 60, 255), width=px(0.010))
        c.im.paste(g, (0, 0), m)
        if set_at: c.text(-set_at[0], set_at[1], car["set"], 0.115, INTER % "Medium", set_col, "mm")
        if extra: extra(c, car)
    return draw
