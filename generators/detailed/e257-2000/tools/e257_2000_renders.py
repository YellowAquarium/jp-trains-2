"""Delivery renders for the E257-2000 set.  usage: xvfb-run -a python3 e257_2000_renders.py GLBDIR BASEDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, BD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
form = json.load(open(f"{D}/formation.json"))
cars = []; cur = 0.0
for c in form:
    x0 = cur + c.get("gap", 0.0); cars.append((c, x0)); cur = x0 + c["length"]
def parts_for(sel, d=D, doors=0.0, sides=("left", "right")):
    ps = []
    for c, x0 in sel:
        ps += R.place(R.load_glb(f"{d}/{c['file']}.glb", doors=doors, sides=sides)[0], dx=x0, flip=c["flip"], carlen=c["length"])
    return ps
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
except Exception: f = ImageFont.load_default()
# side: three rows of three cars
rows = []
for r in range(3):
    sel = cars[r * 3:(r + 1) * 3]
    x0 = sel[0][1] - 0.4; x1 = sel[-1][1] + sel[-1][0]["length"] + 0.4
    rows.append(R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 5.2 / (x1 - x0)), x0, x1, -0.2, 5.0, camlight=0.3))
sheet = Image.new("RGB", (2400, sum(i.height for i in rows) + 40 * 3), "white"); y = 0; dr = ImageDraw.Draw(sheet)
for r, im in enumerate(rows):
    dr.text((10, y + 6), "Cars " + ", ".join(str(r * 3 + k + 1) for k in range(3)) + " (left side, car 1 at the left)", fill=(40, 40, 40), font=f)
    sheet.paste(im, (0, y + 40)); y += im.height + 40
sheet.save(f"{OUT}/e257-2000_side.png")
# cab fronts: car 1 (streamlined) and car 9 (gangway) head-on, each beside a three-quarter view
def head_on(c):
    return R.ortho_view(R.place(R.load_glb(f"{D}/{c['file']}.glb")[0]), "front", 800, 900, -1.75, 1.75, -0.2, 4.0, camlight=0.4)
tq1 = R.three_quarter(parts_for(cars[:3]), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
im = Image.new("RGB", (2400, 900), "white"); im.paste(head_on(cars[0][0]), (0, 0)); im.paste(tq1, (800, 0)); im.save(f"{OUT}/e257-2000_cab_front.png")
c9 = cars[-1][0]
p9 = R.place(R.load_glb(f"{D}/{c9['file']}.glb")[0])
tq9 = R.three_quarter(p9, 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
im = Image.new("RGB", (2400, 900), "white"); im.paste(head_on(c9), (0, 0)); im.paste(tq9, (800, 0)); im.save(f"{OUT}/e257-2000_cab_gangway.png")
# cab interior through the windscreen, and the green car interior
inside = R.three_quarter(R.place(R.load_glb(f"{D}/{cars[0][0]['file']}.glb")[0]), 1200, 900, tgt=(2.4, 2.2, 0.0), eye=(-0.9, 3.4, 0.0), fov=50, camlight=0.4)
c4 = cars[3][0]
saro = R.three_quarter(R.place(R.load_glb(f"{D}/{c4['file']}.glb", doors=1.0, sides=("left",))[0]), 1200, 900, tgt=(12.0, 2.0, 0.0), eye=(3.0, 3.0, 8.0), fov=40, camlight=0.3)
im = Image.new("RGB", (2400, 900), "white"); im.paste(inside, (0, 0)); im.paste(saro, (1200, 0)); im.save(f"{OUT}/e257-2000_cab_details.png")
# doors: cars 1 and 4, then 5 and 9, with the doors open on the side in view
imgs = []
for pair in ([cars[0], cars[3]], [cars[4], cars[8]]):
    ps = []; xo = 0.0
    for c, _ in pair:
        sd = ("right",) if c["flip"] else ("left",)
        ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=sd)[0], dx=xo, flip=c["flip"], carlen=c["length"]); xo += c["length"] + 0.6
    imgs.append(R.ortho_view(ps, "side", 2400, int(2400 * 5.2 / (xo + 0.4)), -0.4, xo, -0.2, 5.0, camlight=0.3))
dc = Image.new("RGB", (2400, sum(i.height for i in imgs)), "white"); y = 0
for i in imgs: dc.paste(i, (0, y)); y += i.height
dc.save(f"{OUT}/e257-2000_doors_check.png")
# grey base set
R.three_quarter(parts_for(cars[:3], BD), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2).save(f"{OUT}/e257-2000_base_cab.png")
print("ok")
