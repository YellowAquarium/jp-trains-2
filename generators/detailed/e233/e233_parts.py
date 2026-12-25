"""Parts that every E233 shares, the -2000 included: roof ventilator, pantograph, air conditioner, and the function that writes a set.
Load the body (body.py) before importing this."""
import sys, json, os
import numpy as np
import parts as K
from lowpoly_kit import Mesh, A, HALF, END0, END1, panto, write_glb

def vent(M, x, l=.41, w=.33, h=.18):
    """small ventilator on the centre line of the roof: a foot and a wider lid with sloping edges"""
    r = K.roof_curve(HALF); R = lambda a, b, z: [A(x + i * a / 2, j * b / 2, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; z = r(0); q = [R(l - .08, w - .08, r(w / 2) - .02), R(l - .08, w - .08, z + .05), R(l, w, z + .06), R(l, w, z + .10), R(l - .10, w - .10, z + h)]
    for a, b in zip(q, q[1:]): M.ring_wall("aerial", a, b)
    M.fan("aerial", q[-1])
def pantograph(M, x, raised=True):
    """single arm, its knee towards the end of the car"""
    T_ = Mesh(); panto(T_, 0., raised=raised, head_dx=-.42); d = 1 if x > 10 else -1
    T_.mapped(lambda p: A(x + d * p[0], d * p[1], p[2]))
    for m, t in T_.t.items(): M.t[m] += t
    r = K.roof_curve(HALF); e = END1 - .12 if d > 0 else END0 + .12; X = lambda a: x + d * a                       # surge arrester and the cable to the end of the car
    M.prism("insul", "z", X(1.22), -.62, .075, r(.70) - .03, r(.62) + .34, n=8); M.prism("panto", "z", X(1.22), -.62, .050, r(.62) + .34, r(.62) + .40, n=8)
    M.box("panto", min(X(.82), e), max(X(.82), e), .60, .66, r(.66) - .02, r(.60) + .05)

# air conditioner: outline of its end, top 3.95 m
AC_END = [(1.068, -.093), (1.04, -.063), (.990, -.005), (.89, .059), (.77, .127), (.64, .182), (.50, .231), (.33, .270), (.16, .292), (0., .298)]
def ac(M, x0, x1): K.ac_unit(M, x0, x1, HALF, width=1.085, lean=.03, profile=AC_END)
def tidy(M):
    for t in [M.t] + [p["t"] for p in M.parts.values()]:
        for m in t: t[m] = [q for q in t[m] if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-8]
    return M

MID, CAB = 20.0, 19.75
def run(formation, name=None):
    """formation, front to rear: (file name, builder, turned round, gap in front, length). formation.json always has car 1 leading"""
    OUT, only, man = sys.argv[1], set(sys.argv[2:]), []; os.makedirs(OUT, exist_ok=True)
    for f, fn, flip, *g in formation:
        man.append(dict(file=f, flip=flip, gap=g[0] if g else 0.0, length=g[1] if len(g) > 1 else CAB if "kuha" in f else MID))
    if not man[0]["file"].startswith("car01"):
        gaps = [0.0] + [c["gap"] for c in man[:0:-1]]; man = [dict(c, flip=not c["flip"], gap=q) for c, q in zip(man[::-1], gaps)]
    for f, fn, flip, *g in formation:
        if only and f not in only: continue
        print(f, write_glb(tidy(fn()), f"{OUT}/{f}.glb", f), "tris")
    json.dump(man, open(f"{OUT}/formation.json", "w"), indent=1)
