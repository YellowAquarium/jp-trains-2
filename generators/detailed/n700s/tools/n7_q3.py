import sys; sys.path.insert(0, 'tools')
import numpy as np, json
from n7_silfit import *
glb = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'after'
refit = len(sys.argv) <= 3
C = [(300,18),(335,35),(360,80),(420,120),(500,175),(570,220),(630,255),(680,280),(715,310),(735,345),(748,390),(750,420),(745,450),(730,475),(700,495),(650,515),(600,527),(520,528),(440,515),(380,495),(330,470),(300,450)]
poly = [(440 + x, 100 + y) for x, y in C]
cam = '/home/user/w/out/cam_q3.json'
q0 = initial(np.array([-6.0, 2.7, -4.5]), (4.0, 1.5, 0.0), 870)
fx = None if refit else json.load(open(cam))['q']
v, q = run('/home/user/w/refs/q3_kyoto.jpg', poly, (740, 1240), glb, q0, f'/tmp/ov_q3_{tag}.png', [1.0, 0.4, 1.0, 4, 3, 2, 120],
           label=f'three-quarter ({tag})', iters=400, cam_out=cam if refit else None, fixed=fx)
print(round(v * 100, 1), np.round(q, 2))
