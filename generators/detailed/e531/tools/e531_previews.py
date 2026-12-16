"""Preview renders for the E531 set.  usage: xvfb-run -a python3 e531_previews.py GLBDIR OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def car(n, doors=0.0, sides=("left", "right")): return R.load_glb(f"{O}/{n}.glb", doors, sides)[0]
def save(img, t, name):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, img.width, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F)
    img.save(f"{OUT}/{name}")
man = json.load(open(f"{O}/formation.json"))
c1, c2 = car("car01_kuha_e530_0"), car("car02_moha_e530_0")
save(R.three_quarter(c1 + R.place(c2, dx=man[0]["length"]), eye=(-9.0, 3.0, -8.5), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4),
     "Car 1 KuHa E530-0, cab front three-quarter, headlamps on", "car_lead_cab_front.png")
save(R.three_quarter(c1, W=1000, H=1100, eye=(-7.0, 2.2, 0.0), tgt=(0.0, 2.1, 0.0), fov=36, camlight=0.4), "Car 1 KuHa E530-0, straight front", "car_lead_front.png")
save(R.three_quarter(c1, W=1400, H=1000, eye=(-3.2, 2.9, -2.4), tgt=(0.2, 2.3, 0.0), fov=40, camlight=0.4), "Car 1 KuHa E530-0, cab close-up", "cab_closeup.png")
ct = car("car15_kuha_e531_1000")
save(R.three_quarter(ct, eye=(-8.0, 3.0, 9.0), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), "Car 15 KuHa E531-1000, tail lamps on", "car_tail.png")
c3 = car("car03_moha_e531_1000")
save(R.three_quarter(c3, eye=(-6.0, 4.5, 13.0), tgt=(8.0, 2.2, 0.0), fov=40, camlight=0.4), "Car 3 MoHa E531-1000, pantograph car", "car_intermediate.png")
c9 = car("car09_saha_e531_0")
save(R.three_quarter(c9, eye=(0.8, 2.6, 0.3), tgt=(12.0, 1.8, 0.0), fov=70, camlight=0.6), "Car 9 SaHa E531-0, interior with semi cross seats", "car_interior.png")
g = car("car04_saro_e530_0")
save(R.three_quarter(g, eye=(-6.0, 4.0, 14.0), tgt=(9.0, 2.2, 0.0), fov=42, camlight=0.4), "Car 4 SaRo E530-0, bilevel Green car", "car04_green.png")
save(R.three_quarter(g, eye=(6.0, 3.25, 0.3), tgt=(14.0, 2.7, 0.0), fov=70, camlight=0.6), "Car 4 SaRo E530-0, upper deck", "car04_green_interior.png")
# doors: car 2 with the left doors open, Green car 5 with the right doors open, cab car 1 with both
d2 = car("car02_moha_e530_0", 1.0, ("left",)); d5 = car("car05_saro_e531_0", 1.0, ("right",)); d1 = car("car01_kuha_e530_0", 1.0)
a = R.three_quarter(d2, W=1400, H=700, eye=(-4.0, 3.0, 12.0), tgt=(9.0, 2.0, 0.0), fov=40, camlight=0.4)
b = R.three_quarter(d5, W=1400, H=700, eye=(-4.0, 3.0, -12.0), tgt=(9.0, 2.0, 0.0), fov=40, camlight=0.4)
c = R.three_quarter(d1, W=1400, H=700, eye=(-6.0, 3.2, 10.0), tgt=(6.0, 2.0, 0.0), fov=40, camlight=0.4)
img = Image.new("RGB", (1400, 2160), "white")
for k, (im, t) in enumerate(((a, "Car 2: doors_open_left at the end of the clip"), (b, "Car 5 (Green car): doors_open_right, single leaves"),
                             (c, "Car 1: doors_open_both; the crew door stays shut"))):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 1400, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F)
    img.paste(im, (0, k * 720))
img.save(f"{OUT}/e531_doors_check.png")
parts = []; x = 0.0
for e in man:
    x += e["gap"]; parts += R.place(car(e["file"]), dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"]
save(R.three_quarter(parts, W=2600, H=700, eye=(-40.0, 12.0, 95.0), tgt=(x / 2 - 30, 1.5, 0.0), fov=32, camlight=0.4),
     "Full 15-car set (10 + 5), car 1 KuHa E530-0 leading", "set_full.png")
save(R.three_quarter(parts, W=1800, H=900, eye=(-14.0, 3.0, -9.0), tgt=(20.0, 2.0, 0.0), fov=30, camlight=0.4), "E531, front of the set", "set_front.png")
mid = sum(e["length"] + e["gap"] for e in man[:10])
save(R.three_quarter(parts, W=1800, H=900, eye=(mid - 14.0, 3.0, -8.0), tgt=(mid + 2.0, 2.0, 0.0), fov=34, camlight=0.4),
     "Cars 10 and 11, where the 10-car and 5-car sets meet", "set_coupling.png")
print("done", round(x, 2), "m")
