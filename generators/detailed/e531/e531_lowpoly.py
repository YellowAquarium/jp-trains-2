"""JR East E531 (Joban Line / Ueno-Tokyo Line), simplified low poly, 15-car set (10-car base set + 5-car add-on set)
-> one .glb per car plus formation.json. Passenger door leaves are separate, openable nodes with open and close clips (shared kit scheme).
usage: python e531_lowpoly.py OUTDIR          full livery
       python e531_lowpoly.py OUTDIR mono     grey base train (blue as dark grey "livery_stripe")

Built in the same style and with the same shared kit as the E231-500, E233-3000 and E235 sets. Car axes: metres,
Z up, car along +X. Cab cars have the face at x = 0 (body 19.57 m, car 19.82 m with the rear coupler); other cars run
0 to 20 m with the body from 0.25 to 19.75 m."""
import sys, json
import numpy as np
import lowpoly_kit as K
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, WIN_R, DOOR_R, clipz, loft, pw, loop, HALF, PROF, FLAT, LIN, CEIL_LOOP,
                         HZ, oy, side_strip, roof_strip, panel, end_wall, lining, shell_interior, bench, screen,
                         roof_gear, panto, bogie, leaf, write_glb)
from contextlib import nullcontext

# ---------------------------------------------------------------- body constants
FLOOR = 1.13                    # E531 floor height (E231: 1.165)
K.FLOOR = FLOOR
K.XSECT = [(-LIN, FLOOR), (LIN, FLOOR), (LIN, K.LTOP), (1.22, 3.28), (0.85, 3.40), (0.0, 3.45), (-0.85, 3.40), (-1.22, 3.28), (-LIN, K.LTOP)]
XSECT = K.XSECT
DI = K.DI
E0, E1 = 0.25, 19.75            # intermediate car body ends (body 19.50 m)
CE1 = 19.57                     # cab car body end (19.57 m from the face)
CAB_LEN, MID_LEN = 19.82, 20.0

MAT.update({
    "blue":     dict(c=(4, 88, 168), metal=0.0, rough=0.45),     # Joban blue, sampled from the KuHa E531-5 side photo
    "cabwhite": dict(c=(236, 238, 238), metal=0.05, rough=0.40), # face frame, white band and skirt
    "lowface":  dict(c=(190, 194, 200), metal=0.45, rough=0.40), # stainless bumper band under the face
    "lowface2": dict(c=(212, 214, 216), metal=0.20, rough=0.45),
    "cabgl":    dict(c=(14, 22, 30), metal=0.3, rough=0.05, alpha=0.80),
    "headoff":  dict(c=(232, 236, 238), metal=0.3, rough=0.2),
    "tailoff":  dict(c=(96, 18, 20), metal=0.3, rough=0.3),
    "coupler":  dict(c=(112, 112, 114), metal=0.5, rough=0.45),
    "gseat":    dict(c=(66, 76, 112), metal=0.0, rough=0.85),
    "toilet":   dict(c=(222, 222, 216), metal=0.0, rough=0.5),
    "lcd":      dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    # light grey running gear, as on the Kato K403 box art
    "bogie":    dict(c=(146, 148, 152), metal=0.25, rough=0.6),
    "equip":    dict(c=(112, 114, 118), metal=0.25, rough=0.6),
    "equip2":   dict(c=(132, 134, 138), metal=0.25, rough=0.55),
})
WIN = (1.99, 2.97)              # side windows (photo)
LBAND = [(1.45, 1.83, "blue")]  # lower band (photo)
UB = (3.17, 3.30)               # upper band (photo), on the shoulder

# body profile as a function of height, for paint that follows the shoulder above the flat side
PZ = [1.05, 1.30, 1.55, 3.10, 3.28, 3.41, 3.53]
PY = [1.30, 1.42, 1.475, 1.475, 1.43, 1.30, 1.00]
def py(z): return float(np.interp(z, PZ, PY))

def band_on_profile(M, s, x0, x1, za, zb, m, off=0.006):
    zs = [za] + [z for z in PZ if za + 1e-6 < z < zb - 1e-6] + [zb]
    for a, b in zip(zs, zs[1:]):
        ya, yb = s * (py(a) + off), s * (py(b) + off)
        M.quad(m, A(x0, ya, a), A(x1, ya, a), A(x1, yb, b), A(x0, yb, b))

def upper_band(M, s, x0, x1, gaps=(), display=None):
    """Blue band along the shoulder, broken by the side destination display and small gaps."""
    cuts = sorted(list(gaps) + ([display] if display else []))
    a = x0
    for g0, g1 in cuts:
        if g0 > a: band_on_profile(M, s, a, g0, UB[0], UB[1], "blue")
        a = g1
    if x1 > a: band_on_profile(M, s, a, x1, UB[0], UB[1], "blue")
    if display:
        d0, d1 = display
        band_on_profile(M, s, d0 + 0.03, d1 - 0.03, UB[0] - 0.01, UB[1] + 0.01, "black", off=0.008)
        band_on_profile(M, s, d0 + 0.08, d1 - 0.08, UB[0] + 0.02, UB[1] - 0.02, "led_o", off=0.010)

