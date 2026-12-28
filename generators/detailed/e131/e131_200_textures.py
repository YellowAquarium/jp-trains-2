"""Pictures for the E131-200 (set N1).
usage: python e131_200_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e131_200_lowpoly.py. Writes OUT_DIR/full (the line's colours), OUT_DIR/base (recolourable, as in the repo) and OUT_DIR/flat (no picture)."""
import sys, e131_textures as T, e131_200_lowpoly as D
CARS = [("car01_kumoha_e131_200", ("E131-201", "N1"), {}), ("car02_moha_e131_200", ("E131-201", "N1"), {}), ("car03_kuha_e130_200", ("E130-201", "N1"), {})]
SPEC = T.spec(D.S, {f: T.car(f, *a, **k) for f, a, k in CARS})
if __name__ == "__main__": T.S.run(SPEC, sys.argv)
