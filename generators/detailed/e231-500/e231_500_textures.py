"""Pictures for the E231-500 set (Yamanote Line set 501).
usage: python e231_500_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e231_500_set_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", d) for d in ("texkit", "e231-commuter")]
import e231_500_set_lowpoly as D
import commuter_textures as T, skirts
from commuter_textures import K, S, INTER, SS, grow, np, Image, ImageDraw

# numbers of set 501 as an 11-car Yamanote Line set, 2nd-train.net
TYPES = "E231-501 E231-4601 E231-501 E230-501 E231-601 E231-502 E230-502 E231-501 E231-503 E230-503 E230-501".split()
NAMES = [f[0] for f in D.FORMATION]
def face(c, car):
    """Seen from the front, so y runs the other way than in the model."""
    GD, HI = (150, 154, 160), (250, 251, 252); GL = D.GL
    c.hline(1.062, GD, 0.012); c.hline(1.076, HI, 0.014); c.hline(0.985, GD, 0.010)                              # step over the coupler
    for h in D.UNITS:                                                                                             # lamp units: black edge, pale frame with a divider, dark lens
        c.poly(grow(h, 0.024), (30, 31, 34)); c.poly(grow(h, 0.012), (214, 217, 221)); c.poly(grow(h, -0.012), (24, 25, 28)); k = 1 if sum(p[0] for p in h) > 0 else -1
        c.rect(k * 0.822, 1.17, k * 0.840, 1.40, (214, 217, 221)); c.rect(k * 0.865, 1.215, k * 1.21, 1.35, (40, 42, 46))
    c.poly(grow(GL, 0.018), (246, 247, 249)); c.poly(grow(GL, 0.007), (96, 99, 104))
    c.poly([p for p in GL if p[1] <= D.SEAM + 1e-9], (242, 242, 242)); c.rect(-1.33, D.SEAM - 0.012, 1.33, D.SEAM, (214, 214, 214)); c.rect(-1.25, 1.475, 1.25, 1.483, (222, 222, 222))      # the panel's colour is its material, only light shading here
    up = [p for p in GL if p[1] >= D.SEAM - 1e-9]
    m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(c.P(grow(up, 0.003)), fill=255); c.ld.polygon(c.P(grow(up, 0.003)), fill=0)
    g = Image.new("RGBA", c.im.size, (14, 15, 18, 255)); d = ImageDraw.Draw(g); R = c.B; px = lambda w: max(1, round(w * c.du * SS))
    d.rounded_rectangle(R(-1.290, 2.05, 1.290, 3.02), radius=0.05 * c.du * SS, fill=(20, 30, 35, 188))
    d.rectangle(R(-1.290, 2.82, 1.290, 2.97), fill=(20, 32, 78, 225)); d.rectangle(R(-1.290, 2.80, 1.290, 2.82), fill=(20, 32, 60, 205)); d.rectangle(R(-1.290, 2.97, 1.290, 3.02), fill=(14, 15, 18, 255))
    d.rectangle(R(-1.25, 1.90, 1.25, 1.91), fill=(62, 64, 69, 255))
    for q in ((-0.42, 0.42, 3.05, 3.27), (0.70, 1.13, 3.08, 3.25)): d.rounded_rectangle(R(-q[1] - 0.03, q[2] - 0.022, -q[0] + 0.03, q[3] + 0.022), radius=0.015 * c.du * SS, outline=(52, 55, 60, 255), width=px(0.010))
    c.im.paste(g, (0, 0), m)
    c.text(-1.14, 2.185, car["set"], 0.095, INTER % "Bold", (232, 235, 238), "mm")
def car(n):
    cab = n in (1, 11)
    return dict(number=str(n), type_no=TYPES[n - 1], set="501", type_x=9.95, buttons=0, plates=D.SET.cab_plates if cab else D.SET.mid_plates, ac=dict(mesh_end="rear" if cab else "front"),
                marks=[("number", 18.42, 2.80, 0.08)], ribs_from=0.95 if cab else 0.25,
                side_marks={-1: [("hatch", q, 1.215, 0.12) for q in ((4.74, 14.13) if cab else (5.90, 15.96))], 1: [("hatch", q, 1.215, 0.12) for q in (5.90, 15.96)]})
WHITE = (236, 238, 240)
SPEC = K.Spec(livery={"green": K.GREY1}, cars={f: car(i + 1) for i, f in enumerate(NAMES)}, nose=("shell",), shoulder_from=3.19, base={"shell": WHITE}, fac={"shell": (250, 251, 252)},
              face=face, face_box=(-1.45, 1.45, 0.90, 3.50), taper=lambda x: T.taper(np.asarray(x, float) - D.SET.front_x), bars=lambda w, h: (0.36,) if w > 1.7 else ())
SPEC.soft = ("white",)      # the skirt is one rounded sheet
def surface(car):
    """Corner directions of the skirt, taken from its smooth surface instead of the flat faces"""
    out = np.full(car.T.shape, np.nan); k = (car.M == "white") & (car.T[..., 0].max(1) < 2)
    if k.any(): out[k] = skirts.curved_normals(car.T[k], D.SET.front_x)
    return out
SPEC.surface = surface
if __name__ == "__main__": S.run(SPEC, sys.argv)