# ---------------------------------------------------------------- doors
def pdoor(M, s, d, half=0.65, single=False, slide=1, jamb=0.05, z1=2.95, wins=None, leaf_win=(1.99, 2.97), static=False):
    """Recessed sliding door. Frame, jambs and reveals are part of the body; each passenger door leaf is drawn as a
    moving part (the shared kit's leaf()) that slides open into the wall pocket. Crew doors (static) stay shut.
    Doors are bare stainless (no band)."""
    x0, x1 = d - half, d + half
    z0 = 1.08
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        side_strip(M, "stain", s, ja, jb, 1.05, 1.55)
        M.quad("stain", A(ja, s * FLAT, 1.55), A(jb, s * FLAT, 1.55), A(jb, s * FLAT, 3.10), A(ja, s * FLAT, 3.10))
    M.quad("stain", A(x0, s * FLAT, z1), A(x1, s * FLAT, z1), A(x1, s * FLAT, 3.10), A(x0, s * FLAT, 3.10))
    side_strip(M, "stain", s, x0, x1, 1.05, z0)
    zs = [z0] + [z for z in HZ if z0 < z < z1] + [z1]
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("reveal", A(xe, s * oy(a), a), A(xe, s * oy(b), b), A(xe, s * (oy(b) - DI), b), A(xe, s * (oy(a) - DI), a))
    for z in (z0, z1):
        M.quad("reveal", A(x0, s * oy(z), z), A(x1, s * oy(z), z), A(x1, s * (oy(z) - DI), z), A(x0, s * (oy(z) - DI), z))
    yl = s * (FLAT - DI)
    if wins is None:
        wins = [(x0 + 0.11, x1 - 0.11)] if single else [(d - 0.52, d - 0.14), (d + 0.14, d + 0.52)]
    parts = [(x0, x1, "single", slide)] if single else [(x0, d, "a", -1), (d, x1, "b", 1)]
    for xa, xb, tag, sg in parts:
        ctx = nullcontext() if static else leaf(M, s, xa, xb, sg, group=("door", s, round(d, 3)), y=FLAT - DI)
        L = M
        ctx.__enter__()
        side_strip(L, "leaf", s, xa, xb, z0, 1.55, inset=DI)
        hs = [rrect(a, b, leaf_win[0], leaf_win[1], DOOR_R) for a, b in wins if a >= xa - 1e-6 and b <= xb + 1e-6]
        L.holes("leaf", [(xa, 1.55), (xb, 1.55), (xb, z1), (xa, z1)], hs, lambda u, v: A(u, yl, v))
        for h in hs:
            L.fan("glass", [A(u, yl - s * 0.01, v) for u, v in h])
        if not single:   # rubber seal on the meeting edge
            ea, eb = (d - 0.012, d) if tag == "a" else (d, d + 0.012)
            side_strip(L, "black", s, ea, eb, z0, z1, inset=DI - 0.004)
        ctx.__exit__(None, None, None)

# ---------------------------------------------------------------- interior
def seats(M, s, a2, b2, doors, semi, between_doors):
    """Long benches, or a facing bay of four seat pairs in the middle when the car has semi cross seating."""
    if semi and between_doors and b2 - a2 > 2.4:
        bay = 1.70; xa = a2 + (b2 - a2 - bay) / 2; xb = xa + bay
        bench(M, s, a2, xa); bench(M, s, xb, b2)
        yi, yo = s * (LIN - 0.95), s * (LIN - 0.02)
        for x0, x1 in ((xa, xa + 0.48), (xb - 0.48, xb)):
            M.box("seatbase", x0, x1, yi, yo, FLOOR, 1.50, faces="top")
            M.box("seat", x0, x1, yi, yo, 1.50, 1.62, faces="top")
        for xb_, sg in ((xa, 1), (xb, -1)):
            M.box("seat", xb_, xb_ + sg * 0.09, yi, yo, 1.62, 2.25, faces="top")
    else:
        bench(M, s, a2, b2)
    for xe, sg in ((a2, 1), (b2, -1)):
        if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)

def interior(M, x0, x1, doors, wins, cab, semi=False, toilet=False):
    shell_interior(M, x0, x1, doors, gang0=not cab)
    winlist = [(w[0], w[1]) + (tuple(w[3:5]) if len(w) > 3 else WIN) for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, x0, x1, doors, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, x0) + 0.10, min(b, x1) - 0.10
            if toilet and a > doors[-1]: continue      # toilet on one side, wheelchair space on the other
            if b2 - a2 < 0.6: continue
            between = any(abs(a - (d + 0.70)) < 0.1 for d in doors) and any(abs(b - (d - 0.70)) < 0.1 for d in doors)
            seats(M, s, a2, b2, doors, semi, between)
    if toilet:
        M.box("toilet", doors[-1] + 0.80, x1 - 0.03, -LIN, -0.10, FLOOR, 3.0)

