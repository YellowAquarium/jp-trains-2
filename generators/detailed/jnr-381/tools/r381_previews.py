"""Preview renders and the photo comparisons for the JNR 381 set."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
UP = '/mnt/user-data/uploads/'
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def car(n): return R.load_glb(f"{O}/{n}.glb")[0]
def save(img, name): img.save(f"{OUT}/{name}")
def label(img, t):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, img.width, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F); return img
# glTF axes: x along the car, y up, z = -model y. Eyes given in glTF coordinates.
c6 = car("car6_kumoha_381"); c5 = car("car5_moha_380"); c1 = car("car1_kuha_381"); g = car("spare_kuha_381_0_gangway")
save(label(R.three_quarter(c6, eye=(-9.0, 3.2, -9.5), tgt=(3.0, 2.2, 0.0), fov=34, camlight=0.4), "Car 6 KuMoHa 381, cab front three-quarter"), "car6_cab_front.png")
save(label(R.three_quarter(c6, eye=(-7.5, 2.4, 0.0), tgt=(0.0, 2.2, 0.0), fov=40, camlight=0.4), "Car 6 KuMoHa 381, straight front"), "car6_front.png")
save(label(R.three_quarter(g, eye=(-9.0, 3.2, 9.5), tgt=(3.0, 2.2, 0.0), fov=34, camlight=0.4), "Spare KuHa 381-0 with the through-gangway cab"), "spare_gangway_cab.png")
save(label(R.three_quarter(c5, eye=(-6.0, 4.5, 13.0), tgt=(8.0, 2.2, 0.0), fov=40, camlight=0.4), "Car 5 MoHa 380, pantograph car"), "car5_intermediate.png")
save(label(R.three_quarter(c1, eye=(-8.0, 3.0, 9.0), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), "Car 1 KuHa 381, tail lamps on"), "car1_tail.png")
save(label(R.three_quarter(c6, eye=(6.0, 2.6, 0.3), tgt=(16.0, 1.9, 0.0), fov=70, camlight=0.6), "Car 6 interior, looking along the car"), "car6_interior.png")
man = json.load(open(f"{O}/formation.json")); parts = []; x = 0.0
for e in man:
    parts += R.place(car(e["file"]), dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"] + e["gap"]
save(label(R.three_quarter(parts, W=2400, H=700, eye=(-18.0, 7.0, 42.0), tgt=(48.0, 1.5, 0.0), fov=34, camlight=0.4), "Full 6-car set, car 6 leading"), "set_full.png")
def compare(photo, name, title, **cam):
    ph = Image.open(UP + photo).convert('RGB'); ph = ph.resize((900, round(ph.height * 900 / ph.width)))
    rr = R.three_quarter(parts, W=ph.width, H=ph.height, camlight=0.4, **cam)
    cmp = Image.new('RGB', (2 * ph.width + 20, ph.height + 60), 'white'); cmp.paste(ph, (0, 60)); cmp.paste(rr, (ph.width + 20, 60))
    ImageDraw.Draw(cmp).text((12, 16), title, fill=(0, 0, 0), font=F); save(cmp, name)
compare('8532a9df-381_photo_1.png', 'photo_comparison_1.png', "Your first photo (left) and the model from a similar viewpoint (right)",
        eye=(-10.5, 2.2, -9.0), tgt=(18.0, 2.4, 4.0), fov=40)
compare('7e07068e-381_photo_2.png', 'photo_comparison_2.png', "Your second photo (left) and the model from a similar viewpoint (right)",
        eye=(-12.0, 2.6, 3.4), tgt=(40.0, 0.6, -7.0), fov=28)
