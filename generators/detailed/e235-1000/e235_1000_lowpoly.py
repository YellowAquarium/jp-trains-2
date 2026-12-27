"""JR East E235-1000 (Yokosuka and Sobu Rapid lines), 11-car set with car 11 leading and a 4-car set behind car 1, at the Kurihama end -> one .glb per car plus formation.json.
usage: python e235_1000_lowpoly.py OUTDIR [car names ...]
Body, cab and doors are the family's (e235 folder); the double-deck Green cars are the E231-1000's, with this train's stripes and air conditioners. Toilets in cars 1, 5, 6 and
the first car of the 4-car set. The motor cars of cars 2, 3, 6 and 7 carry batteries under the floor, so cars 2 and 6 have their air tanks on the roof."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e235"))
import e235_lowpoly as E
from e235_lowpoly import G, A
from lowpoly_kit import MAT
MAT["frame"] = dict(c=(16, 72, 196), metal=0.0, rough=0.42); MAT["blue"] = dict(c=(16, 72, 196), metal=0.0, rough=0.42); MAT["cream"] = dict(c=(240, 228, 196), metal=0.0, rough=0.45); MAT["seat"] = dict(c=(44, 70, 150), metal=0.0, rough=0.85)
MAT["wcpanel"] = dict(c=(104, 136, 190), metal=0.0, rough=0.5); MAT["gseat"] = dict(c=(120, 60, 118), metal=0.0, rough=0.85); MAT["gback"] = dict(c=(118, 122, 130), metal=0.0, rough=0.8); MAT["tankbox"] = dict(c=(176, 181, 187), metal=0.0, rough=0.5)
a, b = "equip", "equip2"
END = [(13.38, 13.98, .34, a), (13.98, 14.45, .49, b), (14.45, 14.78, .52, a)]                              # the same on every middle car
FAN = [(10.68, 10.82, .58, b), (10.82, 11.39, .28, a)]
# (from, to, height of the bottom, material, top where it hangs free), metres from the car 1 end; on the cab cars from the front
UNDER = {"Tc": [(4.95, 5.63, .40, b), (5.63, 5.88, .60, a), (5.88, 6.52, .23, a), (6.52, 6.82, .51, b), (6.82, 9.40, .23, b), (9.70, 12.02, .23, b), (12.27, 13.05, .55, a), (13.18, 14.90, .23, b)],
         "Mb": [(5.15, 5.50, .47, b), (5.52, 5.98, .26, a), (5.98, 6.80, .24, b), (6.80, 7.27, .26, a), (7.27, 7.68, .43, b), (7.68, 8.45, .27, a), (8.45, 8.53, .43, b), (8.53, 9.30, .27, a), (9.30, 9.42, .43, b), (9.42, 10.02, .26, a), *FAN, (12.13, 12.84, .39, a), (12.84, 13.38, .45, b), *END],
         "Mpb": [(5.14, 5.44, .48, b), (5.53, 7.82, .22, a), (8.28, 8.48, .44, b), (8.48, 9.93, .22, a), (9.93, 10.04, .30, b), *FAN, (11.62, 12.12, .46, b), (12.12, 12.80, .41, a), (12.80, 13.38, .46, b), *END],
         "M": [(5.23, 5.53, .52, b), (7.10, 7.98, .54, b), (8.20, 8.90, .42, a), (8.90, 9.42, .50, b), (9.42, 10.02, .33, a), *FAN, (11.39, 12.15, .56, b), (12.15, 12.82, .42, a), (12.82, 13.38, .53, b), *END],
         "Mp": [(5.15, 5.46, .48, b), (6.05, 7.42, .70, b), (6.65, 6.80, .55, b, .70), (8.32, 8.52, .44, b), (8.52, 9.95, .22, a), (9.95, 10.05, .28, b), *FAN, (12.12, 12.92, .49, a), (12.47, 12.60, .37, b, .49), (12.92, 13.38, .49, b), *END],
         "T": [(5.17, 5.46, .57, b), (5.46, 6.40, .87, b), (6.47, 8.52, .73, a), (6.88, 8.37, .55, b, .63), (7.10, 7.20, .63, b, .73), (7.88, 7.97, .63, b, .73), (8.70, 9.62, .87, b), (10.50, 11.34, .39, a), (11.40, 11.82, .60, b), (12.08, 12.92, .70, a),
               (11.68, 13.22, .40, a, .49), (11.90, 12.02, .49, b, .98), (12.60, 12.78, .49, b, .70), (13.00, 13.38, .49, b), *END]}
UNDER["TcW"] = UNDER["Tc"] + [(18.33, 19.32, .15, b)]; UNDER["MpbW"] = [(.72, 1.42, .24, b)] + UNDER["Mpb"]      # with the waste tank of the toilet
BANDS, CANT = [(1.548, 1.688, "blue"), (1.688, 1.828, "cream")], [(3.085, 3.228, "cream"), (3.228, 3.372, "blue")]
T = E.E235(UNDER, base="cream", bands=BANDS, cant=CANT, start=(2.30, 1.55))
P0, P1 = 2.79, 17.21
VENTS = ((5.33, 5.87, .52, .20, .02, "roof"), (6.75, 7.15, 0., .16, .035, "roof")); TANKS = ((.62, 2.20, 0., .62, .33, "tankbox"), (17.75, 19.33, 0., .62, .33, "tankbox"))
AER = ((1.17, 0., 1), (4.28, 0., 1), (16.52, .26, 0), (16.72, -.26, 0))

# Green cars
G.BANDS = G.STRIPES = BANDS; G.TOP = CANT; G.MIDSTRIPES = [(1.975, 2.140, "blue"), (2.140, 2.385, "cream"), (2.385, 2.540, "blue")]; G.GREEN_DISPLAY = (3.070, 3.232); G.ENDZ = (1.935, 2.84)
G.GREEN_BODY = dict(foot_top=.90, middle=[(1.408, .90), (1.435, 1.06), (1.460, 1.30), (1.475, 1.55)]); MAT["foot"] = dict(c=(84, 92, 99), metal=0.0, rough=0.5)
BUTTONS = {-1: 4.78, 1: 15.22}                                             # door buttons that stand on the stripes between the decks
def green(*q):
    """without the radio box on the roof, and turned so that the car 1 end comes first, like every other car"""
    box, body = G.K.aerial_box, G.DD.Body; G.K.aerial_box = lambda *_: None; G.DD.Body = lambda *a, **k: body(*a, **{**k, "plate_band": CANT[0][:2]})      # speaker plates interrupt the cream stripe only
    try: M = G.build_green(*q)
    finally: G.K.aerial_box, G.DD.Body = box, body
    M.mapped(lambda p: A(20 - p[0], -p[1], p[2])); E.bare(M, ("blue", "cream"), {k: [E.box(x - .040, 2.025, x + .040, 2.250)] for k, x in BUTTONS.items()}); return M

M, Mp, Tr = lambda k, *p: (lambda: T.mid(k, True, p)), lambda k, **q: (lambda: T.mid(k, True, **q)), lambda k, **q: (lambda: T.mid(k, **q))
cab = lambda lights, under="Tc", wc=0: (lambda: T.cab(lights, under, toilet=wc, aerials=AER, roof=VENTS))
FORMATION = [("car01_kuha_e234_1000", cab("off", "TcW", -1), False), ("car02_moha_e234_1300", Mp("Mpb", roof=TANKS + ((4.60, 4.98, 0., .16, .06, "dark"),)), False), ("car03_moha_e235_1300", M("Mb", P0, P1), False),
             ("car04_saro_e234_1000", lambda: green(G.END_3, G.FAR_2S, False, [(18.45, 19.20, .23, "equip2")], .36), False), ("car05_saro_e235_1000", lambda: green(G.END_2, G.FAR_3, True, [(.45, 1.35, .17, "equip"), (18.55, 19.20, .23, "equip2")], .36), False),
             ("car06_moha_e234_1200", Mp("MpbW", toilet=-1, turn=True, roof=TANKS), False), ("car07_moha_e235_1200", M("Mb", P0), False), ("car08_saha_e235_1000", Tr("T"), False), ("car09_moha_e234_1000", Mp("Mp"), False), ("car10_moha_e235_1000", M("M", P0), False),
             ("car11_kuha_e235_1000", cab("head"), True), ("car_p1_kuha_e234_1100", cab("tail", "TcW", -1), False), ("car_p2_moha_e234_1100", Mp("Mp"), False), ("car_p3_moha_e235_1100", M("M", P0), False), ("car_p4_kuha_e235_1100", cab("off"), True)]
# The cars above stand with car 1 and car +1 in front. On the rails both sets are the other way round, and car +4 meets car 1, 0.5 m apart for the couplers of ../texkit/coupler.py
turned = lambda part, *gap: [(name, make, not flip, *(gap if i == 0 else ())) for i, (name, make, flip) in enumerate(reversed(part))]
FORMATION = turned(FORMATION[:11]) + turned(FORMATION[11:], 0.5)
if __name__ == "__main__": E.run(FORMATION)
