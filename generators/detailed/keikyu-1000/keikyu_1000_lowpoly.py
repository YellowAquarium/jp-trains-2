"""Keikyu New 1000 (second generation 1000 series), stainless cars with the red film livery (the set 301 photo),
simplified low poly, 8-car set -> one .glb per car plus formation.json.   usage: python keikyu_1000_lowpoly.py OUTDIR

Built with the shared low poly kit, like the JR sets, with these differences:
- 18 m cars (body 17.5 m) on 1,435 mm gauge; body 2.80 m wide with straight sides, roof crown 3.60 m above the rail;
- three double doors a side (1.30 m), 3.345 m from the body end to the first door centre, a 2.325 m window
  between doors (centre pillar 75 mm) and a 1.455 m window at each car end (Japanese Wikipedia), matching the side drawing;
- livery from the photo: red film below the windows with a thin white line, bare stainless round the windows,
  a red band above them; the door leaves carry the same bands; on the cab cars a bare stainless panel with
  "KEIKYU" behind the crew door, its front edge slanting back, in place of the small window of the painted cars;
- cab front leaning back above the white band, a black glazed upper half (gangway door on the viewer's left, wide
  windscreen in front of the driver, one long display across the top with a headlight at each end), the run number
  and "1000" on the white band, oval express and tail lamps in the red lower half and a silver skirt round the coupler;
- stainless 8-car formation (6 motored cars, 2 trailers) with five pantographs: two on each M1 car at the ends of
  the set (M1u, M1s) and one on the middle M1 car (M1u'), knees pointing to the car ends.
In the models x = 0 is the front coupler face of the car; car 1 (M2uc, Uraga end) leads the set.
"""
import sys, json, os
import numpy as np
import mapbox_earcut as earcut
import lowpoly_kit as K

# ---------- 18 m car, 2.80 m straight-sided body: patch the kit before anything uses it ----------
HALFK = [(1.36, 1.05), (1.39, 1.20), (1.40, 1.55), (1.40, 3.10), (1.37, 3.26), (1.26, 3.38), (0.95, 3.50), (0.52, 3.575), (0.0, 3.60)]
K.HALF[:] = HALFK
K.PROF[:] = K.loop(HALFK)
K.HZ = np.array([z for _, z in HALFK[:4]]); K.HY = np.array([y for y, _ in HALFK[:4]])
K.FLAT = 1.40
K.LIN = 1.33
K.CEIL[:] = [(K.LIN, K.LTOP), (1.16, 3.26), (0.80, 3.37), (0.0, 3.42)]
K.CEIL_LOOP[:] = K.loop(K.CEIL)
K.XSECT[:] = [(-K.LIN, K.FLOOR), (K.LIN, K.FLOOR)] + [(y, z) for y, z in K.CEIL] + [(-y, z) for y, z in reversed(K.CEIL[:-1])]
K.END0, K.END1, K.CARLEN = 0.25, 17.75, 18.0

from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, DOOR_R, DI, clipz, loop, FLOOR, side_strip, roof_strip, door,
                         end_wall, lining, shell_interior, bench, screen, roof_gear, write_glb, leaf, _nullpart)
END0, END1 = K.END0, K.END1
FLAT, LIN, PROF = K.FLAT, K.LIN, K.PROF

MAT.update({
    "kqred":  dict(c=(200, 26, 38), metal=0.1, rough=0.42),     # Keikyu red film (and the red of the cab front)
    "kqwhite": dict(c=(244, 241, 230), metal=0.0, rough=0.45),  # white line on the sides, white band on the front
    "leaf":   dict(c=(196, 25, 37), metal=0.1, rough=0.42),     # crew door leaf, all red
    "leafs":  dict(c=(182, 186, 192), metal=0.45, rough=0.38),  # bare stainless upper part of the passenger door leaves
    "roof":   dict(c=(176, 178, 182), metal=0.2, rough=0.7),    # light grey roof
    "skirt":  dict(c=(196, 199, 204), metal=0.45, rough=0.38),  # silver skirt
    "seat":   dict(c=(176, 52, 60), metal=0.0, rough=0.85),     # red seat moquette
    "cabgl":  dict(c=(14, 20, 26), metal=0.3, rough=0.05, alpha=0.72),
    "headoff": dict(c=(214, 218, 222), metal=0.3, rough=0.2),
    "disp":   dict(c=(34, 40, 52), metal=0.2, rough=0.3),       # front display, unlit
    "seam":   dict(c=(92, 92, 96), metal=0.2, rough=0.6),       # fine panel line on the front
})

WIN = (1.88, 2.80)                 # side windows
LOWER = [(1.55, 1.57, "kqred"), (1.57, 1.66, "kqwhite"), (1.66, 1.76, "kqred")]   # flat bands below the bare stainless
BARE = (1.76, 3.00)                # bare stainless round the windows; red film above and below (photo)
DOOR_TOP = 3.00                    # door opening top (1.85 m doors on a 1.15 m floor)
DOOR_WIN = (1.95, 2.76)

# ---------- sides ----------
def kq_panel(M, s, a, b, wins, bare_from=None):
    """Side wall between doors: red film below with the white line, bare stainless round the windows, red above.
    bare_from moves the start of the bare stainless back (cab cars: all red ahead of it)."""
    side_strip(M, "kqred", s, a, b, 1.05, 1.55)
    f = lambda u, v: A(u, s * FLAT, v)
    c0 = a if bare_from is None else min(max(a, bare_from), b)
    if c0 > a:
        M.quad("kqred", f(a, 1.55), f(c0, 1.55), f(c0, 3.10), f(a, 3.10))
    if c0 < b:
        for z0, z1, m in LOWER: M.quad(m, f(c0, z0), f(b, z0), f(b, z1), f(c0, z1))
        M.quad("kqred", f(c0, BARE[1]), f(b, BARE[1]), f(b, 3.10), f(c0, 3.10))
        holes = [rrect(w[0], w[1], WIN[0], WIN[1], WIN_R) for w in wins]
        M.holes("stain", rect(c0, b, BARE[0], BARE[1]), holes, f)
        for w, h in zip(wins, holes):
            M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * LIN, v) for u, v in h])
            M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            if w[2] is not None:
                xm = w[0] + (w[1] - w[0]) * w[2]
                M.quad("reveal", A(xm - 0.0375, s * (FLAT - 0.025), WIN[0]), A(xm + 0.0375, s * (FLAT - 0.025), WIN[0]),
                       A(xm + 0.0375, s * (FLAT - 0.025), WIN[1]), A(xm - 0.0375, s * (FLAT - 0.025), WIN[1]))

