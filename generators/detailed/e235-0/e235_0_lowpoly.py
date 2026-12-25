"""JR East E235-0 (Yamanote Line), simplified low poly, 11-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python e235_0_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e235 folder). Car 1 is KuHa E234. Cars 3, 6 and 9 carry the pantographs, all at their car 1 end; car 6 has a second one at the other
end, a spare that stays folded. Car 10 was a trailer of an E231-500 set: its last door stands further forward and it has two windows behind it."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e235"))
import e235_lowpoly as E
from lowpoly_kit import MAT
MAT["frame"] = dict(c=(128, 194, 65), metal=0.0, rough=0.42); MAT["seat"] = dict(c=(70, 122, 84), metal=0.0, rough=0.85)
# (from, to, height of the bottom, material), metres from the car 1 end
END = [(12.64, 13.35, .19, "equip"), (13.35, 13.82, .18, "equip2"), (13.82, 14.42, .19, "equip"), (14.42, 14.74, .35, "equip2")]; BOX = [(11.77, 12.02, .31, "equip")]; TANK = [(12.04, 12.62, "tank")]; FAN = [(10.82, 11.42, .17, "equip2")]
UNDER = {"Tc": [(5.02, 5.67, .35, "equip2"), (5.67, 5.95, .44, "equip"), (5.95, 6.45, .17, "equip2"), (6.45, 6.95, .18, "equip"), (6.95, 9.58, .15, "equip2"), (9.70, 12.05, .15, "equip2"), (12.30, 13.10, .25, "equip"), (13.45, 14.80, .16, "equip2")],
         "Mp": [(5.23, 5.56, .35, "equip2"), (5.56, 6.38, .35, "equip"), (6.38, 7.77, .18, "equip2"), (7.95, 8.88, .66, "equip"), (8.88, 10.64, .20, "equip"), *FAN, *BOX, *TANK, *END],
         "M": [(5.23, 5.56, .35, "equip2"), (5.56, 6.14, .22, "equip"), (6.14, 6.77, .19, "equip2"), (6.77, 6.95, .22, "equip"), (7.23, 8.08, .19, "equip2"), (8.08, 10.62, .20, "equip"), *FAN, *BOX, *TANK, *END],
         "T": [(5.21, 5.53, .35, "equip2"), (5.92, 6.32, .17, "equip"), (6.68, 7.72, .16, "equip2"), (8.36, 8.95, .17, "equip2"), (8.95, 9.92, .21, "equip"), (10.38, 11.28, "tank"), *BOX, *END],
         "T4": [(5.19, 5.51, .35, "equip2"), (7.23, 7.80, .50, "equip"), (7.80, 8.58, .24, "equip2"), (8.84, 10.08, .17, "equip"), (10.08, 11.18, .16, "equip2"), (11.28, 11.75, "tank"), *BOX, *END],
         "T10": [(5.32, 5.64, .35, "equip2"), (9.84, 10.74, "tank"), *BOX, *END]}
T = E.E235(UNDER, base="fface", doors="frame")
P0, P1 = 2.79, 17.21
M, Mp, Tr = lambda *p: (lambda: T.mid("M", True, p)), lambda **k: (lambda: T.mid("Mp", True, **k)), lambda k, **q: (lambda: T.mid(k, **q))
FORMATION = [("car01_kuha_e234", lambda: T.cab("head"), False), ("car02_moha_e234", Mp(aerials=((4.38, 0., 1), (6.40, 0., 1))), False), ("car03_moha_e235", M(P0), False), ("car04_saha_e235", Tr("T"), False), ("car05_moha_e234", Mp(), False), ("car06_moha_e235", M(P0, P1), False),
             ("car07_saha_e234", Tr("T4"), False), ("car08_moha_e234", Mp(), False), ("car09_moha_e235", M(P0), False), ("car10_saha_e235_4600", Tr("T10", last=16.74, end_wins=[(18.15, 18.86, None), (19.08, 19.53, None)]), False), ("car11_kuha_e235", lambda: T.cab("tail", aerials=((1.17, 0., 1), (4.25, 0., 1))), True)]
if __name__ == "__main__": E.run(FORMATION)
