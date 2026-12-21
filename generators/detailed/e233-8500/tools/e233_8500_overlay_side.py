"""Lays the K.Y. Chung side drawing (cars 1 to 5) over the model at true scale, one row per car.
Scale: the mid car bodies (53 to 948 px on the drawing) = 0.15 to 19.85 m, 45.43 px per metre. Height: the middle of
the side windows on the drawing = the middle of the model's windows (2.46 m); the drawing's windows are a little taller. The drawing shows car 1 with its cab on the right, so car 1 is turned round.
usage: xvfb-run -a python3 e233_8000_overlay_side.py RENDER_DIR GLBDIR DRAWING OUTPREFIX"""
import sys; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D, DR, OUT = sys.argv[2:5]
dr = Image.open(DR).convert("RGB")
PXM = (948 - 53) / 19.70; X0 = 53 - 0.15 * PXM
ROWS = [("car01_kuha_e233_8570", True, 148), ("car02_moha_e233_8570", False, 423), ("car03_moha_e232_8570", False, 648),
        ("car04_moha_e233_8770", False, 923), ("car05_moha_e232_8770", False, 1148)]   # top row of the side windows
S = 2; ZLO, ZHI = -0.3, 4.6
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
except Exception: f = ImageFont.load_default()
W = int(20.6 * PXM * S); H = int((ZHI - ZLO) * PXM * S)
sheets = []
for name, flip, y0 in ROWS:
    rail = y0 + 22.5 + 2.46 * PXM
    parts = R.place(R.load_glb(f"{D}/{name}.glb")[0], flip=flip)
    model = R.ortho_view(parts, "side", W, H, -0.3, 20.3, ZLO, ZHI, camlight=0.3)
    # crop the drawing to the same window
    l = X0 + (-0.3) * PXM; r = X0 + 20.3 * PXM; t = rail - ZHI * PXM; b = rail - ZLO * PXM
    d = dr.crop((int(round(l)), int(round(t)), int(round(r)), int(round(b)))).resize((W, H), Image.LANCZOS)
    blend = Image.blend(d, model, 0.5)
    edge = model.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 60 else 0)
    outl = d.copy(); outl.paste((0, 60, 255), mask=edge)
    row = Image.new("RGB", (W, H * 2 + 40), "white"); row.paste(blend, (0, 40)); row.paste(outl, (0, H + 40))
    ImageDraw.Draw(row).text((8, 8), f"{name}: top, 50% blend of drawing and model; below, model outline (blue) on the drawing", fill=(20, 20, 20), font=f)
    sheets.append(row)
full = Image.new("RGB", (W, sum(s.height for s in sheets)), "white"); y = 0
for s in sheets: full.paste(s, (0, y)); y += s.height
full.save(f"{OUT}_all.png")
sheets[0].save(f"{OUT}_car1.png"); sheets[1].save(f"{OUT}_car2.png")
print("px/m", round(PXM, 2))
