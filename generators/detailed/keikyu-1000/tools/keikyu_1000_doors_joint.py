"""Doors fully open on a middle car and a cab car, and the joint between car 1 and car 2 from both sides.
usage: xvfb-run -a python3 doors_joint.py SET_DIR OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
a = R.ortho_view(R.load_glb(f"{D}/car02_deha_m1u.glb", doors=1.0)[0], "side", 1600, 420, -0.2, 18.2, -0.1, 4.6, camlight=0.3)
b = R.ortho_view(R.load_glb(f"{D}/car01_deha_m2uc.glb", doors=1.0)[0], "side", 1600, 420, -0.2, 18.2, -0.1, 4.6, camlight=0.3)
p = R.place(R.load_glb(f"{D}/car01_deha_m2uc.glb")[0], dx=0.0, carlen=18.0) + R.place(R.load_glb(f"{D}/car02_deha_m1u.glb")[0], dx=18.0, carlen=18.0)
j1 = R.three_quarter(p, 800, 600, tgt=(18.0, 2.0, 1.4), eye=(15.0, 2.6, 5.0), fov=40, camlight=0.3)
j2 = R.three_quarter(p, 800, 600, tgt=(18.0, 2.0, -1.4), eye=(21.5, 1.4, -5.0), fov=40, camlight=0.3)
sh = Image.new("RGB", (1600, 40 + 420 * 2 + 600), "white"); d = ImageDraw.Draw(sh)
d.text((10, 8), "Keikyu New 1000: doors fully open (car 2, car 1), and the joint between car 1 and car 2 from both sides", fill=(20, 20, 20), font=f)
sh.paste(a, (0, 40)); sh.paste(b, (0, 460)); sh.paste(j1, (0, 880)); sh.paste(j2, (800, 880)); sh.save(OUT)
