"""Body of a JR East double-deck Green car: one side wall from the foot to the shoulder along the whole car, glass that curves with it,
a wheel cut-out at each bogie, the raised roof over the middle and low roofs at the ends for the air conditioners.

The default numbers are those of the E231-1000's Green cars. Other sets give their own where they differ.

In a set's generator:
    import double_deck as DD
    B = DD.Body(half=[...lower side as the ordinary cars...], doors=(4.19, 15.80), door_half=0.43, bands_end=[...], bands_mid=[...], ...)
    B.sides(M); B.under(M); B.roof(M); B.lining(M); B.dampers(M)
The set still draws its own doors (lowpoly_kit.door), end walls (B.prof as the outline), interiors, bogies and roof units.
M is the lowpoly_kit Mesh; x runs along the car, y across it, z up from the rail, in metres."""
import numpy as np
def A(*p): return np.array(p, float)
MATS = {"foot": dict(c=(70, 72, 77), metal=0.0, rough=0.7), "sill": dict(c=(150, 153, 158), metal=0.0, rough=0.5), "damper": dict(c=(122, 125, 130), metal=0.0, rough=0.6),
        "sidelamp": dict(c=(150, 30, 28), metal=0.0, rough=0.35), "collar": dict(c=(206, 208, 212), metal=0.0, rough=0.5), "inner": dict(c=(234, 232, 224), metal=0.0, rough=0.65)}

LOWER = [(1.17, 0.13), (1.225, 0.15), (1.285, 0.21), (1.325, 0.30), (1.345, 0.40)]                                              # rounded foot of the lower deck, below the ordinary car's side
SHOULDER = [(1.475, 3.10), (1.463, 3.18), (1.436, 3.26), (1.392, 3.34), (1.328, 3.415), (1.235, 3.48), (1.12, 3.525)]          # from the straight side up to the edge of the grey roof
CROWN = [(1.12, 3.525), (1.02, 3.68), (0.88, 3.80), (0.69, 3.90), (0.47, 3.98), (0.24, 4.025), (0.0, 4.04)]                    # raised roof over the middle
ARCH = [(4.20, 0.93), (4.35, 0.895), (4.47, 0.815), (4.565, 0.67), (4.64, 0.48), (4.695, 0.30), (4.735, 0.13)]                 # wheel cut-out, for a bogie at x = 3.1

def rounded(x0, x1, z0, z1, r=0.13, seg=3):
    """window outline with rounded corners, anticlockwise"""
    out = []
    for cx, cz, a in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)): out += [(cx + r * np.cos(t), cz + r * np.sin(t)) for t in np.radians(a + 90 * np.arange(seg + 1) / seg)]
    return out

