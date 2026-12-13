import sys; sys.path.insert(0, 'tools')
import numpy as np, json
from n7_silfit import *
glb = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'after'
refit = len(sys.argv) <= 3
top = [(430,40),(410,45),(390,49),(370,54),(350,59),(330,66),(310,71),(290,97),(270,112),(250,138),(230,150),(210,166),(190,182),(170,192),(150,201),(130,211),(110,221),(90,233),(70,251),(62,260),(56,270),(52,280),(50,290)]
bot = [(49,300),(52,312),(60,322),(75,331),(110,340),(150,350),(200,350),(250,338),(300,318),(350,295),(400,272),(430,258)]
poly = top + bot
cam = '/home/user/w/out/cam_cg.json'
fx = None if refit else json.load(open(cam))['q']
best = None
if refit:
    for zs in (-1,):
        q0 = np.array(json.load(open('/home/user/w/out/cam_cg_pnp.json'))['q'])
        v, q = run('/home/user/w/refs2/n700s_cg.png', poly, (40, 430), glb, q0, f'/tmp/ov_cg_{tag}.png', [0.3, 0.3, 0.3, 1.5, 1.5, 1.0, 40],
                   scale=0.6, label=f'N700S CG ({tag})', iters=400, cam_out=None, lock=None)
        print(zs, round(v * 100, 1)); 
        if best is None or v > best[0]: best = (v, q)
    fx = list(best[1])
v, q = run('/home/user/w/refs2/n700s_cg.png', poly, (40, 430), glb, None, f'/tmp/ov_cg_{tag}.png', None,
           scale=1.0, label=f'N700S CG three-quarter ({tag})', cam_out=cam if refit else None, fixed=fx)
print(round(v * 100, 1), np.round(q, 2))
