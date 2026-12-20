"""Reads the underfloor equipment outline of each car off the K.Y. Chung E233-5000 side drawing (see e233_5000_overlay.py
for the scale) and prints it as box spans in car coordinates: (x0, x1, bottom height in m), x = 0 at the car's front
(Soga) end. Only the boxes between the bogies are read; the bogies come from the kit.
usage: python3 e233_5000_underfloor_from_drawing.py DRAWING.png"""
import sys, json, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
k = 44.90
grey = (np.abs(a[:, :, 0] - a[:, :, 1]) < 22) & (np.abs(a[:, :, 1] - a[:, :, 2]) < 22) & (a.max(2) < 160)
out = {}
for car, rail in (("car10", 279.9), ("car09", 554.9), ("car08", 779.9), ("car06", 1004.9), ("car05", 1279.9)):
    top = int(round(rail - 0.93 * k)); bot = int(round(rail - 0.25 * k))
    bottoms = []
    for X in np.arange(4.45, 15.56, 0.05):          # car x, between the bogies (bogie centres 3.1 and 16.9)
        col = int(round(500.5 + (10 - X) * k))
        rows = np.where(grey[top:bot, col])[0]
        bottoms.append(None if len(rows) == 0 else round((rail - (top + rows.max() + 0.5)) / k, 2))
    spans = []; xs = np.arange(4.45, 15.56, 0.05)
    for X, z in zip(xs, bottoms):
        if z is None or z > 0.90: continue
        zq = round(z / 0.04) * 0.04
        if spans and abs(spans[-1][2] - zq) < 0.05 and X - spans[-1][1] < 0.11: spans[-1][1] = X + 0.05
        else: spans.append([X, X + 0.05, zq])
    spans = [(round(s[0], 2), round(s[1], 2), round(s[2], 2)) for s in spans if s[1] - s[0] >= 0.25]
    out[car] = spans; print(car, spans)
json.dump(out, open(sys.argv[2], "w")) if len(sys.argv) > 2 else None
