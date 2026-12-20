"""Forward, side and oblique views of a set.  usage: xvfb-run -a python3 views.py RENDER_DIR SET_DIR OUT_PREFIX TITLE"""
import sys, os, json; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
D, OUT, TITLE = sys.argv[2:5]
form = json.load(open(f"{D}/formation.json"))
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 26)
except Exception: f = ImageFont.load_default()
cars = []; cur = 0.0
for c in form:
    x0 = cur + c.get("gap", 0.0); cars.append((c, x0)); cur = x0 + 20.0
def parts_for(sel):
    ps = []
    for c, x0 in sel: ps += R.place(R.load_glb(f"{D}/{c['file']}.glb")[0], dx=x0, flip=c["flip"])
    return ps
def label(im, text):
    out = Image.new("RGB", (im.width, im.height + 44), "white"); out.paste(im, (0, 44))
    ImageDraw.Draw(out).text((12, 8), text, fill=(30, 30, 30), font=f); return out
# forward: head-on of the front cab and of the rear cab
front = R.ortho_view(parts_for(cars[:1]), "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
last = cars[-1]; rear_parts = R.place(R.load_glb(f"{D}/{last[0]['file']}.glb")[0], dx=0.0, flip=not last[0]["flip"])
rear = R.ortho_view(rear_parts, "front", 800, 900, -1.8, 1.8, -0.2, 3.85, camlight=0.4)
fw = Image.new("RGB", (1600, 900), "white"); fw.paste(front, (0, 0)); fw.paste(rear, (800, 0))
label(fw, f"{TITLE}: forward views, front cab (left) and rear cab (right)").save(f"{OUT}_forward.png")
# side: rows of up to six cars
rows = []
for r in range(0, len(cars), 6):
    sel = cars[r:r + 6]; x0 = sel[0][1] - 0.4; x1 = sel[-1][1] + 20.4
    im = R.ortho_view(parts_for(sel), "side", 2400, int(2400 * 5.0 / (6 * 20.4)), x0, x0 + 6 * 20.4 - 0.4 + 0.4, -0.2, 4.8, camlight=0.3)
    num = lambda c: int(c[0]["file"][3:5]) if c[0]["file"][:3] == "car" and c[0]["file"][3:5].isdigit() else None
    a_, b_ = num(sel[0]), num(sel[-1])
    which = f"Cars {a_} to {b_}" if a_ is not None and b_ is not None else f"Cars {r + 1} to {r + len(sel)}"
    rows.append(label(im, f"{which}, left side, front at left"))
sheet = Image.new("RGB", (2400, sum(i.height for i in rows)), "white"); y = 0
for im in rows: sheet.paste(im, (0, y)); y += im.height
sheet.save(f"{OUT}_side.png")
# oblique: front three cars, and the rear cab
tq = R.three_quarter(parts_for(cars[:3]), 1600, 900, tgt=(6.0, 1.9, 0.0), eye=(-10.0, 3.2, 12.0), fov=34, camlight=0.2)
rq = R.three_quarter(parts_for(cars[-3:]), 1600, 900, tgt=(cars[-1][1] + 14.0, 1.9, 0.0), eye=(cars[-1][1] + 30.0, 3.2, -12.0), fov=34, camlight=0.2)
ob = Image.new("RGB", (1600, 1800), "white"); ob.paste(tq, (0, 0)); ob.paste(rq, (0, 900))
label(ob, f"{TITLE}: oblique views, front end (top) and rear end (bottom)").save(f"{OUT}_oblique.png")
print("ok")
