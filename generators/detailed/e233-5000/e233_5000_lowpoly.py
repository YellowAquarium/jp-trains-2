"""JR East E233-5000 (Keiyo Line), simplified low poly, 10-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python e233_5000_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e233 folder). Boxes under the floor and pantographs from a side drawing.
Car 5 also has a spare pantograph, folded down."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_lowpoly as E
from lowpoly_kit import MAT
MAT["sgreen"] = dict(c=(201, 36, 47), metal=0.0, rough=0.45)          # Keiyo red
# (from, to, height of the bottom, material), metres from the front of the car, or from the KuHa E233 end on the middle cars
UNDER = {"Tc": [(4.82, 5.22, 0.32, "equip"), (5.97, 6.47, 0.28, "equip2"), (6.57, 6.92, 0.44, "equip"), (7.02, 7.42, 0.56, "equip2"), (7.42, 8.47, "tank"), (8.47, 12.77, 0.28, "equip2"), (13.12, 13.87, "tank"), (14.32, 14.92, 0.28, "equip2")],
         "M": [(5.32, 7.07, 0.24, "equip"), (7.17, 8.32, "tank"), (8.52, 8.82, 0.80, "equip"), (8.82, 13.07, 0.24, "equip2"), (13.42, 14.67, 0.28, "equip"), (14.67, 14.92, 0.36, "equip2")],
         "Mp": [(5.32, 7.07, 0.24, "equip"), (7.17, 8.32, "tank"), (8.92, 13.12, 0.24, "equip"), (14.57, 14.92, 0.36, "equip2")],
         "T": [(5.32, 6.22, 0.36, "equip"), (6.22, 6.72, 0.28, "equip2"), (6.72, 7.07, 0.36, "equip"), (7.67, 8.57, "tank"), (8.82, 11.42, 0.72, "equip"), (12.52, 13.77, 0.28, "equip2"), (13.77, 14.92, 0.40, "equip")],
         "M5": [(5.32, 5.67, 0.36, "equip"), (6.22, 6.72, 0.28, "equip2"), (7.17, 8.07, "tank"), (8.52, 8.82, 0.80, "equip2"), (8.82, 9.67, 0.24, "equip"), (9.67, 9.97, 0.80, "equip2"), (10.62, 11.27, 0.28, "equip"), (13.42, 14.02, 0.44, "equip2"), (14.57, 14.92, 0.36, "equip")]}
B = (1.433, 1.795, "sgreen"); TOP = (3.045, 3.21, "sgreen")
T = E.E233([B], [TOP], [B], UNDER, vents=True)
M, Mp, Tr = lambda u, *p: (lambda: T.mid(u, True, p)), lambda u="Mp": (lambda: T.mid(u, True)), lambda: T.mid("T")
P1, P0 = 17.21, 2.79
FORMATION = [("car10_kuha_e233_5000", lambda: T.cab("tail"), False),
             ("car09_moha_e233_5400", M("M", P1), False),
             ("car08_moha_e232_5400", Mp(), False),
             ("car07_saha_e233_5000", Tr, False),
             ("car06_saha_e233_5500", Tr, False),
             ("car05_moha_e233_5000", M("M5", P1, P0), False),
             ("car04_moha_e232_5000", Mp(), False),
             ("car03_moha_e233_5200", M("M", P1), False),
             ("car02_moha_e232_5200", Mp(), False),
             ("car01_kuha_e232_5000", lambda: T.cab("head"), True)]
if __name__ == "__main__": E.run(FORMATION)
