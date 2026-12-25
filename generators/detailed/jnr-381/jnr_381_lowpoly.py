"""Low poly JNR 381 series tilting express EMU in JNR express colours: 6-car Yakumo set and a spare KuHa 381-0 with a gangway door.
usage: python jnr_381_lowpoly.py OUT_DIR    writes the cars and formation.json; jnr_381_textures.py then draws the pictures.

Figures: car 21,300 mm over couplers, body 20,800 mm, width 2,900 mm, body roof 3,385 mm, cab roof 3,880 mm, wheelbase 2,300 mm, wheels 860 mm,
one 700 mm sliding door per side, air conditioning under the floor. Doors, windows, displays and the section of the side were measured on photos of
KuMoHa 381-507, MoHa 380-66, MoHa 381-71 and SaHa 381-231; the cab surface is in jnr_381_nose.py.
Units are metres, built Z-up. Cab cars: foremost point of the face at x = 0, body to x = 20.80. Intermediate cars: x = 0 to 21.30 coupler to
coupler, body 0.25 to 21.05, with the door near the low end."""
import sys, json, os
import numpy as np
import shapely
from shapely.geometry import Polygon, box as sbox
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lowpoly_kit as K
from lowpoly_kit import MAT, Mesh, A, rrect, write_glb
import jnr_381_nose as S
MAT.update({
    "cream": dict(c=(236, 212, 172), metal=0.0, rough=0.42), "red": dict(c=(166, 30, 40), metal=0.0, rough=0.42),
    "roof": dict(c=(126, 129, 133), metal=0.15, rough=0.75), "cabroof": dict(c=(98, 100, 104), metal=0.15, rough=0.6), "steel": dict(c=(196, 199, 203), metal=0.45, rough=0.35),
    "skirt": dict(c=(150, 155, 163), metal=0.1, rough=0.55), "skirtd": dict(c=(44, 45, 48), metal=0.1, rough=0.7), "chrome": dict(c=(214, 217, 220), metal=0.5, rough=0.25), "chrome2": dict(c=(196, 166, 84), metal=0.45, rough=0.3),
    "cabgl": dict(c=(40, 70, 86), metal=0.3, rough=0.05, alpha=0.55), "glass": dict(c=(52, 72, 80), metal=0.2, rough=0.05, alpha=0.40), "headoff": dict(c=(214, 218, 222), metal=0.4, rough=0.15),
    "display_front_destination": dict(c=(18, 19, 22), metal=0.1, rough=0.25), "display_side_destination": dict(c=(18, 19, 22), metal=0.1, rough=0.25), "hboard": dict(c=(226, 226, 222), metal=0.1, rough=0.4),
    "coupler": dict(c=(118, 126, 138), metal=0.4, rough=0.45), "seat": dict(c=(150, 58, 52), metal=0.0, rough=0.85), "seatbase": dict(c=(120, 116, 110), metal=0.3, rough=0.5),
    "lining": dict(c=(232, 226, 212), metal=0.0, rough=0.65), "ceiling": dict(c=(244, 242, 236), metal=0.0, rough=0.7), "floor": dict(c=(120, 104, 92), metal=0.0, rough=0.85), "bellows": dict(c=(46, 47, 50), metal=0.0, rough=0.9)})
N, NS = S.Nose(), S
ZB, SH, FLOOR, LIN = S.ZB, S.SH, 1.10, 1.36
SKIRT = (ZB, .955); BAND = (1.75, 2.54); WZ = (1.83, 2.46); WR = .11; DZ = (1.00, 2.86); DI = .05; GUT = S.GUT
# ---------------- body section: the last section of the nose, then the flat roof
UP = [tuple(p[1:]) for p in N.G[-1]] + [(1.20, 3.232), (1.02, 3.287), (.78, 3.33), (.50, 3.362), (.25, 3.379), (0., 3.385)]
_z, _y = np.array([p[1] for p in UP]), np.array([p[0] for p in UP])
def width(z): return float(np.interp(z, _z, _y))
def ztop(y): return float(np.interp(-abs(y), -_y[np.argmax(_y == 1.45) + 2:], _z[np.argmax(_y == 1.45) + 2:]))
def rows(z0, z1, extra=()):
    q = sorted({round(z, 4) for z in (*_z, *extra) if z0 + .004 < z < z1 - .004}); return [z0, *q, z1]
PAINT = (SKIRT[1], *BAND)
def mat_at(z): return "red" if z < SKIRT[1] or BAND[0] < z < BAND[1] else "cream"
def face4(M, m, s, xa, xb, za, zb, off=0.):
    a, b, c, d = (A(x, s * (width(z) + off), z) for x, z in ((xa, za), (xb, za), (xb, zb), (xa, zb))); M.quad(m, *((a, b, c, d) if s < 0 else (a, d, c, b)))
CELL = .225                # each window is cut out of its own piece of the red band, this much wider on either side
def pieces(xa, xb, wins):
    """A stretch of side wall in pieces: (from, to, window or None)"""
    P = []; x = xa; W = sorted((w for w in wins if xa < w[0] < xb), key=lambda w: w[0])
    for w, nx in zip(W, W[1:] + [None]):
        a, b = max(x, w[0] - CELL), min(xb, w[1] + CELL, (w[1] + nx[0]) / 2 if nx and nx[0] - w[1] < 2 * CELL else 99)
        if a - x > .03: P.append((x, a, None)); x = a
        P.append((x, b, w)); x = b
    if xb - x > 1e-6: P.append((x, xb, None))
    return P
def wall(M, s, xa, xb, wins=()):
    """Side wall from the foot to the shoulder; the red band is cut round the windows"""
    for xa, xb, w in pieces(xa, xb, wins):
        for a, b in zip(r := rows(ZB, SH, PAINT), r[1:]):
            if not (w and a >= BAND[0] - 1e-6 and b <= BAND[1] + 1e-6): face4(M, mat_at((a + b) / 2), s, xa, xb, a, b)
        if w is None: continue
        h = rrect(w[0], w[1], *(w[2] if len(w) > 2 else WZ), WR, seg=3); y = width(2.1); M.holes("red", [(xa, BAND[0]), (xb, BAND[0]), (xb, BAND[1]), (xa, BAND[1])], [h], lambda u, v: A(u, s * y, v))
        M.ring_wall("lining", [A(u, s * y, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (y - .02), v) for u, v in h])
