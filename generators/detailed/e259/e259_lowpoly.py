"""JR East E259 series "Narita Express" (N'EX), simplified low poly, 12 cars as two 6-car units coupled (6+6).
Same style as the earlier JP Trains low poly sets (flat colour panels, see-through windows, a basic lit interior, blocky
running gear), and every passenger door leaf is its own node that can be opened (door_glb.py).

Figures (Japanese and English Wikipedia, JR東日本E259系電車 / E259 series): cab cars 21,430 mm over couplers, intermediate
cars 20,500 mm, body width 2,946 mm (2,976 mm at the widest on the cab cars), roof about 3,655 mm, cab top 4,052.5 mm,
floor 1,140 mm, single-leaf sliding doors 935 mm wide (two a side on ordinary cars, one on the Green car), 860 mm wheels,
2,100 mm bogie wheelbase. Unit formation from the Tokyo end: 1 KuHa E258, 2 MoHa E258, 3 MoHa E259 (one PS33D
pantograph), 4 MoHa E258-500, 5 MoHa E259-500 (two, one a spare), 6 KuRo E259 (Green car, Narita Airport end).
Side layout, heights, the nose profile and the front were traced from the user's elevation drawing of the six cars
(44.83 px per metre up, 45.95 px per metre along) and its enlarged cab view (90.3 px per metre).

Units are metres. Built Z up. Cab cars: the face at x = 0 on the centre line, body to x = 21.0, rear coupler to 21.25, front
coupler head 0.25 ahead of the face. Intermediate cars: x = 0 to 20.5 coupler to coupler, body 0.25 to 20.25.
Sides: R is +y in build coordinates, L is -y (left and right when facing the car's x = 0 end from inside, which is the
direction of travel for cars that are not turned round).
usage: python e259_lowpoly.py OUTDIR"""
import sys, os, json
import numpy as np
from lowpoly_kit import MAT, Mesh, A, rect, rrect, clipz, loop, insert_z, panto as kit_panto
from door_glb import write_car
import decals as DC

MAT.update({
    "white":   dict(c=(242, 243, 240), metal=0.0, rough=0.42),
    "red":     dict(c=(208, 28, 44), metal=0.0, rough=0.42),      # N'EX red on the roof shoulders
    "band":    dict(c=(26, 26, 28), metal=0.1, rough=0.35),       # black window band
    "roof":    dict(c=(132, 127, 121), metal=0.15, rough=0.7),    # grey roof top, as in the photo from above
    "cap":     dict(c=(48, 52, 58), metal=0.3, rough=0.3),        # dark cab top, as on the current black-nose N'EX
    "nosep":   dict(c=(40, 43, 50), metal=0.15, rough=0.4),       # dark panel down the nose (the gangway door)
    "glass":   dict(c=(46, 64, 58), metal=0.2, rough=0.05, alpha=0.45),
    "cabgl":   dict(c=(40, 50, 56), metal=0.3, rough=0.05, alpha=0.88),
    "display": dict(c=(52, 62, 58), metal=0.1, rough=0.3),
    "lampblk": dict(c=(20, 20, 22), metal=0.2, rough=0.3),
    "headoff": dict(c=(196, 200, 204), metal=0.6, rough=0.2),
    "skirtb":  dict(c=(30, 30, 33), metal=0.1, rough=0.6),
    "coupler": dict(c=(70, 72, 76), metal=0.5, rough=0.45),
    "leaf":    dict(c=(236, 237, 234), metal=0.0, rough=0.42),    # door leaves, a touch greyer than the body
    "doorln":  dict(c=(150, 152, 156), metal=0.2, rough=0.5),     # door outline and crew door seam
    "seat":    dict(c=(72, 80, 100), metal=0.0, rough=0.85),      # ordinary seats, colour approximate
    "seatg":   dict(c=(112, 76, 54), metal=0.0, rough=0.7),       # Green car seats, colour approximate
    "seatbase": dict(c=(120, 122, 126), metal=0.3, rough=0.5),
    "floor":   dict(c=(128, 122, 114), metal=0.0, rough=0.85),
    "lining":  dict(c=(232, 230, 224), metal=0.0, rough=0.65),
    "ceiling": dict(c=(246, 245, 240), metal=0.0, rough=0.7),
    "antenna": dict(c=(226, 228, 230), metal=0.3, rough=0.4),
    "nexwhite": dict(c=(238, 239, 236), metal=0.0, rough=0.4),    # N'EX lettering on the nose
    "nexgrey": dict(c=(150, 156, 162), metal=0.1, rough=0.45),    # aircraft and its trail on the nose
    "lampring": dict(c=(150, 154, 160), metal=0.7, rough=0.25),   # bright ring round each lamp unit
    "tailoff": dict(c=(34, 26, 28), metal=0.3, rough=0.2),        # tail lamp strip when not lit (barely shows)
})

# ---------------- body section ----------------
ZB, FLOOR = 0.92, 1.14
HALF = [(1.38, 0.92), (1.40, 1.05), (1.473, 1.15), (1.473, 3.08), (1.45, 3.15), (1.41, 3.23), (1.35, 3.32), (1.21, 3.46),
        (1.11, 3.52), (1.02, 3.56), (0.62, 3.63), (0.0, 3.655)]
