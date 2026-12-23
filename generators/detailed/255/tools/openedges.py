import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, render as R, collections
parts = R.load_glb(sys.argv[2])[0]
T = np.concatenate([o["P"] for o in parts]).reshape(-1, 3, 3).astype(float)
M = sum([[o["name"]] * (len(o["P"]) // 3) for o in parts], [])
x0, x1, y0, y1 = map(float, sys.argv[3:7])
key = lambda p: tuple(np.round(p * 1e4).astype(np.int64))
cnt = collections.Counter(); own = {}
for t, m in zip(T, M):
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = tuple(sorted((key(t[a]), key(t[b])))); cnt[k] += 1; own.setdefault(k, m)
for k, v in cnt.items():
    if v != 1: continue
    a, b = np.array(k[0]) / 1e4, np.array(k[1]) / 1e4
    if x0 < a[0] < x1 and y0 < a[1] < y1: print(own[k], a.round(3), b.round(3))
