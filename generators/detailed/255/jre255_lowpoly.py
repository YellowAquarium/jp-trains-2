"""JR East 255 series (Boso View Express, 9-car set), simplified low poly.
Same style as the earlier JP Trains low poly sets (flat colour panels, see-through windows, a basic lit interior, blocky
running gear), and every passenger door leaf is its own node that can be opened (door_glb.py).

Built from the user's reference photos: the side-on photo of the car 9 cab end (heights, nose profile, cab side
windows, crew door, passenger door, yellow panel and logo), scaled at 205 px per metre from the 2.1 m bogie wheelbase,
and the front three-quarter photos for the cab face (black panel, windscreen, dark hood, lamp band, ledge and skirt).
Formation and car lengths from English Wikipedia (255 series): car 1 KuHa 254, 2 MoHa 254 (pantograph), 3 MoHa 255,
4 SaRo 255 (Green), 5 SaHa 254, 6 SaHa 255, 7 MoHa 254, 8 MoHa 255 (pantograph), 9 KuHa 255; end cars 21.0 m, others
20.5 m, 2,946 mm wide. Car 9 has two doors a side, the others one (pixiv encyclopedia, 255系).

Units are metres, built Z up. Cab cars: the nose tip at x = 0 on the centre line, body to x = 20.75, rear coupler to
21.0. Intermediate cars: x = 0 to 20.5 coupler to coupler, body 0.25 to 20.25. Sides: R is +y, L is -y.
usage: python jre255_lowpoly.py OUTDIR [car names]"""
import sys, os, json
import numpy as np
from shapely.geometry import Polygon, box as sbox, MultiPolygon, GeometryCollection, LineString
from shapely.ops import unary_union
from lowpoly_kit import MAT, Mesh, A, rect, rrect
from door_glb import write_car

MAT.update({
    "white":   dict(c=(240, 241, 238), metal=0.0, rough=0.42),
    "blue":    dict(c=(40, 72, 180), metal=0.0, rough=0.38),       # Boso View blue, sampled off the photos
    "yellow":  dict(c=(242, 190, 50), metal=0.0, rough=0.40),      # door panel yellow, sampled off the photos
    "line":    dict(c=(50, 54, 58), metal=0.1, rough=0.45),        # dark grey line between the white and the blue
    "roofg":   dict(c=(176, 178, 180), metal=0.1, rough=0.7),      # grey walkway strip along the roof top
    "nosep":   dict(c=(28, 29, 33), metal=0.15, rough=0.35),       # black front panel and window frames
    "hood":    dict(c=(62, 64, 74), metal=0.15, rough=0.35),       # dark grey hood over the top of the nose
    "lampband": dict(c=(58, 58, 62), metal=0.3, rough=0.2),        # smoked strip that holds the lamps
    "textw":   dict(c=(236, 238, 240), metal=0.0, rough=0.5),      # white lettering
    "textb":   dict(c=(60, 96, 190), metal=0.0, rough=0.5),        # blue waves of the VIEW mark
    "textd":   dict(c=(70, 72, 76), metal=0.0, rough=0.5),         # car number
    "glass":   dict(c=(30, 40, 42), metal=0.2, rough=0.05, alpha=0.70),     # the 255 windows read dark on the photos
    "cabgl":   dict(c=(36, 44, 50), metal=0.3, rough=0.05, alpha=0.86),
    "skirtb":  dict(c=(26, 26, 29), metal=0.1, rough=0.6),
    "coupler": dict(c=(70, 72, 76), metal=0.5, rough=0.45),
    "doorln":  dict(c=(150, 152, 156), metal=0.2, rough=0.5),
    "handle":  dict(c=(200, 202, 206), metal=0.7, rough=0.3),
    "seat":    dict(c=(86, 100, 130), metal=0.0, rough=0.85),      # seat colours approximate
    "seatg":   dict(c=(112, 96, 84), metal=0.0, rough=0.85),
    "seatbase": dict(c=(120, 122, 126), metal=0.3, rough=0.5),
    "floor":   dict(c=(128, 122, 114), metal=0.0, rough=0.85),
    "lining":  dict(c=(232, 230, 224), metal=0.0, rough=0.65),
    "ceiling": dict(c=(246, 245, 240), metal=0.0, rough=0.7),
    "antenna": dict(c=(226, 228, 230), metal=0.3, rough=0.4),
    "lampring": dict(c=(150, 154, 160), metal=0.7, rough=0.25),
    "tailoff": dict(c=(72, 54, 54), metal=0.4, rough=0.25),        # unlit tail lamps read smoky, not red, on the photos
})

_tri = Mesh.tri
def _tri_nodegen(self, m, a, b, c):
    a, b, c = np.asarray(a, float), np.asarray(b, float), np.asarray(c, float)
    if np.linalg.norm(np.cross(b - a, c - a)) < 2e-8: return        # drop zero-area triangles
    _tri(self, m, a, b, c)
Mesh.tri = _tri_nodegen

# ---------------- body section (2,946 mm wide, roof crown 3.595 m above the rail) ----------------
ZB, FLOOR = 0.92, 1.15
HALF = [(1.36, 0.92), (1.40, 0.98), (1.44, 1.04), (1.465, 1.09), (1.473, 1.12), (1.473, 3.10), (1.466, 3.18),
        (1.45, 3.26), (1.42, 3.33), (1.37, 3.40), (1.30, 3.46), (1.20, 3.51), (1.05, 3.55), (0.80, 3.575),
        (0.40, 3.59), (0.0, 3.595)]
FLAT, ZS, ZTOP = 1.473, 3.46, 3.595
PROF = [(-y, z) for y, z in HALF] + [(y, z) for y, z in reversed(HALF[:-1])]
SKZ = [z for _, z in HALF if z <= ZS + 1e-9]
def oy(z):
    if z >= ZTOP: return 0.0
    return float(np.interp(z, [p[1] for p in HALF], [p[0] for p in HALF]))

