"""JR East E231-0 (Joban Line rapid, 10-car base set and 5-car add-on set), simplified low poly, on the E231 family's commuter cars
(../e231-commuter). Heights of the front measured on a photo of a Joban set at Ueno (camera fitted); doors, windows, roof parts
and underfloor boxes on a side drawing (measures only).
usage: python e231_0_lowpoly.py OUTDIR"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e231-commuter"))
import e231_commuter as C
from e231_commuter import MAT, S

MAT["shell"] = dict(c=(236, 238, 240), metal=0.0, rough=0.42)      # painted white
MAT["green"] = dict(c=(18, 150, 140), metal=0.0, rough=0.5)        # Joban teal
MAT["ygreen"] = dict(c=(80, 190, 50), metal=0.0, rough=0.5)        # yellow-green line under it
FRONT = [(1.435, 1.51, "ygreen"), (1.51, 1.755, "green")]
LB = S.rounded(-1.33, 1.33, 1.115, 1.385, 0.08)

def cab(M, lights):
    S.shell(M, FRONT, lamp_band=LB)
    C.glazing(M, dest=(-0.42, 0.42, 3.10, 3.33), number=(0.74, 1.14, 3.13, 3.29))
    C.lamp_band(M, LB, (0.62, 0.88, 1.175, 1.33, 0.025), (0.92, 1.19, 1.175, 1.33, 0.025), lights)
    C.tab_skirt(M); S.coupler(M); S.brackets(M, top=0.50)      # the skirt of the photo: low wings, a taller tab on each side of the coupler

SET = C.Set(stripes=[(1.435, 1.51, "ygreen"), (1.51, 1.755, "green")], top=[(2.99, 3.18, "green")], front=FRONT, cab=cab, crew=(1.44, "green"), cab_plates=(5.27, 15.0), mid_plates=(4.97, 15.04), cab_vents=(17.95,), mid_vents=(2.05,))

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_e231_0": ("cab", "Tc", False, "head"), "kuha_e230_0": ("cab", "Tc", False, "tail"),
    "moha_e231_0": ("mid", "M", True, None), "moha_e230_0": ("mid", "Mp", False, None), "saha_e231_0": ("mid", "T", False, None)}
BASE = ["kuha_e231_0", "saha_e231_0", "moha_e231_0", "moha_e230_0", "saha_e231_0", "saha_e231_0", "moha_e231_0", "moha_e230_0", "saha_e231_0", "kuha_e230_0"]
ADD = ["kuha_e231_0", "moha_e231_0", "moha_e230_0", "saha_e231_0", "kuha_e230_0"]
FORMATION = [(f"car{i:02d}_{t}", t, i in (10, 15)) for i, t in enumerate(BASE + ADD, 1)]
if __name__ == "__main__": C.build_set(SET, CARS, FORMATION, sys.argv[1], gaps={10: 0.4})
