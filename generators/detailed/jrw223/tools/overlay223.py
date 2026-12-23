"""Overlay a model view on a reference picture at true scale.
usage: xvfb-run -a python3 overlay223.py RENDER_DIR CAR.glb front|side PHOTO OUT.png PXPERM CX_PX RAIL_PX [FLIP] [MIRROR]
front: CX_PX = picture x of the car centre line; side: CX_PX = picture x of model x = 0 (front coupler face).
The model is drawn as a red outline of its silhouette plus a 45% see-through copy."""
import sys; sys.path.insert(0, sys.argv[1])
import render as R, numpy as np
from PIL import Image, ImageFilter, ImageChops
glb, kind, photo, out = sys.argv[2:6]
s, cx, rail = float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])
flip = len(sys.argv) > 9 and sys.argv[9] == "1"
mirror = len(sys.argv) > 10 and sys.argv[10] == "1"
parts = R.place(R.load_glb(glb)[0], flip=flip)
ph = Image.open(photo).convert("RGB")
if mirror: ph = ph.transpose(Image.FLIP_LEFT_RIGHT)
if kind == "front":
    x0, x1, y0, y1 = -1.8, 1.8, -0.2, 4.2
else:
    x0, x1, y0, y1 = -0.5, 20.5, -0.2, 4.2
W, H = int((x1 - x0) * s), int((y1 - y0) * s)
im = R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, camlight=0.4)
ox, oy = int(round(cx + x0 * s)), int(round(rail - y1 * s))
canvas = ph.copy()
mask = Image.fromarray(((np.asarray(im.convert("L")) < 250) * 255).astype(np.uint8))
lay = Image.new("RGB", ph.size); lay.paste(im, (ox, oy))
m2 = Image.new("L", ph.size, 0); m2.paste(mask, (ox, oy))
canvas = Image.composite(Image.blend(ph, lay, 0.45), ph, m2)
edge = ImageChops.subtract(m2.filter(ImageFilter.MaxFilter(3)), m2)
red = Image.new("RGB", ph.size, (255, 0, 0))
canvas = Image.composite(red, canvas, edge)
canvas.save(out); print("ok", W, H, ox, oy)
