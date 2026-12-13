"""Preview renders and photo comparisons for the N700S J set. argv: GLB folder, output folder."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from camfit import shaded
from PIL import Image, ImageDraw, ImageFont
O, OUT = sys.argv[1], sys.argv[2]
REFS = '/home/user/w/refs/'
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def car(n): return R.load_glb(f"{O}/{n}.glb")[0]
def save(img, name): img.save(f"{OUT}/{name}")
def label(img, t):
    d = ImageDraw.Draw(img); d.rectangle((0, 0, img.width, 40), fill=(255, 255, 255)); d.text((12, 8), t, fill=(0, 0, 0), font=F); return img
def view(parts, W, H, eye, tgt, fov, far=400.0, camlight=0.4):
    return R.render(parts, W, H, R.look_at(eye, tgt), R.persp(fov, W / H, 0.1, far), eye, camlight=camlight)
# glTF axes: x along the car, y up, z = -model y. Eyes are in glTF coordinates.
man = json.load(open(f"{O}/formation.json")); full = []; x = 0.0
for e in man:
    full += R.place(car(e["file"]), dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"] + e["gap"]
c1, c5, c8, c16, c2, c9 = (car(n) for n in ("car01_743", "car05_745_300", "car08_735", "car16_744", "car02_747", "car09_736"))
save(label(view(full, 2600, 700, (140.0, 45.0, 310.0), (200.0, 0.0, 0.0), 22, far=900), "Full 16-car J set, car 1 (743) leading"), "set_full.png")
save(label(view(full, 2000, 800, (-12.0, 4.5, 20.0), (40.0, 1.5, 0.0), 36), "Cars 1 to 3, car 1 leading"), "set_front.png")
save(label(view(c1, 1600, 900, (-9.0, 3.0, -9.0), (4.0, 1.8, 0.0), 34), "Car 1 (743), cab front three-quarter"), "car01_cab_front.png")
save(label(view(c1, 1600, 900, (-8.0, 1.9, 0.0), (0.0, 1.5, 0.0), 40), "Car 1 (743), straight front"), "car01_front.png")
save(label(view(c1, 1600, 900, (-3.2, 3.6, 3.8), (2.6, 1.7, 0.0), 42), "Car 1 (743), nose close-up"), "cab_closeup.png")
save(label(view(c5, 1600, 900, (-6.0, 5.0, 13.0), (9.0, 2.4, 0.0), 40), "Car 5 (745-300), pantograph with side shields"), "car05_intermediate.png")
save(label(view(c8, 1600, 900, (-6.0, 4.0, 13.0), (9.0, 2.0, 0.0), 40), "Car 8 (735), Green car"), "car08_green.png")
tail = R.place(c16, flip=True, carlen=27.35)
save(label(view(tail, 1600, 900, (36.0, 3.0, 9.0), (23.0, 1.8, 0.0), 34), "Car 16 (744), Tokyo end, tail lamps on"), "car16_tail.png")
save(label(view(c2, 1600, 900, (2.3, 2.95, -0.2), (16.0, 2.2, -0.2), 70, camlight=0.6), "Car 2 (747) interior, ordinary class 3+2"), "car02_interior.png")
save(label(view(c9, 1600, 900, (2.3, 2.95, 0.0), (16.0, 2.2, 0.0), 70, camlight=0.6), "Car 9 (736) interior, Green class 2+2"), "car09_green_interior.png")
def compare(photo, cam, name, title):
    c = json.load(open(cam)); q = np.array(c['q'])
    ph = Image.open(REFS + photo).convert('RGB')
    rr = shaded(full, q, c['W'], c['H'], c['cx'], c['cy'])
    s = 900 / ph.width; ph = ph.resize((900, round(ph.height * s))); rr = rr.resize(ph.size)
    cmp = Image.new('RGB', (2 * ph.width + 20, ph.height + 60), 'white'); cmp.paste(ph, (0, 60)); cmp.paste(rr, (ph.width + 20, 60))
    ImageDraw.Draw(cmp).text((12, 16), title, fill=(0, 0, 0), font=F); save(cmp, name)
compare('q3_kyoto.jpg', '/home/user/w/out/cam_q3.json', 'photo_comparison_1.png', "Kyoto photo (left) and the model with the camera fitted to it (right)")
compare('front_j1.jpg', '/home/user/w/out/cam_front.json', 'photo_comparison_2.png', "J1 front photo (left) and the model with the camera fitted to it (right)")
