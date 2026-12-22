"""Quick look and reference overlays for the 209-2100: front render overlay, side drawing overlay, 3/4 view.
usage: xvfb-run -a python3 q2100.py SET_DIR REFS_DIR OUT_PREFIX"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageOps
D, REFS, OUT = sys.argv[1:4]
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
except Exception: f = ImageFont.load_default()
c = R.load_glb(f"{D}/car01_kuha_208_2100.glb")[0]
m3 = R.load_glb(f"{D}/car03_moha_209_2100.glb")[0]
def lab(im, t):
    o = Image.new("RGB", (im.width, im.height + 34), "white"); o.paste(im, (0, 34)); ImageDraw.Draw(o).text((8, 6), t, fill=(20, 20, 20), font=f); return o
# front: the kit's front render, body sides at x 188 and 1052 (2.80 m), z = 3.62 - (y - 58) * 0.003248
S = 2.80 / 864; zlo, zhi = 0.10, 3.80
W = 700; H = int(W * (zhi - zlo) / 2.80)
mf = R.ortho_view(c, "front", W, H, -1.40, 1.40, zlo, zhi, camlight=0.4).convert("RGB")
y0, y1 = 58 + (3.62 - zhi) / S, 58 + (3.62 - zlo) / S
rf = Image.open(f"{REFS}/209-2100_ref9.png").convert("RGB").crop((188, int(y0), 1052, int(y1))).resize((W, H), Image.LANCZOS)
fr = Image.new("RGB", (3 * W, H), "white"); fr.paste(rf, (0, 0)); fr.paste(mf, (W, 0)); fr.paste(Image.blend(rf, mf, 0.5), (2 * W, 0))
lab(fr, "front: kit render / model car 1 / 50% overlay").save(f"{OUT}_overlay_front.png")
# side: MoHa 209-2100 drawing (lower view), turned round so its pantograph end is at x = 0 as in the model
SX = 19.7 / 378.4; x0, x1, zl, zh = -0.1, 20.1, -0.1, 5.0
Wd = 2000; Hd = int(Wd * (zh - zl) / (x1 - x0))
ms = R.ortho_view(m3, "side", Wd, Hd, x0, x1, zl, zh, camlight=0.3).convert("RGB")
dr = Image.open(f"{REFS}/209-2100_ref7.png").convert("RGB")
cx0 = 133.6 + (19.85 - x1) / SX; cx1 = 133.6 + (19.85 - x0) / SX   # turned round: car x -> drawing 19.85+0.15-x
rs = ImageOps.mirror(dr.crop((int(cx0), int(355 - zh / SX), int(cx1), int(355 - zl / SX)))).resize((Wd, Hd), Image.LANCZOS)
sd = Image.new("RGB", (Wd, 3 * Hd), "white"); sd.paste(rs, (0, 0)); sd.paste(ms, (0, Hd)); sd.paste(Image.blend(rs, ms, 0.5), (0, 2 * Hd))
lab(sd, "side: MoHa 209-2100 drawing (turned round) / model car 3 / 50% overlay").save(f"{OUT}_overlay_side.png")
tq = R.three_quarter(c, 1200, 800, tgt=(2.0, 2.0, 0.0), eye=(-6.0, 2.4, 5.5), fov=40, camlight=0.3)
lab(tq, "car 1, three-quarter").save(f"{OUT}_tq.png")
