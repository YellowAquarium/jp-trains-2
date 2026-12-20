"""Lays the head-on photo of set 138 over a head-on render of car 10 (orthographic, 222.2 px per metre).
The photo is scaled and shifted so the green band's top and bottom edges and the outer edges of the white
pillars at band height match the model.  usage: xvfb-run -a python3 e233_7000_front_overlay.py GLBDIR PHOTO OUT.png"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render as R
from PIL import Image, ImageFilter
D, PH, OUT = sys.argv[1:4]
form = json.load(open(f"{D}/formation.json"))
ps = R.place(R.load_glb(f"{D}/{form[0]['file']}.glb")[0], dx=0.0, flip=form[0]["flip"])
W, H = 800, 900; x0, x1, y0, y1 = -1.8, 1.8, -0.2, 3.85
m = R.ortho_view(ps, "front", W, H, x0, x1, y0, y1, camlight=0.4)
sil = R.ortho_view(ps, "front", W, H, x0, x1, y0, y1, flat=(1, 1, 1), bg=(0, 0, 0), skip_glass=True)
m.save(OUT.replace(".png", "_model.png"))
# photo features (px): pillar outer edges at band height, band top and bottom
PL, PR, BT, BB = [float(v) for v in os.environ.get("PHOTO", "298 793 437 512").split()]
# model features (px) measured on the render
ML, MR, MT, MB = [float(v) for v in os.environ.get("MODEL", "0 0 0 0").split()]
ph = Image.open(PH).convert("RGB")
sx = (MR - ML) / (PR - PL); sy = (MB - MT) / (BB - BT)
big = ph.resize((int(ph.width * sx), int(ph.height * sy)), Image.LANCZOS)
canvas = Image.new("RGB", (W, H), "white")
canvas.paste(big, (int(round(ML - PL * sx)), int(round(MT - BT * sy))))
blend = Image.blend(canvas, m, 0.5)
edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
outl = canvas.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
sheet = Image.new("RGB", (W * 3 + 40, H), "white")
sheet.paste(canvas, (0, 0)); sheet.paste(blend, (W + 20, 0)); sheet.paste(outl, (2 * W + 40, 0)); sheet.save(OUT)
print("scale", round(sx, 3), round(sy, 3))
