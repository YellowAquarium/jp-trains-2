import sys, json; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REF, OUT = sys.argv[1:4]
ref = Image.open(REF).convert("RGB")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 20)
# model set rows in the reference: (top row of body, x0, x1), body z 1.05..3.40 assumed between the measured rows
rows = [("car 1 (cab)", "car01_kuha_e231_800", False, (117, 74, 551)), ("car 2 (MoHa E231)", "car02_moha_e231_800", False, (117, 221, 553)),
        ("car 3 (MoHa E230)", "car03_moha_e230_800", False, (118, 376, 553)), ("car 10 (cab)", "car10_kuha_e230_800", True, (121, 848, 557))]
W = 1600; out = []
for lab, fn, flip, (x0, ytop, x1) in rows:
    k = (x1 - x0) / 19.70          # px per m in the reference (body 0.15..19.85)
    rx0 = x0 - 0.15 * k; rx1 = rx0 + 20.0 * k
    z0, z1 = 0.0, 4.6
    ybody = ytop + (3.40 - 1.05) * k   # bottom of the body side in the reference, z 1.05
    ry1 = ybody + 1.05 * k; ry0 = ry1 - 4.6 * k
    r = ref.crop((int(rx0), int(ry0), int(rx1), int(ry1))).resize((W, int(W * 4.6 / 20)), Image.LANCZOS)
    parts = R.load_glb(f"{D}/{fn}.glb")[0]
    m = R.ortho_view(parts, "side", W, int(W * 4.6 / 20), 0.0, 20.0, z0, z1, camlight=0.3).convert("RGB")
    if flip: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    out.append((lab, r, m, Image.blend(r, m, 0.5)))
H = sum(3 * o[1].height + 30 for o in out)
sh = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, r, m, bl in out:
    d.text((8, y + 4), f"{lab}: model set photo / model / 50% overlay", fill=(20, 20, 20), font=f); y += 30
    for im in (r, m, bl): sh.paste(im, (0, y)); y += im.height
sh.save(OUT)
