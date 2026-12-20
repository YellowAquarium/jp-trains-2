"""JR East E233-5000 (Keiyo Line, Keiyo red), simplified low poly, 10-car fixed set.
Built from the E233-3000 generator, like the E233-1000: the same wide body and cab, Keiyo red in place of the
Shonan stripes, no Green cars, long bench seats and no toilets. usage: python e233_5000_lowpoly.py OUTDIR"""
import sys, os, json
import numpy as np
import e233_3000_lowpoly as B
from lowpoly_kit import MAT, write_glb, bogie, panto as kit_panto

# Underfloor equipment read off the K.Y. Chung side drawing (tools/e233_5000_underfloor_from_drawing.py): boxes between
# the bogies as (x0, x1, bottom height), x = 0 at the car's Soga end. The drawing shows cars 10, 9, 8, 6 and 5; cars not
# drawn reuse the layout of a drawn car of the same type (3 like 9, 2 and 4 like 8, 7 like 6, 1 like 10).
UNDER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "e233_5000_underfloor.json")))
UNDER.update(car03=UNDER["car09"], car02=UNDER["car08"], car04=UNDER["car08"], car07=UNDER["car06"], car01=UNDER["car10"])

def under_from(car):
    """Stands in for the kit's under(): the black underframe slab, the boxes read off the drawing, and the bogies."""
    def under(M, ctype, x0=0.4):
        for b0, b1 in ((x0, 1.0), (1.0, 19.6)): M.box("black", b0, b1, -1.18, 1.18, 0.98, 1.05)
        for i, (a, b, z) in enumerate(UNDER[car]):
            M.box("equip" if i % 2 == 0 else "equip2", a, b, -1.16, 1.16, z, 0.98)
        for bc in (3.1, 16.9): bogie(M, bc, ctype in ("M", "Mp"))
    return under

def car(name, fn):
    """Builds one car with its own underfloor layout."""
    def build():
        B.under = under_from(name.split("_")[0])
        return fn()
    return build

RED = dict(c=(201, 36, 47), metal=0.0, rough=0.45)   # Keiyo red, as on the K.Y. Chung drawing (the Keiyo Line colour)
MAT["sgreen"] = dict(RED); MAT["orange"] = dict(RED)  # one colour on the two stripe materials, as on the E233-1000

# Formation of the 10-car fixed sets (Japanese Wikipedia): car 1 at the Tokyo end, car 10 at the Soga end.
# Pantographs on each MoHa E233; car 5 also carries a spare, folded down, at the Soga end (the end nearer car 10).
# Cars are listed front (car 10, Soga end) to rear; x = 0 is the end nearer the front, so the Soga end of each car.
# Positions measured on the drawing: the main pantograph's frame is centred 2.65 m from the Tokyo end, the spare's 2.65 m
# from the Soga end, each with its knee towards the nearer car end (the spare is a mirror image of the main one).
PANTO, SPARE = 17.35, 2.65

def panto_e233_5000(M, px, raised=True):
    """The kit's pantograph, mirrored along the car when it stands in the front half, so the knee points to the car end."""
    if px >= 10.0:
        return kit_panto(M, px, raised)
    from lowpoly_kit import Mesh
    P = Mesh(); kit_panto(P, 20.0 - px, raised)
    mir = lambda p: np.array((20.0 - p[0], p[1], p[2]))
    for m, L in P.t.items():
        for a, b, c in L: M.tri(m, mir(a), mir(c), mir(b))     # b and c swapped to keep the faces facing out
B.panto = panto_e233_5000
FORMATION = [
    ("car10_kuha_e233_5000", car("car10", lambda: B.build_cab_car("head", False, False)), False),
    ("car09_moha_e233_5400", car("car09", lambda: B.build_mid("M", (PANTO,))), False),
    ("car08_moha_e232_5400", car("car08", lambda: B.build_mid("Mp")), False),
    ("car07_saha_e233_5000", car("car07", lambda: B.build_mid("T")), False),
    ("car06_saha_e233_5500", car("car06", lambda: B.build_mid("T")), False),
    ("car05_moha_e233_5000", car("car05", lambda: B.build_mid("M", (PANTO, SPARE))), False),
    ("car04_moha_e232_5000", car("car04", lambda: B.build_mid("Mp")), False),
    ("car03_moha_e233_5200", car("car03", lambda: B.build_mid("M", (PANTO,))), False),
    ("car02_moha_e232_5200", car("car02", lambda: B.build_mid("Mp")), False),
    ("car01_kuha_e232_5000", car("car01", lambda: B.build_cab_car("tail", False, False)), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; man = []
    for name, fn, flip in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name)
        man.append(dict(file=name, flip=flip, gap=0.0)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
