"""The set 301 photo beside a perspective render of the front three cars from about the same viewpoint.
usage: xvfb-run -a python3 photo301.py SET_DIR REFS_DIR OUT.png [eye_x eye_y eye_z tgt_x tgt_y tgt_z fov]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
D, REFS, OUT = sys.argv[1:4]
REF = os.environ.get("KQREF", "kq1000_ref6_set301_main.png")
v = [float(a) for a in sys.argv[4:11]] if len(sys.argv) > 10 else [-6.0, 1.9, 6.5, 9.0, 1.9, 0.4, 34]
form = json.load(open(f"{D}/formation.json"))
parts = []
for i, c in enumerate(form[:3]):
    parts += R.place(R.load_glb(f"{D}/{c['file']}.glb")[0], dx=18.0 * i, flip=c["flip"], carlen=18.0)
ph = Image.open(f"{REFS}/{REF}").convert("RGB")
k = 1200 / ph.size[0]; W, H = int(ph.size[0] * k), int(ph.size[1] * k)
m = R.three_quarter(parts, W, H, tgt=tuple(v[3:6]), eye=tuple(v[0:3]), fov=v[6], camlight=0.25).convert("RGB")
p2 = ph.resize((W, H), Image.LANCZOS)
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
sh = Image.new("RGB", (W, 3 * H + 3 * 34), "white"); d = ImageDraw.Draw(sh)
for k, (lab, im) in enumerate(((REF, p2), ("model, similar viewpoint", m), ("50% overlay", Image.blend(p2, m, 0.5)))):
    d.text((8, k * (H + 34) + 5), lab, fill=(20, 20, 20), font=f); sh.paste(im, (0, k * (H + 34) + 34))
sh.save(OUT)
