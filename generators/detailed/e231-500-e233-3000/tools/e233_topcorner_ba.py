"""Before/after close-ups of the top cab corners (where the slits were).  usage: xvfb-run -a python3 e233_topcorner_ba.py RENDER_DIR BEFORE.glb AFTER.glb OUT.png TITLE"""
import sys; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
a, b, out, title = sys.argv[2:6]
views = [("left top corner, from the front", dict(tgt=(0.25, 3.40, 1.30), eye=(-1.3, 3.75, 2.0), fov=26)),
         ("right top corner, from the front", dict(tgt=(0.25, 3.40, -1.30), eye=(-1.3, 3.75, -2.0), fov=26)),
         ("left top corner, from above", dict(tgt=(0.25, 3.42, 1.30), eye=(-0.6, 4.6, 2.1), fov=26)),
         ("left top corner, against the light", dict(tgt=(0.25, 3.42, 1.30), eye=(-1.6, 3.30, 1.9), fov=24))]
W, H = 600, 520
sheet = Image.new("RGB", (W * len(views), 50 + 2 * (H + 40)), "white"); dr = ImageDraw.Draw(sheet)
dr.text((10, 12), title, fill=(20, 20, 20), font=f)
for r, (p, t) in enumerate(((a, "Before"), (b, "After"))):
    c = R.load_glb(p)[0]
    for k, (vn, v) in enumerate(views):
        sheet.paste(R.three_quarter(c, W, H, camlight=0.25, bg=(1.0, 0.55, 0.85), **v), (k * W, 50 + r * (H + 40) + 40))
        dr.text((k * W + 8, 50 + r * (H + 40) + 10), f"{t}: {vn}", fill=(30, 30, 30), font=f)
sheet.save(out)
