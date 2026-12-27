"""JR East E257-2000 series, Odoriko, 9 cars.
usage: python e257_2000_lowpoly.py OUT_DIR [car names]    writes the cars and formation.json; e257_2000_textures.py then draws the pictures.
The shared code is in ../jre-express: shell.py and e257_front.py for the fronts, car.py for the bodies, e257_cars.py for the layouts.
Formation (Japanese Wikipedia, E257系 2000番台), car 1 at the Izukyu-Shimoda end with the streamlined cab, car 9 with the gangway door.
Metres, built Z-up. Cab cars: middle of the face at x = 0, body to 20.43, coupler to 20.68. Others: 0 to 20.5 coupler to coupler, body .25 to 20.25."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e257_front; e257_front.EVEN = True
import e257_cars as D
from lowpoly_kit import MAT
MAT.update({"blue": dict(c=(0, 122, 176), metal=0.0, rough=0.40)})
FORMATION = [("car01_kuha_e256_2000", "KuHa E256-2000 (Tc'), streamlined cab leading, headlamps on"), ("car02_moha_e256_2100", "MoHa E256-2100 (M')"), ("car03_moha_e257_2100", "MoHa E257-2100 (M), pantograph"),
             ("car04_saro_e257_2000", "SaRo E257-2000 (Ts), Green car"), ("car05_saha_e257_2000", "SaHa E257-2000 (T)"), ("car06_moha_e257_3000", "MoHa E257-3000 (M), pantograph"), ("car07_moha_e256_2000", "MoHa E256-2000 (M')"),
             ("car08_moha_e257_2000", "MoHa E257-2000 (M), pantograph"), ("car09_kuha_e257_2100", "KuHa E257-2100 (Tc), gangway cab at the rear, turned round, tail lamps on")]
if __name__ == "__main__": D.write(FORMATION, sys.argv[1], sys.argv[2:])
