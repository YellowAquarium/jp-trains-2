"""Door check (cars 10, 9 and 5 with the left side doors open) and a three-quarter view of the grey base set.
usage: xvfb-run -a python3 e233_7000_extra_renders.py RENDER_DIR COLOUR_DIR BASE_DIR OUT_PREFIX"""
import sys, json; sys.path.insert(0, sys.argv[1])
import render as R
D, BD, OUT = sys.argv[2:5]
form = json.load(open(f"{D}/formation.json"))
ps = []
for i, c in enumerate([form[0], form[1], form[5]]):
    ps += R.place(R.load_glb(f"{D}/{c['file']}.glb", doors=1.0, sides=("left",))[0], dx=i * 21.0, flip=c["flip"])
R.ortho_view(ps, "side", 2400, 270, -0.5, 62.5, -0.2, 5.0, camlight=0.3).save(f"{OUT}_doors_check.png")
bf = json.load(open(f"{BD}/formation.json")); ps = []
for i, c in enumerate(bf[:3]):
    ps += R.place(R.load_glb(f"{BD}/{c['file']}.glb")[0], dx=20.0 * i, flip=c["flip"])
R.three_quarter(ps, 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2).save(f"{OUT}_base_cab.png")
print("ok")
