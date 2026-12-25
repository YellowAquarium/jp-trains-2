"""JR East E233-8000 (Nambu Line), simplified low poly, 6-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python e233_8000_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e233 folder). Car 1 is at the Kawasaki end, car 6 at the Tachikawa end. Car 2 carries two pantographs, the one at
the Kawasaki end a spare that stays folded; car 4 has one, at the Tachikawa end."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import numpy as np
from shapely.geometry import Polygon
import e233_lowpoly as E
from lowpoly_kit import MAT
MAT.update({"nyellow": dict(c=(252, 204, 40), metal=0.0, rough=0.45), "norange": dict(c=(228, 104, 32), metal=0.0, rough=0.45), "nbrown": dict(c=(80, 34, 22), metal=0.0, rough=0.45),      # the three stripes
            "ngreen": dict(c=(170, 200, 60), metal=0.0, rough=0.5),                                                                                                                     # ring in the emblem
            "seat": dict(c=(150, 52, 40), metal=0.0, rough=0.85), "seatback": dict(c=(186, 136, 52), metal=0.0, rough=0.85)})
# (from, to, height of the bottom, material), metres from the car 1 end
UNDER = {"Tc": [(4.85, 5.22, .36, "equip"), (5.61, 5.80, .54, "equip2"), (5.87, 6.44, .17, "equip2"), (6.54, 6.88, .37, "equip"), (6.98, 8.26, .42, "equip"), (8.26, 9.63, .25, "equip2"), (9.63, 12.61, .27, "equip"), (12.94, 13.89, .25, "equip2"), (14.11, 14.70, .27, "equip")],
         "M": [(5.34, 7.03, .29, "equip"), (7.10, 8.29, "tank"), (8.76, 9.61, .17, "equip2"), (9.61, 12.92, .305, "equip"), (13.26, 14.70, .305, "equip2")],
         "Mp": [(5.34, 7.03, .27, "equip"), (7.10, 8.29, "tank"), (8.86, 12.85, .27, "equip2"), (14.36, 14.70, .37, "equip"), (14.95, 15.14, .54, "equip2")],
         "M4": [(5.34, 7.03, .27, "equip"), (7.10, 8.29, "tank"), (8.76, 9.61, .17, "equip2"), (9.61, 11.82, .27, "equip"), (12.0, 12.92, .27, "equip2"), (13.26, 14.70, .27, "equip")],
         "Mp5": [(5.34, 6.19, .39, "equip"), (6.24, 6.70, .305, "equip2"), (6.71, 7.03, .39, "equip"), (7.10, 8.29, "tank"), (14.36, 14.70, .39, "equip"), (15.0, 15.19, .54, "equip2")]}
B = [(1.433, 1.475, "nbrown"), (1.475, 1.585, "norange"), (1.585, 1.795, "nyellow")]; TOP = (3.045, 3.21, "nyellow")

# emblem behind the crew door: a half disc with coloured rings round a pale sun, a skyline across its foot. The white edge, the sun and the lettering are drawn in the picture
EX, EZ, ER = 2.56, 2.58, .33
def dome(r, z=EZ, x=EX, n=22): return Polygon([(x + r * np.cos(a), z + r * np.sin(a)) for a in np.linspace(0, np.pi, n + 1)])
SKY = [(-.30, 0), (.30, 0), (.30, .045), (.27, .045), (.27, .085), (.235, .085), (.235, .055), (.20, .055), (.20, .115), (.165, .115), (.165, .06), (.11, .06), (.11, .035), (-.02, .035), (-.02, .06), (-.075, .06), (-.075, .10), (-.11, .10), (-.11, .05), (-.15, .05), (-.15, .13), (-.185, .13), (-.185, .075), (-.225, .075), (-.225, .095), (-.255, .095), (-.255, .05), (-.30, .05)]
def emblem(M):
    for k in (-1, 1): E.inlay(M, k, [("norange", dome(ER - .025)), ("ngreen", dome(ER - .055)), ("nyellow", dome(ER - .085)), (None, dome(.105)), ("nbrown", Polygon([(EX - k * a, EZ + b) for a, b in SKY]))])

T = E.E233(B, [TOP], B, UNDER)
P1, P0 = 17.21, 2.79
def cab(lights, t=None, **k): M = (t or T).cab(lights, **k); emblem(M); return M
def cars(no, t=T, last=None, **k):
    """no: (class and number in the file name) of cars 1 to 6"""
    f = ["car%02d_%s" % (i + 1, n) for i, n in enumerate(no)]
    return [(f[0], lambda: cab("head", t), False), (f[1], lambda: t.mid("M", True, (P1, P0)), False), (f[2], lambda: t.mid("Mp", True), False), (f[3], lambda: t.mid("M4", True, (P1,)), False),
            (f[4], lambda: t.mid("Mp5", True), False), (f[5], lambda: cab("tail", t, **k), True)]
FORMATION = cars("kuha_e233_8000 moha_e233_8000 moha_e232_8000 moha_e233_8200 moha_e232_8200 kuha_e232_8000".split())
if __name__ == "__main__": E.run(FORMATION)