# ---------------------------------------------------------------- running gear
def under(M, ctype, x0, x1, bogies):
    """Underfloor equipment as plain boxes and tanks (positions as in the kit, for a 20 m car), light grey bogies."""
    M.box("black", x0, x1, -1.18, 1.18, 0.98, 1.05)
    def eq(a, b, z0, m="equip", yw=1.16): M.box(m, a, b, -yw, yw, z0, 0.98)
    def tank(a, b, zc=0.70, r=0.16):
        for s in (-1, 1): M.prism("equip2", "x", s * 0.78, zc, r, a, b, n=6, rot=np.pi / 6)
    if ctype == "Tc":     # positions from the KuHa E531-5 line scan
        eq(5.9, 6.5, 0.62, "equip2"); tank(8.0, 8.9); eq(9.1, 10.0, 0.50); eq(10.1, 13.2, 0.45); eq(13.5, 14.3, 0.55, "equip2")
        eq(18.3, 19.2, 0.62, "equip2")
    elif ctype == "M":
        eq(5.8, 7.0, 0.55, "equip2"); eq(7.2, 9.6, 0.42); eq(9.8, 11.6, 0.42, "equip2"); eq(12.0, 14.6, 0.48)
    elif ctype == "Mp":
        eq(5.6, 9.4, 0.46); eq(9.9, 11.4, 0.44, "equip2"); eq(11.6, 14.2, 0.50); tank(14.5, 15.6)
    else:
        tank(6.0, 7.4); eq(9.2, 11.8, 0.58, "equip2"); eq(12.2, 13.4, 0.64)
    for bc in bogies: bogie(M, bc, ctype in ("M", "Mp"))

