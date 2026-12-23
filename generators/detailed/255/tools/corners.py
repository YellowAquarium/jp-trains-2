"""QC close-ups of both cab corners of each cab car: front three-quarter, low angle, side-on, and a tight look at
the lower corner. usage: xvfb-run -a python3 corners.py RENDER_DIR OUT.png TITLE CAR.glb[:label] ..."""
import sys
sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
OUT, TITLE = sys.argv[2:4]
cars = [(a.split(":")[0], a.split(":")[1] if ":" in a else a.split("/")[-1]) for a in sys.argv[4:]]
W, H = 520, 420
try: f = ImageFont.truetype("/usr/share/fonts/truetype/inter/Inter-Regular.ttf", 18)
except Exception: f = ImageFont.load_default()
views = [("three-quarter", lambda s: dict(tgt=(0.4, 2.0, s * 1.2), eye=(-3.2, 2.4, s * 3.4), fov=42)),
         ("low angle", lambda s: dict(tgt=(0.25, 1.6, s * 1.35), eye=(-2.2, 0.35, s * 2.4), fov=46)),
         ("side-on", lambda s: dict(tgt=(0.35, 2.0, s * 1.4), eye=(0.9, 2.0, s * 4.6), fov=42)),
         ("lower corner", lambda s: dict(tgt=(0.2, 1.15, s * 1.33), eye=(-1.1, 1.3, s * 2.3), fov=30)),
         ("skirt top and ledge", lambda s: dict(tgt=(-0.05, 0.95, s * 0.85), eye=(-1.3, 1.5, s * 1.6), fov=34)),
         ("top of the nose", lambda s: dict(tgt=(0.6, 3.45, s * 0.9), eye=(-1.4, 4.3, s * 2.6), fov=36))]
sheet = Image.new("RGB", (len(views) * W, 40 + len(cars) * 2 * (H + 28)), "white"); dr = ImageDraw.Draw(sheet)
dr.text((10, 10), TITLE, fill=(20, 20, 20), font=f)
y = 40
for path, label in cars:
    c = R.load_glb(path)[0]
    for s in (1, -1):
        for k, (vn, vf) in enumerate(views):
            v = vf(s)
            im = R.three_quarter(c, W, H, tgt=v["tgt"], eye=v["eye"], fov=v["fov"], camlight=0.25)
            sheet.paste(im, (k * W, y + 28))
            dr.text((k * W + 8, y + 6), f"{label}, {'left' if s > 0 else 'right'} corner, {vn}", fill=(40, 40, 40), font=f)
        y += H + 28
sheet.save(OUT)
