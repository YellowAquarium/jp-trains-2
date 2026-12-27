"""Pictures for the 255 set.
usage: python jre255_textures.py IN_DIR OUT_DIR [car names]    IN_DIR holds the cars from jre255_lowpoly.py
Writes OUT_DIR/full (Boso View Express colours), OUT_DIR/base (the same, as this set is not recoloured) and OUT_DIR/flat (no picture). The lettering needs matplotlib."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e255_pictures as P
if __name__ == "__main__": P.book().run(sys.argv)
