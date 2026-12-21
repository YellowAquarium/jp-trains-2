"""Close-ups of every cab corner of both cab cars (top, windscreen, bands, bumper and skirt), the cab side emblem and
the skyline graphic, for checking gaps, slits, holes, z-fighting and stray faces.
usage: xvfb-run -a python3 e233_8000_cab_qc.py RENDER_DIR OUT.png CAR.glb:label ..."""
import sys; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[2]; cars = [a.split(":") for a in sys.argv[3:]]
W, H = 420, 340
try: f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 16)
except Exception: f = ImageFont.load_default()
# (label, target, eye offset) with s = +1 / -1 for the two sides (glTF: X along the car, Y up, Z sideways)
V = [("top corner, tight", lambda s: ((0.20, 3.40, s * 1.38), (-0.6, 3.7, s * 2.1))),
     ("roof corner", lambda s: ((0.25, 3.45, s * 1.30), (-1.4, 4.2, s * 2.6))),
     ("windscreen edge", lambda s: ((0.10, 2.70, s * 1.35), (-1.6, 2.9, s * 2.4))),
     ("bands at corner", lambda s: ((0.20, 1.65, s * 1.40), (-1.5, 1.9, s * 2.5))),
     ("bumper and skirt", lambda s: ((0.10, 0.90, s * 1.20), (-1.7, 1.2, s * 2.2))),
     ("face head-on, upper", lambda s: ((0.0, 3.3, s * 0.9), (-2.2, 3.3, s * 1.1))),
     ("emblem", lambda s: ((2.55, 2.70, s * 1.48), (2.2, 2.8, s * 3.0))),
     ("skyline", lambda s: ((10.0, 1.72, s * 1.48), (9.4, 1.9, s * 4.2))),
     ("coupler, low", lambda s: ((0.0, 0.70, 0.0), (-1.9, 0.45, s * 1.0))),
     ("coupler, side", lambda s: ((0.0, 0.70, 0.0), (-0.9, 0.95, s * 1.6)))]
rows = len(cars) * 2
sheet = Image.new("RGB", (len(V) * W, rows * (H + 24) + 30), "white"); d = ImageDraw.Draw(sheet)
d.text((8, 6), "E233-8500 cab QC close-ups", fill=(20, 20, 20), font=f)
y = 30
for path, label in cars:
    c = R.load_glb(path)[0]
    for s in (1, -1):
        for k, (vn, vf) in enumerate(V):
            tgt, eye = vf(s)
            sheet.paste(R.three_quarter(c, W, H, tgt=tgt, eye=eye, fov=38, camlight=0.3), (k * W, y + 24))
            d.text((k * W + 6, y + 4), f"{label} {'+Z' if s > 0 else '-Z'} side: {vn}", fill=(40, 40, 40), font=f)
        y += H + 24
sheet.save(OUT)