# livery heights (side view)
Z_BL, Z_LN = 1.51, 1.62            # blue below 1.51 | dark grey line 1.51-1.62 | white (or yellow on the door panels) above
Z_RG = 3.575                       # grey walkway strip on the roof top above this (|y| < 0.80)
WZ = (1.90, 2.66)                  # the long side window
DZ = (1.10, 2.97)                  # doorway
DW = 0.99                          # door width
DI = 0.05                          # door leaf set back from the outer skin
LIN = 1.37                         # inside face of the side wall
WTOP = 3.05
CEIL = [(LIN, WTOP), (1.20, 3.22), (0.80, 3.32), (0.0, 3.36)]
XSECT = [(-LIN, FLOOR)] + [(LIN, FLOOR)] + CEIL + [(-y, z) for y, z in reversed(CEIL[:-1])]
GW = 0.45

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

# ---------------- painted skin ----------------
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
    """domain: (x, z) region of one side (openings cut out). paints: [(mat, geometry)], earlier ones win. Each colour
    region is cut into the strips between the section's corners, so every triangle lies on one flat facet."""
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

# ---------------- lettering (matplotlib text outlines, even-odd filled) ----------------
_FONT = None
def text_geom(txt, height, bold=True):
    """Text outline as a shapely geometry in metres, baseline at 0, starting at x = 0; cap height about `height`."""
    global _FONT
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    if _FONT is None:
        f = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
        _FONT = FontProperties(fname=f) if os.path.exists(f) else FontProperties(weight="bold")
    tp = TextPath((0, 0), txt, size=1.0, prop=_FONT)
    g = Polygon()
    for ring in tp.to_polygons():
        if len(ring) < 3: continue
        p = Polygon(ring).buffer(0)
        g = g.symmetric_difference(p)
    k = height / 0.73                              # Inter cap height is about 0.73 of the font size
    from shapely import affinity
    return affinity.scale(g, k, k, origin=(0, 0))

def wave_geom(x0, width, zc, amp, w=0.022, n=3):
    """The VIEW mark's zigzag wave: n peaks over `width`."""
    pts = []
    for k in range(2 * n + 1):
        pts.append((x0 + width * k / (2 * n), zc + (amp if k % 2 else -amp)))
    return LineString(pts).buffer(w / 2, cap_style=2, join_style=2)

def place(g, dx, dz, mirror=False):
    from shapely import affinity
    if mirror: g = affinity.scale(g, -1, 1, origin=(0, 0))
    return affinity.translate(g, dx, dz)

def view_logo(x_door_edge, toward, number):
    """Car number next to the door, then VIEW with its wave, on the yellow panel. toward: +1 or -1 along x away from
    the door. Returns [(mat, geometry in side (x, z))] for the +y side; the -y side is laid out the same in x."""
    num = text_geom(str(number), 0.12)
    view = text_geom("VIEW", 0.12)
    nb, vb = num.bounds, view.bounds
    out = []
    a = x_door_edge + toward * 0.10
    if toward > 0:
        out.append(("textd", place(num, a - nb[0], 2.54)))
        x = a + (nb[2] - nb[0]) + 0.07
        out.append(("textw", place(view, x - vb[0], 2.54)))
        out.append(("textb", wave_geom(x, vb[2] - vb[0], 2.465, 0.025)))
    else:
        out.append(("textd", place(num, a - nb[2], 2.54)))
        x = a - (nb[2] - nb[0]) - 0.07
        out.append(("textw", place(view, x - vb[2], 2.54)))
        out.append(("textb", wave_geom(x - (vb[2] - vb[0]), vb[2] - vb[0], 2.465, 0.025)))
    return out

def flat_decals(M, s, items, off=0.004):
    """Decals on the flat side wall at y = s * (FLAT + off). Text is mirrored about its own centre on the +y side so it
    reads left to right from either side."""
    for mat, g in items:
        if s > 0:
            from shapely import affinity
            b = g.bounds; g = affinity.scale(g, -1, 1, origin=((b[0] + b[2]) / 2, 0))
        for p in _polys(g):
            outer = list(p.exterior.coords)[:-1]; holes = [list(r.coords)[:-1] for r in p.interiors]
            M.holes(mat, outer, holes, lambda u, v: A(u, s * (FLAT + off), v))

def text_items_mirrored_group(items):
    """Mirror a group of decals about the group's centre (used for the +y side, so the group reads in the same order
    relative to the door on both sides, as on the train)."""
    from shapely import affinity
    allg = unary_union([g for _, g in items]); b = allg.bounds; cx = (b[0] + b[2]) / 2
    return [(m, affinity.scale(g, -1, 1, origin=(cx, 0))) for m, g in items]

