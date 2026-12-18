"""JR East E257-2000 series (Odoriko, 9-car NA set), simplified low poly.
Same style as the earlier JP Trains low poly sets (flat colour panels, see-through windows, a basic lit interior, blocky
running gear), and every passenger door leaf is its own node that can be opened (door_glb.py).

Layout, heights, the blue swoosh on the end cars, the window band, door positions and both cab fronts were measured off
the K.Y. Chung (Nanyue Express) drawing the user sent (45.9 px per metre both ways; the body comes out 2.94 m wide, the
real 2,946 mm). Formation (Japanese Wikipedia, E257系 2000番台), car 1 at the Izukyu-Shimoda end:
1 KuHa E256-2000 (streamlined cab), 2 MoHa E256-2100, 3 MoHa E257-2100, 4 SaRo E257-2000 (Green car), 5 SaHa E257-2000,
6 MoHa E257-3000, 7 MoHa E256-2000, 8 MoHa E257-2000, 9 KuHa E257-2100 (cab with the gangway door).

Units are metres, built Z up. Cab cars: the face at x = 0 on the centre line, body to x = 20.43, rear coupler to 20.68,
front coupler head 0.25 ahead of the face. Intermediate cars: x = 0 to 20.5 coupler to coupler, body 0.25 to 20.25.
Sides: R is +y in build coordinates, L is -y.
usage: python e257_2000_lowpoly.py OUTDIR"""
import sys, os, json
import numpy as np
from shapely.geometry import Polygon, box as sbox, MultiPolygon, GeometryCollection
from shapely.ops import unary_union
from lowpoly_kit import MAT, Mesh, A, rect, rrect, panto as kit_panto
from door_glb import write_car

MAT.update({
    "white":   dict(c=(240, 241, 238), metal=0.0, rough=0.42),
    "blue":    dict(c=(0, 122, 176), metal=0.0, rough=0.40),       # Odoriko blue, sampled off the drawing
    "band":    dict(c=(24, 24, 26), metal=0.1, rough=0.35),        # black window band
    "roof":    dict(c=(206, 208, 208), metal=0.1, rough=0.6),      # light grey roof top
    "nosep":   dict(c=(26, 27, 30), metal=0.15, rough=0.4),        # black cab face
    "glass":   dict(c=(46, 64, 58), metal=0.2, rough=0.05, alpha=0.45),
    "cabgl":   dict(c=(40, 50, 56), metal=0.3, rough=0.05, alpha=0.88),
    "display": dict(c=(40, 46, 44), metal=0.1, rough=0.3),
    "skirtb":  dict(c=(30, 30, 33), metal=0.1, rough=0.6),
    "coupler": dict(c=(70, 72, 76), metal=0.5, rough=0.45),
    "leaf":    dict(c=(236, 237, 234), metal=0.0, rough=0.42),     # white door leaves near the cab
    "leafb":   dict(c=(0, 122, 176), metal=0.0, rough=0.40),       # blue door leaves
    "doorln":  dict(c=(150, 152, 156), metal=0.2, rough=0.5),
    "seat":    dict(c=(70, 92, 130), metal=0.0, rough=0.85),       # seat colours approximate
    "seatg":   dict(c=(120, 84, 62), metal=0.0, rough=0.7),
    "seatbase": dict(c=(120, 122, 126), metal=0.3, rough=0.5),
    "floor":   dict(c=(128, 122, 114), metal=0.0, rough=0.85),
    "lining":  dict(c=(232, 230, 224), metal=0.0, rough=0.65),
    "ceiling": dict(c=(246, 245, 240), metal=0.0, rough=0.7),
    "antenna": dict(c=(226, 228, 230), metal=0.3, rough=0.4),
    "lampring": dict(c=(150, 154, 160), metal=0.7, rough=0.25),
})

# ---------------- body section ----------------
ZB, FLOOR = 0.92, 1.13
HALF = [(1.36, 0.92), (1.40, 0.98), (1.44, 1.04), (1.465, 1.09), (1.473, 1.12), (1.473, 3.00), (1.465, 3.08),
        (1.45, 3.15), (1.42, 3.22), (1.37, 3.29), (1.30, 3.35), (1.20, 3.40), (1.05, 3.43), (0.80, 3.45),
        (0.40, 3.46), (0.0, 3.46)]
FLAT, ZF0, ZF1, ZS, ZTOP = 1.473, 1.12, 3.00, 3.35, 3.46
PROF = [(-y, z) for y, z in HALF] + [(y, z) for y, z in reversed(HALF[:-1])]
SKZ = [z for _, z in HALF if z <= ZS + 1e-9]          # breakpoints of the side skin (each strip is one flat facet band)
def oy(z):
    zs = [z_ for _, z_ in HALF[:11]]; ys = [y for y, _ in HALF[:11]]
    return float(np.interp(z, zs, ys))

# livery heights (side view)
Z_W1, Z_B1, Z_K0, Z_K1, Z_B2 = 1.46, 1.76, 1.76, 2.72, 3.22      # white | blue 1.46-1.76 | black 1.76-2.72 | blue 2.72-3.22 | white
WZ = (1.81, 2.68)                  # window glass
DZ = (1.12, 2.92)                  # doorway
DW = 0.90                          # door width
DI = 0.05                          # door leaf set back from the outer skin
LIN = 1.37                         # inside face of the side wall
WTOP = 2.98                        # top of the inside wall
CEIL = [(LIN, WTOP), (1.20, 3.14), (0.80, 3.24), (0.0, 3.28)]
XSECT = [(-LIN, FLOOR)] + [(LIN, FLOOR)] + CEIL + [(-y, z) for y, z in reversed(CEIL[:-1])]
GW = 0.45
PX = 45.9                          # drawing pixels per metre