# "KEIKYU" panel behind the crew door on the cab cars: bare stainless with its front edge slanting back as it rises
PANEL_EDGE = ((1.72, BARE[0]), (2.06, BARE[1]))     # (x, z) at the bottom and at the top of the bare stainless
KEIKYU_BOX = (1.98, 2.84, 2.42, 2.69)                 # x0, x1, z0, z1 of the lettering

def cab_panel(M, s, a, b):
    """Side wall between the crew door and the first passenger door on a cab car (photo of set 301)."""
    side_strip(M, "kqred", s, a, b, 1.05, 1.55)
    f = lambda u, v: A(u, s * FLAT, v)
    for z0, z1, m in LOWER: M.quad(m, f(a, z0), f(b, z0), f(b, z1), f(a, z1))
    M.quad("kqred", f(a, BARE[1]), f(b, BARE[1]), f(b, 3.10), f(a, 3.10))
    (xb, zb), (xt, zt) = PANEL_EDGE
    M.holes("kqred", [(a, zb), (xb, zb), (xt, zt), (a, zt)], [], f)
    M.holes("stain", [(xb, zb), (b, zb), (b, zt), (xt, zt)], [], f)
    x0, x1, z0, z1 = KEIKYU_BOX
    for t in text_tris("KEIKYU", (0.0, 1.0, z0, z1)):
        # reads left to right from either side: on +y the viewer's right is -x
        pts = [(x0 + u * (x1 - x0), v) if s < 0 else (x1 - u * (x1 - x0), v) for u, v in t]
        M.tri("black", *[A(u, s * (FLAT + 0.003), v) for u, v in pts])

def kq_door(M, s, d, half=0.65, jamb=0.05):
    """Recessed double sliding door, leaves red with the white line below and bare stainless above, a narrow window
    each (opens, scriptable)."""
    x0, x1 = d - half, d + half
    z0, z1 = 1.08, DOOR_TOP
    f = lambda u, v: A(u, s * FLAT, v)
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        side_strip(M, "stain", s, ja, jb, 1.05, 1.55)
        side_strip(M, "kqred", s, ja, jb, 1.05, 1.55)
        for bz0, bz1, m in LOWER: M.quad(m, f(ja, bz0), f(jb, bz0), f(jb, bz1), f(ja, bz1))
        M.quad("stain", f(ja, BARE[0]), f(jb, BARE[0]), f(jb, BARE[1]), f(ja, BARE[1]))
        M.quad("kqred", f(ja, BARE[1]), f(jb, BARE[1]), f(jb, 3.10), f(ja, 3.10))
    M.quad("kqred", f(x0, z1), f(x1, z1), f(x1, 3.10), f(x0, 3.10))
    side_strip(M, "kqred", s, x0, x1, 1.05, z0)
    yl = s * (FLAT - DI)
    g = lambda u, v: A(u, yl, v)
    wins = [(d - 0.49, d - 0.16), (d + 0.16, d + 0.49)]
    for la, lb, dirn in ((x0, d, -1), (d, x1, 1)):
        with leaf(M, s, la, lb, dirn, group=("door", s, round(d, 3)), y=FLAT - DI):
            side_strip(M, "kqred", s, la, lb, z0, 1.55, inset=DI)
            for bz0, bz1, m in LOWER: M.quad(m, g(la, bz0), g(lb, bz0), g(lb, bz1), g(la, bz1))
            holes = [rrect(a, b, DOOR_WIN[0], DOOR_WIN[1], DOOR_R) for a, b in wins if a >= la - 1e-6 and b <= lb + 1e-6]
            M.holes("leafs", rect(la, lb, BARE[0], z1), holes, g)
            for h in holes:
                M.fan("glass", [A(u, yl - s * 0.01, v) for u, v in h])
            e0, e1 = (d - 0.01, d) if lb <= d + 1e-9 else (d, d + 0.01)
            side_strip(M, "black", s, e0, e1, z0, z1, inset=DI - 0.004)
    zs = [z0] + [z for z in K.HZ if z0 < z < z1] + [z1]
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("reveal", A(xe, s * K.oy(a), a), A(xe, s * K.oy(b), b), A(xe, s * (K.oy(b) - DI), b), A(xe, s * (K.oy(a) - DI), a))
    for z in (z0, z1):
        M.quad("reveal", A(x0, s * K.oy(z), z), A(x1, s * K.oy(z), z), A(x1, s * (K.oy(z) - DI), z), A(x0, s * (K.oy(z) - DI), z))

def side_display(M, s, x0=11.30, x1=12.10):
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(x0, x1, 2.975, 3.125)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(x0 + 0.05, x1 - 0.05, 3.00, 3.10)])

def sill(M, xa, xb):
    """Red body side below the floor line, 0.90 to 1.05 m, with the ends closed."""
    for s in (-1, 1):
        M.quad("kqred", A(xa, s * 1.36, 0.90), A(xb, s * 1.36, 0.90), A(xb, s * 1.36, 1.05), A(xa, s * 1.36, 1.05))
    for xe in (xa, xb):
        M.quad("kqred", A(xe, -1.36, 0.90), A(xe, 1.36, 0.90), A(xe, 1.36, 1.05), A(xe, -1.36, 1.05))
    M.quad("dark", A(xa, -1.36, 0.90), A(xb, -1.36, 0.90), A(xb, 1.36, 0.90), A(xa, 1.36, 0.90))

