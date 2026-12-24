"""JR East E231-500 (Yamanote Line, 11 cars), simplified low poly, on the E231 family's commuter cars (../e231-commuter), with its own front:
the green panel under the glass lies in the same opening, two separate lamp units, tabbed skirt. Measured on photos of three model sets
(cameras fitted): the front stands 0.30 m behind x = 0, as the doors are at the same places as on the other sets.
usage: python e231_500_set_lowpoly.py OUTDIR"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e231-commuter"))
import e231_commuter as C
from e231_commuter import MAT, A, S

MAT["shell"] = dict(c=(236, 238, 240), metal=0.0, rough=0.42)      # painted white
MAT["green"] = dict(c=(108, 178, 50), metal=0.0, rough=0.5)        # Yamanote green
SEAM = 1.84                                                        # the glass ends here, the green panel begins
def opening():
    """Outline of the glass and the green panel under it, anticlockwise from the lower left corner."""
    T = [p for p in S.GL if p[1] > 2.2]; y0 = max(p[0] for p in S.GL); z0, r = 1.475, 0.075; h = [(y0 - r + r * np.cos(a), z0 + r + r * np.sin(a)) for a in np.radians([-90, -60, -30, 0])] + [(y0, SEAM)]
    return h + T + [(-y, z) for y, z in h[::-1]]
GL = opening()
LAMP = [(0.525, 1.17), (1.235, 1.17), (1.262, 1.195), (1.262, 1.40), (0.71, 1.40), (0.645, 1.38), (0.585, 1.32)]      # one lamp unit: square outside, round inner top corner
UNITS = [[(s * y, z) for y, z in (LAMP if s > 0 else LAMP[::-1])] for s in (-1, 1)]

def cab(M, lights):
    S.shell(M, (), glass=GL, lamp_band=UNITS, across=True)
    C.glazing(M, dest=(-0.42, 0.42, 3.05, 3.27), number=(0.70, 1.13, 3.08, 3.25), panel=2.05, gl=GL, lower=(SEAM, "green"), wipers=((0.78, 2.13, 0.10, 2.02), (-0.02, 2.13, -0.70, 2.02)))
    f = lambda u, v: A(S.xf(v) + 0.03, u, v)
    for h, s in zip(UNITS, (-1, 1)):
        M.ring_wall("black", [A(S.xf(v), u, v) for u, v in h], [f(u, v) for u, v in h]); H = []
        for (y0, y1), m in (((0.865, 1.03), "head" if lights == "head" else "headoff"), ((0.655, 0.795), "tail" if lights == "tail" else "tailoff")):
            q = C.rrect(*sorted((s * y0, s * y1)), 1.215, 1.35, 0.03, 2); H.append(q); M.fan(m, [f(u, v) for u, v in q])
        M.holes("black", h, H, f)
    C.tab_skirt(M, tab=(0.49, 0.77, 0.72), wing=0.53, notch=((0.49, 0.44), (0.45, 0.40)))
    B = C.Mesh(); S.brackets(B, top=0.50); S.coupler(M, box=False)
    for m, t in B.t.items():                       # the posts beside the coupler are white too
        for q in t: M.t["white" if m == "dark" and min(p[1] for p in q) * max(p[1] for p in q) > 0.5 and min(p[2] for p in q) >= 0.39 else m].append(q)
SET = C.Set(stripes=[(1.325, 1.72, "green")], top=[(2.98, 3.18, "green")], front=[], front_side=[], front_x=0.30, cab=cab, aerials=((1.00, 0.38), (1.10, -0.68)), crew=(1.33, "green"), crew_win=(2.03, 2.75),
            cab_plates=(5.34, 15.07), mid_plates=(4.97, 15.04))

CARS = {   # type: (kind, ctype, pantograph, lights)
    "kuha_e231_500": ("cab", "Tc", False, "head"), "kuha_e230_500": ("cab", "Tc", False, "tail"),
    "moha_e231_500": ("mid", "M", True, None), "moha_e230_500": ("mid", "Mp", False, None), "saha_e231_500": ("mid", "T", False, None)}
ORDER = ["kuha_e231_500", "saha_e231_500", "moha_e231_500", "moha_e230_500", "saha_e231_500", "moha_e231_500", "moha_e230_500", "saha_e231_500", "moha_e231_500", "moha_e230_500", "kuha_e230_500"]
FORMATION = [(f"car{i:02d}_{t}", t, i == len(ORDER)) for i, t in enumerate(ORDER, 1)]
if __name__ == "__main__": C.build_set(SET, CARS, FORMATION, sys.argv[1])
