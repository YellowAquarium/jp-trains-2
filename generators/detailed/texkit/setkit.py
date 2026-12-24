"""Shared start for the sets' picture scripts: loads the texture kit, adds signs that sit on one side of the car only, and runs a whole set.
Per car, `side_marks` = {-1: [(kind, x, z, size), ...], 1: [...]}: as `marks`, but for the left (1: y > 0) or right (-1) side alone."""
import sys, os, shutil; os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import texkit as K
from texkit import SS, INTER
_strips = K.Painter.strips
def strips(s):
    _strips(s)
    for sd, L in s.info.get("side_marks", {}).items(): s.loose[sd] = list(s.loose.get(sd, [])) + list(L)
    for sd in (-1, 1): s.loose[sd] = list(s.loose.get(sd, [])) + [("side", (a + b) / 2, 2.0, 0) for a, b in s.lay.panels[sd] if b - a > 1.2]     # window bars and lettering seen the right way round on both sides
K.Painter.strips = strips
_mark = K.mark
K.mark = lambda c, kind, *a: None if kind == "side" else _mark(c, kind, *a)
_job = {}
def one(f):
    L = []; K.build(f"{_job['src']}/{f}.glb", {m: f"{_job['out']}/{m}/{f}.glb" for m in ("full", "base", "flat")}, _job["spec"], L.append); return "\n".join(L)
def run(spec, argv):
    src, out, only = argv[1], argv[2], argv[3:]; _job.update(src=src, out=out, spec=spec)
    for m in ("full", "base", "flat"): os.makedirs(f"{out}/{m}", exist_ok=True); shutil.copy(f"{src}/formation.json", f"{out}/{m}/")
    import multiprocessing as mp
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex:
        L = [f for f in sorted(spec.cars) if not only or f in only]
        for t in ex.map(one, L): print(t, flush=True)
        from flush import flush                          # stripes, displays and rubbers set level with the panel behind them
        for t in ex.map(flush, [f"{out}/{m}/{f}.glb" for m in ("full", "base", "flat") for f in L]): pass