# ---------- cab front ----------
KINKS = (1.58, 1.93, 3.20)     # white band bottom, white band top (black starts), black stops wrapping (side still upright)
def xf(z):
    """Face position: upright below the ivory band's top, leaning back above it (side drawing)."""
    return 0.30 if z < 1.93 else 0.30 + (z - 1.93) * 0.15

# face outline (R0) and the body section at XN (R2), same point count each. The corner between them is a smooth
# quarter ellipse: across and up it follows sin, along the car 1 - cos, so it leaves the face square to it and meets
# the side and the roof tangent to them (no crease at either edge).
R0H = [(1.20, 0.90), (1.20, 1.05), (1.20, 1.20), (1.20, 1.55), (1.20, 2.95), (1.17, 3.13), (1.10, 3.26), (0.95, 3.35), (0.50, 3.41), (0.0, 3.42)]
FACE_U = 1.20     # half width of the front face; beyond it the corner rounds into the side
BOW, BOW_P = 0.12, 2.2     # the face bows outward in plan: 0.12 m further back at its edges than in the middle (photo of 024)

def bow(u):
    return BOW * min(abs(u) / FACE_U, 1.0) ** BOW_P

def dbow(u):
    """slope of the bow, metres back per metre outward, at |u|"""
    return BOW * BOW_P / FACE_U * min(abs(u) / FACE_U, 1.0) ** (BOW_P - 1)

def dens(poly, step=0.12):
    """outline with extra points so no edge is longer than step (the face is curved, so long edges would cut its chord)"""
    out = []
    for (u0, v0), (u1, v1) in zip(poly, poly[1:] + poly[:1]):
        n = max(1, int(np.ceil(np.hypot(u1 - u0, v1 - v0) / step)))
        out += [(u0 + (u1 - u0) * k / n, v0 + (v1 - v0) * k / n) for k in range(n)]
    return out

def curved_holes(M, m, outer, holes, f, step=0.12):
    """flat polygon with holes, cut into narrow upright strips so that, mapped onto the curved face, it follows the curve"""
    from shapely.geometry import Polygon, box
    from shapely.geometry.polygon import orient
    P = Polygon(dens(outer, step), [dens(h, step) for h in holes])
    if not P.is_valid: P = P.buffer(0)
    u0, v0, u1, v1 = P.bounds
    # cut lines at odd multiples of half a step: the same on both sides of the centre line, and off the outline's corners
    cuts = np.arange(np.floor(u0 / step - 0.5) * step + step / 2, u1 + step, step)
    for a, b in zip(cuts, cuts[1:]):
        piece = P.intersection(box(a, v0 - 1, b, v1 + 1))
        for g in getattr(piece, "geoms", [piece]):
            if g.geom_type != "Polygon" or g.area < 1e-9: continue
            g = orient(g)
            M.holes(m, list(g.exterior.coords)[:-1], [list(r.coords)[:-1] for r in g.interiors], f)
R2H = [(1.36, 0.90)] + HALFK
XN = 0.90
CORNER_T = tuple(np.linspace(0.0, 1.0, 13))     # rings round the corner, close together so it reads as one smooth radius
# the back edge of the black glazing (and of the white band below it) as one flowing curve, traced from the photo of 024
# seen from the side: it bows gently back along the side, sweeps forward at the bottom of the white band, and at the
# top arcs forward with a large radius over the headlight into the black's top edge. Measured as s, the distance from
# the centre line across the face and then round the corner.
WRAP_T_MID = 0.36     # how far round the corner the black's edge reaches at mid height, as a ring parameter
WHITE_LOW = 0.03     # at its bottom edge the white band ends this far in from the face's edge, so its end sweeps forward
ARC_ZC = 2.91         # the edge runs straight up the side to here, then arcs forward to meet the face's edge at the
                      # top of the black (KINKS[2]); its radius follows from that (traced photo of 024)
BOW_Z = 2.30          # below this the edge sweeps forward towards the bottom of the white band
EDGE_ROWS = (2.80, 2.90, 3.00, 3.06)    # extra outline rows so the curved edge maps closely onto the corner

_D = {}
def Bs(z):
    """how far the black (or white) reaches at height z, measured as s; below 0 where there is none"""
    D0, DL = _D["mid"], _D["low"]
    if z < KINKS[0] or z > ARC_Z_EDGE + 1e-9: return -1.0
    if z <= ARC_ZC:
        d = D0 if z >= BOW_Z else D0 - (D0 - DL) * ((BOW_Z - z) / (BOW_Z - KINKS[0])) ** 2
        return FACE_U + d
    return FACE_U + D0 - ARC_K * (z - ARC_ZC) ** 2

def _corner_len(t1, z=2.5, y0=FACE_U, y2=1.40):
    """length round the corner, from the face edge to ring parameter t1, at a height where the side is upright"""
    xe, k, dy = xf(z) + bow(y0), dbow(y0), y2 - y0
    ts = np.linspace(0.0, t1, 60)
    pts = [(xe + k * dy * np.sin(t * np.pi / 2) + (XN - xe - k * dy) * (1 - np.cos(t * np.pi / 2)), y0 + dy * np.sin(t * np.pi / 2)) for t in ts]
    return float(np.sum(np.hypot(*np.diff(np.array(pts), axis=0).T)))
_D["mid"], _D["low"] = _corner_len(WRAP_T_MID), WHITE_LOW
ARC_Z_EDGE = 3.30     # the arc meets the face's rounded top edge here, where the black on the face reaches the edge too
_U_EDGE = float(np.interp(ARC_Z_EDGE, [3.26, 3.35], [1.10, 0.95]))     # the face outline's half width at that height
# a parabola rather than a circle: upright where it leaves the side, and at the face's edge it runs on in the same
# direction as the face's rounded top edge, so the black's top edge has no kink where the two meet
ARC_K = (FACE_U + _D["mid"] - _U_EDGE) / (ARC_Z_EDGE - ARC_ZC) ** 2
print("arc: D0 %.3f DL %.3f, crosses the face edge at z %.3f" % (_D["mid"], _D["low"], ARC_Z_EDGE), file=sys.stderr)