def pchip(x, xs, ys):
    """Monotone cubic interpolation through the measured points (no kinks at the points)."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    if x <= xs[0]: return float(ys[0])
    if x >= xs[-1]: return float(ys[-1])
    h = np.diff(xs); d = np.diff(ys) / h; n = len(xs); m = np.zeros(n)
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, n - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    i = int(np.searchsorted(xs, x) - 1); t = (x - xs[i]) / h[i]
    h00, h10, h01, h11 = 2*t**3 - 3*t**2 + 1, t**3 - 2*t**2 + t, -2*t**3 + 3*t**2, t**3 - t**2
    return float(h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1])

# ---------------- painted skin (shapely regions, cut into flat strips of the section) ----------------
def _polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, (MultiPolygon, GeometryCollection)): return [p for q in g.geoms for p in _polys(q)]
    return []

def emit(M, mat, g, fmap):
    for p in _polys(g):
        if p.area < 1e-7: continue
        outer = list(p.exterior.coords)[:-1]
        holes = [list(r.coords)[:-1] for r in p.interiors]
        M.holes(mat, outer, holes, fmap)

def skin(M, s, domain, paints, base="white"):
    """domain: (x, z) region of one side's skin (windows and doorways already cut out). paints: [(mat, geometry)],
    earlier ones win. Each colour region is cut into the strips between the section's corners, so every triangle lies
    on one flat facet of the body and the colour borders are the exact curves drawn in (x, z)."""
    rest = domain; parts = []
    for mat, g in paints:
        parts.append((mat, rest.intersection(g))); rest = rest.difference(g)
    parts.append((base, rest))
    for za, zb in zip(SKZ, SKZ[1:]):
        ya, yb = oy(za), oy(zb)
        strip = sbox(-5, za, 40, zb)
        fmap = lambda u, v, za=za, zb=zb, ya=ya, yb=yb: A(u, s * (ya + (yb - ya) * (v - za) / (zb - za)), v)
        for mat, g in parts:
            emit(M, mat, g.intersection(strip), fmap)

def curve(pts, step=0.04):
    """Dense points along a pchip curve through pts [(x, z)] (x increasing)."""
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    n = max(2, int(np.ceil((xs[-1] - xs[0]) / step)) + 1)
    return [(x, pchip(x, xs, zs)) for x in np.linspace(xs[0], xs[-1], n)]

def round_front_box(x0, x1, z0, z1, r=0.10, seg=8):
    """Box with its x0 corners rounded (the forward end of the window band on the cab cars)."""
    pts = [(x1, z0), (x1, z1)]
    for a in np.linspace(np.pi / 2, np.pi, seg): pts.append((x0 + r + r * np.cos(a), z1 - r + r * np.sin(a)))
    for a in np.linspace(np.pi, 1.5 * np.pi, seg): pts.append((x0 + r + r * np.cos(a), z0 + r + r * np.sin(a)))
    return Polygon(pts)

def rpoly(x0, x1, z0, z1, r=0.06, seg=4): return Polygon(rrect(x0, x1, z0, z1, r, seg))

# ---------------- side walls ----------------
def side(M, s, x0, x1, doors, windows, paints, domain=None, crew=None, displays=()):
    """One side from x0 to x1, z 0.92 to 3.35: doorways notched up from the flat start, windows cut out, livery painted."""
    dom = domain if domain is not None else sbox(x0, ZB, x1, ZS)
    for d in doors: dom = dom.difference(sbox(d - DW / 2, DZ[0], d + DW / 2, DZ[1]))
    holes = [rrect(a, b, WZ[0], WZ[1], 0.06, 4) for a, b in windows]
    for h in holes: dom = dom.difference(Polygon(h))
    skin(M, s, dom, paints)
    for h in holes:
        M.ring_wall("lining", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.02), v) for u, v in (h[::-1] if s > 0 else h)])   # face outwards on both sides
    for d in doors:     # reveals round the doorway
        a, b = d - DW / 2, d + DW / 2
        for xe in (a, b):
            M.quad("lining", A(xe, s * FLAT, DZ[0]), A(xe, s * FLAT, DZ[1]), A(xe, s * LIN, DZ[1]), A(xe, s * LIN, DZ[0]))
        for z in DZ:
            M.quad("lining" if z == DZ[1] else "doorln", A(a, s * FLAT, z), A(b, s * FLAT, z), A(b, s * LIN, z), A(a, s * LIN, z))
    flat = lambda mat, poly, off: M.holes(mat, poly[::-1] if s > 0 else poly, [], lambda u, v: A(u, s * (FLAT + off), v))
    if crew:            # crew door: painted outline and window (crew doors do not open)
        a, b = crew
        for poly in (rect(a, a + 0.025, 1.12, 2.92), rect(b - 0.025, b, 1.12, 2.92), rect(a, b, 2.895, 2.92), rect(a, b, 1.12, 1.145)):
            flat("doorln", poly, 0.004)
        flat("cabgl", rrect(a + 0.11, b - 0.11, 2.11, 2.75, 0.05, 3), 0.005)
        flat("doorln", rect(a - 0.09, a - 0.06, 1.40, 2.55), 0.006)
        flat("doorln", rect(b + 0.06, b + 0.09, 1.40, 2.55), 0.006)
    for a, b in displays:   # side destination display
        flat("display", rrect(a, b, 2.87, 3.06, 0.03, 2), 0.010)

def leaf_mesh(s, blue):
    """Single-leaf sliding door, built round its own origin: the centre of the leaf, on the leaf's outer face."""
    M = Mesh(); h = DW / 2 - 0.005; hz = (DZ[1] - DZ[0]) / 2 - 0.005; zc = (DZ[0] + DZ[1]) / 2
    win = rrect(-0.23, 0.23, 1.61 - zc, 2.77 - zc, 0.07, 4)
    leaf = Polygon(rrect(-h, h, -hz, hz, 0.05, 3)).difference(Polygon(win))
    f = lambda u, v: A(u, 0.0, v)
    if blue:
        cut = Z_W1 - zc
        emit(M, "leafb", leaf.intersection(sbox(-1, cut, 1, 2)), f)
        emit(M, "leaf", leaf.intersection(sbox(-1, -2, 1, cut)), f)
    else:
        emit(M, "leaf", leaf, f)
    M.fan("glass", [A(u, -s * 0.005, v) for u, v in win])
    return M

