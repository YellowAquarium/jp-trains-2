"""JR East E233-8500 (Nambu Line, set N36), simplified low poly, 6-car set -> one .glb per car plus formation.json.

The only E233-8500 set, converted in 2017 from E233-0 set Ao670 (Ome and Itsukaichi lines) for the Nambu Line. It is
built from the E233-8000 generator (same body, cab, rounded corners, front destination display, Nambu livery, emblem,
pantographs and underfloor). What changes is what the 0-series conversion kept (Japanese Wikipedia, Enpedia):
  - the train number shows in the front destination display, as on the E233-0, so the separate train number screen
    low down in the windscreen of the E233-8000 is left out (the display itself is the one every E233 set shares),
  - car 6 (KuHa E232-8528) keeps its electric coupler from the 6-car Ao set, a box under the coupler head,
  - the car numbers: KuHa E233-8570, MoHa E233-8570, MoHa E232-8570, MoHa E233-8770, MoHa E232-8770, KuHa E232-8528.
usage: python e233_8500_lowpoly.py OUTDIR [car prefixes...]"""
import sys, json
import e233_8000_lowpoly as E8
import e233_3000_lowpoly as B
from lowpoly_kit import write_glb

_cab8000 = E8.build_cab

def build_cab(M, lights):
    fan = M.fan
    M.fan = lambda m, pts, *a, **k: None if m == "lcd" else fan(m, pts, *a, **k)   # no low train number screen
    try:
        _cab8000(M, lights)
    finally:
        M.fan = fan
    if lights == "head":   # car 6, KuHa E232-8528: electric coupler under the coupler head, inside the skirt opening
        M.box("coupler", -0.24, 0.10, -0.20, 0.20, 0.56, 0.695)
        M.box("dark", -0.245, -0.20, -0.16, 0.16, 0.59, 0.665)   # contact face
B.build_cab = build_cab

PAN0, PAN1 = E8.PAN0, E8.PAN1
FORMATION = [
    ("car06_kuha_e232_8528", lambda: E8.build_cab_car("head"), False),
    ("car05_moha_e232_8770", lambda: E8.build_mid("Mp", "Mp5"), False),
    ("car04_moha_e233_8770", lambda: E8.build_mid("M", "M4", (PAN0,)), False),
    ("car03_moha_e232_8570", lambda: E8.build_mid("Mp", "Mp"), False),
    ("car02_moha_e233_8570", lambda: E8.build_mid("M", "M", (PAN0, PAN1)), False),
    ("car01_kuha_e233_8570", lambda: E8.build_cab_car("tail"), True),
]

if __name__ == "__main__":
    OUT = sys.argv[1]; only = sys.argv[2:]; man = []
    for name, fn, flip in FORMATION:
        man.append(dict(file=name, flip=flip, gap=0.0))
        if only and not any(name.startswith(o) for o in only): continue
        n = write_glb(fn(), f"{OUT}/{name}.glb", name); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"))
