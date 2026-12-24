"""JR East 209-3000 (Hachiko and Kawagoe lines, 4 cars), simplified low poly
-> one .glb per car plus formation.json.   usage: python e209_3000_lowpoly.py OUTDIR

Built on ../209-narrow (white 209-0 front, lozenge pantograph) and the E231-800's straight-sided body. Its own parts:
- orange over yellow-green under the windows, broken at the doors, and a yellow-green band along the top of the sides;
- doors at a pitch of 4.82 m; two-pane windows between them, the middle one a single pane;
- the plain steel skirt plate hung low in front of the bogie on posts.
x = 0 is the front of the car. Car 1 (KuHa 208-3000, Hachioji end) leads; car 4 (KuHa 209-3000, Kawagoe end) is turned round."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "209-narrow"))
import e209_narrow as N
from e209_narrow import G, T, MAT, A
from lowpoly_kit import END0, END1

MAT.update({"horange": dict(c=(244, 98, 24), metal=0.0, rough=0.45), "hgreen": dict(c=(122, 200, 66), metal=0.0, rough=0.45), "skirt": dict(c=(150, 154, 158), metal=0.45, rough=0.45)})
G.WIN = (1.90, 2.88)
G.BANDS[:] = [(1.55, 1.63, "hgreen"), (1.63, 1.82, "horange")]
G.TOP[:] = [(3.08, 3.26, "hgreen")]
N.BAND = ((1.566, 1.656, "hgreen"), (1.656, 1.856, "horange"))
N.DEST = N.rect(-0.29, 0.355, 3.145, 3.42)
G.CREW = CREW = 0.98
G.CAB_DOORS, G.MID_DOORS = [2.80, 7.62, 12.44, 17.26], [2.77, 7.59, 12.41, 17.23]
def wins(doors, cab):
    w = {(CREW + 0.35, doors[0] - 0.70): []} if cab else {(END0, doors[0] - 0.70): [(0.71, 1.35, None)]}
    for i, (a, b) in enumerate(zip(doors, doors[1:])): c = (a + b) / 2; w[(a + 0.70, b - 0.70)] = [(c - 0.98, c + 0.98, None) if i == 1 else N.split_window(c - 0.98, c + 0.98, 0.5, -1)]      # the middle one is a single pane (photo)
    w[(doors[-1] + 0.70, END1)] = [(18.65, 19.29, None)]; return w
G.CAB_WINS, G.MID_WINS = wins(G.CAB_DOORS, True), wins(G.MID_DOORS, False)
SKIRT = [(-1.18, 0.07), (1.18, 0.07), (1.285, 0.17), (1.285, 0.29), (-1.285, 0.29), (-1.285, 0.17)]
def under_front(M):
    """steel plate, its ends running back at a slant, on an inner and an outer pair of posts (front photo)"""
    T.coupler(M, z=0.80, x0=-0.06, box=False); T.skirt(M, "skirt", SKIRT, x0=0.08, x1=0.34, back=0.40, taper=0.705, t=0.02)
    for s in (-1, 1):
        M.box("skirt", 0.115, 0.195, s * 0.78, s * 0.86, 0.13, 0.93); M.box("skirt", 0.33, 0.39, s * 1.18, s * 1.245, 0.18, 0.93)
        M.bar("skirt", (0.145, s * 0.42, 0.20), (0.42, s * 0.42, 0.62), 0.07, 0.03); M.box("equip", 0.33, 0.38, s * 0.52, s * 0.61, 0.70, 0.93)
    M.box("dark", 0.34, 0.39, -1.20, 1.20, 0.60, 0.65)
N.under_front = under_front
G.PANTO_X = 3.40

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_208_3000": ("cab", "Tc", False, "head"), "moha_208_3000": ("mid", "Mp", False, None),
    "moha_209_3000": ("mid", "M", True, None), "kuha_209_3000": ("cab", "Tc", False, "tail")}
FORMATION = ["kuha_208_3000", "moha_208_3000", "moha_209_3000", "kuha_209_3000"]      # pantograph at the car 2 end of car 3
if __name__ == "__main__": N.write(CARS, FORMATION, sys.argv[1])
