"""JR East E235 series, simplified low poly, two sets in the same style as the E233-3000 and E231-500 sets.

  python e235_lowpoly.py 0    OUTDIR   -> E235-0, 10-car set Mitsu B31 (ex Tou 31) in Chuo-Sobu Line canary yellow
  python e235_lowpoly.py 1000 OUTDIR   -> E235-1000, 11-car base set + 4-car add-on set in Yokosuka Line blue and cream

Measured from: the line scan photo of a Yamanote E235 by Dllu (Wikimedia Commons, CC BY-SA 4.0; about 43.5 px per metre,
rail at row 258 of the 1920 px copy), the front close-up of set J-10 by MaedaAkihiko (CC BY-SA 4.0; about 286 px per metre),
the Shibuya photo of set 23 by S5A-0043 (CC BY 4.0) and the Green car still by minto choco (CC BY 3.0).
Body figures from Wikipedia: width 2,950 mm, height 3,620 mm, floor 1,130 mm, cab car body 19,570 mm,
intermediate car body 19,500 mm, Green car body 20,000 mm (20,500 mm over the couplers).

Units are metres, built Z-up and written Y-up. Cab cars: foremost point of the face at x = 0, body to x = 19.57,
coupler head just ahead of the face. Intermediate cars: x = 0 to 20.0 coupler to coupler, body 0.25 to 19.75.
Green cars: x = 0 to 20.5, body 0.25 to 20.25."""
import sys, json
import numpy as np
import lowpoly_kit as K
from lowpoly_kit import (MAT, Mesh, A, rect, rrect, clipz, loft, pw, loop, insert_z, bogie, panto, write_glb,
                         shell_interior, lining, bench, screen, CEIL_LOOP, XSECT, DOOR_R)

# ---------------- body section (E235: 2,950 mm wide, 3,620 mm high, body bottom about 0.97 m above rail) ----------------
HALF = [(1.30, 0.97), (1.36, 1.03), (1.43, 1.20), (1.475, 1.45), (1.475, 3.10), (1.43, 3.28), (1.30, 3.40),
        (1.00, 3.51), (0.55, 3.595), (0.0, 3.62)]
PROF = loop(HALF)
HZ = np.array([z for _, z in HALF[:5]]); HY = np.array([y for y, _ in HALF[:5]])
def oy(z): return float(np.interp(z, HZ, HY))
SH = [(y, z) for y, z in HALF if z >= 3.10]                 # shoulder, from the top of the flat side to the crown
def sy(z): return float(np.interp(z, [p[1] for p in SH], [p[0] for p in SH]))
FLAT, LIN, FLOOR = 1.475, 1.40, 1.165
ZB, ZS, ZT = 0.97, 1.45, 3.10      # body bottom, start of the flat side, top of the flat side
WIN = (1.92, 2.97)                  # side windows: taller than the E233's, with rounder corners
WR = 0.17
DZ0, DZ1 = 1.08, 3.03               # door opening
DWIN = (1.96, 2.94)                 # door leaf windows
DI = 0.06

MAT.update({
    "stain":   dict(c=(198, 202, 206), metal=0.45, rough=0.40),
    "leaf":    dict(c=(186, 190, 195), metal=0.45, rough=0.38),
    "roof":    dict(c=(166, 169, 173), metal=0.2, rough=0.7),
    "glass":   dict(c=(52, 74, 72), metal=0.2, rough=0.05, alpha=0.42),
    "cabgl":   dict(c=(12, 20, 26), metal=0.3, rough=0.05, alpha=0.84),
    "fblack":  dict(c=(22, 24, 27), metal=0.1, rough=0.35),     # black areas of the face
    "fgrey":   dict(c=(70, 74, 80), metal=0.2, rough=0.45),     # divider above the windscreen
    "skirt":   dict(c=(66, 72, 84), metal=0.15, rough=0.6),     # dark grey skirt, sampled from the J-10 photo
    "coupler": dict(c=(120, 120, 122), metal=0.5, rough=0.45),
    "headoff": dict(c=(232, 236, 238), metal=0.3, rough=0.2),
    "dest":    dict(c=(120, 150, 140), emissive=1.2),          # destination display
    "lcd":     dict(c=(34, 40, 44), metal=0.1, rough=0.3),
    "toilet":  dict(c=(222, 222, 216), metal=0.0, rough=0.5),
    "gseat":   dict(c=(120, 60, 118), metal=0.0, rough=0.85),   # Green car seats: purple cushions
    "gback":   dict(c=(118, 122, 130), metal=0.0, rough=0.8),   # Green car seat backs: grey
    "carpet":  dict(c=(176, 72, 50), metal=0.0, rough=0.9),     # Green car aisle carpet
})

LIVERIES = {
    # E235-0 in Chuo-Sobu Line canary yellow: every area that was Yamanote green on the face, the door leaves and the band
    # above each door is yellow; the lower face panel is black with yellow dots growing into solid yellow.
    "0": dict(frame=(252, 204, 0), base="fblack", dots="frame", doors_painted=True, seat=(92, 124, 104)),
    # E235-1000 in Yokosuka Line colours: blue frame, cream lower face panel with blue dots; blue over cream at the cant
    # and cream over blue below the windows; doors bare stainless.
    "1000": dict(frame=(16, 72, 196), base="cream", dots="frame", doors_painted=False, seat=(44, 70, 150)),
}
LIV = None
def set_livery(key):
    global LIV
    LIV = LIVERIES[key]
    MAT["frame"] = dict(c=LIV["frame"], metal=0.0, rough=0.42)
    MAT["cream"] = dict(c=(240, 228, 196), metal=0.0, rough=0.45)
    MAT["blue"] = dict(c=LIVERIES["1000"]["frame"], metal=0.0, rough=0.42)
    MAT["seat"] = dict(c=LIV["seat"], metal=0.0, rough=0.85)
    MAT["dleaf"] = dict(c=LIV["frame"], metal=0.0, rough=0.42) if LIV["doors_painted"] else MAT["leaf"]
    if MONO:
        # base train for Subway Builder 2: livery colours become greys that only show where each colour goes
        # (dark grey for the main livery colour, mid grey for the cream); everything else keeps its colour
        for m in ("frame", "blue"): MAT[m] = dict(c=MONO_DARK, metal=0.0, rough=0.42)
        MAT["cream"] = dict(c=MONO_LIGHT, metal=0.0, rough=0.45)
        if LIV["doors_painted"]: MAT["dleaf"] = dict(c=MONO_DARK, metal=0.0, rough=0.42)
