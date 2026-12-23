"""Whole-car checks on a folder of .glb cars + formation.json.
usage: python3 wholecheck.py RENDER_DIR SET_DIR"""
import sys, os, json, glob
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, struct
import render as R
import gapcheck as G
D = sys.argv[2]
form = json.load(open(f"{D}/formation.json"))
problems = 0
def js_of(p):
    d = open(p, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]
    assert d[:4] == b"glTF" and struct.unpack_from("<I", d, 8)[0] == len(d), "bad glb header/length"
    return json.loads(d[20:20 + jl])
files = sorted(glob.glob(f"{D}/*.glb"))
names = {os.path.basename(f)[:-4] for f in files}
missing = [c["file"] for c in form if c["file"] not in names]
if missing: print("  formation lists missing files:", missing); problems += 1
for f in files:
    n = os.path.basename(f); js = js_of(f); out = []
    parts, tris = R.load_glb(f)
    P = np.concatenate([o["P"] for o in parts]).reshape(-1, 3, 3); N = np.concatenate([o["N"] for o in parts])
    if not np.isfinite(P).all() or not np.isfinite(N).all(): out.append("NaN/inf in positions or normals")
    area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    if (area < 1e-9).sum(): out.append(f"{(area < 1e-9).sum()} degenerate triangles")
    ln = np.linalg.norm(N, axis=1)
    if np.abs(ln - 1).max() > 1e-3: out.append("normals not unit length")
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    if lo[0] < -1.0 or hi[0] > 21.0 or hi[1] > 5.2 or lo[1] < -0.1 or max(abs(lo[2]), abs(hi[2])) > 1.55:
        out.append(f"bounds out of range {np.round(lo, 2)} {np.round(hi, 2)}")
    # scene graph: every node used, one car number sticker in the scene, the six door clips
    used = set(); st = [n_ for s in js["scenes"] for n_ in s["nodes"]]
    while st:
        i = st.pop()
        if i in used: continue
        used.add(i); st += js["nodes"][i].get("children", [])
    if len(used) != len(js["nodes"]): out.append(f"{len(js['nodes']) - len(used)} nodes outside the scene")
    stickers = [i for i in used if js["nodes"][i].get("extras", {}).get("car_sticker")]
    if len(stickers) != 1: out.append(f"{len(stickers)} car number stickers in the scene")
    clips = sorted(a["name"] for a in js.get("animations", []))
    want = sorted(f"doors_{a}_{s}" for a in ("open", "close") for s in ("left", "right", "both"))
    if clips != want: out.append(f"door clips {clips}")
    for a in js.get("animations", []):
        for ch in a["channels"]:
            nd = js["nodes"][ch["target"]["node"]]
            if not nd.get("name", "").startswith("door_"): out.append(f"clip {a['name']} drives {nd.get('name')}"); break
    root = js["scenes"][0]["nodes"][0]; dl = js["nodes"][root].get("extras", {}).get("doors")
    leaves = sorted(nd["name"] for nd in js["nodes"] if nd.get("name", "").startswith("door_"))
    listed = sorted(l for d_ in (dl or {}).get("left", []) + (dl or {}).get("right", []) for l in d_["leaves"])
    if listed != leaves: out.append(f"extras.doors lists {len(listed)} leaves, file has {len(leaves)}")
    # cab cars: the face to corner join
    cab = any(o["name"] in ("cabgl",) for o in parts)
    gap = ""
    if cab:
        bad, nchk = G.check(f)
        gap = f", cab join: {nchk} triangles, {len(bad)} see-through points"
        if bad: out.append(f"{len(bad)} see-through points at the cab join")
    print(f"  {n}: {tris} tris, {len(leaves)} door leaves, {len(clips)} clips{gap}" + ("" if not out else "  PROBLEMS: " + "; ".join(out)))
    problems += bool(out)
print("ALL PASS" if not problems else f"{problems} file(s) with problems")
