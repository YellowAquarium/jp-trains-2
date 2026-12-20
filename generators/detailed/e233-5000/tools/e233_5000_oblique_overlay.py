"""Lays the front cars over a three-quarter photo, using a camera fitted to the photo (e233_5000_fit_photo_camera.py).
Left: photo and model blended half and half. Right: the model's outline (red) drawn on the photo.
usage: xvfb-run -a python3 e233_5000_oblique_overlay.py GLBDIR PHOTO CAMJSON OUT.png x0,y0,x1,y1 [NCARS]
The photo's train is on a curve, so only the front car lines up; NCARS (default 1) sets how many cars are drawn."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render as R
from PIL import Image, ImageFilter
D, PH, CJ, OUT, CR = sys.argv[1:6]
c = json.load(open(CJ)); f = c["f"]; Rm = np.array(c["R"]); t = np.array(c["t"])
ph = Image.open(PH).convert("RGB"); w0, h0 = ph.size; S = 2; W, H = w0 * S, h0 * S
form = json.load(open(f"{D}/formation.json"))
ps = []
NC = int(sys.argv[6]) if len(sys.argv) > 6 else 1
for i, car in enumerate(form[:NC]):
    ps += R.place(R.load_glb(f"{D}/{car['file']}.glb")[0], dx=20.0 * i, flip=car["flip"])
V = np.eye(4); V[:3, :3] = Rm; V[:3, 3] = t; V = np.diag([1, -1, -1, 1]) @ V
fov = math.degrees(2 * math.atan(h0 / 2 / f)); eye = -Rm.T @ t
model = R.render(ps, W, H, V, R.persp(fov, W / H, 1.0, 400), eye, bg=(1, 1, 1), camlight=0.3)
sil = R.render(ps, W, H, V, R.persp(fov, W / H, 1.0, 400), eye, bg=(0, 0, 0), flat=(1, 1, 1), skip_glass=True)
big = ph.resize((W, H), Image.LANCZOS)
blend = Image.blend(big, model, 0.5)
edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
outl = big.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
crop = tuple(int(v) * S for v in CR.split(","))
a, b = blend.crop(crop), outl.crop(crop)
sheet = Image.new("RGB", (a.width * 2 + 20, a.height), "white"); sheet.paste(a, (0, 0)); sheet.paste(b, (a.width + 20, 0))
sheet.save(OUT); model.crop(crop).save(OUT.replace(".png", "_model.png")); print("fov", round(fov, 3), "eye", eye.round(2))
