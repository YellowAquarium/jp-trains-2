"""Front overlay on the N700 (Z19) photo the user supplied. The camera is fitted to the outline, as for the J1 photo.
This is an N700 front, so the lamps and nose edges differ from the N700S on purpose."""
import sys; sys.path.insert(0, 'tools')
import numpy as np, json
from n7_silfit import *
glb = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'after'
refit = len(sys.argv) <= 3
C = [(60,18),(200,16),(420,22),(440,45),(450,90),(455,140),(458,190),(466,225),(485,245),(503,275),(514,305),(522,335),
     (529,365),(529,388),(520,410),(512,435),(500,458),(470,474),(400,484),(300,489),(200,488),(120,482),(70,470),(45,440),
     (30,400),(22,350),(20,300),(24,255),(33,215),(40,175),(38,120),(33,70),(42,35)]
poly = [(100 + x, 360 + y) for x, y in C]
cam = '/home/user/w/out/cam_z19.json'
q0 = initial(np.array([-40.0, 4.5, -0.3]), (0.0, 1.8, 0.0), 5920)
fx = None if refit else json.load(open(cam))['q']
v, q = run('/home/user/w/refs2/n700_front_z19.png', poly, (150, 640), glb, q0, f'/tmp/ov_z19_{tag}.png', [6, 0.5, 1.0, 0.3, 0.3, 0.5, 500],
           label=f'N700 Z19 front ({tag})', iters=350, cam_out=cam if refit else None, fixed=fx)
print(round(v * 100, 1), np.round(q, 2))
