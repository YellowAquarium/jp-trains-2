"""Joins the gangways between the cars of a set, on the finished .glb files.

    python gangways.py SET_DIR [...]                   every car of a set; SET_DIR holds formation.json and its cars. The files are changed in place
    python gangways.py --out DIR SET_DIR               writes the cars to DIR instead
    python gangways.py --ends n700s SET_DIR            first builds the car ends of a full-width hood anew: end wall, bellows and door. A key of KINDS in hood_ends.py

Each gangway used to end a little short of the next car. Now its frame reaches the plane where the two cars meet, and from there a tongue runs on into the gangway of
the next car. The tongue is a little thinner than the frame on every side, so on straight track it lies inside the walls of the other frame, where nothing shows and nothing
flickers: the two read as one block. On a curve the frames part on the outer side, and the two tongues, one in the other, fill the wedge.
What counts as a gangway is the outermost flat face of the materials in JOIN, in the body of the car, at an end without a cab. Parts that move are left alone: the gangways
of cabs have clips of their own, which carry them over to the other set.

Run it after the last step that builds the body (outward.py, inner.py, coupler.py). A car that has been done is left as it is.
Axes of the file: x = 0 at the front of the car and growing to the back, y up, z across."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, shapely
from shapely.geometry import Polygon
from glbio import read_glb, write_glb, add_accessor
from coupler import Part, raw, pack, index, rrect

JOIN = ("gangway", "bellows", "gasket", "hood")             # the frames that meet
WITH = ("steel",)                                             # the coupler bar under a full-width hood: it only reaches the plane, without a tongue
SHORT = .20                                                 # metres: a frame that ends further from the plane than this is not one
TONGUE, SLIM = .12, .012                                    # how far the tongue reaches into the next car, and how much thinner it is on each side
NAMES = {"gasket": "gangway_gasket", "hood": "gangway_hood"}  # the tongue of a hood is a material of its own, so that a drawing does not count it as part of the body

def outline(T):
    """the flat piece that triangles cover, seen along the car: (z, y)"""
    q = [Polygon(t[:, [2, 1]]) for t in T]; g = shapely.union_all([a if a.is_valid else a.buffer(0) for a in q if a.area > 1e-9], grid_size=1e-5)
    return shapely.simplify(shapely.remove_repeated_points(g, 1e-4), 1e-5)

def tongue(face, x, s):
    """walls and end of the tongue on a face at x; s: 1 towards the back of the car. Triangles and their normals, in the axes of the file"""
    P, N = [], []
    def add(t, n, each=None):
        t = np.array(t, float); k = 1 if np.cross(t[1] - t[0], t[2] - t[0]) @ n > 0 else -1; P.append(t[::k]); N.append(np.array([n] * 3 if each is None else each)[::k])
    for slim in (SLIM, SLIM / 2, SLIM / 4):                 # a thin lip gets a thinner margin
        g = face.buffer(-slim, join_style="mitre")
        if g.area > .45 * face.area: break
    for q in shapely.get_parts(g):
        if q.area < 1e-5: continue
        q = shapely.geometry.polygon.orient(q)
        for r in (q.exterior, *q.interiors):
            c = np.array(r.coords)
            e = np.diff(c, axis=0); f = np.c_[np.zeros(len(e)), -e[:, 0], e[:, 1]]; f /= np.linalg.norm(f, axis=1)[:, None]; m = len(f)
            smooth = lambda i, j: f[i] if f[i] @ f[j % m] < .76 else (f[i] + f[j % m]) / np.linalg.norm(f[i] + f[j % m])       # round a bend of less than 40 degrees the light runs on
            for i, (a, b) in enumerate(zip(c, c[1:])):
                u, v = (x, a[1], a[0]), (x, b[1], b[0]); w, k = (x + s * TONGUE, b[1], b[0]), (x + s * TONGUE, a[1], a[0]); A, B = smooth(i, i - 1), smooth(i, i + 1); add((u, v, w), f[i], (A, B, B)); add((u, w, k), f[i], (A, B, A))
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(q)): add([(x + s * TONGUE, v, u) for u, v in list(t.exterior.coords)[:3]], np.array((s, 0., 0.)))
    return np.array(P).reshape(-1, 3), np.array(N).reshape(-1, 3)

def material(js, name, like):
    k = next((i for i, m in enumerate(js["materials"]) if m["name"] == name), None)
    if k is None: m = json.loads(json.dumps(js["materials"][like])); m["name"] = name; js["materials"].append(m); k = len(js["materials"]) - 1
    return k

def join(js, b, length):
    """returns what was done: {end: [(material, how far it was from the plane)]}"""
    root = js["nodes"][js["scenes"][0]["nodes"][0]]; prims = js["meshes"][root["mesh"]]["primitives"]; done = {}
    for s, x in ((-1, 0.), (1, length)):
        L = []
        for p in prims:
            m = js["materials"][p["material"]]["name"]
            if m not in JOIN + WITH or "gone" in p: continue
            P = raw(js, b, p["attributes"]["POSITION"]).astype(np.float64); far = ((P[:, 0] - x) * s).max()
            if abs(far) < SHORT: L.append((p, m, P, far))
        if not any(m in JOIN for _, m, _, _ in L): continue
        if any(f > -1e-4 for _, m, _, f in L if m in JOIN): done[s] = []; continue        # is there already, or reaches further: the gangway of a cab
        for p, m, P, far in L:
            if far > 1e-4: continue
            top = (P[:, 0] - x) * s > far - 2e-4; I = raw(js, b, p["indices"]).ravel().astype(np.int64); J = I.reshape(-1, 3); cap = J[top[J].all(1)]; a = p["attributes"]; P = P.copy(); P[top, 0] = x
            new = {k: raw(js, b, v).astype(np.float64) for k, v in a.items()}; new["POSITION"] = P
            if m in JOIN:
                q, n = tongue(outline(P[cap]), x, s)
                if NAMES.get(m, m) == m and "TEXCOORD_0" not in a:
                    I = np.r_[I, np.arange(len(q)) + len(P)]; new["POSITION"] = np.vstack([P, q]); new["NORMAL"] = np.vstack([new["NORMAL"], n])
                else:
                    k = material(js, NAMES.get(m, "gangway_" + m), p["material"]); at = {"POSITION": add_accessor(js, b, q, minmax=True), "NORMAL": add_accessor(js, b, n)}
                    if "TEXCOORD_0" in a: at["TEXCOORD_0"] = add_accessor(js, b, np.repeat(raw(js, b, a["TEXCOORD_0"])[cap.ravel()[:1]], len(q), 0), "VEC2")
                    prims.append({"attributes": at, "indices": index(js, b, np.arange(len(q))), "material": k})
            p["attributes"] = {k: add_accessor(js, b, v, js["accessors"][a[k]]["type"], minmax=k == "POSITION") for k, v in new.items()}; p["indices"] = index(js, b, I); done.setdefault(s, []).append((m, round(float(-far), 3)))
    return done

def run(d, out=None, ends=None):
    F = {c["file"]: float(c.get("length") or 20) for c in json.load(open(os.path.join(d, "formation.json")))}
    for f in sorted(x for x in os.listdir(d) if x.endswith(".glb")):
        js, b = read_glb(os.path.join(d, f)); L = F.get(f[:-4]) or body_length(js, b, F.values())
        if ends: import hood_ends; hood_ends.build(js, b, L, ends)
        r = join(js, b, L); write_glb(os.path.join(out or d, f), js, pack(js, b)); print(os.path.basename(d.rstrip("/")), f[:-4], L, {("front", "back")[s > 0]: v or "has it" for s, v in r.items()} or "no gangway")

def body_length(js, b, lengths):
    """of a car that is not in the formation: that of the other cars which its frames come close to"""
    root = js["nodes"][js["scenes"][0]["nodes"][0]]; x = max(raw(js, b, p["attributes"]["POSITION"])[:, 0].max() for p in js["meshes"][root["mesh"]]["primitives"]); return min((l for l in lengths if l > x - 1e-3), default=float(x))

if __name__ == "__main__":
    a = sys.argv[1:]; own = {k: a.pop(a.index("--" + k) + 1) for k in ("out", "ends") if "--" + k in a}
    for d in [x for x in a if not x.startswith("--")]: run(d, **own)
