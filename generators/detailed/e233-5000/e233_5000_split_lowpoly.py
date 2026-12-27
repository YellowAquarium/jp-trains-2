"""JR East E233-5000 (Keiyo Line), the train made of a 6-car and a 4-car set, cars 1 to 6 and 7 to 10 -> one .glb per car plus formation.json.
usage: python e233_5000_split_lowpoly.py OUTDIR [car names ...]
Body, cab, doors, liveries and cars 2 to 5 are those of the 10-car set (e233_5000_lowpoly.py). Cab cars and the two motor cars of the 4-car set
have their own boxes under the floor, which differ from side to side, and the cab cars their own ventilator and aerials."""
import e233_5000_lowpoly as D
from e233_lowpoly import E233, vent, ac, bogie, air_tank
import parts as K
from lowpoly_kit import HALF, A
# (from, to, height of the bottom, material, side), metres from the front of the car, or from the Soga end on the middle cars. side: 1 left, -1 right, seen from the front; without it the box is as wide as the car
sided = lambda s, q: [(*b, s) for b in q]
SEA = [(4.87, 5.22, .24, "equip"), (5.98, 6.46, .20, "equip2"), (6.62, 6.92, .42, "equip"), (7.02, 8.38, "tank"), (8.42, 9.62, .20, "equip2"), (9.62, 10.14, .45, "equip"), (10.14, 11.54, .20, "equip2"),
       (11.54, 11.84, .45, "equip"), (11.84, 12.58, .28, "equip"), (12.95, 13.70, .28, "equip2"), (14.10, 14.62, .22, "equip")]
LAND = [(6.62, 6.95, .46, "equip"), (7.42, 8.82, "tank"), (9.12, 12.62, .29, "equip2"), (13.05, 13.60, "tank")]
UNDER = {**D.UNDER,
         "Tc": sided(1, SEA) + sided(-1, LAND + [(14.05, 14.52, .31, "equip")]),
         "Tc'": sided(-1, SEA) + sided(1, [(4.92, 5.22, .42, "equip"), *LAND, (13.80, 14.26, .28, "equip")]),
         "M56": [(.55, 1.30, .52, "equip")] + sided(1, [(5.30, 5.66, .22, "equip"), (6.20, 6.68, .22, "equip2"), (7.10, 8.28, "tank"), (8.75, 9.64, .18, "equip"), (9.64, 11.50, .28, "equip"), (11.50, 12.86, .19, "equip2"), (13.22, 13.84, .30, "equip2"), (14.30, 14.66, .22, "equip")])
                + sided(-1, [(5.30, 7.02, .29, "equip2"), (7.95, 8.24, .48, "equip"), (8.86, 9.58, .29, "equip"), (9.62, 10.98, .32, "equip2"), (10.98, 11.76, .24, "equip"), (12.00, 12.92, .31, "equip2"), (13.26, 14.42, .31, "equip2")]),
         "Mp56": [(.55, 1.30, .56, "equip")] + sided(1, [(5.30, 5.68, .22, "equip"), (6.20, 6.68, .22, "equip2"), (7.10, 8.28, "tank"), (8.75, 11.64, .20, "equip2"), (11.64, 12.82, .33, "equip"), (14.35, 14.66, .22, "equip")])
                 + sided(-1, [(5.30, 7.02, .29, "equip2"), (7.95, 8.24, .48, "equip"), (8.75, 10.02, .31, "equip2"), (10.02, 11.16, .30, "equip"), (11.16, 12.82, .31, "equip2")])}
class Split(E233):
    def underfloor(s, M, kind, motor, bogies=(3.1, 16.9)):
        for a, b, *q in s.under[kind]:
            sd = q.pop() if q[-1] in (1, -1) else 0
            if q[0] == "tank": s.tank(M, a, b, sd)
            else: M.box(q[1], a, b, *((-1.16, 1.16) if not sd else (sd * .02, sd * 1.16)), q[0], .98)
        for x in bogies: bogie(M, x, motor)
    def tank(s, M, a, b, sd):
        """air tank on one side, or on both"""
        n = {m: len(t) for m, t in M.t.items()}; air_tank(M, a, b)
        if sd:
            for m, t in M.t.items(): i = n.get(m, 0); t[i:] = [q for q in t[i:] if sum(p[1] for p in q) * sd > 0]
    def cab_roof(s, M, more=()):
        """more: where the ventilator is, then any further aerials (x, y). The two behind the cab stand on an oval plate each"""
        vent(M, more[0]); K.post_aerials(M, HALF, None, s.post)
        for x, y in s.aerials: K.aerial(M, HALF, x, y, (.42, .46), .35)
        for x, y in more[1:]: K.aerial(M, HALF, x, y, None, .27)
T = Split([D.B], [D.TOP], [D.B], UNDER, vents=True, post=(.88, .62), aerials=((1.12, -.40), (4.17, -.44)))
e233 = lambda lamps: (lambda: T.cab(lamps, "Tc", more=(17.60,)))
e232 = lambda lamps: (lambda: T.cab(lamps, "Tc'", more=(18.35, (15.98, .30))))          # a further aerial near the far end
OLD = {f: fn for f, fn, _ in D.FORMATION}
# front to rear: file, builder, turned round, gap in front. Cars 6 and 7 are the ends that couple: their lamps are off, and the coupler faces stand 0.19 m ahead of x = 0 (coupler.py e233 CAR.glb --face -0.19)
FORMATION = [("car01_kuha_e232_5000", e232("head"), False), *((f, OLD[f], True) for f in ("car02_moha_e232_5200", "car03_moha_e233_5200", "car04_moha_e232_5000", "car05_moha_e233_5000")),
             ("car06_kuha_e233_5500", e233("off"), True), ("car07_kuha_e232_5500", e232("off"), False, .38), ("car08_moha_e232_5600", lambda: T.mid("Mp56", True), True),
             ("car09_moha_e233_5600", lambda: T.mid("M56", True, (D.P1, D.P0)), True), ("car10_kuha_e233_5000", e233("tail"), True)]
if __name__ == "__main__": D.E.run(FORMATION)
