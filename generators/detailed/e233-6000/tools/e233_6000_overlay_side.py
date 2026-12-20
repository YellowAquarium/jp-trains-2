"""Lays a flat side view over the model's side at true scale.
usage: xvfb-run -a python3 ov_side.py CAR.glb REF.png X0PX X1PX BOTTOMPX OUT.png [flip]
X0PX, X1PX: ref columns of the body ends (END0, END1); BOTTOMPX: ref row of the body side bottom (1.05 m)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import render as R, lowpoly_kit as K
from PIL import Image
glb, ref, a, b, bot, out = sys.argv[1:7]; a, b, bot = float(a), float(b), float(bot)
flip = len(sys.argv) > 7 and sys.argv[7] == "flip"
pp = (b - a) / (K.END1 - K.END0); k = 120
x0, x1, z0, z1 = -0.3, 20.3, 0.0, 4.6
parts = R.place(R.load_glb(glb)[0], flip=flip)
im = R.ortho_view(parts, "side", int((x1 - x0) * k), int((z1 - z0) * k), x0, x1, z0, z1, camlight=0.3)
rf = Image.open(ref).convert("RGB")
box = (a + (x0 - K.END0) * pp, bot - (z1 - 1.05) * pp, a + (x1 - K.END0) * pp, bot - (z0 - 1.05) * pp)
c = rf.crop(tuple(int(round(v)) for v in box)).resize(im.size, Image.LANCZOS)
Image.blend(im.convert("RGB"), c, 0.5).save(out)
im.save(out.replace(".png", "_model.png")); c.save(out.replace(".png", "_ref.png"))
