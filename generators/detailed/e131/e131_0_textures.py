"""Pictures for the E131-0 (set R06).
usage: python e131_0_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e131_0_lowpoly.py. Writes OUT_DIR/full (Boso colours), OUT_DIR/base (recolourable, as in the repo) and OUT_DIR/flat (no picture)."""
import sys, e131_textures as T, e131_0_lowpoly as D
SPEC = T.spec(D.S, {"car01_kumoha_e131": T.car("car01_kumoha_e131", "E131-6", "R06"), "car02_kuha_e130": T.car("car02_kuha_e130", "E130-6", "R06")})
if __name__ == "__main__": T.S.run(SPEC, sys.argv)
