"""Pictures for the E235-0 set.
usage: python e235_0_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e235_0_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e235"))
import e235_textures as T
from e235_textures import S, K
import e235_0_lowpoly as D
# numbers of set 31, as it ran on the Yamanote Line with 11 cars
TYPES = "E234-31 E234-93 E235-93 E235-31 E234-92 E235-92 E234-31 E234-91 E235-91 E235-4634 E235-31".split()
def car(f):
    n = int(f[3:5]); k = {}
    if n == 10: k = dict(marks=[(T.plate, 5.08, 3.190, 0), (T.plate, 14.60, 3.190, 0), (T.lamp, 9.28, 3.150, 0), (T.lamp, 10.72, 3.150, 0), ("number", 1.73, 2.832, T.SIGN), ("wheelchair", 17.535, 2.832, T.SIGN), ("pushchair", 17.713, 2.832, T.SIGN)])
    return T.car(f, n, TYPES[n - 1], "31", **k)
SPEC = T.spec({"frame": K.GREY1}, {f[0]: car(f[0]) for f in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