MONO = False
MONO_DARK, MONO_LIGHT = (48, 48, 48), (128, 128, 128)   # same greys as the E231-500 and E233-3000 base models
# in the base model the livery materials are renamed like the E231-500 and E233-3000 ones: the main livery colour is
# "livery_stripe", the second (Yokosuka cream) "livery_stripe_2"
MONO_NAMES = {"frame": "livery_stripe", "blue": "livery_stripe", "dleaf": "livery_stripe", "cream": "livery_stripe_2"}

def mono_rename(path):
    import struct
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for m in j["materials"]:
        if m["name"] == "dleaf" and not LIV["doors_painted"]: continue   # bare stainless doors stay as they are
        m["name"] = MONO_NAMES.get(m["name"], m["name"])
    js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<I4s", len(js), b"JSON") + js + rest)

# side bands: (z0, z1, material); cant bands sit on the shoulder above the flat side
LOW_1000 = [(1.54, 1.70, "blue"), (1.70, 1.86, "cream")]
CANT_1000 = [(3.16, 3.32, "cream"), (3.32, 3.44, "blue")]

def side_strip(M, m, s, x0, x1, za, zb, inset=0.0, off=0.0):
    zs = [za] + [z for z in HZ if za + 1e-6 < z < zb - 1e-6] + [zb]
    for a, b in zip(zs, zs[1:]):
        ya, yb = s * (oy(a) - inset + off), s * (oy(b) - inset + off)
        M.quad(m, A(x0, ya, a), A(x1, ya, a), A(x1, yb, b), A(x0, yb, b))

def shoulder_strip(M, m, s, x0, x1, za, zb, off=0.006):
    zs = [za] + [z for _, z in SH if za + 1e-6 < z < zb - 1e-6] + [zb]
    for a, b in zip(zs, zs[1:]):
        ya, yb = s * (sy(a) + off), s * (sy(b) + off)
        M.quad(m, A(x0, ya, a), A(x1, ya, a), A(x1, yb, b), A(x0, yb, b))

def roof_strip(M, x0, x1):
    for (y0, z0), (y1, z1) in zip(SH_LOOP, SH_LOOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.38 else "stain", A(x0, y0, z0), A(x1, y0, z0), A(x1, y1, z1), A(x0, y1, z1))
SH_LOOP = [(-y, z) for y, z in SH] + [(y, z) for y, z in reversed(SH[:-1])]

def underpan(M, x0, x1):
    M.quad("dark", A(x0, -1.30, ZB), A(x1, -1.30, ZB), A(x1, 1.30, ZB), A(x0, 1.30, ZB))

def panel(M, s, a, b, windows, bands=()):
    """Side wall between doors. windows: (x0, x1, mullion or None[, z0, z1])."""
    side_strip(M, "stain", s, a, b, ZB, ZS)
    holes = []
    for w in windows:
        z0, z1 = (w[3], w[4]) if len(w) > 3 else WIN
        holes.append(rrect(w[0], w[1], z0, z1, min(WR, (z1 - z0) / 2 - 0.01), seg=2))
    M.holes("stain", [(a, ZS), (b, ZS), (b, ZT), (a, ZT)], holes, lambda u, v: A(u, s * FLAT, v))
    for w, h in zip(windows, holes):
        hz0, hz1 = min(v for _, v in h), max(v for _, v in h)
        M.ring_wall("reveal", [A(u, s * FLAT, v) for u, v in h], [A(u, s * (FLAT - 0.06), v) for u, v in h])
        M.fan("glass", [A(u, s * (FLAT - 0.02), v) for u, v in h])
        if w[2] is not None:
            xm = w[0] + (w[1] - w[0]) * w[2]
            M.quad("reveal", A(xm - 0.03, s * (FLAT - 0.015), hz0), A(xm + 0.03, s * (FLAT - 0.015), hz0),
                   A(xm + 0.03, s * (FLAT - 0.015), hz1), A(xm - 0.03, s * (FLAT - 0.015), hz1))
    for z0, z1, m in bands:
        if z1 <= ZT: side_strip(M, m, s, a, b, z0, z1, off=0.005)