def door_leaves(doors):
    """doors: list of (centre, slide direction +1/-1, blue). Leaves on both sides, numbered from the x = 0 end."""
    L = []
    for k, (d, sg, blue) in enumerate(sorted(doors)):
        for s, sd in ((-1, "L"), (1, "R")):
            y = s * (FLAT - DI); zc = (DZ[0] + DZ[1]) / 2
            L.append(dict(name=f"door_{sd}{k + 1}", mesh=leaf_mesh(s, blue), closed=(d, y, zc), open=(d + sg * (DW + 0.03), y, zc),
                          side=sd, index=k + 1))
    return L

def roof(M, x0, x1):
    top = [p for p in PROF if p[1] >= ZS - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        m = "roof" if min(z0, z1) >= 3.42 else "white"
        M.quad(m, A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))

def end_wall(M, xe, sgn):
    gw = rect(-GW, GW, FLOOR, 2.85)
    M.holes("white", PROF, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.22, 0.22, 1.95, 2.65, 0.06)
    M.holes("lining", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("lining", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
    M.holes("lining", XSECT, [gw], lambda u, v: A(xe - sgn * 0.02, u, v))   # inside face of the end wall
    ring = rect(-0.62, 0.62, 1.00, 3.08)
    M.ring_wall("skirtb", [A(xe, u, v) for u, v in ring], [A(xe + sgn * 0.25, u, v) for u, v in ring])

# ---------------- interior ----------------
def interior(M, x0, x1, doors, windows, rows, green=False, parts=()):
    M.quad("floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    C = [(-LIN, WTOP)] + [(-y, z) for y, z in CEIL[1:-1]] + [(0.0, CEIL[-1][1])] + [(y, z) for y, z in reversed(CEIL[1:-1])] + [(LIN, WTOP)]
    for (y0, z0), (y1, z1) in zip(C, C[1:]):
        M.quad("ceiling", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.3, s * 0.50, 3.25), A(x1 - 0.3, s * 0.50, 3.25), A(x1 - 0.3, s * 0.72, 3.23), A(x0 + 0.3, s * 0.72, 3.23))
        dom = sbox(x0, 1.25, x1, WTOP)
        for d in doors:
            a, b = d - DW / 2, d + DW / 2
            dom = dom.difference(sbox(a, 1.0, b, DZ[1]))
        for a, b in windows:
            if a > x0 + 1e-6 and b < x1 - 1e-6: dom = dom.difference(Polygon(rrect(a, b, WZ[0], WZ[1], 0.06, 4)))
        emit(M, "lining", dom, lambda u, v, s=s: A(u, s * LIN, v))
    for xp in parts:
        M.holes("lining", XSECT, [rect(-0.45, 0.45, FLOOR, 2.80)], lambda u, v, xp=xp: A(xp, u, v))
    mat = "seatg" if green else "seat"
    blocks = [(-LIN + 0.05, -LIN + 1.00), (LIN - 1.00, LIN - 0.05)] if not green else [(-LIN + 0.05, -LIN + 1.00), (LIN - 0.55, LIN - 0.05)]
    for xr in rows:
        for ya, yb in blocks:
            M.box("seatbase", xr, xr + 0.50, ya, yb, FLOOR, FLOOR + 0.30, faces="top")
            M.box(mat, xr, xr + 0.55, ya, yb, FLOOR + 0.30, FLOOR + 0.45, faces="top")
            M.box(mat, xr + 0.48, xr + 0.62, ya, yb, FLOOR + 0.45, FLOOR + 1.20, faces="top")

def seat_rows(x0, x1, pitch):
    if x1 - x0 < 0.7: return []
    n = int((x1 - x0 - 0.62) / pitch) + 1
    return [x0 + 0.05 + k * pitch for k in range(n)]

# ---------------- running gear, underfloor, roof ----------------
WB, WR0 = 1.075, 0.43

def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.34, 0.64), (bc - 0.60, 0.64), (bc - 0.42, 0.50), (bc + 0.42, 0.50), (bc + 0.60, 0.64),
                               (bc + 1.34, 0.64), (bc + 1.34, 0.82), (bc - 1.34, 0.82)], s * 0.90, s * 1.04)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, WR0 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR0, s * 0.50), rim(WR0, s * 0.62))
            M.fan("wheel", rim(WR0, s * 0.62))
            M.fan("wheel", rim(WR0 + 0.03, s * 0.50))
            M.box("dark", wx - 0.16, wx + 0.16, s * 0.86, s * 1.10, 0.32, 0.55)
        M.box("rubber", bc - 0.24, bc + 0.24, s * 0.72, s * 1.18, 0.82, 0.90, faces="top")
        M.bar("dark", (bc + 0.55, s * 1.08, 0.60), (bc + 0.30, s * 1.16, 0.86), 0.07, 0.07)
    M.box("bogie", bc - 0.28, bc + 0.28, -0.90, 0.90, 0.56, 0.74)
    for wx in (bc - WB, bc + WB):
        M.prism("wheel", "y", wx, WR0, 0.08, -0.90, 0.90, n=6, caps=False)
    if motored:
        for sd in (-1, 1): M.box("dark", bc + sd * 0.42, bc + sd * 0.88, -0.45, 0.45, 0.30, 0.62)

def under(M, x0, x1, boxes, bcs, motored):
    M.box("black", x0, x1, -1.30, 1.30, 0.84, ZB, faces="top")
    for a, c, zb in boxes:
        big = (c - a) > 1.6
        M.box("equip" if big else "equip2", a, c, -1.20, 1.20, zb, 0.84)
        if big:
            for s in (-1, 1):
                M.quad("grille", A(a + 0.2, s * 1.205, zb + 0.08), A(c - 0.2, s * 1.205, zb + 0.08),
                       A(c - 0.2, s * 1.205, 0.76), A(a + 0.2, s * 1.205, 0.76))
    for bc in bcs: bogie(M, bc, motored)

def antenna(M, x, zr=ZTOP, h=0.22):
    M.prism("antenna", "z", x, 0.0, 0.04, zr - 0.01, zr + h, n=8)
    M.prism("antenna", "z", x, 0.0, 0.09, zr - 0.01, zr + 0.04, n=8)

