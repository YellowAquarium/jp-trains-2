"""Head-on photo or drawing laid over the model's front view at true scale. The photo is scaled on the width of the cab face
at the bands (2.89 m) and placed on the top edge of the yellow band; it was taken almost head-on, slightly from the
right, so the right edge of the face and the far side show a little.
usage: xvfb-run -a python3 e233_8000_overlay_front.py RENDER_DIR CAR.glb PICTURE OUT.png FACE_L FACE_R BAND_TOP_ROW [BAND_TOP_Z]"""
import sys; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFilter, ImageFont
car, ph, out = sys.argv[2:5]; fl, fr, bt = map(float, sys.argv[5:8]); BANDZ = float(sys.argv[8]) if len(sys.argv) > 8 else 1.83
PX = 200.0; U0, U1, Z0, Z1 = -1.75, 1.75, -0.2, 3.85
W, H = int((U1 - U0) * PX), int((Z1 - Z0) * PX)
parts = R.place(R.load_glb(car)[0])
model = R.ortho_view(parts, "front", W, H, U0, U1, Z0, Z1, camlight=0.4)
sil = R.ortho_view(parts, "front", W, H, U0, U1, Z0, Z1, camlight=0.4)
p = Image.open(ph).convert("RGB")
k = 2.89 * PX / (fr - fl)
p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS)
cx = (fl + fr) / 2 * k; ty = bt * k
ox = W / 2 - cx; oy = (Z1 - BANDZ) * PX - ty
base = Image.new("RGB", (W, H), "white"); base.paste(p, (int(round(ox)), int(round(oy))))
blend = Image.blend(base, model, 0.5)
edge = model.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 60 else 0)
outl = base.copy(); outl.paste((0, 90, 255), mask=edge)
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
except Exception: f = ImageFont.load_default()
sheet = Image.new("RGB", (W * 3 + 40, H + 50), "white"); d = ImageDraw.Draw(sheet)
for i, (im, t) in enumerate(((base, "reference, scaled to 200 px per metre"), (model, "model"), (blend, "50% blend"))):
    sheet.paste(im, (i * (W + 20), 50)); d.text((i * (W + 20) + 6, 14), t, fill=(30, 30, 30), font=f)
sheet.save(out); outl.save(out.replace(".png", "_outline.png"))
