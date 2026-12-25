"""Front view check, scaled on a known height.
usage: python3 e233_6000_overlay_front.py RENDER.png IMAGE.png CENTRE_COL ROW_OF_Z Z PX_PER_M OUT.png"""
import sys
from PIL import Image
# usage: ov.py render.png image.png cx z_anchor_row z_anchor_m pxpm out [k=200 fz1=3.85 fx0=-1.65]
r = Image.open(sys.argv[1]).convert("RGB"); p = Image.open(sys.argv[2]).convert("RGB")
cx, row, za, pp = map(float, sys.argv[3:7]); out = sys.argv[7]
k, fz1, fx0 = 200, 3.85, -1.65
s = pp / k   # image px per render px
box = (cx + fx0 * pp, row - (fz1 - za) * pp, cx + fx0 * pp + r.width * s, row - (fz1 - za) * pp + r.height * s)
c = p.crop(tuple(int(round(v)) for v in box)).resize(r.size, Image.LANCZOS)
Image.blend(r, c, 0.5).save(out)
