"""Loads a JP Trains .glb with its door nodes; can pose the doors from an animation clip at a given time."""
import json, struct, numpy as np
def load(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    js = json.loads(b[20:20 + n]); bb = b[20 + n + 8:]
    def acc(i):
        a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]
        k = {"VEC3": 3, "SCALAR": 1}[a["type"]]
        return np.frombuffer(bb, np.float32, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    return js, acc
def tris(path, clip=None, t=None):
    """dict material -> (N,3,3) triangles in the car's glTF space, doors posed by clip at time t (None: as built)."""
    js, acc = load(path)
    pose = {}
    if clip:
        A = [a for a in js.get("animations", []) if a["name"] == clip]
        assert A, f"no clip {clip}"
        for ch in A[0]["channels"]:
            s = A[0]["samplers"][ch["sampler"]]; T = acc(s["input"])[:, 0]; V = acc(s["output"])
            pose[ch["target"]["node"]] = np.array([np.interp(t, T, V[:, k]) for k in range(3)])
    out = {}
    def walk(ni, off):
        nd = js["nodes"][ni]; o = off + np.array(pose.get(ni, nd.get("translation", [0, 0, 0])), float)
        if "mesh" in nd:
            for p in js["meshes"][nd["mesh"]]["primitives"]:
                P = acc(p["attributes"]["POSITION"]).astype(np.float64) + o
                m = js["materials"][p["material"]]["name"]
                out.setdefault(m, []).append(P.reshape(-1, 3, 3))
        for c in nd.get("children", []): walk(c, o)
    for r in js["scenes"][0]["nodes"]: walk(r, np.zeros(3))
    return {m: np.concatenate(v) for m, v in out.items()}, js
def stats(T):
    c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(c, axis=1) / 2
    cen = (T.mean(1) * a[:, None]).sum(0) / max(a.sum(), 1e-12)
    P = T.reshape(-1, 3); return a.sum(), cen, P.min(0), P.max(0)
def compare(a, b, tol=2e-3):
    A, _ = tris(a); B, _ = tris(b); bad = []
    for m in sorted(set(A) | set(B)):
        if m not in A or m not in B: bad.append((m, "missing")); continue
        sa, sb = stats(A[m]), stats(B[m])
        da = abs(sa[0] - sb[0]) / max(sa[0], 1e-9); dc = np.abs(sa[1] - sb[1]).max()
        db = max(np.abs(sa[2] - sb[2]).max(), np.abs(sa[3] - sb[3]).max())
        if da > tol or dc > tol or db > tol: bad.append((m, round(float(da), 5), round(float(dc), 5), round(float(db), 5)))
    return bad
if __name__ == "__main__":
    import sys, glob, os
    old, new = sys.argv[1], sys.argv[2]
    for f in sorted(glob.glob(os.path.join(old, "*.glb"))):
        g = os.path.join(new, os.path.basename(f))
        r = compare(f, g) if os.path.exists(g) else "MISSING"
        _, js = tris(g) if os.path.exists(g) else (None, {})
        nd = len(js.get("nodes", [])) - 1 if js else 0
        print(os.path.basename(f), "leaves", nd, "OK" if not r else r)