def split_at(half, zs=KINKS):
    out = [half[0]]
    for (y0, z0), (y1, z1) in zip(half, half[1:]):
        for z in (zs if z1 > z0 else reversed(zs)):
            if min(z0, z1) + 1e-6 < z < max(z0, z1) - 1e-6:
                f = (z - z0) / (z1 - z0); out.append((y0 + (y1 - y0) * f, z))
        out.append((y1, z1))
    return out

def clip_poly(poly, zmin=None, zmax=None):
    out = []
    for p in clipz(poly, zmin, zmax):
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
    return out

def arc_top(y0, y1, z0, z1, rt, n=6):
    """Top of a panel with rounded top corners: from (y0, z0) up, across and down to (y1, z0)."""
    pts = [(y0, z0)]
    for cy, cz, a0 in ((y0 + rt, z1 - rt, 180), (y1 - rt, z1 - rt, 90)):
        for k in range(n + 1):
            t = np.radians(a0 - 90 * k / n)
            pts.append((cy + rt * np.cos(t), cz + rt * np.sin(t)))
    pts.append((y1, z0))
    return pts

# face layout, +y is the viewer's left (the gangway door side), measured off the front drawing and the photos
BL_Z0 = 1.93           # bottom of the black glazed half (top of the white band)
BL_SQ = 0.94           # the black's top edge follows the face's top edge, squashed down towards the upright sides
DOORWIN = dens(rrect(0.54, 1.13, 1.99, 2.80, 0.04))               # window in the gangway door
SCREEN = dens(rrect(-1.13, 0.41, 1.99, 2.80, 0.05))               # windscreen in front of the driver
DISPLAY = dens(rect(-0.86, 0.86, 3.03, 3.24))                     # one long display between the headlights (photo of set 301)
HEADL = {s: dens(rrect(*sorted((s * 0.92, s * 1.08)), 3.04, 3.19, 0.05)) for s in (-1, 1)}
LAMP = {s: dens(rrect(*sorted((s * 0.64, s * 1.06)), 1.19, 1.36, 0.08, 3)) for s in (-1, 1)}   # oval express / tail lamps
DOOR_U = (0.475, 1.16)                                      # gangway door edges
DOOR_Z0 = 1.09
RUN_BOX = (-1.10, -0.72, 1.68, 1.85)                        # run number "301" on the white band, viewer's left
LOGO_BOX = (0.15, 1.07, 1.66, 1.89)                         # "1000" on the ivory band, viewer's right (u = viewer's right, y = -u)

