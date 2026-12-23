import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import render as R
out = sys.argv[1]; f = sys.argv[2]
P = R.load_glb(f)[0]
ims = [R.three_quarter(P, 1200, 800, tgt=(2.5, 2.0, 0), eye=(-7.5, 2.4, 4.0), fov=38, camlight=0.3),
       R.ortho_view(P, "front", 1200, 800, -2.2, 2.2, -0.1, 3.9, camlight=0.4),
       R.ortho_view(P, "side", 1200, 800, -0.5, 5.5, 0.0, 4.0, camlight=0.3),
       R.three_quarter(P, 1200, 800, tgt=(3, 2.2, 0), eye=(-5.0, 6.0, -6.0), fov=40, camlight=0.3)]
W = Image.new("RGB", (2400, 1600))
for k, im in enumerate(ims): W.paste(im, ((k % 2) * 1200, (k // 2) * 800))
W.save(out)
