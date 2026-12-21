"""Render the front cars with the solved camera of the 024 photo and overlay them on it.
usage: xvfb-run -a python3 ovl024.py SET_DIR REF.png CAM.json OUT.png [edges]"""
import os, sys, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
D, REF, CAM, OUT = sys.argv[1:5]
c = json.load(open(CAM)); W, H, f = c["W"], c["H"], c["f"]
Rm = np.array(c["R"]); t = np.array(c["t"])
view = np.eye(4); view[:3, :3] = Rm; view[:3, 3] = t
view = np.diag([1, -1, -1, 1]) @ view
fovy = math.degrees(2 * math.atan(H / 2 / f))
proj = R.persp(fovy, W / H, 0.1, 400)
form = json.load(open(f"{D}/formation.json"))
parts = []
for i, cc in enumerate(form[:2]):
    parts += R.place(R.load_glb(f"{D}/{cc['file']}.glb")[0], dx=18.0 * i, flip=cc["flip"], carlen=18.0)
eye = (-Rm.T @ t)
m = R.render(parts, W, H, view, proj, eye, camlight=0.25)
sil = R.render(parts, W, H, view, proj, eye, flat=(0, 0, 0), bg=(1, 1, 1), skip_glass=True, ss=1)
ph = Image.open(REF).convert("RGB")
# outline of the model drawn over the photo
g = sil.convert("L").point(lambda v: 255 if v < 128 else 0)
edge = ImageChops.difference(g.filter(ImageFilter.MaxFilter(3)), g.filter(ImageFilter.MinFilter(3)))
out = ph.copy(); out.paste((0, 255, 255), (0, 0), edge)
fnt = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
sh = Image.new("RGB", (W, 3 * H + 3 * 34), "white"); d = ImageDraw.Draw(sh)
for k, (lab, im) in enumerate((("photo (train running as 024) with the model's outline in cyan, same camera", out),
                               ("model, same camera", m), ("50% overlay", Image.blend(ph, m, 0.5)))):
    d.text((8, k * (H + 34) + 5), lab, fill=(20, 20, 20), font=fnt); sh.paste(im, (0, k * (H + 34) + 34))
sh.save(OUT)
