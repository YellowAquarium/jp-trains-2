"""Preview renders and the photo comparison for the Odakyu 4000 set."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1], sys.argv[2]
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def car(n): return R.load_glb(f"{O}/{n}.glb")[0]
def save(img, name): img.save(f"{OUT}/{name}")
def label(img, t):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, img.width, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F); return img
# glTF axes: x along the car, y up, z = -model y. Eyes given in glTF coordinates.
c10 = car("car10_kuha_4050"); c09 = car("car09_deha_4000"); c01 = car("car01_kuha_4550")
save(label(R.three_quarter(c10, eye=(-9.0, 3.2, -9.5), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), "Car 10 KuHa 4050, cab front three-quarter"), "car10_cab_front.png")
save(label(R.three_quarter(c10, eye=(-6.5, 2.4, 0.0), tgt=(0.0, 2.0, 0.0), fov=40, camlight=0.4), "Car 10 KuHa 4050, straight front"), "car10_front.png")
save(label(R.three_quarter(c09, eye=(-6.0, 4.5, 13.0), tgt=(8.0, 2.2, 0.0), fov=40, camlight=0.4), "Car 9 DeHa 4000, pantograph car"), "car09_intermediate.png")
save(label(R.three_quarter(c01, eye=(-8.0, 3.0, 9.0), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), "Car 1 KuHa 4550, tail lamps on"), "car01_tail.png")
save(label(R.three_quarter(c09, eye=(0.6, 2.6, 0.3), tgt=(12.0, 1.8, 0.0), fov=70, camlight=0.6), "Car 9 interior, looking along the car"), "car09_interior.png")
# whole train from the side
man = json.load(open(f"{O}/formation.json")); parts = []; x = 0.0
for e in man:
    parts += R.place(car(e["file"]), dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"] + e["gap"]
save(label(R.three_quarter(parts, W=2400, H=700, eye=(-30.0, 9.0, 70.0), tgt=(60.0, 1.5, 0.0), fov=30, camlight=0.4), "Full 10-car set, car 10 leading"), "set_full.png")
# photo comparison: photo of 4053 next to a render from a similar viewpoint
ph = Image.open(os.environ.get('ODQ_PHOTO', '/mnt/user-data/uploads/ceb0a304-image.png')).convert('RGB').resize((1200, 801))
rr = R.three_quarter(c10 + R.place(c09, dx=20.15), W=1200, H=801, eye=(-10.5, 2.0, -4.3), tgt=(9.0, 1.9, 1.6), fov=34, camlight=0.4)
cmp = Image.new('RGB', (2420, 861), 'white'); cmp.paste(ph, (0, 60)); cmp.paste(rr, (1220, 60))
ImageDraw.Draw(cmp).text((12, 16), "Photo of 4053 (left) and the model from a similar viewpoint (right)", fill=(0, 0, 0), font=F)
save(cmp, "photo_comparison.png")
