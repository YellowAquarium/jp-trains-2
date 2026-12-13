import sys, json
sys.path.insert(0, '/home/user/w/kit/tools'); sys.path.insert(0, '/home/user/w/kit')
from render import load_glb, place, ortho_view
from PIL import Image
import numpy as np
S = 45.76
G = sys.argv[1]; OUT = sys.argv[2]
man = json.load(open(f'{G}/formation.json'))
dr = Image.open('/home/user/w/refs2/drawing16.png').convert('RGB')
rows = [97,209,322,434,584,696,809,921,1034,1146,1258,1408,1521,1633,1746,1858]
W = int(25 * S); H = int(4.4 * S)
tiles = []
for i in range(1, 15):
    e = man[i]
    parts = place(load_glb(f"{G}/{e['file']}.glb")[0], 0.0, e['flip'], e['length'])
    img = ortho_view(parts, 'side', W, H, 0, 25, 0, 4.4, bg=(1, 1, 1))
    img = Image.fromarray(img) if not isinstance(img, Image.Image) else img
    yc = rows[i] * 2 - 418
    ytop = 419.5 + yc - (4.4 - 2.31) * S
    crop = dr.crop((int(434 - 0.25 * S), int(ytop), int(434 - 0.25 * S) + W, int(ytop) + H))
    t = Image.new('RGB', (W, 2 * H + 6), (255, 0, 0)); t.paste(crop, (0, 0)); t.paste(img.convert('RGB'), (0, H + 6))
    tiles.append(t)
out = Image.new('RGB', (W * 2 + 10, (2 * H + 16) * 7), (40, 40, 40))
for k, t in enumerate(tiles):
    out.paste(t, ((k // 7) * (W + 10), (k % 7) * (2 * H + 16)))
out.save(OUT)
