"""Lays the head-on photo (refs/front_T35.jpg, Commons, 特快青梅, CC BY-SA 4.0) over car 12 head-on at true scale.
Scale from the two headlights (1.84 m apart): 190.8 px per metre, centre column 1047.2, headlights (3.32 m) at row 140.
usage: xvfb-run -a python3 e233_0_overlay_front.py GLBDIR PHOTO OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
D, PH, OUT = sys.argv[1:4]
k, cx, row, zr = 190.8, 1047.2, 140.0, 3.32
fx0, fx1, fz0, fz1 = -1.65, 1.65, 0.9, 3.75
cab = R.load_glb(f"{D}/car12_kuha_e232_0.glb")[0]
fr = R.ortho_view(cab, "front", int((fx1 - fx0) * k * 2), int((fz1 - fz0) * k * 2), fx0, fx1, fz0, fz1, camlight=0.4)
ph = Image.open(PH).convert("RGB")
crop = ph.crop((int(cx + fx0 * k), int(row - (fz1 - zr) * k), int(cx + fx1 * k), int(row + (zr - fz0) * k))).resize(fr.size, Image.LANCZOS)
sheet = Image.new("RGB", (fr.width * 3 + 40, fr.height), "white")
sheet.paste(crop, (0, 0)); sheet.paste(Image.blend(fr.convert("RGB"), crop, 0.5), (fr.width + 20, 0)); sheet.paste(fr.convert("RGB"), (2 * fr.width + 40, 0))
sheet.save(OUT); print("ok", fr.size)
