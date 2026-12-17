"""Delivery renders for the E231-1000 set.  usage: xvfb-run -a python3 e231_1000_renders.py GLBDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
form = json.load(open(f"{D}/formation.json"))
# set laid out front (car 15) at x=0, running towards +x; side seen from +Z
cars = []; cur = 0.0
for c in form:
    x0 = cur + c.get("gap", 0.0); cars.append((c, x0)); cur = x0 + 20.0
def parts_for(sel, doors=0.0):
    ps = []
    for c, x0 in sel:
        ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=doors)[0], dx=x0, flip=c["flip"])
    return ps
# side: three rows of five cars
rows = []
for r in range(3):
    sel = cars[r * 5:(r + 1) * 5]
    x0 = sel[0][1] - 0.4; x1 = sel[-1][1] + 20.4
    rows.append(R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 5.0 / (x1 - x0)), x0, x1, -0.2, 4.8, camlight=0.3))
W = max(i.width for i in rows); sheet = Image.new("RGB", (W, sum(i.height for i in rows) + 40 * 3), "white")
y = 0; dr = ImageDraw.Draw(sheet)
try: f = ImageFont.truetype("/usr/share/fonts/truetype/inter/Inter-Regular.ttf", 26)
except Exception: f = ImageFont.load_default()
for r, im in enumerate(rows):
    dr.text((10, y + 6), "Cars " + ", ".join(str(15 - r * 5 - k) for k in range(5)) + " (left side, front at left)", fill=(40, 40, 40), font=f)
    sheet.paste(im, (0, y + 40)); y += im.height + 40
sheet.save(f"{OUT}/e231-1000_side.png")
# cab front: straight-on view of car 15 beside a three-quarter view of the front three cars
c15 = parts_for(cars[:1]); three = parts_for(cars[:3])
front = R.ortho_view(c15, "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
tq = R.three_quarter(three, 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
cab = Image.new("RGB", (2400, 900), "white"); cab.paste(front, (0, 0)); cab.paste(tq, (800, 0)); cab.save(f"{OUT}/e231-1000_cab_front.png")
# doors: cab car, intermediate car and Green car with left-side doors open
sel = [cars[0], cars[1], cars[10]]
ps = []
for i, (c, _) in enumerate(sel):
    ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=("left",))[0], dx=i * 21.0, flip=c["flip"])
R.ortho_view(ps, "side", 2400, 260, -0.5, 62.5, -0.2, 4.8, camlight=0.3).save(f"{OUT}/e231-1000_doors_check.png")
print("ok")
