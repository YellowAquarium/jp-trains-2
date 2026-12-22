"""Cab close-ups of the lead car (three-quarter from the left and right, low angle) for comparing with the photos.
usage: xvfb-run -a python3 e131_800_cabviews.py SET_DIR OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, OUT = sys.argv[1:3]
p = R.place(R.load_glb(f"{D}/car01_kuha_e130_800.glb")[0]) + R.place(R.load_glb(f"{D}/car02_moha_e130_800.glb")[0], dx=20.0)
vs = [dict(tgt=(4.0, 2.0, 0.0), eye=(-7.0, 2.4, 7.5), fov=40), dict(tgt=(4.0, 2.0, 0.0), eye=(-7.0, 2.4, -7.5), fov=40),
      dict(tgt=(1.5, 1.6, 0.0), eye=(-5.0, 0.9, 3.5), fov=40), dict(tgt=(2.0, 3.0, 0.0), eye=(-3.5, 5.2, 4.0), fov=45)]
sh = Image.new("RGB", (1800, 1200), "white")
for i, v in enumerate(vs):
    sh.paste(R.three_quarter(p, 900, 600, camlight=0.25, **v), ((i % 2) * 900, (i // 2) * 600))
sh.save(OUT)
