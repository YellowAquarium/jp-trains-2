"""Reads the underfloor equipment outline of each drawn car off the K.Y. Chung E233-0 side drawing (scale as in
e233_0_overlay_side.py: 45.5 px per metre, x = 0.15 m at column 52.5) and writes it as box spans in car coordinates:
(x0, x1, bottom height in m), x = 0 at the car's front end in the model (the Takao end; the cab end on car 1).
Only the boxes between the bogies are read; the bogies come from the kit. Adapted from the E233-5000 reader.
usage: python3 e233_0_underfloor_from_drawing.py DRAWING.png OUT.json"""
import sys, json, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
k, col0 = 45.5, 52.5 - 0.15 * 45.5
grey = (np.abs(a[:, :, 0] - a[:, :, 1]) < 22) & (np.abs(a[:, :, 1] - a[:, :, 2]) < 22) & (a.max(2) < 160)
out = {}
# car 1 is drawn with its cab (x = 0 in the model) at the right, the others with their Takao end (x = 0) at the left
for car, rail, flip in (("car01", 280.4, True), ("car02", 555.4, False), ("car03", 780.4, False), ("car06", 1505.4, False), ("car07", 1780.4, False)):
    top = int(round(rail - 0.93 * k)); bot = int(round(rail - 0.25 * k))
    xs = np.arange(4.45, 15.56, 0.05); spans = []
    for X in xs:
        col = int(round(col0 + ((20 - X) if flip else X) * k))
        rows = np.where(grey[top:bot, col])[0]
        z = None if len(rows) == 0 else round((rail - (top + rows.max() + 0.5)) / k, 2)
        if z is None or z > 0.90: continue
        zq = round(z / 0.04) * 0.04
        if spans and abs(spans[-1][2] - zq) < 0.05 and X - spans[-1][1] < 0.11: spans[-1][1] = X + 0.05
        else: spans.append([X, X + 0.05, zq])
    out[car] = [(round(s[0], 2), round(s[1], 2), round(s[2], 2)) for s in spans if s[1] - s[0] >= 0.25]
    print(car, out[car])
json.dump(out, open(sys.argv[2], "w"))