PROF = loop(HALF)
FLAT, ZF0, ZF1 = 1.473, 1.15, 3.08
HZ = [z for _, z in HALF[:4]]; HY = [y for y, _ in HALF[:4]]
def pchip(x, xs, ys):
    """Monotone cubic interpolation (Fritsch and Carlson): passes through every measured point like a straight-line
    interpolation, but without a kink at each point, so the surfaces lofted from these curves stay smooth."""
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
def oy(z): return pchip(z, HZ, HY)
BAND = (1.78, ZF1)                # black window band
WZ = (1.80, 2.57)                 # windows (745 mm glass)
DZ = (1.15, 3.05)                 # doorway
DW = 0.935                        # door width
DI = 0.05                         # door leaf set back from the outer skin
LIN = 1.37                        # inside face of the side wall
CEIL = [(LIN, 2.95), (1.20, 3.20), (0.80, 3.33), (0.0, 3.38)]
XSECT = [(-LIN, FLOOR)] + [(LIN, FLOOR)] + CEIL + [(-y, z) for y, z in reversed(CEIL[:-1])]
GW = 0.45
RED_Z = 3.56                      # red shoulder up to here, grey roof above
CABWHITE_Z = 3.52                 # (unused now: the cab cars are white up to the grey roof top back to the window band, as drawn)

# cab section above the body shoulder, from the enlarged front view (half width, height)
CABH = [(1.21, 3.46), (1.18, 3.50), (1.15, 3.55), (1.13, 3.59), (1.11, 3.64), (1.075, 3.68), (1.04, 3.73), (1.01, 3.77),
        (0.96, 3.82), (0.89, 3.86), (0.80, 3.90), (0.68, 3.95), (0.54, 3.99), (0.32, 4.04), (0.03, 4.055)]
UPW = [(1.473, 3.08), (1.45, 3.15), (1.41, 3.23), (1.35, 3.32)] + CABH
def W_up(z): return pchip(z, [p[1] for p in UPW], [p[0] for p in UPW])

# ---------------- small helpers ----------------
def strips(M, mat, s, x0, x1, z0, z1, off=0.0):
    zs = [z0] + [z for z in HZ if z0 + 1e-6 < z < z1 - 1e-6] + [z1]
    for a, b in zip(zs, zs[1:]):
        ya, yb = s * (oy(a) + off), s * (oy(b) + off)
        M.quad(mat, A(x0, ya, a), A(x1, ya, a), A(x1, yb, b), A(x0, yb, b))

def flat(M, mat, s, poly, holes=(), off=0.0):
    M.holes(mat, poly, list(holes), lambda u, v: A(u, s * (FLAT + off), v))

def roof(M, x0, x1, cabwhite=False):
    top = [p for p in PROF if p[1] >= ZF1 - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        zm = max(z0, z1)
        m = "roof" if min(z0, z1) >= RED_Z - 1e-6 else ("white" if cabwhite else "red")
        M.quad(m, A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))

def side(M, s, x0, x1, doors, band=None, windows=(), crew=None, display=True):
    """One side wall from x0 to x1: lower tumblehome, flat wall with door openings notched in from the bottom and the
    windows cut out, black window band painted on, door reveals. doors: list of door centres."""
    strips(M, "white", s, x0, x1, ZB, ZF0)
    out = [(x0, ZF0)]
    for d in sorted(doors):
        a, b = d - DW / 2, d + DW / 2
        out += [(a, ZF0), (a, DZ[1]), (b, DZ[1]), (b, ZF0)]
    out += [(x1, ZF0), (x1, ZF1), (x0, ZF1)]
    holes = [rrect(a, b, WZ[0], WZ[1], 0.05, 2) for a, b in windows]
    flat(M, "white", s, out, holes)
    for h in holes:
        M.ring_wall("lining", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.02), v) for u, v in h])
    if band:
        flat(M, "band", s, rect(band[0], band[1], BAND[0], BAND[1]), holes, off=0.004)
        if display:     # small destination display at the forward top corner of the band
            flat(M, "display", s, rrect(band[0] + 0.05, band[0] + 0.62, 2.88, 3.02, 0.03, 1), off=0.007)
    for d in doors:     # reveals round the doorway, from the skin back to the inside wall
        a, b = d - DW / 2, d + DW / 2
        for xe in (a, b):
            M.quad("lining", A(xe, s * FLAT, DZ[0]), A(xe, s * FLAT, DZ[1]), A(xe, s * LIN, DZ[1]), A(xe, s * LIN, DZ[0]))
        for z in DZ:
            M.quad("lining" if z == DZ[1] else "doorln", A(a, s * FLAT, z), A(b, s * FLAT, z), A(b, s * LIN, z), A(a, s * LIN, z))
        # thin grey outline round the doorway on the skin, as drawn
        for poly in (rect(a - 0.03, a, DZ[0], DZ[1] + 0.03), rect(b, b + 0.03, DZ[0], DZ[1] + 0.03), rect(a, b, DZ[1], DZ[1] + 0.03)):
            flat(M, "doorln", s, poly, off=0.004)
    if crew:            # crew door, painted outline and window (crew doors are not openable)
        a, b = crew
        for poly in (rect(a, a + 0.025, 1.12, 2.95), rect(b - 0.025, b, 1.12, 2.95), rect(a, b, 2.925, 2.95), rect(a, b, 1.12, 1.145)):
            flat(M, "doorln", s, poly, off=0.004)
        flat(M, "band", s, rrect(a + 0.08, b - 0.08, 2.16, 2.76, 0.04, 1), off=0.005)
        flat(M, "doorln", s, rect(a - 0.10, a - 0.07, 1.40, 2.60), off=0.006)      # grab rails either side
        flat(M, "doorln", s, rect(b + 0.07, b + 0.10, 1.40, 2.60), off=0.006)

