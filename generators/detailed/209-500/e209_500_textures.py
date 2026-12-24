"""Pictures for the 209-500 set (Keiyo Line set 34).
usage: python e209_500_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e209_500_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", d) for d in ("texkit", "e231-commuter")]
import commuter_textures as T
from commuter_textures import K, S
import e209_500_lowpoly as D

# numbers of set 34, 4gousya.net
TYPES = "209-517 209-568 209-534 208-534 209-567 209-566 209-565 209-533 208-533 208-517".split()
NAMES = [f[0] for f in D.FORMATION]
def car(n):
    cab = n in (1, 10); x = 18.40
    return dict(number=str(n), type_no=TYPES[n - 1], set="34", type_x=9.95, buttons=0, ac=dict(mesh_end="rear" if cab else "front"),
                marks=[("number", x, 2.78, 0.08)], ribs_from=0.62 if cab else 0.25,
                side_marks={-1: [("hatch", q, 1.255, 0.12) for q in ((5.70, 13.90) if cab else (5.60, 14.10))], 1: [("hatch", q, 1.255, 0.12) for q in (5.98, 15.86)]})
WHITE = (236, 238, 240)
SPEC = K.Spec(livery={"red": K.GREY1}, cars={f: car(i + 1) for i, f in enumerate(NAMES)}, nose=("shell",), shoulder_from=3.19, base={"shell": WHITE}, fac={"shell": (250, 251, 252)},
              face=T.face(stripes=(1.42, 1.765), lamps=(0.59, 1.23, 1.155, 1.375, 0.90), band=(1.125, 1.402), set_at=(0.95, 2.95)), face_box=(-1.45, 1.45, 0.90, 3.50), taper=T.taper, bars=lambda w, h: (0.18, 0.82) if w > 1.9 else ())
if __name__ == "__main__": S.run(SPEC, sys.argv)