def door(M, s, x0, x1, win, opens=True, slide=1):
    """Recessed single leaf sliding door that follows the curve of the side; opens False: crew door"""
    R = rows(*DZ, PAINT); top = rows(DZ[1], SH)
    for a, b in zip(r := rows(ZB, DZ[0], PAINT), r[1:]): face4(M, mat_at((a + b) / 2), s, x0, x1, a, b)
    for a, b in zip(top, top[1:]): face4(M, "cream", s, x0, x1, a, b)
    with (K.leaf(M, s, x0, x1, slide, group=("door", s, round((x0 + x1) / 2, 3)), y=1.45 - DI) if opens else K._nullpart()):
        h = rrect(*win, .10, seg=3); z0, z1 = BAND[0], DZ[1]; y = width(2.1) - DI
        for a, b in zip(R, R[1:]):
            if b <= z0 + 1e-6: face4(M, mat_at((a + b) / 2), s, x0, x1, a, b, -DI)
        hole = Polygon(h); yy = lambda v: width(v) - DI
        for za, zb in zip(q := rows(z0, z1, (win[3], *BAND)), q[1:]):                           # the leaf round its window, row by row
            for g in shapely.get_parts(sbox(x0, za, x1, zb).difference(hole)):
                for t in shapely.constrained_delaunay_triangles(g).geoms:
                    c = list(t.exterior.coords)[:3]; c = c if t.exterior.is_ccw == (s < 0) else c[::-1]; M.tri(mat_at((za + zb) / 2), *(A(u, s * yy(v), v) for u, v in c))
        M.fan("glass", [A(u, s * (yy(v) - .012), v) for u, v in h]); M.ring_wall("rubber", [A(u, s * yy(v), v) for u, v in h], [A(u, s * (yy(v) - .03), v) for u, v in h])
    for xe in (x0, x1):
        for a, b in zip(R, R[1:]): M.quad("reveal", A(xe, s * width(a), a), A(xe, s * width(b), b), A(xe, s * (width(b) - DI - .02), b), A(xe, s * (width(a) - DI - .02), a))
    for z in DZ: M.quad("reveal", A(x0, s * width(z), z), A(x1, s * width(z), z), A(x1, s * (width(z) - DI - .02), z), A(x0, s * (width(z) - DI - .02), z))
    y = width(.965); M.box("steel", x0 - (.03 if opens else -.06), x1 + (.03 if opens else -.06), s * (y - .02), s * (y + .035), .958, .995)          # step plate at the foot
MAT["reveal"] = dict(c=(222, 200, 162), metal=0.0, rough=0.5)
def gutter(M, x0, x1):
    """Red gutter along the top of the side: a slim raised strip"""
    ya, yb = width(GUT[0]), width(GUT[1])
    for s in (-1, 1):
        P = [(ya, GUT[0]), (ya + .014, GUT[0] + .004), (yb + .016, GUT[1] - .004), (yb, GUT[1])]
        for (y0, z0), (y1, z1) in zip(P, P[1:]): q = [A(x0, s * y0, z0), A(x1, s * y0, z0), A(x1, s * y1, z1), A(x0, s * y1, z1)]; M.quad("red", *(q if s < 0 else q[::-1]))
        for x in (x0, x1): M.fan("red", [A(x, s * y, z) for y, z in P])
def roof(M, x0, x1, xs=None):
    P = [p for p in UP if p[1] >= SH - 1e-6]
    for s in (-1, 1):
        for (ya, za), (yb, zb) in zip(P, P[1:]):
            if abs(za - GUT[0]) < 1e-3: continue                    # the gutter sits here
            xa = xs if xs and zb < S.GE[2] + 1e-6 else x0; q = [A(xa, s * ya, za), A(x1, s * ya, za), A(x1, s * yb, zb), A(xa, s * yb, zb)]; M.quad("cream" if zb <= GUT[0] + .001 else "roof", *(q if s < 0 else q[::-1]))
def floorpan(M, x0, x1): M.quad("black", A(x0, -1.16, ZB + .03), A(x1, -1.16, ZB + .03), A(x1, 1.16, ZB + .03), A(x0, 1.16, ZB + .03))
OUT = [(-y, z) for y, z in UP] + [(y, z) for y, z in UP[-2::-1]]
GW = .40
def end_wall(M, xe, sg):
    """Car end: closed wall with a glazed gangway door, rounded bellows and a grab rail on either side"""
    gw = rrect(-GW, GW, FLOOR, 2.95, .06); M.holes("cream", OUT, [gw], lambda u, v: A(xe, u, v)); xd = xe - sg * .06; gl = rrect(-.22, .22, 2.0, 2.75, .07)
    M.holes("lining", gw, [gl], lambda u, v: A(xd, u, v)); M.fan("glass", [A(xd, u, v) for u, v in gl]); M.ring_wall("lining", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])
    r = lambda d: rrect(-.52 - d, .52 + d, 1.02 - d, 3.02 + d, .10 + d, seg=3); P, q = r(0), r(.07)
    for a, b, o in ((0, .05, 1), (.05, .11, 0), (.11, .17, 1), (.17, .23, 0)): R = q if o else r(.045); M.ring_wall("bellows", [A(xe + sg * a, u, v) for u, v in R], [A(xe + sg * b, u, v) for u, v in R])
    for d in (.05, .11, .17): M.ring_wall("bellows", [A(xe + sg * d, u, v) for u, v in q], [A(xe + sg * d, u, v) for u, v in r(.045)])
    M.holes("bellows", r(.045), [P], lambda u, v: A(xe + sg * .23, u, v)); M.ring_wall("bellows", [A(xe + sg * .23, u, v) for u, v in P], [A(xe, u, v) for u, v in P])
    for s in (-1, 1): M.box("cream", *sorted((xe, xe + sg * .035)), s * 1.16, s * 1.19, 1.35, 2.35)
