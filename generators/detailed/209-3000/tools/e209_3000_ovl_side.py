"""Side overlays of the four 209-3000 cars on the user's side views of a 4-car model set (ref4).
usage: xvfb-run -a python3 e209_3000_ovl_side.py SET_DIR REF.png OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REF, OUT = sys.argv[1:4]
ref = Image.open(REF).convert("RGB")
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 20)
# rows of the reference: (label, file, cab at right in the photo, body x at model x = 0.15 or the cab face, body x at 19.85,
#  bottom of the body side in px (z 1.05))
rows = [("cab car, cab at left", "car01_kuha_208_3000", False, (255, 1347, 417)),
        ("pantograph car", "car03_moha_209_3000", False, (250, 1345, 795)),
        ("middle car", "car02_moha_208_3000", False, (250, 1345, 1165)),
        ("cab car, cab at right", "car04_kuha_209_3000", True, (1352, 250, 1525))]
W = 1600; out = []
for lab, fn, flip, (xa, xb, yb) in rows:
    cab = "kuha" in fn
    xa_m = 0.0 if cab else 0.15
    k = abs(xb - xa) / (19.85 - xa_m)
    if not flip: rx0 = xa - xa_m * k
    else: rx0 = xa - 20.0 * k + xa_m * k            # cab face at the right: x = 0 is on the right
    rx1 = rx0 + 20.0 * k
    ry1 = yb + 1.05 * k; ry0 = ry1 - 4.6 * k
    r = ref.crop((int(rx0), int(ry0), int(rx1), int(ry1))).resize((W, int(W * 4.6 / 20)), Image.LANCZOS)
    parts = R.load_glb(f"{D}/{fn}.glb")[0]
    m = R.ortho_view(parts, "side", W, int(W * 4.6 / 20), 0.0, 20.0, 0.0, 4.6, camlight=0.3).convert("RGB")
    if flip: m = m.transpose(Image.FLIP_LEFT_RIGHT)
    out.append((lab, r, m, Image.blend(r, m, 0.5)))
H = sum(3 * o[1].height + 30 for o in out)
sh = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, r, m, bl in out:
    d.text((8, y + 4), f"{lab}: model set photo / model / 50% overlay", fill=(20, 20, 20), font=f); y += 30
    for im in (r, m, bl): sh.paste(im, (0, y)); y += im.height
sh.save(OUT)
