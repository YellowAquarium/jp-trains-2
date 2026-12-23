"""Side overlay: car 1 (or 9) at true scale over the side-on photo of the cab end (205 px per metre, nose tip at px 98,
rail top at px 1085). usage: xvfb-run -a python3 overlay_side.py RENDER_DIR CAR.glb PHOTO OUT.png"""
import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, render as R
from PIL import Image, ImageFilter, ImageChops
car, photo, out = sys.argv[2:5]
PX, TIP, RAIL = 205.0, 98, 1085
ph = Image.open(photo).convert("RGB"); W, H = ph.size
x0 = -TIP / PX; x1 = x0 + W / PX; y1 = RAIL / PX; y0 = y1 - H / PX
P = R.load_glb(car)[0]
im = R.ortho_view(P, "side", W, H, x0, x1, y0 * -1 if False else (RAIL - H) / PX, RAIL / PX, camlight=0.3)
sil = R.ortho_view(P, "side", W, H, x0, x1, (RAIL - H) / PX, RAIL / PX, flat=(0, 0, 0), skip_glass=False)
m = np.asarray(sil.convert("L")) < 128
edge = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
blend = Image.blend(ph, im, 0.5)
b = np.asarray(blend).copy(); b[edge] = (255, 0, 255)
o2 = np.asarray(ph).copy(); o2[edge] = (255, 0, 255)
out_im = Image.new("RGB", (W * 2, H)); out_im.paste(Image.fromarray(b), (0, 0)); out_im.paste(Image.fromarray(o2), (W, 0))
out_im.save(out)
