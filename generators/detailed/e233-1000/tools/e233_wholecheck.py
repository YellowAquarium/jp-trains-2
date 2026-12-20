"""Runs wholecheck.py (and its cab join gap check) on an E233 set, with the E233 cab rings in place of the E231 ones.
usage: python3 e233_wholecheck.py GEN_DIR SET_DIR   (GEN_DIR holds e233_3000_lowpoly.py)"""
import sys, os, runpy
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); sys.path.insert(0, sys.argv[1])
import gapcheck as G, e233_3000_lowpoly as B
G.R0H, G.R1H, G.R2H, G.HALFP = B.R0H, B.R1H, B.R2H, B.R2H
sys.argv = [os.path.join(T, "wholecheck.py"), T, sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
