"""Pictures for the E233-0 that parts into 8 and 4 cars.
usage: python e233_0_split_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_0_split_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e233_0_textures as Z
from e233_0_textures import S, K, T
import e233_0_split_lowpoly as D
# numbers of set H57
TYPES = "E233-57 E233-57 E232-57 E233-1 E232-1 E233-857 E232-257 E232-515 E233-515 E233-615 E232-615 E232-57".split()
def car(f):
    n = int(f[3:5])
    if n in (4, 5): return dict(Z.car(f), type_no=TYPES[n - 1], set="H57")
    return T.car(f, n, TYPES[n - 1], "H57", T.signs(18.02 if n != 6 else 18.27, True) if n in (1, 6, 12) else ())
SPEC = T.spec({"orange": K.GREY1}, {f[0]: car(f[0]) for f in D.FORMATION}, displays=D.T.displays, panel=.777, set_at=(-1.14, 2.405))
if __name__ == "__main__": S.run(SPEC, sys.argv)
