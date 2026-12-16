"""JNR 381 series tilting express EMU in JNR express colours (cream and red), simplified low poly.
6-car Yakumo set -> one .glb per car plus formation.json. Same style as the approved E233-3000, E231-500 and Odakyu 4000
sets: flat colour panels, see-through windows, a basic lit interior (floor, lit ceiling, seat blocks), blocky running gear,
and the character details of the real car (high-deck cab with its sloped roof fairing, the winged JNR emblem, the red lamp
panels with three cream lines, the round upper lamps, the slanted ends of the red window band and the front stripes,
the grey and black skirt with its coupler opening, the low flat roof with no roof air conditioner, diamond pantographs).

Figures (Japanese Wikipedia, 国鉄381系電車, and jrrollingstock.travel.coocan.jp): car 21,300 mm over couplers, body 20,800 mm,
width 2,900 mm, roof 3,385 mm, cab top 3,880 mm, floor about 1,100 mm, wheelbase 2,300 mm, wheels 860 mm, one 700 mm
single-leaf door per side, 910 mm seat pitch, air conditioning under the floor. Front traced from the user's drawing of the
three cab ends (100-type non-gangway cab in the middle, 203.1 px per metre), side traced from the user's photo of a model of
KuMoHa 381-507 (55.7 px per metre).

Units are metres. Built Z-up. Cab cars: foremost point of the face at x = 0, body to x = 20.80, the coupler head ahead of the
nose. Intermediate cars: x = 0 to 21.30 coupler to coupler, body 0.25 to 21.05.
usage: python jnr_381_lowpoly.py OUTDIR"""
import sys, json
import numpy as np
import lowpoly_kit as K
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, clipz, loft, pw, loop, insert_z, write_glb)

MAT.update({
    "cream":   dict(c=(234, 210, 172), metal=0.0, rough=0.45),   # JNR cream No.4, between the drawing and the photos
    "red":     dict(c=(170, 32, 40), metal=0.0, rough=0.45),     # JNR red No.2
    "roof":    dict(c=(128, 131, 134), metal=0.15, rough=0.7),
    "cabroof": dict(c=(96, 98, 102), metal=0.15, rough=0.6),     # dark grey cap round the windscreen and on the cab roof
    "skirt":   dict(c=(150, 151, 152), metal=0.1, rough=0.55),   # grey lower front
    "skirtd":  dict(c=(42, 42, 44), metal=0.1, rough=0.6),       # black bottom of the skirt
    "chrome":  dict(c=(205, 206, 204), metal=0.7, rough=0.25),   # winged emblem
    "chrome2": dict(c=(238, 230, 204), metal=0.5, rough=0.3),
    "cabgl":   dict(c=(40, 70, 86), metal=0.3, rough=0.05, alpha=0.55),
    "glass":   dict(c=(52, 72, 80), metal=0.2, rough=0.05, alpha=0.40),
    "headoff": dict(c=(236, 224, 206), metal=0.3, rough=0.25),   # upper round lamps (not lit in the photos)
    "lampring": dict(c=(150, 150, 150), metal=0.6, rough=0.3),
    "display": dict(c=(30, 31, 33), metal=0.1, rough=0.3),
    "hboard":  dict(c=(226, 226, 222), metal=0.1, rough=0.4),
    "coupler": dict(c=(70, 72, 76), metal=0.5, rough=0.45),
    "seat":    dict(c=(150, 58, 52), metal=0.0, rough=0.85),     # reddish moquette as on the model photo
    "seatbase": dict(c=(120, 116, 110), metal=0.3, rough=0.5),
    "lining":  dict(c=(232, 226, 212), metal=0.0, rough=0.65),
    "ceiling": dict(c=(244, 242, 236), metal=0.0, rough=0.7),
    "floor":   dict(c=(120, 104, 92), metal=0.0, rough=0.85),
})

# ---------------- body section ----------------
ZB, FLOOR = 0.86, 1.10
FLAT, ZF0, ZF1 = 1.45, 1.72, 3.06       # flat side wall from ZF0 to ZF1
BH = [(1.385, 0.86), (1.41, 1.18), (1.435, 1.43), (1.45, 1.72), (1.45, 3.06), (1.43, 3.13), (1.38, 3.19), (1.26, 3.26),
      (1.00, 3.32), (0.60, 3.365), (0.0, 3.385)]
PROF = loop(BH)
HZ = [z for _, z in BH[:5]]; HY = [y for y, _ in BH[:5]]
def oy(z): return float(np.interp(z, HZ, HY))
CABUP = [(1.45, 3.06), (1.43, 3.13), (1.39, 3.20), (1.38, 3.25), (1.20, 3.70), (1.10, 3.74), (0.95, 3.79), (0.61, 3.845), (0.0, 3.865)]

SKIRT = (0.86, 1.00)                     # red stripe along the bottom of the body
BAND = (1.76, 2.55)                      # red window band
WZ = (1.83, 2.46); WR = 0.12             # side windows
DZ = (1.02, 2.84)                        # door opening
DI = 0.05                                # door recess
LIN = 1.36
LTOP, CEIL_Z = 3.04, 3.15                # flat ceiling (cooling ducts in the ceiling, unit under the floor)
XSECT = [(-LIN, FLOOR), (LIN, FLOOR), (LIN, LTOP), (1.20, CEIL_Z), (-1.20, CEIL_Z), (-LIN, LTOP)]
GW = 0.40

def strips(M, mat, s, x0, x1, z0, z1, off=0.0):
    """Strip on the side wall between heights z0 and z1, following the lower tumblehome."""
    zs = [z0] + [z for z in HZ if z0 + 1e-6 < z < z1 - 1e-6] + [z1]
    for a, b in zip(zs, zs[1:]):
        ya, yb = s * (oy(a) + off), s * (oy(b) + off)
        M.quad(mat, A(x0, ya, a), A(x1, ya, a), A(x1, yb, b), A(x0, yb, b))

