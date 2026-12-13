import sys; sys.path.insert(0, 'tools')
import numpy as np, json
from n7_silfit import *
glb = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'after'
refit = len(sys.argv) <= 3
Z = [(300,44),(400,42),(600,48),(760,70),(830,100),(870,140),(885,200),(887,300),(888,400),(895,480),(915,540),(940,580),(955,620),(955,700),(945,770),(930,820),(905,870),(870,905),(800,935),(600,945),(400,940),(300,935)]
poly = [(780 + x / 2, 220 + y / 2) for x, y in Z]
cam = '/home/user/w/out/cam_front.json'
q0 = initial(np.array([-150.0, 5.0, -9.0]), (0.0, 2.0, 0.0), 19000)
fx = None if refit else json.load(open(cam))['q']
v, q = run('/home/user/w/refs/front_j1.jpg', poly, (930, 1300), glb, q0, f'/tmp/ov_front_{tag}.png', [10, 0.5, 1.5, 0.3, 0.3, 0.5, 800],
           label=f'front ({tag})', iters=350, cam_out=cam if refit else None, fixed=fx)
print(round(v * 100, 1), np.round(q, 2))
