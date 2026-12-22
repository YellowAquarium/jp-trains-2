"""Door and joint check for an E131 set: car 2 with every door open from both sides, and the joint between cars 1 and
2 from both sides. usage: xvfb-run -a python3 e131_doors_joint.py SET_DIR OUT.png"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, OUT = sys.argv[1:3]
form = json.load(open(f"{D}/formation.json"))
f1, f2 = form[0]["file"], form[1]["file"]
c2 = R.load_glb(f"{D}/{f2}.glb", doors=1.0)[0]
if form[1]["flip"]: c2 = R.place(c2, flip=True)
a = R.three_quarter(c2, 900, 600, tgt=(10.0, 1.8, 0.0), eye=(2.0, 3.0, 12.0), fov=50, camlight=0.3)
b = R.three_quarter(c2, 900, 600, tgt=(10.0, 1.8, 0.0), eye=(18.0, 3.0, -12.0), fov=50, camlight=0.3)
p = R.place(R.load_glb(f"{D}/{f1}.glb")[0]) + R.place(R.load_glb(f"{D}/{f2}.glb")[0], dx=20.0, flip=form[1]["flip"])
j1 = R.three_quarter(p, 900, 600, tgt=(20.0, 2.2, 1.4), eye=(18.0, 2.6, 5.0), fov=40, camlight=0.3)
j2 = R.three_quarter(p, 900, 600, tgt=(20.0, 2.2, -1.4), eye=(22.0, 3.4, -5.0), fov=40, camlight=0.3)
sh = Image.new("RGB", (1800, 1200), "white")
for im, xy in ((a, (0, 0)), (b, (900, 0)), (j1, (0, 600)), (j2, (900, 600))): sh.paste(im, xy)
sh.save(OUT)
