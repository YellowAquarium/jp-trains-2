"""Overlay the user's side photo (ref3, nose at right) and front photo (ref5) on the cab car at true scale.
usage: xvfb-run -a python3 e217_overlay.py GLBDIR REFDIR OUTDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageOps
D, REF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
parts = R.load_glb(f"{D}/car_p4_kuha_e217_2000.glb")[0]
x0, x1, z0, z1 = -0.3, 20.3, -0.2, 4.8
S = 2
W, H = int((x1 - x0) * 56.5 * S), int((z1 - z0) * 55.6 * S)
im = R.ortho_view(R.place(parts), "side", W, H, x0, x1, z0, z1, camlight=0.3)
im = ImageOps.mirror(im)                         # nose at right, as in the photo
ref = Image.open(f"{REF}/f4fbaef6-e217_ref3.png").convert("RGB")
px = lambda x: 1163 - x * 56.5
row = lambda z: 227 - (z - 1.86) * 55.6
crop = ref.crop((px(x1), row(z1), px(x0), row(z0))).resize(im.size, Image.LANCZOS)
Image.blend(im.convert("RGB"), crop, 0.5).save(f"{OUT}/overlay_side.png")
# cab end close-up
c = (int(W - 4.5 * 56.5 * S), 0, W, H)
Image.blend(im.convert("RGB"), crop, 0.5).crop(c).save(f"{OUT}/overlay_side_cab.png")
# front: photo scaled so the face (+-1.40 m at the stripes) spans 108..466 px, stripe top (1.76 m) at row 440
fx0, fx1, fz0, fz1 = -1.8, 1.8, -0.2, 3.85
FW, FH = 900, int(900 * (fz1 - fz0) / (fx1 - fx0))
fr = R.ortho_view(parts, "front", FW, FH, fx0, fx1, fz0, fz1, camlight=0.4)
r5 = Image.open(f"{REF}/ebe40a17-e217_ref5.png").convert("RGB")
k = (466 - 108) / 2.80; cx = (108 + 466) / 2; zr = lambda z: 440 - (z - 1.76) * k
fc = r5.crop((cx + fx0 * k, zr(fz1), cx + fx1 * k, zr(fz0))).resize(fr.size, Image.LANCZOS)
Image.blend(fr.convert("RGB"), fc, 0.5).save(f"{OUT}/overlay_front.png")
print("ok")
# side photo of set Y-47 (nose at left): 192 px per metre, scaled on the passenger door window (1.88 to 2.87 m),
# face front at column 105
y47 = f"{REF}/d738711b-e217_cab_ref3.png"
if os.path.exists(y47):
    k2 = 192.0; sx0, sx1, sz0, sz1 = -0.5, 5.5, 0.0, 4.2
    sw, sh = int((sx1 - sx0) * k2), int((sz1 - sz0) * k2)
    si = R.ortho_view(R.place(parts), "side", sw, sh, sx0, sx1, sz0, sz1, camlight=0.3)
    r3 = Image.open(y47).convert("RGB")
    col = lambda x: 105 + x * k2; rw = lambda z: 705 - (z - 1.88) * k2
    rc = r3.crop((col(sx0), rw(sz1), col(sx1), rw(sz0))).resize(si.size, Image.LANCZOS)
    Image.blend(si.convert("RGB"), rc, 0.5).save(f"{OUT}/overlay_side_y47.png")
    print("ok y47")
