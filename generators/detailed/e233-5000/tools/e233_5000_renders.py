"""Door check and grey base preview for the E233-5000 set.  usage: xvfb-run -a python3 e233_5000_renders.py GLBDIR BASEDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
D, BD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
form = json.load(open(f"{D}/formation.json"))
cars = [(c, 20.0 * i) for i, c in enumerate(form)]
def parts_for(sel, d=D):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{d}/{c['file']}.glb")[0], dx=x0, flip=c["flip"])
    return ps
ps = []   # cab car, car 9 and car 5 (two pantographs), left side doors open
for i, (c, _) in enumerate([cars[0], cars[1], cars[5]]):
    ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=("left",))[0], dx=i * 21.0, flip=c["flip"])
R.ortho_view(ps, "side", 2400, 270, -0.5, 62.5, -0.2, 5.0, camlight=0.3).save(f"{OUT}/e233-5000_doors_check.png")
R.three_quarter(parts_for(cars[:3], BD), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2).save(f"{OUT}/e233-5000_base_cab.png")
print("ok")