# ---------------- interior
CEIL = [(1.24, FLOOR), (LIN, 1.40), (LIN, 3.02), (1.18, 3.14)]
RING = [(-y, z) for y, z in CEIL] + [(y, z) for y, z in CEIL[::-1]]
def room(M, x0, x1, wins=(), doors=(), ends=(0, 0), lights=True):
    """Floor, side linings, ceiling. ends: 0 closed, 1 with a gangway opening, None no wall"""
    M.quad("floor", A(x0, -1.24, FLOOR), A(x1, -1.24, FLOOR), A(x1, 1.24, FLOOR), A(x0, 1.24, FLOOR)); M.quad("ceiling", A(x0, -1.18, 3.14), A(x1, -1.18, 3.14), A(x1, 1.18, 3.14), A(x0, 1.18, 3.14))
    for s in (-1, 1):
        M.quad("ceiling", A(x0, s * LIN, 3.02), A(x1, s * LIN, 3.02), A(x1, s * 1.18, 3.14), A(x0, s * 1.18, 3.14))
        H = [rrect(w[0], w[1], *(w[2] if len(w) > 2 else WZ), WR, seg=3) for w in wins if w[0] > x0 and w[1] < x1]; D = [d for d in doors if x0 < d[0] and d[1] < x1]
        xs = [x0] + [v for d in D for v in d[:2]] + [x1]
        for a, b in zip(xs[::2], xs[1::2]):
            M.holes("lining", [(a, 1.40), (b, 1.40), (b, 3.02), (a, 3.02)], [h for h in H if a < h[0][0] < b], lambda u, v: A(u, s * LIN, v)); M.quad("lining", A(a, s * 1.24, FLOOR), A(b, s * 1.24, FLOOR), A(b, s * LIN, 1.40), A(a, s * LIN, 1.40))
        for a, b in D: M.quad("lining", A(a, s * LIN, DZ[1]), A(b, s * LIN, DZ[1]), A(b, s * LIN, 3.02), A(a, s * LIN, 3.02)); M.quad("floor", A(a, s * 1.24, FLOOR), A(b, s * 1.24, FLOOR), A(b, s * 1.255, FLOOR), A(a, s * 1.255, FLOOR))
        if lights: M.quad("lightstrip", A(x0 + .3, s * .55, 3.135), A(x1 - .3, s * .55, 3.135), A(x1 - .3, s * .80, 3.135), A(x0 + .3, s * .80, 3.135))
    for x, e in ((x0, ends[0]), (x1, ends[1])):
        if e is not None: M.holes("lining", RING, [rrect(-GW, GW, FLOOR + .002, 2.95, .02)] if e else [], lambda u, v, x=x: A(x, u, v))
def seats(M, x0, x1, pitch=.919):
    for k in range(int((x1 - x0 - .62) / pitch) + 1):
        xr = x0 + .05 + k * pitch
        for s in (-1, 1):
            ya, yb = s * (LIN - .06), s * (LIN - .98); M.box("seatbase", xr, xr + .50, s * 1.22, yb, FLOOR, FLOOR + .30, faces="top"); M.box("seat", xr, xr + .52, ya, yb, FLOOR + .30, FLOOR + .44, faces="top"); M.box("seat", xr + .46, xr + .60, ya, yb, FLOOR + .44, FLOOR + 1.15, faces="top")
# ---------------- running gear and roof parts
WB, WR0 = 1.15, .43
def bogie(M, bc, motored):
    for s in (-1, 1):
        M.extrude_xz("bogie", [(bc - 1.42, .62), (bc - .62, .62), (bc - .45, .44), (bc + .45, .44), (bc + .62, .62), (bc + 1.42, .62), (bc + 1.42, .76), (bc - 1.42, .76)], s * .92, s * 1.03)
        for wx in (bc - WB, bc + WB):
            ang = np.linspace(0, 2 * np.pi, 20, endpoint=False) + np.pi / 20; rim = lambda r, y: [A(wx + r * np.cos(t), y, WR0 + r * np.sin(t)) for t in ang]
            M.ring_wall("wheel", rim(WR0, s * .50), rim(WR0, s * .62)); M.fan("wheel", rim(WR0, s * .62)); M.fan("wheel", rim(WR0 + .03, s * .50))
            M.box("equip2", wx - .15, wx + .15, s * .90, s * 1.06, .30, .57); M.prism("bogie", "y", wx, WR0, .105, s * 1.055, s * 1.10, n=10)
            for d in (-.24, .24): M.prism("equip2", "z", wx + d, s * 1.0, .055, .50, .66, n=8)
        M.box("rubber", bc - .26, bc + .26, s * .75, s * 1.08, .74, .80, faces="top"); M.bar("equip2", (bc + .62, s * 1.07, .56), (bc - .20, s * 1.07, .52), .06, .06); M.prism("equip2", "y", bc - .28, .52, .10, s * 1.03, s * 1.09, n=10)
    M.box("bogie", bc - .28, bc + .28, -1.08, 1.08, .64, .76); M.box("bogie", bc - .25, bc + .25, -.92, .92, .50, .64)
    for wx in (bc - WB, bc + WB): M.prism("wheel", "y", wx, WR0, .08, -.92, .92, n=8, caps=False)
    if motored: [M.box("dark", bc + q * .20, bc + q * .90, -.45, .45, .30, .66) for q in (-1, 1)]
def under(M, boxes, bcs, motored):
    for a, c, zb, *g in boxes:
        M.box("equip" if (c - a) > 1.6 else "equip2", a, c, -1.10, 1.10, zb, ZB + .03)
        if g:                                                # cooling unit: framed louvres
            n = max(1, round((c - a) / 1.0)); w = (c - a) / n
            for s in (-1, 1):
                for k in range(n): M.quad("grille", *[A(x, s * 1.106, z) for x, z in ((a + k * w + .06, zb + .06), (a + (k + 1) * w - .06, zb + .06), (a + (k + 1) * w - .06, .74), (a + k * w + .06, .74))][::s])
    for bc in bcs: bogie(M, bc, motored)
