"""Lays the reference drawings over the model at true scale.
usage: xvfb-run -a python3 e233_2000_overlay.py GLBDIR REFDIR OUTDIR
  front_dest_boards.png (left drawing): centre column 415, 245.5 px per metre, top of the emerald band (1.82 m) at row 570
  kychung_side_front.png: 45.64 px per metre (door spacing 4.82 m). Car 10 face at column 957.5, rail at row 282;
  car 9 centre at column 500.5, rail at row 557; small front view centred on column 1091, rail at row 282.
  The side drawing shows the right-hand side with the front at the right, so the car is turned round to match."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw
D, REF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
def blend(im, ref, box, name, a=0.5):
    crop = ref.crop(tuple(int(round(v)) for v in box)).resize(im.size, Image.LANCZOS)
    Image.blend(im.convert("RGB"), crop, a).save(f"{OUT}/{name}")
cab = R.load_glb(f"{D}/car10_kuha_e233_2000.glb")[0]
mid = R.load_glb(f"{D}/car09_moha_e233_2400.glb")[0]
# front, big drawing
k = 245.5; fx0, fx1, fz0, fz1 = -1.65, 1.65, 0.0, 3.75
fr = R.ortho_view(cab, "front", int((fx1 - fx0) * k), int((fz1 - fz0) * k), fx0, fx1, fz0, fz1, camlight=0.4)
# ortho front view looks along +X from -X: image right is glTF -Z = build +y = left as you face... check by u
ref = Image.open(f"{REF}/front_dest_boards.png").convert("RGB")
blend(fr, ref, (415 + fx0 * k, 570 - (fz1 - 1.82) * k, 415 + fx1 * k, 570 - (fz0 - 1.82) * k), "overlay_front_drawing.png")
# front, small view in the K.Y. Chung drawing
kc = 45.64; S = 6
fr2 = R.ortho_view(cab, "front", int((fx1 - fx0) * kc * S), int((fz1 - fz0) * kc * S), fx0, fx1, fz0, fz1, camlight=0.4)
ky = Image.open(f"{REF}/kychung_side_front.png").convert("RGB")
blend(fr2, ky, (1091 + fx0 * kc, 282 - fz1 * kc, 1091 + fx1 * kc, 282 - fz0 * kc), "overlay_front_kychung.png")
# side, car 10 (turned round: face at x = 20 in render space)
sx0, sx1, sz0, sz1 = -0.4, 20.6, -0.1, 5.0
side = R.ortho_view(R.place(cab, flip=True), "side", int((sx1 - sx0) * kc * 4), int((sz1 - sz0) * kc * 4), sx0, sx1, sz0, sz1, camlight=0.3)
col = lambda X: 957.5 - (20 - X) * kc
blend(side, ky, (col(sx0), 282 - sz1 * kc, col(sx1), 282 - sz0 * kc), "overlay_side_car10.png")
im = Image.open(f"{OUT}/overlay_side_car10.png"); w, h = im.size
im.crop((int(w * (15.5 - sx0) / (sx1 - sx0)), 0, w, h)).save(f"{OUT}/overlay_side_car10_cab.png")
# side, car 9
side9 = R.ortho_view(R.place(mid, flip=True), "side", int((sx1 - sx0) * kc * 4), int((sz1 - sz0) * kc * 4), sx0, sx1, sz0, sz1, camlight=0.3)
col9 = lambda X: 500.5 + (X - 10) * kc
blend(side9, ky, (col9(sx0), 557 - sz1 * kc, col9(sx1), 557 - sz0 * kc), "overlay_side_car9.png")
print("ok")
