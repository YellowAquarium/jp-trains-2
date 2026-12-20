"""Lays the K.Y. Chung (Nanyue Express) E233-7000 side drawing over the model at true scale.
The drawing: 44.92 px per metre (passenger door spacing), every car centred on column 500.6, car 10 end at the right,
so each car is turned round to match. Rail (wheel bottom) rows: car 10 280, car 9 555, car 8 780, car 7 1005, car 5 1280.
usage: xvfb-run -a python3 e233_7000_drawing_overlay.py GLBDIR DRAWING OUTDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageFilter
D, REF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
KC, C0, S = 44.92, 500.6, 4
CARS = [("car10_kuha_e233_7000", 280), ("car09_moha_e233_7400", 555), ("car08_moha_e232_7400", 780),
        ("car07_saha_e233_7200", 1005), ("car05_moha_e233_7000", 1280)]
ref = Image.open(REF).convert("RGB")
x0, x1, z0, z1 = -0.6, 20.8, -0.1, 4.9
W, H = int((x1 - x0) * KC * S), int((z1 - z0) * KC * S)
rows = []
for car, rail in CARS:
    ps = R.place(R.load_glb(f"{D}/{car}.glb")[0], flip=True)
    m = R.ortho_view(ps, "side", W, H, x0, x1, z0, z1, camlight=0.3)
    sil = R.ortho_view(ps, "side", W, H, x0, x1, z0, z1, flat=(1, 1, 1), bg=(0, 0, 0), skip_glass=True)
    crop = ref.crop((round(C0 + (x0 - 10) * KC), round(rail - z1 * KC), round(C0 + (x1 - 10) * KC), round(rail - z0 * KC))).resize((W, H), Image.LANCZOS)
    blend = Image.blend(crop, m, 0.5)
    edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
    outl = crop.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
    sh = Image.new("RGB", (W, 2 * H + 10), "white"); sh.paste(blend, (0, 0)); sh.paste(outl, (0, H + 10))
    sh.save(f"{OUT}/overlay_drawing_{car.split('_')[0]}.png"); rows.append(sh)
print("ok", W, H)
