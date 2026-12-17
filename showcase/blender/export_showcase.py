"""Builds the jp-trains-2 showcase scene as one .glb for Blender.
Usage: python export_showcase.py MODELS_DIR GENERATOR_DIR OUT.glb"""
import sys, os, json, struct
import numpy as np
MODELS, GEN, OUT = sys.argv[1:4]
os.environ["JPT_MODELS"] = MODELS
sys.path.insert(0, GEN)
import scene as S
S.MODELS = MODELS
ORDER = ["n700s", "e259", "jnr-381", "e531", "e233-3000", "e235-1000", "e231-0", "e233-1000", "e235-0", "e231-500", "odakyu-4000"]
stagger, noseadj, reverse = 2.0, {"n700s": 3.0}, {"e233-3000", "e235-1000"}
groups = []  # (train name, [(car node name, parts)])
gauges = []
for k, name in enumerate(ORDER):
    form = json.load(open(f"{MODELS}/{name}/formation.json"))
    if name in reverse:
        gaps = [c.get("gap", 0.0) for c in form]
        form = [dict(c, flip=not c["flip"], gap=(gaps[len(form) - i] if i else 0.0)) for i, c in enumerate(reversed(form))]
    cur = 0.0; cars = []
    dx, dz = k * stagger + noseadj.get(name, 0.0), k * S.SPACING
    for c in form:
        L = c.get("length", 20.0); x0 = cur + c.get("gap", 0.0)
        ps = []
        for o in S.load_glb(f"{MODELS}/{name}/{c['file']}.glb"):
            T = o["T"].copy()
            if c["flip"]: T[:, :, 0] = L - T[:, :, 0]; T[:, :, 2] = -T[:, :, 2]
            T += np.array([x0 + dx, 0, dz]); ps.append(dict(o, T=T))
        cars.append((c["file"], ps)); cur = x0 + L
    groups.append((name, cars))
    gauges.append((S.GAUGE_STD, S.GAUGE_NARROW) if name == "n700s" else S.GAUGE_NARROW)
groups.append(("depot", [("depot", S.depot(gauges, [-40, 12, 64, 116, 168, 220, 272, 324, 376, 428], (1, 21)))]))

mats, matidx = [], {}
def mat(o):
    key = (o["name"], tuple(np.round(o["col"], 4)), round(o["alpha"], 3), o["kind"], round(o.get("metal", 0.0), 3))
    if key not in matidx:
        m = {"name": o["name"] or "scene", "doubleSided": True, "pbrMetallicRoughness": {"metallicFactor": key[4], "roughnessFactor": 0.6}}
        if o["kind"] == 1:
            m["pbrMetallicRoughness"]["baseColorFactor"] = [0, 0, 0, 1]; m["emissiveFactor"] = [float(v) for v in key[1]]
        else:
            m["pbrMetallicRoughness"]["baseColorFactor"] = [float(v) for v in key[1]] + [key[2]]
            if key[2] < 1: m["alphaMode"] = "BLEND"
        matidx[key] = len(mats); mats.append(m)
    return matidx[key]
blob = bytearray(); views, accs, meshes, nodes = [], [], [], []
def add(arr, target):
    b = arr.tobytes(); off = len(blob); blob.extend(b); blob.extend(b"\0" * (-len(blob) % 4))
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": target}); return len(views) - 1
roots = []
for gname, cars in groups:
    kids = []
    for cname, ps in cars:
        bym = {}
        for o in ps: bym.setdefault(mat(o), []).append(o["T"])
        prims = []
        for mi, Ts in bym.items():
            P = np.concatenate(Ts).reshape(-1, 3)
            V, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
            V = V.astype(np.float32); I = inv.reshape(-1).astype(np.uint32)
            a = len(accs); accs.append({"bufferView": add(V, 34962), "componentType": 5126, "count": len(V), "type": "VEC3", "min": V.min(0).tolist(), "max": V.max(0).tolist()})
            accs.append({"bufferView": add(I, 34963), "componentType": 5125, "count": len(I), "type": "SCALAR"})
            prims.append({"attributes": {"POSITION": a}, "indices": a + 1, "material": mi})
        meshes.append({"name": cname, "primitives": prims})
        nodes.append({"name": f"{gname}_{cname}" if gname != "depot" else "depot", "mesh": len(meshes) - 1}); kids.append(len(nodes) - 1)
    nodes.append({"name": gname, "children": kids}); roots.append(len(nodes) - 1)
js = {"asset": {"version": "2.0", "generator": "jp-trains-2 showcase export"}, "scene": 0, "scenes": [{"name": "showcase", "nodes": roots}],
      "nodes": nodes, "meshes": meshes, "materials": mats, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
j = json.dumps(js, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
with open(OUT, "wb") as f:
    f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(blob)))
    f.write(struct.pack("<II", len(j), 0x4E4F534A)); f.write(j)
    f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)
print(OUT, len(nodes), "nodes", len(mats), "materials", sum(a["count"] for a in accs if a["type"] == "SCALAR") // 3, "triangles")
