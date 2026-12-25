"""Looks for holes in a car's shell: draws the car from 60 directions with everything inside it in one colour and the glass closed, and
reports what of the inside still shows, with its place in metres and the direction it was seen from.

    xvfb-run -a python insidecheck.py CAR.glb [CAR.glb ...] [--inside inner,ceiling,...]

Floor strips in an open gangway (the first and last 0.4 m of the car) are left out."""
import sys, os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render_tex as T
INSIDE = {"inner", "ceiling", "gseat", "seat", "seatbase", "lightstrip", "lining", "floor", "doorfl", "toilet", "wcpanel", "wcsteel", "wcwall", "wcdoor", "curtain"}

def inside(path, names=INSIDE, step=18, ends=0.4):
    p = T.load(path); q = [dict(o, blend=False, tex=False, emis=True, fac=[1, 0, 1, 1] if o["name"] in names else [0, .3, 0, 1]) for o in p]
    P = np.concatenate([o["P"].reshape(-1, 3, 3) for o in q]).astype(float); nm = np.concatenate([[o["name"]] * (len(o["P"]) // 3) for o in q]); L = P[..., 0].max(); e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; found = collections.Counter()
    def cast(o, d):
        h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(abs(a) < 1e-12, 1e-12, a); s = o - P[:, 0]; u = (s * h).sum(1) / a; g = np.cross(s, e1); v = (g @ d) / a; t = (e2 * g).sum(1) / a
        t = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6), t, np.inf); k = t.argmin(); return o + d * t[k], nm[k]
    for az in range(step // 2, 360, step):
        for el in (-25, 5, 40):
            for x in (0.15 * L, 0.5 * L, 0.85 * L):
                a, e = np.radians((az, el)); t = np.array([x, 2.0, 0]); eye = t + (14 if abs(np.sin(a)) > .3 else 30) * np.array([np.cos(e) * np.cos(a), np.sin(e), np.cos(e) * np.sin(a)])
                im = np.asarray(T.view34(q, 900, 600, tgt=tuple(t), eye=tuple(eye), fov=36, ss=1)).astype(int); m = np.argwhere((im[..., 0] > 150) & (im[..., 1] < 60))
                if not len(m): continue
                m = m[::max(1, len(m) // 60)]; f = 300 / np.tan(np.radians(18)); V = T.look_at(eye, t)
                for d in np.c_[(m[:, 1] + .5 - 450) / f, -(m[:, 0] + .5 - 300) / f, -np.ones(len(m))] @ V[:3, :3]:
                    h, n = cast(eye, d)                      # the ray decides: single pixels along an edge do not count
                    if np.isfinite(h[0]) and ends < h[0] < L - ends and n in names: found[(str(n), *(float(round(c, 1)) for c in (h[0], -h[2], h[1])), az, el)] += 1
    return found

if __name__ == "__main__":
    a = sys.argv[1:]; names = INSIDE
    if "--inside" in a: i = a.index("--inside"); names = set(a[i + 1].split(",")); del a[i:i + 2]
    for f in a:
        r = inside(f, names); print(os.path.basename(f), "OK, nothing of the inside shows" if not r else f"{len(r)} places")
        for (n, x, y, z, az, el), c in r.most_common(12): print(f"   {n} at x {x}, y {y}, z {z}, seen from {az} deg round, {el} deg up")
