"""The limited express sets side by side in the depot scene, nearest set first.
usage: python3 showcase/generator/limited_expresses.py OUTDIR SET [SET ...]
The sets are read from models/detailed/, or from the folder in JPT_MODELS (see scene.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S
OUT = sys.argv[1]; sets = sys.argv[2:]; os.makedirs(OUT, exist_ok=True)
parts = []
for k, name in enumerate(sets):
    tp, length = S.train(name)
    parts += S.move(tp, dx=0.0, dz=k * S.SPACING)
parts += S.depot([S.GAUGE_NARROW] * len(sets), [-40, 12, 64, 116, 168, 220, 272, 324], (1, 21))
zc = (len(sets) - 1) * S.SPACING / 2
box = [[-40, -1, -15], [340, 10, 2 * zc + 25]]
views = [("limited_expresses_main.png", (-24.0, 1.5, -6.0), (10.0, 2.0, zc + 1.5), 32, 1920, 1080),
         ("limited_expresses_head_on.png", (-60.0, 2.4, zc), (0.0, 2.1, zc), 14, 1600, 900)]
for out, eye, tgt, fov, W, H in views:
    print(out, flush=True)
    S.render(parts, eye, tgt, fov, W, H, 4, box, os.path.join(OUT, out))
