"""Pictures for the 209-3000 set.
usage: python e209_3000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e209_3000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "209-narrow"))
import e209_3000_lowpoly as D
import e209_narrow_textures as E
from e209_narrow_textures import S, K, INTER

def set_number(c, car):                          # blue card in the windscreen
    c.rr(-0.98, 2.88, -0.77, 3.03, 0.008, (120, 172, 226)); c.text(-0.875, 2.957, car["set"], 0.085, INTER % "Medium", (24, 40, 84), "mm")
E.set_number = set_number
# numbers of set 63, 4gousya.net
TYPES = "208-3003 208-3003 209-3003 209-3003".split()
NAMES = [f"car{i:02d}_{t}" for i, t in enumerate(D.FORMATION, 1)]
def car(n):
    cab = n in (1, 4); x, z = (18.10, 2.92) if cab else (1.85, 2.92)
    d = dict(number=str(n), type_no=TYPES[n - 1], set="63", type_x=10.0, buttons=-1, ac=dict(mesh_end="rear"), marks=[("number", x, z, 0.065)], ribs_from=0.55 if cab else 0.25,
             side_marks={sd: [("hatch", q, 1.255, 0.10) for q in (5.05, 14.95)] for sd in (-1, 1)})
    if cab: d["marks"] += [("wheelchair", x, 2.76, 0.070), ("pushchair", x + 0.16, 2.76, 0.070)]
    return d
SPEC = E.spec(NAMES, car, {"hgreen": K.GREY1, "horange": K.GREY2})
if __name__ == "__main__": S.run(SPEC, sys.argv)
