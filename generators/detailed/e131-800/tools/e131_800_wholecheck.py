"""Runs wholecheck.py (and its cab join gap check) on the E131-800 set, with the E131-800 cab rings in place of the
E231 ones. usage: python3 e131_800_wholecheck.py GEN_DIR SET_DIR   (GEN_DIR holds e131_800_lowpoly.py)"""
import sys, os, runpy
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); sys.path.insert(0, sys.argv[1])
import gapcheck as G, e131_800_lowpoly as B
R1 = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(B.R0H, B.R2H)]
G.R0H, G.R1H, G.R2H, G.HALFP = B.R0H, R1, B.R2H, B.R2H
sys.argv = [os.path.join(T, "wholecheck.py"), T, sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