def text_tris(text, box):
    """text traced from a bold oblique font, as triangles in (u, v) metres fitted into box (u0, u1, v0, v1)."""
    from PIL import Image, ImageDraw, ImageFont
    import cv2, mapbox_earcut as earcut
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf", 400)
    im = Image.new("L", (400 * len(text) + 200, 520), 0); d = ImageDraw.Draw(im)
    d.text((40, 40), text, fill=255, font=fnt)
    m = np.array(im) > 127
    ys, xs = np.nonzero(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape
    cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hier = hier[0]; out = []
    for i, c in enumerate(cs):
        if hier[i][3] != -1: continue
        rings = [c]; j = hier[i][2]
        while j != -1: rings.append(cs[j]); j = hier[j][0]
        polys = [cv2.approxPolyDP(r, 2.0, True)[:, 0, :].astype(float) for r in rings]
        polys = [p for p in polys if len(p) >= 3]
        verts = np.concatenate(polys); ends = np.cumsum([len(p) for p in polys]).astype(np.uint32)
        tri = np.asarray(earcut.triangulate_float64(verts, ends)).reshape(-1, 3)
        out.append(verts[tri])
    T = np.concatenate(out)
    u0, u1, v0, v1 = box
    u = u0 + T[..., 0] / w * (u1 - u0); v = v1 - T[..., 1] / h * (v1 - v0)
    return np.stack([u, v], -1)

def build_cab(M, lights):
    ZS = tuple(sorted(KINKS + EDGE_ROWS + (ARC_Z_EDGE,)))     # extra rows where the black's end rounds off
    R0, R2 = loop(split_at(R0H, ZS)), loop(split_at(R2H, ZS))
    assert len(R0) == len(R2)
    # extra points along the outline (in step with the body section) so the face's curved edge and the corner share
    # every vertex: no chord can open a slit between them
    A0, A2 = [], []
    for i in range(len(R0)):
        j = (i + 1) % len(R0)
        n = max(1, int(np.ceil(np.hypot(R0[j][0] - R0[i][0], R0[j][1] - R0[i][1]) / 0.12)))
        fs = {k / n for k in range(n)}
        ua, ub = R0[i][0], R0[j][0]
        if abs(ub - ua) > 1e-9:     # also where the edge crosses a cut line of curved_holes, so the face has no extra vertex there
            for c in (np.arange(25) - 12.5) * 0.12:      # the same lines as in curved_holes
                f_ = (c - ua) / (ub - ua)
                if 1e-6 < f_ < 1 - 1e-6: fs.add(f_)
        for f_ in sorted(fs):
            A0.append((R0[i][0] + (R0[j][0] - R0[i][0]) * f_, R0[i][1] + (R0[j][1] - R0[i][1]) * f_))
            A2.append((R2[i][0] + (R2[j][0] - R2[i][0]) * f_, R2[i][1] + (R2[j][1] - R2[i][1]) * f_))
    R0, R2 = A0, A2
    def ring(t):
        # leaves the face along its own curve (slope dbow) and meets the side square to the car (tangent along x)
        sa, ca = np.sin(t * np.pi / 2), 1 - np.cos(t * np.pi / 2)
        out = []
        for (y0, z0), (y2, z2) in zip(R0, R2):
            xe, k, dy = xf(z0) + bow(y0), dbow(y0), abs(y2) - abs(y0)
            out.append(A(xe + k * dy * sa + (XN - xe - k * dy) * ca, y0 + (y2 - y0) * sa, z0 + (z2 - z0) * sa))
        return out
    RINGS = [ring(t) for t in CORNER_T]

    def band_mat(z, t):
        if KINKS[0] <= z < KINKS[2] and t < WRAP_T_MID - 1e-9:
            return "kqwhite" if z < KINKS[1] else "black"
        return "kqred"
    n = len(R0)
    TT = np.linspace(0.0, 1.0, 81)
    RR = np.array([ring(t) for t in TT])
    ARCL = np.vstack([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(RR, axis=0), axis=2), axis=0)])
    def edge_mat(s_, z):
        if KINKS[0] <= z < ARC_Z_EDGE and s_ <= Bs(z): return "kqwhite" if z < KINKS[1] else "black"
        return "kqred"
    for k in range(len(RINGS) - 1):
        Ra, Rb = RINGS[k], RINGS[k + 1]
        for i in range(n):
            j = (i + 1) % n
            zm = (R0[i][1] + R0[j][1]) / 2
            top = min(R2[i][1], R2[j][1]) >= 3.379 and k == len(RINGS) - 2    # grey roof starts on one clean ring
            if top or not (KINKS[0] <= zm < ARC_Z_EDGE):
                M.quad("roof" if top else band_mat(zm, CORNER_T[k]), Ra[i], Ra[j], Rb[j], Rb[i]); continue
            P = [Ra[i], Ra[j], Rb[j], Rb[i]]
            zi, zj = R0[i][1], R0[j][1]
            u0 = (abs(R0[i][0]) + abs(R0[j][0])) / 2
            arcl = (ARCL[:, i] + ARCL[:, j]) / 2
            ta, tb = CORNER_T[k], CORNER_T[k + 1]
            if abs(zj - zi) < 1e-6:
                M.quad(edge_mat(u0 + np.interp((ta + tb) / 2, TT, arcl), zm), *P); continue
            zlo, zhi = min(zi, zj), max(zi, zj)
            zs = np.linspace(zlo, zhi, 9)
            def tb_at(z):
                w = (z - zi) / (zj - zi)
                u_ = abs(R0[i][0]) + (abs(R0[j][0]) - abs(R0[i][0])) * w
                al = ARCL[:, i] + (ARCL[:, j] - ARCL[:, i]) * w
                return float(np.interp(Bs(z) - u_, al, TT)) if Bs(z) - u_ >= 0 else -1.0
            tbz = [tb_at(z) for z in zs]
            if all(t_ >= tb for t_ in tbz) or all(t_ <= ta for t_ in tbz):    # the edge does not cross this quad
                M.quad(edge_mat(u0 + np.interp((ta + tb) / 2, TT, arcl), zm), *P); continue
            # cut the quad exactly along the curve, in its own (t, z) space
            from shapely.geometry import Polygon as SP, box as sbox
            from shapely.geometry.polygon import orient
            qrect = sbox(ta, zlo, tb, zhi)
            reg = SP([(ta - 1, zlo - 1)] + [(max(t_, ta - 0.5), z_) for t_, z_ in zip(tbz, zs)] + [(ta - 1, zhi + 1)]).buffer(0)
            inside, outside = qrect.intersection(reg), qrect.difference(reg)
            def pt(t_, z_):
                f = (t_ - ta) / (tb - ta); w = (z_ - zi) / (zj - zi)
                lo = Ra[i] + (Rb[i] - Ra[i]) * f; hi = Ra[j] + (Rb[j] - Ra[j]) * f
                return lo + (hi - lo) * w
            nq = np.cross(P[1] - P[0], P[2] - P[0])
            for geom, mat in ((inside, "kqwhite" if zm < KINKS[1] else "black"), (outside, "kqred")):
                for g in getattr(geom, "geoms", [geom]):
                    if g.geom_type != "Polygon" or g.area < 1e-12: continue
                    g = orient(g)
                    ext = list(g.exterior.coords)[:-1]
                    idx = earcut.triangulate_float64(np.array(ext, float), np.array([len(ext)], np.uint32))
                    for q in range(0, len(idx), 3):
                        a_, b_, c_ = (pt(*ext[idx[q + r]]) for r in range(3))
                        cr = np.cross(b_ - a_, c_ - a_)
                        if np.linalg.norm(cr) < 1e-8: continue         # sliver from collinear points on the cut
                        if np.dot(cr, nq) < 0: b_, c_ = c_, b_
                        M.tri(mat, a_, b_, c_)
    face = lambda u, v: A(xf(v) + bow(u), u, v)
    outline = R0
    # red lower half with the lamp openings, ivory band, red top round the black glazed half
    curved_holes(M, "kqred", clip_poly(outline, zmax=KINKS[0]), [LAMP[-1], LAMP[1]], face)
    from shapely.geometry import Polygon as SP
    zz = np.linspace(KINKS[0], KINKS[1], 40)
    PW = SP([(-Bs(z), z) for z in zz] + [(Bs(z), z) for z in zz[::-1]]).buffer(0)
    WB = SP(dens(clip_poly(outline, zmin=KINKS[0], zmax=KINKS[1]))).buffer(0)
    for geom, mat in ((WB.intersection(PW), "kqwhite"), (WB.difference(PW), "kqred")):    # the white band's ends sweep forward
        for g in getattr(geom, "geoms", [geom]):
            if g.geom_type != "Polygon" or g.area < 1e-9: continue
            curved_holes(M, mat, list(g.exterior.coords)[:-1], [], face)
    def over_top(poly, z0):
        """the outline above z0, from its point on -y over the top to its point on +y"""
        up = clip_poly(poly, zmin=z0)
        ib = [k for k, (u, v) in enumerate(up) if abs(v - z0) < 1e-9]
        k0 = min(ib, key=lambda k: up[k][0]); k1 = max(ib, key=lambda k: up[k][0])
        seq = up[k0:] + up[:k0]
        if seq[1][1] <= z0 + 1e-9: seq = [seq[0]] + seq[1:][::-1]
        return seq[:seq.index(up[k1]) + 1]
    # the black reaches the face's sides (no red strip between it and the black on the corners) and its top edge runs
    # just inside the face's top edge, so the black stops where the face curves over into the roof
    squash = lambda pts: [(u, v if v <= ARC_Z_EDGE else ARC_Z_EDGE + (v - ARC_Z_EDGE) * BL_SQ) for u, v in pts]
    cap = over_top(outline, ARC_Z_EDGE)
    curved_holes(M, "kqred", cap + squash(cap)[::-1][1:-1], [], face)
    BLACK = squash(over_top(outline, BL_Z0))
    # black glazed half: door window, windscreen, the display, two headlights
    # the black runs up to just inside the face's rounded top edge; the arc of its end is on the corners
    from shapely.geometry import Polygon as SP
    BP = SP(dens(BLACK)).buffer(0)
    for geom, mat, hl in ((BP, "black", True),):
        for g in getattr(geom, "geoms", [geom]):
            if g.geom_type != "Polygon" or g.area < 1e-9: continue
            curved_holes(M, mat, list(g.exterior.coords)[:-1],
                         [DOORWIN, SCREEN, DISPLAY, HEADL[-1], HEADL[1]] if hl else [], face)
    D = 0.04
    for w in (DOORWIN, SCREEN):
        M.ring_wall("black", [face(u, v) for u, v in w], [A(xf(v) + bow(u) + D, u, v) for u, v in w])
        M.fan("cabgl", [A(xf(v) + bow(u) + D, u, v) for u, v in w])
    for d in (DISPLAY,):
        M.ring_wall("black", [face(u, v) for u, v in d], [A(xf(v) + bow(u) + 0.03, u, v) for u, v in d])
        M.fan("disp", [A(xf(v) + bow(u) + 0.03, u, v) for u, v in d])
    lit = lights == "head"
    for s in (-1, 1):
        h = HEADL[s]
        M.ring_wall("black", [face(u, v) for u, v in h], [A(xf(v) + bow(u) + 0.03, u, v) for u, v in h])
        M.fan("head" if lit else "headoff", [A(xf(v) + bow(u) + 0.03, u, v) for u, v in h])
    g = lambda u, v, e=D - 0.012: A(xf(v) + bow(u) + e, u, v)
    for wy in (-1.10, -0.35):     # wipers parked across the bottom of the windscreen
        M.bar("dark", g(wy, 2.05), g(wy + 0.60, 2.09), 0.03, 0.02)
    M.bar("dark", g(0.62, 2.05), g(1.12, 2.08), 0.03, 0.02)
    # gangway door edges: thin dark seams in the red and the ivory below the black half, a dark line up the black half
    sx = lambda u, v: A(xf(v) + bow(u) - 0.004, u, v)
    # only the gangway door's inner edge shows, as a fine line down the white band and the red (photos)
    M.fan("seam", [sx(uu, vv) for uu, vv in rect(DOOR_U[0] - 0.0035, DOOR_U[0] + 0.0035, DOOR_Z0, BL_Z0)])
    # run number "301" (viewer's left) and "1000" (viewer's right) in black on the white band; u is the viewer's right, y = -u
    for txt, box in (("1000", LOGO_BOX),):
        for t in text_tris(txt, box):
            M.tri("black", *[A(xf(v) + bow(u) - 0.004, -u, v) for u, v in t])
    # oval express / tail lamps: set in, one lens each (the tail lamp sits inside the express lamp)
    for s in (-1, 1):
        lp = LAMP[s]
        M.ring_wall("black", [face(u, v) for u, v in lp], [A(xf(v) + bow(u) + 0.035, u, v) for u, v in lp])
        M.fan("headoff" if lit else "tail", [A(xf(v) + bow(u) + 0.035, u, v) for u, v in lp])
    # silver skirt round a dark coupler pocket, the coupler and its lower cover
    # the skirt follows the cab: its front bows back towards the edges like the face, and its outer edges round off
    # into the sides the same way as the cab corners (photos of 024, 301, 501 and 801)
    SX, SB, SR = 0.37, 0.95, 0.10     # front at the middle, back edge, how far the rounded corner reaches out
    sf = lambda u, v: A(SX + bow(u), u, v)
    SK = [(-1.08, 0.20), (1.08, 0.20), (1.20, 0.90), (0.64, 0.90), (0.64, 0.29), (-0.64, 0.29), (-0.64, 0.90), (-1.20, 0.90)]   # sides narrow downwards
    u_out = lambda v: 1.08 + (v - 0.20) / 0.70 * 0.12
    SKd = []
    for (ua, va), (ub, vb) in zip(SK, SK[1:] + SK[:1]):
        n = max(1, int(np.ceil(np.hypot(ub - ua, vb - va) / 0.12)))
        fs = {k / n for k in range(n)}
        if abs(ub - ua) > 1e-9:
            for c in (np.arange(25) - 12.5) * 0.12:
                f_ = (c - ua) / (ub - ua)
                if 1e-6 < f_ < 1 - 1e-6: fs.add(f_)
        SKd += [(ua + (ub - ua) * f_, va + (vb - va) * f_) for f_ in sorted(fs)]
    curved_holes(M, "skirt", SKd, [], sf)
    def skirt_ring(t):
        sa, ca = np.sin(t * np.pi / 2), 1 - np.cos(t * np.pi / 2)
        out = []
        for u, v in SKd:
            xe = SX + bow(u)
            if abs(abs(u) - u_out(v)) < 1e-6:     # outer edge: round off into the side
                k = dbow(u)
                out.append(A(xe + k * SR * sa + (SB - xe - k * SR) * ca, u + np.sign(u) * SR * sa, v))
            else:                    # coupler pocket, top and bottom edges: straight back
                out.append(A(xe + (SB - xe) * t, u, v))
        return out
    SRINGS = [skirt_ring(t) for t in CORNER_T]
    for Ra, Rb in zip(SRINGS, SRINGS[1:]):
        M.ring_wall("skirt", Ra, Rb)
    M.box("black", 0.80, 0.86, -0.64, 0.64, 0.29, 0.90)
    M.box("dark", 0.06, 0.82, -0.12, 0.12, 0.70, 0.84, faces="top")
    M.box("equip2", -0.05, 0.08, -0.22, 0.22, 0.62, 0.92)
    M.box("skirt", 0.36, 0.48, -0.30, 0.30, 0.34, 0.52)
    for sg in (-1, 1): M.box("dark", 0.10, 0.80, sg * 0.30, sg * 0.40, 0.55, 0.62)   # air hoses

