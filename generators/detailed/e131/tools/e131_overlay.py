"""Reference overlays for the E131 sets against the user's K.Y. Chung drawing of the E131-0: front view, the KuHa E130
side (upper drawing, cab at left) and the KuMoHa E131 side (lower drawing, cab at right, turned round to match).
usage: xvfb-run -a python3 e131_overlay.py SET_DIR DRAWING.png OUT_PREFIX KUMOHA_FILE KUHA_FILE"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageOps
D, REF, OUT, MC, TC = sys.argv[1:6]
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
except Exception: f = ImageFont.load_default()
dr = Image.open(REF).convert("RGB")
def lab(im, t):
    o = Image.new("RGB", (im.width, im.height + 34), "white"); o.paste(im, (0, 34)); ImageDraw.Draw(o).text((8, 6), t, fill=(20, 20, 20), font=f); return o
mc = R.load_glb(f"{D}/{MC}.glb")[0]; tc = R.load_glb(f"{D}/{TC}.glb")[0]
# front view: 46.1 px per metre (2.95 m body = 136 px), centre line at x 106.4, rail at y 288.5
SF, CX, RY = 46.1, 106.4, 288.5
u0, u1, zl, zh = -1.65, 1.65, 0.05, 3.85
W = 660; H = int(W * (zh - zl) / (u1 - u0))
mf = R.ortho_view(mc, "front", W, H, u0, u1, zl, zh, camlight=0.4).convert("RGB")
rf = dr.crop((int(CX + u0 * SF), int(RY - zh * SF), int(CX + u1 * SF), int(RY - zl * SF))).resize((W, H), Image.LANCZOS)
fr = Image.new("RGB", (3 * W, H), "white"); fr.paste(rf, (0, 0)); fr.paste(mf, (W, 0)); fr.paste(Image.blend(rf, mf, 0.5), (2 * W, 0))
lab(fr, "front: drawing / model / 50% overlay").save(f"{OUT}_overlay_front.png")
# sides: 45.75 px per metre (19.57 m body); upper drawing nose at x 247.3, rail y 288.5; lower nose at 1141.7, rail 563.9
SS = 45.75
x0, x1, zl, zh = -0.2, 20.2, -0.1, 5.0
Wd = 2000; Hd = int(Wd * (zh - zl) / (x1 - x0))
rows = []
for car, nose, ry, flip, name in ((tc, 247.3, 288.5, False, "KuHa E130 (upper drawing)"), (mc, 1141.7, 563.9, True, "KuMoHa E131 (lower drawing, turned round)")):
    ms = R.ortho_view(car, "side", Wd, Hd, x0, x1, zl, zh, camlight=0.3).convert("RGB")
    if not flip:
        crop = dr.crop((int(nose + x0 * SS), int(ry - zh * SS), int(nose + x1 * SS), int(ry - zl * SS)))
    else:
        crop = ImageOps.mirror(dr.crop((int(nose - x1 * SS), int(ry - zh * SS), int(nose - x0 * SS), int(ry - zl * SS))))
    rs = crop.resize((Wd, Hd), Image.LANCZOS)
    sd = Image.new("RGB", (Wd, 3 * Hd), "white"); sd.paste(rs, (0, 0)); sd.paste(ms, (0, Hd)); sd.paste(Image.blend(rs, ms, 0.5), (0, 2 * Hd))
    rows.append(lab(sd, f"side: {name} / model / 50% overlay"))
out = Image.new("RGB", (Wd, sum(r.height for r in rows)), "white"); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(f"{OUT}_overlay_side.png")
tq = R.three_quarter(mc, 1200, 800, tgt=(2.0, 2.0, 0.0), eye=(-6.0, 2.4, 5.5), fov=40, camlight=0.3)
lab(tq, "car 1, three-quarter").save(f"{OUT}_tq.png")
print("ok")
