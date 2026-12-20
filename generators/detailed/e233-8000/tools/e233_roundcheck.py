"""Cab join gap check for the E233 cabs with rounded corners (20 December): runs gapcheck.py with the E233 rings and a
seam band and envelope at full width (the E231 rings and their 5% narrowing don't fit this cab).
usage: python3 e233_roundcheck.py GEN_DIR CAR.glb [CAR.glb ...]"""
import sys, os
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); sys.path.insert(0, sys.argv[1])
import numpy as np, gapcheck as G, e233_3000_lowpoly as B
def in_band(p, tol=0.11):
    if not (-0.05 < p[0] < 0.56 and 0.88 < p[1] < 3.72): return False
    q = np.array([abs(p[2]), p[1]])
    return min(G._segdist(q, h) for h in (B.R0H, B.R2H)) < tol
G.in_seam_band = in_band
G.inside_envelope = lambda p: abs(p[2]) < G._env(B.R2H, p[1]) + 0.002
for path in sys.argv[2:]:
    bad, n = G.check(path)
    print(f"{os.path.basename(path)}: {n} triangles checked, {len(bad)} see-through points")
    for m, p, k, tot in bad[:40]: print(f"   {m:10s} x={p[0]:.3f} up={p[1]:.3f} side={p[2]:+.3f}  {k}/{tot}")
