"""Delivery renders for the E233-8000 set: forward, side and oblique views, door check, grey base set and a
car-to-car joint. usage: xvfb-run -a python3 e233_8000_renders.py GLBDIR BASEDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, BD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
form = json.load(open(f"{D}/formation.json"))
cars = [(c, 20.0 * i) for i, c in enumerate(form)]
def parts_for(sel, d=D, **kw):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{d}/{c['file']}.glb", **kw)[0], dx=x0, flip=c["flip"])
    return ps
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
except Exception: f = ImageFont.load_default()
def label(im, text):
    out = Image.new("RGB", (im.width, im.height + 44), "white"); out.paste(im, (0, 44))
    ImageDraw.Draw(out).text((12, 8), text, fill=(30, 30, 30), font=f); return out
num = lambda c: int(c["file"][3:5])
# forward: car 6 (front, headlights) and car 1 (rear, tail lamps), head-on
front = R.ortho_view(parts_for(cars[:1]), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
c1 = cars[-1][0]
rear = R.ortho_view(R.place(R.load_glb(f"{D}/{c1['file']}.glb")[0], flip=False), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
fw = Image.new("RGB", (1600, 900), "white"); fw.paste(front, (0, 0)); fw.paste(rear, (800, 0))
label(fw, "E233-8000 forward views: car 6 at the front, headlights lit (left); car 1 at the rear, tail lamps lit (right)").save(f"{OUT}/e233-8000_forward.png")
# side: two rows of three cars, left side, front at the left
rows = []
for r in range(2):
    sel = cars[r * 3:(r + 1) * 3]; x0 = sel[0][1] - 0.4; x1 = sel[-1][1] + 20.4
    im = R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 5.2 / (x1 - x0)), x0, x1, -0.2, 5.0, camlight=0.3)
    rows.append(label(im, "Cars " + ", ".join(str(num(c)) for c, _ in sel) + " (left side, front at the left)"))
sheet = Image.new("RGB", (2400, sum(i.height for i in rows)), "white"); y = 0
for im in rows: sheet.paste(im, (0, y)); y += im.height
sheet.save(f"{OUT}/e233-8000_side.png")
# oblique: the front three cars, and the rear end
tq = R.three_quarter(parts_for(cars[:3]), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
rq = R.three_quarter(parts_for(cars[-3:]), 1600, 900, tgt=(cars[-1][1] + 14.0, 1.9, 0.0), eye=(cars[-1][1] + 30.0, 3.2, -12.0), fov=34, camlight=0.2)
def trim(im, pad=30):
    bg = im.getpixel((2, 2)); px = im.load(); xs = []; ys = []
    for y in range(0, im.height, 3):
        for x in range(0, im.width, 3):
            if sum(abs(a - b) for a, b in zip(px[x, y], bg)) > 12: xs.append(x); ys.append(y)
    return im.crop((max(0, min(xs) - pad), max(0, min(ys) - pad), min(im.width, max(xs) + pad), min(im.height, max(ys) + pad)))
tq, rq = trim(tq), trim(rq)
ob = Image.new("RGB", (max(tq.width, rq.width), tq.height + rq.height), "white"); ob.paste(tq, (0, 0)); ob.paste(rq, (0, tq.height))
label(ob, "E233-8000 oblique views: front end, car 6 (top) and rear end, car 1 (bottom)").save(f"{OUT}/e233-8000_oblique.png")
# doors: cab car and two intermediate cars with the left side doors open
ps = []
for i, (c, _) in enumerate([cars[0], cars[1], cars[4]]):
    ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=("left",))[0], dx=i * 21.0, flip=c["flip"])
R.ortho_view(ps, "side", 2400, 270, -0.5, 62.5, -0.2, 5.0, camlight=0.3).save(f"{OUT}/e233-8000_doors_check.png")
# grey base set
R.three_quarter(parts_for(cars[:3], BD), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2).save(f"{OUT}/e233-8000_base_cab.png")
# car to car joint between cars 6 and 5, both sides
j = Image.new("RGB", (1600, 600), "white")
for k, s in enumerate((1, -1)):
    j.paste(R.three_quarter(parts_for(cars[:2]), 800, 600, tgt=(20.0, 2.2, s * 1.2), eye=(18.0, 2.8, s * 4.5), fov=40, camlight=0.3), (k * 800, 0))
j.save(f"{OUT}/e233-8000_joint_check.png")
print("ok")
