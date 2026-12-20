"""Lays the K.Y. Chung (Nanyue Express) E233-0 side drawing over the model side-on at true scale.
Scale 45.5 px per metre (body 19.7 m long = 896 px); each row's body starts (x = 0.15 m) at column 52.5 and its
rail (wheel bottoms) is at the row given below. The Green cars are drawn about 2% longer (918 px), so on their rows
the drawing is scaled to the 19.7 m body: 46.6 px per metre, centred on column 512. The drawing shows cars 1 to 7 with car 1's cab at the right.
usage: xvfb-run -a python3 e233_0_overlay_side.py GLBDIR DRAWING OUTDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, REF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
STD, GRN = (45.5, 52.5 - 0.15 * 45.5), (46.6, 512 - 10 * 46.6)   # (px per metre, column of x = 0)
ROWS = {"car01_kuha_e233_0": (281, True, STD), "car02_moha_e233_0": (556, False, STD), "car03_moha_e232_0": (781, False, STD),
        "car04_saro_e233_0": (1030, False, GRN), "car05_saro_e232_0": (1280, False, GRN), "car06_saha_e233_500": (1505, False, STD),
        "car07_moha_e233_200": (1781, False, STD)}
ref = Image.open(REF).convert("RGB")
sx0, sx1, sz0, sz1 = -0.4, 20.6, -0.1, 4.6
for name, (rail, flip, (k, col0)) in ROWS.items():
    if len(sys.argv) > 4 and not any(name.startswith(a) for a in sys.argv[4:]): continue
    car = R.place(R.load_glb(f"{D}/{name}.glb")[0], flip=flip)
    im = R.ortho_view(car, "side", int((sx1 - sx0) * 45.5 * 3), int((sz1 - sz0) * 45.5 * 3), sx0, sx1, sz0, sz1, camlight=0.3)
    crop = ref.crop((col0 + sx0 * k, rail - sz1 * 45.5, col0 + sx1 * k, rail - sz0 * 45.5)).resize(im.size, Image.LANCZOS)
    sh = Image.new("RGB", (im.width, im.height * 2 + 10), "white")
    sh.paste(Image.blend(im.convert("RGB"), crop, 0.5), (0, 0)); sh.paste(im.convert("RGB"), (0, im.height + 10))
    sh.save(f"{OUT}/overlay_side_{name.split('_')[0]}.png")
print("ok")
