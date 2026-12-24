"""Commuter cars of the E231 family: E231-0, E231-500 and 209-500. Body, doors and roof parts shared; each set gives its
stripes, front and formation in a Set and calls build_set.
Built on the E231-1000 generator (../e231-1000: side wall, roof edge, displays, cab shell with the open skirt gap) and
the texture kit (../texkit: air conditioner, aerials, gangway frame). x = 0 is the front of the car, y to the driver's left, z up."""
import sys, os, json
import numpy as np
from dataclasses import dataclass, field
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("e231-1000", "texkit")]
import e231_1000_lowpoly as G
import lowpoly_kit as L
from lowpoly_kit import MAT, Mesh, A, rect, rrect, clipz, HALF, FLAT, END0, END1, side_strip, end_wall, panto, write_glb, YB, ZB
S, K = G.S, G.K

CREW = 1.12                                            # crew door, right behind the front; no cab side window
CAB_DOORS, MID_DOORS = [3.10, 7.47, 12.53, 17.57], [2.43, 7.47, 12.53, 17.57]
CAB_WINS = {(1.47, 2.40): [], (3.80, 6.77): [(4.57, 5.99, None)], (8.17, 11.83): [(8.95, 10.99, 0.38)],
            (13.23, 16.87): [(14.0, 16.05, 0.38)], (18.27, END1): [(19.07, 19.72, None)]}
MID_WINS = {(END0, 1.73): [(0.30, 0.93, None)], (3.13, 6.77): [(3.89, 5.99, 0.38)], (8.17, 11.83): [(8.95, 10.99, 0.38)],
            (13.23, 16.87): [(14.0, 16.11, 0.38)], (18.27, END1): [(19.07, 19.70, None)]}
XP = 1.52                                              # back wall of the cab

@dataclass
class Set:
    stripes: list                                      # below the windows: (z0, z1, material)
    top: list                                          # above the windows; ends at 3.18, where the roof starts
    front: list                                        # stripes on the cab front, round the corners to the crew door
    cab: object                                        # cab(M, lights): everything on the front
    crew: tuple = ()                                   # paint on the crew door's leaf: (z, material), from z up to its head
    crew_win: tuple = (2.03, 2.83)
    cab_plates: list = field(default_factory=list)     # speaker plates in the top band
    mid_plates: list = field(default_factory=list)
    aerials: tuple = ((1.45, 0.38), (1.50, -0.68))
    panto_x: float = 17.26
    cab_vents: tuple = (); mid_vents: tuple = ()     # roof ventilators, x of the middle
    front_x: float = 0.0                               # how far behind x = 0 the front stands
    front_side: object = None                          # stripes between the front and the crew door, if not those of the front
    extras: object = None                              # extras(M, s): instead of the side display

def _side(M, c, s, doors, wins, plates):
    for d in doors: G.pdoor(M, s, d)
    for (a, b), w in sorted(wins.items()): G.side_panel(M, s, a, b, w, plates=plates)
    (c.extras or G.side_extras)(M, s)

# Underfloor boxes measured on a side drawing of an E231-0 (measures only): (x0, x1, lower edge, material) or (x0, x1, "tank")
UNDER = {
    "Tc": [(6.90, 8.00, "tank"), (8.83, 9.50, 0.24, "equip2"), (9.86, 12.84, 0.24, "equip")],
    "M":  [(5.99, 7.90, 0.25, "equip"), (7.98, 8.72, "tank"), (9.12, 9.97, 0.16, "equip2"), (9.97, 11.68, 0.20, "equip"), (11.68, 12.87, 0.20, "equip2"), (12.87, 14.73, 0.36, "equip")],
    "Mp": [(5.46, 7.38, 0.24, "equip"), (7.45, 8.15, "tank"), (8.47, 9.95, 0.16, "equip2"), (10.55, 12.09, 0.27, "equip"), (12.09, 13.49, 0.27, "equip2")],
    "T":  [(5.86, 7.45, 0.23, "equip"), (9.33, 10.00, 0.23, "equip2"), (10.87, 11.96, "tank")]}

def paint(M, mat, first, z, new, back):
    """Gives the triangles of mat from number first on the material new where they lie above z; those that cross z are cut there.
    A plain copy stays behind, moved by back, so that the paint does not show inside."""
    old = M.t[mat][first:]; del M.t[mat][first:]
    for t in old:
        for m, k in ((mat, -1), (new, 1)):
            P = []; q = [(p, k * (p[2] - z)) for p in t]
            for (a, da), (b, db) in zip(q, q[1:] + q[:1]):
                if da >= 0: P.append(a)
                if da * db < -1e-12: P.append(a + (b - a) * da / (da - db))
            if len(P) > 2 and np.linalg.norm(sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1))) > 1e-7:
                M.fan(m, P)
                if m == new: M.fan(mat, [q + back for q in P])

