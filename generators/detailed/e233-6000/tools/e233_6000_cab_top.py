"""Close-ups of the top of both cab ends of each cab car (QC).
usage: xvfb-run -a python3 e233_6000_cab_top.py OUT.png CAR.glb ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
out = sys.argv[1]; ims = []
for g in sys.argv[2:]:
    c = R.load_glb(g)[0]
    for eye in ((-2.0, 3.4, 1.6), (-2.6, 3.0, -0.6), (-1.2, 4.2, -2.0), (24.0, 3.6, 1.8)):
        tgt = (0.25, 3.3, 0.0) if eye[0] < 0 else (19.85, 2.6, 0.0)
        ims.append(R.three_quarter(c, 640, 400, tgt=tgt, eye=eye, fov=38, camlight=0.3))
W = 4 * 640; sh = Image.new("RGB", (W, 400 * ((len(ims) + 3) // 4)), "white")
for i, im in enumerate(ims): sh.paste(im, ((i % 4) * 640, (i // 4) * 400))
sh.save(out)