def door(M, s, d, half=0.65, single=False, wins=None, jamb=0.05, painted=None, z1=DZ1, opens=True, slide=-1):
    """Recessed sliding door with see-through windows. painted: leaf colour (E235-0) or bare stainless (E235-1000).
    opens: passenger door whose leaves slide open (False for the crew door). slide: direction a single leaf opens."""
    x0, x1 = d - half, d + half
    lm = "dleaf" if (LIV["doors_painted"] if painted is None else painted) else "leaf"
    for ja, jb in ((x0 - jamb, x0), (x1, x1 + jamb)):
        side_strip(M, "stain", s, ja, jb, ZB, ZS)
        M.quad("stain", A(ja, s * FLAT, ZS), A(jb, s * FLAT, ZS), A(jb, s * FLAT, ZT), A(ja, s * FLAT, ZT))
    M.quad("stain", A(x0, s * FLAT, z1), A(x1, s * FLAT, z1), A(x1, s * FLAT, ZT), A(x0, s * FLAT, ZT))
    side_strip(M, "stain", s, x0, x1, ZB, DZ0)
    yl = s * (FLAT - DI)
    if wins is None:
        wins = [(x0 + 0.11, x1 - 0.11)] if single else [(d - 0.52, d - 0.13), (d + 0.13, d + 0.52)]
    spans = [(x0, x1, slide)] if single else [(x0, d, -1), (d, x1, 1)]
    for la, lb, dirn in spans:
        with (K.leaf(M, s, la, lb, dirn, group=("door", s, round(d, 3)), y=FLAT - DI) if opens else K._nullpart()):
            side_strip(M, lm, s, la, lb, DZ0, ZS, inset=DI)
            holes = [rrect(a, b, DWIN[0], DWIN[1], DOOR_R) for a, b in wins if a >= la - 1e-6 and b <= lb + 1e-6]
            M.holes(lm, [(la, ZS), (lb, ZS), (lb, z1), (la, z1)], holes, lambda u, v: A(u, yl, v))
            for h in holes: M.fan("glass", [A(u, yl - s * 0.01, v) for u, v in h])
            if not single:
                e0, e1 = (d - 0.01, d) if lb <= d + 1e-9 else (d, d + 0.01)
                side_strip(M, "black", s, e0, e1, DZ0, z1, inset=DI - 0.004)
    zs = [DZ0] + [z for z in HZ if DZ0 < z < z1] + [z1]
    for xe in (x0, x1):
        for a, b in zip(zs, zs[1:]):
            M.quad("reveal", A(xe, s * oy(a), a), A(xe, s * oy(b), b), A(xe, s * (oy(b) - DI), b), A(xe, s * (oy(a) - DI), a))
    for z in (DZ0, z1):
        M.quad("reveal", A(x0, s * oy(z), z), A(x1, s * oy(z), z), A(x1, s * (oy(z) - DI), z), A(x0, s * (oy(z) - DI), z))
    if LIV["doors_painted"] and (painted is None or painted):
        # E235-0: coloured band on the shoulder above the door, fading out at its ends in a few squares
        shoulder_strip(M, "frame", s, x0 + 0.05, x1 - 0.05, 3.15, 3.41)
        for k, sz in enumerate((0.11, 0.07, 0.04)):
            for sg in (-1, 1):
                xc = (x1 - 0.05 + 0.08 + 0.10 * k) if sg > 0 else (x0 + 0.05 - 0.08 - 0.10 * k)
                for zc in (3.22, 3.34):
                    shoulder_strip(M, "frame", s, xc - sz / 2, xc + sz / 2, zc - sz / 2, zc + sz / 2, off=0.007)

def cant_1000(M, s, x0, x1):
    for z0, z1, m in CANT_1000: shoulder_strip(M, m, s, x0, x1, z0, z1)

def side_extras(M, s, xc=10.0):
    """Side destination display on the shoulder line near the middle of the car."""
    y = s * (FLAT + 0.008)
    M.fan("black", [A(u, y, v) for u, v in rect(xc - 0.32, xc + 0.32, 2.99, 3.09)])
    M.fan("led_o", [A(u, y + s * 0.003, v) for u, v in rect(xc - 0.27, xc + 0.27, 3.01, 3.07)])

def end_wall(M, xe, sgn, prof=PROF):
    gw = rect(-0.45, 0.45, FLOOR, 3.02)
    M.holes("stain", prof, [gw], lambda u, v: A(xe, u, v))
    xd = xe - sgn * 0.06
    gl = rrect(-0.25, 0.25, 2.1, 2.8, DOOR_R)
    M.holes("leaf", gw, [gl], lambda u, v: A(xd, u, v))
    M.fan("glass", [A(xd, u, v) for u, v in gl])
    M.ring_wall("reveal", [A(xe, u, v) for u, v in gw], [A(xd, u, v) for u, v in gw])

def interior(M, x0, x1, doors, wins, gang0=True, toilet_at=None):
    shell_interior(M, x0, x1, doors, gang0=gang0)
    winlist = [(w[0], w[1]) + (tuple(w[3:5]) if len(w) > 3 else WIN) for ws in wins.values() for w in ws]
    for s in (-1, 1):
        lining(M, s, x0, x1, doors, winlist)
        for (a, b), _ in sorted(wins.items()):
            a2, b2 = max(a, x0) + 0.10, min(b, x1) - 0.10
            if toilet_at is not None and s < 0:
                if toilet_at > 10 and b2 > toilet_at: b2 = toilet_at - 0.4
                if toilet_at < 10 and a2 < toilet_at: a2 = toilet_at + 0.4
            if b2 - a2 < 0.6: continue
            bench(M, s, a2, b2)
            for xe, sg in ((a2, 1), (b2, -1)):
                if any(abs(xe - (d - 0.75)) < 0.4 or abs(xe - (d + 0.75)) < 0.4 for d in doors): screen(M, s, xe, sg)
    if toilet_at is not None:
        t0, t1 = (toilet_at, x1 - 0.05) if toilet_at > 10 else (x0 + 0.05, toilet_at)
        M.box("toilet", t0, t1, -LIN, -0.05, FLOOR, 3.0)

def under(M, ctype, x0, x1, bcs, dx=0.0):
    """Underfloor equipment as plain boxes and tanks (layout read off the line scan, simplified)."""
    M.box("black", x0, x1, -1.18, 1.18, ZB - 0.07, ZB)
    def eq(a, b, z0, m="equip", yw=1.16): M.box(m, a + dx, b + dx, -yw, yw, z0, ZB - 0.07)
    def tank(a, b, zc=0.66, r=0.16):
        for s in (-1, 1): M.prism("equip2", "x", s * 0.78, zc, r, a + dx, b + dx, n=6, rot=np.pi / 6)
    if ctype == "Tc":
        tank(6.4, 7.8); eq(8.8, 9.8, 0.45, "equip2"); eq(10.0, 12.8, 0.50); eq(13.1, 14.1, 0.58, "equip2")
    elif ctype == "M":
        eq(5.8, 7.0, 0.55, "equip2"); eq(7.2, 9.6, 0.42); eq(9.8, 11.6, 0.42, "equip2"); eq(12.0, 14.6, 0.48)
    elif ctype == "Mp":
        eq(5.6, 9.4, 0.46); eq(9.9, 11.4, 0.44, "equip2"); eq(11.6, 14.2, 0.50); tank(14.5, 15.6)
    else:
        tank(6.0, 7.4); eq(9.2, 11.8, 0.58, "equip2"); eq(12.2, 13.4, 0.64)
    for bc in bcs: bogie(M, bc, ctype in ("M", "Mp"))

