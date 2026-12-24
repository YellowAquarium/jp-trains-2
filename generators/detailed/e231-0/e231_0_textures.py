"""Pictures for the E231-0 set (Joban Line sets 101 and 121).
usage: python e231_0_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e231_0_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", d) for d in ("texkit", "e231-commuter")]
import e231_0_lowpoly as D
import commuter_textures as T
from commuter_textures import K, S, INTER

# numbers of sets 101 (cars 1 to 10) and 121 (cars 11 to 15), 4gousya.net
TYPES = ("E231-43 E231-130 E231-86 E230-86 E231-129 E231-128 E231-85 E230-85 E231-127 E230-43 E231-44 E231-87 E230-87 E231-131 E230-44").split()
NAMES = [f[0] for f in D.FORMATION]
def plate(c, car):                               # white sticker with the set number, inside the windscreen
    c.rect(-0.98, 1.066, 0.98, 1.084, (40, 42, 46)); c.rect(-0.09, 0.992, 0.09, 1.012, (40, 42, 46))      # dark slot along the step, small plate over the coupler
    c.rr(-1.010, 2.79, -0.820, 2.94, 0.004, (206, 220, 236)); c.text(-0.915, 2.865, car["set"], 0.088, INTER % "Bold", (40, 74, 128), "mm")
def car(n):
    cab = n in (1, 10, 11, 15); m = n if n <= 10 else n - 10; x = 18.40
    return dict(number=str(n), type_no=TYPES[n - 1], set="101" if n <= 10 else "121", type_x=9.95, buttons=0, plates=D.SET.cab_plates if cab else D.SET.mid_plates, ac=dict(mesh_end="rear" if cab else "front"),
                marks=[("number", x + 0.02, 2.80, 0.08)], ribs_from=0.62 if cab else 0.25,
                side_marks={-1: [("hatch", q, 1.255, 0.12) for q in ((4.74, 14.13) if cab else (5.90, 15.96))], 1: [("hatch", q, 1.255, 0.12) for q in (5.90, 15.96)]})
WHITE = (236, 238, 240)
SPEC = K.Spec(livery={"green": K.GREY1, "ygreen": K.GREY2}, cars={f: car(i + 1) for i, f in enumerate(NAMES)}, nose=("shell",), shoulder_from=3.19, base={"shell": WHITE}, fac={"shell": (250, 251, 252)},
              face=T.face(stripes=(1.435, 1.51, 1.755), lamps=(0.59, 1.23, 1.145, 1.36, 0.90), band=(1.115, 1.385), extra=plate, set_at=None), face_box=(-1.45, 1.45, 0.90, 3.50), taper=T.taper, bars=lambda w, h: (0.36,) if w > 1.7 else ())
if __name__ == "__main__": S.run(SPEC, sys.argv)
