"""Close-ups of the cab corner, both sides, to check the stripes run from the face round the corner onto the side.
usage: xvfb-run -a python3 e217_corner.py GLBDIR OUTDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
ps = R.place(R.load_glb(f"{D}/car_p4_kuha_e217_2000.glb")[0])
a = R.three_quarter(ps, 1000, 800, tgt=(0.8, 1.7, 0.6), eye=(-4.5, 2.3, 4.0), fov=40, camlight=0.3)
b = R.three_quarter(ps, 1000, 800, tgt=(0.8, 1.7, -0.6), eye=(-4.5, 2.3, -4.0), fov=40, camlight=0.3)
im = Image.new("RGB", (2000, 800), "white"); im.paste(a, (0, 0)); im.paste(b, (1000, 0)); im.save(f"{OUT}/e217_cab_corner.png")
print("ok")
