import sys; sys.path.insert(0,'/home/user/w/kit/tools'); sys.path.insert(0,'/home/user/w/kit')
import numpy as np, render as R
from camfit import initial, shaded
from PIL import Image
glb, out = sys.argv[1:3]
eye = np.array([float(v) for v in sys.argv[3].split(',')]); tgt = [float(v) for v in sys.argv[4].split(',')]; f = float(sys.argv[5])
parts = R.load_glb(glb)[0]
q = initial(eye, tgt, f)
im = shaded(parts, q, 488, 366, 244, 183)
ph = Image.open('/home/user/w/refs4/wire_top.png').convert('RGB')
o = Image.new('RGB', (488*2+8, 366), (255,255,255)); o.paste(ph, (0,0)); o.paste(im.convert('RGB'), (496,0)); o.save(out)
