"""Lays the K.Y. Chung E233-5000 side drawing over the model at true scale.
usage: xvfb-run -a python3 e233_5000_overlay.py GLBDIR DRAWING.png OUTDIR
The drawing (1200 x 1300 px) shows cars 10, 9, 8, 6 and 5 from the right-hand side, front (Soga end) at the right,
at 44.90 px per metre (door spacing 5.03 m = 226 px). Every car's centre is at column 500.5; car 10's face at 949.5.
Rail rows, from the top of the lower red band (1.78 m): car 10 279.9, car 9 554.9, car 8 779.9, car 6 1004.9,
car 5 1279.9. The small front view is centred on column 1090, rail at row 280.
Each overlay is the model turned round to match, blended half and half with the drawing; *_diff.png marks where
they differ (bright = different)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageChops
D, DR, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
k = 44.90; S = 4
ref = Image.open(DR).convert("RGB")
form = {c["file"].split("_")[0]: c["file"] for c in json.load(open(f"{D}/formation.json"))}
sx0, sx1, sz0, sz1 = -0.4, 20.6, -0.1, 5.2
sheets = []
for car, rail in (("car10", 279.9), ("car09", 554.9), ("car08", 779.9), ("car06", 1004.9), ("car05", 1279.9)):
    parts = R.place(R.load_glb(f"{D}/{form[car]}.glb")[0], flip=True)
    im = R.ortho_view(parts, "side", int((sx1 - sx0) * k * S), int((sz1 - sz0) * k * S), sx0, sx1, sz0, sz1, camlight=0.3)
    col = lambda X: 500.5 + (X - 10) * k
    box = (col(sx0), rail - sz1 * k, col(sx1), rail - sz0 * k)
    crop = ref.crop(tuple(int(round(v)) for v in box)).resize(im.size, Image.LANCZOS)
    b = Image.blend(im.convert("RGB"), crop, 0.5); b.save(f"{OUT}/overlay_side_{car}.png"); sheets.append(b)
    ImageChops.difference(im.convert("RGB"), crop).save(f"{OUT}/overlay_side_{car}_diff.png")
w = sheets[0].width // 2
sh = Image.new("RGB", (w, sum(s.height // 2 for s in sheets)), "white"); y = 0
for s in sheets: sh.paste(s.resize((w, s.height // 2)), (0, y)); y += s.height // 2
sh.save(f"{OUT}/overlay_side_all.png")
cab = R.load_glb(f"{D}/{form['car10']}.glb")[0]
fx0, fx1, fz0, fz1 = -1.65, 1.65, -0.1, 3.9
fr = R.ortho_view(cab, "front", int((fx1 - fx0) * k * 6), int((fz1 - fz0) * k * 6), fx0, fx1, fz0, fz1, camlight=0.4)
crop = ref.crop(tuple(int(round(v)) for v in (1090 + fx0 * k, 280 - fz1 * k, 1090 + fx1 * k, 280 - fz0 * k))).resize(fr.size, Image.LANCZOS)
Image.blend(fr.convert("RGB"), crop, 0.5).save(f"{OUT}/overlay_front_drawing.png")
print("ok")