# ---------------------------------------------------------------- roof
ACP = [(-1.20, 3.46), (1.20, 3.46), (1.16, 3.78), (0.98, 3.93), (0.55, 4.02), (0.0, 4.05), (-0.55, 4.02), (-0.98, 3.93), (-1.16, 3.78)]
def roof_ac(M, ac, vents=()):
    """Air conditioning unit with a rounded shroud (front drawing), two fan grilles on top, roof vents."""
    a0, a1 = ac
    P0 = [A(a0, u, v) for u, v in ACP]; P1 = [A(a1, u, v) for u, v in ACP]
    M.ring_wall("ac", P0, P1)
    M.holes("ac", ACP, [], lambda u, v: A(a0, u, v)); M.holes("ac", ACP, [], lambda u, v: A(a1, u, v))
    for xc in (a0 + 0.85, a1 - 0.85):
        M.fan("grille", [A(xc + 0.34 * np.cos(t), 0.34 * np.sin(t), 4.052) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    for s in (-1, 1):
        M.quad("grille", A(a0 + 1.7, s * 1.185, 3.56), A(a1 - 0.3, s * 1.185, 3.56), A(a1 - 0.3, s * 1.17, 3.72), A(a0 + 1.7, s * 1.17, 3.72))
    for xv in vents:
        M.box("roof", xv - 0.45, xv + 0.45, -0.40, 0.40, 3.60, 3.70, faces="top")

# ---------------------------------------------------------------- cab front
# Face layout from the user's front drawing (true scale, about 239 px per metre across, 245 up); heights checked
# against the K425 photo and the KuHa E531-5 side photo. u = metres to the viewer's right is y = -u.
NOSE = 0.44                       # white corner wraps round to here on the side (side drawing and the 16 Dec photo)
CURVE = 0.05                      # face curved in plan: corners set back this far behind the middle (16 Dec photo;
                                  # more than this would show the black panel past the white frame in the side photo)
XFZ = [(0.95, 0.02), (1.17, 0.0), (2.90, 0.0), (3.46, 0.05), (3.52, 0.08), (3.58, 0.12), (3.625, 0.15), (3.655, 0.17)]   # top leans back (side photo)
def xf(z): return float(np.interp(z, [p[0] for p in XFZ], [p[1] for p in XFZ]))
RZ = [0.95, 1.17, 1.44, 1.55, 1.85, 3.10, 3.28, 3.41, 3.53, 3.625, 3.655]
R0W = [1.30, 1.37, 1.39, 1.40, 1.40, 1.40, 1.37, 1.265, 0.975, 0.54, 0.0]     # edge of the flat face
R2W = [1.30, 1.358, 1.452, 1.475, 1.475, 1.475, 1.43, 1.30, 1.00, 0.55, 0.0]   # side of the body at x = NOSE
WRAP = [0.0, 0.08, 0.22, 0.42, 0.68, 1.0]                                        # rings round the rounded corner
def hw(z): return float(np.interp(z, RZ, R0W))
BLK = [(1.85, 1.33), (3.30, 1.33), (3.40, 1.24), (3.46, 1.12), (3.50, 0.97), (3.53, 0.59), (3.545, 0.0)]
def hb(z): return float(np.interp(z, [p[0] for p in BLK], [p[1] for p in BLK]))
WS = (2.37, 3.18, 1.28)          # windscreen: bottom, top, half width
D = 0.03                          # black area set back from the frame

def _clip(poly, y0, keep_below):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        ia = (a[1] <= y0) if keep_below else (a[1] >= y0)
        ib = (b[1] <= y0) if keep_below else (b[1] >= y0)
        if ia: out.append(a)
        if ia != ib:
            t = (y0 - a[1]) / (b[1] - a[1]); out.append(a + t * (b - a))
    return out

def bend_face(M, since, step=0.30):
    """Curves the face in plan: every triangle added to the body since `since` is cut at fixed y steps (so shared
    edges are cut at the same points) and moved back by CURVE * (y / 1.455)^2, fading out between x = 0.20 and NOSE."""
    def wgt(x): return float(np.clip((NOSE - x) / (NOSE - 0.20), 0.0, 1.0))
    def mv(p): return A(p[0] + CURVE * (p[1] / 1.455) ** 2 * wgt(p[0]), p[1], p[2])
    for m, lst in M.t.items():
        n0 = since.get(m, 0)
        if len(lst) <= n0: continue
        new = []
        for tri in lst[n0:]:
            ys = [p[1] for p in tri]
            pieces = [list(tri)]
            for k in range(int(np.ceil(min(ys) / step)), int(np.floor(max(ys) / step)) + 1):
                y0 = k * step
                if not (min(ys) + 1e-9 < y0 < max(ys) - 1e-9): continue
                nxt = []
                for P in pieces:
                    for kb in (True, False):
                        Q = _clip(P, y0, kb)
                        if len(Q) >= 3: nxt.append(Q)
                pieces = nxt
            for P in pieces:
                for i in range(1, len(P) - 1):
                    a, b, c = P[0], P[i], P[i + 1]
                    if np.linalg.norm(np.cross(b - a, c - a)) > 1e-10: new.append((mv(a), mv(b), mv(c)))
        M.t[m] = lst[:n0] + new

def build_cab(M, lights):
    since = {m: len(l) for m, l in M.t.items()}
    # ring heights: every height where the face or the side wall has an edge, so the pieces meet without gaps
    ZR = sorted(set(RZ + [z for z, _ in XFZ] + [z for z, _ in BLK] + [WS[0], WS[1], 1.05, 1.30, 1.45, 1.83]))
    ZR = [z for z in ZR if RZ[0] - 1e-9 <= z <= RZ[-1] + 1e-9]
    W0 = [float(np.interp(z, RZ, R0W)) for z in ZR]; W2 = [float(np.interp(z, RZ, R2W)) for z in ZR]
    def ring(t):
        c, sn = 1 - np.cos(t * np.pi / 2), np.sin(t * np.pi / 2)
        pts = [(xf(z) + (NOSE - xf(z)) * c, w0 + (w2 - w0) * sn, z) for w0, w2, z in zip(W0, W2, ZR)]
        return [A(x, -w, z) for x, w, z in pts] + [A(x, w, z) for x, w, z in reversed(pts[:-1])]
    R = [ring(t) for t in WRAP]
    # last ring meets the painted side band, which stands 5 mm off the wall: step out there so no gap shows
    R[-1] = [A(p[0], p[1] + np.sign(p[1]) * 0.005, p[2]) if 1.45 - 1e-6 <= p[2] <= 1.83 + 1e-6 else p for p in R[-1]]
    P0, P2 = R[0], R[-1]
    n = len(P0)
    for i in range(n - 1):
        j = i + 1
        zmin, zmax = min(P0[i][2], P0[j][2]), max(P0[i][2], P0[j][2])
        if zmin >= 1.83 - 1e-6: m = "cabwhite"
        elif zmin >= 1.45 - 1e-6 and zmax <= 1.83 + 1e-6: m = "blue"
        elif zmin >= 1.17 - 1e-6: m = "lowface"
        else: m = "lowface2"
        for Pa, Pb in zip(R, R[1:]):
            M.quad(m, Pa[i], Pa[j], Pb[j], Pb[i])
    # bottom of the cab end, closed off
    M.quad("lowface2", P0[0], P2[0], P2[-1], P0[-1])
    f = lambda u, v, e=0.0: A(xf(v) + e, u, v)
    def strip(m, ua, ub, za, zb, e=0.0):
        M.quad(m, f(ua[0], za, e), f(ub[0], za, e), f(ub[1], zb, e), f(ua[1], zb, e))
    Z = sorted(set(RZ + [p[0] for p in BLK] + [z for z, _ in XFZ] + [WS[0], WS[1]]))
    Z = [z for z in Z if 0.95 - 1e-6 <= z <= 3.655 + 1e-6]
    for za, zb in zip(Z, Z[1:]):
        oa, ob = hw(za), hw(zb)
        if zb <= 1.85 + 1e-6:
            m = "cabwhite" if za >= 1.44 - 1e-6 else ("lowface" if za >= 1.17 - 1e-6 else "lowface2")
            strip(m, (-oa, -ob), (oa, ob), za, zb)
        elif zb <= 3.545 + 1e-6:
            ia, ib = hb(za), hb(zb)
            for sg in (-1, 1):
                strip("cabwhite", (sg * ia, sg * ib), (sg * oa, sg * ob), za, zb)
                M.quad("black", f(sg * ia, za), f(sg * ib, zb), f(sg * ib, zb, D), f(sg * ia, za, D))   # side of the recess
            if WS[0] - 1e-6 <= za and zb <= WS[1] + 1e-6:
                w = WS[2]
                for sg in (-1, 1): strip("black", (sg * w, sg * w), (sg * ia, sg * ib), za, zb, D)
                strip("cabgl", (-w, -w), (w, w), za, zb, D)
            else:
                strip("black", (-ia, -ib), (ia, ib), za, zb, D)
        else:
            strip("cabwhite", (-oa, -ob), (oa, ob), za, zb)
    M.quad("black", f(-hb(1.85), 1.85), f(hb(1.85), 1.85), f(hb(1.85), 1.85, D), f(-hb(1.85), 1.85, D))
    # blue corners of the white band: the side band turns onto the face as a triangle
    for sg in (-1, 1):
        tri = [(sg * (hw(1.44) + 0.001), 1.44), (sg * 0.92, 1.44), (sg * 1.33, 1.85), (sg * (hw(1.85) + 0.001), 1.85)]
        if sg < 0: tri = tri[::-1]
        M.holes("blue", tri, [], lambda u, v: f(u, v, -0.004))
    fr = lambda u, v: f(-u, v, D - 0.005)        # just in front of the black panel; u = viewer's right
    ang = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    for sg in (-1, 1):
        M.fan("dark", [fr(sg * 0.95 + 0.085 * np.cos(t), 3.37 + 0.085 * np.sin(t)) for t in ang])
        M.fan("head" if lights == "head" else "headoff", [f(-(sg * 0.95 + 0.06 * np.cos(t)), 3.37 + 0.06 * np.sin(t), D - 0.008) for t in ang])
    M.fan("dark", [fr(u, v) for u, v in rect(-0.82, 0.82, 3.22, 3.46)])          # destination display frame
    M.fan("led_o", [f(-u, v, D - 0.008) for u, v in rect(-0.60, 0.60, 3.255, 3.425)])
    for sg in (-1, 1):                                                            # square tail lamps at the ends of the frame
        a, b = sorted((sg * 0.66, sg * 0.78))
        M.fan("tail" if lights == "tail" else "tailoff", [f(-u, v, D - 0.008) for u, v in rect(a, b, 3.27, 3.43)])
    M.fan("dark", [fr(u, v) for u, v in rect(-1.24, 1.24, 2.07, 2.095)])          # thin line under the windscreen
    # JR mark, white, on the viewer's right below the windscreen
    for u0, u1, v0, v1 in ((0.985, 1.012, 1.885, 2.00), (0.94, 1.012, 1.87, 1.895), (0.94, 0.966, 1.87, 1.925),
                           (1.035, 1.061, 1.87, 2.00), (1.035, 1.15, 1.975, 2.00), (1.124, 1.15, 1.935, 2.00), (1.035, 1.15, 1.935, 1.96)):
        M.fan("cabwhite", [fr(u, v) for u, v in rect(u0, u1, v0, v1)])
    M.fan("cabwhite", [fr(u, v) for u, v in ((1.08, 1.935), (1.108, 1.935), (1.17, 1.87), (1.142, 1.87))][::-1])
    for (u0, v0), (u1, v1) in (((-0.98, 2.40), (-0.22, 2.56)), ((0.12, 2.40), (0.88, 2.56))):   # wipers, parked
        M.bar("dark", f(-u0, v0, D - 0.015), f(-u1, v1, D - 0.015), 0.03, 0.015)
    bend_face(M, since)
    # under the face: dark underframe end, black boxes either side, coupler housing, white skirt
    for sg in (-1, 1):
        M.box("black", 0.10, 0.45, sg * 0.76, sg * 1.32, 0.64, 0.95)
    hous = [(-0.50, 0.52), (0.50, 0.52), (0.50, 0.85), (0.44, 0.88), (0.42, 1.10), (0.38, 1.13), (-0.38, 1.13), (-0.42, 1.10), (-0.44, 0.88), (-0.50, 0.85)]
    loft(M, "black", hous, lambda z: -0.04, lambda z: 0.45)
    M.box("coupler", -0.10, -0.04, -0.07, 0.07, 0.74, 0.84)
    SK = [(-1.15, 0.155), (1.15, 0.155), (1.32, 0.34), (1.32, 0.64), (0.80, 0.64), (0.76, 0.70), (0.76, 0.95),
          (-0.76, 0.95), (-0.76, 0.70), (-0.80, 0.64), (-1.32, 0.64), (-1.32, 0.34)]
    loft(M, "cabwhite", SK, pw([(0.155, 0.0), (0.95, 0.18)]), lambda z: 0.45, kinks=())
    # antennas on the cab roof (front view: thin rod on the viewer's left, two stout ones on the right)
    def roofz(y): return float(np.interp(abs(y), [0.0, 0.55, 1.00, 1.30], [3.655, 3.625, 3.53, 3.41]))
    M.bar("dark", (1.08, 0.70, roofz(0.70)), (1.08, 0.70, 3.95), 0.025, 0.025)
    for x_, y_ in ((4.10, -0.59),):
        M.box("dark", x_ - 0.12, x_ + 0.12, y_ - 0.08, y_ + 0.08, roofz(y_) - 0.02, roofz(y_) + 0.06, faces="top")
        M.prism("dark", "z", x_, y_, 0.045, roofz(y_) + 0.06, 3.95, n=6)

def cab_interior(M, XP):
    M.quad("floor", A(0.10, -1.34, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(0.10, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(NOSE, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(NOSE, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, WIN_R), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.12, FLOOR), (0.85, FLOOR), (0.85, 2.02), (0.60, 2.20), (0.12, 2.12)], -1.25, 1.25)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)

# ---------------------------------------------------------------- cars
def side_wall(M, s, start, segs, doors):
    """segs: [(a, b, windows)] side panels; doors: [(centre, kw)] in order from x = 0."""
    for a, b, w in segs:
        panel(M, s, a, b, w, WIN, bands=LBAND)
    for dc, kw in doors:
        pdoor(M, s, dc, **kw)

CREW = dict(half=0.34, single=True, static=True, wins=[(1.50, 1.88)], leaf_win=(2.15, 2.92))

def build_cab_car(lights, semi, toilet):
    """Cab car with the face at x = 0. Door and window positions from the KuHa E531-5 side photo (toilet car: the
    last door sits nearer the middle) and the side drawing (car without toilet)."""
    M = Mesh()
    if toilet:
        dl = [3.71, 7.33, 12.26, 16.82]
        tail = [(12.96, 16.12, [(13.73, 15.35, None)]), (17.52, CE1, [])]
    else:
        dl = [3.71, 7.33, 12.26, 17.18]
        tail = [(12.96, 16.48, [(13.70, 15.74, None)]), (17.88, CE1, [(18.55, 19.30, None)])]
    segs = [(NOSE, 1.32, [(0.50, 1.27, None, 2.53, 3.08)]), (2.10, 3.01, []), (4.41, 6.63, [(5.15, 5.90, None)]),
            (8.03, 11.56, [(8.77, 10.82, None)])] + tail
    doors = [(1.71, CREW)] + [(d, {}) for d in dl]
    for s in (-1, 1):
        side_wall(M, s, NOSE, segs, doors)
        upper_band(M, s, 0.50, CE1, gaps=[(5.38, 5.64), (14.38, 14.67)], display=(9.45, 10.14))
    roof_strip(M, NOSE, CE1)
    M.quad("dark", A(0.05, -1.30, 1.05), A(CE1, -1.30, 1.05), A(CE1, 1.30, 1.05), A(0.05, 1.30, 1.05))
    end_wall(M, CE1, 1)
    wins = {(a, b): w for a, b, w in segs[1:]}
    interior(M, 2.12, CE1 - 0.02, dl, wins, True, semi, toilet)
    build_cab(M, lights)
    cab_interior(M, 2.10)
    under(M, "Tc", 0.6, 19.4, (2.84, 16.69))
    roof_ac(M, (8.55, 12.65), vents=(6.0, 16.3))
    return M, None

MID_DOORS = [2.62, 7.54, 12.46, 17.38]
MID_SEGS = [(E0, 1.92, [(0.57, 1.30, None)]), (3.32, 6.84, [(4.05, 6.11, None)]), (8.24, 11.76, [(8.97, 11.03, None)]),
            (13.16, 16.68, [(13.89, 15.95, None)]), (18.08, E1, [(18.70, 19.43, None)])]

def build_mid(ctype, pantos=(), semi=False):
    """Intermediate car; doors 4.92 m apart (side drawing), body 0.25 to 19.75."""
    M = Mesh()
    for s in (-1, 1):
        side_wall(M, s, E0, MID_SEGS, [(d, {}) for d in MID_DOORS])
        upper_band(M, s, E0, E1, display=(9.65, 10.35))
    roof_strip(M, E0, E1)
    M.quad("dark", A(E0, -1.30, 1.05), A(E1, -1.30, 1.05), A(E1, 1.30, 1.05), A(E0, 1.30, 1.05))
    end_wall(M, E1, 1); end_wall(M, E0, -1)
    interior(M, E0 + 0.02, E1 - 0.02, MID_DOORS, {(a, b): w for a, b, w in MID_SEGS}, False, semi)
    under(M, ctype, E0 + 0.15, E1 - 0.15, (3.1, 16.9))
    roof_ac(M, (7.95, 12.05), vents=(3.4, 16.6) if not pantos else (3.4,))
    for k, px in enumerate(pantos): panto(M, px, raised=(k == 0))
    return M, None

# Green car (SaRo, bilevel), the E231 type: tall roof, lowered floor between the bogies, single doors near each end
GH = [(1.475, 3.40), (1.43, 3.62), (1.30, 3.82), (1.00, 3.98), (0.55, 4.05), (0.0, 4.07)]
GTOP = [(-y, z) for y, z in GH] + [(y, z) for y, z in reversed(GH[:-1])]
XL0, XL1 = 4.75, 15.25

def build_green(toilet=False):
    M = Mesh()
    ends_w = [(1.48, 2.36), (2.44, 3.31)]; ends_w2 = [(16.73, 17.58), (17.69, 18.52), (18.65, 19.48)]
    upper = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30), (13.50, 14.26)]
    lower = [(5.74, 7.48), (7.68, 9.42), (9.62, 11.36), (11.56, 13.30)]
    dA, dB = 4.12, 15.92
    for s in (-1, 1):
        y = s * FLAT
        fz = lambda u, v, y=y: A(u, y, v)
        for a, b, ws in ((E0, dA - 0.53, ends_w), (dB + 0.53, E1, ends_w2)):
            side_strip(M, "stain", s, a, b, 1.05, 1.55)
            holes = [rrect(w0, w1, WIN[0], WIN[1], WIN_R) for w0, w1 in ws]
            M.holes("stain", [(a, 1.55), (b, 1.55), (b, 3.40), (a, 3.40)], holes, fz)
            for h in holes:
                M.ring_wall("reveal", [fz(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
            for z0, z1, m in LBAND: side_strip(M, m, s, a, b, z0, z1, off=0.005)
            yo = s * (FLAT + 0.005)
            M.quad("blue", A(a, yo, UB[0]), A(b, yo, UB[0]), A(b, yo, UB[1]), A(a, yo, UB[1]))
        for k, d in enumerate((dA, dB)):
            pdoor(M, s, d, half=0.48, single=True, slide=1 if k == 0 else -1)
            M.quad("stain", A(d - 0.53, y, 3.10), A(d + 0.53, y, 3.10), A(d + 0.53, y, 3.40), A(d - 0.53, y, 3.40))
        a, b = dA + 0.53, dB - 0.53
        hl = [rrect(w0, w1, 1.13, 1.95, WIN_R) for w0, w1 in lower] + [rrect(w0, w1, 2.76, 3.28, WIN_R) for w0, w1 in upper]
        outline = [(a, 1.05), (XL0, 1.05), (XL0 + 0.35, 0.49), (XL1 - 0.35, 0.49), (XL1, 1.05), (b, 1.05), (b, 3.40), (a, 3.40)]
        M.holes("stain", outline, hl, fz)
        for h in hl:
            M.ring_wall("reveal", [fz(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.03), v) for u, v in h])
        yo = s * (FLAT + 0.005)
        M.quad("blue", A(a, yo, 2.06), A(b, yo, 2.06), A(b, yo, 2.62), A(a, yo, 2.62))     # wide band between the decks
        dy = s * (FLAT + 0.008)
        M.fan("black", [A(u, dy, v) for u, v in rect(16.00, 16.62, 3.18, 3.32)])           # side display over the end door
        M.fan("led_o", [A(u, dy + s * 0.003, v) for u, v in rect(16.06, 16.56, 3.20, 3.30)])
    M.quad("dark", A(E0, -1.30, 1.05), A(XL0, -1.30, 1.05), A(XL0, 1.30, 1.05), A(E0, 1.30, 1.05))
    M.quad("dark", A(XL1, -1.30, 1.05), A(E1, -1.30, 1.05), A(E1, 1.30, 1.05), A(XL1, 1.30, 1.05))
    M.quad("dark", A(XL0 + 0.35, -FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49), A(XL1 - 0.35, FLAT, 0.49), A(XL0 + 0.35, FLAT, 0.49))
    M.quad("stain", A(XL0, -FLAT, 1.05), A(XL0, FLAT, 1.05), A(XL0 + 0.35, FLAT, 0.49), A(XL0 + 0.35, -FLAT, 0.49))
    M.quad("stain", A(XL1, -FLAT, 1.05), A(XL1, FLAT, 1.05), A(XL1 - 0.35, FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.6 else "stain", A(E0, y0, z0), A(E1, y0, z0), A(E1, y1, z1), A(E0, y1, z1))
    gprof = [(-1.30, 1.05), (-1.42, 1.30), (-1.475, 1.55)] + GTOP + [(1.475, 1.55), (1.42, 1.30), (1.30, 1.05)]
    end_wall(M, E0, -1, prof=gprof); end_wall(M, E1, 1, prof=gprof)
    for xa_, xb_ in ((0.6, 2.0), (18.0, 19.4)):
        M.box("ac", xa_, xb_, -0.85, 0.85, 4.05, 4.20, faces="top"); M.quad("grille", A(xa_ + 0.1, -0.7, 4.205), A(xb_ - 0.1, -0.7, 4.205), A(xb_ - 0.1, 0.7, 4.205), A(xa_ + 0.1, 0.7, 4.205))
    LF, UF = 0.62, 2.30
    M.quad("floor", A(XL0 + 0.35, -1.34, LF), A(XL1 - 0.35, -1.34, LF), A(XL1 - 0.35, 1.34, LF), A(XL0 + 0.35, 1.34, LF))
    M.box("floor", XL0 + 0.6, XL1 - 0.6, -LIN, LIN, UF - 0.12, UF)
    for xa_, xb_ in ((E0, XL0 + 0.35), (XL1 - 0.35, E1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("ceiling", A(E0, y0 * 0.95, z0 - 0.08), A(E1, y0 * 0.95, z0 - 0.08), A(E1, y1 * 0.95, z1 - 0.08), A(E0, y1 * 0.95, z1 - 0.08))
    for s in (-1, 1):
        y = s * LIN
        M.holes("lining", [(E0, FLOOR), (XL0, FLOOR), (XL0 + 0.35, LF), (XL1 - 0.35, LF), (XL1, FLOOR), (E1, FLOOR), (E1, 3.35), (E0, 3.35)],
                [rrect(w0, w1, WIN[0], WIN[1], WIN_R) for w0, w1 in ends_w + ends_w2] + hl + [rect(d - 0.48, d + 0.48, FLOOR + 0.01, 2.95) for d in (dA, dB)],
                lambda u, v, y=y: A(u, y, v))
        rows = [(x, LF) for x in np.arange(XL0 + 0.75, XL1 - 1.2, 0.97)] + [(x, UF) for x in np.arange(XL0 + 0.85, XL1 - 1.1, 0.97)] + \
               [(x, FLOOR) for x in list(np.arange(E0 + 0.9, dA - 0.7, 0.97)) + list(np.arange(dB + 0.75, E1 - 0.5, 0.97))]
        for x, fl in rows:
            M.box("gseat", x, x + 0.50, s * 0.32, s * 1.26, fl + 0.10, fl + 0.44, faces="top")
            M.box("gseat", x + 0.48, x + 0.60, s * 0.32, s * 1.26, fl + 0.44, fl + 1.12, faces="top")
        for d in (dA, dB):
            M.quad("doorfl", A(d - 0.48, s * 1.34, FLOOR + 0.003), A(d + 0.48, s * 1.34, FLOOR + 0.003), A(d + 0.48, s * 1.02, FLOOR + 0.003), A(d - 0.48, s * 1.02, FLOOR + 0.003))
    for zc in (UF - 0.14, 3.90):
        for s in (-1, 1):
            M.quad("lightstrip", A(XL0 + 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.45, zc - 0.01), A(XL0 + 0.6, s * 0.45, zc - 0.01))
    if toilet:
        M.box("toilet", 18.3, E1 - 0.05, -LIN, -0.05, FLOOR, 3.2)
    M.box("black", 0.6, XL0, -1.18, 1.18, 0.98, 1.05); M.box("black", XL1, 19.4, -1.18, 1.18, 0.98, 1.05)
    M.box("equip", 0.9, 1.9, -1.1, 1.1, 0.62, 0.98); M.box("equip2", 18.2, 19.2, -1.1, 1.1, 0.62, 0.98)
    for bc in (3.1, 16.9): bogie(M, bc, False)
    return M, None

# front (Ueno end) to rear: cars 1 to 10 are the base set, 11 to 15 the add-on set (Takahagi end).
# Car 10's cab meets car 11's cab (0.4 m gap). Car 1 leads with its headlamps on, car 15 shows tail lamps.
FORMATION = [   # file, builder, flip, length, gap
    ("car01_kuha_e530_0",    lambda: build_cab_car("head", True, True), False, CAB_LEN, 0.0),
    ("car02_moha_e530_0",    lambda: build_mid("Mp", (), True), False, MID_LEN, 0.0),
    ("car03_moha_e531_1000", lambda: build_mid("M", (16.6,)), False, MID_LEN, 0.0),
    ("car04_saro_e530_0",    lambda: build_green(False), False, MID_LEN, 0.0),
    ("car05_saro_e531_0",    lambda: build_green(True), False, MID_LEN, 0.0),
    ("car06_saha_e530_2000", lambda: build_mid("T"), False, MID_LEN, 0.0),
    ("car07_moha_e530_2000", lambda: build_mid("Mp"), False, MID_LEN, 0.0),
    ("car08_moha_e531_2000", lambda: build_mid("M", (16.6,)), False, MID_LEN, 0.0),
    ("car09_saha_e531_0",    lambda: build_mid("T", (), True), False, MID_LEN, 0.0),
    ("car10_kuha_e531_0",    lambda: build_cab_car("off", True, True), True, CAB_LEN, 0.0),
    ("car11_kuha_e530_2000", lambda: build_cab_car("off", False, True), False, CAB_LEN, 0.4),
    ("car12_moha_e530_1000", lambda: build_mid("Mp"), False, MID_LEN, 0.0),
    ("car13_moha_e531_0",    lambda: build_mid("M", (16.6,), True), False, MID_LEN, 0.0),
    ("car14_saha_e531_0",    lambda: build_mid("T", (), True), False, MID_LEN, 0.0),
    ("car15_kuha_e531_1000", lambda: build_cab_car("tail", True, False), True, CAB_LEN, 0.0),
]

# grey base train (as for the E231-500, E233-3000 and E235 base models): the Joban blue becomes dark grey and its
# material is renamed "livery_stripe"; everything else keeps its colour
MONO_DARK = (48, 48, 48)
def mono_rename(path):
    import struct
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for m in j["materials"]:
        if m["name"] == "blue": m["name"] = "livery_stripe"
    js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<I4s", len(js), b"JSON") + js + rest)

if __name__ == "__main__":
    OUT = sys.argv[1]
    MONO = len(sys.argv) > 2 and sys.argv[2] == "mono"   # "mono": plain base train with a grey stripe guide
    if MONO: MAT["blue"] = dict(c=MONO_DARK, metal=0.0, rough=0.42)
    man, total = [], 0
    for name, fn, flip, length, gap in FORMATION:
        M, _ = fn()
        nt = write_glb(M, f"{OUT}/{name}.glb", name, generator="JP Trains low poly builder (E531" + (" base, grey stripe guide)" if MONO else ")"))
        if MONO: mono_rename(f"{OUT}/{name}.glb")
        total += nt
        man.append(dict(file=name, flip=flip, gap=gap, length=length)); print(name, nt, "tris,", len(M.parts), "door leaves")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
    print("total", total)
