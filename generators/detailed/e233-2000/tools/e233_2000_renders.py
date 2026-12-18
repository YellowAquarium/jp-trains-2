"""Delivery renders for the E233-2000 set.  usage: xvfb-run -a python3 e233_2000_renders.py GLBDIR BASEDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, BD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
form = json.load(open(f"{D}/formation.json"))
cars = []; cur = 0.0
for c in form:
    x0 = cur + c.get("gap", 0.0); cars.append((c, x0)); cur = x0 + 20.0
def parts_for(sel, d=D, doors=0.0):
    ps = []
    for c, x0 in sel:
        ps += R.place(R.load_glb(f"{d}/{c['file']}.glb", doors=doors)[0], dx=x0, flip=c["flip"])
    return ps
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
except Exception: f = ImageFont.load_default()
# side: two rows of five cars
rows = []
for r in range(2):
    sel = cars[r * 5:(r + 1) * 5]
    x0 = sel[0][1] - 0.4; x1 = sel[-1][1] + 20.4
    rows.append(R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 5.2 / (x1 - x0)), x0, x1, -0.2, 5.0, camlight=0.3))
sheet = Image.new("RGB", (2400, sum(i.height for i in rows) + 40 * 2), "white"); y = 0; dr = ImageDraw.Draw(sheet)
for r, im in enumerate(rows):
    dr.text((10, y + 6), "Cars " + ", ".join(str(10 - r * 5 - k) for k in range(5)) + " (left side, front at left)", fill=(40, 40, 40), font=f)
    sheet.paste(im, (0, y + 40)); y += im.height + 40
sheet.save(f"{OUT}/e233-2000_side.png")
# cab front: car 10 head-on beside a three-quarter view of the front three cars
front = R.ortho_view(parts_for(cars[:1]), "front", 800, 900, -1.75, 1.75, -0.2, 3.85, camlight=0.4)
tq = R.three_quarter(parts_for(cars[:3]), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
cab = Image.new("RGB", (2400, 900), "white"); cab.paste(front, (0, 0)); cab.paste(tq, (800, 0)); cab.save(f"{OUT}/e233-2000_cab_front.png")
# rear cab (car 1, tail lamps) and the cab interior seen through the windscreen
c1 = cars[-1]
tail = R.ortho_view(R.place(R.load_glb(f"{D}/{c1[0]['file']}.glb")[0], flip=False), "front", 800, 900, -1.75, 1.75, -0.2, 3.85, camlight=0.4)
inside = R.three_quarter(parts_for(cars[:1]), 1600, 900, tgt=(1.0, 2.1, 0.0), eye=(-2.2, 2.6, 1.2), fov=55, camlight=0.4)
im = Image.new("RGB", (2400, 900), "white"); im.paste(tail, (0, 0)); im.paste(inside, (800, 0)); im.save(f"{OUT}/e233-2000_cab_details.png")
# doors: cab car and two intermediate cars with the left-side doors open
ps = []
for i, (c, _) in enumerate([cars[0], cars[1], cars[4]]):
    ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=("left",))[0], dx=i * 21.0, flip=c["flip"])
R.ortho_view(ps, "side", 2400, 270, -0.5, 62.5, -0.2, 5.0, camlight=0.3).save(f"{OUT}/e233-2000_doors_check.png")
# grey base set
tqb = R.three_quarter(parts_for(cars[:3], BD), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
tqb.save(f"{OUT}/e233-2000_base_cab.png")
print("ok")
