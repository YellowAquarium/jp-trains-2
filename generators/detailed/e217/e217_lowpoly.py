"""JR East E217 (Yokosuka and Sobu Rapid lines, renewed sets), simplified low poly, 15-car set (4-car add-on set and 11-car basic
set) -> one .glb per car plus formation.json.   usage: python e217_lowpoly.py OUTDIR [car names ...]

The E217 is the E231's predecessor with the same 2.95 m body, four double doors a side and double-deck Green cars, so sides, doors,
interior and Green cars come from the E231-1000 generator (../e231-1000). Its own parts: the curved cab (e217_cab.py), blue and
cream stripes, a shorter air conditioner, one square ventilator a car and the pantograph further in.
No JR mark and no E217 logo, as on the other sets."""
import sys, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("e231-1000", "texkit")]
import e231_1000_lowpoly as G
import e217_cab as C
import lowpoly_kit as L
from lowpoly_kit import MAT, Mesh, A, rect, rrect, HALF, FLAT, LIN, DI, END0, END1, YB, ZB, side_strip, end_wall, panto, write_glb, uncut
S, K = G.S, G.K
MAT.update({"blue": dict(c=(16, 72, 196), metal=0.0, rough=0.42), "cream": dict(c=(240, 228, 196), metal=0.0, rough=0.45)})      # Yokosuka blue and cream, as on the E235-1000
G.BANDS = G.STRIPES = C.STR
G.TOP = TOP = [(3.01, 3.09, "cream"), (3.09, 3.18, "blue")]
G.MIDSTRIPES = [(1.945, 2.16, "blue"), (2.16, 2.51, "cream"), (2.51, 2.585, "blue")]      # Green cars, between the decks (photo of a SaRo E216, camera fitted)
CREW, CH, CJ, XP, D = G.CREW, G.CREW_HALF, G.CREW_JAMB, G.XP, G.CAB_DOORS
UNIT = {"cab": (8.70, 12.04), "mid": (7.96, 11.30)}      # model side photo; side drawing of the related MoHa 209-2100
P = 16.60

def split(x0, x1, k):
    """a window with its pane bar at 1: about a third, 2: about two thirds of its width; 2 or 4 mm of extra width tell the picture"""
    w = round(x1 - x0, 2) + 0.002 * k; c = (x0 + x1) / 2; return (c - w / 2, c + w / 2, 0.32 if k == 1 else 0.69)
def soft(corners, n=3):
    """outline with rounded corners: [(x, z, radius)] -> points"""
    out = []; N = len(corners)
    for i, (x, z, r) in enumerate(corners):
        p = np.array((x, z)); a, b = (np.array(corners[k % N][:2]) - p for k in (i - 1, i + 1)); a /= np.hypot(*a); b /= np.hypot(*b)
        h = np.arccos(np.clip(a @ b, -1, 1)) / 2; d = r / np.tan(h); c = p + (a + b) / np.hypot(*(a + b)) * r / np.sin(h); u, v = p + a * d - c, p + b * d - c; w = np.pi - 2 * h
        out += [tuple(c + (u * np.sin((1 - t) * w) + v * np.sin(t * w)) / np.sin(w)) for t in np.linspace(0, 1, n + 1)]
    return out
CABWIN = soft([(0.565, 2.40, .07), (1.295, 2.40, .075), (1.295, 2.985, .075), (0.665, 2.985, .09)])      # its front edge slants (side photo: 0.57 to 1.30 m, 2.40 to 2.99 m)

def cab_side(M, s, a, b):
    """side wall between cheek and crew door, with the cab window; the stripes above start at the cap's joint"""
    y = s * FLAT
    for u, v in uncut(ZB, 1.55, C.STR): side_strip(M, "stain", s, a, b, u, v)
    for z0, z1 in uncut(1.55, TOP[0][0], C.STR): M.holes("stain", [(a, z0), (b, z0), (b, z1), (a, z1)], [CABWIN] if z1 > 2.5 else [], lambda u, v: A(u, y, v))
    M.quad("stain", A(a, y, TOP[0][0]), A(C.XTOP, y, TOP[0][0]), A(C.XTOP, y, 3.10), A(a, y, 3.10))
    for z0, z1, m in C.STR: side_strip(M, m, s, a, b, z0, z1)
    M.ring_wall("reveal", [A(u, y, v) for u, v in CABWIN], [A(u, s * LIN, v) for u, v in CABWIN]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in CABWIN])
    G.cantrail(M, s, C.XTOP, b); y = s * (FLAT - 0.07)
    for z0, z1 in ((1.36, 1.82), (2.93, 3.12)): M.quad("lining", A(a + .02, y, z0), A(b + .06, y, z0), A(b + .06, y, z1), A(a + .02, y, z1))

