"""Turns the full colour E231-500 and E233-3000 cars into base models for Subway Builder 2.

Subway Builder 2 colours liveries onto a base train, so the base models carry no line colours. On these two sets
the livery stripes are repainted in flat greys, kept only as a guide to where the stripe goes:
  E231-500: green stripe -> dark grey "livery_stripe"
  E233-3000: Shonan green -> dark grey "livery_stripe", Shonan orange -> mid grey "livery_stripe_2"
Geometry is left untouched; only the stripe materials change. The full colour cars (for previews) come straight
from the generators. usage: python base_livery.py SET_DIR [SET_DIR ...]   (each a folder of .glb files)
"""
import json, struct, sys, glob, os

DARK = (48, 48, 48)
MID = (128, 128, 128)
RECOLOUR = {"green": ("livery_stripe", DARK), "sgreen": ("livery_stripe", DARK), "orange": ("livery_stripe_2", MID)}

def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def convert(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    rest = b[20 + n:]
    changed = []
    for m in j["materials"]:
        if m["name"] in RECOLOUR:
            name, c = RECOLOUR[m["name"]]
            changed.append(m["name"])
            m["name"] = name
            m["pbrMetallicRoughness"]["baseColorFactor"] = [lin(x) for x in c] + [1.0]
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<I4s", len(js), b"JSON") + js + rest
    open(path, "wb").write(out)
    return changed

if __name__ == "__main__":
    for d in sys.argv[1:]:
        for f in sorted(glob.glob(os.path.join(d, "*.glb"))):
            print(os.path.basename(f), convert(f))