def flat(M, mat, s, poly, holes=(), off=0.0):
    M.holes(mat, poly, list(holes), lambda u, v: A(u, s * (FLAT + off), v))

def side_poly(M, mat, s, poly, off=0.004):
    """Painted polygon (x, z) on the side wall below ZF1, cut at the profile breaks so each piece lies on the wall."""
    P = insert_z(poly, HZ)
    zs = [None] + HZ + [None]
    for z0, z1 in zip(zs, zs[1:]):
        piece = clipz(P, z0, z1)
        if len(piece) >= 3: M.holes(mat, piece, [], lambda u, v: A(u, s * (oy(v) + off), v))

def win_holes(windows): return [rrect(a, b, WZ[0], WZ[1], WR) for a, b in windows]

def panel(M, s, a, b, windows=(), band=None, stripe=True):
    """Side wall between doors: cream wall, red window band with the windows cut out, red stripe along the bottom."""
    holes = win_holes(windows)
    strips(M, "cream", s, a, b, ZB, ZF0)
    flat(M, "cream", s, rect(a, b, ZF0, ZF1), holes)
    for h in holes:
        M.ring_wall("lining", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
    flat(M, "red", s, band if band is not None else rect(a, b, BAND[0], BAND[1]), holes, off=0.004)
    if stripe: strips(M, "red", s, a, b, SKIRT[0], SKIRT[1], off=0.004)

def door(M, s, xc, half=0.35, win=None, band=True, opens=True, slide=-1):
    """Recessed single-leaf sliding door with a see-through window; the red band runs across the leaf.
    opens: passenger door whose leaf slides open by slide (+1 or -1 along x); False for the crew door."""
    x0, x1 = xc - half, xc + half
    wx0, wx1, wz0, wz1 = win if win else (xc - 0.25, xc + 0.25, 1.85, 2.70)
    flat(M, "cream", s, rect(x0, x1, DZ[1], ZF1))
    strips(M, "cream", s, x0, x1, ZB, DZ[0]); strips(M, "red", s, x0, x1, SKIRT[0], SKIRT[1], off=0.004)
    with (K.leaf(M, s, x0, x1, slide, group=("door", s, round(xc, 3)), y=FLAT - DI) if opens else K._nullpart()):
        strips(M, "cream", s, x0, x1, DZ[0], ZF0, off=-DI)
        hole = rrect(wx0, wx1, wz0, wz1, 0.08)
        flat(M, "cream", s, rect(x0, x1, ZF0, DZ[1]), [hole], off=-DI)
        M.fan("glass", [A(u, s * (FLAT - DI - 0.01), v) for u, v in hole])
        if band:
            for poly in (rect(x0, wx0, BAND[0], BAND[1]), rect(wx1, x1, BAND[0], BAND[1]), rect(wx0, wx1, BAND[0], wz0)):
                flat(M, "red", s, poly, off=-DI + 0.003)
    zs = [DZ[0]] + [z for z in HZ if DZ[0] < z < DZ[1]] + [DZ[1]]
    yz = lambda z: oy(z) if z <= ZF1 else FLAT
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("lining", A(xe, s * yz(a), a), A(xe, s * yz(b), b), A(xe, s * (yz(b) - DI), b), A(xe, s * (yz(a) - DI), a))
    for z in DZ:
        M.quad("lining", A(x0, s * yz(z), z), A(x1, s * yz(z), z), A(x1, s * (yz(z) - DI), z), A(x0, s * (yz(z) - DI), z))

def roof_strip(M, x0, x1, eaves=True):
    top = [p for p in PROF if p[1] >= ZF1 - 1e-6]
    for (y0, z0), (y1, z1) in zip(top, top[1:]):
        m = "red" if (eaves and max(z0, z1) <= 3.131) else "roof"
        M.quad(m, A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))

