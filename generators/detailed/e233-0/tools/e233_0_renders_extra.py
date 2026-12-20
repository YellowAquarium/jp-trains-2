"""Extra renders for the E233-0: the Green cars, the door check and the grey base set.  usage: xvfb-run -a python3 e233_0_renders_extra.py FULLDIR BASEDIR OUT_PREFIX"""
import sys, json; sys.path.insert(0, '.')
import render as R
from PIL import Image
D, BD, OUT = sys.argv[1:4]
form = json.load(open(f"{D}/formation.json"))
cars = [(c, 20.0 * i) for i, c in enumerate(form)]
def parts(sel, d=D, **kw):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{d}/{c['file']}.glb", **kw)[0], dx=x0, flip=c["flip"])
    return ps
# Green cars and their neighbours, three-quarter
gc = cars[6:10]
R.three_quarter(parts(gc), 1600, 900, tgt=(gc[1][1] + 14, 2.1, 0.0), eye=(gc[1][1] - 6, 3.6, 19.0), fov=50, camlight=0.2).save(f"{OUT}_green_cars.png")
# doors: cab car, Green car, intermediate car, left side open
ps = []
for i, (c, _) in enumerate([cars[0], cars[7], cars[1]]):
    ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=("left",))[0], dx=i * 21.0, flip=c["flip"])
R.ortho_view(ps, "side", 2400, 300, -0.5, 62.5, -0.2, 5.0, camlight=0.3).save(f"{OUT}_doors_check.png")
R.three_quarter(parts(cars[:3], BD), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2).save(f"{OUT}_base_cab.png")
print("ok")
