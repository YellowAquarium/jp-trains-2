"""side render of a car over a reference crop. usage: side_cmp.py CAR.glb REF.png rx0 ry0 rx1 ry1 x0 x1 z0 z1 OUT [flipref]"""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
car, ref = sys.argv[1:3]; rx0, ry0, rx1, ry1, x0, x1, z0, z1 = map(float, sys.argv[3:11]); out = sys.argv[11]
W = 1400; H = int(W * (z1 - z0) / (x1 - x0))
im = R.ortho_view(R.place(R.load_glb(car)[0]), "side", W, H, x0, x1, z0, z1, camlight=0.3).convert("RGB")
r = Image.open(ref).convert("RGB").crop((int(rx0), int(ry0), int(rx1), int(ry1))).resize((W, H))
if len(sys.argv) > 12: r = r.transpose(Image.FLIP_LEFT_RIGHT)
o = Image.new("RGB", (W, H * 3 + 20), "white"); o.paste(r, (0, 0)); o.paste(im, (0, H + 10)); o.paste(Image.blend(im, r, 0.5), (0, 2 * H + 20)); o.save(out)