def roof_box(M, a, b, w=.32, h=.10):
    z = ztop(w) - .02; t = 3.385 + h; P = [(-w, z), (-w, t - .03), (-w + .04, t), (w - .04, t), (w, t - .03), (w, z)]
    M.ring_wall("roof", [A(a, y, v) for y, v in P], [A(b, y, v) for y, v in P], closed=False); [M.fan("roof", [A(x, y, v) for y, v in P]) for x in (a, b)]
def panto(M, px):
    """Diamond pantograph (PS16) on four insulators standing on the roof"""
    zb = 3.60; i = lambda x, y: (M.prism("insul", "z", x, y, .075, ztop(y) - .02, zb - .13, n=8), M.prism("insul", "z", x, y, .055, zb - .13, zb - .08, n=8), M.prism("insul", "z", x, y, .07, zb - .08, zb, n=8))
    for dx in (-.62, .62):
        for s in (-1, 1): i(px + dx, s * .60)
    for s in (-1, 1): M.box("panto", px - .76, px + .76, s * .56, s * .64, zb, zb + .06)
    for dx in (-.62, .62): M.box("panto", px + dx - .05, px + dx + .05, -.64, .64, zb, zb + .06)
    M.box("panto", px - .30, px + .30, -.20, .20, zb + .01, zb + .12); kx, kz, hx, hz = .92, 4.24, .16, 4.86
    for s in (-1, 1):
        for g in (-1, 1): M.bar("panto", (px + g * .20, s * .50, zb + .08), (px + g * kx, s * .60, kz), .045, .045); M.bar("panto", (px + g * kx, s * .60, kz), (px + g * hx, s * .36, hz), .035, .035)
    for g in (-1, 1): M.bar("panto", (px + g * kx, -.60, kz), (px + g * kx, .60, kz), .04, .04); M.bar("panto", (px + g * .20, -.50, zb + .08), (px + g * .20, .50, zb + .08), .06, .06); M.bar("panto", (px + g * kx, g * .60, kz), (px + g * hx, -g * .36, hz), .025, .025)
    M.box("dark", px - hx - .05, px + hx + .05, -.55, .55, hz, hz + .05)
    for s in (-1, 1): M.bar("dark", (px, s * .55, hz + .025), (px, s * .84, hz - .12), .05, .04)
def pipe(M, L, r=.022):
    for a, b in zip(L, L[1:]): M.bar("panto", a, b, 2 * r, 2 * r)
# ---------------- cab
LINES = (1.845, 1.645, 1.445); LW = .026; PANEL = (1.266, 2.018); X_JOIN = 2.25
st = lambda z: 1.36 + (z - PANEL[0]) * .43 / .752            # slanted rear end of the red front panel
bd = lambda z: 1.735 + (z - BAND[0]) * .39 / .79             # slanted front end of the window band
def soft(P, r): return P.buffer(-r, join_style=2).buffer(r, quad_segs=3)
def disc(y, z, r, n=20): return S.face([(y + r * np.cos(a), z + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)], 1)
def ring(y, z, r0, r1): return disc(y, z, r1).difference(disc(y, z, r0))
def _shapes():
    tj = float(S.t_x(X_JOIN)); tp = float(S.t_y(.825, 1.64)); zz = np.linspace(*PANEL, 7)
    panel = soft(Polygon([(tp, PANEL[0]), (tp, PANEL[1])] + [(float(S.t_x(st(z))), z) for z in zz[::-1]]), .045)
    lines = [Polygon([(float(S.t_y(1.17, z)), z - LW / 2), (float(S.t_y(1.17, z)), z + LW / 2), (float(S.t_x(st(z + LW / 2))) + .01, z + LW / 2), (float(S.t_x(st(z - LW / 2))) + .01, z - LW / 2)]) for z in LINES]
    band = soft(Polygon([(float(S.t_x(bd(z))), z) for z in np.linspace(*BAND, 7)] + [(tj + .3, BAND[1]), (tj + .3, BAND[0])]), .05).intersection(sbox(0, BAND[0], tj, BAND[1]))
    foot = soft(Polygon([(float(S.t_x(.345)), ZB - .2), (float(S.t_x(.345)), SKIRT[1]), (tj + .3, SKIRT[1]), (tj + .3, ZB - .2)]), .04).intersection(sbox(0, ZB, tj, SKIRT[1]))
    return dict(panel=panel, lines=lines, band=band, foot=foot, area=sbox(0, ZB, tj, SH).union(sbox(0, SH, S.TE, S.VF)))
Q = _shapes(); GQ = sbox(float(S.t_x(1.90)), S.GV[0], S.TE, S.GV[1])
def face_rect(y0, y1, z0, z1, r, seg=3): return S.face(rrect(y0, y1, z0, z1, r, seg=seg)).intersection(sbox(0, 0, 9, 9))
def sym(y1, z0, z1, r):                                          # half of a shape that sits across the middle line
    P = [(max(y, 0), z) for y, z in rrect(-y1, y1, z0, z1, r, seg=3)]; return S.face(P)
