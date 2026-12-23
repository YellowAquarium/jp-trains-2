import sys, os, json; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image
D, OUT, a, b = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
form = json.load(open(f"{D}/formation.json"))
f1, f2 = form[a], form[b]
c2 = R.place(R.load_glb(f"{D}/{f2['file']}.glb", doors=1.0)[0], flip=f2["flip"])
A1 = R.three_quarter(c2, 900, 600, tgt=(10.0, 1.8, 0.0), eye=(2.0, 3.0, 12.0), fov=50, camlight=0.3)
B1 = R.three_quarter(c2, 900, 600, tgt=(10.0, 1.8, 0.0), eye=(18.0, 3.0, -12.0), fov=50, camlight=0.3)
p = R.place(R.load_glb(f"{D}/{f1['file']}.glb")[0], flip=f1["flip"]) + R.place(R.load_glb(f"{D}/{f2['file']}.glb")[0], dx=20.0 + f2.get("gap", 0.0), flip=f2["flip"])
j1 = R.three_quarter(p, 900, 600, tgt=(20.0, 2.2, 1.4), eye=(18.0, 2.6, 5.0), fov=40, camlight=0.3)
j2 = R.three_quarter(p, 900, 600, tgt=(20.0, 2.2, -1.4), eye=(22.0, 3.4, -5.0), fov=40, camlight=0.3)
sh = Image.new("RGB", (1800, 1200), "white")
for im, xy in ((A1, (0, 0)), (B1, (900, 0)), (j1, (0, 600)), (j2, (900, 600))): sh.paste(im, xy)
sh.save(OUT)
