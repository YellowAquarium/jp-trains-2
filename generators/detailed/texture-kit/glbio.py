"""Minimal .glb read/write helpers (one buffer, float32 attributes), used by sticker_copy.py and drop_orphans.py."""
import json, struct
import numpy as np

def read_glb(path):
    b = open(path, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    js = json.loads(b[20:20 + jl])
    bl = struct.unpack_from("<I", b, 20 + jl)[0]
    return js, bytearray(b[28 + jl:28 + jl + bl])

def write_glb(path, js, binb):
    while len(binb) % 4: binb += b"\0"
    js["buffers"][0]["byteLength"] = len(binb)
    j = json.dumps(js, separators=(",", ":")).encode()
    while len(j) % 4: j += b" "
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(binb))
    out += struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(binb), 0x004E4942) + bytes(binb)
    open(path, "wb").write(out)

def get_accessor(js, binb, i):
    a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = {"VEC3": 3, "VEC2": 2, "SCALAR": 1, "VEC4": 4}[a["type"]]
    assert a["componentType"] == 5126
    return np.frombuffer(binb, np.float32, a["count"] * n, off).reshape(-1, n).astype(np.float64)

def add_accessor(js, binb, arr, typ="VEC3", target=34962, minmax=False):
    while len(binb) % 4: binb += b"\0"
    data = np.asarray(arr, np.float32).tobytes()
    bv = {"buffer": 0, "byteOffset": len(binb), "byteLength": len(data)}
    if target: bv["target"] = target
    binb += data; js["bufferViews"].append(bv)
    acc = {"bufferView": len(js["bufferViews"]) - 1, "componentType": 5126, "count": int(len(arr)), "type": typ}
    if minmax: acc["min"] = [float(x) for x in np.min(arr, 0)]; acc["max"] = [float(x) for x in np.max(arr, 0)]
    js["accessors"].append(acc)
    return len(js["accessors"]) - 1
