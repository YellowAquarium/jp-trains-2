"""Lays the model over the three-quarter photo, using a camera fitted to the photo by solvePnP on 10 points
(headlights, emerald band corners, bumper corners and the stripe at the rear end of car 10; mean error 1.2 px).
usage: xvfb-run -a python3 e233_2000_oblique_overlay.py GLBDIR PHOTO CAMJSON OUT.png"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render as R
from PIL import Image, ImageChops, ImageFilter, ImageDraw
D, PH, CJ, OUT = sys.argv[1:5]
c = json.load(open(CJ)); f = c["f"]; Rm = np.array(c["R"]); t = np.array(c["t"])
ph = Image.open(PH).convert("RGB"); w0, h0 = ph.size; S = 4; W, H = w0 * S, h0 * S
form = json.load(open(f"{D}/formation.json"))
ps = []
for i, car in enumerate(form[:3]):
    ps += R.place(R.load_glb(f"{D}/{car['file']}.glb")[0], dx=20.0 * i, flip=car["flip"])
V = np.eye(4); V[:3, :3] = Rm; V[:3, 3] = t; V = np.diag([1, -1, -1, 1]) @ V
fov = math.degrees(2 * math.atan(h0 / 2 / f))
eye = -Rm.T @ t
model = R.render(ps, W, H, V, R.persp(fov, W / H, 0.5, 400), eye, bg=(1, 1, 1), camlight=0.3)
sil = R.render(ps, W, H, V, R.persp(fov, W / H, 0.5, 400), eye, bg=(0, 0, 0), flat=(1, 1, 1), skip_glass=True)
big = ph.resize((W, H), Image.LANCZOS)
blend = Image.blend(big, model, 0.5)
edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
outl = big.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
crop = (40 * S, 70 * S, 330 * S, 370 * S)
a, b = blend.crop(crop), outl.crop(crop)
sheet = Image.new("RGB", (a.width * 2 + 20, a.height), "white"); sheet.paste(a, (0, 0)); sheet.paste(b, (a.width + 20, 0))
sheet.save(OUT); print("fov", round(fov, 2), "eye", eye.round(2))
# close-up of the lower front: photo, model and the model's outline on the photo, one above the other
cr = (70 * S, 265 * S, 300 * S, 360 * S)
a, b, cc = big.crop(cr), model.crop(cr), outl.crop(cr)
sh = Image.new("RGB", (a.width, a.height * 3 + 20), "white")
sh.paste(a, (0, 0)); sh.paste(b, (0, a.height + 10)); sh.paste(cc, (0, 2 * a.height + 20))
sh.save(OUT.replace(".png", "_lower.png"))
