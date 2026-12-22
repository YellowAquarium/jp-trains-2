"""Side overlays of E131 cars against a side drawing at a given scale.
usage: xvfb-run -a python3 e131_overlay_rows.py SET_DIR DRAWING.png OUT.png PX_PER_M CAR:X0PX:RAILY:FLIP[:LABEL] ...
X0PX is where model x = 0 lies in the drawing; FLIP 1 when the drawing shows the car turned round (cab at right)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageOps
D, REF, OUT, S = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
except Exception: f = ImageFont.load_default()
dr = Image.open(REF).convert("RGB")
x0, x1, zl, zh = -0.2, 20.2, -0.1, 5.0
Wd = 1600; Hd = int(Wd * (zh - zl) / (x1 - x0))
rows = []
for spec in sys.argv[5:]:
    p = spec.split(":"); car, ox, ry, flip = p[0], float(p[1]), float(p[2]), p[3] == "1"
    lab = p[4] if len(p) > 4 else car
    ms = R.ortho_view(R.load_glb(f"{D}/{car}.glb")[0], "side", Wd, Hd, x0, x1, zl, zh, camlight=0.3).convert("RGB")
    if not flip: crop = dr.crop((int(ox + x0 * S), int(ry - zh * S), int(ox + x1 * S), int(ry - zl * S)))
    else: crop = ImageOps.mirror(dr.crop((int(ox - x1 * S), int(ry - zh * S), int(ox - x0 * S), int(ry - zl * S))))
    rs = crop.resize((Wd, Hd), Image.LANCZOS)
    sd = Image.new("RGB", (Wd, 3 * Hd + 34), "white"); sd.paste(rs, (0, 34)); sd.paste(ms, (0, 34 + Hd)); sd.paste(Image.blend(rs, ms, 0.5), (0, 34 + 2 * Hd))
    ImageDraw.Draw(sd).text((8, 6), f"{lab}: drawing / model / 50% overlay", fill=(20, 20, 20), font=f)
    rows.append(sd)
out = Image.new("RGB", (Wd, sum(r.height for r in rows)), "white"); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(OUT); print("ok")
