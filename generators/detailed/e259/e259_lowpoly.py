"""JR East E259 series, Narita Express, 12 cars: two sets of six, coupled.
usage: python e259_lowpoly.py OUT_DIR [car names]    writes the cars and formation.json; e259_textures.py then draws the pictures.
The shared code is in ../jre-express: shell.py and e259_front.py for the front, car.py for the bodies, e259_cars.py for the layouts.
Figures (Japanese and English Wikipedia, JR東日本E259系電車 / E259 series): cab cars 21,430 mm over couplers, others 20,500 mm, body 2,946 mm wide, roof 3,655 mm,
cab top 4,052.5 mm, floor 1,140 mm, one-leaf doors 935 mm wide. Set from the Tokyo end: KuHa E258, MoHa E258, MoHa E259, MoHa E258-500, MoHa E259-500, KuRo E259 (Green car).
Metres, built Z-up. Cab cars: middle of the face at x = 0, body to 21.0, coupler to 21.25. Others: 0 to 20.5 coupler to coupler, body .25 to 20.25."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jre-express"))
import e259_cars as D
FORMATION = [   # front to rear, Narita Airport bound: car 12 leads
    ("car12_kuro_e259", 0.0, "KuRo E259 (Tsc), Green car, cab leading, headlamps on"), ("car11_moha_e259_500", 0.0, "MoHa E259-500 (M), two pantographs, one a spare"), ("car10_moha_e258_500", 0.0, "MoHa E258-500 (M')"), ("car09_moha_e259", 0.0, "MoHa E259 (M), one pantograph"), ("car08_moha_e258", 0.0, "MoHa E258 (M')"), ("car07_kuha_e258", 0.0, "KuHa E258 (Tc'), cab coupled to car 6, turned round, lamps off"),
    ("car06_kuro_e259", 0.5, "KuRo E259 (Tsc), Green car, cab coupled to car 7, lamps off"), ("car05_moha_e259_500", 0.0, "MoHa E259-500 (M), two pantographs, one a spare"), ("car04_moha_e258_500", 0.0, "MoHa E258-500 (M')"), ("car03_moha_e259", 0.0, "MoHa E259 (M), one pantograph"), ("car02_moha_e258", 0.0, "MoHa E258 (M')"), ("car01_kuha_e258", 0.0, "KuHa E258 (Tc'), cab at the rear, turned round, tail lamps on")]
if __name__ == "__main__": D.write(FORMATION, sys.argv[1], sys.argv[2:])
