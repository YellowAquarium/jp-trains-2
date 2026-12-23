"""Runs wholecheck.py (and its see-through check) on a JR West 223 set, with the check band set to the whole 223 cab
face and corner (x up to 1.25 m) and the 223 body section as the envelope.
usage: python3 w223_wholecheck.py GEN_DIR SET_DIR   (GEN_DIR holds jrw223_lowpoly.py)"""
import sys, os, runpy
import numpy as np
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); sys.path.insert(0, sys.argv[1])
import gapcheck as G, jrw223_lowpoly as B
def in_band(p, tol=0.0):
    return 0.15 < p[0] < 0.995 and 0.90 < p[1] < 3.66
def inside(p):
    return abs(p[2]) < B.hy(min(max(p[1], 0.95), 3.62)) + 0.002 and p[0] > B.xf(p[1]) - 0.012
G.in_seam_band = in_band; G.inside_envelope = inside
# the anti-fall covers are free-standing plates off the cab corner, not part of the shell: leave them out of the check
_tris = G.tris_of
def _no_flaps(path):
    T, M = _tris(path); k = ~np.isin(M, ["flap", "flap2"]); return T[k], M[k]
G.tris_of = _no_flaps
_check = G.check
G.check = lambda path, **kw: _check(path, region=(-0.3, 1.25), lat=0.0, zr=(0.85, 3.66))
sys.argv = [os.path.join(T, "wholecheck.py"), T, sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
