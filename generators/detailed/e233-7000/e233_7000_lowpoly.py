"""JR East E233-7000 (Saikyo, Kawagoe and Rinkai lines, through running to Sotetsu), simplified low poly, 10-car set.
Built from the E233-3000 generator: the same wide body, standard E233 cab, doors, windows and detail level, with the
Saikyo green on both the stripe below the windows and the band above them, long bench seats, no toilets and no Green cars.
Formation from English Wikipedia ("E233 series"); pantograph ends read off photos of set 128 on Wikimedia Commons.
usage: python e233_7000_lowpoly.py OUTDIR"""
import sys, json
import e233_3000_lowpoly as B
from lowpoly_kit import MAT, A, bogie, write_glb
import lowpoly_kit as K

SAIKYO = dict(c=(14, 152, 113), metal=0.0, rough=0.45)   # Saikyo green, sampled from photos of set 128 in sunlight
MAT["sgreen"] = dict(SAIKYO); MAT["orange"] = dict(SAIKYO)

# front destination display measured off a head-on photo of set 138: about 1.4 m wide and 0.30 m tall, reaching
# almost to the headlights; the tail lamps move just outside it, between it and the headlights
# front display and tail lamps: the E233 standard in e233_3000_lowpoly.py (DEST, DEST_FRAME, TAIL_U)

# ---------- underfloor equipment, measured off the K.Y. Chung (Nanyue Express) side drawing ----------
# (start x, end x, bottom height) in metres, x = 0 at the car 10 end; every box hangs from the underframe at 0.98 m.
# Read with tools/e233_7000_under_measure.py (lowest dark pixel per column, runs of similar height merged).
UNDER = {
    "kuha": [(4.98, 5.32, 0.38), (5.76, 5.94, 0.56), (6.03, 6.61, 0.27), (7.23, 9.48, 0.29), (9.59, 9.90, 0.45),
             (10.41, 12.93, 0.29), (13.40, 14.00, 0.54), (14.47, 15.07, 0.29)],
    "moha_e233": [(5.23, 6.96, 0.27), (7.07, 8.21, 0.41), (8.46, 8.72, 0.82), (8.74, 12.97, 0.28), (13.35, 14.55, 0.29), (14.58, 14.80, 0.38)],
    "moha_e233_7000": [(5.23, 6.96, 0.27), (7.07, 8.21, 0.41), (8.46, 8.72, 0.82), (8.74, 12.97, 0.27), (13.33, 14.53, 0.27), (14.55, 14.80, 0.38)],
    "moha_e232": [(5.23, 6.99, 0.27), (7.07, 8.21, 0.41), (8.86, 13.69, 0.27), (13.75, 14.82, 0.38)],
    "saha": [(5.23, 6.12, 0.38), (6.14, 6.61, 0.29), (6.63, 6.96, 0.38), (7.88, 8.19, 0.42), (8.72, 9.21, 0.73), (9.32, 10.17, 0.40),
             (10.33, 10.75, 0.73), (10.95, 11.86, 0.73), (12.06, 12.97, 0.73), (13.29, 13.95, 0.38), (14.47, 14.80, 0.38)],
}
LAYOUT = None   # set before each car is built

def under7000(M, ctype, x0=0.4):
    for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
    for k, (a, b, z0) in enumerate(UNDER[LAYOUT]):
        M.box("equip" if k % 2 == 0 else "equip2", a, b, -1.16, 1.16, z0, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, ctype in ("M", "Mp"))
B.under = under7000

# roof antennas on the cab cars, from the drawing (x) and the head-on photo of set 138 (two dark antennas either side
# of the centre line); a small white post near the cab front and another near the far end
def cab_antennas(M):
    for x, y in ((1.22, 0.47), (4.28, -0.47)):
        M.box("dark", x - 0.20, x + 0.20, y - 0.15, y + 0.15, 3.62, 3.66, faces="top")
        M.bar("dark", (x, y, 3.66), (x, y, 3.98), 0.05, 0.04)
    for x in (0.80, 16.36):
        M.bar("white", (x, 0.0, 3.64), (x, 0.0, 3.90), 0.06, 0.06)

_roof = B.roof
def roof7000(M, cab, pantos):
    _roof(M, False, pantos)
    if cab: cab_antennas(M)
B.roof = roof7000

def car(layout, fn):
    def build():
        global LAYOUT
        LAYOUT = layout
        return fn()
    return build

# front to rear: car 10 (Shin-Kiba / Ebina end) to car 1 (Omiya / Kawagoe end). x = 0 of every car faces car 10.
# MoHa E233 cars carry the pantographs, at the end away from car 10 (photos of cars 3, 5 and 9 of set 128).
# Car 5 (MoHa E233-7000) also has a spare pantograph, folded down, at the car 10 end.
FORMATION = [
    ("car10_kuha_e233_7000", car("kuha", lambda: B.build_cab_car("head", False, False)), False),
    ("car09_moha_e233_7400", car("moha_e233", lambda: B.build_mid("M", (16.6,))), False),
    ("car08_moha_e232_7400", car("moha_e232", lambda: B.build_mid("Mp")), False),
    ("car07_saha_e233_7200", car("saha", lambda: B.build_mid("T")), False),
    ("car06_saha_e233_7000", car("saha", lambda: B.build_mid("T")), False),
    ("car05_moha_e233_7000", car("moha_e233_7000", lambda: B.build_mid("M", (16.6, 3.4))), False),
    ("car04_moha_e232_7000", car("moha_e232", lambda: B.build_mid("Mp")), False),
    ("car03_moha_e233_7200", car("moha_e233", lambda: B.build_mid("M", (16.6,))), False),
    ("car02_moha_e232_7200", car("moha_e232", lambda: B.build_mid("Mp")), False),
    ("car01_kuha_e232_7000", car("kuha", lambda: B.build_cab_car("tail", False, False)), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; man = []
    for name, fn, flip in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.0)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
