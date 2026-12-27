"""JR East E257-500 series, Boso limited express, 5 cars. The two sets of this kind can run coupled: the hood of car 5 is a moving part.
usage: python e257_500_lowpoly.py OUT_DIR [car names]    writes the cars and formation.json; e257_500_textures.py then draws the pictures.
The shared code is in ../jre-express: shell.py and e257_front.py for the front, car.py for the bodies, e257_cars.py for the layouts.
Formation (English Wikipedia, E257 series), car 1 first. Both ends have the cab with the gangway door.
Metres, built Z-up. Cab cars: middle of the face at x = 0, body to 20.43, coupler to 20.68. Others: 0 to 20.5 coupler to coupler, body .25 to 20.25."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e257_cars as D
from lowpoly_kit import MAT
MAT.update({"blue": dict(c=(40, 81, 173), metal=0.0, rough=0.40), "yellow": dict(c=(248, 207, 39), metal=0.0, rough=0.40)})
FORMATION = [("car01_kuha_e256_500", "KuHa E256-500 (Tc'), gangway cab leading, headlamps on"), ("car02_moha_e257_1500", "MoHa E257-1500 (M), pantograph"), ("car03_moha_e256_500", "MoHa E256-500 (M')"),
             ("car04_moha_e257_500", "MoHa E257-500 (M), pantograph"), ("car05_kuha_e257_500", "KuHa E257-500 (Tc), gangway cab at the rear, turned round, tail lamps on")]
if __name__ == "__main__": D.write(FORMATION, sys.argv[1], sys.argv[2:])
