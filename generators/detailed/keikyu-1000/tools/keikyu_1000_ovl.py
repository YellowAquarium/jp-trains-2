"""Overlays of the model on the user's references: side drawing (cab car, pantograph car, middle car) and the front
drawing and front photo.  usage: xvfb-run -a python3 ovl.py SET_DIR REFS_DIR OUT_PREFIX"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
ref = Image.open(f"{REFS}/kq1000_ref1_kychung_drawing.png").convert("RGB")
K = 45.7                      # px per m in the side drawing
X0, X1, Z0, Z1 = -0.3, 18.3, -0.1, 4.7
rows = [("car 1 (M2uc, cab)", "car01_deha_m2uc", 284), ("car 2 (M1u, pantographs)", "car02_deha_m1u", 559),
        ("car 3 (Tu)", "car03_saha_tu", 784)]
W = 1800; H = int(W * (Z1 - Z0) / (X1 - X0)); out = []
for lab, fn, rail in rows:
    box = (253 + (X0 - 0.25) * K, rail - Z1 * K, 253 + (X1 - 0.25) * K, rail - Z0 * K)
    r = ref.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)
    m = R.ortho_view(R.load_glb(f"{D}/{fn}.glb")[0], "side", W, H, X0, X1, Z0, Z1, camlight=0.3).convert("RGB")
    out.append((lab, r, m, Image.blend(r, m, 0.5)))
sh = Image.new("RGB", (W, sum(3 * H + 34 for _ in out)), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, r, m, bl in out:
    d.text((8, y + 5), f"{lab}: side drawing / model / 50% overlay", fill=(20, 20, 20), font=f); y += 34
    for im in (r, m, bl): sh.paste(im, (0, y)); y += H
sh.save(f"{OUT}_overlay_side.png")
# front: drawing (45.5 px/m across, 45.7 px/m up, centre x 111.3, rail y 284) and the front photo of set 801
c = R.load_glb(f"{D}/car01_deha_m2uc.glb")[0]
U0, U1, V0, V1 = -1.75, 1.75, -0.1, 4.1
FW = 600; FH = int(FW * (V1 - V0) / (U1 - U0))
m = R.ortho_view(c, "front", FW, FH, U0, U1, V0, V1, camlight=0.4).convert("RGB")
r1 = ref.crop((int(111.3 + U0 * 45.5), int(284 - V1 * 45.7), int(111.3 + U1 * 45.5), int(284 - V0 * 45.7))).resize((FW, FH), Image.LANCZOS)
ph = Image.open(f"{REFS}/kq1000_ref4_photo_801.png").convert("RGB")
PX0, PX1, PROOF, PSK = [float(v) for v in sys.argv[4:8]] if len(sys.argv) > 7 else (209, 402, 60, 300)
k = (PX1 - PX0) / 2.80; pc = (PX0 + PX1) / 2; prail = PSK + 0.20 * k
r2 = ph.crop((int(pc + U0 * k), int(prail - V1 * k), int(pc + U1 * k), int(prail - V0 * k))).resize((FW, FH), Image.LANCZOS)
sh = Image.new("RGB", (3 * FW, 2 * (FH + 34)), "white"); d = ImageDraw.Draw(sh)
for i, (lab, r) in enumerate((("front drawing", r1), ("front photo, set 801 (slight angle and perspective)", r2))):
    y = i * (FH + 34); d.text((8, y + 5), f"{lab}: reference / model / 50% overlay", fill=(20, 20, 20), font=f)
    for j, im in enumerate((r, m, Image.blend(r, m, 0.5))): sh.paste(im, (j * FW, y + 34))
sh.save(f"{OUT}_overlay_front.png")
print("ok")
