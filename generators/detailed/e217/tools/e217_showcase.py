"""E217 on its own in the showcase depot scene.  usage: python3 e217_showcase.py SHOWCASE_DIR MODELS_DIR OUTDIR"""
import sys, os
sys.path.insert(0, sys.argv[1])
import scene as S
S.MODELS = sys.argv[2]; OUT = sys.argv[3]; os.makedirs(OUT, exist_ok=True)
tp, length = S.train("e217")
parts = list(tp)
parts += S.depot([S.GAUGE_NARROW, S.GAUGE_NARROW], [-40, 12, 64, 116, 168, 220, 272, 324], (1, 21))
box = [[-40, -1, -15], [340, 10, 25]]
views = [("e217_showcase_main.png", (-24.0, 2.3, 7.5), (10.0, 1.8, -0.5), 34),
         ("e217_showcase_head_on.png", (-34.0, 2.0, 1.2), (0.0, 1.9, 0.0), 16)]
for out, eye, tgt, fov in views:
    print(out, flush=True)
    S.render(parts, eye, tgt, fov, 1920, 1080, 2, box, f"{OUT}/{out}")