def ac_unit(M, xc, z=3.50, L=4.06):
    """E235 roof air conditioner: about 4.1 m long, top at about 4.08 m (line scan), fan grilles on top, louvres on the sides."""
    a0, a1 = xc - L / 2, xc + L / 2
    b = [A(a0, -1.06, z), A(a1, -1.06, z), A(a1, 1.06, z), A(a0, 1.06, z)]
    t = [A(a0 + 0.10, -0.96, 4.08), A(a1 - 0.10, -0.96, 4.08), A(a1 - 0.10, 0.96, 4.08), A(a0 + 0.10, 0.96, 4.08)]
    M.ring_wall("ac", b, t); M.fan("ac", t)
    for xg in (a0 + 0.75, xc, a1 - 0.75):
        M.fan("grille", [A(xg + 0.34 * np.cos(a), 0.34 * np.sin(a), 4.085) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)])
    for s in (-1, 1):
        for k in range(6):
            g0 = a0 + 0.25 + k * 0.62
            M.quad("grille", A(g0, s * 1.045, 3.62), A(g0 + 0.50, s * 1.045, 3.62), A(g0 + 0.50, s * 0.985, 3.95), A(g0, s * 0.985, 3.95))

def roof(M, xc, cab=False, pantos=(), ends=(0.25, 19.75)):
    ac_unit(M, xc)
    for xv in (ends[0] + 2.4, ends[1] - 2.4):
        M.box("roof", xv - 0.40, xv + 0.40, -0.35, 0.35, 3.60, 3.68, faces="top")
    if cab:     # train radio antenna near the cab, a second small antenna further back (line scan)
        M.box("dark", 1.00, 1.30, -0.16, 0.16, 3.61, 3.65, faces="top")
        M.bar("dark", (1.15, 0.0, 3.65), (1.15, 0.0, 3.95), 0.05, 0.04)
        M.box("dark", 4.20, 4.45, -0.12, 0.12, 3.61, 3.75, faces="top")
    for k, px in enumerate(pantos): panto(M, px, raised=(k == 0))   # a second pantograph is carried folded down

# ---------------- cab front ----------------
NOSE = 0.39       # the frame colour wraps round the corner and back to here, where the plain stainless side starts
def xf(z): return float(np.interp(z, [0.97, 1.38, 2.20, 3.20, 3.70], [0.03, 0.0, 0.0, 0.03, 0.03]))   # upright above the windscreen
LIPX = 0.44      # the top of the frame is a flat lip, proud of the roof, running back to here (line scan: 0.44 m)
LIPZ = 3.45      # outline points of the face above this height form the lip
# outline of the face (R0), of the corner (R1) and of the body where the wrap ends (R2), as half widths
R0H = [(1.18, 0.97), (1.33, 1.01), (1.42, 1.12), (1.46, 1.32), (1.46, 2.20), (1.46, 3.29), (1.406, 3.49), (1.26, 3.636),
       (1.06, 3.69), (0.55, 3.70), (0.0, 3.70)]   # the frame stands a little proud of the roof, as in the line scan
R2H = [(1.30, 0.97), (1.36, 1.03), (1.43, 1.20), (1.475, 1.45), (1.475, 2.20), (1.475, 3.10), (1.43, 3.28), (1.30, 3.40),
       (1.00, 3.51), (0.55, 3.595), (0.0, 3.62)]
FT, FB = 0.12, 1.38           # frame width at the sides; bottom of the recessed inner panel (frame colour below it)
IT = 3.61                     # top of the inner panel
def inner_poly():
    """Recessed inner panel: rounded rectangle inside the frame, bigger radius at the top."""
    w = 1.46 - FT
    pts = []
    rt, rb = 0.30, 0.16
    for cx, cz, a0, r in ((w - rb, FB + rb, -90, rb), (w - rt, IT - rt, 0, rt), (-w + rt, IT - rt, 90, rt), (-w + rb, FB + rb, 180, rb)):
        for k in range(4):
            t = np.radians(a0 + 90 * k / 3)
            pts.append((cx + r * np.cos(t), cz + r * np.sin(t)))
    return pts
ZONES = [(3.27, IT + 0.01, "fblack"), (3.19, 3.27, "fgrey"), (2.22, 3.19, "cabgl"), (1.98, 2.22, "fblack"), (FB - 0.01, 1.98, "base")]
REC = 0.04       # how far the inner panel sits behind the frame