def end_wall(M, xe, sgn):
    """Car end with a glazed gangway door and dark bellows."""
    gw = rect(-GW, GW, FLOOR, 2.95)
    M.holes("cream", PROF, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.22, 0.22, 2.00, 2.75, 0.07)
    M.holes("lining", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("lining", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
    xb = xe + sgn * 0.20
    ring = rect(-0.60, 0.60, 1.00, 3.10)
    M.ring_wall("rubber", [A(xe, u, v) for u, v in ring], [A(xb, u, v) for u, v in ring])

def floorpan(M, x0, x1):
    M.quad("black", A(x0, -1.385, ZB), A(x1, -1.385, ZB), A(x1, 1.385, ZB), A(x0, 1.385, ZB))

# ---------------- interior ----------------
def lining(M, s, x0, x1, windows, z0=1.25):
    holes = [rrect(a, b, WZ[0], WZ[1], WR) for a, b in windows if a > x0 and b < x1]
    M.holes("lining", rect(x0, x1, z0, LTOP), holes, lambda u, v: A(u, s * LIN, v))

def saloon(M, x0, x1, windows, rows, gang0=True, gang1=True, part0=False, part1=False):
    """Floor, flat ceiling with two light strips, inside walls, end partitions and 2+2 seats facing the same way."""
    M.quad("floor", A(x0, -LIN, FLOOR), A(x1, -LIN, FLOOR), A(x1, LIN, FLOOR), A(x0, LIN, FLOOR))
    for (y0, z0), (y1, z1) in zip(XSECT[2:] + XSECT[:0], XSECT[3:]):
        M.quad("ceiling", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
    for s in (-1, 1):
        lining(M, s, x0, x1, windows)
        M.quad("lightstrip", A(x0 + 0.3, s * 0.55, CEIL_Z - 0.005), A(x1 - 0.3, s * 0.55, CEIL_Z - 0.005),
               A(x1 - 0.3, s * 0.80, CEIL_Z - 0.005), A(x0 + 0.3, s * 0.80, CEIL_Z - 0.005))
    for xe, g, sg in ((x0, gang0 or part0, -1), (x1, gang1 or part1, 1)):
        M.holes("lining", XSECT, [rect(-GW, GW, FLOOR, 2.95)] if g else [], lambda u, v, xe=xe: A(xe, u, v))
    for xr in rows:            # seat pairs, backs towards +x
        for s in (-1, 1):
            ya, yb = s * (LIN - 0.03), s * (LIN - 0.98)
            M.box("seatbase", xr, xr + 0.50, ya, yb, FLOOR, FLOOR + 0.30, faces="top")
            M.box("seat", xr, xr + 0.52, ya, yb, FLOOR + 0.30, FLOOR + 0.44, faces="top")
            M.box("seat", xr + 0.46, xr + 0.60, ya, yb, FLOOR + 0.44, FLOOR + 1.15, faces="top")

def seat_rows(x0, x1, pitch=0.91):
    n = int((x1 - x0 - 0.65) / pitch) + 1
    return [x0 + 0.05 + k * pitch for k in range(n)]

# ---------------- running gear, roof ----------------
WB = 1.15        # half wheelbase (2,300 mm)
WR0 = 0.43       # wheel radius (860 mm)

def bogie(M, bc, motored):
    """Blocky tilting bogie: side frames, the wide tilting bolster under the body, round wheels on 1,067 mm gauge."""
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.42, 0.62), (bc - 0.62, 0.62), (bc - 0.45, 0.50), (bc + 0.45, 0.50), (bc + 0.62, 0.62),
                               (bc + 1.42, 0.62), (bc + 1.42, 0.80), (bc - 1.42, 0.80)], s * 0.92, s * 1.06)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, WR0 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR0, s * 0.50), rim(WR0, s * 0.62))
            M.fan("wheel", rim(WR0, s * 0.62))
            M.fan("wheel", rim(WR0 + 0.03, s * 0.50))
            M.box("dark", wx - 0.17, wx + 0.17, s * 0.88, s * 1.12, 0.32, 0.56)
        M.box("rubber", bc - 0.26, bc + 0.26, s * 0.75, s * 1.18, 0.80, 0.84, faces="top")
        M.bar("dark", (bc + 0.55, s * 1.10, 0.60), (bc + 0.30, s * 1.18, 0.84), 0.07, 0.07)   # yaw damper
    M.box("bogie", bc - 0.30, bc + 0.30, -1.25, 1.25, 0.70, 0.84)          # tilting bolster, wider than the frame
    M.box("bogie", bc - 0.25, bc + 0.25, -0.92, 0.92, 0.55, 0.70)
    for wx in (bc - WB, bc + WB):
        M.prism("wheel", "y", wx, WR0, 0.08, -0.92, 0.92, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.42, bc + side * 0.90, -0.45, 0.45, 0.30, 0.62)

def under(M, x0, x1, boxes, bcs, motored):
    M.box("black", x0, x1, -1.25, 1.25, 0.80, ZB, faces="top")
    for a, c, zb in boxes:
        M.box("equip" if (c - a) > 1.6 else "equip2", a, c, -1.18, 1.18, zb, 0.80)
        if (c - a) > 1.6:   # louvres on the cooling unit and the big boxes
            for s in (-1, 1):
                M.quad("grille", A(a + 0.25, s * 1.185, zb + 0.08), A(c - 0.25, s * 1.185, zb + 0.08),
                       A(c - 0.25, s * 1.185, 0.72), A(a + 0.25, s * 1.185, 0.72))
    for bc in bcs: bogie(M, bc, motored)

def roof_box(M, a, b, w=0.40, h=0.10):
    M.box("roof", a, b, -w, w, 3.36, 3.385 + h, faces="top")

def panto(M, px, raised=True):
    """Diamond pantograph (PS16): base frame on four insulators, two diamond frames, pan head with horns."""
    zb = 3.385
    for dx in (-0.55, 0.55):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.55 - 0.07, s * 0.55 + 0.07, zb, zb + 0.18, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.68, px + 0.68, s * 0.50, s * 0.62, zb + 0.18, zb + 0.23)
    for dx in (-0.55, 0.55): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.62, 0.62, zb + 0.18, zb + 0.23)
    if raised: kx, kz, hx, hz = 0.78, 4.22, 0.18, 4.90
    else:      kx, kz, hx, hz = 1.02, 3.78, 0.20, 3.98
    for s in (-1, 1):
        y = s * 0.42
        for sg in (-1, 1):
            M.bar("panto", (px + sg * 0.22, y, zb + 0.25), (px + sg * kx, y, kz), 0.045, 0.045)
            M.bar("panto", (px + sg * kx, y, kz), (px + sg * hx, y, hz), 0.035, 0.035)
    for sg in (-1, 1): M.bar("panto", (px + sg * kx, -0.42, kz), (px + sg * kx, 0.42, kz), 0.04, 0.04)
    M.box("dark", px - hx - 0.05, px + hx + 0.05, -0.62, 0.62, hz, hz + 0.06)
    for s in (-1, 1): M.bar("dark", (px, s * 0.62, hz + 0.03), (px, s * 0.85, hz - 0.12), 0.05, 0.04)

# ---------------- cab ----------------
# face set-back xf(z) at the centre line, read off the side photo (nose) and the drawing (windscreen and roof heights)
XFZ = [(0.86, 0.07), (1.00, 0.03), (1.18, 0.01), (1.43, 0.0), (2.60, 0.0), (2.90, 0.01), (3.06, 0.04), (3.13, 0.08),
       (3.20, 0.14), (3.25, 0.19), (3.30, 0.22), (3.70, 0.52), (3.74, 0.56), (3.79, 0.62), (3.845, 0.70), (3.865, 0.78)]