def cab_car(c, ctype, lights):
    G.BANDS, G.STRIPES, G.TOP = c.stripes, c.front, c.top; M = Mesh(); dx = c.front_x; XN = S.XN + dx; crew = CREW + dx; CH, CJ = 0.30, 0.05
    wins = {(crew + CH + CJ if k[0] == 1.47 else k[0], k[1]): v for k, v in CAB_WINS.items()}; fs = c.front if c.front_side is None else c.front_side
    for s in (-1, 1):
        G.BANDS = fs; G.side_panel(M, s, XN, crew - CH - CJ, []); G.BANDS = c.stripes
        k = len(M.t["leaf"]); G.pdoor(M, s, crew, half=CH, jamb=CJ, single=True, opens=False, leaf_win=c.crew_win)
        if c.crew: paint(M, "leaf", k, *c.crew, A(0, -s * 0.015, 0))
        M.box("dark", crew - 0.30, crew + 0.30, s * 1.22, s * 1.40, 0.72, 0.76)      # step under the crew door
        for x in (crew - 0.26, crew + 0.26): M.quad("dark", A(x - 0.03, s * 1.27, 0.74), A(x + 0.03, s * 1.27, 0.74), A(x + 0.03, s * 1.27, ZB + 0.01), A(x - 0.03, s * 1.27, ZB + 0.01))
        _side(M, c, s, CAB_DOORS, wins, c.cab_plates); K.shoulder_strip(M, 1.38 + dx, END1 - 0.05, s, HALF)
        for z0, z1 in ((fs[0][0] - 0.02 if fs else 1.88, 1.90), (2.90, 3.12)): M.quad("lining", A(0.12 + dx, s * (FLAT - 0.07), z0), A(XN, s * (FLAT - 0.07), z0), A(XN, s * (FLAT - 0.07), z1), A(0.12 + dx, s * (FLAT - 0.07), z1))
    for a, b in ((XN, 1.43 + dx), (1.43 + dx, END1)):            # in two lengths, because the cab narrows from 1.43 m forwards
        G.roof_edge(M, a, b, c.cab_plates); M.quad("dark", A(a, -YB, ZB), A(b, -YB, ZB), A(b, YB, ZB), A(a, YB, ZB))
    end_wall(M, END1, 1)
    G.interior(M, XP + dx + 0.02, CAB_DOORS, wins, True)
    F = Mesh(); c.cab(F, lights); G.B.cab_interior(F, XP)
    for m, t in F.t.items(): M.t[m] += [tuple(p + A(dx, 0, 0) for p in q) for q in t]
    G.underfloor(M, UNDER[ctype], 0.6)
    K.ac_unit(M, 8.70, 12.27, HALF, height=0.395); K.post_aerials(M, HALF, *((x + dx, y) for x, y in c.aerials)); K.gangway_frame(M, END1, 1)
    for x in c.cab_vents: K.vent(M, x, HALF, w=0.30, l=0.62, h=0.14)
    M.mapped(lambda p: A(p[0], p[1] * S.taper(p[0] - dx), p[2])); return M

def mid_car(c, ctype, pant):
    G.BANDS, G.TOP = c.stripes, c.top; M = Mesh()
    for s in (-1, 1): _side(M, c, s, MID_DOORS, MID_WINS, c.mid_plates); K.shoulder_strip(M, END0 + 0.05, END1 - 0.05, s, HALF, lead=0)
    G.roof_edge(M, END0, END1, c.mid_plates)
    M.quad("dark", A(END0, -YB, ZB), A(END1, -YB, ZB), A(END1, YB, ZB), A(END0, YB, ZB))
    end_wall(M, END1, 1); end_wall(M, END0, -1); G.interior(M, END0 + 0.02, MID_DOORS, MID_WINS, False)
    G.underfloor(M, UNDER[ctype], motored=ctype != "T"); K.ac_unit(M, 7.72, 11.29, HALF, height=0.395); K.gangway_frame(M, END1, 1); K.gangway_frame(M, END0, -1)
    for x in c.mid_vents: K.vent(M, x, HALF, w=0.30, l=0.62, h=0.14)
    if pant: panto(M, c.panto_x, head_dx=-0.42)
    return M

