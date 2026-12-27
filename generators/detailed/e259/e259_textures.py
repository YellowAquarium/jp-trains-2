"""Pictures for the E259 set.
usage: python e259_textures.py IN_DIR OUT_DIR [car names]    IN_DIR holds the cars from e259_lowpoly.py
Writes OUT_DIR/full (Narita Express colours), OUT_DIR/base (red in grey, to be recoloured) and OUT_DIR/flat (no picture). The lettering needs matplotlib."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e259_pictures as P
if __name__ == "__main__": P.book().run(sys.argv)
