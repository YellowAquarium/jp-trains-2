"""Side overlay on the JR Central N700A press photo (nose on the right, square on).
The photo's horizontal and vertical scales disagree by a few per cent (a panned press shot), so the
overlay fits a scale for each axis and reports both; the model itself is not stretched."""
import sys; sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.optimize import minimize
from render import load_glb, ortho_view
PHOTO = '/home/user/w/refs2/n700a_side_nose.png'
TOP = [(250,178),(300,180),(350,184),(400,187),(450,191),(500,194),(550,196),(650,205),(750,240),(790,253),(850,270),(910,285),
       (950,292),(1000,300),(1050,312),(1090,322),(1120,330),(1150,346),(1170,365),(1180,390)]
BOT = [(1180,400),(1170,415),(1150,428),(1110,440),(1030,452),(950,456),(850,456),(700,455),(550,455),(250,455)]
W, H = 1200, 628; XL = 250
def _f(c): return [(x + 500, y + 40) for x, y in c]
FULL = dict(photo='/tmp/af_m.png', W=960, H=228, XL=520, q0=(32.0, 890.0, 170.0),
    top=_f([(0,24),(100,27),(150,30),(200,38),(250,52),(300,60),(350,74),(370,80),(385,90),(390,100)]),
    bot=_f([(388,108),(375,115),(350,120),(300,124),(200,126),(0,126)]))
def use(cfg):
    global PHOTO, TOP, BOT, W, H, XL
    PHOTO, TOP, BOT, W, H, XL = cfg['photo'], cfg['top'], cfg['bot'], cfg['W'], cfg['H'], cfg['XL']
def sil_for(parts, q):
    if len(q) == 3: q = (q[0], q[0], q[1], q[2])   # one scale for both axes (true scale)
    sx, sz, tip, rail = q                  # px per m across, px per m up, tip column, rail row
    x0, x1 = (tip - W) / sx, tip / sx
    z1 = rail / sz; z0 = (rail - H) / sz
    s = ortho_view(parts, 'side', W, H, x0, x1, z0, z1, flat=(1, 1, 1), bg=(0, 0, 0))
    return np.asarray(s.convert('L'))[:, ::-1] > 127
def run(glb, out, label='after', q0=(83.0, 1183.0, 470.0), fit=True):
    pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(TOP + BOT, fill=255); pm = np.asarray(pm) > 0
    parts, _ = load_glb(glb)
    parts = [p for p in parts if p['name'] not in ('wheel', 'bogie', 'rubber')]
    R = np.zeros_like(pm); R[:, XL:] = True
    def iou(q):
        s = sil_for(parts, q); a, b = s & R, pm & R
        return (a & b).sum() / max((a | b).sum(), 1)
    q = np.array(q0, float)
    if fit:
        q = minimize(lambda v: -iou(v), q, method='Nelder-Mead',
                     options=dict(initial_simplex=[q] + [q + d for d in np.diag([3, 6, 6][:len(q0)] if len(q0) == 3 else [3, 3, 6, 6])], maxfev=160, xatol=0.2, fatol=1e-4)).x
    sil = sil_for(parts, q); v = iou(q)
    if len(q) == 3: q = np.array([q[0], q[0], q[1], q[2]])
    photo = Image.open(PHOTO).convert('RGB')
    a = (np.asarray(photo) * 0.7).astype(np.uint8)
    def edge(m): return m & ~(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0)
    g = np.asarray(Image.fromarray((edge(pm) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    r = np.asarray(Image.fromarray((edge(sil) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    a[g] = (40, 230, 60); a[r] = (255, 40, 40); a[:, XL - 1:XL + 2] = (255, 255, 0)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.text((10, H - 20), f'N700A press photo, {label}: red = model, green = photo outline, {v*100:.1f}% in common right of the yellow line; '
                      f'fitted {q[0]:.1f} px/m across, {q[1]:.1f} px/m up', fill=(255, 255, 255))
    im.save(out)
    return v, q
if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[3] == 'full':
        use(FULL); v, q = run(sys.argv[1], sys.argv[2], q0=FULL['q0'])
    else: v, q = run(sys.argv[1], sys.argv[2])
    print(round(v * 100, 1), np.round(q, 2))
