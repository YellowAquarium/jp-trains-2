"""JR East E233-0 (Chuo Rapid, Ome and Itsukaichi lines), simplified low poly, 12-car set with two double-deck Green cars, car 1 leading -> one .glb per car plus
formation.json.   usage: python e233_0_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e233 folder); the Green cars are in e233_0_green.py. Car 1 is at the Tokyo end, car 12 at the Takao end. On the front the
orange is only on the corner posts. Car 2 has two pantographs, one of them a spare that stays folded; cars 7 and 10 have one each."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import e233_lowpoly as E, e233_0_green as GR
from lowpoly_kit import MAT, rect
MAT["orange"] = dict(c=(240, 110, 40), metal=0.0, rough=0.45); MAT["wcpanel"] = dict(c=(104, 136, 190), metal=0.0, rough=0.5)
# (from, to, height of the bottom, material), metres from the car 1 end
UNDER = {"Tc": [(4.92, 5.27, 0.36, "equip"), (6.02, 6.52, 0.28, "equip2"), (6.67, 7.02, 0.44, "equip"), (7.07, 7.52, 0.56, "equip2"), (7.52, 8.37, 0.40, "equip"), (8.52, 12.77, 0.28, "equip2"), (13.17, 13.82, 0.56, "equip"), (14.22, 14.87, 0.28, "equip2")],
         "M": [(5.18, 6.93, 0.24, "equip"), (7.03, 8.13, 0.40, "equip2"), (8.38, 8.68, 0.80, "equip"), (8.68, 12.83, 0.28, "equip2"), (13.23, 14.43, 0.28, "equip")],
         "Mp": [(5.18, 6.93, 0.24, "equip"), (7.18, 7.68, 0.28, "equip2"), (7.83, 8.13, 0.40, "equip"), (8.78, 9.78, 0.32, "equip2"), (9.78, 13.93, 0.24, "equip"), (14.28, 14.68, 0.36, "equip2")],
         "T": [(5.18, 6.08, 0.36, "equip"), (6.08, 6.58, 0.28, "equip2"), (6.58, 6.93, 0.36, "equip"), (7.58, 8.38, 0.40, "equip2"), (8.43, 11.23, 0.72, "equip"), (12.33, 13.58, 0.28, "equip2"), (13.68, 14.68, 0.36, "equip")],
         "M7": [(5.18, 6.93, 0.24, "equip"), (7.03, 8.13, 0.40, "equip2"), (8.38, 8.68, 0.80, "equip"), (8.68, 11.73, 0.24, "equip2"), (11.93, 12.83, 0.24, "equip"), (13.18, 14.38, 0.24, "equip2"), (14.38, 14.68, 0.36, "equip")]}
B, TOP = (1.433, 1.795, "orange"), (3.045, 3.21, "orange")
# the train number is part of the display over the windscreen, and the tail lamps stand inside its glazed panel
T = E.E233([B], [TOP], [(1.433, 1.795, "white")], UNDER, vents=True, pillar="orange", post=(.68, .62), aerials=((1.08, -.62, 1), (4.74, -.62, 0)), displays=dict(number=rect(.215, .625, 3.185, 3.435), dest=rect(-.625, .195, 3.185, 3.435), tail=.70))
P1, P0 = 17.21, 2.79
M, Mp, Tr = lambda k, *p: (lambda: T.mid(k, True, p)), lambda: T.mid("Mp", True), lambda **k: (lambda: T.mid("T", **k))
green = lambda wc: (lambda: GR.green([B, TOP], [(1.98, 2.59, "orange")], wc))
FORMATION = [("car01_kuha_e233_0", lambda: T.cab("head"), False), ("car02_moha_e233_0", M("M", P1, P0), False), ("car03_moha_e232_0", Mp, False), ("car04_saro_e233_0", green(True), False, 0.0, GR.LEN), ("car05_saro_e232_0", green(False), False, 0.0, GR.LEN),
             ("car06_saha_e233_500", Tr(toilet=-1), False), ("car07_moha_e233_200", M("M7", P1), False), ("car08_moha_e232_200", Mp, False), ("car09_saha_e233_0", Tr(), False), ("car10_moha_e233_400", M("M7", P1), False), ("car11_moha_e232_400", Mp, False),
             ("car12_kuha_e232_0", lambda: T.cab("tail"), True)]
if __name__ == "__main__": E.run(FORMATION)
