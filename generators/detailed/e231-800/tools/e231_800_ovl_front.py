import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
c = R.load_glb(f"{D}/car01_kuha_e231_800.glb")[0]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
def pair(ref_box, ref_file, zlo, zhi, W=600):
    H = int(W * (zhi - zlo) / 2.80)
    m = R.ortho_view(c, "front", W, H, -1.40, 1.40, zlo, zhi, camlight=0.4).convert("RGB")
    r = Image.open(f"{REFS}/{ref_file}").convert("RGB").crop(ref_box).resize((W, H), Image.LANCZOS)
    return r, m, Image.blend(r, m, 0.5)
rows = []
# fan drawing (front shape only): body edges x 833..1543, skirt bottom y 1020; AC top y 50
rows.append(("front drawing (shape only, its livery is fictional)", pair((833, 50, 1543, 1020), "e231-800_ref1.png", 0.12, 3.98)))
# photo: body x 47..213 (2.80 m), skirt bottom y 255; slight angle, so the right side is a little off
rows.append(("front photo", pair((47, 32, 213, 255), "e231-800_ref4.png", 0.12, 3.88)))
W = 1800; H = sum(r[1][0].height + 40 for r in rows)
sh = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sh); y = 0
for title, (a, b, bl) in rows:
    d.text((10, y + 8), f"{title}: reference / model / 50% overlay", fill=(20, 20, 20), font=f)
    sh.paste(a, (0, y + 40)); sh.paste(b, (600, y + 40)); sh.paste(bl, (1200, y + 40)); y += a.height + 40
sh.save(OUT)