def panto(M, px, raised, turned=False):
    """Single arm pantograph (kit pantograph, lowered onto the 3.46 m roof)."""
    T = Mesh(); kit_panto(T, 0.0, raised)
    def f(p): return A((-p[0] if turned else p[0]) + px, p[1], p[2] - 0.275)
    T.mapped(f)
    for m, L in T.t.items(): M.t[m] += L

def windows_px(starts, width_px, x_of):
    """Windows from drawing pixel starts and width; x_of maps a pixel to the car's x."""
    out = []
    for p in starts:
        a, b = sorted((x_of(p), x_of(p + width_px)))
        out.append((a, b))
    return sorted(out)

def mid_paints(x0, x1):
    return [("band", sbox(x0, Z_K0, x1, Z_K1)),
            ("blue", unary_union([sbox(x0, Z_W1, x1, Z_B1), sbox(x0, Z_K1, x1, Z_B2)]))]

# ---------------- the cab ----------------
# Side view of the nose on the centre line (height, set-back from the face), off the drawing.
XF = {"sl": [(0.92, 0.14), (1.00, 0.11), (1.07, 0.07), (1.11, 0.02), (1.30, 0.0), (1.75, 0.0), (2.20, 0.04), (2.42, 0.09),
             (2.70, 0.17), (3.00, 0.28), (3.30, 0.41), (3.50, 0.52), (3.60, 0.61), (3.645, 0.76), (3.675, 0.95), (3.70, 1.20)],
      "gw": [(0.92, 0.15), (1.00, 0.12), (1.07, 0.08), (1.15, 0.04), (1.25, 0.03), (2.30, 0.05), (3.30, 0.09), (3.45, 0.18),
             (3.55, 0.28), (3.62, 0.42), (3.66, 0.62), (3.685, 0.85), (3.70, 1.20)]}
DPLAN = {"sl": (0.45, 0.55), "gw": (0.42, 0.62)}    # plan view: how far the corners turn back, and where the flat front ends
NFLAT, NCORN = 11, 20                                # columns on the flat front and round each corner
def plan(D, W, t0):
    """Plan view of one half of the face, centre line out: a flat front to t0 of the half width, then an elliptical
    corner that turns back by D and meets the side wall square on (photos: a flat face with rounded corners)."""
    a = (1 - t0) * W
    pts = [(0.0, t * t0 * W) for t in np.linspace(0, 1, NFLAT)]
    pts += [(D * (1 - np.cos(th)), t0 * W + a * np.sin(th)) for th in np.linspace(0, np.pi / 2, NCORN + 1)[1:]]
    return pts
def plan_dx(D, W, t0, u):
    """Set-back of the face at half width u, on the curve of plan()."""
    a = (1 - t0) * W; s = (min(u, W) - t0 * W) / a
    return 0.0 if s <= 0 else D * (1 - np.sqrt(max(0.0, 1 - s * s)))
# Height of the raised cab top along the car (x, height), off the drawing; it meets the body roof at 2.90 m.
HT = [(1.55, 3.70), (1.80, 3.675), (2.07, 3.64), (2.33, 3.575), (2.59, 3.51), (2.90, 3.46)]
XHUMP = 2.90
XLOW = 1.70          # the lower nose ends here; the side wall with the crew door starts
CABSEC = [(1.473, 3.00), (1.465, 3.10), (1.45, 3.20), (1.42, 3.30), (1.37, 3.40), (1.30, 3.48), (1.20, 3.55),
          (1.05, 3.61), (0.80, 3.66), (0.40, 3.69), (0.0, 3.70)]      # cab cross section (front view)
def _norm(sec, top):
    return [(z - 3.0) / (top - 3.0) for _, z in sec], [y for y, _ in sec]
VC, YC = _norm(CABSEC, 3.70)
VB, YB = _norm([p for p in HALF if p[1] >= 3.0 - 1e-9][:-1], 3.46)
def hs(x): return 3.70 if x <= HT[0][0] else pchip(x, [p[0] for p in HT], [p[1] for p in HT])
def xclose(z):
    if z <= 3.46: return XHUMP
    if z >= 3.70: return HT[0][0]
    lo, hi = HT[0][0], XHUMP
    for _ in range(40):
        m = (lo + hi) / 2
        if hs(m) > z: lo = m
        else: hi = m
    return (lo + hi) / 2
def wsec(z, x):
    """Half width of the cab top at height z (>= 3.0), x along the car: the cab section blends into the body roof."""
    H = hs(x); v = (z - 3.0) / (H - 3.0)
    if v > 1 + 1e-9: return 0.0
    f = min(1.0, max(0.0, (x - 1.55) / (XHUMP - 1.55))); f = f * f * (3 - 2 * f)
    return (1 - f) * pchip(v, VC, YC) + f * pchip(v, VB, YB)

FDZ = {"sl": 0.0, "gw": -0.08}          # the gangway car's face sits a little lower than the streamlined car's
def uK(kind, z):
    """Half width of the black lower face (front view): one S-curve from the windscreen stripe down the corner, then
    sweeping in to the inner top of the headlight and straight down below it (NA-13 photo, measured)."""
    return pchip(z - FDZ[kind], [1.20, 1.48, 1.56, 1.64, 1.73, 1.82, 1.92, 2.03, 2.15, 2.32],
                 [0.79, 0.79, 0.83, 0.89, 0.97, 1.09, 1.21, 1.30, 1.355, 1.363])
def Wf(z): return oy(z) if z <= 3.0 else wsec(z, 0.0)
def ub(z):
    """Half width of the black upper face: a white strip about 0.11 m wide is left round the outline (photos)."""
    return min(1.375, Wf(z) - 0.11)
def gl(z): return min(1.30, ub(z) - 0.05)         # windscreen glass half width
# headlight housing (u, z), car's left: a slanted shape whose pointed inner end sits on the border (NA-13 photo)
HOUSE = [(0.92, 1.53), (1.35, 1.575), (1.345, 1.81), (1.03, 1.77)]
def _inset(P, d):
    """Polygon P (anticlockwise) moved in by d."""
    n = len(P); L = []
    for k in range(n):
        a, b = np.array(P[k]), np.array(P[(k + 1) % n]); t = (b - a) / np.linalg.norm(b - a)
        nrm = np.array([-t[1], t[0]]); L.append((a + nrm * d, t))
    out = []
    for k in range(n):
        (p1, t1), (p2, t2) = L[k - 1], L[k]
        M2 = np.array([t1, -t2]).T; s1 = np.linalg.solve(M2, p2 - p1)[0]
        out.append(tuple(p1 + t1 * s1))
    return out