def leaf_mesh(s, wo=0.0):
    """Single-leaf sliding door, built round its own origin: the centre of the leaf, on the leaf's outer face."""
    M = Mesh(); h = DW / 2 - 0.005; hz = (DZ[1] - DZ[0]) / 2 - 0.005; zc = (DZ[0] + DZ[1]) / 2
    win = rrect(wo - 0.23, wo + 0.23, 1.78 - zc, 2.81 - zc, 0.06, 2)
    M.holes("leaf", rrect(-h, h, -hz, hz, 0.06, 2), [win], lambda u, v: A(u, 0.0, v))
    M.fan("glass", [A(u, -s * 0.005, v) for u, v in win])
    return M

def door_leaves(doors, prefix_index=1):
    """doors: list of (centre, slide direction +1/-1). Leaves on both sides, numbered from the x = 0 end."""
    L = []
    for k, (d, sg) in enumerate(sorted(doors)):
        for s, sd in ((-1, "L"), (1, "R")):
            y = s * (FLAT - DI)
            zc = (DZ[0] + DZ[1]) / 2
            closed = (d, y, zc); opn = (d + sg * (DW + 0.03), y, zc)
            L.append(dict(name=f"door_{sd}{k + prefix_index}", mesh=leaf_mesh(s, -sg * 0.09), closed=closed, open=opn, side=sd, index=k + 1))
    return L

def end_wall(M, xe, sgn):
    """Car end with a gangway door and dark bellows."""
    gw = rect(-GW, GW, FLOOR, 2.95)
    M.holes("white", PROF, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.22, 0.22, 2.00, 2.75, 0.06)
    M.holes("lining", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("lining", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
    xb = xe + sgn * 0.25
    ring = rect(-0.62, 0.62, 1.00, 3.15)
    M.ring_wall("skirtb", [A(xe, u, v) for u, v in ring], [A(xb, u, v) for u, v in ring])

# ---------------- interior ----------------
def interior(M, x0, x1, doors, windows, rows, green=False, parts=()):
    """Floor, ceiling with light strips, inside walls with the windows cut out and the doorways notched, seat rows
    (2+2 ordinary, 2+1 Green), and partitions between the saloon and the vestibules (each with a door opening)."""
    M.quad("floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    C = [(-LIN, 2.95)] + [(-y, z) for y, z in CEIL[1:-1]] + [(0.0, 3.38)] + [(y, z) for y, z in reversed(CEIL[1:-1])] + [(LIN, 2.95)]
    for (y0, z0), (y1, z1) in zip(C, C[1:]):
        M.quad("ceiling", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
    for s in (-1, 1):
        M.quad("lightstrip", A(x0 + 0.3, s * 0.50, 3.355), A(x1 - 0.3, s * 0.50, 3.355), A(x1 - 0.3, s * 0.72, 3.34), A(x0 + 0.3, s * 0.72, 3.34))
        out = [(x0, 1.25)]
        for d in sorted(doors):
            a, b = d - DW / 2, d + DW / 2
            if a <= x0 or b >= x1: continue
            out += [(a, 1.25), (a, DZ[1]), (b, DZ[1]), (b, 1.25)]
        out += [(x1, 1.25), (x1, 2.95), (x0, 2.95)]
        holes = [rrect(a, b, WZ[0], WZ[1], 0.05, 2) for a, b in windows if a > x0 + 1e-6 and b < x1 - 1e-6]
        M.holes("lining", out, holes, lambda u, v, s=s: A(u, s * LIN, v))
    for xp in parts:
        M.holes("lining", XSECT, [rect(-0.45, 0.45, FLOOR, 2.85)], lambda u, v, xp=xp: A(xp, u, v))
    mat = "seatg" if green else "seat"
    blocks = [(-LIN + 0.05, -LIN + 1.00), (LIN - 1.00, LIN - 0.05)] if not green else [(-LIN + 0.05, -LIN + 1.00), (LIN - 0.55, LIN - 0.05)]
    for xr in rows:            # backs towards +x
        for ya, yb in blocks:
            M.box("seatbase", xr, xr + 0.50, ya, yb, FLOOR, FLOOR + 0.30, faces="top")
            M.box(mat, xr, xr + 0.55, ya, yb, FLOOR + 0.30, FLOOR + 0.45, faces="top")
            M.box(mat, xr + 0.48, xr + 0.62, ya, yb, FLOOR + 0.45, FLOOR + 1.20, faces="top")

def seat_rows(x0, x1, pitch):
    n = int((x1 - x0 - 0.62) / pitch) + 1
    return [x0 + 0.05 + k * pitch for k in range(n)]

# ---------------- running gear, underfloor, roof ----------------
WB, WR0 = 1.05, 0.43

def bogie(M, bc, motored):
    """Blocky bolsterless bogie, round wheels on 1,067 mm gauge (treads 0.50 to 0.62 m out), 2,100 mm wheelbase."""
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.32, 0.64), (bc - 0.60, 0.64), (bc - 0.42, 0.50), (bc + 0.42, 0.50), (bc + 0.60, 0.64),
                               (bc + 1.32, 0.64), (bc + 1.32, 0.82), (bc - 1.32, 0.82)], s * 0.90, s * 1.04)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, WR0 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR0, s * 0.50), rim(WR0, s * 0.62))
            M.fan("wheel", rim(WR0, s * 0.62))
            M.fan("wheel", rim(WR0 + 0.03, s * 0.50))
            M.box("dark", wx - 0.16, wx + 0.16, s * 0.86, s * 1.10, 0.32, 0.55)
        M.box("rubber", bc - 0.24, bc + 0.24, s * 0.72, s * 1.18, 0.82, 0.90, faces="top")
        M.bar("dark", (bc + 0.55, s * 1.08, 0.60), (bc + 0.30, s * 1.16, 0.86), 0.07, 0.07)     # yaw damper
    M.box("bogie", bc - 0.28, bc + 0.28, -0.90, 0.90, 0.56, 0.74)
    for wx in (bc - WB, bc + WB):
        M.prism("wheel", "y", wx, WR0, 0.08, -0.90, 0.90, n=6, caps=False)
    if motored:
        for side_ in (-1, 1): M.box("dark", bc + side_ * 0.42, bc + side_ * 0.88, -0.45, 0.45, 0.30, 0.62)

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

