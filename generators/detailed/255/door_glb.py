"""glTF writer for cars with openable passenger doors (JP Trains low poly sets).

The car is one root node. Its fixed body is a child node with one mesh (one primitive per material, flat shaded, the same
as lowpoly_kit.write_glb). Every passenger door leaf is its own child node with its own small mesh, built round its own
origin and placed with a translation, so a game script can find it by name and move it. The naming and clips follow the scheme
used on the other JP Trains sets: leaves door_L1, door_R2 and so on (single-leaf doors, numbered from the car's x = 0 end),
pivot at the leaf centre, extras.door {side, number, leaf, openOffset}, and clips doors_open_left / right / both and
doors_close_left / right / both (open 2.0 s, close 2.5 s, eased). Left is glTF +Z, looking towards x = 0.

Build coordinates are metres, Z up, the car along +X. They are written Y up: glTF (x, y, z) = build (x, z, -y).
"""
import json, struct
import numpy as np
from lowpoly_kit import MAT, lin

def g(p): return [float(p[0]), float(p[2]), float(-p[1])]

class _Buf:
    def __init__(self): self.bin = bytearray(); self.views = []; self.accs = []
    def add(self, arr, typ, target=None, minmax=False):
        off = len(self.bin); b = np.asarray(arr, np.float32).tobytes(); self.bin += b
        while len(self.bin) % 4: self.bin += b"\0"
        v = dict(buffer=0, byteOffset=off, byteLength=len(b))
        if target: v["target"] = target
        self.views.append(v)
        a = np.asarray(arr, np.float32)
        acc = dict(bufferView=len(self.views) - 1, componentType=5126, count=int(a.shape[0]), type=typ)
        if minmax:
            if a.ndim == 1: acc.update(min=[float(a.min())], max=[float(a.max())])
            else: acc.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        self.accs.append(acc)
        return len(self.accs) - 1

OPEN_S, CLOSE_S = 2.0, 2.5

SMOOTH_DEG = 35.0
def smooth_normals(M, crease=SMOOTH_DEG):
    """Smooth shading for curved surfaces: each corner of a triangle gets the area-weighted average normal of the
    triangles meeting at that point whose faces turn by less than `crease` degrees from its own, across materials (one
    surface painted two colours is still one surface). Sharper edges, such as box corners, stay sharp. Positions are
    in build axes (Z up); returns {(material, triangle index, corner): normal}."""
    from collections import defaultdict
    recs = []
    for m, L in M.t.items():
        for k, tr in enumerate(L):
            a, b, c = (np.asarray(p, float) for p in tr)
            n = np.cross(b - a, c - a); ln = np.linalg.norm(n)
            if ln < 1e-10: continue
            recs.append((m, k, (a, b, c), n / ln, ln / 2))
    at = defaultdict(list)
    key = lambda p: (round(p[0], 4), round(p[1], 4), round(p[2], 4))
    for r, (m, k, P, n, ar) in enumerate(recs):
        for v in range(3): at[key(P[v])].append(r)
    cosc = np.cos(np.radians(crease)); out = {}
    for m, k, P, n, ar in recs:
        for v in range(3):
            acc = np.zeros(3)
            for r in at[key(P[v])]:
                n2 = recs[r][3]
                if np.dot(n, n2) >= cosc: acc += n2 * recs[r][4]
            ln = np.linalg.norm(acc)
            out[(m, k, v)] = acc / ln if ln > 1e-12 else n
    return out