def house(kind, inner=False):
    P = [(u, z + FDZ[kind]) for u, z in HOUSE]
    return _inset(P, 0.035) if inner else P
def _edges(P):
    n = len(P)
    return [(lambda a, b: (lambda u, z: (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (u - a[0])))(P[k], P[(k + 1) % n])
            for k in range(n)]
def in_poly(P, u, z): return all(e(u, z) > 0 for e in _edges(P))
LEDS = [1.10, 1.16, 1.22, 1.28]         # LED columns along the housing; top row white, lower row red tail lights
def led_z(kind, u, row):
    P = house(kind); a, b = P[3], P[2]
    zt = a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])
    return zt - (0.075 if row == 0 else 0.15)
def side_win_zb(x): return 2.29 + 0.30 * (x - 0.70) / 0.83
WINX = {"sl": (0.80, 1.53), "gw": (0.70, 1.53)}     # cab side window along the car; it starts behind the corner, on the flat side

LEVELS = {"sl": [1.07, 1.20, 1.52, 1.82, 2.32, 2.45, 2.52, 3.45],
          "gw": [1.07, 1.15, 1.44, 1.66, 1.74, 1.88, 2.10, 2.24, 2.40, 2.45, 2.92, 3.20, 3.30, 3.45]}
HZ = {"sl": (1.52, 1.82), "gw": (1.44, 1.74)}     # rows bounding the headlight housing

def clips(kind):
    """Planes and curves along which faces are cut before painting: (z range, function). Every z range starts and ends
    on a row of the mesh, so no face straddles a range end."""
    au = lambda p: abs(p[1])
    hz = HZ[kind]
    C = [(hz, (lambda e: lambda p: e(au(p), p[2]))(e)) for e in _edges(house(kind)) + _edges(house(kind, True))]
    if kind == "sl":
        C += [((1.20, 2.32), lambda p: au(p) - uK("sl", p[2])),
              ((2.32, 3.80), lambda p: au(p) - ub(p[2])),
              ((2.52, 3.45), lambda p: au(p) - gl(p[2]))]
    else:
        C += [((1.15, 2.24), lambda p: au(p) - uK("gw", p[2])),
              ((1.15, 3.30), lambda p: au(p) - 0.48),
              ((1.66, 2.92), lambda p: au(p) - 0.20),
              ((2.24, 3.80), lambda p: au(p) - ub(p[2])),
              ((2.45, 3.20), lambda p: au(p) - 0.58),
              ((2.45, 3.20), lambda p: au(p) - gl(p[2]))]
    C += [((2.0, 3.0), lambda p: p[0] - WINX[kind][0]), ((2.0, 3.0), lambda p: p[0] - WINX[kind][1]),
          ((2.0, 3.0), lambda p: p[2] - side_win_zb(p[0])),
          ((0.0, 1.07), lambda p: au(p) - 0.40)]
    return C

def nose_paint(kind, x, y, z, lights, xcorner):
    u = abs(y); face = x < xcorner + 1e-6
    if WINX[kind][0] < x < WINX[kind][1] and side_win_zb(x) < z < 3.0 and u > FLAT - 0.01: return "cabgl"   # cab side window
    if z < 1.07: return ("blue" if u > 0.40 else "nosep") if face else "white"
    if face and HZ[kind][0] <= z <= HZ[kind][1] and in_poly(house(kind), u, z):   # headlight housing
        return "nosep" if in_poly(house(kind, True), u, z) else "dark"
    if kind == "sl":
        if z < 1.20: return "white"
        if z < 2.32: return "nosep" if face and u < uK("sl", z) else "white"
        if z < 2.45: return "blue" if face and u < ub(z) else "white"
        if face and u < ub(z):     # black face from the windscreen up over the front of the cab top, white outline
            return "cabgl" if (2.52 < z < 3.45 and u < gl(z)) else "nosep"
        return "white"
    if face and u < 0.48 and 1.15 < z < 3.30:                                          # gangway door
        if u < 0.20 and 2.10 < z < 2.92: return "cabgl"
        if u < 0.20 and 1.66 < z < 1.88: return "display"                               # destination display in the door
        return "nosep"
    if z < 1.15: return "white"
    if z < 2.24: return "nosep" if face and u < uK("gw", z) else "white"
    if z < 2.40: return "blue" if face and u < ub(z) else "white"
    if face and u < ub(z):
        return "cabgl" if (2.45 < z < 3.20 and 0.58 < u < gl(z)) else "nosep"
    return "white"

def _clip(poly, f):
    v = [f(p) for p in poly]
    if all(t >= -1e-9 for t in v) or all(t <= 1e-9 for t in v): return [poly]
    pos, neg = [], []
    for k in range(len(poly)):
        p, q, a, b = poly[k], poly[(k + 1) % len(poly)], v[k], v[(k + 1) % len(poly)]
        if abs(a) < 1e-9: pos.append(p); neg.append(p)      # a corner on the cut line belongs to both pieces
        else: (pos if a > 0 else neg).append(p)
        if (a > 1e-9 and b < -1e-9) or (a < -1e-9 and b > 1e-9):
            r = p + (q - p) * (a / (a - b)); pos.append(r); neg.append(r)
    return [x for x in (pos, neg) if len(x) >= 3]

NST = 26                               # stations along each side of the cab

def xf(kind, z):
    T = XF[kind]; return pchip(z, [p[0] for p in T], [p[1] for p in T])

