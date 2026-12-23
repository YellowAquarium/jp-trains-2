"""Forward, side and oblique views of the 255 set, plus the door check and the cab details.
usage: xvfb-run -a python3 views255.py RENDER_DIR SET_DIR OUT_PREFIX"""
import sys, os, json; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[2:4]
form = json.load(open(f"{D}/formation.json"))
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
except Exception: f = ImageFont.load_default()
cars = []; cur = 0.0
for c in form:
    x0 = cur + c.get("gap", 0.0); cars.append((c, x0)); cur = x0 + c["length"]
def parts_for(sel, doors=0.0):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=doors)[0], dx=x0, flip=c["flip"], carlen=c["length"])
    return ps
def label(im, text):
    out = Image.new("RGB", (im.width, im.height + 44), "white"); out.paste(im, (0, 44))
    ImageDraw.Draw(out).text((12, 8), text, fill=(30, 30, 30), font=f); return out
T = "255 series Boso View Express"
front = R.ortho_view(parts_for(cars[:1]), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
last = cars[-1][0]
rear = R.ortho_view(R.place(R.load_glb(f"{D}/{last['file']}.glb")[0], flip=False, carlen=last["length"]), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
fw = Image.new("RGB", (1600, 900), "white"); fw.paste(front, (0, 0)); fw.paste(rear, (800, 0))
label(fw, f"{T}: forward views, car 1 (left) and car 9 (right)").save(f"{OUT}_forward.png")
rows = []
for r in (0, 3, 6):
    sel = cars[r:r + 3]; x0 = sel[0][1] - 0.4; x1 = sel[-1][1] + sel[-1][0]["length"] + 0.4
    im = R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 4.6 / (x1 - x0)), x0, x1, -0.2, 4.4, camlight=0.3)
    rows.append(label(im, f"Cars {r + 1} to {r + 3}, left side, car 1 end at left"))
sheet = Image.new("RGB", (2400, sum(i.height for i in rows)), "white"); y = 0
for im in rows: sheet.paste(im, (0, y)); y += im.height
sheet.save(f"{OUT}_side.png")
tq = R.three_quarter(parts_for(cars[:3]), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
e = cars[-1][1] + cars[-1][0]["length"]
rq = R.three_quarter(parts_for(cars[-3:]), 1600, 900, tgt=(e - 7.0, 1.9, 0.0), eye=(e + 10.0, 3.2, -12.0), fov=34, camlight=0.2)
ob = Image.new("RGB", (1600, 1800), "white"); ob.paste(tq, (0, 0)); ob.paste(rq, (0, 900))
label(ob, f"{T}: oblique views, car 1 end (top) and car 9 end (bottom)").save(f"{OUT}_oblique.png")
# whole set, from above at an angle
L = e
al = R.three_quarter(parts_for(cars), 2400, 900, tgt=(L / 2, 1.0, 0.0), eye=(-25.0, 30.0, 70.0), fov=40, camlight=0.2)
label(al, f"{T}: the whole 9-car set").save(f"{OUT}_set.png")
# doors: cars 1 and 9 cab ends and car 4, doors open on both sides
imgs = []
for idx in (0, 3, 8):
    c, _ = cars[idx]
    ps = R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0)[0], flip=c["flip"], carlen=c["length"])
    imgs.append(R.ortho_view(ps, "side", 2400, int(2400 * 5.2 / (c["length"] + 0.8)), -0.4, c["length"] + 0.4, -0.2, 5.0, camlight=0.3))
dc = Image.new("RGB", (2400, sum(i.height for i in imgs)), "white"); y = 0
for i in imgs: dc.paste(i, (0, y)); y += i.height
label(dc, f"{T}: doors open on cars 1, 4 and 9").save(f"{OUT}_doors_check.png")
inside = R.three_quarter(R.place(R.load_glb(f"{D}/{cars[0][0]['file']}.glb")[0]), 1200, 900, tgt=(1.2, 2.2, 0.0), eye=(-1.2, 3.0, 0.0), fov=55, camlight=0.4)
c4 = cars[3][0]
mid = R.three_quarter(R.place(R.load_glb(f"{D}/{c4['file']}.glb", doors=1.0, sides=("left",))[0]), 1200, 900, tgt=(4.0, 2.0, 0.0), eye=(-3.0, 3.0, 8.0), fov=40, camlight=0.3)
im = Image.new("RGB", (2400, 900), "white"); im.paste(inside, (0, 0)); im.paste(mid, (1200, 0))
label(im, f"{T}: the cab through the windscreen (left), the Green car with its doors open (right)").save(f"{OUT}_cab_details.png")
print("ok")
