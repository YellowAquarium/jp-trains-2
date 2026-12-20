"""Side overlay: the photo, flattened onto the car side with the homography from e233_7000_side_rectify.py,
laid over an orthographic side render of one car (100 px per metre).
usage: xvfb-run -a python3 e233_7000_side_overlay.py GLBDIR CARFILE PHOTO H.json OUT.png [x0 x1]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, render as R
from PIL import Image, ImageFilter
D, CAR, PH, HJ, OUT = sys.argv[1:6]
X0, X1 = (float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else (-0.4, 20.4)
Z0, Z1, S = -0.2, 4.6, 100
W, H = int((X1 - X0) * S), int((Z1 - Z0) * S)
ps = R.place(R.load_glb(f"{D}/{CAR}.glb")[0], dx=0.0, flip=False)
m = R.ortho_view(ps, "side", W, H, X0, X1, Z0, Z1, camlight=0.3)
sil = R.ortho_view(ps, "side", W, H, X0, X1, Z0, Z1, flat=(1, 1, 1), bg=(0, 0, 0), skip_glass=True)
Hm = np.array(json.load(open(HJ))["H"])
# does the render run x left to right? find it from the model: compare left/right halves is unreliable, so use a flag
flipx = os.environ.get("FLIPX", "0") == "1"
xs = X0 + (np.arange(W) + 0.5) / S; zs = Z1 - (np.arange(H) + 0.5) / S
if flipx: xs = xs[::-1]
gx, gz = np.meshgrid(xs, zs)
pts = np.stack([gx, gz], -1).reshape(-1, 1, 2).astype(np.float64)
pp = cv2.perspectiveTransform(pts, Hm).reshape(H, W, 2).astype(np.float32)
ph = cv2.cvtColor(np.asarray(Image.open(PH).convert("RGB")), cv2.COLOR_RGB2BGR)
flat = cv2.remap(ph, pp[..., 0], pp[..., 1], cv2.INTER_LINEAR, borderValue=(255, 255, 255))
flat = Image.fromarray(cv2.cvtColor(flat, cv2.COLOR_BGR2RGB))
blend = Image.blend(flat, m, 0.5)
edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
outl = flat.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
sheet = Image.new("RGB", (W, H * 3 + 20), "white")
sheet.paste(flat, (0, 0)); sheet.paste(blend, (0, H + 10)); sheet.paste(outl, (0, 2 * H + 20)); sheet.save(OUT)
print("ok", W, H)
