"""head-on render of a cab car beside a reference crop, plus a 50% overlay. usage: front_cmp.py CAR.glb REF.png x0 y0 x1 y1 zbot ztop OUT.png [mirror]
ref crop box (pixels) maps to the face from y=-1.475..1.475 (crop x0..x1) and z zbot..ztop (crop y1..y0)"""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
car, ref = sys.argv[1:3]; x0, y0, x1, y1 = map(float, sys.argv[3:7]); zb, zt = map(float, sys.argv[7:9]); out = sys.argv[9]
HW = 1.475
W = 700; H = int(W * (zt - zb) / (2 * HW))
im = R.ortho_view(R.place(R.load_glb(car)[0]), "front", W, H, -HW, HW, zb, zt, camlight=0.4)
r = Image.open(ref).convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))).resize((W, H))
if len(sys.argv) > 10: r = r.transpose(Image.FLIP_LEFT_RIGHT)
ov = Image.blend(im.convert("RGB"), r, 0.5)
o = Image.new("RGB", (W * 3 + 20, H), "white"); o.paste(r, (0, 0)); o.paste(im.convert("RGB"), (W + 10, 0)); o.paste(ov, (2 * W + 20, 0)); o.save(out)
