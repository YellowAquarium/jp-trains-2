"""JR East 255 series, Boso View Express, 9 cars.
usage: python jre255_lowpoly.py OUT_DIR [car names]    writes the cars and formation.json; jre255_textures.py then draws the pictures.
The shared code is in ../jre-express: shell.py and e255_front.py for the front, car.py for the bodies, e255_cars.py for the layouts.
Figures (Japanese and English Wikipedia, JR東日本255系電車 / 255 series): end cars 21,000 mm over couplers, others 20,500 mm, body 2,946 mm wide, cooling units up to 3,995 mm.
Set from the Tokyo end: KuHa 254, MoHa 254, MoHa 255 with a pantograph, SaRo 255 (Green car), SaHa 254, SaHa 255, MoHa 254, MoHa 255 with a pantograph, KuHa 255.
Metres, built Z-up. Cab cars: middle of the face at x = 0, body to 20.75, coupler to 21.0. Others: 0 to 20.5 coupler to coupler, body .25 to 20.25; their doors are at the end towards car 1."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e255_cars as D
FORMATION = [("car01_kuha_254", 0.0, "KuHa 254 (T'c), cab leading, headlamps on"), ("car02_moha_254", 0.0, "MoHa 254 (M2), toilet"), ("car03_moha_255", 0.0, "MoHa 255 (M1), pantograph"), ("car04_saro_255", 0.0, "SaRo 255 (Ts), Green car, toilet"), ("car05_saha_254", 0.0, "SaHa 254 (T2), toilet"),
    ("car06_saha_255", 0.0, "SaHa 255 (T1)"), ("car07_moha_254", 0.0, "MoHa 254 (M2), toilet"), ("car08_moha_255", 0.0, "MoHa 255 (M1), pantograph"), ("car09_kuha_255", 0.0, "KuHa 255 (Tc), cab at the rear, turned round, tail lamps on, toilet")]
if __name__ == "__main__": D.write(FORMATION, sys.argv[1], sys.argv[2:])
