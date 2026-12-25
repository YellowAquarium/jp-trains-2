"""Pictures for the E233-0 set.
usage: python e233_0_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_0_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_textures as T
from e233_textures import S, K
import e233_0_lowpoly as D
# numbers of set T23
TYPES = "E233-23 E233-23 E232-23 E233-3 E232-3 E233-523 E233-223 E232-223 E233-23 E233-423 E232-423 E232-23".split(); C = D.GR.LEN / 2
def car(f):
    n = int(f[3:5])
    if n in (4, 5): return dict(number=str(n), type_no=TYPES[n - 1], set="T23", plates=(2.00, 2 * C - 2.00), hatches=(1.50, 2 * C - 1.50), ac=dict(mesh=.42, fans=1, mesh_end="outer"), tall=3.63, type_at=(2.10, 1.24), buttons="outer", density=235, edge_strip=False,
                                marks=[q for k in (1, -1) for q in (("number", C - k * 5.66, 2.95, .065), ("green_car", C - k * 5.42, 2.90, .135))])
    return T.car(f, n, TYPES[n - 1], "T23", [("wheelchair", 17.98 if n != 6 else 18.27, 2.68, .12)] if n in (1, 6, 12) else ())
SPEC = T.spec({"orange": K.GREY1}, {f[0]: car(f[0]) for f in D.FORMATION}, displays=D.T.displays, panel=.777, set_at=(-1.14, 2.405))
if __name__ == "__main__": S.run(SPEC, sys.argv)