def cab_interior(M, XP=1.62):
    M.quad("floor", A(0.56, -1.30, FLOOR), A(XP, -1.30, FLOOR), A(XP, 1.30, FLOOR), A(0.56, 1.30, FLOOR))
    for (y0, z0), (y1, z1) in zip(K.CEIL_LOOP, K.CEIL_LOOP[1:]):
        M.quad("ceiling", A(0.78, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(0.78, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", K.XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    # driver's desk across the driver's side only; the gangway side is left clear behind its door
    M.extrude_xz("desk", [(0.52, FLOOR), (1.00, FLOOR), (1.00, 1.92), (0.80, 2.04), (0.52, 1.99)], -1.08, 0.40)
    M.box("dark", 1.05, 1.38, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.34, 1.42, -0.85, -0.45, 1.62, 2.35)

# ---------- running gear and roof ----------
BOGIES = (3.00, 15.00)     # bogie centres 12.0 m apart, wheelbase 2.1 m (side drawing)

def bogie(M, bc, motored):
    """Blocky bogie on 1,435 mm gauge: side frames, bolster, four round wheels, axle boxes."""
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.30, 0.66), (bc - 0.60, 0.66), (bc - 0.42, 0.52), (bc + 0.42, 0.52), (bc + 0.60, 0.66),
                               (bc + 1.30, 0.66), (bc + 1.30, 0.84), (bc - 1.30, 0.84)], s * 0.92, s * 1.06)
        for wx in (bc - 1.05, bc + 1.05):
            # wheels 1,360 mm back to back, 125 mm wide: treads run on 1,435 mm gauge
            ang = np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16
            rim = lambda r, y: [A(wx + r * np.cos(t), y, 0.43 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(0.43, s * 0.68), rim(0.43, s * 0.805))
            M.fan("wheel", rim(0.43, s * 0.805))
            M.fan("wheel", rim(0.46, s * 0.68))
            M.box("dark", wx - 0.16, wx + 0.16, s * 0.88, s * 1.12, 0.33, 0.55)
        M.box("rubber", bc - 0.24, bc + 0.24, s * 0.72, s * 1.20, 0.84, 1.04, faces="top")
    M.box("bogie", bc - 0.28, bc + 0.28, -0.92, 0.92, 0.56, 0.74)
    for wx in (bc - 1.05, bc + 1.05):
        M.prism("wheel", "y", wx, 0.43, 0.08, -0.92, 0.92, n=6, caps=False)
    if motored:
        for side in (-1, 1): M.box("dark", bc + side * 0.42, bc + side * 0.88, -0.45, 0.45, 0.32, 0.62)

def under(M, ctype, x0):
    """Underfloor equipment as plain boxes and tanks, laid out after the side drawing."""
    M.box("black", x0, END1 - 0.15, -1.18, 1.18, 0.86, 0.90, faces="all")
    def eq(a, b, z0, m="equip", yw=1.14): M.box(m, a, b, -yw, yw, z0, 0.86)
    def tank(a, b, zc=0.66, r=0.15):
        for s in (-1, 1): M.prism("equip2", "x", s * 0.76, zc, r, a, b, n=6, rot=np.pi / 6)
    if ctype == "Mc":      # Muc / Msc: traction inverter and its gear
        eq(4.6, 5.5, 0.48, "equip2"); eq(5.8, 8.6, 0.40); eq(8.9, 10.2, 0.50, "equip2"); eq(10.5, 12.4, 0.44); tank(12.6, 13.6)
    elif ctype == "T":     # Tu / Ts: auxiliary power supply, compressor, batteries
        eq(4.8, 6.2, 0.50, "equip2"); eq(6.5, 9.4, 0.44); tank(9.7, 10.8); eq(11.1, 13.2, 0.52, "equip2")
    else:                  # M1 / M2
        eq(4.7, 6.1, 0.50, "equip2"); eq(6.4, 9.3, 0.40); eq(9.6, 11.2, 0.48, "equip2"); eq(11.5, 13.4, 0.44)
    for bc in BOGIES: bogie(M, bc, ctype != "T")

def panto(M, px, knee, raised=True):
    """Single arm pantograph built from bars; knee = +1 or -1, the way the knee points along the car."""
    zb = -0.05    # the kit's pantograph sits on a 3.655 m roof; this roof is 3.60 m
    for dx in (-0.72, 0.72):
        for s in (-1, 1):
            M.box("insul", px + dx - 0.07, px + dx + 0.07, s * 0.56 - 0.07, s * 0.56 + 0.07, 3.62 + zb, 3.82 + zb, faces="top")
    for s in (-1, 1): M.box("panto", px - 0.82, px + 0.82, s * 0.50, s * 0.62, 3.82 + zb, 3.88 + zb)
    for dx in (-0.72, 0.72): M.box("panto", px + dx - 0.05, px + dx + 0.05, -0.62, 0.62, 3.82 + zb, 3.88 + zb)
    kp = (px + knee * 0.95, 0.0, 4.36 + zb); head = (px - knee * 0.05, 0.0, 4.96 + zb)
    M.bar("panto", (px - knee * 0.55, 0.0, 3.94 + zb), kp, 0.06, 0.36)
    M.bar("panto", kp, head, 0.05, 0.05)
    M.box("dark", head[0] - 0.18, head[0] + 0.18, -0.70, 0.70, 4.95 + zb, 5.00 + zb)

def vent(M, a, b):
    M.box("roof", a, b, -0.36, 0.36, 3.55, 3.74, faces="top")
    M.box("grille", a + 0.06, b - 0.06, -0.30, 0.30, 3.74, 3.745, faces="top")

def antenna_frame(M, a, b, cells=1):
    """Rectangular train radio antenna frame on the cab roof (side drawing)."""
    zt = 3.90
    for x in np.linspace(a, b, cells + 1):
        M.bar("dark", (x, 0.0, 3.57), (x, 0.0, zt), 0.04, 0.04)
    M.bar("dark", (a - 0.02, 0.0, zt), (b + 0.02, 0.0, zt), 0.04, 0.04)
    M.box("dark", a, b, -0.12, 0.12, 3.56, 3.62, faces="top")

def gear(M, pantos, cab):
    roof_gear(M, False, ac=(7.95, 11.45), vents=(), z=3.52)
    if cab:
        vent(M, 4.67, 5.24)
        antenna_frame(M, 1.83, 3.27, cells=3)
        antenna_frame(M, 5.48, 6.09, cells=1)
    else:
        vent(M, 4.85, 5.40); vent(M, 12.57, 13.14)
    # pantographs: two at the car ends, or one at the Shinagawa end (car rear, x high); a box beside each
    for px, knee, (a, b) in ((2.80, -1, (0.88, 1.50)), (15.20, 1, (16.50, 17.12)))[2 - pantos:] if pantos else ():
        panto(M, px, knee)
        M.box("roof", a, b, -0.22, 0.22, 3.56, 3.70, faces="top")

# ---------- whole car ----------
DOORS = [3.595, 9.000, 14.405]
MID_WINS = {(END0, 2.895): [(0.605, 2.060, None)], (4.295, 8.295): [(5.135, 7.460, 0.5)],
            (9.705, 13.705): [(10.540, 12.865, 0.5)], (15.105, END1): [(15.940, 17.395, None)]}
CREW = 1.29
CAB_WINS = {(4.295, 8.295): [(5.135, 7.460, 0.5)],
            (9.705, 13.705): [(10.540, 12.865, 0.5)], (15.105, END1): [(15.940, 17.395, None)]}

def build_car(kind, ctype, pantos=0, lights="head"):
    M = Mesh(); cab = kind == "cab"
    wins = CAB_WINS if cab else MID_WINS
    x_start = XN if cab else END0
    for s in (-1, 1):
        if cab:
            kq_panel(M, s, XN, CREW - 0.31, [], bare_from=99)
            door(M, s, CREW, half=0.26, jamb=0.05, single=True, opens=False, leaf_win=(1.89, 2.69), z1=2.85,
                 wins=[(CREW - 0.18, CREW + 0.18)])                                  # crew door, stays shut
            M.box("dark", CREW - 0.26, CREW + 0.26, s * 1.22, s * 1.38, 0.95, 0.99)  # cab door step
            cab_panel(M, s, CREW + 0.31, DOORS[0] - 0.70)
        for d in DOORS: kq_door(M, s, d)
        for (a, b), w in sorted(wins.items()):
            kq_panel(M, s, a, b, w)
        side_display(M, s)
    roof_strip(M, x_start, END1, side_mat="kqred", prof=PROF)
    M.quad("dark", A(x_start, -1.36, 1.05), A(END1, -1.36, 1.05), A(END1, 1.36, 1.05), A(x_start, 1.36, 1.05))
    sill(M, x_start, END1)
    end_wall(M, END1, 1, prof=PROF)
    if not cab: end_wall(M, END0, -1, prof=PROF)
    xi0 = 1.64 if cab else END0 + 0.02
    shell_interior(M, xi0, END1 - 0.02, DOORS, gang0=not cab)
    winlist = [(w[0], w[1]) + WIN for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, xi0, END1 - 0.02, DOORS, winlist, door_top=DOOR_TOP)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, xi0) + 0.10, b - 0.10
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in DOORS): screen(M, s, xe, sg)
    if cab:
        build_cab(M, lights); cab_interior(M)
    under(M, ctype, XN + 0.05 if cab else END0 + 0.15)
    gear(M, pantos, cab)
    return M

