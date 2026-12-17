"""Close-up of the stripes where the cab face meets the side, both corners of each cab car.
usage: xvfb-run -a python3 e231_1000_corner.py GLBDIR OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]
cars = [("car15_kuha_e231_8000", "Car 15"), ("car10_kuha_e231_8500", "Car 10"), ("car11_kuha_e230_6000", "Car 11"), ("car01_kuha_e230_8000", "Car 1")]
W, H = 800, 520
try: f = ImageFont.truetype("/usr/share/fonts/truetype/inter/Inter-Regular.ttf", 24)
except Exception: f = ImageFont.load_default()
sheet = Image.new("RGB", (2 * W, len(cars) * (H + 36)), "white"); dr = ImageDraw.Draw(sheet)
for i, (name, label) in enumerate(cars):
    c = R.load_glb(f"{D}/{name}.glb")[0]
    for k, s in enumerate((1, -1)):
        im = R.three_quarter(c, W, H, tgt=(0.5, 1.6, s * 1.3), eye=(-3.4, 2.0, s * 3.6), fov=30, camlight=0.2)
        sheet.paste(im, (k * W, i * (H + 36) + 36))
        dr.text((k * W + 10, i * (H + 36) + 6), f"{label}, {'left' if s > 0 else 'right'} corner", fill=(40, 40, 40), font=f)
sheet.save(OUT)
