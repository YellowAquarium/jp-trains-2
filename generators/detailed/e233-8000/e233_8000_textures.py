"""Pictures for the E233-8000 set.
usage: python e233_8000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_8000_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233"))
import numpy as np
import e233_textures as T
from e233_textures import S, K, INTER
import e233_8000_lowpoly as D
FONT = INTER % "Bold"; WHITE, INK = (250, 250, 248), (84, 36, 24)
def emblem(c, x, z, k, car):
    arc = lambda r, zb=D.EZ: [(x + r * np.cos(a), zb + r * np.sin(a)) for a in np.linspace(0, np.pi, 40)]
    c.poly([(x - D.ER, D.EZ - .085), (x + D.ER, D.EZ - .085), *arc(D.ER)], WHITE); c.poly(arc(.105), (253, 238, 196)); c.text(x, D.EZ - .043, "NAMBU LINE", .052, FONT, INK)
def skyline(c, x, z, k, car):
    """a row of buildings, a wheel, a tower and an arched bridge along the stripes, read from the left. Dark grey on the stripes' own colours"""
    G = (52, 48, 46); z0 = z; R = lambda a, b, h: c.rect(x + a, z0, x + b, z0 + h, G)
    P = [(np.cos(a) * .19, np.sin(a) * .20) for a in np.linspace(0, np.pi, 24)]; c.poly([(x - 1.26 + u, z0 + .02 + v) for u, v in P] + [(x - 1.26 + u * .74, z0 + .02 + v * .72) for u, v in P[::-1]], G); c.rect(x - 1.52, z0 + .03, x - 1.0, z0 + .055, G)      # bridge
    c.rect(x - .93, z0, x - .87, z0 + .20, G); c.poly([(x - .945, z0 + .20), (x - .855, z0 + .20), (x - .90, z0 + .275)], G); R(-.80, -.62, .075); c.poly([(x - .80, z0 + .075), (x - .62, z0 + .075), (x - .71, z0 + .115)], G)      # tower, hall
    c.disc(x - .48, z0 + .085, .078, None, G, .016); c.poly([(x - .53, z0), (x - .43, z0), (x - .48, z0 + .09)], G)                                       # wheel
    for i in range(4): c.poly([(x - .34 + .13 * i, z0 + .02), (x - .21 + .13 * i, z0 + .02), (x - .275 + .13 * i, z0 + .07)], G)                          # truss bridge
    c.rect(x - .36, z0, x + .20, z0 + .024, G)
    for a, b, h in ((.24, .31, .09), (.31, .40, .13), (.42, .50, .07), (.52, .62, .20), (.62, .68, .15), (.72, .88, .10), (.90, .97, .17), (.97, 1.05, .23), (1.05, 1.10, .16), (1.13, 1.26, .12), (1.28, 1.36, .26), (1.36, 1.44, .19), (1.46, 1.55, .08)): R(a, b, h)
    c.text(x - .05, z0 + .225, "NAMBU LINE", .072, FONT, G)
GRAPHICS = [(emblem, D.EX, D.EZ, .22), (skyline, 9.75, 1.475, .1)]
def car(f, types, set_, chairs):
    n = int(f[3:5]); return T.car(f, n, types[n - 1], set_, [*([("wheelchair", 17.98, 2.68, .12)] if n in chairs else ()), *(GRAPHICS if "kuha" in f else ())])
LIVERY = {"nyellow": K.GREY1, "norange": K.GREY2, "nbrown": ("livery_stripe_3", (30, 30, 30)), "ngreen": ("livery_emblem", (170, 170, 170))}
# numbers of set N1
TYPES = "E233-8001 E233-8001 E232-8001 E233-8201 E232-8201 E232-8001".split()
SPEC = T.spec(LIVERY, {f: car(f, TYPES, "N1", (1, 6)) for f, *_ in D.FORMATION})
if __name__ == "__main__": S.run(SPEC, sys.argv)