def build_cab(M, lights):
    F = lambda e=0.0: (lambda u, v: A(xf(v) + e, u, v))
    R0, R2 = loop(R0H), loop(R2H)
    P0 = [A(xf(z), y, z) for y, z in R0]
    # round the corner the frame wraps back to the body section, except at the top, where the face outline runs
    # straight back as a flat lip to LIPX and stops in a vertical step down to the roof
    lip = [z0 >= LIPZ for y0, z0 in R0]
    P1 = [A(xf(z0) + 0.05, y0, z0) if t else A(xf(z0) + 0.05, y0 + 0.65 * (y2 - y0), z0 + 0.65 * (z2 - z0))
          for t, (y0, z0), (y2, z2) in zip(lip, R0, R2)]
    P2 = [A(xf(z0) + 0.15, y0, z0) if t else A(xf(z0) + 0.15, y2, z2) for t, (y0, z0), (y2, z2) in zip(lip, R0, R2)]
    P3 = [A(LIPX, y0, z0) if t else A(NOSE, y2, z2) for t, (y0, z0), (y2, z2) in zip(lip, R0, R2)]
    n = len(P0)
    for i in range(n - 1):
        j = i + 1
        for Pa, Pb in ((P0, P1), (P1, P2), (P2, P3)):
            M.quad("frame", Pa[i], Pa[j], Pb[j], Pb[i])
    M.fan("dark", [P0[0], P0[-1], P3[-1], P3[0]])      # underside of the face
    # back of the lip: between the face outline and the roof, facing back along the car
    top0 = [(y, z) for y, z in R0H if z >= 3.28]
    top2 = [(y, z) for y, z in R2H if z >= 3.28]
    back = (top0 + [(-y, z) for y, z in top0[-2::-1]]           # face outline, right side over the top to the left
            + [(-y, z) for y, z in top2[:-1]] + top2[::-1])      # roof section, left back over the top to the right
    M.holes("frame", back, [], lambda u, v: A(LIPX, u, v))
    # frame: face outline with the inner panel cut out
    IP = inner_poly()
    M.holes("frame", R0[:-1], [IP], F())
    # walls of the recess
    IPz = insert_z(IP, [z for z0, z1, _ in ZONES for z in (z0, z1)])
    M.ring_wall("fblack", [F()(u, v) for u, v in IPz], [F(REC)(u, v) for u, v in IPz])
    for z0, z1, m in ZONES:
        piece = clipz(IP, z0, z1)
        if len(piece) < 3: continue
        mm = LIV["base"] if m == "base" else m
        M.holes(mm, piece, [], F(REC))
    # backing behind the windscreen is open (see-through into the cab); dark band behind the top black zone
    # lower panel dots: rows growing towards the bottom, then solid frame colour
    pitch = 0.058
    rows = [(1.82 - 0.054 * k, 0.010 + 0.0062 * k) for k in range(8)]
    wl = 1.46 - FT - 0.06
    for k, (zc, sz) in enumerate(rows):
        off = (k % 2) * pitch / 2
        for u in np.arange(-wl + off, wl - 0.01, pitch):
            M.fan("frame", [F(REC - 0.004)(uu, vv) for uu, vv in rect(u - sz / 2, u + sz / 2, zc - sz / 2, zc + sz / 2)])
    M.holes("frame", clipz(IP, None, 1.405), [], F(REC - 0.004))
    # lip along the bottom of the inner panel
    M.box("frame", xf(1.36) - 0.025, xf(1.36) + REC, -1.40, 1.40, 1.33, 1.38, faces="all")
    # headlamps (square LED units) and tail lamps in the black top zone, destination display between them
    fr = F(REC - 0.004)
    for sg in (-1, 1):
        M.fan("head" if lights == "head" else "headoff", [fr(uu, vv) for uu, vv in rect(sg * 0.92 - 0.065, sg * 0.92 + 0.065, 3.34, 3.46)])
        M.fan("tail" if lights == "tail" else "tailoff", [fr(uu, vv) for uu, vv in rect(sg * 1.07 - 0.03, sg * 1.07 + 0.03, 3.36, 3.44)])
    M.fan("lcd", [fr(uu, vv) for uu, vv in rect(-0.70, 0.70, 3.29, 3.53)])
    M.fan("dest", [F(REC - 0.008)(uu, vv) for uu, vv in rect(-0.62, 0.62, 3.33, 3.49)])
    # wipers, read off the J-10 photo (u = metres right of centre as you face the car; y = -u)
    e = REC - 0.012
    for (u0, v0), (u1, v1) in (((-0.61, 2.24), (0.25, 2.05)), ((-0.09, 2.27), (0.86, 2.05)), ((0.96, 2.05), (1.28, 2.71))):
        M.bar("dark", F(e)(-u0, v0), F(e)(-u1, v1), 0.03, 0.015)
    # under the face: black equipment, coupler with its draft gear, dark grey skirt
    M.box("black", 0.10, NOSE + 0.2, -1.25, 1.25, 0.72, 0.97)
    M.box("coupler", -0.20, 0.02, -0.15, 0.15, 0.76, 1.02)
    M.box("dark", 0.02, 0.40, -0.08, 0.08, 0.84, 0.94, faces="top")
    for sg in (-1, 1): M.box("dark", -0.08, 0.10, sg * 0.22, sg * 0.30, 0.78, 0.92)
    sk = [(-1.28, 0.68), (1.28, 0.68), (1.28, 0.40), (1.08, 0.19), (-1.08, 0.19), (-1.28, 0.40)]
    loft(M, "skirt", sk, lambda z: 0.20, lambda z: 0.29)
    for sg in (-1, 1):      # sides of the skirt sweep back to about 0.7 m behind the face
        side = [(0.20, 0.68), (0.70, 0.68), (0.70, 0.30), (0.40, 0.19), (0.20, 0.19)]
        M.extrude_xz("skirt", side, sg * 1.20, sg * 1.28)

