import sys; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 24)
a, b, out = sys.argv[2:5]
views = [dict(tgt=(0.2, 2.0, 0.9), eye=(-4.2, 2.9, 2.6), fov=34), dict(tgt=(0.2, 2.0, -0.9), eye=(-4.2, 2.9, -2.6), fov=34),
         dict(tgt=(0.2, 1.4, 1.3), eye=(-1.6, 0.8, 2.6), fov=40)]
W, H = 700, 640
sheet = Image.new("RGB", (W * 3, 2 * (H + 40)), "white"); dr = ImageDraw.Draw(sheet)
for r, (p, t) in enumerate(((a, "Before"), (b, "After"))):
    c = R.load_glb(p)[0]
    for k, v in enumerate(views):
        sheet.paste(R.three_quarter(c, W, H, camlight=0.25, **v), (k * W, r * (H + 40) + 40))
    dr.text((10, r * (H + 40) + 8), f"{t}: left corner, right corner, low view", fill=(30, 30, 30), font=f)
sheet.save(out)
