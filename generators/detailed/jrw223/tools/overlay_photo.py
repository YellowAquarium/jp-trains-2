"""true overlay: render CAR(s) from a fitted camera and lay the reference over it semi-transparently.
usage: xvfb-run -a python3 overlay_photo.py RENDER_DIR CAM.json PHOTO OUT.png ALPHA CAR.glb[@dx][:flip] ...
Writes OUT.png: left = render with the photo's edges in red, right = 50/50 blend."""
import sys, json; sys.path.insert(0, sys.argv[1])
import render as R, numpy as np
from PIL import Image, ImageFilter
cam = json.load(open(sys.argv[2])); ph = Image.open(sys.argv[3]).convert('RGB'); out = sys.argv[4]; al = float(sys.argv[5])
parts = []
for a in sys.argv[6:]:
    flip = a.endswith(':flip'); a = a.replace(':flip', '')
    dx = 0.0
    if '@' in a: a, d = a.split('@'); dx = float(d)
    parts += R.place(R.load_glb(a)[0], dx=dx, flip=flip)
W, H = ph.size; S = 2
im = R.render(parts, W * S, H * S, R.look_at(cam['eye'], cam['tgt'], cam.get('up', (0, 1, 0))), R.persp(cam['fov'], W / H, 0.1, 400), cam['eye'], ss=1, camlight=0.3)
ph2 = ph.resize((W * S, H * S), Image.LANCZOS)
e = np.asarray(ph2.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float)
ov = np.asarray(im).copy(); ov[e > 60] = (230, 20, 20)
bl = Image.blend(im, ph2, al)
res = Image.new('RGB', (W * S * 2, H * S), 'white'); res.paste(Image.fromarray(ov), (0, 0)); res.paste(bl, (W * S, 0))
res.save(out); print('ok', out)
