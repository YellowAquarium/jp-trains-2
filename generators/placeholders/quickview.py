"""Quick orthographic views of .glb files (painter's algorithm, flat shading) for checking placeholders.
Usage: python quickview.py out.png file1.glb [file2.glb ...]   -> one row per file: side view and front view."""
import json, struct, sys
import numpy as np
from PIL import Image, ImageDraw

def load(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); binb = b[20 + n + 8:]
    T = []
    for pr in j["meshes"][0]["primitives"]:
        a = j["accessors"][pr["attributes"]["POSITION"]]; v = j["bufferViews"][a["bufferView"]]
        P = np.frombuffer(binb[v["byteOffset"]:v["byteOffset"] + v["byteLength"]], np.float32).reshape(-1, 3, 3)
        col = np.array(j["materials"][pr["material"]]["pbrMetallicRoughness"]["baseColorFactor"][:3]) ** (1 / 2.2) * 255
        for t in P: T.append((t, col))
    return T

def view(T, axis, S, W, H):
    img = Image.new("RGB", (W, H), (40, 44, 52)); d = ImageDraw.Draw(img)
    # glb: x along car, y up, z = -lateral. side: look from -z (u = x, v = y), depth = -z ; front: look from -x (u = z, v = y)
    L = np.array([0.4, 0.8, 0.45]); L /= np.linalg.norm(L)
    items = []
    for t, col in T:
        n = np.cross(t[1] - t[0], t[2] - t[0]); ln = np.linalg.norm(n)
        if ln < 1e-9: continue
        n /= ln
        if axis == "side": uv = t[:, [0, 1]]; depth = t[:, 2].mean(); facing = n[2]
        else: uv = np.c_[-t[:, 2], t[:, 1]]; depth = -t[:, 0].mean(); facing = -n[0]
        shade = 0.35 + 0.65 * abs(float(n @ L))
        items.append((depth, uv, tuple(int(c * shade) for c in col)))
    items.sort(key=lambda k: k[0])
    for _, uv, c in items:
        pts = [(W / 2 + (u - S[0]) * S[2], H - 20 - (v - S[1]) * S[2]) for u, v in uv]
        d.polygon(pts, fill=c)
    d.line([(0, H - 20 + S[1] * S[2]), (W, H - 20 + S[1] * S[2])], fill=(200, 80, 80))   # rail top
    return img

if __name__ == "__main__":
    out, files = sys.argv[1], sys.argv[2:]
    rows = []
    for f in files:
        T = load(f); P = np.concatenate([t for t, _ in T])
        L = P[:, 0].max(); side = view(T, "side", (L / 2, 0, 900 / max(L, 8)), 960, 300)
        front = view(T, "front", (0, 0, 55), 300, 300)
        ImageDraw.Draw(side).text((8, 6), f.split("/")[-1], fill=(255, 255, 255))
        row = Image.new("RGB", (1260, 300)); row.paste(side, (0, 0)); row.paste(front, (960, 0)); rows.append(row)
    sheet = Image.new("RGB", (1260, 300 * len(rows)))
    for i, r in enumerate(rows): sheet.paste(r, (0, 300 * i))
    sheet.save(out)
