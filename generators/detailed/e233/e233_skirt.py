"""The E233's skirt and what hangs under the cab, the same on every sub-class."""
import numpy as np
import skirts as T
from lowpoly_kit import A, ZB

# two leaning wings with a grey plate between them; open space behind
lean = lambda z: float(np.interp(z, [.16, .20, .26, .34, .46, .67], [-.030, -.055, -.068, -.064, -.030, .078]))
WING = [(.372, .175), (1.09, .175), (1.285, .385), (1.285, .660), (.700, .660), (.372, .325)]
SLOTS = ((.475, .512), (.538, .575))
def wing(M, s, mat="cabwhite", notch=False, slots=SLOTS):
    """one leaning plate, bent round the outer corner and run back along the side, 3 cm thick. notch: a gap in its top edge near the corner, or (y, z) for one from y to 1.0 m from the middle and down to z"""
    t = .03; F = lambda y, z: (lean(z) + .20 * max(0, (y - 1.00) / .285) ** 2 * np.clip((z - .10) / .22, .3, 1), y, z); q = lambda *p: M.quad(mat, *([A(x, s * y, z) for x, y, z in (p if s > 0 else p[::-1])]))
    own = isinstance(notch, tuple); zn = notch[1] if own else .60; SLOT, GAP = ((1, 2), (2,)) if own else ((1,), (2, 3)); n = 6 if own else 5
    SL = slots if s < 0 else (); G = sorted([.175, .20, .26, .325, .385, .46, .56, .660] + [z for q_ in SL for z in q_] + [zn] * bool(notch)); hole = lambda i, a: (i in SLOT and any(u - 1e-9 <= a < v - 1e-9 for u, v in SL)) or (notch and i in GAP and a > zn - 1e-9); inn = lambda z: float(np.interp(z, [.175, .325, .660], [.372, .372, .700])); out = lambda z: float(np.interp(z, [.175, .385, .660], [1.09, 1.285, 1.285]))
    cols = lambda z: [inn(z), .775, *([notch[0]] if own else []), 1.0, *(1.0 + (out(z) - 1.0) * k for k in (.35, .7, 1))]
    th = lambda z: t * float(np.clip((z - .175) / .12, 0, 1)); B = lambda p, y0: (p[0] + th(p[2]), p[1] - (th(p[2]) if y0 else 0), p[2])        # thins out to nothing at the foot
    for a, b in zip(G, G[1:]):
        ca, cb = cols(a), cols(b)
        for i in range(n):
            if hole(i, a):                                                                           # two slots through the wing at the viewer's right, or the notch
                p = [F(ca[i], a), F(ca[i + 1], a), F(cb[i + 1], b), F(cb[i], b)]; r = [B(v, 0) for v in p]; g = G.index(a)
                near = ((i, G[g - 1]), (i + 1, a), (i, b), (i - 1, a))
                for j in range(4):
                    if not hole(*near[j]) and not (j == 2 and b == G[-1]): u, v = j, (j + 1) % 4; q(p[v], p[u], r[u], r[v])
                continue
            p = [F(ca[i], a), F(ca[i + 1], a), F(cb[i + 1], b), F(cb[i], b)]; q(*p); e = i == n - 1; r = [B(p[0], 0), B(p[1], e), B(p[2], e), B(p[3], 0)]; q(*r[::-1])
        p0, p1 = F(ca[0], a), F(cb[0], b); q(p1, B(p1, 0), B(p0, 0), p0)                       # inner edge
        # side return, with the step in its top edge and the slanted foot
        x0, x1 = F(ca[-1], a), F(cb[-1], b); back = lambda z: float(np.interp(z, [.175, .660], [.62, .94])); cut = lambda z: (.33, .61) if z >= .46 - 1e-9 else None
        ya, yb = out(a), out(b); seg = [(x0[0], .33, x1[0], .33), (.61, back(a), .61, back(b))] if a >= .46 - 1e-9 else [(x0[0], back(a), x1[0], back(b))]
        for u0, u1, v0, v1 in seg:
            q((u0, ya, a), (u1, ya, a), (v1, yb, b), (v0, yb, b)); ta, tb = th(a), th(b); q((v0, yb - tb, b), (v1, yb - tb, b), (u1, ya - ta, a), (u0, ya - ta, a)); q((u1, ya, a), (u1, ya - ta, a), (v1, yb - tb, b), (v1, yb, b))
            if u0 > .5: q((v0, yb, b), (v0, yb - tb, b), (u0, ya - ta, a), (u0, ya, a))
    yo = 1.285; q((.33, yo, .46), (.33, yo - t, .46), (.61, yo - t, .46), (.61, yo, .46))              # floor of the step
    for u0, u1 in ((F(yo, .660)[0], .33), (.61, .94)): q((u0, yo, .660), (u1, yo, .660), (u1, yo - t, .660), (u0, yo - t, .660))
    top = [F(y, .660) for y in cols(.660)]
    for i in range(n):
        if hole(i, zn): continue
        e = i == n - 1; q(top[i], top[i + 1], B(top[i + 1], e), B(top[i], 0))
def under_front(M, box=False, notch=False, slots=SLOTS, side=-1, low=False, jumper=False):
    """box: an electric coupler hangs under the coupler; notch: a gap in the top edge of the wing on `side` (-1: the viewer's right);
    low: only the foot of the plate between the wings, which leaves room for an electric coupler; jumper: the sockets of the jumper cables over the notch"""
    for s in (-1, 1): wing(M, s, notch=notch if s == side else False, slots=slots)
    if box: M.box("equip2", -.16, .14, -.20, .20, .565, .705); M.box("dark", -.168, -.16, -.16, .16, .59, .68)
    if low: M.box("equip2", -.050, .02, -.366, .366, .175, .325)
    else: M.box("equip2", -.050, .02, -.366, .366, .175, .470); M.box("equip2", -.02, .06, -.56, .56, .325, .465)            # plate between the wings
    T.coupler(M, z=.862, x0=-.02, box=False)
    for s in (-1, 1):
        M.box("dark", .36, .44, s * .66, s * .72, .40, ZB + .01); M.box("dark", .16, .36, s * .66, s * .72, .40, .46); M.box("dark", .78, .86, s * 1.19, s * 1.25, .50, ZB + .01)      # brackets that carry the skirt
        M.box("equip", .30, .36, s * .44, s * .56, .62, .93)
    M.box("equip", .28, .34, -.52, .52, .60, .66)                                                    # carrier under the coupler
    if not low and not (jumper and side > 0): M.box("dark", .06, .13, .93, 1.05, .56, .86)                         # the cock over the wing at the viewer's left
    if jumper:
        y = lambda a, b: sorted((side * a, side * b)); M.box("dark", .12, .22, *y(.90, 1.03), .74, .90); M.box("equip", .07, .12, *y(.915, 1.015), .765, .865); M.box("dark", .16, .24, *y(1.05, 1.16), .70, .93)
        for a in (.935, .995): M.bar("dark", A(.14, side * a, .75), A(.20, side * (a + .02), .63), .034, .034); M.bar("dark", A(.20, side * (a + .02), .64), A(.40, side * (a + .06), .70), .034, .034)
