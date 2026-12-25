"""JR East 209-2100 (Boso area: Uchibo, Sotobo, Narita, Sobu and Kashima lines; converted from Keihin-Tohoku 209-0
cars), simplified low poly, 6-car set -> one .glb per car plus formation.json.   usage: python e209_2100_lowpoly.py OUTDIR

Built on ../209-narrow (white 209-0 front, lozenge pantograph) and the E231-800's straight-sided body. Its own parts:
- Boso livery: yellow over blue under the windows, a blue line over a yellow band along the top of the sides;
- a large window between each pair of doors, one fixed and two split into a fixed third and an opening part with a bar;
- three displays behind the windscreen, a white skirt with a deep opening, and a black joint behind the white front.
x = 0 is the front of the car; car 1 (KuHa 208-2100, Chiba end) leads the set."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "209-narrow"))
import e209_narrow as N
from e209_narrow import G, T, MAT, A
from lowpoly_kit import END0, END1

MAT.update({"byellow": dict(c=(238, 198, 22), metal=0.0, rough=0.45), "bblue": dict(c=(38, 82, 178), metal=0.0, rough=0.45),      # Boso yellow and blue
            "toilet": dict(c=(222, 222, 216), metal=0.0, rough=0.5),
            "seat": dict(c=(46, 140, 150), metal=0.0, rough=0.85)})      # teal seats, seen through the windows
G.WIN = (1.91, 2.88)
G.BANDS[:] = [(1.51, 1.62, "bblue"), (1.62, 1.82, "byellow")]
G.TOP[:] = [(3.08, 3.21, "byellow"), (3.21, 3.26, "bblue")]
N.BAND = ((1.57, 1.725, "bblue"), (1.725, 1.86, "byellow"))
N.HAS_EXTRA, N.SEAM = True, 0.05
G.CREW = CREW = 1.00
D = [2.66, 7.55, 12.45, 17.34]
G.CAB_DOORS, G.MID_DOORS = D, D
G.MID_WINS = {(END0, 1.96): [(0.46, 1.26, None)], (3.36, 6.85): [(4.06, 6.14, None)], (8.25, 11.75): [N.split_window(8.95, 11.03, 2 / 3, -1)],
              (13.15, 16.64): [N.split_window(13.84, 15.92, 2 / 3, -1)], (18.04, END1): [(18.74, 19.54, None)]}
G.CAB_WINS = {(CREW + 0.35, 1.96): [], (3.36, 6.85): [(4.06, 6.14, None)], (8.25, 11.75): [N.split_window(8.95, 11.03, 1 / 3, 1)],
              (13.15, 16.64): [N.split_window(13.84, 15.92, 1 / 3, 1)], (18.04, END1): [(18.74, 19.54, None)]}
SKIRT = [(-1.08, 0.17), (1.08, 0.17), (1.30, 0.375), (1.30, 0.74), (0.865, 0.74), (0.865, 0.59), (0.715, 0.59), (0.445, 0.31),
         (-0.445, 0.31), (-0.715, 0.59), (-0.865, 0.59), (-0.865, 0.74), (-1.30, 0.74), (-1.30, 0.375)]
def under_front(M):
    T.coupler(M, z=0.80, x0=-0.06, box=True); T.skirt(M, "white", SKIRT, taper=0.95)
    T.posts(M, y_in=0.90, y_out=1.255, top=0.62, x=(0.30, 0.40), mat="white", foot=0.42)
    for s in (-1, 1): M.bar("white", (0.19, s * 0.42, 0.26), (0.46, s * 0.30, 0.55), 0.07, 0.03)      # braces behind the opening
N.under_front = under_front

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_208_2100": ("cab", "Tc", False, "head"), "moha_208_2100": ("mid", "Mp", False, None),
    "moha_209_2100": ("mid", "M", True, None), "kuha_209_2100": ("cab", "Tc", False, "tail")}
CARS[2, "moha_208_2100"] = ("mid", "MpT", False, None, 1)        # car 2 has the toilet, at the car 1 end
N.UNDER["MpT"] = [(0.92, 1.56, 0.50, "equip2"), (5.19, 7.26, 0.32, "equip"), (7.26, 8.66, 0.34, "equip2"), (8.66, 9.20, 0.46, "equip"), (9.30, 10.95, "tank"), (12.00, 13.74, 0.36, "equip2")]
# car 1 KuHa 208-2100 at the Chiba end, car 6 KuHa 209-2100, turned round; pantographs on cars 3 and 5, at their car 1 end
FORMATION = ["kuha_208_2100", "moha_208_2100", "moha_209_2100", "moha_208_2100", "moha_209_2100", "kuha_209_2100"]
G.PANTO_X = 3.40
if __name__ == "__main__": N.write(CARS, FORMATION, sys.argv[1])