def antenna(M, x, y=0.0, h=0.20):
    M.prism("antenna", "z", x, y, 0.045, 3.64, 3.64 + h, n=6)
    M.prism("antenna", "z", x, y, 0.09, 3.63, 3.67, n=6)

def roof_box(M, x, w=0.18, l=0.36):
    M.box("roof", x - l / 2, x + l / 2, -w, w, 3.64, 3.72, faces="top")
    for s in (-1, 1): M.box("roof", x - l / 2, x + l / 2, s * 0.10 - 0.02, s * 0.10 + 0.02, 3.62, 3.64, faces="top")

def panto(M, px, raised, turned=False):
    """PS33D single arm pantograph (kit pantograph, set on the 3.655 m roof). turned: knee towards -x."""
    T = Mesh(); kit_panto(T, 0.0, raised)
    def f(p): return A((-p[0] if turned else p[0]) + px, p[1], p[2] - 0.08)
    T.mapped(f)
    for m, L in T.t.items(): M.t[m] += L

# ---------------- the nose ----------------
# Centre line of the face from the enlarged side view: the face is all but upright to 3.08 m, then the windscreen leans
# back to the top of the cap (4.055 m, 1.9 m behind the face). (height, set-back)
XF = [(0.92, 0.015), (1.40, 0.0), (2.60, 0.0), (3.08, 0.03), (3.16, 0.04), (3.30, 0.14), (3.40, 0.24), (3.49, 0.35),
      (3.57, 0.46), (3.65, 0.57), (3.72, 0.68), (3.77, 0.78), (3.83, 0.89), (3.87, 1.00), (3.90, 1.11), (3.95, 1.22),
      (3.97, 1.32), (3.99, 1.43), (4.01, 1.54), (4.04, 1.65), (4.055, 1.95)]
def xf(z): return pchip(z, [p[0] for p in XF], [p[1] for p in XF])
# where the top of the cab comes down to the body roof behind the cab (height, x), from the side view
XR = [(3.46, 4.36), (3.655, 4.36), (3.70, 4.24), (3.76, 4.02), (3.82, 3.81), (3.87, 3.59), (3.91, 3.38), (3.95, 3.16),
      (3.99, 2.85), (4.04, 2.50), (4.055, 2.20)]
def xclose(z): return 4.36 if z <= 3.46 else pchip(z, [p[0] for p in XR], [p[1] for p in XR])
DN = 1.56        # how far the corners turn back, at full width (plan view); measured off your three-quarter photo:
PN = 3.2         # the lamps sit 0.15 to 0.42 m behind the edge of the black panel. Shape of the turn: x = xf + DN (u / W)^PN
XLOW = 2.38      # the lower nose (below the shoulder) ends here, where the side wall with the crew door starts
# columns across the face, as fractions of the half width: the panel edge (0.67 m), the lamp (0.83 to 1.05 m)
TCOL = [0.0, 0.15, 0.30, 0.42, 0.455, 0.5635, 0.584, 0.692, 0.713, 0.80, 0.88, 0.95, 1.0]
LAMP = dict(u=(0.83, 1.05), ui=(0.86, 1.02), z=(2.05, 2.69), zi=(2.10, 2.64))
def gl_edge(z): return 0.67 + 0.18 * max(0.0, min(1.0, (z - 3.18) / 0.75))     # edge of the windscreen in the front view
SIL = [(0.4, 3.50), (0.6, 3.64), (0.9, 3.83), (1.2, 3.94), (1.6, 4.03), (2.0, 4.055), (2.6, 4.04), (3.2, 3.94), (3.8, 3.82), (4.3, 3.69)]
def sil(x): return pchip(x, [p[0] for p in SIL], [p[1] for p in SIL])

def _dense(c, step=0.05):
    out = [c[0]]
    for a, b in zip(c, c[1:]):
        k = max(1, int(np.ceil((b - a) / step - 1e-9)))
        out += [a + (b - a) * i / k for i in range(1, k + 1)]
    return out
TCOLD = _dense(TCOL)                 # the face columns, with extra columns so no facet spans more than 5% of the width
IPAN = TCOLD.index(0.455)            # the edge of the black panel
def cols_up(z, W):
    ge = gl_edge(z); a, b = min(ge / W, 0.93), min((ge + 0.13) / W, 0.965)
    n = len(TCOLD)
    return list(np.linspace(0, a, IPAN + 1)) + list(np.linspace(b, 1.0, n - IPAN - 1))
def cols(z, W):
    """Column fractions across the face. Below the windscreen they follow the panel and lamp edges; from the windscreen
    up they follow the glass edge and the pillar beside it, so those edges run straight up the face. Between 3.08 and
    3.17 m the columns slide from one set to the other over several rows."""
    if z <= ZF1: return TCOLD
    if z >= 3.17: return cols_up(z, W)
    f = (z - ZF1) / (3.17 - ZF1); f = f * f * (3 - 2 * f)
    return [(1 - f) * p + f * q for p, q in zip(TCOLD, cols_up(z, W))]

