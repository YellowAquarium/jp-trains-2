"""QC close-ups of the gangway (joint) end of each car, both corners, plus the cab-to-next-car joint in the set.
usage: xvfb-run -a python3 e233_joints.py RENDER_DIR OUT.png TITLE CAR.glb[:label] ..."""
import sys
sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
OUT, TITLE = sys.argv[2:4]
cars = [(a.split(":")[0], a.split(":")[1] if ":" in a else a.split("/")[-1]) for a in sys.argv[4:]]
W, H = 520, 420
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 18)
views = [("end three-quarter", lambda s: dict(tgt=(19.75, 2.0, s * 1.2), eye=(22.6, 2.5, s * 3.0), fov=40)),
         ("end low", lambda s: dict(tgt=(19.75, 1.5, s * 1.3), eye=(22.2, 0.4, s * 2.4), fov=46)),
         ("end roof", lambda s: dict(tgt=(19.75, 3.4, s * 0.9), eye=(22.0, 4.6, s * 2.6), fov=40))]
sheet = Image.new("RGB", (len(views) * W, 40 + len(cars) * 2 * (H + 28)), "white"); dr = ImageDraw.Draw(sheet)
dr.text((10, 10), TITLE, fill=(20, 20, 20), font=f)
y = 40
for path, label in cars:
    c = R.load_glb(path)[0]
    for s in (1, -1):
        for k, (vn, vf) in enumerate(views):
            v = vf(s)
            sheet.paste(R.three_quarter(c, W, H, tgt=v["tgt"], eye=v["eye"], fov=v["fov"], camlight=0.25), (k * W, y + 28))
            dr.text((k * W + 8, y + 6), f"{label}, {'left' if s > 0 else 'right'} corner, {vn}", fill=(40, 40, 40), font=f)
        y += H + 28
sheet.save(OUT)
