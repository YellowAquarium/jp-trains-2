"""Pictures for the E231-1000 set: what the texture kit (texkit) can't read from the model itself.
usage: python e231_1000_textures.py IN_DIR OUT_DIR [car names ...]
IN_DIR holds the generator's cars. Writes OUT_DIR/full, OUT_DIR/base (recolourable) and OUT_DIR/flat (no picture)."""
import sys, os, json, shutil; os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [p for d in (os.path.dirname(os.path.abspath(__file__)),) for p in (d, os.path.join(d, "texkit"), os.path.join(d, "..", "texkit"))]      # the texture kit sits beside this file or one folder up
import texkit as K
from texkit import SS, INTER

def grow(P, d):
    """the glass outline moved outwards by d (inwards if negative)"""
    P = np.asarray(P, float); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); n = np.c_[t[:, 1], -t[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; return [tuple(q) for q in P + n * d]

def face(c, car):
    """E231-1000 cab front, seen from the front. The stripe areas are already marked; everything else is drawn here."""
    W, GR, GD = c_shell, (170, 174, 180), (140, 144, 150); S1, S2, S3 = 1.40, 1.60, 1.73; GL = shell.GL
    for z, w, k in ((S2, 0.006, 225), (S1 + 0.004, 0.008, 214), (S3 - 0.004, 0.008, 232)): c.rect(-1.32, z - w / 2, 1.32, z + w / 2, (k,) * 3)
    c.hline(1.062, GD, 0.012); c.hline(1.076, (226, 229, 233), 0.014); c.hline(1.030, GR, 0.010); c.hline(0.945, GR, 0.012)        # step under the lamp band
    c.rr(-1.352, 1.108, 1.352, 1.387, 0.10, (222, 225, 229)); c.rr(-1.340, 1.120, 1.340, 1.375, 0.09, (120, 123, 128))        # bright edge of the lamp band
    c.rr(-1.330, 1.130, 1.330, 1.365, 0.08, (20, 21, 24))                                                       # the lamp band itself
    for k in (-1, 1):
        c.rr(k * 0.70, 1.150, k * 1.20, 1.345, 0.02, (38, 40, 44), line=(78, 81, 86), lw=0.008); c.rr(k * 0.82, 1.18, k * 1.06, 1.32, 0.03, (26, 27, 30), line=(64, 66, 71), lw=0.006)
        for u in (0.665, 1.235):
            for z in (1.165, 1.33): c.disc(k * u, z, 0.008, (120, 122, 126))
    c.poly(grow(GL, 0.022), (226, 229, 233)); c.poly(grow(GL, 0.010), (96, 99, 104))                                 # glazing seal
    # one-piece black glazing: printed black edge, clear windscreen, dark panel under it, windows for the blank displays
    m = Image.new("L", c.im.size, 0); ImageDraw.Draw(m).polygon(c.P(grow(GL, 0.003)), fill=255); c.ld.polygon(c.P(grow(GL, 0.022)), fill=0)
    g = Image.new("RGBA", c.im.size, (14, 15, 18, 255)); d = ImageDraw.Draw(g); R = c.B; px = lambda w: max(1, round(w * c.du * SS))
    d.rounded_rectangle(R(-1.290, 2.13, 1.290, 3.075), radius=0.05 * c.du * SS, fill=(20, 30, 35, 188))              # windscreen
    d.rectangle(R(-1.290, 2.965, 1.290, 3.075), fill=(20, 32, 78, 225)); d.rectangle(R(-1.290, 2.950, 1.290, 2.965), fill=(20, 32, 60, 205))   # blue sun band
    d.rectangle(R(-1.31, 3.078, 1.31, 3.086), fill=(58, 60, 64, 255)); d.rectangle(R(-1.20, 1.935, 1.20, 1.943), fill=(58, 60, 64, 255))      # fine joints in the glazing
    d.rectangle(R(-1.175, 2.135, -0.765, 2.285), fill=(8, 8, 9, 255))                                               # train number box
    d.rounded_rectangle(R(-0.440, 3.105, 0.440, 3.352), radius=0.015 * c.du * SS, outline=(52, 55, 60, 255), width=px(0.010))
    for u in (-0.93, 0.93): d.ellipse(R(u - 0.078, 3.137, u + 0.078, 3.293), outline=(70, 73, 78, 255), width=px(0.012))
    c.im.paste(g, (0, 0), m)
    c.text(-1.10, 2.345, car["set"], 0.058, INTER % "Medium", (226, 230, 232))

import e231_shell as shell
c_shell = (196, 200, 206)      # the cab shell is painted the silver of the sides; only the skirt is white
taper = lambda x: 0.95 + 0.05 * np.clip(np.asarray(x, float) / 1.43, 0, 1)
# car types and numbers: sets S-20 (cars 11 to 15, the set in the first cab photo) and K-21, from the 4gousya.net list
TYPES = {15: "E231-8048", 14: "E231-3048", 13: "E231-1089", 12: "E230-1089", 11: "E230-6048", 10: "E231-8521", 9: "E231-3521", 8: "E230-1521",
         7: "E231-1080", 6: "E231-1081", 5: "E231-1062", 4: "E230-1062", 3: "E231-1562", 2: "E230-3562", 1: "E230-8062"}
def car(n):
    d = dict(number=str(n), type_no=TYPES[n], set="S-20" if n > 10 else "K-21", edge_strip=False)
    if n in (1, 10, 11, 15): d.update(ribs_from=1.137, plates=(5.67, 14.97), hatches=(5.69, 15.83), marks=[("number", 18.42, 2.78, 0.08), ("wheelchair", 18.415, 2.60, 0.075), ("pushchair", 18.585, 2.60, 0.075)])
    elif n in (4, 5): d.update(plates={-1: (2.99, 16.97), 1: (3.03, 17.01)}, hatches=(2.02, 17.98), ac=dict(mesh=0.42, fans=1, mesh_end="outer"), tall=3.525, type_at=(2.98, 1.27), buttons="outer", density=235, edge_strip=False,
                               marks=[q for k in (1, -1) for q in (("number", 10 - k * 5.20, 2.90, 0.065), ("green_car", 10 - k * 4.94, 2.84, 0.135), ("panel", 10 - k * 4.94, 1.20, 0))])
    else: d.update(plates=(5.02, 14.98), hatches=(5.89, 15.85), buttons=-1, ac=dict(mesh_end="front"), marks=[("number", 18.33, 2.78, 0.08)])
    return d
NAMES = {int(f[3:5]): f for f in ("car15_kuha_e231_8000 car14_saha_e231_3000 car13_moha_e231_1000 car12_moha_e230_1000 car11_kuha_e230_6000 car10_kuha_e231_8500 car09_moha_e231_3500 car08_moha_e230_1500 "
         "car07_saha_e231_1000 car06_saha_e231_1000 car05_saro_e231_1000 car04_saro_e230_1000 car03_moha_e231_1500 car02_moha_e230_3500 car01_kuha_e230_8000").split()}
SPEC = K.Spec(livery={"sgreen": K.GREY1, "orange": K.GREY2}, cars={f: car(n) for n, f in NAMES.items()}, nose=("shell",), shoulder_from=3.19, base={"shell": c_shell}, fac={"shell": (238, 241, 245)}, face=face, face_box=(-1.45, 1.45, 0.90, 3.50), taper=taper, bars=lambda w, h: (0.18, 0.82) if w > 1.9 else (0.5,) if w > 1.6 else ())

def one(a):
    f, src, out = a; L = []; K.build(f"{src}/{f}.glb", {m: f"{out}/{m}/{f}.glb" for m in ("full", "base", "flat")}, SPEC, L.append); return "\n".join(L)
if __name__ == "__main__":
    src, out, only = sys.argv[1], sys.argv[2], sys.argv[3:]
    for m in ("full", "base", "flat"): os.makedirs(f"{out}/{m}", exist_ok=True); shutil.copy(f"{src}/formation.json", f"{out}/{m}/")
    with ProcessPoolExecutor(4) as ex:
        for t in ex.map(one, [(f, src, out) for f in sorted(NAMES.values()) if not only or f in only]): print(t, flush=True)