# ---------------- side walls ----------------
def side(M, s, x0, x1, doors, windows, paints, domain=None, crew=None, decals=()):
    """One side from x0 to x1, z 0.92 to 3.46: doorways cut out, windows cut out, livery painted."""
    dom = domain if domain is not None else sbox(x0, ZB, x1, ZS)
    for d in doors: dom = dom.difference(sbox(d - DW / 2, DZ[0], d + DW / 2, DZ[1]))
    holes = [rrect(a, b, WZ[0], WZ[1], 0.13, 5) for a, b in windows]
    for h in holes: dom = dom.difference(Polygon(h))
    skin(M, s, dom, paints)
    for h in holes:
        M.ring_wall("lining", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.02), v) for u, v in (h[::-1] if s > 0 else h)])
    for d in doors:
        a, b = d - DW / 2, d + DW / 2
        for xe in (a, b):
            M.quad("lining", A(xe, s * FLAT, DZ[0]), A(xe, s * FLAT, DZ[1]), A(xe, s * LIN, DZ[1]), A(xe, s * LIN, DZ[0]))
        for z in DZ:
            M.quad("lining" if z == DZ[1] else "doorln", A(a, s * FLAT, z), A(b, s * FLAT, z), A(b, s * LIN, z), A(a, s * LIN, z))
    flat = lambda mat, poly, off: M.holes(mat, poly[::-1] if s > 0 else poly, [], lambda u, v: A(u, s * (FLAT + off), v))
    if crew:            # crew door (does not open): outline, window, two grab handles
        a, b = crew
        for poly in (rect(a, a + 0.02, 1.10, 2.97), rect(b - 0.02, b, 1.10, 2.97), rect(a, b, 2.95, 2.97), rect(a, b, 1.10, 1.12)):
            flat("doorln", poly, 0.004)
        flat("cabgl", rrect(a + 0.07, b - 0.07, 2.20, 2.80, 0.05, 3), 0.005)
        for zc in (1.88, 1.48):
            flat("handle", rect(b - 0.12, b - 0.05, zc - 0.08, zc + 0.08), 0.008)
        flat("handle", rect(a - 0.06, a - 0.035, 1.45, 2.55), 0.010)
        flat("handle", rect(b + 0.035, b + 0.06, 1.45, 2.55), 0.010)
    for mat, g in decals:
        for p in _polys(g):
            outer = list(p.exterior.coords)[:-1]; hl = [list(r.coords)[:-1] for r in p.interiors]
            M.holes(mat, outer, hl, lambda u, v: A(u, s * (FLAT + 0.004), v))

def livery_paints(yellow, x0=-5, x1=40):
    """Yellow door panels (above the line), the dark grey line and the blue below, all along the side."""
    P = [("yellow", sbox(a, Z_LN, b, 4.0)) for a, b in yellow]
    return P + [("line", sbox(x0, Z_BL, x1, Z_LN)), ("blue", sbox(x0, ZB - 0.1, x1, Z_BL))]

def leaf_mesh(s):
    """Single-leaf sliding door painted as the body (yellow, grey line, blue), built round its own origin: the centre of
    the leaf, on its outer face."""
    M = Mesh(); h = DW / 2 - 0.005; zc = (DZ[0] + DZ[1]) / 2; hz = (DZ[1] - DZ[0]) / 2 - 0.005
    win = rrect(-0.245, 0.245, 1.90 - zc, 2.80 - zc, 0.06, 4)
    leaf = Polygon(rrect(-h, h, -hz, hz, 0.03, 2)).difference(Polygon(win))
    bands = [("blue", sbox(-1, -2, 1, Z_BL - zc)), ("line", sbox(-1, Z_BL - zc, 1, Z_LN - zc)), ("yellow", sbox(-1, Z_LN - zc, 1, 2))]
    for mat, g in bands: emit(M, mat, leaf.intersection(g), lambda u, v: A(u, 0.0, v))
    M.fan("glass", [A(u, -s * 0.005, v) for u, v in win])
    for zz in (0.25, -0.15):                     # handles on the leaf
        M.box("handle", -h + 0.05, -h + 0.12, min(0.0, s * 0.03), max(0.0, s * 0.03), zz - 0.07, zz + 0.07)
    return M

def door_leaves(doors):
    """doors: list of (centre, slide direction +1/-1). Leaves on both sides, numbered from the x = 0 end."""
    L = []
    for k, (d, sg) in enumerate(sorted(doors)):
        for s, sd in ((-1, "L"), (1, "R")):
            y = s * (FLAT - DI); zc = (DZ[0] + DZ[1]) / 2
            L.append(dict(name=f"door_{sd}{k + 1}", mesh=leaf_mesh(s), closed=(d, y, zc), open=(d + sg * (DW + 0.03), y, zc),
                          side=sd, index=k + 1))
    return L

def roof(M, x0, x1, yellow=()):
    """Roof from x0 to x1 (the section above the side skin): yellow bands cross the roof up to the grey walkway strip."""
    cuts = sorted(set([x0, x1] + [min(max(v, x0), x1) for a, b in yellow for v in (a, b)]))
    top = [p for p in PROF if p[1] >= ZS - 1e-6]
    for xa, xb in zip(cuts, cuts[1:]):
        if xb - xa < 1e-6: continue
        yel = any(a - 1e-6 <= xa and xb <= b + 1e-6 for a, b in yellow)
        for (y0, z0), (y1, z1) in zip(top, top[1:]):
            m = "roofg" if min(z0, z1) >= Z_RG - 1e-6 else ("yellow" if yel else "white")
            M.quad(m, A(xa, y0, z0), A(xb, y0, z0), A(xb, y1, z1), A(xa, y1, z1))
    M.box("roofg", x0 + 0.2, x1 - 0.2, -0.55, 0.55, ZTOP - 0.01, ZTOP + 0.02, faces="top")   # walkway strip