def row(z, W, D, xc):
    """Closed plan outline at height z: round the face from the left side to the right side, back along the right side to
    xc, across and forward along the left side. Points as (x, y)."""
    right = [(xf(z) + D * t ** PN, t * W) for t in cols(z, W)]
    left = [(x, -y) for x, y in reversed(right[1:])]
    # fixed stations along the cab sides, so the side windows and the tail of the cab top can be painted where they end;
    # stations outside this row's run collapse onto its ends (those faces have no area and are dropped)
    xc0 = right[-1][0]
    cl = lambda v, a, b: min(max(v, a), b)
    st = list(np.linspace(xc0, xc, 8)[1:-1]) if xc > xc0 else [xc] * 6   # evenly spaced along the side
    return left + right + [(x, W) for x in st] + [(xc, W), (xc, -W)] + [(x, -W) for x in reversed(st)]

WIN_TOP = 3.82
# The line where the dark cab top and side windows meet the white side: one smooth curve, as in your photo, from the foot
# of the windscreen pillar (x 0.3 m, 3.18 m up) sweeping up and back to the end of the cab (x 4.36 m), where it meets the
# top of the white side of the car behind at 3.56 m. All of the raised cab top above it is dark.
ZB0, ZB1, XB0, XB1, KB = 3.18, 3.56, 0.3, 4.36, 1.3
WIN_END = 3.3      # rear end of the side window glass; behind it the dark area is the painted cab top
def zb_of(x):
    f = max(0.0, min(1.0, (x - XB0) / (XB1 - XB0)))
    return ZB0 + (ZB1 - ZB0) * (1 - (1 - f) ** KB)
def xb_of(z):
    if z <= ZB0: return XB0
    if z >= ZB1: return 99.0
    g = (z - ZB0) / (ZB1 - ZB0)
    return XB0 + (XB1 - XB0) * (1 - (1 - g) ** (1 / KB))

def nose_paint(x, y, z, lights, xcorner):
    u = abs(y)
    on_face = x < xcorner + 1e-6
    if z < 3.18:
        if on_face and u < 0.67: return "nosep"
        # the headlights are modelled on top of the white cheek (see branding below)
        return "white"
    ge = gl_edge(z)
    if z < 3.94 and on_face and u < ge: return "cabgl"
    if z < 3.94 and on_face and u < ge + 0.13: return "cap"     # dark corner pillar (your photo)
    # dark cab top above the window tops; below it the side window down to the one smooth curve; white under that.
    # Both edges run along the mesh (a row, and the column and station that follow the curve), so they are clean lines
    if z >= WIN_TOP - 1e-6: return "cap"
    if z >= zb_of(x) - 1e-4: return "cabgl" if x < WIN_END - 1e-6 else "cap"
    return "white"

def _clip(poly, f):
    """Split a planar-ish polygon where the scalar f changes sign; the cut points are interpolated along the edges, so
    two faces sharing an edge get the same cut point and the line runs on without gaps."""
    v = [f(p) for p in poly]
    if all(t >= 0 for t in v) or all(t <= 0 for t in v): return [poly]
    pos, neg = [], []
    for k in range(len(poly)):
        p, q, a, b = poly[k], poly[(k + 1) % len(poly)], v[k], v[(k + 1) % len(poly)]
        (pos if a >= 0 else neg).append(p)
        if (a > 0 > b) or (a < 0 < b):
            r = p + (q - p) * (a / (a - b)); pos.append(r); neg.append(r)
    return [x for x in (pos, neg) if len(x) >= 3]
# paint edges that do not follow the rows of the mesh: the side window's lower edge (one smooth curve) and the rear end
# of the window glass. Faces they cross are cut along them, so the edges are smooth lines, not steps of whole faces.
EDGE_FNS = [lambda p: p[2] - zb_of(p[0]) if p[2] < WIN_TOP + 0.01 else 1.0,
            lambda p: p[0] - WIN_END if ZB0 - 0.01 < p[2] < WIN_TOP + 0.01 else 1.0]
def split_by_lines(polys):
    for f in EDGE_FNS:
        polys = [q for p in polys for q in _clip(p, f)]
    return polys

def loft_rows(M, rows, lights, cap_bottom=False, cap_top=False):
    for (za, Ra, xca), (zb, Rb, xcb) in zip(rows, rows[1:]):
        n = len(Ra)
        for i in range(n):
            j = (i + 1) % n
            P = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            xcorner = (xca + xcb) / 2
            for piece in split_by_lines([P]):
                c = sum(piece) / len(piece)
                m = nose_paint(c[0], c[1], c[2], lights, xcorner)
                for k in range(1, len(piece) - 1): M.tri(m, piece[0], piece[k], piece[k + 1])
    if cap_bottom:
        z, R, _ = rows[0]
        M.holes("black", [(x, y) for x, y in R], [], lambda x, y: A(x, y, z))
    if cap_top:
        z, R, _ = rows[-1]
        D = []
        for p in R:
            if not D or abs(p[0] - D[-1][0]) + abs(p[1] - D[-1][1]) > 1e-6: D.append(p)
        if abs(D[0][0] - D[-1][0]) + abs(D[0][1] - D[-1][1]) < 1e-6: D.pop()
        M.holes("cap", D, [], lambda x, y: A(x, y, z))

