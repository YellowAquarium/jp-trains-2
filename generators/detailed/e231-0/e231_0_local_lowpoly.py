"""JR East E231-0 of the local lines, on the same cars as the Joban set (e231_0_lowpoly.py): the 10-car set of the Chuo-Sobu Line
in yellow and the 8-car set of the Musashino Line in orange, white and brown. Their front is painted silver, both ends have the
skirt with the shallow dip and no electric coupler, and the train runs the other way round: the KuHa E231 is car 1.
usage: python e231_0_local_lowpoly.py chuo-sobu|musashino OUTDIR"""
import sys
import e231_0_lowpoly as J
from e231_0_lowpoly import C, MAT, S

MAT["shell"] = dict(c=(196, 200, 206), metal=0.0, rough=0.42)      # painted silver
MAT["lyellow"] = dict(c=(252, 204, 0), metal=0.0, rough=0.5)       # Chuo-Sobu yellow
MAT["lorange"] = dict(c=(242, 92, 30), metal=0.0, rough=0.5)       # Musashino orange
MAT["lwhite"] = dict(c=(238, 238, 234), metal=0.0, rough=0.5)      # the line under it
MAT["lbrown"] = dict(c=(74, 42, 44), metal=0.0, rough=0.5)         # and the brown band under that

def livery(front, stripes, top, **more):
    """front, stripes: on the cab front and on the sides, below the windows; top: the band above them"""
    return C.Set(stripes=stripes, top=[(2.99, 3.18, top)], front=front, cab=lambda M, lights: J.cab(M, lights, front, joined=False), level=J.SET.level,
                 cab_plates=J.SET.cab_plates, mid_plates=J.SET.mid_plates, cab_vents=J.SET.cab_vents, mid_vents=J.SET.mid_vents, **more)
SIDE = [(1.375, 1.47, "lbrown"), (1.47, 1.51, "lwhite"), (1.51, 1.755, "lorange")]
SETS = {"chuo-sobu": livery([(1.435, 1.755, "lyellow")], [(1.378, 1.755, "lyellow")], "lyellow", crew=(1.378, "lyellow")),      # the band is taller on the sides than on the front; the crew door is yellow from its lower edge up
        "musashino": livery([(1.435, 1.755, "lorange")], SIDE, "lorange", front_side=SIDE)}      # one band on the front, three on the sides; the crew door is bare

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_e231_0": ("cab", "Tc", False, "head"), "kuha_e230_0": ("cab", "Tc", False, "tail"),
    "moha_e231_0": ("mid", "M", True, None), "moha_e230_0": ("mid", "Mp", False, None), "saha_e231_0": ("mid", "T", False, None)}
T1, T2, M1, M2, T = "kuha_e231_0", "kuha_e230_0", "moha_e231_0", "moha_e230_0", "saha_e231_0"
ORDER = {"chuo-sobu": [T1, M1, M2, T, M1, M2, T, M1, M2, T2], "musashino": [T1, M1, M2, T, T, M1, M2, T2]}
def formation(line): return [(f"car{i:02d}_{t}_{line.replace('-', '_')}", t, t == T2) for i, t in enumerate(ORDER[line], 1)]      # only the last car is turned round
if __name__ == "__main__": C.build_set(SETS[sys.argv[1]], CARS, formation(sys.argv[1]), sys.argv[2])