ZC = [z for z, _ in XFZ]
def xf(z): return float(np.interp(z, ZC, [p[1] for p in XFZ]))
NOSE0 = 0.40
BOW = 0.10       # the face bows forward: its edges sit this far behind the centre line in plan
ZW = 3.195       # above this the raised cab is a V in plan: its point on the centre line, glass along both legs
XV = 1.00        # where the legs of the V meet the cab sides (rear edge of the slanted first cab window on the side photo)
def xv(z): return max(XV, xf(z) + 0.15)
def nose(z):
    if z <= 3.06: return max(NOSE0, xf(z) + BOW + 0.12)
    if z >= ZW: return xv(z)
    return float(np.interp(z, [3.06, 3.13, 3.20], [NOSE0, 0.60, xv(3.20)]))
def xr(z): return 2.60 - 0.14 * max(0.0, z - 3.06) / 0.805    # rear edge of the cab block, leaning forward
# rows of the face rings: every height where the paint on the rounded corners changes
ZR = sorted(set(ZC + [1.27, 1.433, 1.457, 1.633, 1.657, 1.72, 1.833, 1.857, 2.01]))
def W2(z):
    hz = [z for _, z in BH[:5]] + [z for _, z in CABUP[1:]]
    hy = [y for y, _ in BH[:5]] + [y for y, _ in CABUP[1:]]
    return float(np.interp(z, hz, hy))
def W0(z):
    """Half width of the flat face; the corners are rounded back to the side wall."""
    if z <= 3.06: return W2(z) - 0.30
    if z < ZW: return float(np.interp(z, [3.06, 3.13], [W2(3.06) - 0.30, 1.02]))
    return W2(z)                       # the V runs right out to the cab sides: no corners
LINES = [(1.433, 1.457), (1.633, 1.657), (1.833, 1.857)]     # cream lines through the red lamp panels
PANEL = (1.27, 2.01)

def corner_mat(z):
    if z < SKIRT[1]: return "red"
    if PANEL[0] < z < PANEL[1] and not any(a < z < b for a, b in LINES): return "red"
    if z < 3.20: return "cream"
    if z < 3.30: return "cabroof"
    if z < 3.70: return "cabgl"
    return "cabroof"

def fx(u, z):
    """Face surface in plan: bowed forward, centre at xf(z), edges BOW further back."""
    if z >= ZW:   # the V: straight legs from the point on the centre line back to the cab sides
        w = W2(z)
        return xf(z) + ((xv(z) - xf(z)) * min(1.0, abs(u) / w) if w > 1e-6 else 0.0)
    w = W0(z)
    return xf(z) + (BOW * min(1.0, (u / w) ** 2) if w > 1e-6 else BOW)
def F(e=0.0): return lambda u, v: A(fx(u, v) + e, -u, v)

UB = [-1.05, -0.70, -0.35, 0.0, 0.35, 0.70, 1.05]   # columns the curved face is cut into
def _clipu(P, u0, u1):
    Q = clipz([(v, u) for u, v in P], u0, u1)
    return [(u, v) for v, u in Q]
def curved(M, mat, outer, holes, f, ub=None):
    """Like Mesh.holes, but every triangle is cut at the columns UB so the bowed face stays smooth and crack free."""
    import mapbox_earcut as earcut
    us = [u for u, _ in outer]
    if max(us) - min(us) < 0.45:          # small decals: the bow across them is under 2 mm, so they stay flat
        M.holes(mat, outer, holes, f); return
    verts = list(outer) + [v for h in holes for v in h]
    ends = [len(outer)]
    for h in holes: ends.append(ends[-1] + len(h))
    idx = earcut.triangulate_float64(np.array(verts, float), np.array(ends, np.uint32))
    cols = [None] + (UB if ub is None else ub) + [None]
    for i in range(0, len(idx), 3):
        T = [verts[idx[i]], verts[idx[i + 1]], verts[idx[i + 2]]]
        for u0, u1 in zip(cols, cols[1:]):
            piece = _clipu(T, u0, u1)
            if len(piece) < 3: continue
            P = [f(*q) for q in piece]
            for k in range(1, len(piece) - 1): M.tri(mat, P[0], P[k], P[k + 1])

def zpoly(M, mat, poly, e=0.0, holes=()):
    P = insert_z(poly, ZC)
    zs = [None] + ZC + [None]
    for z0, z1 in zip(zs, zs[1:]):
        piece = clipz(P, z0, z1)
        # in the band where the bonnet meets the V, cut only inside the face, so its outer edge stays straight
        ub = [c for c in UB if abs(c) < W0(z0)] if z0 is not None and z1 is not None and z0 < ZW <= z1 else None
        if len(piece) >= 3: curved(M, mat, piece, [h for h in holes if z0 is not None and z1 is not None
                                                 and min(v for _, v in h) > z0 and max(v for _, v in h) < z1], F(e), ub)

def round_block(M, mat, rows, Wf, Xf, xback, bow=0.10, rc=0.22, side=0, u_in=0.0, cap=False):
    """Block under the face, built row by row in plan: bowed front, rounded corners, straight sides back to xback.
    side=0 makes the full width; side=+1/-1 makes only the part outside u_in on that side (beside the coupler opening)."""
    def prof(z):
        W, X = Wf(z), Xf(z); wc = W - rc
        def fr(u): return X + bow * (u / wc) ** 2
        right = [(fr(u), u) for u in sorted(set([q for q in UB if (u_in if side else 0.0) < q < wc]))]
        right += [(fr(wc), wc)] + [(X + bow + rc * (1 - np.cos(t)), wc + rc * np.sin(t)) for t in np.linspace(0, np.pi / 2, 5)[1:]]
        right += [(xback, W)]
        if side: return [(fr(u_in), u_in)] + right
        return [(x, -y) for x, y in reversed(right)] + [(fr(0.0), 0.0)] + right
    R = [prof(z) for z in rows]
    sg = side or 1
    for i in range(len(rows) - 1):
        a, b = R[i], R[i + 1]
        for k in range(len(a) - 1):
            M.quad(mat, A(a[k][0], sg * a[k][1], rows[i]), A(a[k + 1][0], sg * a[k + 1][1], rows[i]),
                   A(b[k + 1][0], sg * b[k + 1][1], rows[i + 1]), A(b[k][0], sg * b[k][1], rows[i + 1]))
        if side:   # wall beside the coupler opening
            M.quad(mat, A(a[0][0], sg * a[0][1], rows[i]), A(b[0][0], sg * b[0][1], rows[i + 1]),
                   A(xback, sg * u_in, rows[i + 1]), A(xback, sg * u_in, rows[i]))
    if cap:
        M.holes(mat, [(x, y) for x, y in R[0]], [], lambda x, y: A(x, y, rows[0]))

