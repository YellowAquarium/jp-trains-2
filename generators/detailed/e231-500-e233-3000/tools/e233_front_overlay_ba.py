"""Front view of a cab car before and after, each laid half and half over the small front view in the K.Y. Chung
E233-5000 drawing (same cab; 44.90 px per metre, centre column 1090, rail at row 280).
usage: xvfb-run -a python3 e233_front_overlay_ba.py DRAWING.png BEFORE.glb AFTER.glb OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
DR, a, b, out = sys.argv[1:5]
k = 44.90; ref = Image.open(DR).convert("RGB")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
fx0, fx1, fz0, fz1 = -1.65, 1.65, 1.6, 3.9
ims = []
for p in (a, b):
    fr = R.ortho_view(R.load_glb(p)[0], "front", int((fx1 - fx0) * k * 8), int((fz1 - fz0) * k * 8), fx0, fx1, fz0, fz1, camlight=0.4)
    crop = ref.crop(tuple(int(round(v)) for v in (1090 + fx0 * k, 280 - fz1 * k, 1090 + fx1 * k, 280 - fz0 * k))).resize(fr.size, Image.LANCZOS)
    ims.append((fr, Image.blend(fr.convert("RGB"), crop, 0.5)))
W, H = ims[0][0].size
S = Image.new("RGB", (2 * W, 2 * H + 80), "white"); d = ImageDraw.Draw(S)
for c, (t, (fr, bl)) in enumerate(zip(("Before", "After"), ims)):
    S.paste(fr.convert("RGB"), (c * W, 40)); S.paste(bl, (c * W, H + 80))
    d.text((c * W + 10, 6), f"{t}: front view, upper half", fill=(20, 20, 20), font=f)
    d.text((c * W + 10, H + 46), f"{t}: over the drawing's front view", fill=(20, 20, 20), font=f)
S.save(out)
