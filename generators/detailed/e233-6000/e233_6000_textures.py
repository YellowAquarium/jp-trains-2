"""Pictures for the E233-6000 set.
usage: python e233_6000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_6000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_textures as T
from e233_textures import S, K
import e233_6000_lowpoly as D
# numbers of set H001 (4gousya.net)
TYPES = "E232-6001 E233-6201 E232-6001 E233-6001 E233-6001 E232-6401 E233-6401 E233-6001".split()
def car(f):
    n = int(f[3:5]); return T.car(f, n, TYPES[n - 1], "H001", [("wheelchair", 17.98, 2.68, .12)] if n in (1, len(TYPES)) else ())
SPEC = T.spec({"sgreen": K.GREY1, "ygreen": K.GREY2}, {f: car(f) for f, *_ in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