def build_nose(M, lights):
    zl = [0.92, 0.98, 1.05, 1.10, 1.15, 1.28, 1.42, 1.60, 1.78, 1.92, 2.05, 2.15, 2.26, 2.37, 2.48, 2.59, 2.69, 2.77, 2.85, 2.93, 3.00, 3.08]
    rows = []
    for z in zl:
        W = oy(z); rows.append((z, row(z, W, DN, XLOW), xf(z) + DN))
    loft_rows(M, rows, lights, cap_bottom=True)
    keyz = [3.08, 3.11, 3.14, 3.17, 3.18, 3.46, 3.54, 3.82, 3.94, 4.055]
    # rows every 3 cm, and every 1 cm where the side window's lower edge sweeps round the curved corner, so its column
    # moves only a little from one row to the next
    zr = list(np.arange(3.20, 3.40, 0.02)) + list(np.arange(3.42, 4.04, 0.03))
    zu = sorted(set(keyz) | {round(z, 3) for z in zr if min(abs(z - k) for k in keyz) > 0.009})
    rows = []
    for z in zu:
        W = W_up(z); D = DN * W / FLAT
        rows.append((z, row(z, W, D, xclose(z)), xf(z) + D))
    loft_rows(M, rows, lights, cap_top=True)
    # the step where the wider cab top meets the body roof, closed at the back of the cab
    xb = 4.36
    cab = [(-W_up(z), z) for z in reversed(zu) if z >= 3.46] + [(W_up(z), z) for z in zu if z >= 3.46][1:]
    body = [p for p in PROF if p[1] >= 3.46 - 1e-6]          # right to left over the top
    body = [(y, z) for y, z in body]
    poly = cab[::-1] + body[1:-1]
    # wipers parked at the bottom of the windscreen, the dark cab desk seen through the glass
    for u0, u1 in ((0.08, 0.62), (-0.62, -0.08)):
        M.bar("dark", (xf(3.22) - 0.01, u0, 3.22), (xf(3.25) - 0.01, u1, 3.25), 0.025, 0.012)
    M.box("dark", 0.55, 1.25, -1.0, 1.0, 2.55, 3.10, faces="top")
    M.box("dark", 1.05, 2.38, -1.10, 1.10, 2.50, 2.55, faces="top")
    # skirt below the face: white wings, dark centre and a dark top bar, turned back at the corners like the face
    sk = [(0.14, 1.06, -0.21), (0.27, 1.16, -0.17), (0.40, 1.24, -0.13), (0.49, 1.28, -0.10), (0.60, 1.30, -0.07),
          (0.80, 1.30, -0.02), (0.84, 1.30, -0.01), (0.92, 1.38, 0.015)]
    srows = []
    for z, W, x0 in sk:
        R = [(x0 + 1.30 * t ** PN, t * W) for t in list(np.linspace(0, 0.62 / W, 11)) + list(np.linspace(0.62 / W, 1.0, 10))[1:]]   # a column on the edge of the dark centre
        R = [(x, -y) for x, y in reversed(R[1:])] + R + [(1.75, W), (1.75, -W)]
        srows.append((z, R))
    for (za, Ra), (zb, Rb) in zip(srows, srows[1:]):
        for i in range(len(Ra)):
            j = (i + 1) % len(Ra)
            P = [A(Ra[i][0], Ra[i][1], za), A(Ra[j][0], Ra[j][1], za), A(Rb[j][0], Rb[j][1], zb), A(Rb[i][0], Rb[i][1], zb)]
            c = sum(P) / 4
            m = "skirtb" if (abs(c[1]) < 0.62 or c[2] < 0.50) else "white"
            if c[0] > 1.45 and m == "white": m = "skirtb"
            M.quad(m, *P)
    M.holes("skirtb", [(x, y) for x, y in srows[0][1]], [], lambda x, y: A(x, y, 0.14))
    # coupler with its head 0.25 m ahead of the face
    M.box("coupler", -0.25, 1.0, -0.12, 0.12, 0.70, 0.86)
    M.box("dark", -0.27, -0.21, -0.16, 0.16, 0.66, 0.90)
    # box behind the skirt, as drawn
    M.box("equip", 1.75, 2.70, -1.20, 1.20, 0.42, 0.92)

# ---------------- cars ----------------
def windows_between(b0, b1, pillars, pw=0.33):
    edges = [b0] + [e for p in pillars for e in (p - pw / 2, p + pw / 2)] + [b1]
    return [(edges[k], edges[k + 1]) for k in range(0, len(edges), 2)]

CAB_BODY, CAB_LEN, MID_LEN = 21.0, 21.25, 20.5

def cab_car(kind, lights):
    """kind 'kuro' (KuRo E259, Green car, Narita Airport end) or 'kuha' (KuHa E258, Tokyo end). Built with the face at x = 0."""
    M = Mesh()
    build_nose(M, lights)
    crew = (2.44, 3.06)
    if kind == "kuro":
        doors = [(3.795, 1)]
        band = (6.79, 14.65); pillars = [8.97, 11.28, 13.59]
        rows = seat_rows(band[0] + 0.15, band[1] - 0.10, 1.16); green = True
        boxes = [(5.6, 7.6, 0.42), (7.9, 9.9, 0.46), (10.2, 11.4, 0.52), (11.7, 13.8, 0.44), (14.2, 15.6, 0.50)]
        parts = (4.40, band[0] - 0.05, band[1] + 0.05)
    else:
        doors = [(3.79, 1), (18.46, -1)]
        band = (6.15, 16.14); pillars = [8.07, 10.12, 12.17, 14.22]
        rows = seat_rows(band[0] + 0.10, band[1] - 0.05, 1.02); green = False
        boxes = [(5.6, 7.2, 0.44), (7.5, 9.8, 0.42), (10.1, 11.3, 0.50), (11.6, 12.8, 0.50), (13.1, 15.4, 0.44)]
        parts = (4.40, band[0] - 0.05, band[1] + 0.05)
    wins = windows_between(band[0], band[1], pillars)
    dc = [d for d, _ in doors]
    for s in (-1, 1):
        side(M, s, XLOW, CAB_BODY, dc, band, wins, crew=crew)
    # shoulders and roof: white up to 3.52 m from the cab back to the window band, red behind it
    roof(M, 4.36, band[0], cabwhite=True)
    roof(M, band[0], CAB_BODY)
    # side wall above the band start on the cab section: shoulder between XLOW and 4.36 is part of the nose loft
    end_wall(M, CAB_BODY, 1)
    M.quad("black", A(XLOW, -1.38, ZB), A(CAB_BODY, -1.38, ZB), A(CAB_BODY, 1.38, ZB), A(XLOW, 1.38, ZB))
    interior(M, XLOW, CAB_BODY, dc, wins, rows, green=green, parts=parts)
    M.holes("lining", XSECT, [], lambda u, v: A(XLOW + 0.01, u, v))      # back wall of the cab
    under(M, 2.7, CAB_BODY, boxes, (3.90, 18.05), False)
    for x in ((5.47, 8.52, 11.5, 14.55, 17.66) if kind == "kuro" else (5.5, 8.5, 11.5)): antenna(M, x)
    roof_box(M, 18.68)
    M.box("coupler", CAB_BODY, CAB_LEN, -0.12, 0.12, 0.70, 0.86)
    branding(M, lights)
    return M, door_leaves(doors)