def greenhouse(M, tail):
    """Windscreen of two flat panes that meet in a point, three windows each side, the cab roof with its rounded front and the ribbed fairing behind"""
    G0, GC, T0, TC = (np.array(p, float) for p in (S.G0, S.GC, (.602, 0, 3.742), (1.322, .985, 3.690)))
    XB, XT = S.XE, 2.90; B0, B1 = np.array((XB, S.GE[1], S.GE[2])), np.array((XT, 1.0, 3.695)); on = [t for t in N.ts if t <= S.TC + 1e-6]; so = [t for t in N.ts if t >= S.TC - 1e-6]
    for s in (-1, 1):
        # ---- front pane
        L = np.linalg.norm((GC - G0)); f = lambda u, v, o=0.: (lambda a, b: A(*(a + (b - a) * v + np.array((o * .76, -s * 0, -o * .1)))))(G0 + (GC - G0) * u, T0 + (TC - T0) * u) * np.array((1, s, 1))
        g = lambda P, r=.02: [(min(max(u, 0), 1), v) for u, v in P]
        pane = [(.030, .075), (.945, .075), (.925, .93), (.032, .93)]; us = [t / S.TC for t in on]; tris = lambda m, q, o=0., inner=False: _tri(M, m, q, lambda u, v: f(u, v, o), s, inner)
        fr = sbox(0, 0, 1, 1).difference(Polygon(pane)); tris("steel", fr.difference(sbox(0, .95, 1, 1)).segmentize(.08)); tris("cream", sbox(0, .95, 1, 1).segmentize(.08)); tris("cabgl", Polygon(pane), .012)
        M.ring_wall("rubber", [f(*p) for p in pane], [f(*p, .014) for p in pane])
        # ---- side: frames and three windows, cream pillar behind them, grey rear part
        h = lambda x, v, o=0.: _side(x, v, s, o, GC, B0, TC, B1); z = lambda x0, v0, x1, v1: 0
        x_ = lambda x, v: x                                                    # (x, share of the height)
        front = lambda v: float(GC[0] + (TC[0] - GC[0]) * v); rear = lambda v: float(XB + (XT - XB) * v)
        W3 = [[(1.262, .075), (1.520, .075), (1.655, .90), (1.385, .90)], [(1.590, .075), (1.930, .075), (2.065, .90), (1.725, .90)], [(2.030, .075), (2.400, .075), (2.535, .90), (2.160, .90)]]
        out = Polygon([(front(0), 0), (rear(0), 0), (rear(1), 1), (front(1), 1)]); steel = Polygon([(front(0) - 1, 0), (2.455, 0), (2.60, .96), (front(1) - 1, .96)]); pil = Polygon([(2.455, 0), (rear(0) - .02, 0), (rear(.72) - .02, .72), (rear(.88) - .06, .88), (rear(.97) - .15, .97), (2.60, .97)]); drip = Polygon([(front(1) - 1, .95), (2.72, .95), (2.72, 1), (front(1) - 1, 1)])
        gl = shapely.unary_union([Polygon(w) for w in W3]); left = out.difference(gl)
        for m, q in (("steel", steel.difference(drip).difference(pil)), ("cream", pil.union(drip))): _tri(M, m, left.intersection(q).segmentize(.35), h, s); left = left.difference(q)
        _tri(M, "cabroof", left, h, s)
        for w in W3: _tri(M, "cabgl", Polygon(w), lambda u, v: h(u, v, .012), s); M.ring_wall("rubber", [h(*p) for p in w], [h(*p, .014) for p in w])
        # ---- roof cap: springs from just outside the drip line, rounds over to the middle
        E = [T0 + (TC - T0) * u for u in np.linspace(0, 1, 7)] + [TC + (B1 - TC) * u for u in (.12, .3, .55, .8, 1)]; hs = np.array([0, .035, .10, .20, .34, .52, .74, 1.0])
        out_ = lambda k: np.array((-.030, 0 if k == 0 else .012, 0)) if k < 6 else np.array((-.018 if k == 6 else 0, .024, 0)); R = []
        for k, e in enumerate(E):
            xr = max(1.16, e[0]) if k > 5 else 1.16 - .10 * (1 - k / 6) + .10; p0 = e + out_(k); top = np.array((max(1.10 + .25 * (e[0] - .602), e[0]) if k > 6 else 1.10 + .25 * (e[0] - .602), 0, 3.880)); R.append([p0 + (0, 0, -.012)] + [p0 + (top - p0) * np.array((q, q, 0)) + np.array((0, 0, (3.880 - p0[2]) * (1 - (1 - q) ** 1.6) ** .625)) for q in hs])
        for a, b in zip(R, R[1:]):
            for i in range(len(a) - 1): q = [A(x, s * y, w) for x, y, w in (a[i], b[i], b[i + 1], a[i + 1])]; M.quad("cabroof", *(q if s < 0 else q[::-1]))
            M.quad("cabroof", *[A(x, s * y, w) for x, y, w in (a[0], b[0], b[0] + (.05, -.05, .012), a[0] + (.05, -.05 if a[0][1] > .06 else 0, .012))])       # underside of the lip
        rb = R[-1]
        # ---- slanted rear wall down to the body roof
        xw = lambda q: XT + (XB - XT) * np.clip((B1[2] - q) / (B1[2] - B0[2]), 0, 1); body = [(y, w) for y, w in UP if y <= S.GE[1] + 1e-6]; P = [(p[1], p[2]) for p in rb[1:]]; ring_ = [(B0[1], B0[2])] + [(y, w - .004) for y, w in body[1:]] + P[::-1] + [(rb[0][1], rb[0][2]), (B1[1], B1[2])]
        M.holes("cabroof", ring_, [], lambda y, w: A(xw(w), s * y, w))
    # ---- fairing behind the cab, with ribs on its sides
    sec = [(2.93, 3.725, .94), (3.25, 3.665, .94), (3.60, 3.575, .92), (3.90, 3.48, .90), (4.03, 3.42, .89), (4.10, 3.35, .88)]
    for s in (-1, 1):
        R = [[(x, s * w, ztop(w) - .02), (x, s * w, max(z - .07, ztop(w) - .01)), (x, s * (w - .02), max(z - .03, ztop(w - .02) - .005)), (x, s * (w - .07), max(z, ztop(w - .07) - .004)), (x, s * .45, z + .025), (x, 0, z + .03)] for x, z, w in sec]
        for a, b in zip(R, R[1:]):
            for i in range(5): q = [A(*a[i]), A(*b[i]), A(*b[i + 1]), A(*a[i + 1])]; M.quad("roof", *(q if s < 0 else q[::-1]))
        M.fan("roof", [A(*p) for p in R[-1]])
        for k in range(5): z = 3.365 + .038 * k; M.box("dark", 3.14 + .02 * (4 - k), 3.46 - .03 * k, s * .925, s * .945, z, z + .020)
    M.prism("cabroof", "z", 2.62, 0.0, .06, 3.87, 3.945, n=8); M.box("cabroof", 2.45, 2.78, -.05, .05, 3.86, 3.895, faces="top")
    M.prism("dark", "z", 1.62, .42, .055, 3.84, 3.93, n=8); M.box("dark", 1.55, 1.72, .22, .32, 3.85, 3.93, faces="top")
    for s in (-1, 1):                                                          # wipers, two per pane
        for u0, u1 in ((.16, .40), (.52, .76)):
            p = lambda u, v, o: np.array(f_front(u, v, s)) + np.array((-o, 0, o * .4)); a, m, b = p(u1, .03, .025), p(u1 - .05, .13, .03), p(u0, .15, .03); M.bar("dark", a, m, .022, .016); M.bar("dark", m, b, .020, .014)
