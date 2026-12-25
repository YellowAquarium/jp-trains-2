"""Pictures for the E233-5000 set.
usage: python e233_5000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_5000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_textures as T
from e233_textures import S, K
import e233_5000_lowpoly as D
# numbers of set 514 (4gousya.net)
TYPES = "E232-5014 E232-5214 E233-5214 E232-5014 E233-5014 E233-5514 E233-5014 E232-5414 E233-5414 E233-5014".split()
def car(f):
    n = int(f[3:5]); return T.car(f, n, TYPES[n - 1], "514", [("wheelchair", 17.98, 2.68, .12)] if n in (1, len(TYPES)) else ())
SPEC = T.spec({"sgreen": K.GREY1}, {f: car(f) for f, *_ in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
