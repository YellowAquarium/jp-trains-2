"""Pictures for the 209-2100 set.
usage: python e209_2100_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e209_2100_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "209-narrow"))
import e209_2100_lowpoly as D
import e209_narrow_textures as E
from e209_narrow_textures import S, K

# numbers of one real set, C602 (4gousya.net)
TYPES = "208-2102 208-2104 209-2104 208-2103 209-2103 209-2102".split()
NAMES = [f"car{i:02d}_{t}" for i, t in enumerate(D.FORMATION, 1)]
def wc(c, x, z, k, car):
    """The toilet sign: two figures."""
    p = lambda a, b: (x + a * k, z + b * k); w = K.WHITE; c.rr(x - k, z - k, x + k, z + k, 0.012, K.BLUE); c.line(*p(0, -0.72), *p(0, 0.72), w, 0.08 * k)
    for s, L in ((-1, [(-0.70, 0.36), (-0.22, 0.36), (-0.26, -0.10), (-0.34, -0.70), (-0.58, -0.70), (-0.66, -0.10)]), (1, [(0.36, 0.36), (0.56, 0.36), (0.76, -0.28), (0.60, -0.28), (0.60, -0.70), (0.32, -0.70), (0.32, -0.28), (0.16, -0.28)])):
        c.disc(*p(0.46 * s, 0.56), 0.15 * k, w); c.poly([p(a, b) for a, b in L], w)
def blank(c, x, z, k, car):
    """The plate where the window was."""
    c.rr(0.46, 1.96, 1.26, 2.83, 0.10, None, line=(158, 163, 170), lw=0.010)
def car(n):
    cab = n in (1, 6); x, z = (18.17, 2.92) if cab else (1.78, 2.82)
    d = dict(number=str(n), type_no=TYPES[n - 1], set="C602", type_x=10.0, buttons=0, ac=dict(mesh_end="rear"), marks=[("number", x, z, 0.065)], ribs_from=0.55 if cab else 0.25,
             side_marks={-1: [("hatch", q, 1.255, 0.10) for q in (5.05, 14.95)], 1: [("hatch", q, 1.255, 0.10) for q in (5.05, 14.95)]})
    if n == 2: d["marks"] += [("wheelchair", x, 2.66, 0.070), (wc, x - 0.16, 2.66, 0.070)]; d["side_marks"][1] += [(blank, 0.86, 2.40, 0.1)]
    if cab: d["marks"] += [("wheelchair", x, 2.76, 0.070), ("pushchair", x + 0.16, 2.76, 0.070)]
    return d
SPEC = E.spec(NAMES, car, {"byellow": K.GREY1, "bblue": K.GREY2})
if __name__ == "__main__": S.run(SPEC, sys.argv)
