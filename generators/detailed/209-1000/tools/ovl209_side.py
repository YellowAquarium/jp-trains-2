"""Side overlays of the 209-1000 cars on the user's side view of a 10-car 209-0 model set (the "general reference":
same narrow body and the same door and window layout). Placed by the body ends (0.15 and 19.85 m) and the door
sills (1.08 m).   usage: xvfb-run -a python3 ovl209_side.py SET_DIR REF.png OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REF, OUT = sys.argv[1:4]
ref = Image.open(REF).convert("RGB")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 20)
# (label, file, x of body front end, x of body rear end, y of the door sills) in the reference
rows = [("car 1 (cab)", "car01_kuha_209_1000", 51.0, 490.0, 92.0),
        ("car 2 (MoHa 209-1000)", "car02_moha_209_1000", 56.0, 495.0, 217.5)]
W = 1600; Hm = int(W * 4.6 / 20.4); out = []
for lab, fn, x0, x1, ysill in rows:
    k = (x1 - x0) / 19.70
    rx0 = x0 - 0.35 * k; rx1 = rx0 + 20.4 * k
    ry1 = ysill + (1.08 - 0.0) * k; ry0 = ry1 - 4.6 * k
    r = ref.crop((int(round(rx0)), int(round(ry0)), int(round(rx1)), int(round(ry1)))).resize((W, Hm), Image.LANCZOS)
    m = R.ortho_view(R.load_glb(f"{D}/{fn}.glb")[0], "side", W, Hm, -0.2, 20.2, 0.0, 4.6, camlight=0.3).convert("RGB")
    out.append((lab, r, m, Image.blend(r, m, 0.5)))
H = sum(3 * o[1].height + 30 for o in out)
sh = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, r, m, bl in out:
    d.text((8, y + 4), f"{lab}: 209-0 model set / model / 50% overlay", fill=(20, 20, 20), font=f); y += 30
    for im in (r, m, bl): sh.paste(im, (0, y)); y += im.height
sh.save(OUT)
