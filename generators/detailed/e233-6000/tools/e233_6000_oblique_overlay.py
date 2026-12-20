"""Lays car 8 and car 7 over the three-quarter Commons photo of H028 with the fitted camera.
usage: xvfb-run -a python3 e233_6000_oblique_overlay.py SET_DIR refs/h028_oblique.png e233_6000_photo_camera.json OUT.png"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render as R
from PIL import Image, ImageFilter
D, PH, CJ, OUT = sys.argv[1:5]
c = json.load(open(CJ)); f = c["f"]; Rm = np.array(c["R"]); t = np.array(c["t"]); cx, cy = c["cx"], c["cy"]
ph = Image.open(PH).convert("RGB")
# the photo sits in a 1220 px wide band centred in the 1440 px screenshot, so crop it so the principal point is centred
w0 = 1220; x0 = int(cx - w0 / 2); h0 = ph.height
ph = ph.crop((x0, 0, x0 + w0, h0)); S = 2; W, H = w0 * S, h0 * S
form = json.load(open(f"{D}/formation.json"))
ps = []
for i, car in enumerate(form[:2]):
    ps += R.place(R.load_glb(f"{D}/{car['file']}.glb")[0], dx=20.0 * i, flip=car["flip"])
V = np.eye(4); V[:3, :3] = Rm; V[:3, 3] = t; V = np.diag([1, -1, -1, 1]) @ V
fov = math.degrees(2 * math.atan(h0 / 2 / f)); eye = -Rm.T @ t
model = R.render(ps, W, H, V, R.persp(fov, W / H, 0.5, 400), eye, bg=(1, 1, 1), camlight=0.3)
sil = R.render(ps, W, H, V, R.persp(fov, W / H, 0.5, 400), eye, bg=(0, 0, 0), flat=(1, 1, 1), skip_glass=True)
big = ph.resize((W, H), Image.LANCZOS)
blend = Image.blend(big, model, 0.5)
edge = sil.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
outl = big.copy(); outl.paste((255, 0, 0), mask=edge.filter(ImageFilter.MaxFilter(3)))
crop = ((400 - x0) * S, 180 * S, (1300 - x0) * S, 740 * S)
a, b = blend.crop(crop), outl.crop(crop)
sh = Image.new("RGB", (a.width * 2 + 20, a.height), "white"); sh.paste(a, (0, 0)); sh.paste(b, (a.width + 20, 0)); sh.save(OUT)
print("fov", round(fov, 2), "eye", eye.round(2))
