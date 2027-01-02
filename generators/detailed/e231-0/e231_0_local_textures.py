"""Pictures for the E231-0 sets of the local lines: B26 (Chuo-Sobu Line) and MU10 (Musashino Line).
usage: python e231_0_local_textures.py chuo-sobu|musashino IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e231_0_local_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys
import e231_0_textures as J
from e231_0_textures import T, K, S, INTER
import e231_0_local_lowpoly as D

# numbers of sets B26 and MU10, 4gousya.net
TYPES = {"chuo-sobu": "E231-26 E231-51 E230-51 E231-77 E231-31 E230-31 E231-78 E231-52 E230-52 E230-26".split(),
         "musashino": "E231-32 E231-63 E230-63 E231-95 E231-96 E231-64 E230-64 E230-32".split()}
def slots(c): c.rect(-0.98, 1.066, 0.98, 1.084, (40, 42, 46)); c.rect(-0.09, 0.992, 0.09, 1.012, (40, 42, 46))      # dark slot along the step, small plate over the coupler
def yellow(c, car):                              # the plate in the windscreen and the set number in its lower corner
    slots(c); c.rr(-1.090, 2.815, -0.880, 2.945, 0.006, (252, 208, 16)); c.text(-0.985, 2.880, "26", 0.088, INTER % "Bold", (34, 34, 36), "mm")
    c.text(-1.185, 2.188, car["set"], 0.072, INTER % "Bold", (236, 238, 240), "mm")
def orange(c, car):
    slots(c); c.rr(-1.107, 2.798, -0.887, 2.948, 0.006, (176, 62, 66)); c.text(-1.063, 2.846, "MU", 0.040, INTER % "Bold", (244, 245, 246), "mm"); c.text(-0.950, 2.870, "10", 0.098, INTER % "Medium", (244, 245, 246), "mm")
FACE = {"chuo-sobu": ("B26", yellow), "musashino": ("MU10", orange)}
SILVER = (196, 200, 206)

def spec(line):
    F = [f for f, *_ in D.formation(line)]; s = D.SETS[line]; name, extra = FACE[line]
    def car(i, f):
        cab = i in (0, len(F) - 1)
        return dict(number=str(i + 1), type_no=TYPES[line][i], set=name, type_x=9.95, buttons=0, plates=s.cab_plates if cab else s.mid_plates, ac=dict(mesh_end="rear" if cab else "front"),
                    marks=[("number", 18.42, 2.80, 0.08)], ribs_from=0.62 if cab else 0.25,
                    side_marks={-1: [("hatch", q, 1.255, 0.12) for q in ((4.74, 14.13) if cab else (5.90, 15.96))], 1: [("hatch", q, 1.255, 0.12) for q in (5.90, 15.96)]})
    return K.Spec(livery={"lyellow": K.GREY1, "lorange": K.GREY1, "lwhite": K.GREY2, "lbrown": K.GREY3}, cars={f: car(i, f) for i, f in enumerate(F)}, nose=("shell",), shoulder_from=3.19, base={"shell": SILVER}, fac={"shell": (238, 241, 245)},
                  face=T.face(stripes=(1.435, 1.755), lamps=(0.665, 1.205, 1.147, 1.36, 0.92), band=(1.115, 1.385), extra=extra, set_at=None), face_box=(-1.45, 1.45, 0.90, 3.50), taper=T.taper, bars=J.SPEC.bars)
if __name__ == "__main__": S.run(spec(sys.argv[1]), sys.argv[1:])
