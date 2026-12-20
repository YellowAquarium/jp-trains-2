"""Close-ups of a Green car (door and deck joints, lowered floor, roof, both end walls) for QC.  usage: xvfb-run -a python3 e233_0_green_qc.py CAR.glb OUT.png"""
import sys; sys.path.insert(0, '.')
import render as R
from PIL import Image
c = R.load_glb(sys.argv[1])[0]
V = [((4.3, 2.2, 1.47), (2.0, 2.6, 4.5)), ((15.7, 2.2, 1.47), (18.0, 2.6, 4.5)), ((4.6, 0.8, 1.47), (6.5, 0.4, 4.0)),
     ((10, 3.8, 1.2), (10, 5.5, 5.0)), ((0.15, 3.0, 0.8), (-3.0, 3.5, 3.5)), ((19.85, 3.0, -0.8), (23.0, 3.5, -3.5))]
ims = [R.three_quarter(c, 640, 460, tgt=t, eye=e, fov=40, camlight=0.25) for t, e in V]
sh = Image.new("RGB", (1920, 920), "white")
for i, im in enumerate(ims): sh.paste(im, ((i % 3) * 640, (i // 3) * 460))
sh.save(sys.argv[2])
