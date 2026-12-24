"""JR East 209-1000 (Joban Line / Chiyoda Line through service, later Chuo Line rapid), simplified low poly, 10-car set
-> one .glb per car plus formation.json.   usage: python jre209_1000_lowpoly.py OUTDIR

Built on the E231-800 generator (../e231-800), because the two trains share their body and cab. The differences:
- single-pane side windows, no speaker plates and no induction radio aerial;
- Chuo Line livery: one orange band under the windows, broken at the doors, one along the top of the sides, one across
  the cab front; the crew door is plain stainless;
- the Chuo Line skirt with a deep cut in the middle of its top edge, and the small parts hanging under the face;
- 10 cars, 6M4T: KuHa 209-1000, MoHa 209-1000 (single arm pantograph), MoHa 208-1000, SaHa 209-1000, ... KuHa 208-1000.
x = 0 is the front of the car; car 1 (KuHa 209-1000, Tokyo end on the Chuo Line) leads the set."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e231-800"))
import e231_800_lowpoly as G
import lowpoly_kit as K
from lowpoly_kit import MAT, A, door, rrect, write_glb

MAT["chuo"] = dict(c=(240, 110, 40), metal=0.0, rough=0.45)      # Chuo Line orange vermilion (as on the E233-0)
G.BANDS[:] = [(1.38, 1.78, "chuo")]
G.TOP[:] = [(3.04, 3.22, "chuo")]
G.BAND = ((1.22, 1.57, "chuo"),)
G.PLATES = {True: (), False: ()}
for W in (G.CAB_WINS, G.MID_WINS):
    for k, v in W.items(): W[k] = [(a, b, None) for a, b, _ in v]
# from the front drawing: top edge 0.69, a cut in the middle, lower corners cut off
G.SKIRT = [(-1.19, 0.12), (1.19, 0.12), (1.33, 0.29), (1.33, 0.69), (0.73, 0.69), (0.61, 0.54), (0.61, 0.47), (-0.61, 0.47),
           (-0.61, 0.54), (-0.73, 0.69), (-1.33, 0.69), (-1.33, 0.29)]

def crew_door(M, s, x):
    door(M, s, x, half=0.30, jamb=0.06, single=True, leaf_win=(2.05, 2.83), opens=False); G.cantrail(M, s, x - 0.36, x + 0.36)
    w = rrect(x - 0.19, x + 0.19, 2.05, 2.83, K.DOOR_R); y0, y1 = s * (G.FLAT - K.DI), s * (G.FLAT - K.DI - 0.012)
    M.ring_wall("black", [A(u, y0, v) for u, v in w], [A(u, y1, v) for u, v in w])      # window rubber
G.crew_door = crew_door
G.radio_plate = lambda M: None

_cab = G.build_cab
def build_cab(M, lights):
    _cab(M, lights)
    M.box("dark", 0.06, 0.20, 0.88, 1.06, 0.66, 0.80)            # small box under the face, gangway door side (drawing)
    M.bar("dark", (0.13, 0.97, 0.80), (0.13, 0.97, 0.90), 0.05, 0.05)
G.build_cab = build_cab

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_209_1000": ("cab", "Tc", False, "head"),
    "moha_209_1000": ("mid", "M", True, None),
    "moha_208_1000": ("mid", "Mp", False, None),
    "saha_209_1000": ("mid", "T", False, None),
    "kuha_208_1000": ("cab", "Tc", False, "tail"),
}
# car 1 (Tokyo end on the Chuo Line) to car 10 (Takao end); car 10 is turned round
FORMATION = ["kuha_209_1000", "moha_209_1000", "moha_208_1000", "saha_209_1000", "moha_209_1000", "moha_208_1000",
             "saha_209_1000", "moha_209_1000", "moha_208_1000", "kuha_208_1000"]

if __name__ == "__main__":
    OUT = sys.argv[1]; man = []; os.makedirs(OUT, exist_ok=True)
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pt, lights = CARS[t]; fn = f"car{i:02d}_{t}"
        print(fn, write_glb(G.build_car(kind, ctype, pt, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