def end_wall(M, xe, sgn):
    gw = rect(-GW, GW, FLOOR, 2.90)
    M.holes("white", PROF, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.22, 0.22, 1.95, 2.65, 0.06)
    M.holes("lining", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("lining", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
    M.holes("lining", XSECT, [gw], lambda u, v: A(xe - sgn * 0.02, u, v))
    ring = rect(-0.62, 0.62, 1.00, 3.12)
    M.ring_wall("skirtb", [A(xe, u, v) for u, v in ring], [A(xe + sgn * 0.25, u, v) for u, v in ring])

# ---------------- interior ----------------
def interior(M, x0, x1, doors, windows, rows, green=False, parts=()):
    M.quad("floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    C = [(-LIN, WTOP)] + [(-y, z) for y, z in CEIL[1:-1]] + [(0.0, CEIL[-1][1])] + [(y, z) for y, z in reversed(CEIL[1:-1])] + [(LIN, WTOP)]
    for (y0, z0), (y1, z1) in zip(C, C[1:]):
        M.quad("ceiling", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.3, s * 0.50, 3.33), A(x1 - 0.3, s * 0.50, 3.33), A(x1 - 0.3, s * 0.72, 3.31), A(x0 + 0.3, s * 0.72, 3.31))
        dom = sbox(x0, 1.25, x1, WTOP)
        for d in doors:
            dom = dom.difference(sbox(d - DW / 2, 1.0, d + DW / 2, DZ[1]))
        for a, b in windows:
            aa, bb = max(a, x0), min(b, x1)
            if bb - aa > 0.05: dom = dom.difference(Polygon(rrect(aa, bb, WZ[0], WZ[1], 0.13, 5)))
        emit(M, "lining", dom, lambda u, v, s=s: A(u, s * LIN, v))
    for xp in parts:
        M.holes("lining", XSECT, [rect(-0.45, 0.45, FLOOR, 2.85)], lambda u, v, xp=xp: A(xp, u, v))
    mat = "seatg" if green else "seat"
    blocks = [(-LIN + 0.05, -LIN + 1.00), (LIN - 1.00, LIN - 0.05)] if not green else [(-LIN + 0.05, -LIN + 1.05), (LIN - 0.60, LIN - 0.05)]
    for xr in rows:
        for ya, yb in blocks:
            M.box("seatbase", xr, xr + 0.50, ya, yb, FLOOR, FLOOR + 0.30, faces="top")
            M.box(mat, xr, xr + 0.55, ya, yb, FLOOR + 0.30, FLOOR + 0.45, faces="top")
            M.box(mat, xr + 0.48, xr + 0.62, ya, yb, FLOOR + 0.45, FLOOR + 1.25, faces="top")

def seat_rows(x0, x1, pitch):
    if x1 - x0 < 0.7: return []
    n = int((x1 - x0 - 0.62) / pitch) + 1
    return [x0 + 0.05 + k * pitch for k in range(n)]

# ---------------- running gear, underfloor, roof gear ----------------
WB, WR0 = 1.05, 0.43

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

def antenna(M, x, h=0.20):
    M.prism("antenna", "z", x, 0.0, 0.035, ZTOP + 0.01, ZTOP + h, n=8)
    M.prism("antenna", "z", x, 0.0, 0.08, ZTOP + 0.01, ZTOP + 0.05, n=8)

def lozenge_panto(M, px, raised=True):
    """Diamond (lozenge) pantograph, PS26 type, simplified: base frame on four insulators, two diamond frames, cross
    tubes and the pan head with its horns."""
    z0 = ZTOP + 0.02
    for dx in (-0.55, 0.55):
        for dy in (-0.45, 0.45):
            M.prism("insul", "z", px + dx, dy, 0.06, z0, z0 + 0.16, n=8)
    zb = z0 + 0.16
    for dy in (-0.45, 0.45):
        M.bar("panto", (px - 0.75, dy, zb + 0.03), (px + 0.75, dy, zb + 0.03), 0.08, 0.06)
    for dx in (-0.75, 0.75):
        M.bar("panto", (px + dx, -0.45, zb + 0.03), (px + dx, 0.45, zb + 0.03), 0.08, 0.06)
    zt = zb + (1.10 if raised else 0.22); zm = (zb + 0.06 + zt) / 2; half = 0.62 if raised else 0.95
    for dy in (-0.42, 0.42):
        pts = [(px, zb + 0.06), (px + half, zm), (px, zt), (px - half, zm)]
        for (xa, za), (xb, zb_) in zip(pts, pts[1:] + pts[:1]):
            M.bar("panto", (xa, dy, za), (xb, dy, zb_), 0.04, 0.04)
    for xx, zz in ((px + half, zm), (px - half, zm), (px, zt)):
        M.bar("panto", (xx, -0.42, zz), (xx, 0.42, zz), 0.035, 0.035)
    M.box("panto", px - 0.75, px + 0.75, -0.30, 0.30, zb + 0.02, zb + 0.08, faces="top")   # base frame and springs
    for dx in (-0.12, 0.12):                      # pan head: two collector strips with bent horns
        M.bar("panto", (px + dx, -0.62, zt + 0.06), (px + dx, 0.62, zt + 0.06), 0.05, 0.03)
        for s in (-1, 1):
            M.bar("panto", (px + dx, s * 0.62, zt + 0.06), (px + dx, s * 0.86, zt - 0.06), 0.04, 0.025)
    M.bar("panto", (px, -0.30, zt), (px, 0.30, zt + 0.05), 0.04, 0.04)

# ---------------- the cab ----------------
# Side profile of the nose on the centre line, off the side-on photo (x back from the nose tip): nearly upright and
# slightly raked face, then a big rounded roll over the top into the roof.
XF = [(0.92, 0.05), (1.05, 0.02), (1.20, 0.004), (1.35, 0.0), (1.55, 0.01), (1.85, 0.045), (2.20, 0.08), (2.60, 0.115),
      (3.00, 0.15), (3.14, 0.17), (3.24, 0.20), (3.33, 0.255), (3.41, 0.34), (3.46, 0.43), (3.50, 0.55),
      (3.54, 0.71), (3.57, 0.88), (3.585, 1.00), (3.595, 1.12)]
D0, T0 = 0.42, 0.55                    # plan view: how far the corners turn back, and where the flat middle ends
NFLAT, NCORN, NST = 12, 22, 22
XLOW = 1.55                            # the nose loft ends here; the plain body side starts
def plan(D, W, t0):
    a = (1 - t0) * W
    pts = [(0.0, t * t0 * W) for t in np.linspace(0, 1, NFLAT)]
    pts += [(D * (1 - np.cos(th)), t0 * W + a * np.sin(th)) for th in np.linspace(0, np.pi / 2, NCORN + 1)[1:]]
    return pts
def plan_dx(D, W, t0, u):
    if W <= 1e-9: return 0.0
    a = (1 - t0) * W; s = (min(u, W) - t0 * W) / a
    return 0.0 if s <= 0 else D * (1 - np.sqrt(max(0.0, 1 - s * s)))
def xf(z): return pchip(z, [p[0] for p in XF], [p[1] for p in XF])
def Dz(z): return D0 * min(1.0, oy(z) / FLAT)

# face layout (front view: u = half width across, z = height)
U_P = 1.00                              # black panel (and the dark hood above it) half width
Z_P0, R_P = 1.28, 0.16                  # bottom of the black panel, radius of its lower corners
Z_P1 = 3.08                             # top of the windscreen frame; dark grey hood above
GL = (0.93, 2.22, 3.04, 0.10)           # windscreen glass: half width, bottom, top, corner radius
CABWIN = [((0.205, 0.68), [(0.235, 0.65)]), ((0.69, 1.45), [(0.72, 0.995), (1.015, 1.42)])]   # cab side windows, frames and glass
CWZ, CGZ = (2.17, 2.80), (2.20, 2.77)

def rr_sdf(u, z, u1, z0, z1, r):
    """Signed distance to a rectangle |u| < u1, z0 < z < z1 with rounded corners (negative inside)."""
    qx = u - (u1 - r); qz = max(z0 + r - z, z - (z1 - r))
    return float(np.hypot(max(qx, 0.0), max(qz, 0.0)) + min(max(qx, qz), 0.0) - r)
def panel_sdf(u, z): return rr_sdf(u, z, U_P, Z_P0, 9.0, R_P)
def glass_sdf(u, z): return rr_sdf(u, z, GL[0], GL[1], GL[2], GL[3])

LEVELS = [0.98, 1.00, 1.01, 1.10, 1.28, 1.30, 1.35, 1.40, 1.44, 1.51, 1.62, 2.02, 2.17, 2.20, 2.22, 2.77, 2.80, 3.04, 3.08, 3.10, 3.46,
          3.50, 3.55, 3.575, 3.59]

def clips():
    au = lambda p: abs(p[1])
    C = [((0.91, 1.01), lambda p: au(p) - 1.06),
         ((Z_P0 - 0.01, 3.60), lambda p: au(p) - U_P),
         ((Z_P0 - 0.01, Z_P0 + R_P + 0.01), lambda p: panel_sdf(au(p), p[2])),
         ((GL[1] - 0.01, GL[2] + 0.01), lambda p: glass_sdf(au(p), p[2]))]
    for (a, b), gl in CABWIN:
        C.append(((CWZ[0] - 0.01, CWZ[1] + 0.01), lambda p, a=a: p[0] - a))
        C.append(((CWZ[0] - 0.01, CWZ[1] + 0.01), lambda p, b=b: p[0] - b))
        for c, d in gl:
            C.append(((CGZ[0] - 0.01, CGZ[1] + 0.01), lambda p, c=c: p[0] - c))
            C.append(((CGZ[0] - 0.01, CGZ[1] + 0.01), lambda p, d=d: p[0] - d))
    return C

def nose_paint(x, y, z, front):
    """front: the triangle lies on the front and corner part of its row (not on the straight side behind it)."""
    u = abs(y)
    if abs(x - XLOW) < 1e-5 and u < oy(z) - 0.005: return "lining"        # bulkhead behind the cab
    if u > 1.12 and CWZ[0] < z < CWZ[1]:                                    # cab side windows
        for (a, b), gl in CABWIN:
            if a < x < b:
                if CGZ[0] < z < CGZ[1] and any(c < x < d for c, d in gl): return "cabgl"
                return "nosep"
    if front and z > Z_P0 and panel_sdf(u, z) < 0:
        if z > Z_P1: return "hood"
        if glass_sdf(u, z) < 0: return "cabgl"
        return "nosep"
    if front and z < 1.00 and u < 1.06: return "skirtb"                        # top of the coupler recess, under the ledge
    if z < Z_BL: return "blue"
    if z < Z_LN: return "line"
    if z > Z_RG - 1e-6 and not front: return "roofg"
    return "white"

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

def row(z):
    W = oy(z); D = Dz(z)
    right = [(xf(z) + dx, y) for dx, y in plan(D, W, T0)]
    x0 = right[-1][0]
    st = [(x, W) for x in np.linspace(x0, XLOW, NST + 1)[1:]]
    left = [(x, -y) for x, y in reversed(right[1:])]
    pts = left + right + st + [(x, -y) for x, y in reversed(st)]
    return pts, x0

def loft(M, zlist):
    rows = [(z,) + row(z) for z in zlist]
    C = clips()
    for (za, Ra, xa), (zb, Rb, xb) in zip(rows, rows[1:]):
        n = len(Ra)
        fs = [f for (lo, hi), f in C if lo - 1e-6 <= za and zb <= hi + 1e-6]
        nfront = 2 * (NFLAT + NCORN) - 1        # points on the front and corner part of a row
        for i in range(n):
            j = (i + 1) % n
            P = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            front = j < nfront and i < nfront - 1
            pieces = [P]
            for f in fs: pieces = [q for p in pieces for q in _clip(p, f)]
            for piece in pieces:
                c = sum(piece) / len(piece)
                m = nose_paint(c[0], c[1], c[2], front)
                for k in range(1, len(piece) - 1): M.tri(m, piece[0], piece[k], piece[k + 1])
    return rows

def face_pt(u, z, off=0.0):
    """Point on the face at signed half width u and height z, moved forward by off."""
    W = oy(z); return A(xf(z) + plan_dx(Dz(z), W, T0, abs(u)) - off, u, z)

def decal(M, mat, pts, off):
    M.fan(mat, [face_pt(u, z, off) for u, z in pts])

def decal_geom(M, mat, g, off):
    """Shapely geometry in (u, z) laid on the face; u is mirrored so it reads correctly from the front."""
    for p in _polys(g):
        outer = [(-a, b) for a, b in list(p.exterior.coords)[:-1]]
        holes = [[(-a, b) for a, b in list(r.coords)[:-1]] for r in p.interiors]
        M.holes(mat, outer, holes, lambda u, v: face_pt(u, v, off))

def ellipse(uc, zc, ru, rz, n=16):
    return [(uc + ru * np.cos(a), zc + rz * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]

def strip_decal(M, mat, u0, u1, z0, z1, off, n=12):
    """Rectangle on the face built as a strip of quads, so it follows the face round the corner."""
    us = np.linspace(u0, u1, n)
    for ua, ub in zip(us, us[1:]):
        P = [face_pt(ua, z0, off), face_pt(ub, z0, off), face_pt(ub, z1, off), face_pt(ua, z1, off)]
        M.quad(mat, *P)

def front_details(M, lights):
    head = "head" if lights == "head" else "headoff"
    tail = "tail" if lights == "tail" else "tailoff"
    # lamp band across the bottom of the black panel: three headlights in the middle, a tail lamp in each outer part
    lb = Polygon(rrect(-0.95, 0.95, 1.30, 1.505, 0.09, 4))
    decal_geom(M, "lampband", lb, 0.006)
    for uc in (-0.32, 0.0, 0.32):
        decal(M, "lampring", [(uc + a, z) for a, z in rrect(-0.115, 0.115, 1.335, 1.47, 0.03, 2)], 0.010)
        decal(M, head, [(uc + a, z) for a, z in rrect(-0.095, 0.095, 1.35, 1.455, 0.025, 2)], 0.013)
    for s in (-1, 1):
        decal(M, tail, [(s * a, z) for a, z in rrect(0.58, 0.90, 1.34, 1.465, 0.04, 3)][::(-1 if s < 0 else 1)], 0.010)
    # thin silver line across the black panel under the windscreen
    strip_decal(M, "lampring", -0.86, 0.86, 2.025, 2.04, 0.005)
    # BOSO VIEW EXPRESS and 255 on the black panel, with the blue wave under VIEW
    t1 = text_geom("BOSO VIEW EXPRESS", 0.056); b1 = t1.bounds
    decal_geom(M, "textw", place(t1, 0.02 - b1[0], 1.85), 0.006)
    t2 = text_geom("255", 0.075); b2 = t2.bounds
    decal_geom(M, "textw", place(t2, 0.76 - b2[2], 1.745), 0.006)
    vw = text_geom("BOSO ", 0.056).bounds[2] - text_geom("BOSO ", 0.056).bounds[0]
    decal_geom(M, "textb", wave_geom(0.02 + vw, 0.17, 1.815, 0.010, w=0.010), 0.006)
    # oval lamp on the hood above the windscreen
    decal(M, "lampring", ellipse(0.0, 3.30, 0.155, 0.05, 24), 0.008)
    decal(M, "headoff", ellipse(0.0, 3.30, 0.13, 0.035, 24), 0.011)

def ledge(M):
    """The shelf across the lower front (two pieces, one each side of the coupler recess), standing 0.14 m proud."""
    z0, z1, out = 1.00, 1.11, 0.16
    for s in (-1, 1):
        us = np.linspace(0.36, 1.04, 12)
        B0 = [face_pt(s * u, z0, -0.002) for u in us]; B1 = [face_pt(s * u, z1, -0.002) for u in us]
        rr = [out * min(1.0, (1.04 - u) / 0.10 + 0.25) for u in us]          # rounds off at the outer end
        F0 = [face_pt(s * u, z0, o) for u, o in zip(us, rr)]; F1 = [face_pt(s * u, z1, o) for u, o in zip(us, rr)]
        for k in range(len(us) - 1):
            M.quad("blue", B1[k], B1[k + 1], F1[k + 1], F1[k])
            M.quad("blue", B0[k], F0[k], F0[k + 1], B0[k + 1])
            M.quad("blue", F0[k], F1[k], F1[k + 1], F0[k + 1])
        for k in (0, len(us) - 1):
            M.quad("blue", B0[k], B1[k], F1[k], F0[k])

def skirt(M):
    """Blue skirt under the nose, standing ahead of the body face; dark recess with the coupler at its top front."""
    zs = [0.09, 0.14, 0.22, 0.32, 0.40, 0.45, 0.50, 0.58, 0.70, 0.82, 0.93]   # top 1 cm inside the body: no slit under it
    Ws = lambda z: float(np.interp(z, [0.09, 0.40, 0.93], [1.20, 1.30, 1.34]))
    xs = lambda z: -0.14 + (0.03 if z < 0.12 else 0.0)
    xr = lambda z: 0.72 + (z - 0.09) * (1.42 - 0.72) / (0.915 - 0.09)
    Ds = 0.50
    rows = []
    for z in zs:
        R = [(xs(z) + dx, y) for dx, y in plan(Ds, Ws(z), 0.50)]
        R = [(x, -y) for x, y in reversed(R[1:])] + R + [(xr(z), Ws(z)), (xr(z), -Ws(z))]
        rows.append((z, R))
    zr = lambda u: float(np.interp(u, [0.0, 0.60, 0.72, 2.0], [0.45, 0.45, 0.58, 0.58]))   # recess bottom, deeper in the middle
    cuts = [lambda p: abs(p[1]) - 1.02, lambda p: p[2] - zr(abs(p[1])), lambda p: abs(p[1]) - 0.60, lambda p: abs(p[1]) - 0.72]
    for (za, Ra), (zb, Rb) in zip(rows, rows[1:]):
        n = len(Ra)
        for i in range(n):
            j = (i + 1) % n
            P4 = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            pieces = [P4]
            for f in cuts: pieces = [q for pc in pieces for q in _clip(pc, f)]
            for pc in pieces:
                c = sum(pc) / len(pc); u = abs(c[1])
                back = i >= n - 2 and abs(c[0] - xr(c[2])) < 0.02
                if back: m = "skirtb"
                elif c[2] > zr(u) and u < 1.02 and c[0] < 0.40: m = "skirtb"
                else: m = "blue"
                for k in range(1, len(pc) - 1): M.tri(m, pc[0], pc[k], pc[k + 1])
    M.holes("skirtb", rows[0][1], [], lambda x, y: A(x, y, rows[0][0]))
    M.holes("skirtb", rows[-1][1], [], lambda x, y: A(x, y, rows[-1][0]))
    M.box("coupler", -0.30, 0.60, -0.12, 0.12, 0.68, 0.84)
    M.box("dark", -0.34, -0.24, -0.17, 0.17, 0.63, 0.89)
    for s in (-1, 1):                        # air hoses and cocks either side of the coupler
        M.box("dark", -0.16, -0.10, s * 0.30, s * 0.40, 0.62, 0.86)
        M.box("equip2", -0.16, -0.12, s * 0.62, s * 0.80, 0.62, 0.82)

def build_cab(M, lights):
    lo = sorted(set([round(z, 3) for z in np.arange(0.92, 3.10, 0.06)] + [z for z in LEVELS if z <= 3.10] + [ZB]))
    up = sorted(set([round(z, 3) for z in np.arange(3.10, 3.58, 0.02)] + [z for z in LEVELS if z > 3.10] +
                    [3.58, 3.585, 3.59, ZTOP]))
    zl = sorted(set(lo + up))
    zl = [z for k, z in enumerate(zl) if k == 0 or z - zl[k - 1] > 0.0025]
    rows = loft(M, zl)
    z0, R0, _ = rows[0]
    M.holes("black", R0, [], lambda x, y: A(x, y, z0))
    front_details(M, lights)
    ledge(M)
    skirt(M)
    # cab inside: raised floor, desk under the windscreen, wipers
    M.box("dark", 0.40, 1.50, -1.10, 1.10, 1.70, 1.75, faces="top")
    M.box("desk", 0.42, 1.05, -1.05, 1.05, 1.75, 2.18, faces="top")
    M.box("seatg", 1.10, 1.50, -0.85, -0.35, 1.75, 2.30, faces="top")
    for u0, u1 in ((0.10, 0.62), (-0.62, -0.10)):
        M.bar("dark", face_pt(u0, 2.25, 0.012), face_pt(u1, 2.27, 0.012), 0.022, 0.012)
    antenna(M, 2.28)

# ---------------- cars ----------------
CAB_BODY, MID_LEN = 20.75, 20.5
CAB_LEN = CAB_BODY + 0.25
CREW = (1.65, 2.21)
X_DOOR1 = 3.005                          # door behind the cab (2.51 to 3.50)
YEL1 = (2.42, 4.60)                      # yellow panel round it
WIN0 = 4.65                              # the long window starts here

def cab_car(number, lights, two_doors):
    """Cab car with the nose at x = 0. Car 9 (KuHa 255) has a second door at the gangway end; car 1 (KuHa 254) one."""
    M = Mesh()
    build_cab(M, lights)
    doors = [(X_DOOR1, 1)]; yellow = [YEL1]
    logos = view_logo(X_DOOR1 + DW / 2, 1, number)
    if two_doors:
        d2 = CAB_BODY - 0.95
        doors.append((d2, -1)); yellow.append((d2 - DW / 2 - 1.00, d2 + DW / 2 + 0.09))
        logos += view_logo(d2 - DW / 2, -1, number)
        wins = [(WIN0, d2 - DW / 2 - 1.15)]
        rows = seat_rows(WIN0 + 0.10, wins[0][1] - 0.20, 0.97); parts = (2.30, WIN0 - 0.05, wins[0][1] + 0.05)
    else:
        wins = [(WIN0, CAB_BODY - 0.45)]
        rows = seat_rows(WIN0 + 0.10, CAB_BODY - 0.40, 0.97); parts = (2.30, WIN0 - 0.05)
    dc = [d for d, _ in doors]
    paints = livery_paints(yellow)
    for s in (-1, 1):
        dec = logos if s < 0 else text_items_mirrored_logos(logos)
        side(M, s, XLOW, CAB_BODY, dc, wins, paints, domain=sbox(XLOW, ZB, CAB_BODY, ZS), crew=CREW, decals=dec)
    roof(M, XLOW, CAB_BODY, yellow)
    end_wall(M, CAB_BODY, 1)
    M.quad("black", A(XLOW, -1.36, ZB), A(CAB_BODY, -1.36, ZB), A(CAB_BODY, 1.36, ZB), A(XLOW, 1.36, ZB))
    interior(M, 2.30, CAB_BODY, dc, wins, rows, parts=parts)
    boxes = [(5.6, 7.4, 0.44), (7.7, 9.8, 0.42), (10.1, 11.3, 0.50), (11.6, 13.4, 0.46), (13.7, 15.6, 0.44)]
    under(M, 2.2, CAB_BODY, boxes, (3.455, CAB_BODY - 2.93), False)
    M.box("equip", 1.45, 2.20, -1.20, 1.20, 0.45, ZB)
    M.box("coupler", CAB_BODY, CAB_LEN, -0.12, 0.12, 0.70, 0.86)
    return M, door_leaves(doors)

def text_items_mirrored_logos(logos):
    """On the +y side each item (number, VIEW, wave) is mirrored about its own centre, so it reads left to right from
    that side and the number still sits next to its door, as on the photos of both sides."""
    from shapely import affinity
    out = []
    for m, g in logos:
        b = g.bounds; out.append((m, affinity.scale(g, -1, 1, origin=((b[0] + b[2]) / 2, 0))))
    return out

# intermediate cars: one door near one end (A = the car 1 end, B = the car 9 end), the long window over the rest
MIDS = {
    "moha_254_2": dict(end="B", panto=True,  toilet=True,  green=False, motored=True),
    "moha_255_3": dict(end="A", panto=False, toilet=False, green=False, motored=True),
    "saro_255":   dict(end="B", panto=False, toilet=False, green=True,  motored=False),
    "saha_254":   dict(end="A", panto=False, toilet=True,  green=False, motored=False),
    "saha_255":   dict(end="B", panto=False, toilet=False, green=False, motored=False),
    "moha_254_7": dict(end="A", panto=False, toilet=True,  green=False, motored=True),
    "moha_255_8": dict(end="B", panto=True,  toilet=False, green=False, motored=True),
}

def mid_car(kind, number):
    T = MIDS[kind]; M = Mesh()
    x0, x1 = 0.25, 20.25
    L = MID_LEN
    # laid out from the door end, then mirrored for doors at the B end
    d = 1.20; yel = (d - DW / 2 - 0.09, d + DW / 2 + 1.00)
    w0 = 4.40 if T["toilet"] else 2.85; w1 = 19.75
    mir = (lambda x: L - x) if T["end"] == "B" else (lambda x: x)
    dd = mir(d); sg = 1 if T["end"] == "A" else -1
    yellow = [tuple(sorted((mir(yel[0]), mir(yel[1]))))]
    wins = [tuple(sorted((mir(w0), mir(w1))))]
    logos = view_logo(dd + sg * DW / 2, sg, number)
    paints = livery_paints(yellow)
    for s in (-1, 1):
        dec = logos if s < 0 else text_items_mirrored_logos(logos)
        side(M, s, x0, x1, [dd], wins, paints, decals=dec)
    roof(M, x0, x1, yellow)
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    M.quad("black", A(x0, -1.36, ZB), A(x1, -1.36, ZB), A(x1, 1.36, ZB), A(x0, 1.36, ZB))
    wa, wb = wins[0]
    pitch = 1.16 if T["green"] else 0.97
    rows = seat_rows(wa + 0.10, wb - 0.15, pitch)
    parts = (mir(yel[1] + 0.05),) + ((mir(w0 - 0.05),) if T["toilet"] else ())
    interior(M, x0, x1, [dd], wins, rows, green=T["green"], parts=parts)
    boxes = [(5.0, 7.4, 0.40), (7.7, 9.6, 0.44), (9.9, 12.0, 0.40), (12.3, 15.4, 0.44)]
    under(M, x0, x1, boxes, (x0 + 2.93, x1 - 2.93), T["motored"])
    if T["panto"]:
        pxp = mir(L - 3.40)                    # over the bogie at the end away from the door (position not checked)
        lozenge_panto(M, pxp, True)
        ca, cb = sorted((pxp + (0.8 if T["end"] == "A" else -0.8), mir(L - 0.45)))
        M.box("roofg", ca, cb, 0.32, 0.38, ZTOP + 0.01, ZTOP + 0.06, faces="top")   # cable run to the car end
    return M, door_leaves([(dd, sg)])

FORMATION = [   # front to rear: car 1 (KuHa 254, Tokyo end) leads
    ("car01_kuha_254", lambda: cab_car(1, "head", False), False, CAB_LEN, "KuHa 254 (Tc'), cab leading, headlamps on"),
    ("car02_moha_254", lambda: mid_car("moha_254_2", 2), False, MID_LEN, "MoHa 254 (M2), pantograph, toilet"),
    ("car03_moha_255", lambda: mid_car("moha_255_3", 3), False, MID_LEN, "MoHa 255 (M1)"),
    ("car04_saro_255", lambda: mid_car("saro_255", 4), False, MID_LEN, "SaRo 255 (Ts), Green car"),
    ("car05_saha_254", lambda: mid_car("saha_254", 5), False, MID_LEN, "SaHa 254 (T2), toilet"),
    ("car06_saha_255", lambda: mid_car("saha_255", 6), False, MID_LEN, "SaHa 255 (T1)"),
    ("car07_moha_254", lambda: mid_car("moha_254_7", 7), False, MID_LEN, "MoHa 254 (M2), toilet"),
    ("car08_moha_255", lambda: mid_car("moha_255_8", 8), False, MID_LEN, "MoHa 255 (M1), pantograph"),
    ("car09_kuha_255", lambda: cab_car(9, "tail", True), True, CAB_LEN, "KuHa 255 (Tc), cab at the rear, turned round, tail lamps on"),
]

def main(out, only=None):
    os.makedirs(out, exist_ok=True)
    form = []; total = 0
    for name, fn, flip, length, desc in FORMATION:
        if only and name not in only: continue
        M, leaves = fn()
        n, dn = write_car(os.path.join(out, name + ".glb"), name, M, leaves, generator="JP Trains low poly builder (255 series)")
        total += n
        form.append(dict(file=name, flip=flip, gap=0.0, length=length, doors=dn, desc=desc))
        print(f"{name:18s} {n:6d} triangles, {len(dn)} door leaves")
    if not only: json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1)
    print("total", total)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2:] or None)
