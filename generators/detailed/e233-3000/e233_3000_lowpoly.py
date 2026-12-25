"""JR East E233-3000 (Tokaido, Utsunomiya and Takasaki lines), simplified low poly, 10-car and 5-car sets coupled into 15 cars, car 1 leading -> one .glb per car plus
formation.json.   usage: python e233_3000_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e233 folder); the double-deck Green cars are the E231-1000's, with this train's stripes, which also cross their doors. Cars 3 and 13
have two pantographs, one of them a spare that stays folded; cars 7 and 9 have one each. Toilets in cars 1, 5, 6, 10 and 11."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import numpy as np
import e233_lowpoly as E
from e233_lowpoly import G
from lowpoly_kit import MAT
MAT["orange"] = dict(c=(245, 130, 38), metal=0.0, rough=0.45); MAT["sgreen"] = dict(c=(10, 150, 74), metal=0.0, rough=0.45); MAT["wcpanel"] = dict(c=(104, 136, 190), metal=0.0, rough=0.5)
# (from, to, height of the bottom, material), metres from the car 10 or car 15 end
UNDER = {"Tc": [(4.92, 5.27, 0.36, "equip"), (6.02, 6.52, 0.28, "equip2"), (6.67, 7.02, 0.44, "equip"), (7.07, 7.52, 0.56, "equip2"), (7.52, 8.37, 0.40, "equip"), (8.52, 12.77, 0.28, "equip2"), (13.17, 13.82, 0.56, "equip"), (14.22, 14.87, 0.28, "equip2")],
         "M": [(5.18, 6.93, 0.24, "equip"), (7.03, 8.13, 0.40, "equip2"), (8.38, 8.68, 0.80, "equip"), (8.68, 12.83, 0.28, "equip2"), (13.23, 14.43, 0.28, "equip")],
         "Mp": [(5.18, 6.93, 0.24, "equip"), (7.18, 7.68, 0.28, "equip2"), (7.83, 8.13, 0.40, "equip"), (8.78, 9.78, 0.32, "equip2"), (9.78, 13.93, 0.24, "equip"), (14.28, 14.68, 0.36, "equip2")],
         "T": [(5.18, 6.08, 0.36, "equip"), (6.08, 6.58, 0.28, "equip2"), (6.58, 6.93, 0.36, "equip"), (7.58, 8.38, 0.40, "equip2"), (8.43, 11.23, 0.72, "equip"), (12.33, 13.58, 0.28, "equip2"), (13.68, 14.68, 0.36, "equip")]}
B, TOP = [(1.433, 1.668, "sgreen"), (1.668, 1.795, "orange")], (3.045, 3.21, "sgreen")
T = E.E233(B, [TOP], B, UNDER)
P1, P0 = 17.21, 2.79

# Green cars
G.BANDS = G.STRIPES = B; G.TOP = [(2.995, 3.160, "sgreen")]; G.MIDSTRIPES = [(1.95, 2.345, "sgreen"), (2.345, 2.545, "orange")]; G.GREEN_DISPLAY = (2.970, 3.130); G.ENDZ = (1.935, 2.84)
G.GREEN_BODY = dict(foot_top=.83, middle=[(1.400, .83), (1.435, 1.06), (1.460, 1.30), (1.475, 1.55)]); MAT["foot"] = dict(c=(116, 120, 126), metal=0.0, rough=0.5)      # flatter side between the doors, with a darker foot under it
def cut(tris, z):
    """triangles split at height z, so that each lies above or below it"""
    out = []
    for t in tris:
        d = [p[2] - z for p in t]
        if min(d) > -1e-6 or max(d) < 1e-6: out.append(t); continue
        up, dn = [], []
        for i in range(3):
            p, q, a, b = t[i], t[(i + 1) % 3], d[i], d[(i + 1) % 3]
            if a >= -1e-6: up.append(p)
            if a <= 1e-6: dn.append(p)
            if a * b < 0 and min(abs(a), abs(b)) > 1e-6: m = p + (q - p) * (a / (a - b)); up.append(m); dn.append(m)
        for g in (up, dn): out += [type(t)((g[0], g[i], g[i + 1])) for i in range(1, len(g) - 1)]
    return out
def green(*a):
    M = G.build_green(*a)
    for p in M.parts.values():                 # the stripes cross the door leaves
        L = p["t"]["leaf"]
        for z in sorted({v for b in B for v in b[:2]}): L = cut(L, z)
        mid = lambda t: sum(q[2] for q in t) / 3; p["t"]["leaf"] = [t for t in L if not B[0][0] < mid(t) < B[-1][1]]
        for z0, z1, m in B: p["t"][m] = [t for t in L if z0 < mid(t) < z1]
    return M

M, Mp = lambda *p, semi=False: (lambda: T.mid("M", True, p, semi)), lambda semi=False, wc=0: (lambda: T.mid("Mp", True, (), semi, wc))
cab = lambda lights, semi, wc=0: (lambda: T.cab(lights, semi=semi, toilet=wc))
# built with car 15 leading and turned round by run(); (file name, builder, turned round, gap in front)
FORMATION = [("car15_kuha_e233_3500", cab("tail", True), False), ("car14_saha_e233_3000", lambda: T.mid("T", semi=True), False), ("car13_moha_e233_3600", M(P1, P0), False), ("car12_moha_e232_3600", Mp(), False), ("car11_kuha_e232_3500", cab("off", False, -1), True),
             ("car10_kuha_e233_3000", cab("off", True, -1), False, 0.5), ("car09_moha_e233_3200", M(P1, semi=True), False), ("car08_moha_e232_3000", Mp(), False), ("car07_moha_e233_3400", M(P1), False), ("car06_moha_e232_3800", Mp(wc=-1), False),
             ("car05_saro_e233_3000", lambda: green(G.END_2, G.FAR_3, True, [(.45, 1.35, .17, "equip"), (18.55, 19.25, .23, "equip2")], 19.53), False), ("car04_saro_e232_3000", lambda: green(G.END_3, G.FAR_2S, False, [(18.55, 19.25, .23, "equip2")], .47), False),
             ("car03_moha_e233_3000", M(P1, P0), False), ("car02_moha_e232_3400", Mp(True), False), ("car01_kuha_e232_3000", cab("head", True, -1), True)]
if __name__ == "__main__": E.run(FORMATION)
