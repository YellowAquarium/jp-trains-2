"""Close-ups of the top cab corners (the rounded edge where the face turns into the side and the roof), both sides of
both cab cars.  usage: xvfb-run -a python3 topcorner209.py RENDER_DIR OUT.png CAR.glb:label ..."""
import sys
sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[2]; cars = [a.split(":") for a in sys.argv[3:]]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 18)
W, H = 520, 420
views = [("from the front", lambda s: dict(tgt=(0.2, 3.25, s * 1.15), eye=(-1.8, 3.6, s * 1.9), fov=34)),
         ("from above", lambda s: dict(tgt=(0.25, 3.3, s * 1.1), eye=(-1.2, 4.6, s * 2.2), fov=36)),
         ("from the side", lambda s: dict(tgt=(0.3, 3.2, s * 1.3), eye=(0.6, 3.7, s * 3.4), fov=36)),
         ("from below", lambda s: dict(tgt=(0.2, 3.1, s * 1.2), eye=(-1.6, 2.3, s * 2.3), fov=36))]
sh = Image.new("RGB", (len(views) * W, len(cars) * 2 * (H + 28)), "white"); d = ImageDraw.Draw(sh); y = 0
for path, lab in cars:
    c = R.load_glb(path)[0]
    for s in (1, -1):
        for k, (vn, vf) in enumerate(views):
            v = vf(s)
            sh.paste(R.three_quarter(c, W, H, tgt=v["tgt"], eye=v["eye"], fov=v["fov"], camlight=0.25), (k * W, y + 28))
            d.text((k * W + 8, y + 5), f"{lab}, {'left' if s > 0 else 'right'} top corner, {vn}", fill=(30, 30, 30), font=f)
        y += H + 28
sh.save(OUT)