def row(kind, z, upper=False):
    D0, T0 = DPLAN[kind]
    if not upper:
        W = oy(z); D = D0; xe = XLOW
        right = [(xf(kind, z) + dx, y) for dx, y in plan(D, W, T0)]
        x0 = right[-1][0]
        st = [(x, W) for x in np.linspace(x0, max(xe, x0 + 0.01), NST + 1)[1:]]
    else:
        W = wsec(z, 0.0); D = D0 * W / FLAT
        xe = max(xclose(z), xf(kind, z) + D + 0.01)
        right = [(xf(kind, z) + dx, y) for dx, y in plan(D, W, T0)]
        x0 = right[-1][0]
        xs = np.linspace(x0, xe, NST + 1)[1:]
        st = [(x, max(wsec(z, x), 0.0)) for x in xs]
        # closing at the end of the raised top: the last station sits on the centre line when the row stops on the
        # slope of the cab top (above the body roof), so the rows close into a smooth back slope
    left = [(x, -y) for x, y in reversed(right[1:])]
    pts = left + right + st + [(x, -y) for x, y in reversed(st)]
    return pts, x0

def loft(M, kind, lights, zlist, upper=False):
    rows = [(z,) + row(kind, z, upper) for z in zlist]
    C = clips(kind)
    for (za, Ra, xa), (zb, Rb, xb) in zip(rows, rows[1:]):
        n = len(Ra); xcorner = (xa + xb) / 2
        fs = [f for (lo, hi), f in C if lo - 1e-6 <= za and zb <= hi + 1e-6]
        for i in range(n):
            j = (i + 1) % n
            P = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            pieces = [P]
            for f in fs: pieces = [q for p in pieces for q in _clip(p, f)]
            for piece in pieces:
                c = sum(piece) / len(piece)
                m = nose_paint(kind, c[0], c[1], c[2], lights, xcorner)
                for k in range(1, len(piece) - 1): M.tri(m, piece[0], piece[k], piece[k + 1])
    return rows

def surf(kind, u, z, s):
    """Point on the lower nose surface at half width u, height z, side s, with its outward normal."""
    D0, T0 = DPLAN[kind]
    def P(u, z): return A(xf(kind, z) + plan_dx(D0, oy(z), T0, u), s * u, z)
    h = 1e-4; p = P(u, z)
    du = (P(u + h, z) - P(u - h, z)) / (2 * h); dz = (P(u, z + h) - P(u, z - h)) / (2 * h)
    n = np.cross(du, dz); n = n / np.linalg.norm(n)
    if n[0] > 0: n = -n
    t1 = du / np.linalg.norm(du); t2 = np.cross(n, t1)
    if t2[2] < 0: t2 = -t2
    return p, n, t1, t2
def lamp_details(M, kind, lights):
    head = {"head": "head", "tail": "headoff", "off": "headoff"}[lights]
    tail = {"head": "tailoff", "tail": "tail", "off": "tailoff"}[lights]
    for s in (-1, 1):
        for row, m in ((0, head), (1, tail)):
            for u in LEDS:
                p, n, t1, t2 = surf(kind, u, led_z(kind, u, row), s)
                c = p + n * 0.006
                M.fan(m, [c + 0.022 * (np.cos(a) * t1 + np.sin(a) * t2) for a in np.linspace(0, 2 * np.pi, 13)[:-1]])
    if kind == "sl":           # destination display on the lower face, a plain dark panel in a frame (NA-13 photo)
        for m, d, (u0, z0, z1) in (("dark", 0.004, (0.615, 1.49, 1.98)), ("display", 0.008, (0.585, 1.52, 1.95))):
            zs = np.linspace(z0, z1, 9)
            for za, zb in zip(zs, zs[1:]):
                M.quad(m, A(xf(kind, za) - d, -u0, za), A(xf(kind, za) - d, u0, za),
                       A(xf(kind, zb) - d, u0, zb), A(xf(kind, zb) - d, -u0, zb))

