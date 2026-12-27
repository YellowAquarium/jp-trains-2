"""Pictures for the E233-5000 train made of a 6-car and a 4-car set.
usage: python e233_5000_split_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_5000_split_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_textures as T
from e233_textures import S, K
import e233_5000_split_lowpoly as D
# numbers of sets 552 (cars 1 to 6) and F52 (cars 7 to 10)
TYPES = "E232-5022 E232-5222 E233-5222 E232-5022 E233-5022 E233-5502 E232-5502 E232-5602 E233-5602 E233-5022".split()
def car(f):
    n = int(f[3:5]); return T.car(f, n, TYPES[n - 1], "552" if n < 7 else "F52", T.signs(18.02) if n in (1, len(TYPES)) else ())
SPEC = T.spec({"sgreen": K.GREY1}, {f: car(f) for f, *_ in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