def cab_interior(M, XP):
    M.quad("floor", A(0.10, -1.34, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(0.10, 1.34, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]):
        M.quad("ceiling", A(NOSE, y0, z0), A(XP, y0, z0), A(XP, y1, z1), A(NOSE, y1, z1))
    win, dr = rrect(-1.05, -0.25, 2.05, 2.75, 0.10), [(0.05, FLOOR), (0.75, FLOOR), (0.75, 2.95), (0.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v))
    M.fan("glass", [A(XP, u, v) for u, v in win])
    M.holes("lining", dr, [rrect(0.2, 0.6, 2.05, 2.75, 0.07)], lambda u, v: A(XP + 0.02, u, v))
    M.extrude_xz("desk", [(0.12, FLOOR), (0.80, FLOOR), (0.80, 2.05), (0.55, 2.20), (0.12, 2.12)], -1.25, 1.25)
    M.box("dark", 0.95, 1.30, -0.85, -0.45, FLOOR, 1.62, faces="top")
    M.box("seat", 1.24, 1.32, -0.85, -0.45, 1.62, 2.35)

# ---------------- cars ----------------
CAB_BODY, MID_E0, MID_E1 = 19.57, 0.25, 19.75
CAB_LEN, MID_LEN, GRN_LEN = 19.82, 20.0, 20.5
# door centres: from the line scan (cab car measured from the face, intermediate car symmetric about the middle)
D_CAB = [3.72, 7.37, 12.31, 17.25]
CREW = (1.78, 0.29)
D_MID = [2.59, 7.53, 12.47, 17.41]
BIGW = 2.00

def big(a, b): c = (a + b) / 2; return (c - BIGW / 2, c + BIGW / 2, None)

def bands_for(s, M, a, b):
    if LIV is LIVERIES["1000"]:
        for z0, z1, m in LOW_1000: side_strip(M, m, s, a, b, z0, z1, off=0.005)

def build_cab_car(lights, toilet=False):
    M = Mesh()
    d = D_CAB
    wins = {(NOSE, CREW[0] - CREW[1] - 0.05): [(0.44, 1.24, None, 2.45, 3.02)],
            (CREW[0] + CREW[1] + 0.05, d[0] - 0.70): [],
            (d[0] + 0.70, d[1] - 0.70): [(5.18, 5.88, None)],
            (d[1] + 0.70, d[2] - 0.70): [big(d[1], d[2])],
            (d[2] + 0.70, d[3] - 0.70): [big(d[2], d[3])],
            (d[3] + 0.70, CAB_BODY): [(CAB_BODY - 0.93, CAB_BODY - 0.23, None)]}
    for s in (-1, 1):
        door(M, s, CREW[0], half=CREW[1], single=True, painted=False, wins=[(CREW[0] - 0.18, CREW[0] + 0.18)], opens=False)   # crew door
        for dd in d: door(M, s, dd)
        for (a, b), w in sorted(wins.items()):
            panel(M, s, a, b, w)
            if a > CREW[0]: bands_for(s, M, a, b)
        if LIV is LIVERIES["1000"]: cant_1000(M, s, NOSE, CAB_BODY)
        side_extras(M, s, 9.84)
    roof_strip(M, NOSE, CAB_BODY)
    underpan(M, NOSE, CAB_BODY)
    end_wall(M, CAB_BODY, 1)
    mw = dict(sorted(wins.items())[2:])
    interior(M, 2.12, CAB_BODY - 0.02, d, mw, gang0=False, toilet_at=(CAB_BODY - 1.6) if toilet else None)
    build_cab(M, lights)
    cab_interior(M, 2.10)
    under(M, "Tc", 0.5, CAB_BODY - 0.15, (2.95, 16.70), dx=-0.2)
    roof(M, 10.65, cab=True, ends=(NOSE, CAB_BODY))
    return M

def build_mid(ctype, pantos=(), toilet=False):
    M = Mesh()
    d = D_MID
    wins = {(MID_E0, d[0] - 0.70): [(MID_E0 + 0.23, MID_E0 + 0.93, None)],
            (d[0] + 0.70, d[1] - 0.70): [big(d[0], d[1])],
            (d[1] + 0.70, d[2] - 0.70): [big(d[1], d[2])],
            (d[2] + 0.70, d[3] - 0.70): [big(d[2], d[3])],
            (d[3] + 0.70, MID_E1): [(MID_E1 - 0.93, MID_E1 - 0.23, None)]}
    for s in (-1, 1):
        for dd in d: door(M, s, dd)
        for (a, b), w in sorted(wins.items()):
            panel(M, s, a, b, w); bands_for(s, M, a, b)
        if LIV is LIVERIES["1000"]: cant_1000(M, s, MID_E0, MID_E1)
        side_extras(M, s, 10.0)
    roof_strip(M, MID_E0, MID_E1)
    underpan(M, MID_E0, MID_E1)
    end_wall(M, MID_E1, 1); end_wall(M, MID_E0, -1)
    interior(M, MID_E0 + 0.02, MID_E1 - 0.02, d, wins, toilet_at=(MID_E1 - 1.6) if toilet else None)
    under(M, ctype, 0.4, 19.6, (3.1, 16.9))
    roof(M, 10.85, pantos=pantos)
    return M

# Green car (SaRo, bilevel), 20.0 m body: tall roof, lowered floor between the bogies, single doors near each end
GH = [(1.475, 3.40), (1.43, 3.62), (1.30, 3.82), (1.00, 3.98), (0.55, 4.05), (0.0, 4.07)]
GTOP = [(-y, z) for y, z in GH] + [(y, z) for y, z in reversed(GH[:-1])]
GE0, GE1 = 0.25, 20.25
XL0, XL1 = 4.85, 15.65

def build_green(mirror=False, toilet=False):
    M = Mesh()
    dA, dB = 4.22, 16.28
    ends_w = [(1.58, 2.46), (2.54, 3.41)]; ends_w2 = [(17.09, 17.96), (18.04, 18.91)]
    upper = [(5.92 + 1.95 * k, 5.92 + 1.95 * k + 1.72) for k in range(5)]
    lower = [(5.92 + 1.95 * k, 5.92 + 1.95 * k + 1.72) for k in range(5)]
    LO, UP = (1.13, 1.95), (2.76, 3.28)
    for s in (-1, 1):
        y = s * FLAT
        f = lambda u, v, y=y: A(u, y, v)
        for a, b, ws in ((GE0, dA - 0.53, ends_w), (dB + 0.53, GE1, ends_w2)):
            side_strip(M, "stain", s, a, b, ZB, ZS)
            holes = [rrect(w0, w1, WIN[0], WIN[1], WR) for w0, w1 in ws]
            M.holes("stain", [(a, ZS), (b, ZS), (b, 3.40), (a, 3.40)], holes, f)
            for h in holes:
                M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.02), v) for u, v in h])
            for z0, z1, m in LOW_1000 + [(3.12, 3.27, "cream"), (3.27, 3.39, "blue")]:
                side_strip(M, m, s, a, b, z0, z1, off=0.005)
        for dd in (dA, dB):
            door(M, s, dd, half=0.48, single=True, z1=3.03, slide=1 if dd < 10 else -1)   # leaf slides towards the middle of the car
            M.quad("stain", A(dd - 0.53, y, ZT), A(dd + 0.53, y, ZT), A(dd + 0.53, y, 3.40), A(dd - 0.53, y, 3.40))
        a, b = dA + 0.53, dB - 0.53
        hl = [rrect(w0, w1, LO[0], LO[1], 0.12) for w0, w1 in lower] + [rrect(w0, w1, UP[0], UP[1], 0.12) for w0, w1 in upper]
        outline = [(a, ZB), (XL0, ZB), (XL0 + 0.35, 0.49), (XL1 - 0.35, 0.49), (XL1, ZB), (b, ZB), (b, 3.40), (a, 3.40)]
        M.holes("stain", outline, hl, f)
        for h in hl:
            M.ring_wall("reveal", [f(u, v) for u, v in h], [A(u, s * LIN, v) for u, v in h]); M.fan("glass", [A(u, s * (FLAT - 0.02), v) for u, v in h])
        yo = s * (FLAT + 0.005)
        for z0, z1, m in ((2.06, 2.21, "blue"), (2.21, 2.47, "cream"), (2.47, 2.59, "blue")):
            M.quad(m, A(a, yo, z0), A(b, yo, z0), A(b, yo, z1), A(a, yo, z1))
        side_extras(M, s, 2.9 if s > 0 else 17.6)
    M.quad("dark", A(GE0, -1.30, ZB), A(XL0, -1.30, ZB), A(XL0, 1.30, ZB), A(GE0, 1.30, ZB))
    M.quad("dark", A(XL1, -1.30, ZB), A(GE1, -1.30, ZB), A(GE1, 1.30, ZB), A(XL1, 1.30, ZB))
    M.quad("dark", A(XL0 + 0.35, -FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49), A(XL1 - 0.35, FLAT, 0.49), A(XL0 + 0.35, FLAT, 0.49))
    M.quad("stain", A(XL0, -FLAT, ZB), A(XL0, FLAT, ZB), A(XL0 + 0.35, FLAT, 0.49), A(XL0 + 0.35, -FLAT, 0.49))
    M.quad("stain", A(XL1, -FLAT, ZB), A(XL1, FLAT, ZB), A(XL1 - 0.35, FLAT, 0.49), A(XL1 - 0.35, -FLAT, 0.49))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("roof" if min(z0, z1) >= 3.6 else "stain", A(GE0, y0, z0), A(GE1, y0, z0), A(GE1, y1, z1), A(GE0, y1, z1))
    gprof = [(-1.30, ZB), (-1.36, 1.03), (-1.43, 1.20), (-1.475, ZS)] + GTOP + [(1.475, ZS), (1.43, 1.20), (1.36, 1.03), (1.30, ZB)]
    end_wall(M, GE0, -1, prof=gprof); end_wall(M, GE1, 1, prof=gprof)
    for xa_, xb_ in ((0.6, 2.0), (18.5, 19.9)):
        M.box("ac", xa_, xb_, -0.85, 0.85, 4.05, 4.20, faces="top")
        M.quad("grille", A(xa_ + 0.1, -0.7, 4.205), A(xb_ - 0.1, -0.7, 4.205), A(xb_ - 0.1, 0.7, 4.205), A(xa_ + 0.1, 0.7, 4.205))
    # interior: two decks in the middle, single deck over the bogies, red aisle carpet, 2+2 seats with grey backs
    LF, UF = 0.62, 2.30
    M.quad("floor", A(XL0 + 0.35, -1.34, LF), A(XL1 - 0.35, -1.34, LF), A(XL1 - 0.35, 1.34, LF), A(XL0 + 0.35, 1.34, LF))
    M.box("floor", XL0 + 0.6, XL1 - 0.6, -LIN, LIN, UF - 0.12, UF)
    for xa_, xb_ in ((GE0, XL0 + 0.35), (XL1 - 0.35, GE1)):
        M.quad("floor", A(xa_, -1.34, FLOOR), A(xb_, -1.34, FLOOR), A(xb_, 1.34, FLOOR), A(xa_, 1.34, FLOOR))
    for fl, xa_, xb_ in ((LF + 0.003, XL0 + 0.35, XL1 - 0.35), (UF + 0.003, XL0 + 0.6, XL1 - 0.6)):
        M.quad("carpet", A(xa_, -0.30, fl), A(xb_, -0.30, fl), A(xb_, 0.30, fl), A(xa_, 0.30, fl))
    for (y0, z0), (y1, z1) in zip(GTOP, GTOP[1:]):
        M.quad("ceiling", A(GE0, y0 * 0.95, z0 - 0.08), A(GE1, y0 * 0.95, z0 - 0.08), A(GE1, y1 * 0.95, z1 - 0.08), A(GE0, y1 * 0.95, z1 - 0.08))
    for s in (-1, 1):
        y = s * LIN
        M.holes("lining", [(GE0, FLOOR), (XL0, FLOOR), (XL0 + 0.35, LF), (XL1 - 0.35, LF), (XL1, FLOOR), (GE1, FLOOR), (GE1, 3.35), (GE0, 3.35)],
                [rrect(w0, w1, WIN[0], WIN[1], WR) for w0, w1 in ends_w + ends_w2] + hl + [rect(dd - 0.48, dd + 0.48, FLOOR + 0.01, 2.95) for dd in (dA, dB)],
                lambda u, v, y=y: A(u, y, v))
        rows = [(x, LF) for x in np.arange(XL0 + 0.75, XL1 - 1.2, 0.97)] + [(x, UF) for x in np.arange(XL0 + 0.85, XL1 - 1.1, 0.97)] + \
               [(x, FLOOR) for x in list(np.arange(GE0 + 0.9, dA - 0.7, 0.97)) + list(np.arange(dB + 0.75, GE1 - 0.5, 0.97))]
        for x, fl in rows:
            M.box("gseat", x, x + 0.50, s * 0.32, s * 1.26, fl + 0.10, fl + 0.44, faces="top")
            M.box("gback", x + 0.48, x + 0.60, s * 0.32, s * 1.26, fl + 0.44, fl + 1.12, faces="top")
    for zc in (UF - 0.14, 3.90):
        for s in (-1, 1):
            M.quad("lightstrip", A(XL0 + 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.3, zc - 0.01), A(XL1 - 0.6, s * 0.45, zc - 0.01), A(XL0 + 0.6, s * 0.45, zc - 0.01))
    if toilet:
        M.box("toilet", 18.7, GE1 - 0.05, -LIN, -0.05, FLOOR, 3.2)
    M.box("black", 0.6, XL0, -1.18, 1.18, ZB - 0.07, ZB); M.box("black", XL1, 19.9, -1.18, 1.18, ZB - 0.07, ZB)
    M.box("equip", 0.9, 1.9, -1.1, 1.1, 0.62, ZB - 0.07); M.box("equip2", 18.6, 19.6, -1.1, 1.1, 0.62, ZB - 0.07)
    for bc in (3.25, 17.25): bogie(M, bc, False)
    if mirror:
        M.mapped(lambda p: A(GRN_LEN - p[0], -p[1], p[2]))
    return M

