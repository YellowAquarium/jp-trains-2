"""Check renders for the E231-1000 against the user's side drawing.  usage: xvfb-run -a python3 e231_1000_check.py GLBDIR DRAWING OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageOps
O, DRW, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
dr = Image.open(DRW).convert("RGB")
rows = [("car01_kuha_e230_8000", False, (240, 92, 1165, 282)), ("car02_moha_e230_3500", True, (240, 318, 1165, 508)),
        ("car03_moha_e231_1500", True, (240, 555, 1165, 783)), ("car04_saro_e230_1000", True, (232, 838, 1172, 1032)),
        ("car05_saro_e231_1000", True, (232, 1088, 1172, 1282)), ("car07_saha_e231_1000", True, (240, 1343, 1165, 1533))]
W = 1400; out = []
for name, mirror, box in rows:
    parts = R.load_glb(f"{O}/{name}.glb")[0]
    img = R.ortho_view(parts, "side", W, 300, -0.3, 20.3, -0.1, 5.25, camlight=0.3)
    if mirror: img = ImageOps.mirror(img)
    d = dr.crop(box).resize((W, int(W * (box[3] - box[1]) / (box[2] - box[0]))))
    out += [d, img]
H = sum(i.height for i in out); sheet = Image.new("RGB", (W, H), "white"); y = 0
for i in out: sheet.paste(i, (0, y)); y += i.height
sheet.save(f"{OUT}/side_vs_drawing.png")
c = R.load_glb(f"{O}/car15_kuha_e231_8000.glb")[0]
fr = R.ortho_view(c, "front", 700, 800, -1.75, 1.75, 0.0, 4.0, camlight=0.4)
d = dr.crop((30, 100, 200, 290)).resize((700, 782))
sh = Image.new("RGB", (1400, 800), "white"); sh.paste(d, (0, 0)); sh.paste(fr, (700, 0)); sh.save(f"{OUT}/front_vs_drawing.png")
c2 = R.load_glb(f"{O}/car14_saha_e231_3000.glb")[0]
R.three_quarter(c + R.place(c2, dx=20.0), eye=(-9.0, 3.0, -8.5), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4).save(f"{OUT}/cab_three_quarter.png")
R.three_quarter(c, W=1000, H=1100, eye=(-7.0, 2.2, 0.0), tgt=(0.0, 2.1, 0.0), fov=36, camlight=0.4).save(f"{OUT}/cab_front.png")
