"""Views of the curved nose to compare with the cab photos: three-quarter (like the platform photo of Y-33),
side, from above and head-on. usage: xvfb-run -a python3 e217_nose.py GLBDIR OUTDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
ps = R.place(R.load_glb(f"{D}/car_p4_kuha_e217_2000.glb")[0])
v = [R.three_quarter(ps, 900, 700, tgt=(1.2, 2.0, 0.3), eye=(-6.0, 2.2, 4.5), fov=36, camlight=0.3),
     R.three_quarter(ps, 900, 700, tgt=(1.2, 2.2, 0.0), eye=(1.2, 2.2, 9.0), fov=30, camlight=0.3),
     R.three_quarter(ps, 900, 700, tgt=(1.2, 2.0, 0.0), eye=(1.0, 12.0, 0.01), fov=24, camlight=0.3),
     R.three_quarter(ps, 900, 700, tgt=(0.0, 2.0, 0.0), eye=(-12.0, 2.0, 0.01), fov=20, camlight=0.3)]
im = Image.new("RGB", (1800, 1400), "white")
for i, a in enumerate(v): im.paste(a, ((i % 2) * 900, (i // 2) * 700))
im.save(f"{OUT}/e217_nose_views.png"); print("ok")
