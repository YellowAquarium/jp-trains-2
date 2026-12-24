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
def car(n):
    cab = n in (1, 6); x, z = (18.17, 2.92) if cab else (1.78, 2.82)
    d = dict(number=str(n), type_no=TYPES[n - 1], set="C602", type_x=10.0, buttons=0, ac=dict(mesh_end="rear"), marks=[("number", x, z, 0.065)], ribs_from=0.55 if cab else 0.25,
             side_marks={-1: [("hatch", q, 1.255, 0.10) for q in (5.05, 14.95)], 1: [("hatch", q, 1.255, 0.10) for q in (5.05, 14.95)]})
    if cab: d["marks"] += [("wheelchair", x, 2.76, 0.070), ("pushchair", x + 0.16, 2.76, 0.070)]
    return d
SPEC = E.spec(NAMES, car, {"byellow": K.GREY1, "bblue": K.GREY2})
if __name__ == "__main__": S.run(SPEC, sys.argv)
