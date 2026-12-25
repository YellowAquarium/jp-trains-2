"""Pictures for the E233-3000 sets.
usage: python e233_3000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_3000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_textures as T
from e233_textures import S, K
import e233_3000_lowpoly as D
# numbers of sets E-03 (cars 1 to 10) and E-53 (cars 11 to 15), from the 4gousya.net list
TYPES = "E232-3003 E232-3403 E233-3003 E232-3003 E233-3003 E232-3803 E233-3403 E232-3003 E233-3203 E233-3003 E232-3503 E232-3603 E233-3603 E233-3003 E233-3503".split()
def car(f):
    n = int(f[3:5]); no = "E-03" if n < 11 else "E-53"
    if n in (4, 5): return dict(number=str(n), type_no=TYPES[n - 1], set=no, plates={-1: (2.99, 16.97), 1: (3.03, 17.01)}, hatches=(2.02, 17.98), ac=dict(mesh=.42, fans=1, mesh_end="outer"), tall=3.525, type_at=(2.98, 1.27), buttons="outer", density=235, edge_strip=False,
                                marks=[q for k in (1, -1) for q in (("number", 10 - k * 5.20, 2.90, .065), ("green_car", 10 - k * 4.94, 2.84, .135), ("panel", 10 - k * 4.94, 1.20, 0))])
    return T.car(f, n, TYPES[n - 1], no, [("wheelchair", 17.98, 2.68, .12)] if n in (1, 10, 11, 15) else ())
SPEC = T.spec({"sgreen": K.GREY1, "orange": K.GREY2}, {f[0]: car(f[0]) for f in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
