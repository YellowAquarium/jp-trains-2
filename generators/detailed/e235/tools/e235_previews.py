"""Preview renders and photo comparisons for the E235 sets.  usage: e235_previews.py 0|1000 GLBDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
key, O, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
REFS = os.environ.get('E235_REFS', '/home/user/w/e235/refs')
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def car(n): return R.load_glb(f"{O}/{n}.glb")[0]
def label(img, t):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, img.width, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F); return img
def save(img, t, name): label(img, t).save(f"{OUT}/{name}")
man = json.load(open(f"{O}/formation.json"))
lead, tail = man[0]["file"], man[-1]["file"]
cl, ct = car(lead), car(tail)
set_name = "E235-0 (Chuo-Sobu Line yellow)" if key == "0" else "E235-1000 (Yokosuka Line)"
nice = lambda f: f.replace("car_p", "car +").replace("car0", "car ").replace("car1", "car 1").replace("_", " ").replace("kuha", "KuHa").replace("moha", "MoHa").replace("saha", "SaHa").replace("saro", "SaRo").replace("e23", "E23").replace(" 1000", "-1000").replace(" 1100", "-1100").replace(" 1200", "-1200").replace(" 1300", "-1300")
nxt = car(man[1]["file"])
save(R.three_quarter(cl + R.place(nxt, dx=man[0]["length"] + man[1]["gap"]), eye=(-9.0, 3.0, -8.5), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4),
     f"{set_name}: {nice(lead)}, cab front three-quarter, headlamps on", "car_lead_cab_front.png")
save(R.three_quarter(cl, W=1000, H=1100, eye=(-7.0, 2.2, 0.0), tgt=(0.0, 2.1, 0.0), fov=36, camlight=0.4), f"{nice(lead)}, straight front", "car_lead_front.png")
save(R.three_quarter(cl, W=1400, H=1000, eye=(-3.2, 2.9, -2.4), tgt=(0.2, 2.3, 0.0), fov=40, camlight=0.4), f"{nice(lead)}, cab close-up", "cab_closeup.png")
save(R.three_quarter(ct, eye=(-8.0, 3.0, 9.0), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), f"{nice(tail)}, tail lamps on", "car_tail.png")
pc = [e["file"] for e in man if "moha_e235" in e["file"]]
pick = [e["file"] for e in man if "moha_e235" in e["file"]][0]
save(R.three_quarter(car(pick), eye=(-6.0, 4.5, 13.0), tgt=(8.0, 2.2, 0.0), fov=40, camlight=0.4), f"{nice(pick)}, pantograph car", "car_intermediate.png")
save(R.three_quarter(car(pick), eye=(0.8, 2.6, 0.3), tgt=(12.0, 1.8, 0.0), fov=70, camlight=0.6), f"{nice(pick)}, interior looking along the car", "car_interior.png")
if key == "1000":
    g = car("car05_saro_e235_1000")
    save(R.three_quarter(g, eye=(-6.0, 4.0, 14.0), tgt=(9.0, 2.2, 0.0), fov=42, camlight=0.4), "Car 5 SaRo E235-1000, bilevel Green car", "car05_green.png")
    save(R.three_quarter(g, eye=(6.0, 3.25, 0.3), tgt=(14.0, 2.7, 0.0), fov=70, camlight=0.6), "Car 5 SaRo E235-1000, upper deck", "car05_green_interior.png")
    pj = [e for e in man if e["file"] == "car_p1_kuha_e234_1100"]
parts = []; x = 0.0
for e in man:
    x += e["gap"]; parts += R.place(car(e["file"]), dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"]
n = len(man)
save(R.three_quarter(parts, W=2600, H=700, eye=(-40.0, 12.0, 95.0), tgt=(x / 2 - 30, 1.5, 0.0), fov=32, camlight=0.4),
     f"Full {n}-car set, {nice(lead)} leading", "set_full.png")
save(R.three_quarter(parts, W=1800, H=900, eye=(-14.0, 3.0, -9.0), tgt=(20.0, 2.0, 0.0), fov=30, camlight=0.4), f"{set_name}, front of the set", "set_front.png")
# photo comparison
if key == "0":
    ph = Image.open(f"{REFS}/e235_0_shibuya23.png").convert('RGB'); cap = "Photo of E235-0 set 23 at Shibuya, Yamanote green (left) and the model in Chuo-Sobu yellow from a similar viewpoint (right)"
    eye, tgt, fov = (-10.5, 1.8, -3.6), (10.0, 2.0, 1.2), 25
else:
    ph = Image.open(f"{REFS}/j10_threequarter.jpg").convert('RGB').crop((110, 0, 1330, 813)); cap = "Photo of set J-10 (left) and the model from a similar viewpoint (right)"
    eye, tgt, fov = (-13.5, 2.3, -6.2), (12.0, 1.5, 2.6), 23
W = 1200; H = int(round(ph.height * W / ph.width)); ph = ph.resize((W, H))
pr = R.place(cl, 0) + [p for i in range(1, 4) for p in R.place(car(man[i]["file"]), dx=sum(m["length"] for m in man[:i]) + sum(m["gap"] for m in man[:i + 1]), flip=man[i]["flip"], carlen=man[i]["length"])]
rr = R.three_quarter(pr, W=W, H=H, eye=eye, tgt=tgt, fov=fov, camlight=0.4)
cmp = Image.new('RGB', (2 * W + 20, H + 60), 'white'); cmp.paste(ph, (0, 60)); cmp.paste(rr, (W + 20, 60))
ImageDraw.Draw(cmp).text((12, 16), cap, fill=(0, 0, 0), font=F)
cmp.save(f"{OUT}/photo_comparison.png")
