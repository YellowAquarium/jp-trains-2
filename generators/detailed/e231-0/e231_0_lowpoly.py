"""JR East E231-0 (Joban Line rapid, 10-car base set and 5-car add-on set), on the E231 family's commuter cars
(../e231-commuter). Car 1 has a skirt with a shallow dip, the other cab cars one with a deep cut-out
for their electric coupler. The couplers themselves come last, from ../texkit/coupler.py.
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

def cab(M, lights, front=FRONT, joined=None):
    """joined: an end that couples up, with the electric coupler; without it every end but the one with the tail lamps is"""
    S.shell(M, front, lamp_band=LB, slab="level")
    C.glazing(M, dest=(-0.42, 0.42, 3.10, 3.33), number=(0.74, 1.14, 3.13, 3.29))
    C.lamp_band(M, LB, (0.70, 0.90, 1.180, 1.325, 0.035), (0.94, 1.19, 1.175, 1.33, 0.025), lights)
    if joined is None: joined = lights != "tail"   # cars 10, 11 and 15: deep cut for the electric coupler
    S.skirt(M, top=0.60, vee=(0.705, 0.361, 0.274) if joined else (0.714, 0.555, 0.445), bottom=0.12)      # car 1: broad plate with a shallow dip
    S.coupler(M, box=joined); S.brackets(M, top=0.60)

SET = C.Set(stripes=[(1.435, 1.51, "ygreen"), (1.51, 1.755, "green")], top=[(2.99, 3.18, "green")], front=FRONT, cab=cab, level=1.10, crew=(1.44, "green"), cab_plates=(5.27, 15.0), mid_plates=(4.97, 15.04), cab_vents=(17.95,), mid_vents=(2.05,))

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_e230_0": ("cab", "Tc", False, "head"), "kuha_e231_0 joined": ("cab", "Tc", False, "off"), "kuha_e230_0 joined": ("cab", "Tc", False, "off"), "kuha_e231_0": ("cab", "Tc", False, "tail"),
    "moha_e231_0": ("mid", "M", True, None), "moha_e230_0": ("mid", "Mp", False, None), "saha_e231_0": ("mid", "T", False, None)}
BASE = ["kuha_e230_0", "moha_e230_0", "moha_e231_0", "saha_e231_0", "saha_e231_0", "saha_e231_0", "moha_e230_0", "moha_e231_0", "saha_e231_0", "kuha_e231_0 joined"]
ADD = ["kuha_e230_0 joined", "moha_e230_0", "moha_e231_0", "saha_e231_0", "kuha_e231_0"]
FORMATION = [(f"car{i:02d}_{t.split()[0]}", t, i not in (1, 11)) for i, t in enumerate(BASE + ADD, 1)]      # car 1 leads; the middle cars are built from the KuHa E231 end
if __name__ == "__main__": C.build_set(SET, CARS, FORMATION, sys.argv[1], gaps={10: 0.4})