# ---------------- N'EX branding and headlights, laid on the body (decals.py) ----------------
# Sizes and places from your three-quarter photo and the enlarged cab drawing. Front view: +y is on the viewer's left.
NEX_CAP, NEX_Y0, NEX_Z0 = 0.43, 0.19, 1.27      # nose lettering: reads upwards, glyph tops towards +y
PLANE = dict(nose_y=-0.02, z=2.58, length=0.66)  # aircraft on the other half of the panel, nose towards the lettering
SIDE_LOGO = dict(z0=3.17, cap_big=0.24, cap_small=0.095, x0=2.40, x1=5.08)

def branding(M, lights, checks=None):
    front = DC.Body(M, keep=lambda c: c[0] < 3.0 and c[2] > 0.9)
    fx = lambda P, y, z: np.c_[np.full(len(P), -3.0), y, z]
    # N'EX down the black nose panel, with the red diamond on the X
    W, R, L = DC.nex_letters(NEX_CAP, w=0.20)
    to_front = lambda U: fx(U, NEX_Y0 + U[:, 1], NEX_Z0 + U[:, 0])
    hits = DC.lay(M, front, "nexwhite", W, to_front, (1, 0, 0), 0.006)
    DC.lay(M, front, "red", R, to_front, (1, 0, 0), 0.010)
    # the aircraft and its trail
    ac = PLANE
    to_plane = lambda U: fx(U, ac["nose_y"] - U[:, 0], ac["z"] + U[:, 1])
    hits += DC.lay(M, front, "nexgrey", [(DC.aircraft(ac["length"]), [])], to_plane, (1, 0, 0), 0.006)
    trail = DC.poly((-(NEX_Y0 + 0.01 - ac["nose_y"]), -0.011), (0.0, -0.011), (0.0, 0.011), (-(NEX_Y0 + 0.01 - ac["nose_y"]), 0.011))
    hits += DC.lay(M, front, "nexgrey", [trail], to_plane, (1, 0, 0), 0.006)
    # JR mark, lower on the other half of the panel
    jr, wj = DC.text_shapes("JR", 0.085)
    to_jr = lambda U: fx(U, -0.38 - U[:, 0], 1.36 + U[:, 1])
    hits += DC.lay(M, front, "nexgrey", jr, to_jr, (1, 0, 0), 0.006)
    # headlights: rounded housing, two lamp units with bright rings, and the tail lamp unit below them
    head = {"head": "head"}.get(lights, "headoff"); tail = "tail" if lights == "tail" else "tailoff"
    lamp_hits = []
    for sy in (1, -1):
        to_lamp = lambda U, sy=sy: fx(U, sy * U[:, 0], U[:, 1])
        lamp_hits += DC.lay(M, front, "lampblk", [(DC.superellipse(0.945, 2.38, 0.108, 0.305, n=3.4, taper=0.42), [])],
                            to_lamp, (1, 0, 0), 0.008, maxedge=0.05)
        for cu in (0.895, 0.993):     # the two headlamp units side by side in the top of the housing
            DC.lay(M, front, "lampring", [(DC.disc(cu, 2.50, 0.050, k=16), [])], to_lamp, (1, 0, 0), 0.012, maxedge=0.05)
            DC.lay(M, front, head, [(DC.disc(cu, 2.50, 0.040, k=16), [])], to_lamp, (1, 0, 0), 0.015, maxedge=0.05)
        # slim tail lamp strip across the lower part of the housing
        DC.lay(M, front, tail, [DC.poly((0.885, 2.245), (1.005, 2.245), (1.0, 2.275), (0.89, 2.275))], to_lamp, (1, 0, 0),
               0.012, maxedge=0.05)
    # "Narita Express  N'EX  SERIES E259" on both cab sides, in red, between the door tops and the dark cab top.
    # Each side reads left to right, so on the +y side the order runs the other way along the car.
    sl = SIDE_LOGO
    nar, wn = DC.text_shapes("Narita Express", sl["cap_small"], weight="normal")
    ser, ws = DC.text_shapes("SERIES E259", sl["cap_small"] * 0.8, weight="normal")
    big, dia, wb = DC.nex_letters(sl["cap_big"], w=0.26)
    gap = ((sl["x1"] - sl["x0"]) - wn - wb - ws) / 2
    parts = [(nar, 0.0), (big + dia, wn + gap), (ser, wn + gap + wb + gap)]
    side_body = DC.Body(M, keep=lambda c: 1.5 < c[0] < 6.5 and abs(c[1]) > 1.0 and c[2] > 2.8)
    side_hits = []
    for sy in (1, -1):
        for shapes, s0 in parts:
            if sy < 0:   # drawing side: reads from the nose backwards
                to_side = lambda U, s0=s0: np.c_[sl["x0"] + s0 + U[:, 0], np.full(len(U), -4.0), sl["z0"] + U[:, 1]]
            else:
                to_side = lambda U, s0=s0: np.c_[sl["x1"] - s0 - U[:, 0], np.full(len(U), 4.0), sl["z0"] + U[:, 1]]
            side_hits += DC.lay(M, side_body, "red", shapes, to_side, (0, -sy, 0), 0.005)
    if checks is not None:
        from collections import Counter
        checks.update(front=Counter(hits), lamps=Counter(lamp_hits), side=Counter(side_hits))

