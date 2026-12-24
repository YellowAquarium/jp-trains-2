"""Side walls, doors, roof edges and interiors for the wide four-door sets whose window band and roof edge differ from the E231-1000's
(E531, E233, E235). Load the body first (body.load), then
    T = commuter.Train(win=(1.96, 2.95), bands=[(1.42, 1.82, "blue")], cant=[(3.137, 3.297, "blue")], door_top=3.05, leaf_win=(1.965, 2.95), leaf_r=0.10)"""
import numpy as np
import lowpoly_kit as L
from lowpoly_kit import A, rect, rrect, HALF, FLAT, LIN, DI, END0, END1, YB, ZB, side_strip, uncut
import e231_1000_lowpoly as G
WALLTOP = HALF[3][1]          # top of the upright side wall

class Train:
    def __init__(s, win, bands, cant=(), door_top=2.95, leaf_win=(1.88, 2.87), leaf_r=None, jamb=0.05, roof_from=None, wall="stain"):
        s.win, s.bands, s.cant, s.door_top, s.leaf_win, s.leaf_r, s.jamb, s.wall = win, list(bands), list(cant), door_top, leaf_win, leaf_r, jamb, wall; s.roof_from = roof_from or WALLTOP + 0.09
        G.WIN = L.WIN = win; s.lo, s.hi = min([b[0] for b in s.bands] or [1.4]) - 0.04, min(max([b[1] for b in s.bands] or [1.7]) + 0.05, win[0] - 0.005)
    def panel(s, M, k, a, b, wins, end=END1):
        """side wall between two doorways on side k"""
        L.panel(M, k, a, b, wins, s.win, mat=s.wall, bands=s.bands)
        y = k * (FLAT - 0.07); u, v = max(a - 0.06, END0 + 0.02), min(b + 0.06, end - 0.02); M.quad("lining", A(u, y, s.lo), A(v, y, s.lo), A(v, y, s.hi), A(u, y, s.hi))      # inside, so the band can't be seen through a window
    def door(s, M, k, d, **kw):
        q = dict(z1=s.door_top, leaf_win=s.leaf_win, win_r=s.leaf_r, jamb=s.jamb); q.update(kw); L.door(M, k, d, **q)
    def crew_door(s, M, k, d, half, window, jamb=0.05, rails=True, steps=True, **kw):
        s.door(M, k, d, half=half, jamb=jamb, single=True, opens=False, wins=[window[:2]], leaf_win=window[2:], **kw)
        if rails:
            for x in (d - half - jamb * 0.5, d + half + jamb * 0.5):
                y = k * (FLAT + 0.035); M.box("rail", x - .012, x + .012, y - .012, y + .012, 1.25, 2.72)
                for z in (1.27, 2.68): M.box("rail", x - .012, x + .012, k * (FLAT - (.045 if z < 1.5 else .002)), k * (FLAT + 0.024), z, z + .024)
        if steps:
            M.box("dark", d - .27, d + .27, k * 1.22, k * 1.40, .74, .78)
            for x in (d - .23, d + .23): M.quad("dark", A(x - .03, k * 1.27, .76), A(x + .03, k * 1.27, .76), A(x + .03, k * 1.27, ZB + .01), A(x - .03, k * 1.27, ZB + .01))
    def cantrail(s, M, k, x0, x1, gaps=()):
        """the wall between the doorways' top and the roof edge, with the upper band and its gaps [(x0, x1)]"""
        y = k * FLAT; q = lambda m, a, b, u, v: M.quad(m, A(a, y, u), A(b, y, u), A(b, y, v), A(a, y, v)); g = sorted((max(a, x0), min(b, x1)) for a, b in gaps if b > x0 and a < x1)
        for u, v in uncut(3.10, WALLTOP, s.cant): q(s.wall, x0, x1, u, v)
        for u, v, m in s.cant:
            for a, b in zip([x0] + [b for _, b in g], [a for a, _ in g] + [x1]): q(m, a, b, u, v)
            for a, b in g: q(s.wall, a, b, u, v)
        y = k * (FLAT - 0.07); a, b = x0 + 0.02, x1 - 0.02; z = s.door_top + 0.01; M.quad("lining", A(a, y, z), A(b, y, z), A(b, y, WALLTOP), A(a, y, WALLTOP))      # starts above the door leaves, which stand only 1 cm in front of it
    def display(s, M, k, x0, x1, z0, z1, frame=0.045):
        """side destination display"""
        y = k * (FLAT + 0.012); D = list(rect(x0 + frame, x1 - frame, z0 + frame * .5, z1 - frame * .5)); M.holes("black", list(rect(x0, x1, z0, z1)), [D], lambda u, v: A(u, y, v)); M.fan("led_o", [A(u, y, v) for u, v in D])
    def lamp(s, M, k, x, z, r=0.032, mat="sidelamp"):
        """door lamp on the upper band"""
        M.prism(mat, "y", x, z, r, k * (FLAT - 0.01), k * (FLAT + 0.024), n=8)
    def roof(s, M, x0, x1): L.roof_strip(M, x0, x1, side_mat=s.wall, zroof=s.roof_from - 1e-4)
    def floor_plate(s, M, x0, x1): M.quad("dark", A(x0, -YB, ZB), A(x1, -YB, ZB), A(x1, YB, ZB), A(x0, YB, ZB))
    def interior(s, M, x0, x1, doors, wins, cab, semi=False, toilet=0):
        """toilet: 0 none, else the side (-1, 1) it stands on behind the last door"""
        L.shell_interior(M, x0, x1, doors, gang0=not cab); wl = [(w[0], w[1]) + (tuple(w[3:5]) if len(w) > 3 else s.win) for ws in wins.values() for w in ws]
        for k in (-1, 1):
            L.lining(M, k, x0, x1, doors, wl)
            for (a, b), _ in sorted(wins.items()):
                a2, b2 = max(a, x0) + 0.10, min(b, x1) - 0.10
                if b2 - a2 < 0.6 or (toilet and a > doors[-1]): continue
                G.seats(M, k, a2, b2, doors, semi, any(abs(a - (d + 0.70)) < 0.1 for d in doors) and any(abs(b - (d - 0.70)) < 0.1 for d in doors))
        if toilet: M.box("toilet", doors[-1] + 0.88, x1 - 0.12, *sorted((toilet * 1.30, toilet * 0.05)), L.FLOOR, 3.0)
MATS = {"rail": dict(c=(222, 225, 228), metal=0.3, rough=0.3)}