def mirror_u(poly): return [(-u, v) for u, v in reversed(poly)]
def circ(cu, cz, r, n=12): return [(cu + r * np.cos(t), cz + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]

def build_cab(M, lights, gangway=False):
    K = 5
    rings = []
    for k in range(K + 1):
        t = np.pi / 2 * k / K
        ring = []
        for z in ZR:
            xs = fx(W0(z), z)
            ax = nose(z) - xs
            if z >= ZW:   # straight angled corner: the wedge
                ring.append((xs + ax * k / K, W0(z) + (W2(z) - W0(z)) * k / K, z))
            else:
                ring.append((xs + ax * (1 - np.cos(t)), W0(z) + (W2(z) - W0(z)) * np.sin(t), z))
        rings.append(ring)
    for s in (-1, 1):                                   # rounded corners from the face round to the side
        for k in range(K):
            Ra, Rb = rings[k], rings[k + 1]
            for i in range(len(ZR) - 1):
                if ZR[i] >= ZW: continue          # no corners on the V
                zm = (ZR[i] + ZR[i + 1]) / 2
                M.quad(corner_mat(zm), A(Ra[i][0], s * Ra[i][1], Ra[i][2]), A(Ra[i + 1][0], s * Ra[i + 1][1], Ra[i + 1][2]),
                       A(Rb[i + 1][0], s * Rb[i + 1][1], Rb[i + 1][2]), A(Rb[i][0], s * Rb[i][1], Rb[i][2]))
    # ---- face: cream lower face, dark grey frame and roof cap round the windscreen ----
    R0 = [(W0(z), z) for z in ZR]
    low = [(w, z) for w, z in R0 if z <= 3.20]
    zpoly(M, "cream", mirror_u(low) + low)
    frame = [(w, z) for w, z in R0 if z >= 3.20]
    # windscreen panes, made to follow the sloped sides of the cab
    def pane(sg):
        pts = [(0.03, 3.32), (W0(3.32) - 0.05, 3.32), (W0(3.68) - 0.05, 3.68), (0.03, 3.68)]
        return pts if sg > 0 else mirror_u(pts)
    ring_up = [(-w, z) for w, z in reversed(frame)] + [(w, z) for w, z in frame]
    ring_up = [p for i, p in enumerate(ring_up) if i == 0 or p != ring_up[i - 1]]
    if ring_up[-1] == ring_up[0]: ring_up = ring_up[:-1]
    zpoly(M, "cabroof", ring_up, holes=[pane(1), pane(-1)])
    for sg in (1, -1):
        zpoly(M, "cabgl", pane(sg), 0.01)
    # ---- face details ----
    e = -0.004
    for sg in (-1, 1):
        zpoly(M, "cabroof", rect(sg * 0.62, sg * 1.10, 2.98, 3.04) if sg > 0 else rect(-1.10, -0.62, 2.98, 3.04), e)   # vent slots
        zpoly(M, "black", rect(0.75, 1.13, 1.01, 1.05) if sg > 0 else rect(-1.13, -0.75, 1.01, 1.05), e)
        cu = sg * 1.00
        # red lamp panel, running round the corner (the corner part is painted on the rounded strips)
        pnl = [(sg * 0.75, PANEL[0]), (sg * W0(PANEL[0]), PANEL[0]), (sg * W0(PANEL[1]), PANEL[1]), (sg * 0.75, PANEL[1])]
        pnl = rrect(min(p[0] for p in pnl), max(p[0] for p in pnl), PANEL[0], PANEL[1], 0.03, 1)
        zpoly(M, "red", pnl, e)
        for a, b in LINES:      # outside the lamps the lines run on round the rounded corner, painted on the corner strips
            if W0(a) > 1.24: zpoly(M, "cream", rect(sg * 1.23, sg * W0(a), a, b) if sg > 0 else rect(-W0(a), -1.23, a, b), 2 * e)
        # upper round lamp, headlamp and tail lamp
        zpoly(M, "black", circ(cu, 2.24, 0.17, 14), e); zpoly(M, "headoff", circ(cu, 2.24, 0.145, 14), 2 * e)
        zpoly(M, "black", rect(cu - 0.006, cu + 0.006, 2.10, 2.38), 3 * e)
        zpoly(M, "lampring", circ(cu, 1.85, 0.17, 14), 2 * e); zpoly(M, "black", circ(cu, 1.85, 0.145, 14), 3 * e)
        zpoly(M, "head" if lights == "head" else "headoff", circ(cu, 1.85, 0.10, 12), 4 * e)
        zpoly(M, "lampring", circ(cu, 1.44, 0.12, 12), 2 * e); zpoly(M, "black", circ(cu, 1.44, 0.10, 12), 3 * e)
        zpoly(M, "tail" if lights == "tail" else "tailoff", circ(cu, 1.44, 0.075, 10), 4 * e)
        # winged emblem
        wing = [(sg * 0.45, 2.835), (sg * 0.02, 2.785), (sg * 0.02, 2.55), (sg * 0.10, 2.62), (sg * 0.22, 2.71), (sg * 0.34, 2.79)]
        if sg < 0: wing = wing[::-1]
        zpoly(M, "chrome", wing, 2 * e)
        inner = [(sg * 0.40, 2.825), (sg * 0.02, 2.79), (sg * 0.02, 2.70), (sg * 0.20, 2.76)]
        if sg < 0: inner = inner[::-1]
        zpoly(M, "chrome2" if sg > 0 else "chrome", inner, 3 * e)
    zpoly(M, "chrome", rect(-0.02, 0.02, 2.54, 2.80), 2 * e)
    if gangway:
        # through-gangway cab (KuHa 381-0): two-leaf gangway door with a white headboard frame
        # door outline as drawn: 1.12 m wide, 0.99 to 2.90 m above rail, rounded top corners
        for poly in (rect(-0.57, -0.55, 0.99, 2.82), rect(0.55, 0.57, 0.99, 2.82), rect(-0.48, 0.48, 2.89, 2.91), rect(-0.006, 0.006, 0.99, 2.89)):
            zpoly(M, "black", poly, 2 * e)
        for sg in (-1, 1):
            ang = np.linspace(0, np.pi / 2, 4)
            arc = [(sg * (0.48 + 0.09 * np.sin(t)), 2.82 + 0.09 * np.cos(t)) for t in ang] + \
                  [(sg * (0.48 + 0.07 * np.sin(t)), 2.82 + 0.07 * np.cos(t)) for t in ang[::-1]]
            zpoly(M, "black", arc if sg < 0 else arc[::-1], 2 * e)
        zpoly(M, "lampring", rrect(-0.24, 0.24, 1.69, 2.20, 0.06, 2), 2 * e)
        zpoly(M, "hboard", rrect(-0.215, 0.215, 1.72, 2.17, 0.05, 2), 3 * e)
        zpoly(M, "red", rect(-0.16, 0.16, 1.76, 1.80), 4 * e)
    else:
        zpoly(M, "lampring", rrect(-0.33, 0.33, 1.74, 2.29, 0.07, 2), e)
        zpoly(M, "display", rrect(-0.30, 0.30, 1.77, 2.26, 0.06, 2), 2 * e)
    # ---- cab block sides (above the body side) and the cab roof ----
    for s in (-1, 1):
        for (y0, z0), (y1, z1) in zip(CABUP, CABUP[1:]):
            xa0, xa1 = [fx(y, z) if z >= ZW else nose(z) for y, z in ((y0, z0), (y1, z1))]   # on the V, start where its legs end
            m = "cabroof" if z0 >= 3.70 - 1e-6 else "cream"
            if abs(z0 - 3.25) < 1e-6:     # the segment with the cab side windows
                panes = [rrect(1.05, 1.43, 3.31, 3.66, 0.04, 1), rrect(1.47, 1.92, 3.31, 3.66, 0.04, 1), rrect(1.97, 2.37, 3.31, 3.66, 0.04, 1)]
                def f(u, v, s=s): return A(u, s * float(np.interp(v, [3.25, 3.70], [1.38, 1.20])), v)
                outer = [(xa0, 3.25), (xr(3.25), 3.25), (xr(3.70), 3.70), (xa1, 3.70)]
                M.holes("cream", outer, panes, f)
                for p in panes: M.fan("cabgl", [f(u, v) + A(0, -s * 0.02, 0) for u, v in p])
            elif abs(z0 - ZF1) < 1e-6:     # red eaves line carried forward along the cab block to x 1.76
                M.quad("cream", A(xa0, s * y0, z0), A(1.76, s * y0, z0), A(1.76, s * y1, z1), A(xa1, s * y1, z1))
                M.quad("red", A(1.76, s * y0, z0), A(xr(z0), s * y0, z0), A(xr(z1), s * y1, z1), A(1.76, s * y1, z1))
            else:
                M.quad(m, A(xa0, s * y0, z0), A(xr(z0), s * y0, z0), A(xr(z1), s * y1, z1), A(xa1, s * y1, z1))
    # rear face of the cab block, between the cab section and the body roof
    cab_ring = [(-y, z) for y, z in reversed(CABUP)] + [(y, z) for y, z in CABUP[1:]]
    body_top = [p for p in PROF if p[1] >= ZF1 - 1e-6]
    M.holes("cream", cab_ring + list(reversed(body_top))[1:-1], [], lambda u, v: A(xr(v), u, v))
    # sloped roof fairing behind the high cab
    fair = [(-1.15, 3.28), (1.15, 3.28), (1.15, 3.60), (0.95, 3.74), (0.55, 3.80), (0.0, 3.81), (-0.55, 3.80), (-0.95, 3.74), (-1.15, 3.60)]
    loft(M, "roof", fair, lambda z: xr(z) - 0.02, lambda z: 2.60 + (3.81 - z) * 5.6, kinks=(3.60, 3.74, 3.80))
    # roof horn and antenna on the cab roof, as drawn
    M.prism("dark", "z", 1.10, 0.48, 0.05, 3.865, 3.95, n=6)
    M.box("dark", 1.00, 1.20, 0.18, 0.32, 3.86, 3.96, faces="top")
    # wipers parked at the bottom of the windscreen
    for u0, u1 in ((0.10, 0.70), (-0.70, -0.10)):
        M.bar("dark", F(-0.004)(u0, 3.34), F(-0.004)(u1, 3.36), 0.025, 0.012)
    # ---- lower front: grey panel with the coupler opening and lamp boxes, black skirt below ----
    cw, cz0, cz1 = (0.45, 0.66, 0.96) if gangway else (0.38, 0.63, 1.10)   # coupler opening: lower and wider below the gangway door
    # grey lower panel and black skirt, bowed in plan like the face and with rounded corners
    gW = pw([(0.49, 1.36), (0.92, 1.40)]); gX = pw([(0.49, 0.16), (0.92, 0.08)])
    round_block(M, "skirt", [0.49, cz0], gW, gX, 1.35, rc=0.28)
    for sg in (-1, 1): round_block(M, "skirt", [cz0, 0.92], gW, gX, 1.35, rc=0.28, side=sg, u_in=cw)
    wc = gW(cz0) - 0.28
    fl = [(gX(cz0) + 0.10 * (u / wc) ** 2, u) for u in (-cw, -0.30, 0.0, 0.30, cw)] + [(0.21, cw), (0.21, -cw)]
    M.holes("skirt", fl, [], lambda x, y: A(x, y, cz0))        # floor of the coupler opening
    round_block(M, "skirtd", [0.20, 0.42, 0.49], pw([(0.20, 1.12), (0.42, 1.31), (0.49, 1.33)]), pw([(0.20, 0.24), (0.49, 0.16)]), 1.35, rc=0.28, cap=True)
    if gangway: zpoly(M, "black", rrect(-cw, cw, 0.86, cz1, 0.04, 1), -0.003)
    else: zpoly(M, "black", [(-0.38, 0.86), (0.38, 0.86), (0.38, 1.10), (0.33, 1.15), (-0.33, 1.15), (-0.38, 1.10)], -0.003)   # coupler opening up into the face
    M.box("black", 0.20, 0.60, -cw, cw, cz0, cz1)
    for sg in (-1, 1):                                                          # lamp boxes on the grey panel
        x0b = 0.10
        M.box("black", x0b, 0.35, sg * 0.79, sg * 1.25, 0.67, 0.92)
        for cu in (0.895, 1.10):
            M.fan("dark", [A(x0b - 0.002, sg * (cu + 0.075 * np.cos(t)), 0.80 + 0.075 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)])
    M.box("coupler", -0.28, 0.25, -0.13, 0.13, 0.74, 0.96)
    M.box("dark", -0.30, -0.24, -0.16, 0.16, 0.72, 0.98)
    M.box("black", 0.28, NOSE0 + 0.1, -1.20, 1.20, 0.80, ZB)

def cab_interior(M, xback=2.60):
    """High-deck driving cab: raised floor, desk, two seats, back wall."""
    zf = 2.62
    M.box("floor", 0.22, xback, -1.25, 1.25, zf - 0.04, zf, faces="top")
    M.extrude_xz("desk", [(0.58, zf), (1.00, zf), (1.00, 3.05), (0.80, 3.18), (0.60, 3.10)], -0.50, 0.50)
    for y in (-0.65, 0.65):
        M.box("dark", 1.20, 1.55, y - 0.22, y + 0.22, zf, zf + 0.45, faces="top")
        M.box("seat", 1.50, 1.60, y - 0.22, y + 0.22, zf + 0.45, zf + 1.05)
    M.holes("lining", [(-1.38, zf - 0.04), (1.38, zf - 0.04), (1.38, 3.25), (1.20, 3.70), (0.0, 3.80), (-1.20, 3.70), (-1.38, 3.25)], [],
            lambda u, v: A(xback - 0.20, u, v))

# ---------------- cars ----------------
BODY = 20.80
PITCH, WW = 1.83, 1.44

def windows_from(x0, n): return [(x0 + k * PITCH, x0 + k * PITCH + WW) for k in range(n)]

CREW = (2.45, 0.26)                     # crew door centre, half width
CDOOR = 4.28                            # passenger door centre
CAB_WINS = windows_from(5.40, 8)
CAB_UNDER = [(5.41, 6.58, 0.34), (7.11, 9.00, 0.30), (9.19, 10.26, 0.40), (10.88, 12.01, 0.40), (12.45, 15.35, 0.32), (15.73, 16.75, 0.50), (19.55, 20.40, 0.55)]
CAB_BOGIES = (3.05, 17.45)

def xe_band(z): return 1.57 + (z - 1.76) * (0.43 / 0.79)        # slanted front end of the window band
def xe_stripe(z): return 1.27 + (z - 1.27) * (0.36 / 0.74)      # slanted rear end of the front stripes

def build_cab_car(lights, motored, gangway=False):
    M = Mesh()
    xc0, xc1 = CREW[0] - CREW[1], CREW[0] + CREW[1]
    for s in (-1, 1):
        band0 = [(xe_band(BAND[0]), BAND[0]), (xc0, BAND[0]), (xc0, BAND[1]), (xe_band(BAND[1]), BAND[1])]
        panel(M, s, NOSE0, xc0, band=band0)
        door(M, s, CREW[0], CREW[1], win=(2.27, 2.61, 1.88, 2.64), opens=False)   # crew door
        panel(M, s, xc1, CDOOR - 0.36)
        door(M, s, CDOOR, 0.36, win=(4.03, 4.53, 1.85, 2.70), slide=-1)   # slides forward into the plain wall behind the crew door
        panel(M, s, CDOOR + 0.36, BODY, CAB_WINS)
        # red front stripes running back from the corner, with their slanted rear ends
        edges = [PANEL[0]] + [z for ab in LINES for z in ab] + [PANEL[1]]
        for z0, z1 in zip(edges[0::2], edges[1::2]):
            side_poly(M, "red", s, [(NOSE0, z0), (xe_stripe(z0), z0), (xe_stripe(z1), z1), (NOSE0, z1)])
        for xr in (2.17, 2.73):           # grab rails beside the crew door
            M.box("leaf", xr - 0.015, xr + 0.015, s * FLAT, s * (FLAT + 0.03), 1.10, 2.40)
        M.box("equip2", 2.25, 2.65, s * 1.10, s * 1.36, 0.62, 0.86)      # step under the crew door
        side_poly(M, "display", s, rrect(5.52, 6.20, 2.71, 2.93, 0.05, 2), off=0.006)   # side destination indicator
    roof_strip(M, 2.53, BODY)   # starts just inside the forward-leaning rear edge of the cab block
    floorpan(M, NOSE0, BODY)
    end_wall(M, BODY, 1)
    # vestibule partition and the saloon
    saloon(M, 4.80, BODY - 0.04, CAB_WINS, seat_rows(5.10, BODY - 0.80), gang0=True)
    M.quad("floor", A(2.75, -LIN, FLOOR), A(4.80, -LIN, FLOOR), A(4.80, LIN, FLOOR), A(2.75, LIN, FLOOR))
    for s in (-1, 1):
        M.holes("lining", rect(2.75, 4.80, 1.25, LTOP), [rect(CDOOR - 0.36, CDOOR + 0.36, 1.25, 2.84)], lambda u, v, s=s: A(u, s * LIN, v))
    M.holes("lining", XSECT, [], lambda u, v: A(2.75, u, v))
    for s in (-1, 1):   # equipment room walls under the high-deck cab, seen through the crew door window
        M.quad("lining", A(0.45, s * LIN, FLOOR), A(2.75, s * LIN, FLOOR), A(2.75, s * LIN, 2.58), A(0.45, s * LIN, 2.58))
    build_cab(M, lights, gangway)
    cab_interior(M)
    under(M, 1.40, BODY - 0.30, CAB_UNDER, CAB_BOGIES, motored)
    roof_box(M, 19.55, 20.15, w=0.30, h=0.08)
    M.bar("dark", (5.25, 0.0, 3.38), (5.25, 0.0, 3.62), 0.05, 0.05)       # spike antenna behind the fairing
    M.box("dark", 5.15, 5.35, -0.10, 0.10, 3.36, 3.42, faces="top")
    return M

MID_LEN, M0, M1 = 21.30, 0.25, 21.05
MID_DOOR = M0 + 0.95                     # door near one end of each intermediate car
UNDER = {
    "M380": [(4.6, 5.9, 0.40), (6.3, 8.6, 0.34), (9.0, 10.2, 0.42), (10.6, 13.6, 0.32), (14.0, 15.2, 0.45)],
    "M381": [(4.8, 6.2, 0.42), (6.6, 9.8, 0.30), (10.2, 11.4, 0.40), (11.8, 14.6, 0.32), (15.0, 15.9, 0.48)],
    "T":    [(5.6, 6.8, 0.36), (7.6, 9.4, 0.42), (11.0, 13.2, 0.36)],
}
MID_BOGIES = (M0 + 3.30, M1 - 3.30)

def build_mid(kind, n_win, pantos=()):
    M = Mesh()
    wins = windows_from(MID_DOOR + 1.05, n_win)
    for s in (-1, 1):
        panel(M, s, M0, MID_DOOR - 0.36)
        door(M, s, MID_DOOR, 0.36, slide=1)   # slides towards the middle of the car (no room at the end)
        panel(M, s, MID_DOOR + 0.36, M1, wins)
        side_poly(M, "display", s, rrect(wins[0][0] + 0.12, wins[0][0] + 0.80, 2.71, 2.93, 0.05, 2), off=0.006)   # side destination indicator
        if n_win < 10:   # toilet and washroom at the far end: one small frosted window
            x0 = M1 - 1.30
            M.fan("lining", [A(u, s * (FLAT - 0.02), v) for u, v in rrect(x0, x0 + 0.55, 2.10, 2.46, 0.06, 1)])
    roof_strip(M, M0, M1)
    floorpan(M, M0, M1)
    end_wall(M, M1, 1); end_wall(M, M0, -1)
    xs0 = MID_DOOR + 0.70
    xs1 = M1 - 0.02 if n_win >= 10 else M1 - 1.60
    for s in (-1, 1):
        M.holes("lining", rect(M0 + 0.05, xs0, 1.25, LTOP), [rect(MID_DOOR - 0.36, MID_DOOR + 0.36, 1.25, 2.84)], lambda u, v, s=s: A(u, s * LIN, v))
    saloon(M, xs0, xs1, wins, seat_rows(xs0 + 0.25, xs1 - 0.10), part1=(n_win < 10))
    M.quad("floor", A(M0, -LIN, FLOOR), A(xs0, -LIN, FLOOR), A(xs0, LIN, FLOOR), A(M0, LIN, FLOOR))
    under(M, M0 + 0.15, M1 - 0.15, UNDER[kind], MID_BOGIES, kind != "T")
    for xb in (M0 + 1.4, M1 - 1.4):
        roof_box(M, xb - 0.30, xb + 0.30, w=0.30, h=0.08)
    for px in pantos:
        panto(M, px, raised=True)
        M.prism("insul", "z", px + (1.05 if px < 10 else -1.05), 0.30, 0.06, 3.38, 3.58, n=6)   # lightning arrester
    return M

# front to rear: car 6 (KuMoHa 381, Okayama end) leads, car 1 (KuHa 381) at the rear, turned round.
FORMATION = [
    ("car6_kumoha_381", lambda: build_cab_car("head", True), False, BODY + 0.25),
    ("car5_moha_380", lambda: build_mid("M380", 9, (M0 + 3.4, M1 - 3.4)), True, MID_LEN),
    ("car4_saha_381", lambda: build_mid("T", 10), True, MID_LEN),
    ("car3_moha_381", lambda: build_mid("M381", 10), True, MID_LEN),
    ("car2_moha_380", lambda: build_mid("M380", 9, (M0 + 3.4, M1 - 3.4)), True, MID_LEN),
    ("car1_kuha_381", lambda: build_cab_car("tail", False), True, BODY + 0.25),
]
SPARE = [("spare_kuha_381_0_gangway", lambda: build_cab_car("head", False, gangway=True))]

if __name__ == "__main__":
    OUT = sys.argv[1]
    man = []
    for name, fn, flip, ln in FORMATION:
        n = write_glb(fn(), f"{OUT}/{name}.glb", name, generator="JP Trains low poly builder (JNR 381)")
        man.append(dict(file=name, flip=flip, gap=0.0, length=round(ln, 3))); print(name, n, "tris")
    for name, fn in SPARE:
        print(name, write_glb(fn(), f"{OUT}/{name}.glb", name, generator="JP Trains low poly builder (JNR 381)"), "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