def f_front(u, v, s):
    G0, GC, T0, TC = (np.array(p, float) for p in (S.G0, S.GC, (.602, 0, 3.742), (1.322, .985, 3.690))); a = G0 + (GC - G0) * u; b = T0 + (TC - T0) * u; return (a + (b - a) * v) * np.array((1, s, 1))
def _side(x, v, s, o, GC, B0, TC, B1):
    ua = (x - (GC[0] + (TC[0] - GC[0]) * v)) / ((B0[0] + (B1[0] - B0[0]) * v) - (GC[0] + (TC[0] - GC[0]) * v)); a = GC + (B0 - GC) * ua; b = TC + (B1 - TC) * ua; p = a + (b - a) * v; return A(p[0], s * (p[1] - o), p[2] - o * .5)
def _tri(M, m, poly, f, s, inner=False):
    for g in shapely.get_parts(poly):
        if g.geom_type != "Polygon" or g.area < 1e-7: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms: c = list(t.exterior.coords)[:3]; c = c if t.exterior.is_ccw == (s < 0) else c[::-1]; M.tri(m, *(f(*p) for p in c))
def build_front(M, lights, gangway, old=False):
    P = Q; a, b = (.50, .985) if gangway else (.41, 1.065)
    for s in (-1, 1):
        notch = S.face([(0, .5), (a, .5), (a, b - .05), (a - .05, b), (0, b)]).intersection(sbox(-1, ZB, 9, 9))
        L = [("cream", sbox(0, 0, 9, 9)), ("red", P["panel"]), *[("cream", q) for q in P["lines"]], ("red", P["band"]), ("red", P["foot"]), (None, notch), (None, GQ)]
        if gangway: door_ = sym(.545, .985, 2.905, .10); L += [(None, door_.difference(notch))]
        for y, z, r in ((1.0, 1.839, .118), (1.0, 1.438, .088), (1.0, 2.222, .118)): L.append((None, disc(y, z, r)))
        N.paint(M, L, s, P["area"]); k = lambda m, q, o, b=0., w=None: N.raised(M, m, q, s, o, b, w)
        if not gangway:                                                        # the notch for the coupler: returns and its dark inside
            N.edge(M, "cream", notch, s, 0, -.05, True)
        if gangway:                                                            # gangway door set back in its frame
            N.lay(M, "cream", door_.difference(notch), s, -.05); N.edge(M, "reveal", door_, s, 0, -.05); k("cream", door_.buffer(.03, quad_segs=3).intersection(sbox(0, .99, 9, 9)).difference(door_), .012)
        # lamps: steel ring, dark well, glass; the upper pair are covered in body colour
        for y, z, r, m in ((1.0, 1.839, .118, "head" if lights == "head" else "headoff"), (1.0, 1.438, .088, "tail" if lights == "tail" else "tailoff")):
            k("steel", ring(y, z, r - .006, r + .024), .014); N.edge(M, "dark", disc(y, z, r - .006), s, 0, -.03); N.lay(M, "dark", ring(y, z, r - .032, r), s, -.03); N.lay(M, m, disc(y, z, r - .030), s, -.024)
        k("cream", ring(1.0, 2.222, .112, .152), .016); N.edge(M, "cream", disc(1.0, 2.222, .112), s, 0, -.03); N.lay(M, "cream", disc(1.0, 2.222, .118), s, -.03); k("cream", face_rect(.985, 1.015, 2.115, 2.33, .004, 1), .012, -.03)
        # polished bars, ledge at the foot, cover plate over the coupler
        k("chrome", face_rect(.672, 1.128, 2.813, 2.883, .012, 1), .035); W_ = S.face([(.55, .915), (1.10, .915), (1.02, .935), (.60, .935)]); k("cream", W_, .075)
        if gangway:
            k("chrome", sym(.262, 1.70, 2.215, .06).difference(sym(.236, 1.725, 2.19, .05)), .004, -.05); N.lay(M, "hboard", sym(.236, 1.725, 2.19, .05), s, -.045); emblem(M, s, -.05)
        else:
            k("steel", sym(.362, 1.728, 2.294, .085).difference(sym(.332, 1.758, 2.264, .065)), .020); N.lay(M, "display_front_destination", sym(.332, 1.758, 2.264, .065), s, .006); emblem(M, s)
        if gangway: k("cream", S.face([(0, 1.03), (.33, 1.03), (.43, 1.07), (.43, 1.12), (.30, 1.17), (0, 1.17)]), .018, -.05)
        for x in (2.255, 2.85): rail(M, s, x)
        # red gutter over the nose sheet
        N.raised(M, "red", GQ, s, .015)
        # skirt: thin sheet with open space behind it
        for m, q in ((("skirt", S.SK_UP), ("skirtd", S.SK_LOW)) if old else (("skirt", S.SK_OUT),)): SK.lay(M, m, q, s); SK.lay(M, m, q, s, -.03, True); SK.edge(M, m, q, s, -.03, 0)
        if old:
            for y in (.70, .94): M.box("equip2", .34, .52, s * (y - .10), s * (y + .10), .54, .74); M.prism("dark", "x", s * y, .64, .075, .30, .34, n=12)
        for x, y in ((.40, .62), (1.02, 1.06)): M.box("dark", x, x + .07, s * (y - .06), s * y, .60, ZB + .03)
    # under the cab floor, inside of the notch, coupler with its hoses' drums
    ts = [t for t in N.ts if t <= S.t_x(X_JOIN) + 1e-6]; R = [S.point(t, .82) for t in ts]; R = [(x + .02, y * .985) for x, y, _ in R]; floor_front(M, R, a)
    M.quad("black", *(A(x, y, b + .02) for x, y in ((.06, -a - .02), (.85, -a - .02), (.85, a + .02), (.06, a + .02)))); M.quad("black", *(A(.85, y, z) for y, z in ((-a - .02, ZB), (a + .02, ZB), (a + .02, b + .02), (-a - .02, b + .02))))
    for s in (-1, 1): M.quad("black", *(A(x, s * (a + .02), z) for x, z in ((.16, ZB), (.85, ZB), (.85, b + .02), (.06, b + .02), )))
    coupler(M)
