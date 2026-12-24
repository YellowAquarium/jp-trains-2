"""Pictures for the 209-1000 set, drawn with the E231-800's front.
usage: python jre209_1000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from jre209_1000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", d) for d in ("texkit", "e231-800")]
import setkit as S
from setkit import K, INTER
import jre209_1000_lowpoly as D
import e231_800_textures as E

E.EDGES = ((1.225, 214), (1.565, 232))
def set_number(c, car):                          # blue plate in the corner of the windscreen
    c.rr(-0.435, 2.885, -0.235, 3.005, 0.01, (40, 128, 196)); c.text(-0.335, 2.945, car["set"], 0.085, INTER % "Bold", (236, 240, 244), "mm")
E.set_number = set_number

# numbers of set 81, 4gousya.net
TYPES = "209-1001 209-1001 208-1001 209-1001 209-1002 208-1002 209-1002 209-1003 208-1003 208-1001".split()
NAMES = [f"car{i:02d}_{t}" for i, t in enumerate(D.FORMATION, 1)]
def car(n):
    cab = n in (1, 10); x = 18.33 if cab else 18.39; h = (4.40, 13.97) if cab else (4.15, 14.10)
    return dict(number=str(n), type_no=TYPES[n - 1], set="81", type_x=9.85 if cab else 9.95, buttons=0, ac=dict(mesh_end="rear" if cab else "front"),
                marks=[("number", x, 2.78, 0.075)], ribs_from=0.55 if cab else 0.25,
                side_marks={-1: [("hatch", q, 1.255, 0.12) for q in h], 1: [("hatch", q, 1.255, 0.12) for q in ((5.98, 15.86) if cab else (5.90, 15.85))]})
SPEC = K.Spec(livery={"chuo": K.GREY1}, cars={f: car(i + 1) for i, f in enumerate(NAMES)}, nose=("shell",), base={"shell": K.BASE["stain"]}, fac={"shell": K.FAC["stain"]},
              face=E.face, face_box=(-1.42, 1.42, 0.86, 3.66), face_depth=0.30, bars=lambda w, h: ())
if __name__ == "__main__": S.run(SPEC, sys.argv)
