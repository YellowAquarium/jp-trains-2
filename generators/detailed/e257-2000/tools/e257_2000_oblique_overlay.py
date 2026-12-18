"""Lays cars 1 to 3 over the NA-13 three-quarter photo, using the camera fitted by e257_2000_fit_photo_camera.py.
usage: xvfb-run -a python3 e257_2000_oblique_overlay.py GLBDIR PHOTO CAMJSON OUT.png"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render as R
from PIL import Image, ImageFilter
D, PH, CJ, OUT = sys.argv[1:5]
c = json.load(open(CJ)); f = c["f"]; Rm = np.array(c["R"]); t = np.array(c["t"])
ph = Image.open(PH).convert("RGB"); w0, h0 = ph.size; S = 3; W, H = w0 * S, h0 * S
form = json.load(open(f"{D}/formation.json"))
ps = []; x0 = 0.0
for car in form[:3]:
    ps += R.place(R.load_glb(f"{D}/{car['file']}.glb")[0], dx=x0, flip=car["flip"], carlen=car["length"]); x0 += car["length"]
V = np.eye(4); V[:3, :3] = Rm; V[:3, 3] = t; V = np.diag([1, -1, -1, 1]) @ V
fov = math.degrees(2 * math.atan(h0 / 2 / f)); eye = -Rm.T @ t
model = R.render(ps, W, H, V, R.persp(fov, W / H, 0.5, 400), eye, bg=(1, 1, 1), camlight=0.3)
sil = R.render(ps, W, H, V, R.persp(fov, W / H, 0.5, 400), eye, bg=(0, 0, 0), flat=(1, 1, 1), skip_glass=True)
big = ph.resize((W, H), Image.LANCZOS)
blend = Image.blend(big, model, 0.5)
edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
outl = big.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
crop = (60 * S, 150 * S, 760 * S, 640 * S)
a, b = blend.crop(crop), outl.crop(crop)
sheet = Image.new("RGB", (a.width * 2 + 20, a.height), "white"); sheet.paste(a, (0, 0)); sheet.paste(b, (a.width + 20, 0))
sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(OUT); print("fov", round(fov, 2), "eye", eye.round(2))
cr = (100 * S, 180 * S, 560 * S, 640 * S)
a, b = big.crop(cr), model.crop(cr)
sh = Image.new("RGB", (a.width * 2 + 20, a.height), "white"); sh.paste(a, (0, 0)); sh.paste(b, (a.width + 20, 0))
sh.resize((sh.width // 2, sh.height // 2), Image.LANCZOS).save(OUT.replace(".png", "_side_by_side.png"))
