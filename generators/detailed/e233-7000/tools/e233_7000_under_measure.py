"""Measures the underfloor equipment on the K.Y. Chung E233-7000 side drawing: for each column between the bogies,
the lowest dark (grey, unsaturated) pixel below the underframe; runs of columns with a similar bottom become boxes.
Prints (x_start, x_end, bottom z) in car coordinates (x = 0 at the car 10 end).  usage: python3 e233_7000_under_measure.py DRAWING"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
KC, C0 = 44.92, 500.6
CARS = {"car10": 280, "car09": 555, "car08": 780, "car07": 1005, "car05": 1280}
r, g, b = a[..., 0], a[..., 1], a[..., 2]
dark = (np.abs(r - g) < 22) & (np.abs(g - b) < 22) & (r < 150)
for name, rail in CARS.items():
    top = int(round(rail - 0.95 * KC)); bot = int(round(rail - 0.25 * KC))
    cols = []
    for col in range(int(C0 - 10 * KC), int(C0 + 10 * KC)):
        x = 10 - (col - C0) / KC
        if 1.4 < x < 4.8 or 15.2 < x < 18.6 or x < 0.6 or x > 19.4: continue
        ys = np.nonzero(dark[top:bot, col])[0]
        zb = (rail - (top + ys.max())) / KC if len(ys) else None
        cols.append((x, zb))
    cols.sort()
    runs = []; cur = None
    for x, zb in cols:
        if zb is None or zb > 0.93:
            if cur: runs.append(cur); cur = None
            continue
        if cur and abs(zb - cur[2]) < 0.05 and x - cur[1] < 0.06:
            cur[1] = x; cur[2] = min(cur[2], zb) if False else (cur[2] * cur[3] + zb) / (cur[3] + 1); cur[3] += 1
        else:
            if cur: runs.append(cur)
            cur = [x, x, zb, 1]
    if cur: runs.append(cur)
    print(name, [(round(s, 2), round(e, 2), round(z, 2)) for s, e, z, n in runs if e - s > 0.12])
