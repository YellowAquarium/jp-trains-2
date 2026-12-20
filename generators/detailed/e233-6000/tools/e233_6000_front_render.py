"""Head-on render of a cab car at 200 px per metre, for the front photo overlay.
usage: xvfb-run -a python3 e233_6000_front_render.py CAR.glb OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image
glb, out = sys.argv[1:3]
cab = R.load_glb(glb)[0]
k = 200; fx0, fx1, fz0, fz1 = -1.65, 1.65, 0.0, 3.85
fr = R.ortho_view(cab, "front", int((fx1 - fx0) * k), int((fz1 - fz0) * k), fx0, fx1, fz0, fz1, camlight=0.4)
fr.save(out)