CARS = {   # type: (kind, ctype, pantographs, lights)
    "deha_m2uc": ("cab", "Mc", 0, "head"),
    "deha_m1u": ("mid", "M", 2, None),
    "saha_tu": ("mid", "T", 0, None),
    "deha_m1u2": ("mid", "M", 1, None),
    "deha_m2s": ("mid", "M", 0, None),
    "saha_ts": ("mid", "T", 0, None),
    "deha_m1s": ("mid", "M", 2, None),
    "deha_m2sc": ("cab", "Mc", 0, "tail"),
}
# car 1 (M2uc, Uraga end) to car 8 (M2sc, Shinagawa end), stainless 8-car formation; car 8 is turned round
FORMATION = ["deha_m2uc", "deha_m1u", "saha_tu", "deha_m1u2", "deha_m2s", "saha_ts", "deha_m1s", "deha_m2sc"]

if __name__ == "__main__":
    OUT = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    man = []
    for i, t in enumerate(FORMATION, 1):
        kind, ctype, pantos, lights = CARS[t]
        fn = f"car{i:02d}_{t}"
        print(fn, write_glb(build_car(kind, ctype, pantos, lights or "head"), f"{OUT}/{fn}.glb", fn), "tris")
        man.append(dict(file=fn, flip=(i == len(FORMATION)), gap=0.0, length=K.CARLEN))
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
