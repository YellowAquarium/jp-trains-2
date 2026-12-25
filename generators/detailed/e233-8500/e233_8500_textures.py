"""Pictures for the E233-8500 set.
usage: python e233_8500_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the cars from e233_8500_lowpoly.py. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233-8000"))
import e233_8500_lowpoly as D
import e233_8000_textures as N
from e233_8000_textures import T, S
TYPES = "E233-8570 E233-8570 E232-8570 E233-8770 E232-8770 E232-8528".split()
SPEC = T.spec(N.LIVERY, {f: N.car(f, TYPES, "N36", (1,)) for f, *_ in D.FORMATION}, displays=D.T.displays)
if __name__ == "__main__": S.run(SPEC, sys.argv)
