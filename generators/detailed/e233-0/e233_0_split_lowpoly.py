"""JR East E233-0 (Chuo Rapid), the 12 cars that part into 8 and 4: cars 1 to 8 with the two Green cars, and cars 9 to 12 -> one .glb per car plus
formation.json, car 1 leading.   usage: python e233_0_split_lowpoly.py OUTDIR [car names ...]
All parts are those of the 12-car set in one piece (e233_0_lowpoly.py). What differs: the cab cars 8 and 9, where the two sets meet (electric coupler, a lower plate between the
wings of the skirt, no wheelchair space), car 6, which is a motor car with a toilet and a pantograph, and car 10, which has a spare pantograph like car 2."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e233_0_lowpoly as D
from e233_0_lowpoly import E, GR, B, TOP, UNDER, P1, P0, M, Mp, green
# the second aerial stands further forward than on the other set
T = E.E233([B], [TOP], [(1.433, 1.795, "white")], UNDER, vents=True, pillar="orange", post=(.68, .62), aerials=((1.08, -.62, 1), (4.10, -.62, 0)), displays=D.T.displays)
NOTCH = dict(notch=(.885, .620), jumper=True)           # the jumper cables hang on the same side of the track on every car: at the viewer's right on a KuHa E233, at the left on a KuHa E232
def cab(lights, side, joint=False): return lambda: T.cab(lights, side=side, low=joint, **NOTCH)
FORMATION = [("car01_kuha_e233_0", cab("head", -1), False), ("car02_moha_e233_0", M("M", P1, P0), False), ("car03_moha_e232_0", Mp, False), ("car04_saro_e233_0", green(True), False, 0.0, GR.LEN), ("car05_saro_e232_0", green(False), False, 0.0, GR.LEN),
             ("car06_moha_e233_800", lambda: T.mid("M7", True, (P1,), toilet=-1), False), ("car07_moha_e232_200", Mp, False), ("car08_kuha_e232_500", cab("off", 1, True), True),
             ("car09_kuha_e233_500", cab("off", -1, True), False, 0.5), ("car10_moha_e233_600", M("M7", P1, P0), False), ("car11_moha_e232_600", Mp, False), ("car12_kuha_e232_0", cab("tail", 1), True)]
if __name__ == "__main__": E.run(FORMATION)
