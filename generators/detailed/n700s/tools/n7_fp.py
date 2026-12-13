"""Outline overlay on the FlatPyramid N700 preview render (front, low; mirrored so the nose is on the left, like the N700S CG).
The preview is an N700 model, not the N700S, and its camera is unknown, so the camera is fitted to the outline."""
import sys; sys.path.insert(0, 'tools')
import numpy as np, json
from n7_silfit import *
glb = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'after'
refit = len(sys.argv) <= 3
top = [(120,137),(200,138),(250,141),(300,143),(330,148),(360,160),(390,180),(410,200),(430,218),(450,232),(470,245),(487,262)]
bot = [(487,318),(460,322),(420,318),(380,305),(340,292),(300,278),(250,262),(200,247),(150,232),(120,224)]
poly = [(487 - x, y) for x, y in top + bot]
cam = '/home/user/w/out/cam_fp.json'
fx = None if refit else json.load(open(cam))['q']
if refit:
    q0 = np.array(json.load(open('/home/user/w/out/cam_cg.json'))['q']); q0[5] = 0.0
    v, q = run('/home/user/w/refs3/fp_front_low_mirror.png', poly, (0, 367), glb, q0, f'/tmp/ov_fp_{tag}.png', [1.0, 0.8, 1.0, 4, 3, 2, 120],
               scale=1.0, label=f'FlatPyramid N700 preview ({tag})', iters=450, cam_out=cam, lock=[5])
    fx = list(q)
v, q = run('/home/user/w/refs3/fp_front_low_mirror.png', poly, (0, 367), glb, None, f'/tmp/ov_fp_{tag}.png', None,
           scale=1.0, label=f'FlatPyramid N700 preview, mirrored ({tag})', fixed=fx)
print(round(v * 100, 1), np.round(q, 2))
