"""The E531's cab: a flat front with a slightly curved black panel, a white frame that rounds softly into the side walls and the roof,
blue corners on the white band and a stainless foot. Measured on the user's references: the side view of KuHa E531-5 (profile), the
front drawing and the head-on photo of set K425 (panel, windscreen, lamps, band, skirt)."""
import numpy as np
from shapely.geometry import Polygon, box as sbox
import shapely
import soft_cab, skirts as T
from lowpoly_kit import A, HALF, rect, rrect, FLOOR, CEIL_LOOP, XSECT, WIN_R, ZB
XW = 0.485                                          # the white frame ends here; the stainless body starts
BLUE = (1.42, 1.82)
EDGE = [(1.31, ZB), (1.33, 1.05), (1.35, 1.166), (1.367, 1.30), (1.374, 1.42), (1.374, 1.82), (1.374, 2.12), (1.374, 2.40), (1.374, 2.68), (1.374, 2.96), (1.374, 3.115), (1.374, 3.235),
        (1.366, 3.310), (1.345, 3.365), (1.305, 3.405), (1.24, 3.435), (1.10, 3.460), (.82, 3.492), (.42, 3.520), (0, 3.530)]
MIDDLE = [(ZB, .075), (1.05, .058), (1.166, .043), (1.20, .030), (1.42, 0), (1.82, 0), (2.12, .003), (2.64, .017), (3.07, .050), (3.36, .078), (3.54, .127)]
CURVE = [(ZB, .05), (3.54, .05)]
C = soft_cab.Cab(EDGE, MIDDLE, CURVE, HALF, .30, .44, XW)
X, P = C.X, C.P
def _arch(y, top, drop): return top - drop * (abs(y) / 1.2) ** 2
def _panel(w, z0, top, drop, r, zs):
    """black panel: upright sides, rounded upper corners, arched top"""
    k = [(w, z0), (w, zs)] + [(w - r + r * np.cos(a), zs + (_arch(w - r, top, drop) - zs) * np.sin(a)) for a in np.radians((22, 45, 68))] + [(y, _arch(y, top, drop)) for y in (w - r, .95, .70, .45, .22, 0)]
    return [(-y, z) for y, z in k] + [(y, z) for y, z in k[-2::-1]]
PANEL = _panel(1.332, BLUE[1], 3.487, .050, .16, 3.245)
SCREEN = rrect(-1.288, 1.288, 2.32, 3.115, .03, 1)
NUMBER, DEST = rect(.17, .60, 3.18, 3.375), rect(-.60, .15, 3.18, 3.375)      # +y is the viewer's left
FRAME = (-.823, .823, 3.146, 3.395)
TAIL = [rect(*sorted((s * .67, s * .79)), 3.23, 3.375) for s in (-1, 1)]
HEAD = [[(s * .955 + .047 * np.cos(a), 3.29 + .047 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)] for s in (-1, 1)]
CORNER = [Polygon([(s * .927, BLUE[0]), (s * 2, BLUE[0]), (s * 2, BLUE[1]), (s * 1.332, BLUE[1])]) for s in (-1, 1)]
NOTCH = [(-.435, ZB), (-.425, .955), (-.335, 1.085), (-.30, 1.10), (.30, 1.10), (.335, 1.085), (.425, .955), (.435, ZB)]

def front(M, lights):
    F = C.outline.difference(Polygon([(-.435, ZB - 1), *NOTCH[1:-1], (.435, ZB - 1)])); disp = [Polygon(NUMBER), Polygon(DEST)]
    low = sbox(-9, 0, 9, BLUE[0]); band = sbox(-9, BLUE[0], 9, BLUE[1])
    C.paint(M, [("cabwhite", F), ("lowface", low), ("blue", shapely.union_all(CORNER).intersection(band)), ("black", PANEL), ("cabgl", SCREEN)]
            + [("led_o", q) for q in disp] + [("tail" if lights == "tail" else "tailoff", q) for q in TAIL] + [("head" if lights == "head" else "headoff", q) for q in HEAD], F)
    for q in disp: C.lay(M, "black", q.buffer(.02, join_style="mitre"), .03)
    C.cheeks(M, lambda a, b, roof: "lowface" if b <= BLUE[0] + 1e-6 else "blue" if a >= BLUE[0] - 1e-6 and b <= BLUE[1] + 1e-6 else "cabwhite")
    C.under(M, NOTCH)
    for u in (-.80, .28):                                                          # wipers, parked towards the viewer's right: blade and arm
        w = lambda y, z: P(-y, z, -.020); M.bar("dark", w(u - .10, 2.255), w(u + .42, 2.235), .022, .014); M.bar("dark", w(u + .18, 2.245), w(u + .80, 2.045), .026, .014)
    ledge = [(y, 1.176) for y in (-1.352, -1.1, -.8, -.5, -.2, .2, .5, .8, 1.1, 1.352)]      # the small step in the stainless foot

SK = [(-1.13, .162), (1.13, .162), (1.33, .348), (1.33, .654), (.845, .654), (.80, .672), (.765, .725), (.765, .845), (.504, .845), (.504, .553), (.474, .523), (-.474, .523), (-.504, .553), (-.504, .845), (-.765, .845), (-.765, .725), (-.80, .672), (-.845, .654), (-1.33, .654), (-1.33, .348)]
lean = lambda z: .04 + .23 * np.clip((z - .20) / .62, 0, 1) ** 1.25
def under_front(M):
    T.skirt(M, "cabwhite", SK, x0=lean, x1=lambda z: lean(z) + .06, back=.98, taper=.97, rear=.60); T.coupler(M, z=.855, x0=-.05, box=False)
    for s in (-1, 1):
        M.box("dark", .335, .40, s * .60, s * .68, .60, ZB + .01); M.box("dark", .72, .80, s * 1.20, s * 1.27, .45, ZB + .01)      # brackets that carry the skirt
        M.box("dark", .20, .34, s * .60, s * .68, .60, .66)

def interior(M, XP):
    M.quad("floor", A(.12, -1.27, FLOOR), A(XP, -1.34, FLOOR), A(XP, 1.34, FLOOR), A(.12, 1.27, FLOOR))
    for (y0, z0), (y1, z1) in zip(CEIL_LOOP, CEIL_LOOP[1:]): M.quad("ceiling", A(.32, y0 * .97, z0), A(XP, y0, z0), A(XP, y1, z1), A(.32, y1 * .97, z1))
    win, dr = rrect(-1.05, -.25, 2.05, 2.75, WIN_R), [(.05, FLOOR), (.75, FLOOR), (.75, 2.95), (.05, 2.95)]
    M.holes("lining", XSECT, [win, dr], lambda u, v: A(XP, u, v)); M.fan("glass", [A(XP, u, v) for u, v in win]); M.holes("lining", dr, [rrect(.2, .6, 2.05, 2.75, .07)], lambda u, v: A(XP + .02, u, v))
    M.extrude_xz("desk", [(.14, FLOOR), (.85, FLOOR), (.85, 2.02), (.60, 2.20), (.14, 2.12)], -1.24, 1.24)
    M.box("dark", .95, 1.30, -.85, -.45, FLOOR, 1.62, faces="top"); M.box("seat", 1.24, 1.32, -.85, -.45, 1.62, 2.35)
