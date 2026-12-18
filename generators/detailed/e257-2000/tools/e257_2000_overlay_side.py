import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Side overlays: each car rendered in orthographic side view at the drawing's scale (45.9 px/m), blended with its row of
the K.Y. Chung drawing. usage: xvfb-run -a python3 e257_2000_overlay_side.py GLBDIR DRAWING OUT.png"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
import render as R
D, REF, OUT = sys.argv[1:4]
PX, S = 45.9, 2
ref = Image.open(REF).convert("RGB")
# (file, drawing rail y, drawing px of model x = 0, model x of the left crop edge, flip)
ROWS = [("car01_kuha_e256_2000", 279, 263, False, "car 1 (row 1)"),
        ("car02_moha_e256_2100", 504, 283 - 0.25 * PX, False, "car 2 (row 2)"),
        ("car03_moha_e257_2100", 779, 283 - 0.25 * PX, False, "car 3 (row 3)"),
        ("car04_saro_e257_2000", 1004, 283 - 0.25 * PX, False, "car 4 (row 4)"),
        ("car05_saha_e257_2000", 1229, 283 - 0.25 * PX, False, "car 5 (row 5)"),
        ("car09_kuha_e257_2100", 1454, None, True, "car 9 (row 6)")]
panels = []
for f, rail, x0px, flip, label in ROWS:
    parts = R.load_glb(f"{D}/{f}.glb")[0]
    L = 20.68 if "kuha" in f else 20.5
    if flip:     # nose at the right: model x = 0 at drawing px 1222, so the flipped car's x = L at px 1222
        parts = R.place(parts, flip=True, carlen=L); x0px = 1222 - L * PX
    xa, xb, ya, yb = -0.6, L + 0.6, -0.1, 4.1
    W, H = int((xb - xa) * PX * S), int((yb - ya) * PX * S)
    m = R.ortho_view(parts, "side", W, H, xa, xb, ya, yb, camlight=0.35)
    m = Image.fromarray(m) if isinstance(m, np.ndarray) else m
    m = m.resize((W, H))
    box = (x0px + xa * PX, rail - yb * PX, x0px + xb * PX, rail - ya * PX)
    r = ref.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)
    b = Image.blend(r, m.convert("RGB"), 0.5)
    pane = Image.new("RGB", (W, H * 2 + 40), "white")
    pane.paste(b, (0, 30)); pane.paste(r, (0, H + 40))
    ImageDraw.Draw(pane).text((8, 8), label + ": model and drawing blended (top), drawing (bottom)", fill=(0, 0, 0))
    panels.append(pane)
Wm = max(p.width for p in panels)
out = Image.new("RGB", (Wm, sum(p.height for p in panels)), "white")
y = 0
for p in panels: out.paste(p, (0, y)); y += p.height
out.save(OUT); print(OUT, out.size)
