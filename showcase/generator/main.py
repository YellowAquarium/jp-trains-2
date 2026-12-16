import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import scene as S

cfg = json.loads(sys.argv[1])
ORDER = cfg.get("order", ["n700s", "e259", "jnr-381", "e531", "e233-3000", "e235-1000", "e231-0", "e233-1000", "e235-0", "e231-500", "odakyu-4000"])
stagger = cfg.get("stagger", 4.0)
noseadj = cfg.get("noseadj", {})
parts = []; gauges = []
for k, name in enumerate(ORDER):
    tp, length = S.train(name, cfg.get("ncars"), reverse=name in cfg.get("reverse", []))
    parts += S.move(tp, dx=k * stagger + noseadj.get(name, 0.0), dz=k * S.SPACING)
    gauges.append((S.GAUGE_STD, S.GAUGE_NARROW) if name == "n700s" and cfg.get("dual", False) else S.GAUGE_STD if name == "n700s" else S.GAUGE_NARROW)
parts += S.depot(gauges, cfg.get("portals", [-40, 12, 64, 116, 168, 220, 272, 324, 376, 428]), (cfg.get("numport", 1), 21))
for v in cfg["views"]:
    print(v["out"], flush=True)
    S.render(parts, v["eye"], v["tgt"], v["fov"], v["W"], v["H"], v.get("ss", 3), v["box"], v["out"],
             L=v.get("L", (-0.55, 0.62, -0.5)), exposure=v.get("exp", 1.0), sunS=v.get("sunS", 8192), skyS=v.get("skyS", 3072))
