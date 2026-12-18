"""Front overlays: cars 1 and 9 head-on at the drawing's scale (45.9 px/m), blended with the two small front views on
the K.Y. Chung drawing (streamlined front at the top left, rail at y 279; gangway front at the bottom right, rail at
y 1454). usage: xvfb-run -a python3 e257_2000_overlay_front.py GLBDIR DRAWING OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render as R
from PIL import Image, ImageDraw
D, REF, OUT = sys.argv[1:4]
PX, S = 45.9, 5
ref = Image.open(REF).convert("RGB")
VIEWS = [("car01_kuha_e256_2000", 106.5, 279, "car 1, streamlined front"), ("car09_kuha_e257_2100", 1378.0, 1454, "car 9, gangway front")]
panes = []
for f, cx, rail, label in VIEWS:
    xa, xb, ya, yb = -1.9, 1.9, -0.1, 4.0
    W, H = int((xb - xa) * PX * S), int((yb - ya) * PX * S)
    m = R.ortho_view(R.place(R.load_glb(f"{D}/{f}.glb")[0]), "front", W, H, xa, xb, ya, yb, camlight=0.4)
    m = (Image.fromarray(m) if isinstance(m, np.ndarray) else m).convert("RGB").resize((W, H))
    box = (cx + xa * PX, rail - yb * PX, cx + xb * PX, rail - ya * PX)
    r = ref.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)
    p = Image.new("RGB", (W * 3 + 40, H + 40), "white")
    p.paste(r, (0, 40)); p.paste(Image.blend(r, m, 0.5), (W + 20, 40)); p.paste(m, (2 * W + 40, 40))
    ImageDraw.Draw(p).text((8, 8), label + ": drawing, blended, model", fill=(0, 0, 0))
    panes.append(p)
out = Image.new("RGB", (max(p.width for p in panes), sum(p.height for p in panes)), "white"); y = 0
for p in panes: out.paste(p, (0, y)); y += p.height
out.save(OUT); print(OUT, out.size)
