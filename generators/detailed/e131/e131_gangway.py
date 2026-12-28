"""The gangway that joins two coupled E131 sets, as moving parts that go onto finished cab cars.

    python e131_gangway.py CAR.glb [...]              the door of the cab, as a part that opens
    python e131_gangway.py --bellows CAR.glb [...]    and the bellows that reach over to the other set. Only one of the two cars that meet has them

Run it after coupler.py. The files are changed in place, and a car that has the parts gets them made anew.
What it does to a car: the triangles of the gangway door move from the body to a node of their own, `gangway_door`, which gets a back and edges. With --bellows come `gangway_head`, the frame
at the end of the bellows, and `gangway`, the bellows. At rest both lie inside the hollow steel frame round the door, so a set on its own looks as it did.
Nodes, clips and extras are those of lowpoly_kit.write_glb for the E257-500: gangway_doors_out and _in, gangway_out and _in.

Axes: metres, x = 0 at the front and growing to the back, y to the viewer's left, z above the rail. In the file: (x, z, -y)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "texkit")]
import numpy as np
from glbio import read_glb, write_glb, add_accessor
from coupler import Part, raw, pack, index, rrect
GAP = .44                                            # between two coupled sets, as in viewer/couples.json
FRONT, FACE, SIDE, FOOT, TOP = -.018, .070, .380, 1.145, 3.073       # front of the steel frame, the door behind it, and the opening: half width, bottom and top
THICK, TURN = .012, 88.                              # the door: its thickness, and how far it opens, inwards on the hinges at the viewer's right
REST, HEAD, FOLDED, PLEATS = -.016, .030, .014, 7    # front of the head frame at rest, its depth, the depth of the folded bellows behind it, and their folds
DOORS_S, OPEN, BELLOWS_S = 2.5, .8, 1.25             # seconds of the two clips, and the share of the first after which the door is open
SLIDE = GAP + 2 * FRONT + (REST - FRONT) + .0005     # until the head lies against the frame of the other set
gl = lambda p: [round(float(p[0]), 5), round(float(p[2]), 5), round(-float(p[1]), 5)]
ease = lambda q: q * q * (3 - 2 * q)
def arch(w, z0, z1, r, n=5):
    """the outline of the opening: square at the foot, rounded at the top"""
    q = [(w - r + r * np.cos(t), z1 - r + r * np.sin(t)) for t in np.linspace(0, np.pi / 2, n)]; return [(-w, z0), (w, z0)] + q + [(-y, z) for y, z in q[::-1]]
def ring(d):
    """the same, d metres further out; its foot goes down less, as the frame is narrow there"""
    return arch(SIDE + d, FOOT - min(d, .042), TOP + min(d, .047), .10 + d * .3)

def prims(js, b, tri, ref):
    out = []; r = np.array(gl(ref))
    for m, T in tri.items():
        A = np.array([np.hstack([P, N]) for P, N in T]).reshape(-1, 6); A = np.round(A[:, [0, 2, 1, 3, 5, 4]] * (1, 1, -1, 1, 1, -1) - np.r_[r, 0, 0, 0], 6); u, J = np.unique(A, axis=0, return_inverse=True)
        k = next((i for i, q in enumerate(js["materials"]) if q["name"] == m), None); assert k is not None, m
        out.append({"attributes": {"POSITION": add_accessor(js, b, u[:, :3], minmax=True), "NORMAL": add_accessor(js, b, u[:, 3:])}, "indices": index(js, b, J.ravel()), "material": k})
    return out
def take_door(js, b, root, ref):
    """the triangles of the door leave the body, with their pictures"""
    out = []; mesh = js["meshes"][root["mesh"]]; r = np.array(gl(ref), np.float32)
    for p in mesh["primitives"]:
        P = raw(js, b, p["attributes"]["POSITION"]); I = raw(js, b, p["indices"]).ravel() if "indices" in p else np.arange(len(P)); T = P[I].reshape(-1, 3, 3); lo, hi = T.min(1), T.max(1)
        q = (lo[:, 0] > .025) & (hi[:, 0] < FACE + 1e-4) & (np.abs(T[:, :, 2]).max(1) < SIDE + 1e-4) & (lo[:, 1] > FOOT - 1e-4) & (hi[:, 1] < TOP + 1e-4)
        if not q.any(): continue
        old = p["attributes"]; at = []
        for keep in (q, ~q):
            u, J = np.unique(I.reshape(-1, 3)[keep].ravel(), return_inverse=True); d = {k: raw(js, b, v)[u] for k, v in old.items()}
            if keep is q: d["POSITION"] = d["POSITION"] - r
            at.append(dict(attributes={k: add_accessor(js, b, d[k], js["accessors"][v]["type"], minmax=k == "POSITION") for k, v in old.items()}, indices=index(js, b, J.ravel())) if len(u) else None)
        out.append({**p, **at[0]}); p.update(at[1]) if at[1] else p.update(gone=True)
    mesh["primitives"] = [p for p in mesh["primitives"] if not p.pop("gone", False)]; return out
def back_of_door():
    """thin, and wider round the window than the front, so that nothing of it shows while the door is shut"""
    M = Part(); O = arch(SIDE, FOOT, TOP, .10); x = FACE + THICK; W = [rrect(-.200 - d, .200 + d, 1.822 - d, 2.885 + d, .060 + d, 3) for d in (0, .012)]
    M.flat("black", O, x, 1, [W[1]]); M.tube("black", O, FACE, x); M.loft("rubber", [[(FACE, *p) for p in W[0]], [(x, *p) for p in W[1]]], True); return M.tri
def head():
    M = Part(); a, b = REST, REST + HEAD; O, H = ring(.054), ring(.006)
    M.flat("frame", O, a, -1, [H]); M.tube("frame", O, a, b); M.tube("frame", H, a, b, True); M.flat("frame", O, b, 1, [H]); return M.tri
def bellows():
    """pleats, with their backs seen from inside"""
    M = Part(); X = np.linspace(REST + HEAD + FOLDED, REST + HEAD, 2 * PLEATS + 1); R = [ring(.012 if k % 2 else .052) for k in range(len(X))]
    for (xa, ra), (xb, rb) in zip(zip(X, R), zip(X[1:], R[1:])): M.loft("gangway", [[(x, *p) for p in r] for x, r in ((xa, ra), (xb, rb))])
    return M.tri

def fit(path, reach):
    js, b = read_glb(path); root = js["nodes"][js["scenes"][0]["nodes"][0]]; name = lambda n: next((i for i, q in enumerate(js["nodes"]) if q.get("name") == n), None); hinge = np.array((FACE, -SIDE, 2.1)); kept = None
    if name("gangway_door") is not None:                                                             # made before: only what the body gave is kept of the door
        kept = [p for p in js["meshes"][js["nodes"][name("gangway_door")]["mesh"]]["primitives"] if not p.get("extras", {}).get("made")]
    js["animations"] = [a for a in js.get("animations", []) if not a["name"].startswith("gangway")]; root["extras"].pop("gangway", None)
    def put(n, P, ref, what):
        i = name(n); mesh = dict(name=n, primitives=P); node = dict(name=n, translation=gl(ref), extras=dict(gangway=what))
        if i is None: js["meshes"].append(mesh); js["nodes"].append({**node, "mesh": len(js["meshes"]) - 1}); root.setdefault("children", []).append(len(js["nodes"]) - 1); return len(js["nodes"]) - 1
        js["meshes"][js["nodes"][i]["mesh"]] = mesh; js["nodes"][i] = {**node, "mesh": js["nodes"][i]["mesh"]}; return i
    def clip(n, seconds, tracks):
        """tracks: (node, path, times, values)"""
        S, C = [], []
        for node, pth, T, V in tracks: S.append(dict(input=add_accessor(js, b, np.reshape(T, (-1, 1)), "SCALAR", None, True), output=add_accessor(js, b, V, "VEC4" if pth == "rotation" else "VEC3", None), interpolation="LINEAR")); C.append(dict(sampler=len(S) - 1, target=dict(node=node, path=pth)))
        js["animations"].append(dict(name=n, channels=C, samplers=S))
    made = [{**p, "extras": dict(made=True)} for p in prims(js, b, back_of_door(), hinge)]; d = put("gangway_door", (kept or take_door(js, b, root, hinge)) + made, hinge, {})
    u = np.linspace(0, 1, 17); turn = lambda e: np.c_[0 * e, -np.sin(np.radians(TURN * e) / 2), 0 * e, np.cos(np.radians(TURN * e) / 2)]
    clip("gangway_doors_out", DOORS_S, [(d, "rotation", np.r_[u * OPEN, 1] * DOORS_S, turn(np.r_[ease(u), 1]))]); clip("gangway_doors_in", DOORS_S * OPEN, [(d, "rotation", u * OPEN * DOORS_S, turn(ease(1 - u)))])
    doors = dict(parts=["gangway_door"], clips=["gangway_doors_out", "gangway_doors_in"], seconds=DOORS_S, openAt=round(DOORS_S * OPEN, 3)); info = {}
    if reach:
        r = np.array((REST + HEAD + FOLDED, 0, 2.1)); far = (SLIDE + FOLDED) / FOLDED; h = np.array((REST, 0, 2.1)); H = put("gangway_head", prims(js, b, head(), h), h, dict(slide=[round(-SLIDE, 4), 0, 0])); B = put("gangway", prims(js, b, bellows(), r), r, dict(stretch=round(far, 3)))
        for n, e in (("out", ease(u)), ("in", ease(1 - u))): clip(f"gangway_{n}", BELLOWS_S, [(H, "translation", u * BELLOWS_S, np.array(gl(h)) - np.outer(e * SLIDE, (1, 0, 0))), (B, "scale", u * BELLOWS_S, np.c_[1 + (far - 1) * e, 0 * e + 1, 0 * e + 1])])
        info = dict(parts=["gangway_head", "gangway"], clips=["gangway_out", "gangway_in"], seconds=BELLOWS_S)
    root["extras"]["gangway"] = {**info, "doors": doors}
    write_glb(path, js, pack(js, b)); print(path.split("/")[-1], "gangway:", ", ".join(q["name"] for q in js["nodes"] if q["name"].startswith("gangway")))
if __name__ == "__main__":
    for f in [a for a in sys.argv[1:] if a != "--bellows"]: fit(f, "--bellows" in sys.argv)
