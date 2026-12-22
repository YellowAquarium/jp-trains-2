"""Front overlay of the E131-1000 lead cab on the user's front three-quarter photo (ref2).
usage: xvfb-run -a python3 e131_1000_ovl_front.py SET_DIR REFS_DIR OUT.png
The photo is taken a little from the right, so its two halves have their own scale: centre line at x 367.5,
171 px per metre on the left half, 185 on the right half and up the face (roof top 3.60 m at y 150)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
U0, U1, Z0, Z1, W = -1.45, 1.45, 0.05, 3.90, 600
H = int(W * (Z1 - Z0) / (U1 - U0))
c = R.load_glb(f"{D}/car01_kumoha_e131_1000.glb")[0]
m = R.ortho_view(c, "front", W, H, U0, U1, Z0, Z1, camlight=0.4).convert("RGB")
ref = cv2.cvtColor(cv2.imread(f"{REFS}/e131-1000_ref2.png"), cv2.COLOR_BGR2RGB)
uu = U0 + (np.arange(W) + 0.5) / W * (U1 - U0)
zz = Z1 - (np.arange(H) + 0.5) / H * (Z1 - Z0)
UU, ZZ = np.meshgrid(uu, zz)
mx = (367.5 + UU * np.where(UU < 0, 171.0, 185.0)).astype(np.float32)
my = (150.0 + (3.60 - ZZ) * 185.0).astype(np.float32)
r = Image.fromarray(cv2.remap(ref, mx, my, cv2.INTER_LINEAR, borderValue=(255, 255, 255)))
# the model's front view is drawn looking at the face: its -u (left of the picture) is the photo's left
sh = Image.new("RGB", (3 * W, H + 40), "white"); d = ImageDraw.Draw(sh)
d.text((10, 8), "front: photo (two halves scaled apart) / model / 50% overlay", fill=(20, 20, 20), font=f)
sh.paste(r, (0, 40)); sh.paste(m, (W, 40)); sh.paste(Image.blend(r, m, 0.5), (2 * W, 40))
sh.save(OUT)
