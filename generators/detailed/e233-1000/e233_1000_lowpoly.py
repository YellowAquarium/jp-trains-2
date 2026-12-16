"""JR East E233-1000 (Keihin-Tohoku / Negishi Line, sky blue), simplified low poly, 10-car set.
Built from the E233-3000 generator: same wide body and cab, sky blue in place of the Shonan stripes, no Green cars,
long bench seats and no toilets. usage: python e233_1000_lowpoly.py OUTDIR"""
import sys, json
import e233_3000_lowpoly as B
from lowpoly_kit import MAT, write_glb

SKY = dict(c=(0, 178, 229), metal=0.0, rough=0.45)   # Keihin-Tohoku sky blue
MAT["sgreen"] = dict(SKY); MAT["orange"] = dict(SKY)

# car 1 to car 10 (formation from memory, not checked against a source; see README)
FORMATION = [
    ("car10_kuha_e232_1000", lambda: B.build_cab_car("head", False, False), False),
    ("car09_moha_e232_1400", lambda: B.build_mid("Mp"), False),
    ("car08_moha_e233_1400", lambda: B.build_mid("M", (3.4,)), False),
    ("car07_saha_e233_1200", lambda: B.build_mid("T"), False),
    ("car06_moha_e232_1200", lambda: B.build_mid("Mp"), False),
    ("car05_moha_e233_1200", lambda: B.build_mid("M", (3.4,)), False),
    ("car04_saha_e233_1000", lambda: B.build_mid("T"), False),
    ("car03_moha_e232_1000", lambda: B.build_mid("Mp"), False),
    ("car02_moha_e233_1000", lambda: B.build_mid("M", (3.4,)), False),
    ("car01_kuha_e233_1000", lambda: B.build_cab_car("tail", False, False), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; man = []
    for name, fn, flip in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.0)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
