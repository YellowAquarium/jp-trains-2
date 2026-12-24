"""Cab shell of the E231 suburban and commuter family: a thin rim of even width round the black glass, one soft curve at the
top corners, and a smooth domed roof behind the rim. Shared shape; lamps, displays and stripes belong to each set.

Measured from the user's photo of an E231-1000 (set U523, camera fitted) and checked on two model railway photos.

In a set's build_cab(M, ...):
    import e231_shell as S
    S.shell(M, stripes)                 # rim, corners, dome, front plate with the openings for the glass and the lamp band
    S.skirt(M)
Openings: S.GL (glass, at S.xf(z) + S.GLASS_IN) and S.LB (lamp band). Pass lamp_band=None, or another outline, where a set differs.
Before writing the car, narrow the cab with S.taper: M.mapped(lambda p: A(p[0], p[1] * S.taper(p[0]), p[2])).
stripes: [(z0, z1, material), ...] that run round the corners. shell_mat, roof_mat: material names (add them to MAT).
The body behind starts at x = S.XN with lowpoly_kit's normal section, so side panels and roof_strip join it without a gap."""
import numpy as np
from lowpoly_kit import A, HALF, clipz

XN = 0.515                   # the shell ends here: the grey roof, the green band above the windows and the normal body all begin on this line
GLASS_IN = 0.018             # the glass sits this far behind the front plate
RIM = 0.058                  # width of the rim round the glass
LIP = 0.035                  # radius of the rim's rounded front edge
RIM_BACK = 0.135             # at the top, the roof colour starts this far behind the front edge
SEAM = {0: 1.0, 1: 0.985, 2: 0.90, 3: 0.77, 4: 0.62, 5: 0.47, 6: 0.37}      # round the corner that line runs back to XN: share of the way, for each point of TOP from the side up (photo)
KINKS = (1.06, 1.82)         # heights where the front bends
def xf(z): return (1.06 - z) * 0.50 if z < 1.06 else 0.0 if z < 1.82 else (z - 1.82) * 0.085
def taper(x): return 0.95 + 0.05 * float(np.clip(x / 1.43, 0, 1))

# front outline (half, from the bottom up) and the body point each one runs back to
LOW = [((1.34, 0.93), (1.37, 0.93)), ((1.38, 1.30), (1.42, 1.30)), ((1.40, 1.55), (1.475, 1.55))]
TOP = [((1.400, 3.100), (1.475, 3.100)), ((1.389, 3.180), (1.451, 3.190)), ((1.355, 3.246), (1.435, 3.250)), ((1.300, 3.296), (1.365, 3.310)), ((1.216, 3.336), (1.300, 3.365)), ((1.100, 3.370), (1.150, 3.415)),
       ((0.920, 3.402), (1.000, 3.465)), ((0.550, 3.440), (0.550, 3.550)), ((0.280, 3.456), (0.275, 3.5625)), ((0.0, 3.461), (0.0, 3.575))]
def _split(P, zs):
    """extra points where a straight part crosses one of the heights zs"""
    out = [P[0]]
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        for z in sorted(zs):
            if a0[1] + 1e-6 < z < a1[1] - 1e-6: f = (z - a0[1]) / (a1[1] - a0[1]); out.append(((a0[0] + (a1[0] - a0[0]) * f, z), (b0[0] + (b1[0] - b0[0]) * f, b0[1] + (b1[1] - b0[1]) * f)))
        out.append((a1, b1))
    return out
