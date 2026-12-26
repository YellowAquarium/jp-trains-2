"""Pictures for the E235-1000 sets.
usage: python e235_1000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e235_1000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e235"))
import e235_textures as T
from e235_textures import S, K, E
import e235_1000_lowpoly as D
T.P.lines = (1.862, 3.044)
# numbers of sets F-01 (cars 1 to 11) and J-01 (the 4-car set), from the 4gousya.net list
TYPES = dict(zip([f[0] for f in D.FORMATION], "E234-1001 E234-1301 E235-1301 E234-1001 E235-1001 E234-1201 E235-1201 E235-1001 E234-1001 E235-1001 E235-1001 E234-1101 E234-1101 E235-1101 E235-1101".split()))
def car(f):
    plus = "_p" in f; n = int(f[5]) + 11 if plus else int(f[3:5]); no = "J-01" if plus else "F-01"; num = "増" + f[5] if plus else str(n)
    if n in (4, 5):
            return dict(number=num, type_no=TYPES[f], set=no, plates={-1: (2.99, 16.97), 1: (3.03, 17.01)}, hatches=(2.02, 17.98), ac=dict(mesh=.42, fans=1, mesh_end="outer"), tall=3.525, type_at=(2.98, 1.27), buttons=0, density=235, edge_strip=False,
                    marks=[q for k in (1, -1) for q in (("number", 10 - k * 5.25, 2.90, .065), ("green_car", 10 - k * 4.93, 2.84, .135), ("panel", 10 - k * 4.94, 1.20, 0))],
                    side_marks={k: [(T.button, x, 2.09, 0) for x in ((4.78, 16.38) if k < 0 else (3.62, 15.22))] for k in (-1, 1)})
    cab = "kuha" in f; doors = E.CAB_DOORS if cab else E.DOORS; d = T.car(f, num, TYPES[f], no)
    d["marks"] = [(T.plate_on, m[1], 3.1565, 0) if m[0] is T.plate else m for m in d["marks"] if m[0] is not T.lamp]
    for k in (-1, 1): d["side_marks"][k] = d["side_marks"][k] + [(T.button, x - k * .80, 2.075, 0) for x in doors]      # to the right of each door
    if plus: d["marks"] = [(T.number_plus, m[1] + (.045 if m[1] > 10 else -.045), *m[2:]) if m[0] == "number" else m for m in d["marks"]]
    if n == 6: d["marks"] = [m for m in d["marks"] if m[0] not in ("pushchair", "wheelchair")] + [("pushchair", 1.552, 2.654, T.SIGN), ("wheelchair", 1.73, 2.654, T.SIGN)]
    return d
SPEC = T.spec({"frame": K.GREY1, "blue": K.GREY1, "cream": K.GREY2}, {f[0]: car(f[0]) for f in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