# ---------------- formations ----------------
# E235-0, set Mitsu B31 (ex Tou 31, SaHa E235-4634 taken out), car 1 KuHa E235 leading. Which end faces Chiba is not
# confirmed, so car 1 is simply shown leading. Car 5 (MoHa E235) carries two pantographs, the second folded down.
FORM_0 = [
    ("car01_kuha_e235", lambda: build_cab_car("head"), False, CAB_LEN),
    ("car02_moha_e235", lambda: build_mid("M", (3.4,)), False, MID_LEN),
    ("car03_moha_e234", lambda: build_mid("Mp"), False, MID_LEN),
    ("car04_saha_e234", lambda: build_mid("T"), False, MID_LEN),
    ("car05_moha_e235", lambda: build_mid("M", (3.4, 16.6)), False, MID_LEN),
    ("car06_moha_e234", lambda: build_mid("Mp"), False, MID_LEN),
    ("car07_saha_e235", lambda: build_mid("T"), False, MID_LEN),
    ("car08_moha_e235", lambda: build_mid("M", (3.4,)), False, MID_LEN),
    ("car09_moha_e234", lambda: build_mid("Mp"), False, MID_LEN),
    ("car10_kuha_e234", lambda: build_cab_car("tail"), True, CAB_LEN),
]
# E235-1000: 4-car add-on set (J) leading on the Tokyo side, then the 11-car base set (F) with car 1 at the Kurihama end.
# The add-on set's car +1 meets car 11 cab to cab; gap is the extra space in front of a car, so car 11 carries the 0.4 m.
FORM_1000 = [
    ("car_p4_kuha_e235_1100", lambda: build_cab_car("head"), False, CAB_LEN, 0.0),
    ("car_p3_moha_e235_1100", lambda: build_mid("M", (3.4, 16.6)), False, MID_LEN, 0.0),
    ("car_p2_moha_e234_1100", lambda: build_mid("Mp"), False, MID_LEN, 0.0),
    ("car_p1_kuha_e234_1100", lambda: build_cab_car("off", toilet=True), True, CAB_LEN, 0.0),
    ("car11_kuha_e235_1000", lambda: build_cab_car("off"), False, CAB_LEN, 0.4),
    ("car10_moha_e235_1000", lambda: build_mid("M", (3.4,)), False, MID_LEN, 0.0),
    ("car09_moha_e234_1000", lambda: build_mid("Mp"), False, MID_LEN, 0.0),
    ("car08_saha_e235_1000", lambda: build_mid("T"), False, MID_LEN, 0.0),
    ("car07_moha_e235_1200", lambda: build_mid("M", (3.4,)), False, MID_LEN, 0.0),
    ("car06_moha_e234_1200", lambda: build_mid("Mp", (), True), False, MID_LEN, 0.0),
    ("car05_saro_e235_1000", lambda: build_green(False, True), False, GRN_LEN, 0.0),
    ("car04_saro_e234_1000", lambda: build_green(True, False), False, GRN_LEN, 0.0),
    ("car03_moha_e235_1300", lambda: build_mid("M", (3.4, 16.6)), False, MID_LEN, 0.0),
    ("car02_moha_e234_1300", lambda: build_mid("Mp"), False, MID_LEN, 0.0),
    ("car01_kuha_e234_1000", lambda: build_cab_car("tail", toilet=True), True, CAB_LEN, 0.0),
]

if __name__ == "__main__":
    key, OUT = sys.argv[1], sys.argv[2]
    MONO = len(sys.argv) > 3 and sys.argv[3] == "mono"   # "mono": plain base train with grey stripe guides
    set_livery(key)
    form = FORM_0 if key == "0" else FORM_1000
    man = []
    for row in form:
        name, fn, flip, ln = row[:4]; gap = row[4] if len(row) > 4 else 0.0
        n = write_glb(fn(), f"{OUT}/{name}.glb", name, generator=f"JP Trains low poly builder (E235-{key}{' base, grey stripe guides' if MONO else ''})")
        if MONO: mono_rename(f"{OUT}/{name}.glb")
        man.append(dict(file=name, flip=flip, gap=gap, length=ln)); print(name, n, "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