def write_car(path, name, body, leaves, generator="JP Trains low poly builder (E259)"):
    """body: lowpoly_kit.Mesh. leaves: list of dict(name, mesh, closed (build xyz), open (build xyz), side 'L'/'R', index).
    Returns (triangle count, door names)."""
    B = _Buf(); mats = []; mat_ix = {}; used_ext = set(); meshes = []; ntri = 0
    def mat_id(m):
        if m in mat_ix: return mat_ix[m]
        d = MAT[m]; alpha = d.get("alpha", 1.0)
        mat = dict(name=m, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin(d["c"]) + [alpha],
                   metallicFactor=d.get("metal", 0.0), roughnessFactor=d.get("rough", 0.6)))
        if "emissive" in d:
            mat["emissiveFactor"] = lin(d["c"]); mat["pbrMetallicRoughness"]["baseColorFactor"] = [0.02, 0.02, 0.02, 1.0]
            if d["emissive"] > 1:
                mat["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": d["emissive"]}}
                used_ext.add("KHR_materials_emissive_strength")
        if alpha < 1: mat["alphaMode"] = "BLEND"
        mats.append(mat); mat_ix[m] = len(mats) - 1
        return mat_ix[m]
    def add_mesh(M, mname, smooth=False):
        nonlocal ntri
        prims = []
        SN = smooth_normals(M) if smooth else {}
        for m, L in sorted(M.t.items()):
            if not L: continue
            P = np.array([[g(p) for p in tr] for tr in L], np.float32)
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ln = np.linalg.norm(n, axis=1)
            keep = ln > 4e-9; P = P[keep]; n = (n[keep] / ln[keep, None]).astype(np.float32)
            if not len(P): continue
            ntri += len(P)
            pos = P.reshape(-1, 3); nor = np.repeat(n[:, None, :], 3, axis=1).reshape(-1, 3)
            if smooth:
                ids = [k for k, kp in enumerate(keep) if kp]
                for r, k in enumerate(ids):
                    for v in range(3):
                        sn = SN.get((m, k, v))
                        if sn is not None: nor[3 * r + v] = g(sn)
            ip = B.add(pos, "VEC3", 34962, minmax=True); inn = B.add(nor, "VEC3", 34962)
            prims.append(dict(attributes=dict(POSITION=ip, NORMAL=inn), material=mat_id(m)))
        meshes.append(dict(name=mname, primitives=prims))
        return len(meshes) - 1
    nodes = [dict(name=name, children=[])]
    nodes.append(dict(name=name + "_body", mesh=add_mesh(body, name + "_body", smooth=True))); nodes[0]["children"].append(1)
    door_nodes = []
    for lf in leaves:
        ix = len(nodes)
        off = (np.array(g(lf["open"])) - np.array(g(lf["closed"]))).round(4).tolist()
        nodes.append(dict(name=lf["name"], mesh=add_mesh(lf["mesh"], lf["name"]), translation=g(lf["closed"]),
                          extras=dict(door=dict(side="left" if lf["side"] == "L" else "right", number=lf["index"],
                                                leaf="", openOffset=off))))
        nodes[0]["children"].append(ix); door_nodes.append((ix, lf))
    # clips, as on the other JP Trains sets: open 2.0 s, close 2.5 s, eased (smoothstep sampled at 9 keys)
    anims = []
    def keys(sec):
        f = np.linspace(0.0, 1.0, 9); return B.add((f * sec).astype(np.float32), "SCALAR", minmax=True), f * f * (3 - 2 * f)
    t_open, e_open = keys(OPEN_S); t_close, e_close = keys(CLOSE_S)
    def clip(cname, sel, opening):
        t, e = (t_open, e_open) if opening else (t_close, e_close)
        ch, sm = [], []
        for ix, lf in sel:
            a, b = np.array(g(lf["closed"])), np.array(g(lf["open"]))
            if not opening: a, b = b, a
            o = B.add(np.array([a + (b - a) * k for k in e], np.float32), "VEC3")
            sm.append(dict(input=t, output=o, interpolation="LINEAR"))
            ch.append(dict(sampler=len(sm) - 1, target=dict(node=ix, path="translation")))
        if ch: anims.append(dict(name=cname, channels=ch, samplers=sm))
    for verb, opening in (("open", True), ("close", False)):
        clip(f"doors_{verb}_left", [d for d in door_nodes if d[1]["side"] == "L"], opening)
        clip(f"doors_{verb}_right", [d for d in door_nodes if d[1]["side"] == "R"], opening)
        clip(f"doors_{verb}_both", door_nodes, opening)
    # root node: the leaf names for each doorway on each side, the clip names and the timings, as on the other sets
    summ = {"left": [], "right": []}
    for ix, lf in door_nodes:
        summ["left" if lf["side"] == "L" else "right"].append(dict(number=lf["index"], leaves=[lf["name"]]))
    nodes[0]["extras"] = dict(doors=dict(
        left=summ["left"], right=summ["right"],
        sides="left and right as seen looking towards the x = 0 end of the car (glTF +Z is left, -Z is right); swap them for a car with flip true in formation.json",
        clips=[a["name"] for a in anims], openSeconds=OPEN_S, closeSeconds=CLOSE_S))
    gl = dict(asset=dict(version="2.0", generator=generator), scene=0,
              scenes=[dict(nodes=[0], extras=dict(passenger_doors=[lf["name"] for _, lf in door_nodes],
                                                  door_clips=[a["name"] for a in anims]))],
              nodes=nodes, meshes=meshes, materials=mats, accessors=B.accs, bufferViews=B.views,
              buffers=[dict(byteLength=len(B.bin))])
    if anims: gl["animations"] = anims
    if used_ext: gl["extensionsUsed"] = sorted(used_ext)
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(B.bin)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(B.bin), 0x004E4942)); f.write(bytes(B.bin))
    return ntri, [lf["name"] for _, lf in door_nodes]