def build_cab(M, kind, lights):
    lo = sorted(set([round(z, 3) for z in np.arange(0.92, 3.0001, 0.06)] + [round(z, 3) for z in np.arange(1.50, 2.12, 0.02)] +
                    LEVELS[kind] + [ZB, 1.11, 2.29, ZF1]))
    lo = [z for z in lo if ZB - 1e-9 <= z <= ZF1 + 1e-9]
    lo = [z for k, z in enumerate(lo) if k == 0 or z - lo[k - 1] > 0.012 or z in LEVELS[kind]]
    rows = loft(M, kind, lights, lo)
    z0, R0, _ = rows[0]
    M.holes("black", R0, [], lambda x, y: A(x, y, z0))
    up = sorted(set([round(z, 3) for z in np.arange(3.0, 3.69, 0.02)] + [z for z in LEVELS[kind] if z > 3.0] +
                    [3.35, 3.46, 3.695]))
    rows = loft(M, kind, lights, up, upper=True)
    zt, Rt, _ = rows[-1]
    D = []
    for p in Rt:
        if not D or abs(p[0] - D[-1][0]) + abs(p[1] - D[-1][1]) > 1e-6: D.append(p)
    M.holes("white", D, [], lambda x, y: A(x, y, zt))
    lamp_details(M, kind, lights)
    # cab interior: desk under the windscreen and a back wall behind the crew doors
    M.box("dark", 0.45, 1.25, -1.05, 1.05, 2.15, 2.42, faces="top")
    M.box("dark", 1.0, 2.55, -1.15, 1.15, 2.05, 2.10, faces="top")
    M.holes("lining", XSECT, [], lambda u, v: A(2.60, u, v))
    # wipers parked at the bottom of the windscreen
    zw = 2.55 if kind == "sl" else 2.50
    for u0, u1 in ((0.10, 0.75), (-0.75, -0.10)):
        M.bar("dark", (xf(kind, zw) - 0.012, u0, zw), (xf(kind, zw + 0.02) - 0.012, u1, zw + 0.03), 0.025, 0.012)
    if kind == "gw":       # raised frame round the gangway door
        for u in (-0.50, 0.50):
            M.bar("dark", (xf(kind, 1.15) - 0.035, u, 1.15), (xf(kind, 3.30) - 0.035, u, 3.30), 0.06, 0.05)
        for zb in (1.15, 3.30):
            M.bar("dark", (xf(kind, zb) - 0.035, -0.53, zb), (xf(kind, zb) - 0.035, 0.53, zb), 0.06, 0.05)
    # two small lamps above the windscreen
    for u in (-0.11, 0.11):
        zl = 3.55; xl = xf(kind, zl) - 0.01
        ang = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        M.fan("lampring", [A(xl, u + 0.05 * np.cos(a), zl + 0.05 * np.sin(a)) for a in ang])
    # skirt below the face: black, white side plates and a white lip, turned back at the corners like the face
    D0, T0 = DPLAN[kind]
    sk = [(0.14, 1.02, 0.05), (0.25, 1.12, 0.06), (0.40, 1.22, 0.07), (0.55, 1.28, 0.08), (0.70, 1.32, 0.09), (0.92, 1.34, 0.12)]
    zs = sorted(set([z for z, _, _ in sk] + [0.34, 0.68]))       # extra rows on the top and bottom of the white plates
    sk = [(z, float(np.interp(z, [q[0] for q in sk], [q[1] for q in sk])), float(np.interp(z, [q[0] for q in sk], [q[2] for q in sk])))
          for z in zs]
    srows = []
    for z, W, x0 in sk:
        R = [(x0 + dx, y) for dx, y in plan(0.95, W, T0)]
        R = [(x, -y) for x, y in reversed(R[1:])] + R + [(1.75, W), (1.75, -W)]
        srows.append((z, R))
    for (za, Ra), (zb, Rb) in zip(srows, srows[1:]):
        for i in range(len(Ra)):
            j = (i + 1) % len(Ra)
            P4 = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            pieces = [P4]
            for f in (lambda p: abs(p[1]) - 0.86, lambda p: abs(p[1]) - 0.80):    # cut along the plate and lip edges
                pieces = [q for pc in pieces for q in _clip(pc, f)]
            for pc in pieces:
                c = sum(pc) / len(pc); u = abs(c[1])
                white = (0.34 < c[2] < 0.68 and u > 0.86) or (c[2] < 0.25 and u < 0.80 and c[0] < 0.5)
                for k in range(1, len(pc) - 1): M.tri("white" if white else "skirtb", pc[0], pc[k], pc[k + 1])
    M.holes("skirtb", [(x, y) for x, y in srows[0][1]], [], lambda x, y: A(x, y, 0.14))
    # grille holes on the right skirt plate (front view, the viewer's right)
    for gx in (0.0, 1.0, 2.0):
        for gz in (0.0, 1.0):
            uc = -(1.00 + 0.09 * gx); zc = 0.62 - 0.09 * gz
            xg = 0.08 + plan_dx(0.95, 1.30, T0, abs(uc)) - 0.012
            ang = np.linspace(0, 2 * np.pi, 8, endpoint=False)
            M.fan("skirtb", [A(xg, uc + 0.025 * np.cos(a), zc + 0.025 * np.sin(a)) for a in ang])
    M.box("coupler", -0.25, 1.0, -0.12, 0.12, 0.70, 0.86)
    M.box("dark", -0.27, -0.21, -0.16, 0.16, 0.66, 0.90)
    M.box("equip", 1.75, 2.60, -1.20, 1.20, 0.42, ZB)

# ---------------- cars ----------------
CAB_BODY, MID_LEN = 20.43, 20.5
CAB_LEN = CAB_BODY + 0.25
SW_A, SW_B = (4.73, ZB), (7.86, Z_B1)          # leading edge of the lower blue swoosh (straight)
SW_LOW = [(12.14, 0.92), (12.46, 0.98), (12.79, 1.07), (13.12, 1.15), (13.44, 1.24), (13.77, 1.33), (14.10, 1.39), (14.42, 1.44), (14.75, 1.46)]
SW_UP = [(11.90, 2.72), (12.14, 2.83), (12.46, 2.90), (12.79, 2.96), (13.12, 3.03), (13.44, 3.09), (13.77, 3.14), (14.10, 3.165), (14.42, 3.20), (14.75, 3.22)]

def cab_paints(xe):
    lower = Polygon([SW_A] + curve([(SW_A[0] + 0.01, ZB), (SW_LOW[0][0], ZB)])[1:-1] + curve(SW_LOW) + [(xe, Z_W1), (xe, Z_B1), SW_B])
    upper = Polygon(curve(SW_UP) + [(xe, Z_B2), (xe, Z_K1)])
    band = round_front_box(3.81, xe, Z_K0, Z_K1, 0.12)
    return [("band", band), ("blue", unary_union([lower, upper]))]

def cab_car(kind, lights):
    """kind 'sl' (KuHa E256-2000, streamlined cab, car 1) or 'gw' (KuHa E257-2100, gangway cab, car 9). Face at x = 0."""
    M = Mesh()
    build_cab(M, kind, lights)
    nose_px = 263 if kind == "sl" else 1222
    xo = (lambda p: (p - 263) / PX) if kind == "sl" else (lambda p: (1222 - p) / PX)
    crew = (1.85, 2.48)
    if kind == "sl":
        doors = [(3.23, 1, False)]
        wins = windows_px([485 + 87 * k for k in range(9)], 71, xo)
        rows = seat_rows(4.70, 19.4, 0.96)
        boxes = [(5.6, 7.4, 0.44), (7.7, 9.8, 0.42), (10.1, 11.3, 0.50), (11.6, 13.4, 0.46), (13.7, 15.6, 0.44)]
    else:
        doors = [(3.23, 1, False), (xo(394), 1, True)]
        wins = windows_px([493 + 87 * k for k in range(6)], 71, xo) + windows_px([439], 38, xo)
        rows = seat_rows(4.70, 16.0, 0.96)
        boxes = [(5.6, 7.4, 0.44), (7.7, 9.8, 0.42), (10.1, 11.3, 0.50), (11.6, 13.4, 0.46), (13.7, 15.6, 0.44)]
    dc = [d for d, _, _ in doors]
    paints = cab_paints(CAB_BODY)
    dom = unary_union([sbox(XLOW, ZB, CAB_BODY, ZF1), sbox(XHUMP, ZF1 - 0.01, CAB_BODY, ZS)])
    disp = [(4.95, 5.60)]
    for s in (-1, 1):
        side(M, s, XLOW, CAB_BODY, dc, wins, paints, domain=dom, crew=crew, displays=disp)
    roof(M, XHUMP, CAB_BODY)
    end_wall(M, CAB_BODY, 1)
    M.quad("black", A(XLOW, -1.36, ZB), A(CAB_BODY, -1.36, ZB), A(CAB_BODY, 1.36, ZB), A(XLOW, 1.36, ZB))
    parts = (4.60, 19.7) if kind == "sl" else (4.60, 16.1, 17.0)
    interior(M, 2.60, CAB_BODY, dc, wins, rows, parts=parts)
    under(M, 2.7, CAB_BODY, boxes, (3.38, 17.53), False)
    antenna(M, 2.62, zr=hs(2.62) - 0.01)
    M.box("coupler", CAB_BODY, CAB_LEN, -0.12, 0.12, 0.70, 0.86)
    return M, door_leaves(doors)

