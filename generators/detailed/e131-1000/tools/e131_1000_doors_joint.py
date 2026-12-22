import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
a = R.ortho_view(R.load_glb(f"{D}/car02_moha_e131_1000.glb", doors=1.0)[0], "side", 1600, 380, -0.2, 20.2, -0.1, 4.6, camlight=0.3)
b = R.ortho_view(R.load_glb(f"{D}/car01_kumoha_e131_1000.glb", doors=1.0)[0], "side", 1600, 380, -0.2, 20.2, -0.1, 4.6, camlight=0.3)
p = R.place(R.load_glb(f"{D}/car01_kumoha_e131_1000.glb")[0], dx=0.0, flip=False) + R.place(R.load_glb(f"{D}/car02_moha_e131_1000.glb")[0], dx=20.0, flip=False)
j1 = R.three_quarter(p, 800, 600, tgt=(20.0, 2.0, 1.4), eye=(17.0, 2.6, 5.0), fov=40, camlight=0.3)
j2 = R.three_quarter(p, 800, 600, tgt=(20.0, 2.0, -1.4), eye=(23.5, 1.4, -5.0), fov=40, camlight=0.3)
sh = Image.new("RGB", (1600, 40 + 380 * 2 + 600 + 40), "white"); d = ImageDraw.Draw(sh)
d.text((10, 8), "E131-1000: doors fully open (car 2, car 1), and the joint between car 1 and car 2 from both sides", fill=(20, 20, 20), font=f)
sh.paste(a, (0, 40)); sh.paste(b, (0, 420)); sh.paste(j1, (0, 800 + 40)); sh.paste(j2, (800, 800 + 40)); sh.save(OUT)
# cab top and roof corners from above, both cab cars, and the pantograph
q = []
for fn, fl in (("car01_kumoha_e131_1000", False), ("car03_kuha_e130_1000", False)):
    c = R.load_glb(f"{D}/{fn}.glb")[0]
    q.append(R.three_quarter(c, 800, 600, tgt=(0.6, 3.1, 0.0), eye=(-3.2, 5.2, 3.4), fov=44, camlight=0.3))
pc = R.load_glb(f"{D}/car02_moha_e131_1000.glb")[0]
q.append(R.three_quarter(pc, 800, 600, tgt=(17.35, 4.0, 0.0), eye=(13.0, 5.4, 5.5), fov=40, camlight=0.3))
q.append(R.three_quarter(R.load_glb(f"{D}/car01_kumoha_e131_1000.glb")[0], 800, 600, tgt=(0.4, 0.9, 0.0), eye=(-3.0, 0.6, 2.2), fov=44, camlight=0.3))
s2 = Image.new("RGB", (1600, 40 + 1200), "white"); d2 = ImageDraw.Draw(s2)
d2.text((10, 8), "E131-1000: cab tops (car 1, car 3), pantograph on car 2, lower front of car 1", fill=(20, 20, 20), font=f)
for i, im in enumerate(q): s2.paste(im, ((i % 2) * 800, 40 + (i // 2) * 600))
s2.save(OUT.replace(".png", "_tops.png"))
