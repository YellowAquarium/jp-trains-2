"""Side overlays of the three E131-1000 cars on the railfile.jp side photos of set T1 (refs 4 to 6, mountain side).
usage: xvfb-run -a python3 e131_1000_ovl_side.py SET_DIR REFS_DIR OUT.png
The photos are stitched line scans, so their length scale is set from the body ends and their height scale from the
doorways (floor 1.13 m at y 246, 1.85 m doorway = 105 px); the model is drawn to the same frame."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 20)
KZ, Y113 = 105 / 1.85, 246.0                     # px per metre up the photo, y of z = 1.13 m
rows = [("KuMoHa E131-1000, cab at left", "e131-1000_ref4_railfile_side_kumoha_mountain.png", "car01_kumoha_e131_1000", False, (30, 1172), 0.0),
        ("MoHa E131-1000", "e131-1000_ref5_railfile_side_moha_mountain.png", "car02_moha_e131_1000", False, (28, 1172), 0.15),
        ("KuHa E130-1000, cab at right", "e131-1000_ref6_railfile_side_kuha_mountain.png", "car03_kuha_e130_1000", True, (1172, 28), 0.0)]
W = 1600; ZT = 5.1; H = int(W * ZT / 20.0); out = []
for lab, refn, fn, flip, (xa, xb), xa_m in rows:
    ref = Image.open(f"{REFS}/{refn}").convert("RGB")
    k = abs(xb - xa) / (19.85 - xa_m)
    rx0 = xa - xa_m * k if not flip else xa + xa_m * k - 20.0 * k
    rx1 = rx0 + 20.0 * k
    ry1 = Y113 + 1.13 * KZ; ry0 = ry1 - ZT * KZ
    r = ref.crop((int(round(rx0)), int(round(ry0)), int(round(rx1)), int(round(ry1)))).resize((W, H), Image.LANCZOS)
    parts = R.load_glb(f"{D}/{fn}.glb")[0]
    m = R.ortho_view(parts, "side", W, H, 0.0, 20.0, 0.0, ZT, camlight=0.3).convert("RGB")
    if flip: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    out.append((lab, r, m, Image.blend(r, m, 0.5)))
sh = Image.new("RGB", (W, sum(3 * H + 30 for _ in out)), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, r, m, bl in out:
    d.text((8, y + 4), f"{lab}: photo / model / 50% overlay", fill=(20, 20, 20), font=f); y += 30
    for im in (r, m, bl): sh.paste(im, (0, y)); y += H
sh.save(OUT)