def mid_car(kind):
    """kind: 'moha_e259_500' (two pantographs), 'moha_e258_500', 'moha_e259' (one pantograph), 'moha_e258'."""
    M = Mesh()
    x0, x1 = 0.25, 20.25
    doors = [(0.91, 1), (19.59, -1)]
    band = (3.22, 17.28); pillars = [5.15, 7.19, 9.24, 11.28, 13.33, 15.37]
    wins = windows_between(band[0], band[1], pillars)
    for s in (-1, 1): side(M, s, x0, x1, [d for d, _ in doors], band, wins)
    roof(M, x0, x1)
    end_wall(M, x0, -1); end_wall(M, x1, 1)
    M.quad("black", A(x0, -1.38, ZB), A(x1, -1.38, ZB), A(x1, 1.38, ZB), A(x0, 1.38, ZB))
    rows = seat_rows(band[0] + 0.10, band[1] - 0.05, 1.02)
    if kind == "moha_e259_500": rows = rows[:-1]          # wheelchair space at the rear of the saloon (54 seats)
    interior(M, x0, x1, [d for d, _ in doors], wins, rows, parts=(band[0] - 0.05, band[1] + 0.05))
    motored = True
    boxes = {"moha_e259_500": [(5.0, 7.4, 0.40), (7.7, 9.6, 0.44), (9.9, 12.0, 0.40), (12.3, 15.6, 0.44)],
             "moha_e259":     [(5.0, 7.4, 0.40), (7.7, 9.6, 0.44), (9.9, 12.0, 0.40), (12.3, 15.6, 0.44)],
             "moha_e258_500": [(5.2, 8.0, 0.42), (8.3, 9.4, 0.50), (9.7, 12.4, 0.44), (12.7, 15.4, 0.46)],
             "moha_e258":     [(5.2, 8.0, 0.42), (8.3, 9.4, 0.50), (9.7, 12.4, 0.44), (12.7, 15.4, 0.46)]}[kind]
    under(M, x0, x1, boxes, (3.19, 17.31), motored)
    if kind == "moha_e259_500":
        panto(M, 2.79, True, turned=True); panto(M, 17.63, False)
        roof_box(M, 8.2); antenna(M, 10.16)
    elif kind == "moha_e259":
        panto(M, 2.79, True, turned=True); roof_box(M, 8.2); antenna(M, 10.16)
    else:
        roof_box(M, 2.5); antenna(M, 10.16)
    return M, door_leaves(doors)

FORMATION = [   # front to rear, Narita Airport bound: car 12 leads
    ("car12_kuro_e259",      lambda: cab_car("kuro", "head"), False, 0.0, CAB_LEN, "KuRo E259 (Tsc), Green car, cab leading, headlamps on"),
    ("car11_moha_e259_500",  lambda: mid_car("moha_e259_500"), False, 0.0, MID_LEN, "MoHa E259-500 (M), two pantographs, one a spare"),
    ("car10_moha_e258_500",  lambda: mid_car("moha_e258_500"), False, 0.0, MID_LEN, "MoHa E258-500 (M')"),
    ("car09_moha_e259",      lambda: mid_car("moha_e259"), False, 0.0, MID_LEN, "MoHa E259 (M), one pantograph"),
    ("car08_moha_e258",      lambda: mid_car("moha_e258"), False, 0.0, MID_LEN, "MoHa E258 (M')"),
    ("car07_kuha_e258",      lambda: cab_car("kuha", "off"), True, 0.0, CAB_LEN, "KuHa E258 (Tc'), cab coupled to car 6, turned round, lamps off"),
    ("car06_kuro_e259",      lambda: cab_car("kuro", "off"), False, 0.5, CAB_LEN, "KuRo E259 (Tsc), Green car, cab coupled to car 7, lamps off"),
    ("car05_moha_e259_500",  lambda: mid_car("moha_e259_500"), False, 0.0, MID_LEN, "MoHa E259-500 (M), two pantographs, one a spare"),
    ("car04_moha_e258_500",  lambda: mid_car("moha_e258_500"), False, 0.0, MID_LEN, "MoHa E258-500 (M')"),
    ("car03_moha_e259",      lambda: mid_car("moha_e259"), False, 0.0, MID_LEN, "MoHa E259 (M), one pantograph"),
    ("car02_moha_e258",      lambda: mid_car("moha_e258"), False, 0.0, MID_LEN, "MoHa E258 (M')"),
    ("car01_kuha_e258",      lambda: cab_car("kuha", "tail"), True, 0.0, CAB_LEN, "KuHa E258 (Tc'), cab at the rear, turned round, tail lamps on"),
]

def main(out):
    os.makedirs(out, exist_ok=True)
    form = []; total = 0
    for name, fn, flip, gap, length, desc in FORMATION:
        M, leaves = fn()
        n, dn = write_car(os.path.join(out, name + ".glb"), name, M, leaves)
        total += n
        form.append(dict(file=name, flip=flip, gap=gap, length=length, doors=dn, desc=desc))
        print(f"{name:24s} {n:6d} triangles, {len(dn)} door leaves")
    json.dump(form, open(os.path.join(out, "formation.json"), "w"), indent=1)
    print("total", total)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
