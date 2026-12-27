"""Pictures for the E257-500 set.
usage: python e257_500_textures.py IN_DIR OUT_DIR [car names]    IN_DIR holds the cars from e257_500_lowpoly.py
Writes OUT_DIR/full (Boso colours), OUT_DIR/base (blue and yellow in grey, to be recoloured) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e257_pictures as P
NUM = {"car01_kuha_e256_500": "E256-505", "car02_moha_e257_1500": "E257-1505", "car03_moha_e256_500": "E256-505", "car04_moha_e257_500": "E257-505", "car05_kuha_e257_500": "E257-505"}
BOOK = P.book({"blue": ("livery_stripe", (48, 48, 48)), "yellow": ("livery_stripe_2", (128, 128, 128))}, {"blue": (40, 81, 173), "yellow": (248, 207, 39)}, NUM, 1)
if __name__ == "__main__": BOOK.run(sys.argv)
