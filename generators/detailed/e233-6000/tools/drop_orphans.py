"""Removes nodes that no scene uses (and meshes that only they used) from .glb files, renumbering the rest.
Older E231-500 builds kept a stale copy of the car number sticker outside the scene.
usage: python drop_orphans.py FILE.glb [...]   (rewrites in place; prints what it removed)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glbio as K
def clean(path):
    js, b = K.read_glb(path)
    used = set(); stack = [n for s in js["scenes"] for n in s["nodes"]]
    while stack:
        i = stack.pop()
        if i in used: continue
        used.add(i); stack += js["nodes"][i].get("children", [])
    drop = [i for i in range(len(js["nodes"])) if i not in used]
    if not drop: return []
    remap = {}; nodes = []
    for i, n in enumerate(js["nodes"]):
        if i in used: remap[i] = len(nodes); nodes.append(n)
    for n in nodes:
        if "children" in n: n["children"] = [remap[c] for c in n["children"]]
    for s in js["scenes"]: s["nodes"] = [remap[c] for c in s["nodes"]]
    for a in js.get("animations", []):
        for ch in a["channels"]: ch["target"]["node"] = remap[ch["target"]["node"]]
    names = [js["nodes"][i].get("name") for i in drop]
    js["nodes"] = nodes
    mused = sorted({n["mesh"] for n in nodes if "mesh" in n})
    mremap = {m: k for k, m in enumerate(mused)}
    js["meshes"] = [js["meshes"][m] for m in mused]
    for n in nodes:
        if "mesh" in n: n["mesh"] = mremap[n["mesh"]]
    K.write_glb(path, js, b)
    return names
if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(os.path.basename(p), "removed", clean(p))
