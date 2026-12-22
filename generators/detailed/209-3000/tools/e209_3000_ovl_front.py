"""Front overlay of the 209-3000 lead cab on the user's head-on photo (ref3).
usage: xvfb-run -a python3 e209_3000_ovl_front.py SET_DIR REFS_DIR OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
c = R.load_glb(f"{D}/car01_kuha_208_3000.glb")[0]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
# photo: body edges x 97..353 (2.80 m, 91.4 px per metre); bumper bottom (0.90 m) at y 309.3
PX, X0, X1, YB = 91.4, 97.0, 353.0, 309.3
zlo, zhi, W = 0.05, 3.90, 600
H = int(W * (zhi - zlo) / 2.80)
box = (X0, YB - (zhi - 0.90) * PX, X1, YB + (0.90 - zlo) * PX)
m = R.ortho_view(c, "front", W, H, -1.40, 1.40, zlo, zhi, camlight=0.4).convert("RGB")
r = Image.open(f"{REFS}/209-3000_ref3.png").convert("RGB").crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)
sh = Image.new("RGB", (3 * W, H + 40), "white"); d = ImageDraw.Draw(sh)
d.text((10, 8), "front photo: reference / model / 50% overlay (photo taken slightly from the right, so its right side shows the car side)", fill=(20, 20, 20), font=f)
sh.paste(r, (0, 40)); sh.paste(m, (W, 40)); sh.paste(Image.blend(r, m, 0.5), (2 * W, 40))
sh.save(OUT)
