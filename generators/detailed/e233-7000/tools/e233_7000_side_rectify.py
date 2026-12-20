"""Finds the window outlines on a side photo and fits a homography from the car side (x along the car, z height)
to the photo, so the photo can be laid flat over an orthographic side render.
usage: python3 e233_7000_side_rectify.py PHOTO "x0,x1,y0,y1:mx0,mx1;..." OUT.json
Each item: a rough photo box round one window, then the model window's x range; window height is 2.00 to 2.92 m."""
import sys, json, numpy as np, cv2
from PIL import Image
PH, SPEC, OUT = sys.argv[1:4]
a = np.asarray(Image.open(PH).convert("L")).astype(int)
src, dst = [], []
for item in SPEC.split(";"):
    box, mx = item.split(":"); x0, x1, y0, y1 = map(int, box.split(",")); m0, m1 = map(float, mx.split(","))
    sub = a[y0:y1, x0:x1]; body = np.median(sub[:6])
    mask = sub < body * 0.62
    ys, xs = np.nonzero(mask)
    # keep the largest blob
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); X, Y, W, H = st[k, :4]
    L, R, T, B = x0 + X, x0 + X + W, y0 + Y, y0 + Y + H
    print(item, "->", L, R, T, B)
    # corners: model (x, z) -> photo (px, py); vertical edges of a perspective box are near-vertical, so use the box corners
    for (mxv, mz), (px, py) in (((m0, 2.92), (L, T)), ((m1, 2.92), (R, T)), ((m0, 2.00), (L, B)), ((m1, 2.00), (R, B))):
        src.append((mxv, mz)); dst.append((px, py))
Hm, _ = cv2.findHomography(np.array(src, np.float64), np.array(dst, np.float64), 0)
pr = cv2.perspectiveTransform(np.array(src, np.float64)[None], Hm)[0]
print("mean err px", np.sqrt(((pr - np.array(dst)) ** 2).sum(1)).mean().round(2))
json.dump(dict(H=Hm.tolist()), open(OUT, "w"))
