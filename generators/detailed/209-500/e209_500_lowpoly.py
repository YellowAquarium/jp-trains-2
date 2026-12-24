"""JR East 209-500 (Keiyo Line, 10 cars), simplified low poly, on the E231 family's commuter cars (../e231-commuter).
Heights of the front measured on a photo of a Keiyo set at the platform (camera fitted), checked on a front drawing.
Car order, pantograph cars (3 and 8, at the end away from the cab) and roof ventilators follow a photo of a 10-car Keiyo model set.
usage: python e209_500_lowpoly.py OUTDIR"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e231-commuter"))
import e231_commuter as C
from e231_commuter import MAT, A, S

MAT["shell"] = dict(c=(236, 238, 240), metal=0.0, rough=0.42)      # the front of the 209-500 is painted white
MAT["red"] = dict(c=(204, 28, 44), metal=0.0, rough=0.5)           # Keiyo red
FRONT = [(1.42, 1.765, "red")]
LB = S.rounded(-1.33, 1.33, 1.125, 1.402, 0.08)

def cab(M, lights):
    S.shell(M, FRONT, lamp_band=LB)
    C.glazing(M, dest=(-0.42, 0.42, 3.10, 3.33), number=(0.74, 1.14, 3.13, 3.29))
    C.lamp_band(M, LB, (0.62, 0.88, 1.185, 1.345, 0.025), (0.92, 1.19, 1.185, 1.345, 0.025), lights)
    # under the front: a small lamp box at each corner and the bracket that holds it
    for s in (-1, 1):
        M.box("white", 0.03, 0.20, *sorted((s * 1.00, s * 1.26)), 0.845, 0.925); M.box("dark", 0.025, 0.19, *sorted((s * 1.26, s * 1.30)), 0.86, 0.915)
        M.box("white", 0.02, 0.05, *sorted((s * 0.93, s * 1.02)), 0.755, 0.95)
    S.skirt(M, top=0.66, vee=(0.78, 0.60, 0.42), bottom=0.13, step=0.51); S.coupler(M, box=False); S.brackets(M, top=0.66, post="dark")
SET = C.Set(stripes=[(1.39, 1.765, "red")], top=[(2.97, 3.18, "red")], front=FRONT, cab=cab, aerials=((1.45, 0.51), (1.50, -0.57)), cab_vents=(17.45,), mid_vents=(2.45,))

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_209_500": ("cab", "Tc", False, "head"), "kuha_208_500": ("cab", "Tc", False, "tail"),
    "moha_209_500": ("mid", "M", True, None), "moha_208_500": ("mid", "Mp", False, None), "saha_209_500": ("mid", "T", False, None)}
ORDER = ["kuha_209_500", "saha_209_500", "moha_209_500", "moha_208_500", "saha_209_500", "saha_209_500", "saha_209_500", "moha_209_500", "moha_208_500", "kuha_208_500"]
FORMATION = [(f"car{i:02d}_{t}", t, i == len(ORDER)) for i, t in enumerate(ORDER, 1)]
if __name__ == "__main__": C.build_set(SET, CARS, FORMATION, sys.argv[1])
