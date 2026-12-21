"""JR East E257-500 series (Boso express, 5-car set), simplified low poly.
Same style as the earlier JP Trains low poly sets (flat colour panels, see-through windows, a basic lit interior, blocky
running gear), and every passenger door leaf is its own node that can be opened (door_glb.py).

Body section, the gangway cab shape and the side layout come from the E257-2000 builder (the same K.Y. Chung (Nanyue
Express) drawing style at 45.9 px per metre); doors, windows, the window band and blue, the yellow cab ends, the side
displays, the yellow squares and the roof gear were measured off the K.Y. Chung E257-500 drawing the user sent, and the
cab face off its front view. Formation (English Wikipedia, E257 series), car 1 first: 1 KuHa E256-500, 2 MoHa
E257-1500 (pantograph), 3 MoHa E256-500, 4 MoHa E257-500 (pantograph), 5 KuHa E257-500. Both ends have the gangway cab.

Units are metres, built Z up. Cab cars: the face at x = 0 on the centre line, body to x = 20.43, rear coupler to 20.68.
Intermediate cars: x = 0 to 20.5 coupler to coupler, body 0.25 to 20.25. Sides: R is +y in build coordinates, L is -y.
usage: python e257_500_lowpoly.py OUTDIR"""
import sys, os, json
import numpy as np
from shapely.geometry import Polygon, box as sbox, MultiPolygon, GeometryCollection
from shapely.ops import unary_union
from lowpoly_kit import MAT, Mesh, A, rect, rrect, panto as kit_panto
from door_glb import write_car

