"""Front and side overlays of the E131-800 against the references, at true scale.
usage: xvfb-run -a python3 e131_800_ovl.py SET_DIR REFS_DIR DRAWING.png OUT_PREFIX
  REFS_DIR: the E131-800 references (ref3 model set front and side, ref6 head-on photo)
  DRAWING:  the E131-0 side and front drawing (same body; the front differs, so only its outline is compared)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, DRW, OUT = sys.argv[1:5]
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 20)
TOP, SILL, HALFW = 3.625, 0.89, 1.475

def front_model(path, W, H, zlo, zhi):
    c = R.load_glb(path)[0]
    return R.ortho_view(c, "front", W, H, -1.75, 1.75, zlo, zhi, camlight=0.4).convert("RGB")

def front_ref(img, xl, xr, ytop, ysill, W, H, zlo, zhi):
    """crop a head-on reference so its body edges (xl, xr: 2.95 m) and its roof top and sill line up with the model"""
    kx = (xr - xl) / (2 * HALFW); kz = (ysill - ytop) / (TOP - SILL)
    xc = (xl + xr) / 2
    box = (xc - 1.75 * kx, ytop - (zhi - TOP) * kz, xc + 1.75 * kx, ysill + (SILL - zlo) * kz)
    return img.crop(tuple(int(round(v)) for v in box)).resize((W, H), Image.LANCZOS)

zlo, zhi, W = 0.05, 3.95, 560
H = int(W * (zhi - zlo) / 3.5)
m = front_model(f"{D}/car01_kuha_e130_800.glb", W, H, zlo, zhi)
rows = [("model set head-on (ref3)", Image.open(f"{REFS}/e131-800_ref3.png").convert("RGB"), (29.0, 213.5, 108.0, 287.0)),
        ("head-on photo (ref6, taken a little from the right)", Image.open(f"{REFS}/e131-800_ref6.png").convert("RGB"), (77.5, 405.0, 117.5, 425.0)),
        ("E131-0 drawing front (outline only: the E131-0 has a gangway door)", Image.open(DRW).convert("RGB"), (38.75, 175.0, 121.25, 247.0))]
sh = Image.new("RGB", (3 * W, len(rows) * (H + 34)), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, img, (xl, xr, yt, ys) in rows:
    r = front_ref(img, xl, xr, yt, ys, W, H, zlo, zhi)
    d.text((8, y + 6), f"{lab}: reference / model / 50% overlay", fill=(20, 20, 20), font=f); y += 34
    sh.paste(r, (0, y)); sh.paste(m, (W, y)); sh.paste(Image.blend(r, m, 0.5), (2 * W, y)); y += H
sh.save(f"{OUT}_overlay_front.png")

# side: the E131-0 drawing's KuHa E130 (cab at left) and KuMoHa E131 (cab at right), body layout as the E131-800
drw = Image.open(DRW).convert("RGB")
W2 = 1600; H2 = int(W2 * 4.6 / 20)
srows = [("KuHa E130 (car 1) on the drawing's KuHa E130-0, cab at left", "car01_kuha_e130_800", False, (247.7, 1142.7, 246.7)),
         ("KuMoHa E131 (car 4) on the drawing's KuMoHa E131-0, cab at right", "car04_kumoha_e131_800", True, (1140.7, 247.0, 521.7))]
out = []
for lab, fn, flip, (xa, xb, ys) in srows:
    k = abs(xb - xa) / 19.85
    rx0 = xa if not flip else xa - 20.0 * k
    ry1 = ys + SILL * k; ry0 = ry1 - 4.6 * k
    r = drw.crop((int(rx0), int(ry0), int(rx0 + 20.0 * k), int(ry1))).resize((W2, H2), Image.LANCZOS)
    mm = R.ortho_view(R.load_glb(f"{D}/{fn}.glb")[0], "side", W2, H2, 0.0, 20.0, 0.0, 4.6, camlight=0.3).convert("RGB")
    if flip: mm = mm.transpose(Image.FLIP_LEFT_RIGHT)
    out.append((lab, r, mm, Image.blend(r, mm, 0.5)))
sh = Image.new("RGB", (W2, sum(3 * H2 + 30 for _ in out)), "white"); d = ImageDraw.Draw(sh); y = 0
for lab, r, mm, bl in out:
    d.text((8, y + 4), f"{lab}: drawing / model / 50% overlay", fill=(20, 20, 20), font=f); y += 30
    for im in (r, mm, bl): sh.paste(im, (0, y)); y += H2
sh.save(f"{OUT}_overlay_side.png")
print("ok")
