"""Extra delivery renders for the E257-500 set: door check, cab interior, grey base set.
usage: xvfb-run -a python3 e257_500_renders.py GLBDIR BASEDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, BD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
form = json.load(open(f"{D}/formation.json"))
cars = []; cur = 0.0
for c in form:
    x0 = cur + c.get("gap", 0.0); cars.append((c, x0)); cur = x0 + c["length"]
def parts_for(sel, d=D):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{d}/{c['file']}.glb")[0], dx=x0, flip=c["flip"], carlen=c["length"])
    return ps
# doors: cars 1 and 2, then 4 and 5, doors open on both sides (the side view sees through the doorway to the far side)
imgs = []
for pair in ([cars[0], cars[1]], [cars[3], cars[4]]):
    ps = []; xo = 0.0
    for c, _ in pair:
        ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0)[0], dx=xo, flip=c["flip"], carlen=c["length"]); xo += c["length"] + 0.6
    imgs.append(R.ortho_view(ps, "side", 2400, int(2400 * 5.2 / (xo + 0.4)), -0.4, xo, -0.2, 5.0, camlight=0.3))
dc = Image.new("RGB", (2400, sum(i.height for i in imgs)), "white"); y = 0
for i in imgs: dc.paste(i, (0, y)); y += i.height
dc.save(f"{OUT}/e257-500_doors_check.png")
# cab interior through the windscreen, and car 3 with its doors open
inside = R.three_quarter(R.place(R.load_glb(f"{D}/{cars[0][0]['file']}.glb")[0]), 1200, 900, tgt=(2.4, 2.2, 0.0), eye=(-0.9, 3.4, 0.0), fov=50, camlight=0.4)
c3 = cars[2][0]
mid = R.three_quarter(R.place(R.load_glb(f"{D}/{c3['file']}.glb", doors=1.0, sides=("left",))[0]), 1200, 900, tgt=(4.0, 2.0, 0.0), eye=(-3.0, 3.0, 8.0), fov=40, camlight=0.3)
im = Image.new("RGB", (2400, 900), "white"); im.paste(inside, (0, 0)); im.paste(mid, (1200, 0)); im.save(f"{OUT}/e257-500_cab_details.png")
# grey base set
R.three_quarter(parts_for(cars[:3], BD), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2).save(f"{OUT}/e257-500_base_cab.png")
print("ok")
