"""Delivery renders of the E233-6000 set: forward, side and oblique views, the door check and the grey base set.
usage: xvfb-run -a python3 e233_6000_renders.py FULL_DIR BASE_DIR OUT_PREFIX"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, BD, OUT = sys.argv[1:4]
form = json.load(open(f"{D}/formation.json"))
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
except Exception: f = ImageFont.load_default()
cars = [(c, 20.0 * i) for i, c in enumerate(form)]
def parts_for(sel, d=D, doors=0.0):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{d}/{c['file']}.glb", doors=doors, sides=("left",))[0], dx=x0, flip=c["flip"])
    return ps
def tight(im, aspect=16 / 9, pad=30, size=(1600, 900)):
    """crops the background off a render, keeping the given aspect ratio"""
    import numpy as np
    a = np.asarray(im.convert("RGB")).astype(int); bg = a[0, 0]
    ys, xs = np.where(np.abs(a - bg).sum(2) > 12)
    x0, x1, y0, y1 = xs.min() - pad, xs.max() + pad, ys.min() - pad, ys.max() + pad
    w, h = x1 - x0, y1 - y0
    if w / h > aspect: d = w / aspect - h; y0 -= d / 2; y1 += d / 2
    else: d = h * aspect - w; x0 -= d / 2; x1 += d / 2
    if x0 < 0: x1 -= x0; x0 = 0
    if y0 < 0: y1 -= y0; y0 = 0
    x1, y1 = min(x1, im.width), min(y1, im.height)
    return im.crop((int(x0), int(y0), int(x1), int(y1))).resize(size, Image.LANCZOS)
def label(im, text):
    out = Image.new("RGB", (im.width, im.height + 44), "white"); out.paste(im, (0, 44))
    ImageDraw.Draw(out).text((12, 8), text, fill=(30, 30, 30), font=f); return out
# forward: the front cab (car 8) and the rear cab (car 1), head-on
front = R.ortho_view(parts_for(cars[:1]), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
last = cars[-1]; rear = R.ortho_view(R.place(R.load_glb(f"{D}/{last[0]['file']}.glb")[0], flip=not last[0]["flip"]), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
fw = Image.new("RGB", (1600, 900), "white"); fw.paste(front, (0, 0)); fw.paste(rear, (800, 0))
label(fw, "E233-6000: forward views, car 8 headlights lit (left) and car 1 tail lamps lit (right)").save(f"{OUT}_forward.png")
# side: two rows of four cars, left side, front at the left
rows = []
for r in range(0, len(cars), 4):
    sel = cars[r:r + 4]; x0 = sel[0][1] - 0.4; x1 = x0 + 4 * 20.0 + 0.8
    im = R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 5.0 / (x1 - x0)), x0, x1, -0.2, 4.8, camlight=0.3)
    rows.append(label(im, f"Cars {8 - r} to {5 - r}, front at the left"))
sheet = Image.new("RGB", (2400, sum(i.height for i in rows)), "white"); y = 0
for im in rows: sheet.paste(im, (0, y)); y += im.height
sheet.save(f"{OUT}_side.png")
# oblique: front end and rear end
tq = tight(R.three_quarter(parts_for(cars[:3]), 3200, 1800, tgt=(9.0, 1.9, 0.0), eye=(-9.0, 4.0, 10.0), fov=40, camlight=0.2))
rq = tight(R.three_quarter(parts_for(cars[-3:]), 3200, 1800, tgt=(cars[-1][1] + 11.0, 1.9, 0.0), eye=(cars[-1][1] + 29.0, 4.0, -10.0), fov=40, camlight=0.2))
ob = Image.new("RGB", (1600, 1800), "white"); ob.paste(tq, (0, 0)); ob.paste(rq, (0, 900))
label(ob, "E233-6000: oblique views, front end with car 8 (top) and rear end with car 1 (bottom)").save(f"{OUT}_oblique.png")
# door check: cars 8, 7 and 4 with the left side doors open
dc = [cars[0], cars[1], cars[4]]
sel = [(c, 20.0 * i) for i, (c, _) in enumerate(dc)]
im = tight(R.three_quarter(parts_for(sel, doors=1.0), 3200, 1400, tgt=(22.0, 1.9, 0.0), eye=(4.0, 4.5, 19.0), fov=50, camlight=0.2), aspect=16 / 7, size=(1600, 700))
label(im, "E233-6000 door check: cars 8, 7 and 4 with the left side doors open").save(f"{OUT}_doors_check.png")
# grey base set: front cars
bq = tight(R.three_quarter(parts_for(cars[:3], d=BD), 3200, 1800, tgt=(9.0, 1.9, 0.0), eye=(-9.0, 4.0, 10.0), fov=40, camlight=0.2))
label(bq, "E233-6000 grey base set, front end").save(f"{OUT}_base_cab.png")
print("ok")
