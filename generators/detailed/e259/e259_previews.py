"""Preview renders for the E259 set.  usage: e259_previews.py GLBDIR OUTDIR [quick]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1], sys.argv[2]; quick = len(sys.argv) > 3
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def car(n, doors=None): return R.load_glb(f"{O}/{n}.glb", doors)[0]
def save(img, t, name):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, img.width, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F); img.save(f"{OUT}/{name}")
man = json.load(open(f"{O}/formation.json"))
def setparts(entries, doors=None):
    parts = []; x = 0.0
    for e in entries:
        x += e["gap"]; parts += R.place(car(e["file"], doors), dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"]
    return parts, x
cl = car("car12_kuro_e259")
lead2, _ = setparts(man[:2])
save(R.three_quarter(lead2, eye=(-9.0, 3.0, -8.5), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), "E259 N'EX: car 12 KuRo E259 (Green car) leading, headlamps on", "car_lead_cab_front.png")
save(R.three_quarter(cl, W=1000, H=1100, eye=(-7.0, 2.2, 0.0), tgt=(0.0, 2.1, 0.0), fov=36, camlight=0.4), "Car 12 KuRo E259, straight front", "car_lead_front.png")
save(R.three_quarter(cl, W=1400, H=1000, eye=(-3.6, 3.6, -3.2), tgt=(0.6, 2.8, 0.0), fov=42, camlight=0.4), "Car 12 KuRo E259, cab close-up", "cab_closeup.png")
if quick: sys.exit()
save(R.three_quarter(cl, W=1400, H=1000, eye=(-2.0, 7.5, -4.5), tgt=(3.0, 3.4, 0.0), fov=42, camlight=0.4), "Car 12 KuRo E259, cab from above", "cab_above.png")
mid, _ = setparts(man[5:8])
save(R.three_quarter(mid, W=2000, H=900, eye=(10.0, 4.0, -22.0), tgt=(21.0, 2.0, 0.0), fov=40, camlight=0.4), "Cars 7 and 6: the two units coupled cab to cab (lamps off)", "coupled_cabs.png")
save(R.three_quarter(car(man[-1]["file"]), eye=(-8.0, 3.0, 9.0), tgt=(3.0, 2.0, 0.0), fov=34, camlight=0.4), "Car 1 KuHa E258, tail lamps on", "car_tail.png")
p5 = car("car11_moha_e259_500")
save(R.three_quarter(p5, eye=(-6.0, 5.0, 13.0), tgt=(8.0, 2.4, 0.0), fov=40, camlight=0.4), "Car 11 MoHa E259-500, two pantographs (rear one lowered)", "car_intermediate.png")
save(R.three_quarter(p5, eye=(1.6, 2.6, 0.3), tgt=(12.0, 1.8, 0.0), fov=70, camlight=0.6), "Car 11 MoHa E259-500, interior looking along the car", "car_interior.png")
save(R.three_quarter(cl, eye=(15.0, 2.6, 0.3), tgt=(6.0, 1.8, 0.0), fov=70, camlight=0.6), "Car 12 KuRo E259, Green car interior (2+1 seats)", "car_green_interior.png")
# doors open
dl = car("car10_moha_e258_500", "right")
save(R.three_quarter(dl, eye=(-4.0, 3.0, -11.0), tgt=(4.0, 2.0, 0.0), fov=40, camlight=0.4), "Car 10 MoHa E258-500, right side doors open (doors_open_right)", "doors_open_right.png")
d2, _ = setparts(man[:2], "both")
save(R.three_quarter(d2, eye=(-6.0, 3.0, -11.0), tgt=(4.0, 2.0, 0.0), fov=40, camlight=0.4), "Cars 12 and 11, doors open on both sides", "doors_open_cab.png")
parts, x = setparts(man)
save(R.three_quarter(parts, W=2600, H=700, eye=(-25.0, 16.0, -62.0), tgt=(x / 2 - 45, 0.0, 0.0), fov=40, camlight=0.4), "E259 N'EX, full 12-car set (6+6), car 12 leading towards Narita Airport", "set_full.png")
save(R.three_quarter(parts, W=1800, H=900, eye=(-14.0, 3.0, -9.0), tgt=(20.0, 2.0, 0.0), fov=30, camlight=0.4), "E259 N'EX, front of the set", "set_front.png")
# photo comparisons (photos sent by the user)
REF = os.environ.get("E259_REFS", os.path.expanduser("~/e259/refs"))
two, _ = setparts(man[:2])
for fn, cap, eye, tgt, fov, out in (
        ("photo_cab_threequarter.png", "Your three-quarter photo of the E259 N'EX (left) and the model from the same viewpoint, camera fitted to the photo (right)",
         (-26.695, 7.516, -13.788), (28.498, -1.992, 7.544), 11.871, "photo_comparison.png"),
        ("photo_e259_grey_nose.png", "Second photo sent by the user (left) and the model from a similar viewpoint (right)",
         (-7.0, 1.4, -4.2), (7.0, 2.1, 1.4), 42, "photo_comparison_2.png")):
    ph = Image.open(f"{REF}/{fn}").convert("RGB")
    W = 1000; H = int(round(ph.height * W / ph.width)); ph = ph.resize((W, H))
    rr = R.three_quarter(two, W=W, H=H, eye=eye, tgt=tgt, fov=fov, camlight=0.6)
    cmp = Image.new("RGB", (2 * W + 20, H + 60), "white"); cmp.paste(ph, (0, 60)); cmp.paste(rr, (W + 20, 60))
    ImageDraw.Draw(cmp).text((12, 16), cap, fill=(0, 0, 0), font=F); cmp.save(f"{OUT}/{out}")
# cab close-up beside the same photo
ph = Image.open(f"{REF}/photo_cab_threequarter.png").convert("RGB"); S = 2; W, H = ph.size
rr = R.three_quarter(two, W=W * S, H=H * S, eye=(-26.695, 7.516, -13.788), tgt=(28.498, -1.992, 7.544), fov=11.871, camlight=0.6)
box = (330, 100, 760, 500)
a = ph.resize((W * S, H * S)).crop(tuple(v * S for v in box)); b = rr.crop(tuple(v * S for v in box))
c = Image.new("RGB", (a.width * 2 + 20, a.height + 60), "white"); c.paste(a, (0, 60)); c.paste(b, (a.width + 20, 60))
ImageDraw.Draw(c).text((12, 16), "Cab and nose: your photo (left) and the model from the same viewpoint (right)", fill=(0, 0, 0), font=F)
c.save(f"{OUT}/photo_comparison_cab.png")
