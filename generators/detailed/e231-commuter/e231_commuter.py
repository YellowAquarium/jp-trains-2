"""Commuter cars of the E231 family: E231-0, E231-500 and 209-500. Body, doors and roof parts shared; each set gives its
stripes, front and formation in a Set and calls build_set.
Built on the E231-1000 generator (copy beside this file: side wall, roof edge, displays, cab shell with the open skirt gap) and
the texture kit (../texkit: air conditioner, aerials, gangway frame). x = 0 is the front of the car, y to the driver's left, z up."""
import sys, os, json
from dataclasses import dataclass, field
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", d) for d in ("e231-commuter", "texkit")]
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
    crew: object = None                                # crew(M, s): paint on the crew door
    crew_win: tuple = (2.03, 2.83)
    cab_plates: list = field(default_factory=list)     # speaker plates in the top band
    mid_plates: list = field(default_factory=list)
    aerials: tuple = ((1.45, 0.38), (1.50, -0.68))
    panto_x: float = 17.26
    cab_vents: tuple = (); mid_vents: tuple = ()     # roof ventilators, x of the middle
    extras: object = None                              # extras(M, s): instead of the side display

def _side(M, c, s, doors, wins, plates):
    for d in doors: G.pdoor(M, s, d)
    for (a, b), w in sorted(wins.items()): G.side_panel(M, s, a, b, w, plates=plates)
    (c.extras or G.side_extras)(M, s)

def _under(M, ctype, x0):
    L.under(M, ctype, x0)

def cab_car(c, ctype, lights):
    G.BANDS, G.STRIPES, G.TOP = c.stripes, c.front, c.top; M = Mesh(); XN = S.XN; CH, CJ = 0.30, 0.05
    for s in (-1, 1):
        G.BANDS = c.front; G.side_panel(M, s, XN, CREW - CH - CJ, []); G.BANDS = c.stripes
        G.pdoor(M, s, CREW, half=CH, jamb=CJ, single=True, opens=False, leaf_win=c.crew_win)
        if c.crew: c.crew(M, s)
        M.box("dark", CREW - 0.30, CREW + 0.30, s * 1.22, s * 1.40, 0.72, 0.76)      # step under the crew door
        for x in (CREW - 0.26, CREW + 0.26): M.quad("dark", A(x - 0.03, s * 1.27, 0.74), A(x + 0.03, s * 1.27, 0.74), A(x + 0.03, s * 1.27, ZB + 0.01), A(x - 0.03, s * 1.27, ZB + 0.01))
        _side(M, c, s, CAB_DOORS, CAB_WINS, c.cab_plates); K.shoulder_strip(M, 1.38, END1 - 0.05, s, HALF)
        for z0, z1 in ((1.30, 1.90), (2.90, 3.12)): M.quad("lining", A(0.12, s * (FLAT - 0.07), z0), A(XN, s * (FLAT - 0.07), z0), A(XN, s * (FLAT - 0.07), z1), A(0.12, s * (FLAT - 0.07), z1))
    for a, b in ((XN, 1.43), (1.43, END1)):            # in two lengths, because the cab narrows from 1.43 m forwards
        G.roof_edge(M, a, b, c.cab_plates); M.quad("dark", A(a, -YB, ZB), A(b, -YB, ZB), A(b, YB, ZB), A(a, YB, ZB))
    end_wall(M, END1, 1)
    G.interior(M, XP + 0.02, CAB_DOORS, {k: v for k, v in CAB_WINS.items()}, True)
    c.cab(M, lights); G.B.cab_interior(M, XP); _under(M, ctype, 0.6)
    K.ac_unit(M, 8.70, 12.87, HALF, height=0.395); K.post_aerials(M, HALF, *c.aerials); K.gangway_frame(M, END1, 1)
    for x in c.cab_vents: K.vent(M, x, HALF, w=0.30, l=0.62, h=0.14)
    M.mapped(lambda p: A(p[0], p[1] * S.taper(p[0]), p[2])); return M

def mid_car(c, ctype, pant):
    G.BANDS, G.TOP = c.stripes, c.top; M = Mesh()
    for s in (-1, 1): _side(M, c, s, MID_DOORS, MID_WINS, c.mid_plates); K.shoulder_strip(M, END0 + 0.05, END1 - 0.05, s, HALF, lead=0)
    G.roof_edge(M, END0, END1, c.mid_plates)
    M.quad("dark", A(END0, -YB, ZB), A(END1, -YB, ZB), A(END1, YB, ZB), A(END0, YB, ZB))
    end_wall(M, END1, 1); end_wall(M, END0, -1); G.interior(M, END0 + 0.02, MID_DOORS, MID_WINS, False)
    _under(M, ctype, 0.4); K.ac_unit(M, 7.13, 11.30, HALF, height=0.395); K.gangway_frame(M, END1, 1); K.gangway_frame(M, END0, -1)
    for x in c.mid_vents: K.vent(M, x, HALF, w=0.30, l=0.62, h=0.14)
    if pant: panto(M, c.panto_x, head_dx=-0.42)
    return M

def glazing(M, dest, number, panel=2.14, wipers=((0.66, 2.29, -0.22, 2.04), (-0.08, 2.23, -0.96, 2.03))):
    """Dark glass over the whole opening, the panel under the windscreen, the two displays right in front of it,
    wipers (y, z of the tip, then of the pivot)."""
    D = S.GLASS_IN; g = lambda u, v, e: A(S.xf(v) + D + e, u, v)
    M.holes("cabgl", S.GL, [], lambda u, v: g(u, v, 0)); M.holes("black", clipz(S.GL, zmax=panel), [], lambda u, v: g(u, v, 0.05)); M.holes("black", clipz(S.GL, zmin=3.09), [], lambda u, v: g(u, v, 0.05))
    for d in (dest, number): M.fan("led_o", [g(u, v, -0.016) for u, v in rect(*d)])
    for a, b, u, v in wipers: M.bar("dark", g(a, b, -0.012), g(u, v, -0.012), 0.03, 0.02)

def lamp_band(M, LB, head, tail, lights, depth=0.03):
    """Black band set in a little; head and tail: (y0, y1, z0, z1, corner radius) on one side, mirrored to the other. Lamps lie in the band's own surface."""
    f = lambda u, v: A(S.xf(v) + depth, u, v); M.ring_wall("black", [A(S.xf(v), u, v) for u, v in LB], [f(u, v) for u, v in LB]); H = []
    for (y0, y1, z0, z1, r), m in ((head, "head" if lights == "head" else "headoff"), (tail, "tail" if lights == "tail" else "tailoff")):
        for s in (-1, 1): q = rrect(*sorted((s * y0, s * y1)), z0, z1, r, 2); H.append(q); M.fan(m, [f(u, v) for u, v in q])
    M.holes("black", LB, H, f)

def build_set(c, cars, formation, out, gaps={}):
    """cars: {name: (kind, ctype, pantograph, lights)}; formation: [(file name, car, turned round)]"""
    os.makedirs(out, exist_ok=True); man = []; done = set()
    for fn, t, flip in formation:
        kind, ctype, pt, lights = cars[t]; man.append(dict(file=fn, flip=flip, gap=gaps.get(len(man), 0.0)))
        if fn in done: continue
        done.add(fn); print(fn, write_glb(cab_car(c, ctype, lights) if kind == "cab" else mid_car(c, ctype, pt), f"{out}/{fn}.glb", fn), "tris")
    json.dump(man, open(f"{out}/formation.json", "w"), indent=1)