def _glass():
    """the glass outline: the front outline moved in by RIM at the top and sides, rounded lower corners"""
    T = np.array([p for p, _ in TOP]); d = np.gradient(T, axis=0); n = np.c_[-d[:, 1], d[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; n[0] = (-1, 0); n[-1] = (0, -1); q = T + n * RIM
    y, z, r = q[0, 0], 1.83, 0.20; low = [(y - r + r * np.cos(a), z + r + r * np.sin(a)) for a in np.radians([-90, -67, -45, -22, 0])]; h = low + [tuple(p) for p in q]
    return h + [(-a, b) for a, b in h[:-1][::-1]]          # anticlockwise from the lower right corner
GL = [(float(a), float(b)) for a, b in _glass()]
def rounded(y0, y1, z0, z1, r, n=3):
    out = []
    for cy, cz, a0 in ((y1 - r, z0 + r, -90), (y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180)): out += [(cy + r * np.cos(np.radians(a0 + 90 * k / n)), cz + r * np.sin(np.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out
LB = rounded(-1.33, 1.33, 1.13, 1.365, 0.08)

def shell(M, stripes=(), glass=GL, lamp_band=LB, shell_mat="shell", roof_mat="roof", notch=0.40):
    """rim, corners and dome, then the front plate with its openings. notch: half width of the black cut-out for the coupler."""
    zs = set(KINKS) | {z for a, b, _ in stripes for z in (a, b)}; H = _split(LOW + TOP, zs); n = len(H); up = n - len(TOP) + 1       # from this point on the body behind is roof
    F = np.array([a for a, _ in H]); B = np.array([b for _, b in H]); D = np.linalg.norm(B - F, axis=1); dr = (B - F) / D[:, None]; x0 = np.array([xf(z) for z in F[:, 1]]); L = np.minimum(LIP, 0.6 * D); dep = XN - x0
    t1, t2 = np.radians(35), np.radians(68); R = [(x0, 0 * D), (x0 + LIP * (1 - np.cos(t1)), L * np.sin(t1)), (x0 + LIP * (1 - np.cos(t2)), L * np.sin(t2))]; xs, rs = R[-1]
    u3 = (RIM_BACK - (xs - x0)) / (XN - xs)
    for j, u in SEAM.items(): u3[n - len(TOP) + j] = max(u, u3[n - len(TOP) + j]) if u < 1 else u3[n - len(TOP) + j]
    for u in (u3, u3 + (1 - u3) * 0.5, np.ones(n)): R.append((xs + (XN - xs) * u, rs + (D - rs) * (1 - (1 - u) ** 2)))
    band = lambda z: next((m for a, b, m in stripes if a < z < b), None)      # the stripes are part of the shell's surface, not a layer on top, so they can't flicker from far away
    pt = lambda k, i, s, o=(0, 0): A(R[k][0][i] + o[0], s * (F[i, 0] + dr[i, 0] * R[k][1][i] + o[1]), F[i, 1] + dr[i, 1] * R[k][1][i])
    for s in (-1, 1):
        for k in range(len(R) - 1):
            for i in range(n - 1): M.quad(roof_mat if k >= 3 and i >= up else band((F[i, 1] + F[i + 1, 1]) / 2) or shell_mat, pt(k, i, s), pt(k, i + 1, s), pt(k + 1, i + 1, s), pt(k + 1, i, s))
    # front plate
    half = [tuple(p) for p in F]; outline = [(-y, z) for y, z in half] + half[::-1][1:]
    face = lambda u, v: A(xf(v), u, v); N = [(notch, 0.93), (notch, 1.00), (notch - 0.04, 1.03), (-notch + 0.04, 1.03), (-notch, 1.00), (-notch, 0.93)]
    def clip(P, a, b):
        out = []
        for p in clipz(P, a, b):
            if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-9: out.append(p)
        if len(out) > 1 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-9: out.pop()
        return out
    Z = [None] + sorted({1.06, 1.82} | {z for a, b, _ in stripes for z in (a, b)}) + [None]; H = [glass] + ([lamp_band] if lamp_band else [])
    for a, b in zip(Z, Z[1:]):
        lo, hi = -9 if a is None else a, 9 if b is None else b; hs = [h for h in H if lo < min(v for _, v in h) and max(v for _, v in h) < hi]; H = [h for h in H if h not in hs]
        M.holes(band((max(lo, 0.9) + min(hi, 3.4)) / 2) or shell_mat, clip(outline + N, a, b), hs, face)
    assert not H, "a stripe edge crosses the glass or the lamp band"
    for (y0, z0), (y1, z1) in zip(N, N[1:]): M.quad("black", A(xf(z0), y0, z0), A(xf(z1), y1, z1), A(0.30, y1, z1), A(0.30, y0, z0))
    M.ring_wall("black", [face(u, v) for u, v in glass], [A(xf(v) + GLASS_IN, u, v) for u, v in glass])
    M.holes(shell_mat, [(-1.37, 0.93), (1.37, 0.93), (1.42, 1.30), (1.30, 1.05), (-1.30, 1.05), (-1.42, 1.30)], [], lambda u, v: A(XN, u, v))

def skirt(M, mat="white", top=0.61, vee=(0.74, 0.38, 0.29), bottom=0.14):
    """White plate with a deep V cut out of its top edge, slightly pointed in plan, with a strut up to the body on each side."""
    a, b, zv = vee; x = lambda y, d=0.0: 0.01 + 0.075 * abs(y) + d
    for s in (-1, 1):
        P = [(0, zv), (b, zv), (a, top), (1.24, top), (1.24, 0.36), (1.03, bottom), (0, bottom)]; O = [(p[0], p[1]) for p in P]
        M.holes(mat, O, [], lambda u, v: A(x(u), s * u, v))
        Q = [(1.24, top), (1.24, 0.36), (1.03, bottom)]; W = [(1.36, top - 0.10), (1.36, 0.36), (1.16, bottom)]        # the wings run back and get lower
        M.quad(mat, A(x(1.24), s * 1.24, top), A(x(1.24), s * 1.24, 0.36), A(0.24, s * 1.36, 0.36), A(0.24, s * 1.36, top)); M.quad(mat, A(x(1.24), s * 1.24, 0.36), A(x(1.03), s * 1.03, bottom), A(0.24, s * 1.16, bottom), A(0.24, s * 1.36, 0.36))
        M.quad(mat, A(0.24, s * 1.36, top), A(0.24, s * 1.36, 0.36), A(0.80, s * 1.36, 0.36), A(0.80, s * 1.36, 0.50)); M.quad(mat, A(0.24, s * 1.36, 0.36), A(0.24, s * 1.16, bottom), A(0.80, s * 1.16, bottom), A(0.80, s * 1.36, 0.36))
        M.quad(mat, A(0.24, s * 1.36, top), A(0.80, s * 1.36, 0.50), A(0.80, s * 1.24, 0.50), A(0.24, s * 1.24, top)); M.box(mat, 0.62, 0.70, s * 1.26, s * 1.33, 0.48, 1.00, faces="sides")

MATS = {"shell": dict(c=(196, 200, 206), metal=0.0, rough=0.42)}      # painted silver, as the sides