def cab_car(lights, semi, toilet):
    M = Mesh(); REAR = [(18.86, 19.58, None)]; rear = [] if toilet else REAR
    wins = {(CREW + CH + CJ, D[0] - .70): [], (D[0] + .70, D[1] - .70): [(5.29, 6.04, None)], (D[1] + .70, D[2] - .70): [split(8.96, 11.01, 2)],
            (D[2] + .70, D[3] - .70): [split(13.93, 15.98, 1)], (D[3] + .70, END1): rear}
    for s in (-1, 1):
        cab_side(M, s, C.XS, CREW - CH - CJ)
        G.pdoor(M, s, CREW, half=CH, jamb=CJ, single=True, opens=False, leaf_win=(2.05, 2.87))
        M.box("dark", CREW - .30, CREW + .30, s * 1.22, s * 1.40, .74, .78)                  # crew door step, on two hangers
        for x in (CREW - .26, CREW + .26): M.quad("dark", A(x - .03, s * 1.27, .76), A(x + .03, s * 1.27, .76), A(x + .03, s * 1.27, ZB + .01), A(x - .03, s * 1.27, ZB + .01))
        for d in D: G.pdoor(M, s, d)
        for (a, b), w in sorted(wins.items()): G.side_panel(M, s, a, b, REAR if toilet and a > 18 and s > 0 else w)      # the toilet side has no window at the rear end
        G.side_extras(M, s); K.shoulder_strip(M, 2.30, END1 - .05, s, HALF)
    for a, b in ((C.XTOP, 1.43), (1.43, END1)): G.roof_edge(M, a, b, ())
    for a, b in ((C.XS, 1.43), (1.43, END1)): M.quad("dark", A(a, -YB, ZB), A(b, -YB, ZB), A(b, YB, ZB), A(a, YB, ZB))
    end_wall(M, END1, 1)
    iw = {k: v for k, v in wins.items() if k[0] > 2.0}
    if toilet: iw[(D[3] + .70, END1)] = REAR
    G.interior(M, XP + .02, D, iw, True, semi, toilet)
    underfloor(M, "Tc", False); K.ac_unit(M, *UNIT["cab"], HALF, height=.395); K.mushroom(M, 17.72, HALF); K.gangway_frame(M, END1, 1); K.post_aerials(M, HALF, (1.88, .62), (1.88, -.56))
    M.mapped(lambda p: A(p[0], p[1] * C.taper(p[0]), p[2]))
    F = Mesh(); C.front(F, lights); C.under_front(F, lights); C.interior(F, XP)          # already in final measures
    for m, t in F.t.items(): M.t[m] += t
    return M

# boxes under the floor: cab cars from the model side photo, the others from the E231's side drawing
UNDER = {**G.UNDER, "Tc": [(6.77, 7.21, .32, "equip2"), (7.36, 9.55, .27, "equip"), (9.86, 11.70, .25, "equip"), (12.04, 13.65, .38, "equip2")]}
def underfloor(M, ctype, motored): G.underfloor(M, UNDER[ctype], .6, motored)

WINS = {(END0, 1.83): [(.36, 1.09, None)], (3.23, 6.81): [split(3.995, 6.045, 1)], (8.21, 11.79): [split(8.975, 11.025, 1)], (13.19, 16.77): [split(13.955, 16.005, 2)], (18.17, END1): [(18.91, 19.64, None)]}
def mid(ctype, pant=False, semi=False):
    M = Mesh()
    for s in (-1, 1):
        for d in G.MID_DOORS: G.pdoor(M, s, d)
        for (a, b), w in sorted(WINS.items()): G.side_panel(M, s, a, b, w)
        G.side_extras(M, s); K.shoulder_strip(M, END0 + .05, END1 - .05, s, HALF, lead=0)
    G.roof_edge(M, END0, END1, ()); M.quad("dark", A(END0, -YB, ZB), A(END1, -YB, ZB), A(END1, YB, ZB), A(END0, YB, ZB))
    end_wall(M, END1, 1); end_wall(M, END0, -1); G.interior(M, END0 + .02, G.MID_DOORS, WINS, False, semi)
    underfloor(M, ctype, ctype != "T"); K.ac_unit(M, *UNIT["mid"], HALF, height=.395); K.mushroom(M, 2.51, HALF); K.gangway_frame(M, END1, 1); K.gangway_frame(M, END0, -1)
    if pant: panto(M, P, head_dx=-.42)
    return M

green = G.build_green
def tidy(M):
    for t in [M.t] + [p["t"] for p in M.parts.values()]:
        for m in t: t[m] = [q for q in t[m] if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-8]
    return M

# front to rear: the 4-car add-on set leads (Tokyo / Chiba end), then the 11-car basic set with car 1 at the Kurihama
# end. Add-on cars show 増1 to 増4 (file names car_p1 to car_p4), as on the E235-1000.
FORMATION = [
    ("car_p4_kuha_e217_2000", lambda: cab_car("head", False, False), False), ("car_p3_moha_e217_2000", lambda: mid("M", True), False),
    ("car_p2_moha_e216_2000", lambda: mid("Mp"), False), ("car_p1_kuha_e216_2000", lambda: cab_car("off", False, True), True),
    ("car11_kuha_e217_0", lambda: cab_car("off", True, True), False), ("car10_saha_e217_0", lambda: mid("T", False, True), False),
    ("car09_moha_e217_0", lambda: mid("M", True, True), False), ("car08_moha_e216_1000", lambda: mid("Mp"), False),
    ("car07_saha_e217_2000", lambda: mid("T"), False), ("car06_saha_e217_2000", lambda: mid("T"), False),
    ("car05_saro_e217_0", lambda: green(G.END_2, G.FAR_3, True, [(0.45, 1.35, 0.17, "equip"), (18.55, 19.25, 0.23, "equip2")], 19.64), False),
    ("car04_saro_e216_0", lambda: green(G.END_3, G.FAR_2S, False, [(18.55, 19.25, 0.23, "equip2")], 0.36), False),
    ("car03_moha_e217_2000", lambda: mid("M", True), False), ("car02_moha_e216_2000", lambda: mid("Mp"), False),
    ("car01_kuha_e216_2000", lambda: cab_car("tail", False, True), True)]
CAB_GAP = 0.4    # between car 増1's and car 11's cab faces
if __name__ == "__main__":
    OUT, only, man = sys.argv[1], set(sys.argv[2:]), []; os.makedirs(OUT, exist_ok=True)
    for name, fn, flip in FORMATION:
        man.append(dict(file=name, flip=flip, gap=CAB_GAP if name.startswith("car11") else 0.0))
        if only and name not in only: continue
        print(name, write_glb(tidy(fn()), f"{OUT}/{name}.glb", name), "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
