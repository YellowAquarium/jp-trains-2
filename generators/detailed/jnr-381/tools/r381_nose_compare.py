"""Before and after picture of the rounder nose: three-quarter close-up and plan view of the cab end."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw, ImageFont
OLD, NEW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
tiles = []
for d in (OLD, NEW):
    c = R.load_glb(f"{d}/car6_kumoha_381.glb")[0]
    a = R.three_quarter(c, W=800, H=600, eye=(-3.2, 2.2, -3.4), tgt=(0.6, 1.7, -0.2), fov=50, camlight=0.4)
    b = R.three_quarter(c, W=800, H=600, eye=(1.6, 9.0, 0.01), tgt=(1.6, 0.0, 0.0), fov=26, camlight=0.4)
    tiles.append((a, b))
img = Image.new('RGB', (1620, 1300), 'white'); d = ImageDraw.Draw(img)
d.text((12, 10), "Cab nose before (left) and after (right): three-quarter view and view from above", fill=(0, 0, 0), font=F)
for i, (a, b) in enumerate(tiles):
    img.paste(a, (i * 820, 60)); img.paste(b, (i * 820, 680))
img.save(OUT)
