"""Lay the user's orange trace (drawn on the photo panel of keikyu-1000_cab_side_vs_024.png) on the photo and the model.
usage: python3 trace_user.py USER_MARKED.png O024.png PHOTO.png OUT.png"""
import sys, numpy as np
from PIL import Image, ImageDraw
UP, OV, PH, OUT = sys.argv[1:5]
x0, x1, y0, y1 = 440, 700, 20, 720
up = Image.open(UP).convert("RGB"); A = np.asarray(up).astype(int)
sc = up.size[1] / (2 * (y1 - y0) + 40)
m = (A[:, :, 0] > 220) & (A[:, :, 1] > 120) & (A[:, :, 1] < 200) & (A[:, :, 2] < 80)
m[int((y1 - y0 + 20) * sc):, :] = False                     # only the line drawn on the photo
mask = Image.fromarray((m * 255).astype(np.uint8)).resize((round(up.size[0] / sc), round(up.size[1] / sc)))
mask = mask.crop((0, 20, x1 - x0, 20 + y1 - y0)).point(lambda v: 255 if v > 90 else 0)
ph = Image.open(PH).convert("RGB").crop((x0, y0, x1, y1)); im = Image.open(OV)
mo = im.crop((x0, 754 + 34 + y0, x1, 754 + 34 + y1))
orange = Image.new("RGB", mask.size, (255, 140, 0))
s = Image.new("RGB", (x1 - x0, 2 * (y1 - y0) + 40), "white"); d = ImageDraw.Draw(s)
for pnl, off in ((ph, 20), (mo, y1 - y0 + 40)):
    pnl = pnl.copy(); pnl.paste(orange, (0, 0), mask); s.paste(pnl, (0, off))
d.text((4, 4), "photo of 024 with your traced edge", fill=(0, 0, 0))
d.text((4, y1 - y0 + 24), "model, same camera, your trace laid on", fill=(0, 0, 0))
s.save(OUT)
