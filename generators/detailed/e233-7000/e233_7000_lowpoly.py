"""JR East E233-7000 (Saikyo, Kawagoe, Rinkai and Sotetsu lines), simplified low poly, 10-car set, car 1 leading -> one .glb per car plus
formation.json.   usage: python e233_7000_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e233 folder). Formation from English Wikipedia ("E233 series"); boxes under the floor and pantographs from
a side drawing, pantograph ends checked on photos of cars 3, 5 and 9 of set 128. Car 5 also has a spare pantograph, folded down."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_lowpoly as E
from lowpoly_kit import MAT
MAT["sgreen"] = dict(c=(14, 152, 113), metal=0.0, rough=0.45)          # Saikyo green
# (from, to, height of the bottom, material), metres from the car 10 end
UNDER = {"Tc": [(4.80, 5.14, .38, "equip"), (5.58, 5.76, .56, "equip2"), (5.85, 6.43, .27, "equip2"), (7.05, 8.40, .29, "equip"), (8.40, 9.30, .33, "equip2"), (9.41, 9.72, .45, "equip"), (10.23, 11.70, .29, "equip2"), (11.70, 12.75, .29, "equip"), (13.10, 13.80, "tank"), (14.29, 14.89, .29, "equip")],
         "M": [(5.30, 7.03, .31, "equip"), (7.14, 8.28, "tank"), (8.53, 9.40, .19, "equip2"), (9.40, 11.40, .31, "equip"), (11.40, 13.04, .31, "equip2"), (13.42, 14.62, .33, "equip"), (14.62, 14.87, .40, "equip2")],
         "Mp": [(5.30, 7.06, .29, "equip"), (7.14, 8.28, "tank"), (8.93, 11.00, .29, "equip2"), (11.00, 12.30, .29, "equip"), (12.46, 13.76, .29, "equip2"), (13.82, 14.89, .40, "equip"), (15.08, 15.25, .58, "equip2")],
         "T": [(5.30, 6.19, .38, "equip"), (6.21, 6.68, .29, "equip2"), (6.70, 7.03, .38, "equip"), (7.95, 8.26, .42, "equip2"), (8.79, 9.20, .73, "equip"), (9.20, 10.30, "tank"), (10.40, 10.82, .73, "equip2"), (11.02, 11.93, .73, "equip"), (12.13, 13.04, .73, "equip2"), (13.36, 14.02, .38, "equip"), (14.54, 14.87, .38, "equip2")]}
B = (1.433, 1.795, "sgreen"); TOP = (3.045, 3.21, "sgreen")
T = E.E233([B], [TOP], [B], UNDER, aerials=((1.12, -.42, 1), (4.74, .42, 0), (5.49, .42, 1), (7.61, .42, 1)))
M, Mp, Tr = lambda *p: (lambda: T.mid("M", True, p)), lambda: T.mid("Mp", True), lambda: T.mid("T")
P1, P0 = 17.21, 2.79
FORMATION = [("car10_kuha_e233_7000", lambda: T.cab("tail"), False), ("car09_moha_e233_7400", M(P1), False), ("car08_moha_e232_7400", Mp, False), ("car07_saha_e233_7200", Tr, False), ("car06_saha_e233_7000", Tr, False),
             ("car05_moha_e233_7000", M(P1, P0), False), ("car04_moha_e232_7000", Mp, False), ("car03_moha_e233_7200", M(P1), False), ("car02_moha_e232_7200", Mp, False), ("car01_kuha_e232_7000", lambda: T.cab("head"), True)]
if __name__ == "__main__": E.run(FORMATION)
