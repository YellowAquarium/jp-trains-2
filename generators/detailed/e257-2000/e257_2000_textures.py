"""Pictures for the E257-2000 set.
usage: python e257_2000_textures.py IN_DIR OUT_DIR [car names]    IN_DIR holds the cars from e257_2000_lowpoly.py
Writes OUT_DIR/full (Odoriko colours), OUT_DIR/base (blue in grey, to be recoloured) and OUT_DIR/flat (no picture)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e257_front; e257_front.EVEN = True
import e257_pictures as P
NUM = {"car01_kuha_e256_2000": "E256-2016", "car02_moha_e256_2100": "E256-2116", "car03_moha_e257_2100": "E257-2116", "car04_saro_e257_2000": "E257-2016", "car05_saha_e257_2000": "E257-2016",
       "car06_moha_e257_3000": "E257-3016", "car07_moha_e256_2000": "E256-2016", "car08_moha_e257_2000": "E257-2016", "car09_kuha_e257_2100": "E257-2116"}
BOOK = P.book({"blue": ("livery_stripe", (48, 48, 48))}, {"blue": (0, 122, 176)}, NUM, 0)
if __name__ == "__main__": BOOK.run(sys.argv)