class Body:
    def __init__(s, half, doors, door_half, bogies=(3.1, 16.9), ends=(0.15, 19.85), jamb=0.05, bands_end=(), bands_mid=(), windows_end=(), windows_mid=(), plates=(), plate_w=0.24, plate_band=(2.99, 3.18),
                 lower=LOWER, shoulder=SHOULDER, crown=CROWN, arch=ARCH, foot_top=0.38, roof_mid=(3.70, 16.28), wall="stain", roof="roof", door_top=3.10, middle=None):
        """half: the ordinary car's side from its lower edge up, [(y, z), ...], up to the first point of the shoulder.
        bands: [(z0, z1, material)], stripes as part of the wall's own surface. windows: [(x0, x1, z0, z1)], also as {-1: [...], 1: [...]}: look at both sides, they often differ. plates: x of the plates that interrupt the band plate_band, plate_w wide, or (x, width); {-1: [...], 1: [...]} when the two sides differ.
        door_top: the set's door function draws the doorways up to this height; the wall above it is drawn here.
        middle: the lower side between the doorways, [(y, z), ...] from the lower deck up to where it meets half again, when it is flatter than at the car's ends."""
        s.half = [p for p in half if p[1] < shoulder[0][1] - 1e-6]; s.sec = [p for p in lower if p[1] < s.half[0][1] - 1e-6] + s.half + list(shoulder); s.zb = s.half[0][1]; s.yb = s.half[0][0]; s.mz = ()
        if middle:                                             # both sides get the same levels, so that they can meet point for point
            y_, z_ = np.array(s.sec).T; my, mz = np.array([p for p in lower if p[1] < middle[0][1] - 1e-6] + list(middle) + [p for p in s.sec if p[1] > middle[-1][1] + 1e-6]).T; al = sorted({round(float(v), 5) for v in [*z_, *mz]}); s.sec = [(float(np.interp(v, z_, y_)), v) for v in al]; s.Ym = np.interp(al, mz, my); s.mz = (s.zb, middle[-1][1])
        s.Y, s.Z = np.array(s.sec).T; s.crown, s.ends, s.bogies, s.wall, s.roofm = list(crown), ends, bogies, wall, roof; s.door_top = door_top
        s.ways = [(d - door_half - jamb, d + door_half + jamb) for d in doors]; s.a, s.b = s.ways[0][1], s.ways[1][0]; s.bands_end, s.bands_mid = list(bands_end), list(bands_mid); s.we, s.wm = {k: list(windows_end[k] if isinstance(windows_end, dict) else windows_end) for k in (-1, 1)}, {k: list(windows_mid[k] if isinstance(windows_mid, dict) else windows_mid) for k in (-1, 1)}
        s.pb, s.foot_top, s.mid = plate_band, foot_top, roof_mid; s.plates = {k: [p if isinstance(p, tuple) else (p, plate_w) for p in (plates[k] if isinstance(plates, dict) else plates)] for k in (-1, 1)}
        s.arch = [[(x - 3.1 + bogies[0], z) for x, z in arch], [(bogies[1] + 3.1 - x, z) for x, z in arch]]
        s.cut = [float(np.interp(x if g > 0 else -x, [g * p[0] for p in P], [p[1] for p in P])) for x, P, g in ((s.a, s.arch[0], 1), (s.b, s.arch[1], -1))]        # heights where the cut-outs pass the doorways' edges
        t = np.diff(np.array(s.sec), axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[t[:, 1], -t[:, 0]]; m = np.r_[n[:1], (n[:-1] + n[1:]) / 2, n[-1:]]; s.N = m / np.linalg.norm(m, axis=1)[:, None]
        if s.mz: t = np.diff(np.c_[s.Ym, s.Z], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[t[:, 1], -t[:, 0]]; m = np.r_[n[:1], (n[:-1] + n[1:]) / 2, n[-1:]]; s.Nm = m / np.linalg.norm(m, axis=1)[:, None]
        s.prof = [(-y, z) for y, z in s.up()] + [(0.0, s.sec[-1][1] + 0.03)] + [(y, z) for y, z in s.up()[::-1]]
    def up(s): return [(y, z) for y, z in s.sec if z >= s.zb - 1e-6]
    def ends_half(s): return s.up() + [(0.0, s.sec[-1][1] + 0.03)]                       # section of the car ends, for roof parts: parts.ac_unit(M, x0, x1, B.ends_half(), ...)
    def crown_half(s): return s.up()[:-1] + s.crown
    def pt(s, x, z, side, inset=0.0):
        Y, N = (s.Ym, s.Nm) if s.mz and s.a - 1e-6 <= x <= s.b + 1e-6 else (s.Y, s.N); y = np.interp(z, s.Z, Y); ny, nz = np.interp(z, s.Z, N[:, 0]), np.interp(z, s.Z, N[:, 1]); return A(x, side * (y - inset * ny), z - inset * nz)

    # ---- a curved wall in level strips, so that every line across it follows the curve and nothing has to be cut from flat pieces
    @staticmethod
    def _span(poly, z):
        """the two x where a window outline crosses the height z"""
        X = []
        for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
            if abs(z1 - z0) < 1e-9:
                if abs(z - z0) < 1e-9: X += [x0, x1]
            elif min(z0, z1) - 1e-9 <= z <= max(z0, z1) + 1e-9: X.append(x0 + (x1 - x0) * (z - z0) / (z1 - z0))
        return min(X), max(X)
    def strips(s, M, mat, side, left, right, z0, z1, holes=(), inset=0.0, extra=()):
        """Wall between the lines left and right ([(x, z), ...] from the bottom up, or one x). mat: material, or a function of the height. holes: outlines."""
        L = [(left, z0), (left, z1)] if np.isscalar(left) else sorted(left, key=lambda p: p[1]); R = [(right, z0), (right, z1)] if np.isscalar(right) else sorted(right, key=lambda p: p[1])
        at = lambda C, z: float(np.interp(z, [p[1] for p in C], [p[0] for p in C])); lev = {round(float(z), 5) for z in [z0, z1, *s.Z, *extra, *[p[1] for p in L + R], *[z for h in holes for _, z in h]] if z0 - 1e-6 <= z <= z1 + 1e-6}
        lev = sorted(lev); mt = mat if callable(mat) else lambda z: mat; H = [(min(z for _, z in h), max(z for _, z in h), h) for h in holes]; rows = {}
        for z in lev: rows[z] = sorted({round(v, 5) for v in [at(L, z), at(R, z)] + [x for a, b, h in H if a - 1e-6 <= z <= b + 1e-6 for x in s._span(h, min(max(z, a), b))]})
        for za, zb in zip(lev, lev[1:]):
            zm = (za + zb) / 2; cut = sorted((s._span(h, za), s._span(h, zb)) for a, b, h in H if a < zm < b); lo, hi = [at(L, za)] + [v for c in cut for v in c[0]] + [at(R, za)], [at(L, zb)] + [v for c in cut for v in c[1]] + [at(R, zb)]
            for i in range(0, len(lo), 2):
                P = [lo[i]] + [x for x in rows[za] if lo[i] + 1e-4 < x < lo[i + 1] - 1e-4] + [lo[i + 1]]; Q = [hi[i]] + [x for x in rows[zb] if hi[i] + 1e-4 < x < hi[i + 1] - 1e-4] + [hi[i + 1]]; j = k = 0
                while j < len(P) - 1 or k < len(Q) - 1:
                    down = k == len(Q) - 1 or (j < len(P) - 1 and P[j + 1] <= Q[k + 1]); a, b = s.pt(P[j], za, side, inset), s.pt(Q[k], zb, side, inset)
                    if down: j += 1; c = s.pt(P[j], za, side, inset)
                    else: k += 1; c = s.pt(Q[k], zb, side, inset)
                    if np.linalg.norm(np.cross(b - a, c - a)) > 1e-7: M.tri(mt(zm), a, c, b)
    def window(s, M, side, w, deep=0.07, glass=0.02, r=0.13):
        """The pane, curved with the wall, and the reveal round it. Returns the outline."""
        h = rounded(*w, r=r); zs = [z for z in s.Z if w[2] + 1e-4 < z < w[3] - 1e-4]; L, R = [], []
        lev = sorted({round(z, 5) for _, z in h} | {round(z, 5) for z in zs}); sp = [s._span(h, min(max(z, w[2]), w[3])) for z in lev]
        for za, zb, a, b in zip(lev, lev[1:], sp, sp[1:]): M.quad("glass", s.pt(a[0], za, side, glass), s.pt(a[1], za, side, glass), s.pt(b[1], zb, side, glass), s.pt(b[0], zb, side, glass))
        ring = [(a[1], z) for z, a in zip(lev, sp)] + [(a[0], z) for z, a in list(zip(lev, sp))[::-1]]; M.ring_wall("reveal", [s.pt(x, z, side) for x, z in ring], [s.pt(x, z, side, deep) for x, z in ring]); return h

    def sides(s, M):
        """Everything of the outer side but the doorways."""
        top = s.Z[-1]
        def band(B): return lambda z: next((m for a, b, m in B if a < z < b), s.wall)
        edge = lambda B: [z for a, b, _ in B for z in (a, b)]; bare = [b for b in s.bands_end if not (b[0] < s.pb[1] and b[1] > s.pb[0])]
        for side in (-1, 1):
            hm = [s.window(M, side, w) for w in s.wm[side]]; s.strips(M, band(s.bands_mid), side, s.a, s.b, s.zb, top, hm, extra=edge(s.bands_mid))
            for (x0, x1), (w0, w1) in (((s.ends[0], s.ways[0][0]), s.ways[0]), ((s.ways[1][1], s.ends[1]), s.ways[1])):
                W = [w for w in s.we[side] if x0 < (w[0] + w[1]) / 2 < x1]; he = [s.window(M, side, w, r=0.11) for w in W]; zc = s.pb[0]; s.strips(M, band(s.bands_end), side, x0, x1, s.zb, zc, he, extra=edge(s.bands_end))
                cut = sorted(p for p in s.plates[side] if x0 < p[0] < x1); X = [x0] + [v for p, w in cut for v in (p - w / 2, p + w / 2)] + [x1]
                for i, (u, v) in enumerate(zip(X, X[1:])): s.strips(M, band(bare if i % 2 else s.bands_end), side, u, v, zc, top, extra=edge(s.bands_end))
                s.strips(M, band(s.bands_end), side, w0, w1, s.door_top, top, extra=edge(s.bands_end))                              # over the doorway
            if s.mz:                                           # closes the small step beside the doorways
                zs = [z for z in s.Z if s.mz[0] - 1e-6 <= z <= s.mz[1] + 1e-6]; f = lambda x, z: A(x, side * float(np.interp(z, s.Z, s.Y)), z)
                for x, g in ((s.a, 1), (s.b, -1)):
                    for z0, z1 in zip(zs, zs[1:]): M.quad(s.wall, f(x, z0), s.pt(x, z0, side), s.pt(x, z1, side), f(x, z1))
            # the deep part between the bogies: outer pieces under the doorways, then the middle
            La, Ra = s.arch; za, zb = s.cut; m = lambda z: "foot" if z < s.foot_top else s.wall
            s.strips(M, m, side, [p for p in La if p[1] > za + 1e-6][::-1] + [(s.a, za)], s.a, za, s.zb, extra=(s.foot_top,)); s.strips(M, m, side, s.b, [p for p in Ra if p[1] > zb + 1e-6][::-1] + [(s.b, zb)], zb, s.zb, extra=(s.foot_top,))
            s.strips(M, m, side, [(s.a, s.zb), (s.a, za)] + [p for p in La if p[1] < za - 1e-6], [(s.b, s.zb), (s.b, zb)] + [p for p in Ra if p[1] < zb - 1e-6], s.sec[0][1], s.zb, extra=(s.foot_top,))
    def under(s, M, mat="dark"):
        """Cut-out surfaces, the bottom, and the sheets under the car ends."""
        zlev = [z for z in s.Z if z <= s.zb + 1e-6] + [s.foot_top, *s.cut]        # the same points as the wall's edge, so that the two stay closed
        for P, xe in zip(s.arch, s.ends):
            C = sorted(set(P) | {(float(np.interp(z, [p[1] for p in P[::-1]], [p[0] for p in P[::-1]])), z) for z in zlev}, key=lambda p: -p[1])
            for (x0, z0), (x1, z1) in zip(C, C[1:]): M.quad(mat, s.pt(x0, z0, -1), s.pt(x0, z0, 1), s.pt(x1, z1, 1), s.pt(x1, z1, -1))
            x = P[0][0]; M.quad(mat, A(xe, -s.yb, s.zb), A(x, -s.yb, s.zb), A(x, s.yb, s.zb), A(xe, s.yb, s.zb))
        z = s.sec[0][1]; x0, x1 = s.arch[0][-1][0], s.arch[1][-1][0]; M.quad(mat, s.pt(x0, z, -1), s.pt(x1, z, -1), s.pt(x1, z, 1), s.pt(x0, z, 1))
    def roof(s, M, collar=((3.04, 3.72), (16.26, 16.97)), collar_w=0.985):
        """Low flat roofs at the ends, the raised roof between them with closed ends, and the plain covers between it and the air conditioners."""
        (yt, zt), e0, e1, (m0, m1) = s.sec[-1], *s.ends, s.mid
        for a, b in ((e0, m0), (m1, e1)):
            for k in (-1, 1): M.quad(s.roofm, A(a, k * yt, zt), A(b, k * yt, zt), A(b, 0, zt + 0.03), A(a, 0, zt + 0.03))
        C = [(-y, z) for y, z in s.crown] + [(y, z) for y, z in s.crown[::-1][1:]]
        for (y0, z0), (y1, z1) in zip(C, C[1:]): M.quad(s.roofm, A(m0, y0, z0), A(m1, y0, z0), A(m1, y1, z1), A(m0, y1, z1))
        for x in (m0, m1): M.fan("collar", [A(x, y, z) for y, z in C] )
        w = collar_w; zc = lambda y: float(np.interp(-abs(y), [-p[0] for p in s.crown], [p[1] for p in s.crown])); ys = [w] + [y for y, _ in s.crown if y < w - 0.03]; Q = [(w, zt - 0.03)] + [(y, zc(y) + 0.012) for y in ys]; Q = [(-y, z) for y, z in Q] + [(y, z) for y, z in Q[::-1][1:]]
        for a, b in collar:
            for (y0, z0), (y1, z1) in zip(Q, Q[1:]): M.quad("collar", A(a, y0, z0), A(b, y0, z0), A(b, y1, z1), A(a, y1, z1))
            for x in (a, b): M.fan("collar", [A(x, y, z) for y, z in Q])
    def lining(s, M, z0, z1=3.46, inset=0.07, mat="inner"):
        """Inner side of the double-deck part, following the outer wall, with the same windows, and the ceiling under the raised roof."""
        for side in (-1, 1): s.strips(M, mat, side, s.a, s.b, z0, z1, [rounded(*w) for w in s.wm[side]], inset=inset)
        p = s.pt(0, z1, 1, inset); C = [(p[1], p[2]), (0.95, 3.66), (0.80, 3.75), (0.45, 3.87), (0.0, 3.91)]; C = [(-y, z) for y, z in C] + [(y, z) for y, z in C[::-1][1:]]
        for (ya, za), (yb, zb) in zip(C, C[1:]): M.quad("ceiling", A(s.a, ya, za), A(s.b, ya, za), A(s.b, yb, zb), A(s.a, yb, zb))
    def sill(s, M, d, half, z0=0.925, z1=1.07, out=0.035):
        """Step under a door, standing out a little from the side."""
        y = float(np.interp(z1, s.Z, s.Y))
        for k in (-1, 1): M.box("sill", d - half, d + half, k * (y - 0.06), k * (y + out), z0, z1)
    def dampers(s, M, y=1.15, z=0.44):
        """Yaw dampers: from each bogie frame to a bracket under the body, on the side towards the middle of the car."""
        for bc, g in zip(s.bogies, (1, -1)):
            for k in (-1, 1):
                M.prism("damper", "x", k * y, z, 0.042, bc, bc + g * 0.70, n=8); M.box("dark", bc - 0.05, bc + 0.05, k * 0.98, k * (y + 0.05), z - 0.07, 0.62)
                M.box("dark", bc + g * 0.66, bc + g * 0.80, k * (y - 0.06), k * (y + 0.06), z - 0.07, 0.95)
    def end_boxes(s, M, sides=(-1, 1), z=3.22, y=0.86):
        """The small hooded vents high on the end walls."""
        for xe, g in zip(s.ends, (-1, 1)):
            for k in sides:
                P = [(0, z - 0.09), (0.10, z - 0.09), (0.10, z - 0.02), (0.02, z + 0.09), (0, z + 0.09)]; R = [[A(xe + g * u, k * (y + v), w) for u, w in P] for v in (-0.10, 0.10)]; M.ring_wall("sill", *R); [M.fan("sill", q) for q in R]