SK = S.Skirt()
def floor_front(M, R, a):
    P = [(.85, 0.)] + [(.85, a + .02)] + [(x, y) for x, y in R if y > a + .02] + [(X_JOIN, 0.)]
    e = np.interp(a + .02, [y for _, y in R], [x for x, _ in R]); P = [(.85, 0.), (.85, a + .02), (float(e), a + .02)] + P[2:]
    for s in (-1, 1): M.holes("black", P, [], lambda u, v: A(u, s * v, ZB + .03))
def rail(M, s, x):
    z0, z1 = 1.19, 2.38; zs = rows(z0, z1)
    P = [(x, s * (width(z) + .035), z) for z in zs]
    for p, q in zip(P, P[1:]): M.bar("steel", p, q, .028, .022)
    for z in (z0 + .01, z1 - .01): M.box("steel", x - .014, x + .014, s * (width(z) - .01), s * (width(z) + .03), z - .014, z + .014)
def emblem(M, s, d=0.):
    """Winged badge folded about its middle, standing proud of the face"""
    f = lambda y, z, p=None: A(float(N.at(float(S.t_y(max(y, 0), z)), z)[0]) - d * 1.0 - (.012 + .060 * (1 - y / .405) if p is None else p), s * y, z)
    up = [(0, 2.755), (.405, 2.790), (.30, 2.735), (.20, 2.692), (.11, 2.640), (.045, 2.575), (0, 2.512)]; lo = [(0, 2.512), (.045, 2.575), (.11, 2.640), (.20, 2.692), (.30, 2.735), (.405, 2.790)]
    _tri(M, "chrome2", Polygon(up), f, -s); _tri(M, "chrome", Polygon(lo), f, -s)
    for P in ([(0, 2.512), (.405, 2.790)], [(.405, 2.790), (0, 2.755)]): (p, q) = P; M.quad("chrome", f(*p), f(*q), f(*q, -.004), f(*p, -.004))
def coupler(M):
    """Tight knuckle coupler set back in its notch, with the two jumper drums under it"""
    M.box("coupler", -.14, .10, -.15, .15, .76, 1.02); M.box("dark", -.16, -.14, -.13, .13, .79, .99); M.box("coupler", .10, .85, -.11, .11, .80, .98)
    M.holes("dark", P := [(-.235, .02), (-.16, -.02), (-.14, -.02), (-.14, .13), (-.19, .13), (-.235, .08)], [], lambda x, y: A(x, y, .98)); M.holes("dark", P, [], lambda x, y: A(x, y, .80)); M.ring_wall("dark", [A(x, y, .80) for x, y in P], [A(x, y, .98) for x, y in P])
    for z, r in ((.655, .075), (.475, .060)): M.prism("skirt", "y", -.02, z, r, -.17, .17, n=12)
    for s in (-1, 1): M.box("coupler", -.05, .10, s * .17, s * .20, .42, .76)
    M.box("dark", .10, .16, -.20, .20, .55, .76)
def cab_inside(M):
    zf = 2.72; M.box("floor", .45, 2.90, -1.05, 1.05, zf - .04, zf, faces="top"); M.extrude_xz("desk", [(.70, zf), (1.12, zf), (1.12, 3.04), (.95, 3.15), (.72, 3.08)], -.62, .62)
    for y in (-.62, .62): M.box("dark", 1.40, 1.75, y - .21, y + .21, zf, zf + .36, faces="top"); M.box("seat", 1.72, 1.82, y - .21, y + .21, zf + .36, zf + .86)
    M.holes("lining", [(-1.18, zf), (1.18, zf), (1.18, 3.25), (.94, 3.64), (0, 3.76), (-.94, 3.64), (-1.18, 3.25)], [], lambda u, v: A(2.62, u, v))
# ---------------- cars
BODY, MID_LEN, M0, M1 = 20.80, 21.30, .25, 21.05; PITCH, WW = 1.838, 1.388
def pane(x0, n, p=PITCH, w=WW): return [(round(x0 + k * p, 3), round(x0 + k * p + w, 3)) for k in range(n)]
CREW = (2.29, 2.82, (2.375, 2.725, 1.885, 2.635))
# doors (x0, x1), windows, side displays (x0, x1, z0, z1)
CAB = {"front": dict(doors=[(4.02, 4.72)], wins=pane(5.405, 8), disp=(5.48, 6.16, 2.705, 2.915), slide=-1), "rear": dict(doors=[(18.02, 18.72)], wins=pane(3.03, 8), disp=(19.35, 20.03, 2.41, 2.61), slide=1)}
KIND = {"car6_kumoha_381": "front", "car1_kuha_381": "rear", "spare_kuha_381_0_gangway": "rear", "car5_moha_380": "M380", "car2_moha_380": "M380", "car3_moha_381": "M381", "car4_saha_381": "T"}
MID = {"M380": dict(doors=[(2.68, 3.38)], wins=pane(4.13, 9), disp=(1.04, 1.72, 2.41, 2.61)),
       "M381": dict(doors=[(1.74, 2.44)], wins=[(2.84, 3.56)] + pane(3.78, 9), disp=(3.17, 3.85, 2.705, 2.915)),
       "T": dict(doors=[(2.22, 2.92)], wins=[(.80, 1.40, (1.80, 2.47)), (3.29, 3.87)] + pane(4.88, 6, 2.38, 1.92), disp=(3.24, 3.92, 2.705, 2.915))}
