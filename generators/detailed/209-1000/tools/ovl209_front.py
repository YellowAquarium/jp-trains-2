"""Front overlays of the 209-1000 cab: the user's front drawing (Chuo Line version) and the depot photo.
usage: xvfb-run -a python3 ovl209_front.py SET_DIR REFS_DIR OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
c = R.load_glb(f"{D}/car01_kuha_209_1000.glb")[0]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
def pair(ref_file, cx, kx, y_at, z_at, kz, W=600, zlo=0.0, zhi=4.0):
    """cx: pixel column of the centre line; kx, kz: pixels per metre across and up; (y_at, z_at): a pixel row and its height"""
    ref = Image.open(f"{REFS}/{ref_file}").convert("RGB")
    box = (cx - 1.5 * kx, y_at - (zhi - z_at) * kz, cx + 1.5 * kx, y_at + (z_at - zlo) * kz)
    H = int(W * (zhi - zlo) / 3.0)
    r = ref.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)
    m = R.ortho_view(c, "front", W, H, -1.5, 1.5, zlo, zhi, camlight=0.4).convert("RGB")
    return r, m, Image.blend(r, m, 0.5)
rows = [("front drawing, Chuo Line version (skirt bottom at 0.12 m)", pair("209-1000_ref5.png", 792, 170.0, 674, 0.12, 173.0)),
        ("depot photo, Chuo Line set (middle left)", pair("209-1000_ref3.png", 148, 68.6, 493, 0.12, 68.6))]
W = 1800; H = sum(r[1][0].height + 40 for r in rows)
sh = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sh); y = 0
for title, (a, b, bl) in rows:
    d.text((10, y + 8), f"{title}: reference / model / 50% overlay", fill=(20, 20, 20), font=f)
    sh.paste(a, (0, y + 40)); sh.paste(b, (600, y + 40)); sh.paste(bl, (1200, y + 40)); y += a.height + 40
sh.save(OUT)