def glazing(M, dest, number, panel=2.14, gl=None, lower=None, wipers=((0.66, 2.29, -0.22, 2.04), (-0.08, 2.23, -0.96, 2.03))):
    """Dark glass over the whole opening, the panel under the windscreen, the two displays right in front of it,
    wipers (y, z of the tip, then of the pivot). lower: (z, material) of a painted panel under the glass, in the same opening."""
    D = S.GLASS_IN; gl = gl or S.GL; g = lambda u, v, e: A(S.xf(v) + D + e, u, v)
    if lower: M.holes(lower[1], clipz(gl, zmax=lower[0]), [], lambda u, v: g(u, v, 0)); gl = clipz(gl, zmin=lower[0])
    M.holes("cabgl", gl, [], lambda u, v: g(u, v, 0)); M.holes("black", clipz(gl, zmax=panel), [], lambda u, v: g(u, v, 0.05)); M.holes("black", clipz(gl, zmin=3.09), [], lambda u, v: g(u, v, 0.05))
    for d in (dest, number): M.fan("led_o", [g(u, v, -0.016) for u, v in rect(*d)])
    for a, b, u, v in wipers: M.bar("dark", g(a, b, -0.012), g(u, v, -0.012), 0.03, 0.02)

def tab_skirt(M, tab=(0.48, 0.77, 0.69), wing=0.50, notch=((0.47, 0.36), (0.38, 0.22)), bottom=0.10, end=(0.97, 0.755), t=0.035, r=0.05, mat="white"):
    """Skirt with low wings and a taller tab on each side of the coupler. tab: (inner y, outer y, top); wing: top of the wings; notch: the two
    points of the cut-out's corner between the tabs; r: fillet where the tab meets the wing."""
    y0, y1, top = tab; (n, g), (k, f0) = notch; b, w, zc, X = bottom, wing, bottom + 0.22, 0.24; xc = end[1] + (end[0] - end[1]) * (zc - b) / (w - b); f = lambda y, z: (0.01 + 0.075 * abs(y), y, z)
    F = [[f(0, b), f(k, b), f(k, f0), f(0, f0)], [f(k, b), f(n, b), f(n, g), f(k, f0)], [f(n, b), f(y1, b), f(y1, w), f(y1, w + r), f(y1, top), f(n, top), f(n, g)],
         [f(y1, b), f(1.03, b), f(1.24, zc), f(1.24, w), f(y1 + r, w), f(y1, w)], [f(y1, w), f(y1 + r, w), f(y1, w + r)],
         [f(1.24, zc), (X, 1.36, zc), (X, 1.36, w), f(1.24, w)], [f(1.03, b), (X, 1.16, b), (X, 1.36, zc), f(1.24, zc)], [(X, 1.36, zc), (xc, 1.36, zc), (end[0], 1.36, w), (X, 1.36, w)], [(X, 1.16, b), (end[1], 1.16, b), (xc, 1.36, zc), (X, 1.36, zc)]]
    def inner(p):
        if p[0] >= X - 1e-9: return (p[0] + (0.012 if p[0] < X + 1e-9 else 0), p[1] - t, p[2] + (0.4 * t if p[2] < b + 1e-6 else 0))
        return (p[0] + t, p[1] * (1 - 0.6 * t * (p[1] > 1.0)), p[2])
    for s in (-1, 1): m = lambda p: (p[0], s * p[1], p[2]); S.plate(M, mat, [[m(p) for p in q] for q in F], lambda p: m(inner(m(p))))

def lamp_band(M, LB, head, tail, lights, depth=0.03):
    """Black band set in a little; head and tail: (y0, y1, z0, z1, corner radius) on one side, mirrored to the other. Lamps lie in the band's own surface."""
    f = lambda u, v: A(S.xf(v) + depth, u, v); M.ring_wall("black", [A(S.xf(v), u, v) for u, v in LB], [f(u, v) for u, v in LB]); H = []
    for (y0, y1, z0, z1, r), m in ((head, "head" if lights == "head" else "headoff"), (tail, "tail" if lights == "tail" else "tailoff")):
        for s in (-1, 1): q = rrect(*sorted((s * y0, s * y1)), z0, z1, r, 2); H.append(q); M.fan(m, [f(u, v) for u, v in q])
    M.holes("black", LB, H, f)

def tidy(M):
    """Takes out triangles without area (a point on the edge of a fan)."""
    for t in [M.t] + [p["t"] for p in M.parts.values()]:
        for m in t: t[m] = [q for q in t[m] if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-8]
    return M

def build_set(c, cars, formation, out, gaps={}):
    """cars: {name: (kind, ctype, pantograph, lights)}; formation: [(file name, car, turned round)]"""
    os.makedirs(out, exist_ok=True); man = []; done = set()
    for fn, t, flip in formation:
        kind, ctype, pt, lights = cars[t]; man.append(dict(file=fn, flip=flip, gap=gaps.get(len(man), 0.0)))
        if fn in done: continue
        done.add(fn); print(fn, write_glb(tidy(cab_car(c, ctype, lights) if kind == "cab" else mid_car(c, ctype, pt)), f"{out}/{fn}.glb", fn), "tris")
    json.dump(man, open(f"{out}/formation.json", "w"), indent=1)
