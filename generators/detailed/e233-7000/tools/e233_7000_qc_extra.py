"""Extra QC close-ups: top of the cab face (destination display, lamps, roof edge) from three angles on cars 10 and 1,
and the gangway end of car 10 and of a middle car.  usage: xvfb-run -a python3 e233_7000_qc_extra.py RENDER_DIR GLBDIR OUT.png"""
import sys; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageDraw
D, OUT = sys.argv[2:4]
W, H = 640, 420
shots = []
for car, lab in (("car10_kuha_e233_7000", "car 10"), ("car01_kuha_e232_7000", "car 1")):
    ps = R.place(R.load_glb(f"{D}/{car}.glb")[0])
    for name, kw in (("face top, head-on", dict(tgt=(0.0, 3.25, 0.0), eye=(-4.0, 3.3, 0.0), fov=34)),
                     ("face top, from left", dict(tgt=(0.1, 3.2, 0.6), eye=(-2.4, 3.9, 2.6), fov=40)),
                     ("face top, from right", dict(tgt=(0.1, 3.2, -0.6), eye=(-2.4, 3.9, -2.6), fov=40))):
        shots.append((f"{lab}, {name}", R.three_quarter(ps, W, H, camlight=0.3, **kw)))
for car, lab in (("car10_kuha_e233_7000", "car 10"), ("car05_moha_e233_7000", "car 5")):
    ps = R.place(R.load_glb(f"{D}/{car}.glb")[0])
    shots.append((f"{lab}, gangway end", R.three_quarter(ps, W, H, tgt=(20.0, 2.0, 0.0), eye=(24.0, 3.0, 3.2), fov=44, camlight=0.3)))
    shots.append((f"{lab}, x = 0 end roof" if lab != "car 10" else f"{lab}, roof over the cab", R.three_quarter(ps, W, H, tgt=(1.5, 3.6, 0.0), eye=(-3.0, 5.4, 3.0), fov=44, camlight=0.3)))
cols = 3; rows = (len(shots) + cols - 1) // cols
sheet = Image.new("RGB", (W * cols, (H + 28) * rows), "white"); d = ImageDraw.Draw(sheet)
for i, (t, im) in enumerate(shots):
    x, y = (i % cols) * W, (i // cols) * (H + 28); d.text((x + 8, y + 6), t, fill=(20, 20, 20)); sheet.paste(im, (x, y + 28))
sheet.save(OUT)