# intermediate cars: door, windows and roof items per type, from the drawing (pixel 283 is the left end of the body)
def xm(p): return 0.25 + (p - 283) / PX
MIDS = {
    "moha_e256": dict(doors=[(xm(394.5), -1)], wins=[(485 + 87 * k, 71) for k in range(8)], disp=(xm(490), xm(520)),
                      antenna=xm(427), panto=None, motored=True, row=2),
    "moha_e257": dict(doors=[(xm(314), 1)], wins=[(398, 71)] + [(485 + 87 * k, 71) for k in range(8)], disp=(xm(403), xm(433)),
                      antenna=None, panto=xm(1045), motored=True, row=3),
    "saro":      dict(doors=[(xm(867), -1)], wins=[(384 + 53.4 * k, 38) for k in range(7)] + [(775, 21)] + [(920 + 87 * k, 71) for k in range(3)],
                      disp=(xm(929), xm(959)), antenna=xm(427), panto=None, motored=False, row=4, green=True),
    "saha":      dict(doors=[(xm(428), -1)], wins=[(498, 37)] + [(572 + 87 * k, 71) for k in range(7)], disp=(xm(578), xm(608)),
                      antenna=None, panto=None, motored=False, row=5),
}

def mid_car(kind):
    T = MIDS[kind]; M = Mesh()
    x0, x1 = 0.25, 20.25
    doors = [(d, sg, True) for d, sg in T["doors"]]
    dc = [d for d, _, _ in doors]
    wins = sorted((xm(p), xm(p + w)) for p, w in T["wins"])
    for s in (-1, 1): side(M, s, x0, x1, dc, wins, mid_paints(x0, x1), displays=[T["disp"]])
    roof(M, x0, x1)
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    M.quad("black", A(x0, -1.36, ZB), A(x1, -1.36, ZB), A(x1, 1.36, ZB), A(x0, 1.36, ZB))
    green = T.get("green", False)
    d = dc[0]
    if d < 10:
        rows = seat_rows(d + DW / 2 + 0.35, x1 - 0.3, 1.16 if green else 0.96); parts = (d + DW / 2 + 0.25,)
    else:
        rows = seat_rows(x0 + 0.3, d - DW / 2 - 1.2, 1.16) + seat_rows(d + DW / 2 + 0.35, x1 - 0.3, 0.96)
        parts = (d - DW / 2 - 0.25 - 0.8, d + DW / 2 + 0.25)
    interior(M, x0, x1, dc, wins, rows, green=green, parts=parts)
    boxes = [(5.0, 7.4, 0.40), (7.7, 9.6, 0.44), (9.9, 12.0, 0.40), (12.3, 15.4, 0.44)] if T["motored"] else \
            [(5.2, 7.6, 0.46), (8.0, 9.4, 0.52), (9.8, 12.2, 0.46), (12.6, 14.6, 0.50)]
    under(M, x0, x1, boxes, (x0 + 2.93, x1 - 2.93), T["motored"])
    if T["antenna"]: antenna(M, T["antenna"])
    if T["panto"]:
        panto(M, T["panto"], True)
        M.box("roof", T["panto"] + 0.9, x1 - 0.2, 0.30, 0.36, ZTOP - 0.01, ZTOP + 0.05, faces="top")   # cable run to the end
    return M, door_leaves(doors)

FORMATION = [   # front to rear, Izukyu-Shimoda bound: car 1 leads
    ("car01_kuha_e256_2000", lambda: cab_car("sl", "head"), False, 0.0, CAB_LEN, "KuHa E256-2000 (Tc'), streamlined cab leading, headlamps on"),
    ("car02_moha_e256_2100", lambda: mid_car("moha_e256"), False, 0.0, MID_LEN, "MoHa E256-2100 (M')"),
    ("car03_moha_e257_2100", lambda: mid_car("moha_e257"), False, 0.0, MID_LEN, "MoHa E257-2100 (M), pantograph"),
    ("car04_saro_e257_2000", lambda: mid_car("saro"), False, 0.0, MID_LEN, "SaRo E257-2000 (Ts), Green car"),
    ("car05_saha_e257_2000", lambda: mid_car("saha"), False, 0.0, MID_LEN, "SaHa E257-2000 (T)"),
    ("car06_moha_e257_3000", lambda: mid_car("moha_e257"), False, 0.0, MID_LEN, "MoHa E257-3000 (M), pantograph"),
    ("car07_moha_e256_2000", lambda: mid_car("moha_e256"), False, 0.0, MID_LEN, "MoHa E256-2000 (M')"),
    ("car08_moha_e257_2000", lambda: mid_car("moha_e257"), False, 0.0, MID_LEN, "MoHa E257-2000 (M), pantograph"),
    ("car09_kuha_e257_2100", lambda: cab_car("gw", "tail"), True, 0.0, CAB_LEN, "KuHa E257-2100 (Tc), gangway cab at the rear, turned round, tail lamps on"),
]

def main(out, only=None):
    os.makedirs(out, exist_ok=True)
    form = []; total = 0
    for name, fn, flip, gap, length, desc in FORMATION:
        if only and name not in only: continue
        M, leaves = fn()
        n, dn = write_car(os.path.join(out, name + ".glb"), name, M, leaves, generator="JP Trains low poly builder (E257-2000)")
        total += n
        form.append(dict(file=name, flip=flip, gap=gap, length=length, doors=dn, desc=desc))
        print(f"{name:24s} {n:6d} triangles, {len(dn)} door leaves")
    if not only: json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1)
    print("total", total)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2:] or None)
