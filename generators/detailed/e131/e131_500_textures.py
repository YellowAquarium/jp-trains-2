"""Pictures for the E131-500 (set G-01).
usage: python e131_500_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e131_500_lowpoly.py. Writes OUT_DIR/full (the line's colours), OUT_DIR/base (recolourable, as in the repo) and OUT_DIR/flat (no picture)."""
import sys, e131_textures as T, e131_500_lowpoly as D
CARS = [("car01_kuha_e130_500", ("E130-501", "G-01", 1), {"frame": True}), ("car02_moha_e130_500", ("E130-501", "G-01", 2), {}), ("car03_saha_e131_500", ("E131-501", "G-01", 3), {}), ("car04_kumoha_e131_500", ("E131-501", "G-01", 4), {"frame": True})]
SPEC = T.spec(D.S, {f: T.car(f, *a, **k) for f, a, k in CARS})
if __name__ == "__main__": T.S.run(SPEC, sys.argv)