def plan(name): k = KIND[name]; return CAB.get(k) or MID[k]
UNDER = {"M380": [(5.6, 6.9, .40), (7.2, 9.2, .34, 1), (9.5, 10.6, .42), (10.9, 13.6, .32), (13.9, 15.2, .45)], "M381": [(5.5, 6.8, .42), (7.0, 10.0, .32, 1), (10.3, 11.4, .40), (11.7, 14.2, .34), (14.5, 15.5, .48)], "T": [(5.8, 7.0, .38), (7.3, 10.2, .34, 1), (11.0, 12.6, .42), (13.2, 14.2, .46)],
         "cab": [(5.2, 6.5, .38), (6.9, 9.0, .33, 1), (9.3, 10.3, .42), (10.8, 12.0, .42), (12.4, 15.2, .34)]}
def display(M, d, x0, x1, z0, z1):
    for s in (-1, 1):
        y = width((z0 + z1) / 2); yy = lambda v: s * (width(v) + .008); P = rrect(x0, x1, z0, z1, .035, seg=3); q = rrect(x0 + .018, x1 - .018, z0 + .018, z1 - .018, .025, seg=3)
        M.holes("rubber", P, [q], lambda u, v: A(u, yy(v), v)); M.ring_wall("rubber", [A(u, yy(v), v) for u, v in P], [A(u, yy(v) - s * .012, v) for u, v in P]); M.fan("display_side_destination", [A(u, yy(v) - s * .002, v) for u, v in q])
def sides(M, x0, x1, doors, wins, slide=1, crew=None):
    D = sorted([(a, b, None) for a, b in doors] + ([(crew[0], crew[1], crew[2])] if crew else [])); cuts = [x0] + [v for d in D for v in d[:2]] + [x1]
    for s in (-1, 1):
        for a, b in zip(cuts[::2], cuts[1::2]):
            if b - a > 1e-6: wall(M, s, a, b, wins)
        for a, b, w in D: door(M, s, a, b, w or (a + .09, b - .09, 1.875, 2.715), opens=w is None, slide=slide)
def build_cab_car(kind, lights, motored, gangway=False):
    M = Mesh(); p = CAB[kind]; sides(M, X_JOIN, BODY, p["doors"], p["wins"], p["slide"], CREW); roof(M, 2.96, BODY, S.XE); gutter(M, S.XE, BODY); floorpan(M, X_JOIN, BODY); end_wall(M, BODY, 1); display(M, 1, *p["disp"])
    build_front(M, lights, gangway, kind == "rear" and not gangway); greenhouse(M, lights); cab_inside(M)
    d = p["doors"][0]
    if kind == "front": room(M, 2.95, 4.95, doors=p["doors"], ends=(0, None), lights=False); room(M, 4.95, BODY - .10, p["wins"], ends=(1, 1)); seats(M, 5.25, BODY - .55)
    else: room(M, 2.90, 17.72, p["wins"], ends=(0, 1)); seats(M, 3.0, 17.65); room(M, 17.72, BODY - .10, doors=p["doors"], ends=(None, 1), lights=False)
    for s in (-1, 1): M.quad("lining", *(A(x, s * 1.24, z) for x, z in ((2.26, FLOOR), (2.88, FLOOR), (2.88, 2.66), (2.26, 2.66))))
    under(M, UNDER["cab"], (3.05, 17.45), motored); roof_box(M, 18.9, 19.6); M.prism("roof", "z", 5.30, 0., .10, 3.37, 3.42, n=10); M.prism("roof", "z", 5.30, 0., .035, 3.42, 3.74, n=8)
    return M
def build_mid(kind):
    M = Mesh(); p = MID[kind]; sides(M, M0, M1, p["doors"], p["wins"]); roof(M, M0, M1); gutter(M, M0, M1); floorpan(M, M0, M1); end_wall(M, M1, 1); end_wall(M, M0, -1); display(M, 1, *p["disp"])
    d = p["doors"][0]; v = [w for w in p["wins"] if w[1] < d[0]]; a = d[1] + .22; room(M, M0 + .10, a, v, doors=p["doors"], ends=(1, None), lights=False); room(M, a, M1 - .10, p["wins"], ends=(1, 1)); q = p["wins"][-9 if kind != "T" else 2][0]; seats(M, q - .15, M1 - .75)
    under(M, UNDER[kind], (M0 + 3.30, M1 - 3.30), kind != "T")
    if kind == "M380":
        for px, g in ((3.35, 1), (17.95, -1)):
            panto(M, px); xa = px + g * 1.25; [M.prism("insul", "z", xa, y, .055, ztop(y) - .02, 3.62, n=8) for y in (.30, -.30)]; pipe(M, [(px + g * .78, .30, 3.63), (xa, .30, 3.63), (xa + g * 1.4, .30, 3.47)])
        for x in np.arange(6.2, 15.6, 1.55): M.box("insul", x - .05, x + .05, .24, .36, 3.36, 3.44, faces="top")
        pipe(M, [(6.0, .30, 3.47), (15.3, .30, 3.47)]); pipe(M, [(M0 + .1, -.80, 3.40), (15.0, -.80, 3.40)], .018)
    else:
        for x in (M0 + 1.05, M1 - 1.35): roof_box(M, x - .42, x + .42)
        if kind == "T": M.box("dark", M0 + 1.50, M0 + 2.25, -.40, .40, 3.36, 3.53, faces="top")
    return M
FORMATION = [("car6_kumoha_381", lambda: build_cab_car("front", "head", True), False, BODY + .25), ("car5_moha_380", lambda: build_mid("M380"), True, MID_LEN), ("car4_saha_381", lambda: build_mid("T"), True, MID_LEN),
             ("car3_moha_381", lambda: build_mid("M381"), True, MID_LEN), ("car2_moha_380", lambda: build_mid("M380"), True, MID_LEN), ("car1_kuha_381", lambda: build_cab_car("rear", "tail", False), True, BODY + .25)]
SPARE = [("spare_kuha_381_0_gangway", lambda: build_cab_car("rear", "head", False, gangway=True))]
if __name__ == "__main__":
    out = sys.argv[1]; man = []
    for name, fn, *r in FORMATION + SPARE:
        print(name, write_glb(fn(), f"{out}/{name}.glb", name, generator="JP Trains low poly builder (JNR 381)"), "tris")
        if r: man.append(dict(file=name, flip=r[0], gap=0.0, length=round(r[1], 3)))
    json.dump(man, open(f"{out}/formation.json", "w"), indent=1)
