import sys; sys.path.insert(0, 'tools')
from render import *
parts, n = load_glb(sys.argv[1])
out = sys.argv[2]
a = three_quarter(parts, 1400, 700, tgt=(6.0, 1.8, 0.0), eye=(-7.0, 3.6, 8.5), fov=40)
b = ortho_view(parts, 'side', 1400, 300, -0.5, 27.5, -0.2, 5.68)
c = three_quarter(parts, 1400, 700, tgt=(3.0, 1.6, 0.0), eye=(-9.0, 2.2, -3.2), fov=36)
im = Image.new('RGB', (1400, 1700), 'white'); im.paste(a, (0, 0)); im.paste(b, (0, 700)); im.paste(c, (0, 1000)); im.save(out)
