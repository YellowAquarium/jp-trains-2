"""JR East E233-1000 (Keihin-Tohoku and Negishi lines), simplified low poly, 10-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python e233_1000_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e233 folder). Boxes under the floor as on the E233-0.
Formation of set 102."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_lowpoly as E
from lowpoly_kit import MAT
MAT["sgreen"] = dict(c=(0, 178, 229), metal=0.0, rough=0.45)          # Keihin-Tohoku sky blue
# (from, to, height of the bottom, material), metres from the front of the car, or from the KuHa E233 end on the middle cars
UNDER = {"Tc": [(4.92, 5.27, 0.36, "equip"), (6.02, 6.52, 0.28, "equip2"), (6.67, 7.02, 0.44, "equip"), (7.07, 7.52, 0.56, "equip2"), (7.52, 8.37, "tank"), (8.52, 12.77, 0.28, "equip2"), (13.17, 13.82, "tank"), (14.22, 14.87, 0.28, "equip2")],
         "M": [(5.18, 6.93, 0.24, "equip"), (7.03, 8.13, "tank"), (8.38, 8.68, 0.80, "equip"), (8.68, 12.83, 0.28, "equip2"), (13.23, 14.43, 0.28, "equip")],
         "Mp": [(5.18, 6.93, 0.24, "equip"), (7.18, 7.68, 0.28, "equip2"), (7.83, 8.13, 0.40, "equip"), (8.78, 9.78, 0.32, "equip2"), (9.78, 13.93, 0.24, "equip"), (14.28, 14.68, 0.36, "equip2")],
         "T": [(5.18, 6.08, 0.36, "equip"), (6.08, 6.58, 0.28, "equip2"), (6.58, 6.93, 0.36, "equip"), (7.58, 8.38, "tank"), (8.43, 11.23, 0.72, "equip"), (12.33, 13.58, 0.28, "equip2"), (13.68, 14.68, 0.36, "equip")],
         "M7": [(5.18, 6.93, 0.24, "equip"), (7.03, 8.13, "tank"), (8.38, 8.68, 0.80, "equip"), (8.68, 11.73, 0.24, "equip2"), (11.93, 12.83, 0.24, "equip"), (13.18, 14.38, 0.24, "equip2"), (14.38, 14.68, 0.36, "equip")]}
B = (1.433, 1.795, "sgreen"); TOP = (3.045, 3.21, "sgreen")
T = E.E233([B], [TOP], [B], UNDER, vents=True)
M, Mp, Tr = lambda u, *p: (lambda: T.mid(u, True, p)), lambda u="Mp": (lambda: T.mid(u, True)), lambda: T.mid("T")
P1, P0 = 17.21, 2.79
FORMATION = [("car10_kuha_e233_1000", lambda: T.cab("tail"), False),
             ("car09_saha_e233_1200", Tr, False),
             ("car08_moha_e233_1400", M("M7", P1), False),
             ("car07_moha_e232_1400", Mp(), False),
             ("car06_saha_e233_1000", Tr, False),
             ("car05_moha_e233_1000", M("M", P1, P0), False),
             ("car04_moha_e232_1000", Mp(), False),
             ("car03_moha_e233_1200", M("M7", P1), False),
             ("car02_moha_e232_1200", Mp(), False),
             ("car01_kuha_e232_1000", lambda: T.cab("head"), True)]
if __name__ == "__main__": E.run(FORMATION)