MAT.update({
    "white":   dict(c=(240, 241, 238), metal=0.0, rough=0.42),
    "blue":    dict(c=(40, 81, 173), metal=0.0, rough=0.40),       # Boso blue below the windows, sampled off the drawing
    "yellow":  dict(c=(248, 207, 39), metal=0.0, rough=0.40),      # Boso yellow on the cab ends, sampled off the drawing
    "band":    dict(c=(24, 24, 26), metal=0.1, rough=0.35),        # dark window band
    "roof":    dict(c=(206, 208, 208), metal=0.1, rough=0.6),      # light grey roof top
    "nosep":   dict(c=(34, 35, 38), metal=0.15, rough=0.4),        # dark frames on the cab face
    "silver":  dict(c=(206, 208, 210), metal=0.45, rough=0.3),     # light grey lower face panels and gangway door
    "lampcov": dict(c=(228, 230, 233), metal=0.3, rough=0.12),     # headlight covers in the lower corners
    "glass":   dict(c=(46, 64, 58), metal=0.2, rough=0.05, alpha=0.45),
    "cabgl":   dict(c=(40, 50, 56), metal=0.3, rough=0.05, alpha=0.88),
    "display": dict(c=(40, 46, 44), metal=0.1, rough=0.3),
    "skirtb":  dict(c=(30, 30, 33), metal=0.1, rough=0.6),
    "coupler": dict(c=(70, 72, 76), metal=0.5, rough=0.45),
    "leafy":   dict(c=(248, 207, 39), metal=0.0, rough=0.40),      # yellow door leaves
    "logo":    dict(c=(236, 206, 69), metal=0.0, rough=0.45),      # yellow squares on the body sides
    "doorln":  dict(c=(150, 152, 156), metal=0.2, rough=0.5),
    "seat":    dict(c=(70, 92, 130), metal=0.0, rough=0.85),       # seat colours approximate
    "seatbase": dict(c=(120, 122, 126), metal=0.3, rough=0.5),
    "floor":   dict(c=(128, 122, 114), metal=0.0, rough=0.85),
    "lining":  dict(c=(232, 230, 224), metal=0.0, rough=0.65),
    "ceiling": dict(c=(246, 245, 240), metal=0.0, rough=0.7),
    "antenna": dict(c=(226, 228, 230), metal=0.3, rough=0.4),
    "lampring": dict(c=(150, 154, 160), metal=0.7, rough=0.25),
    "lightbar": dict(c=(250, 250, 248), metal=0.1, rough=0.2, emissive=0.6),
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
Z_K0, Z_K1 = 1.76, 2.72          # blue from the body foot to 1.76 | dark window band 1.76-2.72 | white above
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

def leaf_mesh(s, blue=None):
    """Single-leaf sliding door, all yellow, built round its own origin: the centre of the leaf, on its outer face."""
    M = Mesh(); h = DW / 2 - 0.005; hz = (DZ[1] - DZ[0]) / 2 - 0.005; zc = (DZ[0] + DZ[1]) / 2
    win = rrect(-0.23, 0.23, 1.66 - zc, 2.79 - zc, 0.07, 4)
    leaf = Polygon(rrect(-h, h, -hz, hz, 0.05, 3)).difference(Polygon(win))
    emit(M, "leafy", leaf, lambda u, v: A(u, 0.0, v))
    M.fan("glass", [A(u, -s * 0.005, v) for u, v in win])
    return M

def door_leaves(doors):
    """doors: list of (centre, slide direction +1/-1, blue). Leaves on both sides, numbered from the x = 0 end."""
    L = []
    for k, (d, sg, blue) in enumerate(sorted(doors)):
        for s, sd in ((-1, "L"), (1, "R")):
            y = s * (FLAT - DI); zc = (DZ[0] + DZ[1]) / 2
            L.append(dict(name=f"door_{sd}{k + 1}", mesh=leaf_mesh(s), closed=(d, y, zc), open=(d + sg * (DW + 0.03), y, zc),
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

def logo_paint(x0, big=True):
    """Yellow square with the plain white mark, on the window band (big) or beside a door (small). x0 is its forward
    edge. The lettering under the mark is left off."""
    S = 0.94 if big else 0.70; z0 = 1.79 if big else 2.05
    sq = sbox(x0, z0, x0 + S, z0 + S)
    mark = unary_union([sbox(x0 + 0.32 * S, z0 + 0.37 * S, x0 + 0.48 * S, z0 + 0.83 * S),
                        sbox(x0 + 0.48 * S, z0 + 0.37 * S, x0 + 0.68 * S, z0 + 0.64 * S)])
    return [("white", mark), ("logo", sq)]

def band_paints(a, b, logos=()):
    """Dark window band and the blue below it, over the window run a..b only (white elsewhere), plus the logos."""
    P = []
    for x0, big in logos: P += logo_paint(x0, big)
    return P + [("band", sbox(a, Z_K0, b, Z_K1)), ("blue", sbox(a, ZB, b, Z_K0))]


# ---------------- the cab ----------------
# Both ends of the E257-500 have the gangway cab. The nose shape (side profile on the centre line, plan view, raised
# cab top) is the E257 gangway cab of the E257-2000 builder, which the user's E257-500 drawing matches to within one or
# two drawing pixels (checked by overlay). The face is repainted to the Boso scheme read off the drawing's front view.
XF = [(0.92, 0.15), (1.00, 0.12), (1.07, 0.08), (1.15, 0.04), (1.25, 0.03), (2.30, 0.05), (3.30, 0.09), (3.45, 0.18),
      (3.55, 0.28), (3.62, 0.42), (3.66, 0.62), (3.685, 0.85), (3.70, 1.20)]
D0, T0 = 0.42, 0.62                    # plan view: how far the corners turn back, and where the flat front ends
NFLAT, NCORN = 11, 20
def plan(D, W, t0):
    a = (1 - t0) * W
    pts = [(0.0, t * t0 * W) for t in np.linspace(0, 1, NFLAT)]
    pts += [(D * (1 - np.cos(th)), t0 * W + a * np.sin(th)) for th in np.linspace(0, np.pi / 2, NCORN + 1)[1:]]
    return pts
def plan_dx(D, W, t0, u):
    a = (1 - t0) * W; s = (min(u, W) - t0 * W) / a
    return 0.0 if s <= 0 else D * (1 - np.sqrt(max(0.0, 1 - s * s)))
HT = [(1.55, 3.70), (1.80, 3.675), (2.07, 3.64), (2.33, 3.575), (2.59, 3.51), (2.90, 3.46)]
XHUMP = 2.90
XLOW = 1.70
CABSEC = [(1.473, 3.00), (1.47, 3.14), (1.435, 3.21), (1.385, 3.27), (1.335, 3.32), (1.29, 3.36), (1.26, 3.40), (1.22, 3.47), (1.15, 3.53),
          (1.06, 3.57), (0.95, 3.60), (0.80, 3.64), (0.62, 3.665), (0.42, 3.69), (0.0, 3.70)]   # cab section, off the drawing's front view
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
    H = hs(x); v = (z - 3.0) / (H - 3.0)
    if v > 1 + 1e-9: return 0.0
    f = min(1.0, max(0.0, (x - 1.55) / (XHUMP - 1.55))); f = f * f * (3 - 2 * f)
    w = (1 - f) * pchip(v, VC, YC) + f * pchip(v, VB, YB)
    # never wider than the cab face or the body roof at this height, so the blend shows no shoulder from the front
    cap = max(pchip((z - 3.0) / 0.70, VC, YC), oy_roof(z))
    return min(w, cap)
def oy_roof(z):
    if z > 3.46: return 0.0
    return float(np.interp(z, [p[1] for p in HALF], [p[0] for p in HALF]))
def xf(z): return pchip(z, [p[0] for p in XF], [p[1] for p in XF])
def Wf(z): return oy(z) if z <= 3.0 else wsec(z, 0.0)

# ---- face layout (front view of the drawing, u = half width, z = height) ----
XYEL = 0.565                            # the yellow on the cab sides ends on this vertical line (side view)
Z_LB0, Z_LB1 = 1.01, 1.14               # yellow band under the face
Z_GW0, Z_GW1 = 1.14, 3.23               # gangway frame
U_GW = 0.48                             # gangway frame half width
U_DR = 0.28                             # door panel half width
Z_DR0, Z_DR1 = 1.16, 3.08               # door panel
DRWIN = (0.22, 2.14, 2.92)              # door window: half width, z range
DRDSP = (0.17, 1.49, 1.90)              # destination display in the door
Z_WS0, Z_WS1 = 2.45, 3.23               # windscreen frame
GLZ = (2.47, 3.18)                      # windscreen glass
U_GL0 = 0.56                            # inner edge of the windscreen glass
def u_ws(z): return min(1.32, Wf(z) - 0.15)     # outer edge of the windscreen frame; yellow outside it
def u_gl(z): return u_ws(z) - 0.03
def u_sv(z): return min(1.34, Wf(z) - 0.13)     # outer edge of the light grey lower panels
HL0, HL1 = (1.33, 1.69), (0.70, 1.20)  # the headlight cover lies below this line in each lower corner
def hl_line(u, z):
    """> 0 above the line from HL0 to HL1."""
    (u0, z0), (u1, z1) = HL0, HL1
    return z - (z0 + (z1 - z0) * (u - u0) / (u1 - u0))
WINX = (0.52, 1.31)                    # cab side window along the car
WINTOP = 3.03
def side_win_zb(x): return 2.36 + 0.26 * (x - 0.52) / 0.79

LEVELS = [1.01, 1.07, 1.14, 1.16, 1.20, 1.49, 1.69, 1.90, 2.14, 2.36, 2.45, 2.47, 2.62, 2.92, 3.03, 3.08, 3.18, 3.23, 3.45]

def clips():
    au = lambda p: abs(p[1])
    return [((0.92, Z_LB0), lambda p: au(p) - 0.42),
            ((Z_GW0, Z_GW1), lambda p: au(p) - U_GW),
            ((Z_DR0, Z_DR1), lambda p: au(p) - U_DR),
            ((DRWIN[1], DRWIN[2]), lambda p: au(p) - DRWIN[0]),
            ((DRDSP[1], DRDSP[2]), lambda p: au(p) - DRDSP[0]),
            ((Z_WS0, Z_WS1), lambda p: au(p) - u_ws(p[2])),
            ((GLZ[0], GLZ[1]), lambda p: au(p) - U_GL0),
            ((GLZ[0], GLZ[1]), lambda p: au(p) - u_gl(p[2])),
            ((Z_LB1, Z_WS0), lambda p: au(p) - u_sv(p[2])),
            ((Z_LB1, HL0[1]), lambda p: hl_line(au(p), p[2])),
            ((0.92, 3.80), lambda p: p[0] - XYEL),
            ((2.36, WINTOP), lambda p: p[0] - WINX[0]), ((2.36, WINTOP), lambda p: p[0] - WINX[1]),
            ((2.36, 2.62), lambda p: p[2] - side_win_zb(p[0]))]

def nose_paint(x, y, z, xcorner):
    u = abs(y); face = x < xcorner + 1e-6
    if WINX[0] < x < WINX[1] and side_win_zb(x) < z < WINTOP and u > FLAT - 0.01: return "cabgl"   # cab side window
    if not face: return "yellow" if x < XYEL else "white"
    if z < Z_LB0: return "yellow" if u > 0.42 else "nosep"
    if z < Z_LB1: return "yellow"
    if u < U_GW and z < Z_GW1:                                           # gangway door in its dark frame
        if u < U_DR and Z_DR0 < z < Z_DR1:
            if u < DRWIN[0] and DRWIN[1] < z < DRWIN[2]: return "cabgl"
            if u < DRDSP[0] and DRDSP[1] < z < DRDSP[2]: return "display"
            return "silver"
        return "nosep"
    if z < Z_WS0:                                                        # light grey lower panels, headlight covers
        if u > u_sv(z): return "yellow"
        if z < HL0[1] and hl_line(u, z) < 0: return "lampcov"
        return "silver"
    if z < Z_WS1:                                                        # windscreens in a dark frame
        if u > u_ws(z): return "yellow"
        return "cabgl" if (GLZ[0] < z < GLZ[1] and U_GL0 < u < u_gl(z)) else "nosep"
    return "yellow"

def _clip(poly, f):
    v = [f(p) for p in poly]
    if all(t >= -1e-9 for t in v) or all(t <= 1e-9 for t in v): return [poly]
    pos, neg = [], []
    for k in range(len(poly)):
        p, q, a, b = poly[k], poly[(k + 1) % len(poly)], v[k], v[(k + 1) % len(poly)]
        if abs(a) < 1e-9: pos.append(p); neg.append(p)
        else: (pos if a > 0 else neg).append(p)
        if (a > 1e-9 and b < -1e-9) or (a < -1e-9 and b > 1e-9):
            r = p + (q - p) * (a / (a - b)); pos.append(r); neg.append(r)
    return [x for x in (pos, neg) if len(x) >= 3]

NST = 26

def row(z, upper=False):
    if not upper:
        W = oy(z); D = D0; xe = XLOW
        right = [(xf(z) + dx, y) for dx, y in plan(D, W, T0)]
        x0 = right[-1][0]
        st = [(x, W) for x in np.linspace(x0, max(xe, x0 + 0.01), NST + 1)[1:]]
    else:
        W = wsec(z, 0.0); D = D0 * W / FLAT
        xe = max(xclose(z), xf(z) + D + 0.01)
        right = [(xf(z) + dx, y) for dx, y in plan(D, W, T0)]
        x0 = right[-1][0]
        xs = np.linspace(x0, xe, NST + 1)[1:]
        st = [(x, max(wsec(z, x), 0.0)) for x in xs]
    # extra stations on the yellow edge and the cab side window edges, so those lines are mesh rows on the side
    left = [(x, -y) for x, y in reversed(right[1:])]
    pts = left + right + st + [(x, -y) for x, y in reversed(st)]
    return pts, x0

def loft(M, zlist, upper=False):
    rows = [(z,) + row(z, upper) for z in zlist]
    C = clips()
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
                m = nose_paint(c[0], c[1], c[2], xcorner)
                for k in range(1, len(piece) - 1): M.tri(m, piece[0], piece[k], piece[k + 1])
    return rows

def face_pt(u, z, off=0.0):
    """Point on the face at signed half width u and height z, moved forward by off."""
    W = Wf(z); D = D0 if z <= 3.0 else D0 * W / FLAT
    return A(xf(z) + plan_dx(D, W, T0, abs(u)) - off, u, z)

def decal(M, mat, pts, off):
    """Flat-ish decal on the face: pts (u, z) outline, each point laid on the face surface, off in front of it."""
    M.fan(mat, [face_pt(u, z, off) for u, z in pts])

def ellipse(uc, zc, ru, rz, n=16):
    return [(uc + ru * np.cos(a), zc + rz * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]

def lamp_details(M, lights):
    head = "head" if lights == "head" else "headoff"
    tail = "tail" if lights == "tail" else "tailoff"
    for s in (-1, 1):
        decal(M, head, [(s * u, z) for u, z in ellipse(1.16, 1.42, 0.075, 0.075)], 0.007)     # headlight in its cover
        decal(M, tail, [(s * u, z) for u, z in ellipse(0.63, 1.33, 0.085, 0.085)], 0.007)     # round tail lamp
        us = np.linspace(0.54, 1.10, 8)            # light bar: a strip of quads that follows the face round the corner
        for ua, ub in zip(us, us[1:]):
            P = [face_pt(s * ua, 2.135, 0.006), face_pt(s * ub, 2.135, 0.006), face_pt(s * ub, 2.205, 0.006), face_pt(s * ua, 2.205, 0.006)]
            M.quad("lightbar", *(P if s < 0 else P[::-1]))
    # dark oval housing with two lamps at the top of the face
    decal(M, "nosep", ellipse(0.0, 3.53, 0.14, 0.07, 20), 0.006)
    for u in (-0.06, 0.06):
        decal(M, "lampring", ellipse(u, 3.53, 0.04, 0.04, 10), 0.010)

def build_cab(M, lights):
    lo = sorted(set([round(z, 3) for z in np.arange(0.92, 3.0001, 0.06)] + LEVELS + [ZB, 1.11, ZF1]))
    lo = [z for z in lo if ZB - 1e-9 <= z <= ZF1 + 1e-9]
    lo = [z for k, z in enumerate(lo) if k == 0 or z - lo[k - 1] > 0.012 or z in LEVELS]
    rows = loft(M, lo)
    z0, R0, _ = rows[0]
    M.holes("black", R0, [], lambda x, y: A(x, y, z0))
    up = sorted(set([round(z, 3) for z in np.arange(3.0, 3.69, 0.02)] + [z for z in LEVELS if z > 3.0] + [3.35, 3.46, 3.695]))
    up = [z for k, z in enumerate(up) if k == 0 or z - up[k - 1] > 0.008 or z in LEVELS]
    rows = loft(M, up, upper=True)
    zt, Rt, _ = rows[-1]
    D = []
    for p in Rt:
        if not D or abs(p[0] - D[-1][0]) + abs(p[1] - D[-1][1]) > 1e-6: D.append(p)
    M.holes("white", D, [], lambda x, y: A(x, y, zt))
    lamp_details(M, lights)
    # cab interior: desk under the windscreen and a back wall behind the crew doors
    M.box("dark", 0.45, 1.25, -1.05, 1.05, 2.15, 2.42, faces="top")
    M.box("dark", 1.0, 2.55, -1.15, 1.15, 2.05, 2.10, faces="top")
    M.holes("lining", XSECT, [], lambda u, v: A(2.60, u, v))
    # wipers parked at the bottom of each windscreen
    zw = 2.50
    for u0, u1 in ((0.62, 1.15), (-1.15, -0.62)):
        M.bar("dark", (xf(zw) + plan_dx(D0, Wf(zw), T0, abs(u0)) - 0.012, u0, zw),
              (xf(zw + 0.02) + plan_dx(D0, Wf(zw), T0, abs(u1)) - 0.012, u1, zw + 0.03), 0.025, 0.012)
    # raised gangway frame: stands about 0.08 m proud of the face (side view of the drawing)
    for u in (-0.42, 0.42):
        M.bar("nosep", (xf(Z_GW0) - 0.04, u, Z_GW0), (xf(Z_GW1) - 0.04, u, Z_GW1), 0.12, 0.08)
    for zb in (Z_GW0 + 0.04, Z_GW1 - 0.04):
        M.bar("nosep", (xf(zb) - 0.04, -0.48, zb), (xf(zb) - 0.04, 0.48, zb), 0.08, 0.08)
    # skirt: rows of a plan that turns back at the corners; yellow and black blocks as on the drawing's front view,
    # and a yellow wedge on the side that ends on a slanted line (side view)
    sk = [(0.14, 1.02, 0.05), (0.25, 1.12, 0.06), (0.40, 1.22, 0.07), (0.55, 1.28, 0.08), (0.70, 1.32, 0.09), (0.92, 1.34, 0.12)]
    zs = sorted(set([z for z, _, _ in sk] + [0.27, 0.45, 0.66, 0.80]))
    sk = [(z, float(np.interp(z, [q[0] for q in sk], [q[1] for q in sk])), float(np.interp(z, [q[0] for q in sk], [q[2] for q in sk])))
          for z in zs]
    xr = lambda z: 1.17 + (z - 0.22) * 0.42 / 0.55          # rear edge of the yellow wedge on the side
    srows = []
    for z, W, x0 in sk:
        R = [(x0 + dx, y) for dx, y in plan(0.95, W, T0)]
        R = [(x, -y) for x, y in reversed(R[1:])] + R + [(1.75, W), (1.75, -W)]
        srows.append((z, R))
    cuts = [lambda p: abs(p[1]) - 0.54, lambda p: abs(p[1]) - 1.00, lambda p: abs(p[1]) - 0.24, lambda p: p[0] - xr(p[2])]
    for (za, Ra), (zb, Rb) in zip(srows, srows[1:]):
        for i in range(len(Ra)):
            j = (i + 1) % len(Ra)
            P4 = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            pieces = [P4]
            for f in cuts: pieces = [q for pc in pieces for q in _clip(pc, f)]
            for pc in pieces:
                c = sum(pc) / len(pc); u = abs(c[1]); z = c[2]
                if c[0] > xr(z) or z > 0.80 or z < 0.27: m = "skirtb"
                elif z > 0.66: m = "yellow" if u > 1.00 else "skirtb"
                elif z > 0.45: m = "yellow" if u > 0.54 else ("coupler" if u < 0.24 else "skirtb")
                else: m = "yellow"
                for k in range(1, len(pc) - 1): M.tri(m, pc[0], pc[k], pc[k + 1])
    M.holes("skirtb", [(x, y) for x, y in srows[0][1]], [], lambda x, y: A(x, y, 0.14))
    M.box("coupler", -0.25, 1.0, -0.12, 0.12, 0.70, 0.86)
    M.box("dark", -0.27, -0.21, -0.16, 0.16, 0.66, 0.90)
    M.box("equip", 1.75, 2.60, -1.20, 1.20, 0.42, ZB)


# ---------------- cars ----------------
CAB_BODY, MID_LEN = 20.43, 20.5
CAB_LEN = CAB_BODY + 0.25

def cab_car(end, lights):
    """end 'front' (car 1, cab on the left of the drawing, face at px 263) or 'rear' (car 5, cab on the right, face at
    px 1222). Both are the gangway cab. Face at x = 0, x along the car away from the face."""
    M = Mesh()
    build_cab(M, lights)
    xo = (lambda p: (p - 263) / PX) if end == "front" else (lambda p: (1222 - p) / PX)
    crew = (1.85, 2.48)
    if end == "front":
        doors = [(3.23, 1, True)]
        wins = windows_px([485 + 87 * k for k in range(7)], 71, xo)
        run = sorted((xo(483), xo(1080))); disp = [sorted((xo(492), xo(519)))]
        logos = [(min(xo(445), xo(477)), False), (min(xo(1124), xo(1167)), True)]
        rows = seat_rows(4.80, 17.6, 0.96); parts = (4.70, 17.95)
    else:
        doors = [(3.23, 1, True), (xo(394), 1, True)]
        wins = windows_px([493 + 87 * k for k in range(6)], 71, xo) + windows_px([439], 38, xo)
        run = sorted((xo(437), xo(1001))); disp = [sorted((xo(965), xo(992)))]
        logos = [(min(xo(1007), xo(1039)), False), (min(xo(308), xo(351)), True)]
        rows = seat_rows(4.80, 16.0, 0.96); parts = (4.70, 16.1, 17.2)
    dc = [d for d, _, _ in doors]
    paints = band_paints(run[0], run[1], logos)
    dom = unary_union([sbox(XLOW, ZB, CAB_BODY, ZF1), sbox(XHUMP, ZF1 - 0.01, CAB_BODY, ZS)])
    for s in (-1, 1):
        side(M, s, XLOW, CAB_BODY, dc, wins, paints, domain=dom, crew=crew, displays=disp)
    roof(M, XHUMP, CAB_BODY)
    end_wall(M, CAB_BODY, 1)
    M.quad("black", A(XLOW, -1.36, ZB), A(CAB_BODY, -1.36, ZB), A(CAB_BODY, 1.36, ZB), A(XLOW, 1.36, ZB))
    interior(M, 2.60, CAB_BODY, dc, wins, rows, parts=parts)
    boxes = [(5.6, 7.4, 0.44), (7.7, 9.8, 0.42), (10.1, 11.3, 0.50), (11.6, 13.4, 0.46), (13.7, 15.6, 0.44)]
    under(M, 2.7, CAB_BODY, boxes, (3.38, 17.53), False)
    antenna(M, 2.88, zr=hs(2.88) - 0.01)
    M.box("coupler", CAB_BODY, CAB_LEN, -0.12, 0.12, 0.70, 0.86)
    return M, door_leaves(doors)

# intermediate cars, from the drawing (pixel 283 is the left end of each body, 45.9 px per metre)
def xm(p): return 0.25 + (p - 283) / PX
MIDS = {
    # car 2, MoHa E257-1500: door near one end, a narrow window, a blank panel, then seven windows; pantograph
    "moha_e257_1500": dict(door=(xm(436.5), -1), wins=[(497, 38)] + [(572 + 87 * k, 71) for k in range(7)], run=(495, 1167),
                           disp=(xm(577), xm(607)), logo=xm(324), antenna=xm(427.5), panto=xm(1043.5), motored=True),
    # car 3, MoHa E256-500: door at the very end, then nine windows; no roof gear
    "moha_e256_500":  dict(door=(xm(314), 1), wins=[(398, 71)] + [(485 + 87 * k, 71) for k in range(8)], run=(396, 1167),
                           disp=(xm(403), xm(433)), logo=xm(349), antenna=None, panto=None, motored=True),
    # car 4, MoHa E257-500: door, then eight windows; pantograph
    "moha_e257_500":  dict(door=(xm(394.5), -1), wins=[(485 + 87 * k, 71) for k in range(8)], run=(483, 1167),
                           disp=(xm(490), xm(520)), logo=xm(308), antenna=xm(427.5), panto=xm(1043.5), motored=True),
}

def mid_car(kind):
    T = MIDS[kind]; M = Mesh()
    x0, x1 = 0.25, 20.25
    doors = [(T["door"][0], T["door"][1], True)]
    dc = [d for d, _, _ in doors]
    wins = sorted((xm(p), xm(p + w)) for p, w in T["wins"])
    paints = band_paints(xm(T["run"][0]), xm(T["run"][1]), [(T["logo"], True)])
    for s in (-1, 1): side(M, s, x0, x1, dc, wins, paints, displays=[T["disp"]])
    roof(M, x0, x1)
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    M.quad("black", A(x0, -1.36, ZB), A(x1, -1.36, ZB), A(x1, 1.36, ZB), A(x0, 1.36, ZB))
    d = dc[0]
    rows = seat_rows(d + DW / 2 + 0.35, x1 - 0.3, 0.96); parts = (d + DW / 2 + 0.25,)
    if kind == "moha_e257_1500":     # the blank panel behind the first window: a toilet room wall
        parts = (d + DW / 2 + 0.25, xm(572) - 0.05)
        rows = seat_rows(xm(572), x1 - 0.3, 0.96)
    interior(M, x0, x1, dc, wins, rows, parts=parts)
    boxes = [(5.0, 7.4, 0.40), (7.7, 9.6, 0.44), (9.9, 12.0, 0.40), (12.3, 15.4, 0.44)]
    under(M, x0, x1, boxes, (x0 + 2.93, x1 - 2.93), T["motored"])
    if T["antenna"]: antenna(M, T["antenna"])
    if T["panto"]:
        panto(M, T["panto"], True)
        M.box("roof", T["panto"] + 0.9, x1 - 0.2, 0.30, 0.36, ZTOP - 0.01, ZTOP + 0.05, faces="top")   # cable run to the end
    return M, door_leaves(doors)

FORMATION = [   # front to rear as on the drawing (Wikipedia order): car 1 leads
    ("car01_kuha_e256_500", lambda: cab_car("front", "head"), False, 0.0, CAB_LEN, "KuHa E256-500 (Tc'), gangway cab leading, headlamps on"),
    ("car02_moha_e257_1500", lambda: mid_car("moha_e257_1500"), False, 0.0, MID_LEN, "MoHa E257-1500 (M), pantograph"),
    ("car03_moha_e256_500", lambda: mid_car("moha_e256_500"), False, 0.0, MID_LEN, "MoHa E256-500 (M')"),
    ("car04_moha_e257_500", lambda: mid_car("moha_e257_500"), False, 0.0, MID_LEN, "MoHa E257-500 (M), pantograph"),
    ("car05_kuha_e257_500", lambda: cab_car("rear", "tail"), True, 0.0, CAB_LEN, "KuHa E257-500 (Tc), gangway cab at the rear, turned round, tail lamps on"),
]

def main(out, only=None):
    os.makedirs(out, exist_ok=True)
    form = []; total = 0
    for name, fn, flip, gap, length, desc in FORMATION:
        if only and name not in only: continue
        M, leaves = fn()
        n, dn = write_car(os.path.join(out, name + ".glb"), name, M, leaves, generator="JP Trains low poly builder (E257-500)")
        total += n
        form.append(dict(file=name, flip=flip, gap=gap, length=length, doors=dn, desc=desc))
        print(f"{name:24s} {n:6d} triangles, {len(dn)} door leaves")
    if not only: json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1)
    print("total", total)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2:] or None)
