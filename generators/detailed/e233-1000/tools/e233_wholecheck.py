"""Runs wholecheck.py (and its cab join gap check) on an E233 set, with the E233 cab rings in place of the E231 ones.
usage: python3 e233_wholecheck.py GEN_DIR SET_DIR   (GEN_DIR holds e233_3000_lowpoly.py)"""
import sys, os, runpy
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); sys.path.insert(0, sys.argv[1])
import gapcheck as G, e233_3000_lowpoly as B
# the rounded corner cabs (20 December) have no middle ring R1H: use the half way line between the face edge and the body
R1 = getattr(B, "R1H", None) or [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(B.R0H, B.R2H)]
G.R0H, G.R1H, G.R2H, G.HALFP = B.R0H, R1, B.R2H, B.R2H
sys.argv = [os.path.join(T, "wholecheck.py"), T, sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
