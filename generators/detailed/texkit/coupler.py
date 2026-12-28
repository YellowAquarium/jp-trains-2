"""The tight-lock coupler of ordinary (not Shinkansen) sets, as a part of its own that goes onto finished cars.

    python coupler.py KIND CAR.glb [CAR.glb ...]            KIND: a key of KINDS below. Run it last, after outward.py. The files are changed in place.
    python coupler.py KIND CAR.glb --face -0.27 --z 0.88    for a set of the same kind with its face elsewhere

Seen from the front it is a flat upright face with a tapered square pole on the left half and the matching hole on the right half. So two of the same
part, one turned round, fit into each other: the poles go in and the flat faces touch. The electric coupler under it has roll covers that meet at the same plane.
What it does to a car: it takes the old coupler blocks out (`old`: material and box) and adds a node `coupler` with its own mesh, whose materials all start with
`coupler_`. The rest of the car stays as it is. Run it again on a car that has the part, and the part is made anew.

Axes: metres, x = 0 at the front of the car and growing to the back, +y on the left as you look at the front, z above the rail. In the file: (x, z, -y).
Two sets with their faces at x = F stand 2 x -F apart when they are coupled ("gap" in viewer/couples.json), and the pole reaches the hole POLE metres before that."""
import sys
import numpy as np
from glbio import read_glb, write_glb, get_accessor, add_accessor

POLE, DEEP, HEIGHT = 0.19, 0.205, 0.88                      # length of the pole, depth of the hole, middle of the coupler above the rail
MATS = {"coupler_body": ((112, 114, 119), .25, .5), "coupler_face": ((126, 86, 68), .3, .55), "coupler_pole": ((176, 178, 180), .5, .38), "coupler_hollow": ((20, 20, 22), 0, .9),
        "coupler_box": ((98, 102, 109), .15, .5)}
ANY = (-9, 1.4, -.6, .6, .3, 1.1)
# face: x of the flat face. end: rear end of the drawbar. head: length of the head, longer than DEEP. box: half width, bottom and top of the electric coupler. covers: middle height, radius, half width and
# middle y of each roll cover; without a box there is no electric coupler. shiny: covers of bare metal. old: what goes, as (material, x0, x1, y0, y1, z0, z1)
_e257 = dict(face=-.27, end=1.12, box=(.23, .43, .69), covers=[(.565, .080, .155, .0)], old=[("coupler", -.5, 1.3, -.18, .18, .6, 1.06), ("dark", -.32, -.18, -.18, .18, .46, .98), ("equip2", -.31, .07, -.24, .24, .41, .77)])
KINDS = {"e257": _e257, "e259": dict(_e257, box=(.21, .43, .69)),
         "e131": dict(face=-.22, end=.62, box=(.26, .258, .69), covers=[(.505, .092, .165, .015), (.335, .078, .165, .015)], old=[]),          # the wide E131 sets, whose generator leaves the coupler to this script
         "e231": dict(face=-.25, end=.62, box=(.205, .45, .69), covers=[(.575, .085, .165, .0)], shiny=True, old=[("equip2", -.15, .16, -.22, .22, .38, 1.03), ("dark", -.07, .47, -.145, .145, .52, .95), ("black", .01, .03, -.13, .01, .76, .95)]),
         "223": dict(face=0., end=.84, head=.22, box=(.21, .37, .69), covers=[(.565, .085, .155, .0)], shiny=True, old=[("coupler", -.1, .6, -.2, .2, .4, 1.02), ("dark", .1, .56, -.27, .27, .71, .93)])}

# The E233 family and the E531. The skirts leave a little less room for the electric coupler there
KINDS["e233"] = dict(KINDS["e231"], box=(.205, .485, .69), covers=[(.588, .075, .165, .0)], old=[("equip2", -.14, .06, -.17, .17, .68, 1.03), ("dark", -.06, .465, -.13, .08, .76, .96), ("black", .02, .07, -.13, .01, .76, .96)])
# Cars 8 and 9 of the E233-0 of 8 + 4 cars: a bigger electric coupler, over the lower plate of their skirts
KINDS["e233-500"] = dict(KINDS["e233"], box=(.245, .41, .69), covers=[(.545, .088, .16, .0)], shiny=False)
# The E217: face and posts of the old coupler stand a little lower. The E235-1000: an electric coupler with two rows, one over the other
KINDS["e217"] = dict(KINDS["e231"], old=[("equip2", -.12, .16, -.23, .23, .38, 1.03), ("dark", -.04, .465, -.15, .15, .52, .94), ("black", .04, .06, -.13, .01, .74, .94)])
KINDS["e235"] = dict(KINDS["e231"], box=(.21, .497, .69), covers=[(.641, .044, .16, .0), (.546, .044, .16, .0)], old=[("equip2", -.21, .06, -.17, .17, .70, 1.05), ("dark", -.14, .465, -.13, .08, .78, .97), ("black", -.06, -.04, -.13, .01, .78, .97)])
KINDS.update({f"{k}-plain": dict(KINDS[k], box=None) for k in ("e231", "e233", "e217", "e131")})            # cab cars without an electric coupler, such as car 1 of the E231-1000

def rrect(y0, y1, z0, z1, r, n=3):
    """rounded rectangle, anticlockwise with y to the right and z up"""
    r = min(r, (y1 - y0) / 2 - 1e-4, (z1 - z0) / 2 - 1e-4)
    return [(cy + r * np.cos(t), cz + r * np.sin(t)) for cy, cz, a in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)) for t in np.radians(a + np.linspace(0, 90, n + 1))]

class Part:
    def __init__(s): s.tri = {}
    def add(s, m, P, N=None):
        """a triangle whose front is on the side of its normal; N: smooth normals of the corners"""
        P = np.array(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); l = np.linalg.norm(n)
        if l < 1e-10: return
        N = np.array([n / l] * 3 if N is None else N, float)
        if (N.sum(0) @ n) < 0: P, N = P[::-1], N[::-1]
        s.tri.setdefault(m, []).append((P, N))
    def flat(s, m, outline, x, look, holes=()):
        """a plane piece at x with holes in it, looking to the front (-1) or the back (1)"""
        import shapely
        from shapely.geometry import Polygon
        for g in shapely.constrained_delaunay_triangles(Polygon(outline, [list(h) for h in holes])).geoms: s.add(m, [(x, *p) for p in list(g.exterior.coords)[:3]], [(look, 0, 0)] * 3)
    def loft(s, m, rings, inside=False, crease=40):
        """a skin over rings of points (x, y, z) with the same count. Edges sharper than `crease` degrees stay sharp round the ring; lengthwise it is smooth."""
        R = np.array(rings, float); k, n = R.shape[:2]; mid = R.mean(1); F = np.zeros((k - 1, n, 3))
        for i in range(k - 1):
            for j in range(n):
                a, b, c, d = R[i, j], R[i, (j + 1) % n], R[i + 1, (j + 1) % n], R[i + 1, j]; v = np.cross(c - a, d - b); v = v / (np.linalg.norm(v) + 1e-12); o = (a + b + c + d) / 4 - (mid[i] + mid[i + 1]) / 2; F[i, j] = v * (1 if v @ o >= 0 else -1) * (-1 if inside else 1)
        lim = np.cos(np.radians(crease))
        def nor(i, j, fi, fj):
            f = F[fi, fj]; q = [F[a, b % n] for a in (i - 1, i) if 0 <= a < k - 1 for b in (j - 1, j)]; v = sum(w for w in q if w @ f > lim); return v / np.linalg.norm(v)
        for i in range(k - 1):
            for j in range(n):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; P = [R[a, b % n] for a, b in q]; N = [nor(a, b, i, j) for a, b in q]
                for t in ((0, 1, 2), (0, 2, 3)): s.add(m, [P[u] for u in t], [N[u] for u in t])
    def tube(s, m, outline, x0, x1, inside=False): s.loft(m, [[(x, *p) for p in outline] for x in (x0, x1)], inside)

def build(face, end, box, covers, z=HEIGHT, head=.30, shiny=False, **_):
    M = Part(); F = face; up = lambda O: [(y, v + z) for y, v in O]
    # the face: a plate with a narrower tab above and below for the air pipes, with the hole and the pipes really cut out
    O = up([(-.158, -.128), (-.112, -.136), (-.096, -.170), (.096, -.170), (.112, -.136), (.158, -.128), (.158, .128), (.112, .136), (.096, .170), (-.096, .170), (-.112, .136), (-.158, .128)])
    hole = up(rrect(-.137, .0, -.088, .088, .012)); ring = lambda r, v, n=14: [(r * np.cos(t), z + v + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]; pipes = [ring(.024, v) for v in (-.136, .136)]
    band = [up([(-.158, s * .098), (.158, s * .098), (.158, s * .128), (.112, s * .136), (.096, s * .170), (-.096, s * .170), (-.112, s * .136), (-.158, s * .128)]) for s in (-1, 1)]
    slim = lambda b: [(y * (1 - .004 / .158), z + (v - z) * (1 - .004 / .170 if abs(v - z) > .1 else 1)) for y, v in b]                 # see E
    for b, p in zip(band, pipes): M.flat("coupler_face", slim(b), F, -1, [p])
    M.flat("coupler_body", slim(up([(-.158, -.098), (.158, -.098), (.158, .098), (-.158, .098)])), F, -1, [hole]); 
    E = [(y * (1 - .004 / .158), z + (v - z) * (1 - .004 / .170)) for y, v in O]                                           # the face itself is a touch smaller: a fine groove shows where two of them meet
    for i, p in enumerate(O):
        q, e, f = O[i - 1], E[i], E[i - 1]; n = np.array((0, p[1] - q[1], q[0] - p[0])); n /= np.linalg.norm(n); m = "coupler_body" if abs(p[0]) > .15 and abs(q[0]) > .15 else "coupler_face"
        for w, d in ([(F + .005, *q), (F + .005, *p), (F + .045, *p), (F + .045, *q)], n), ([(F, *f), (F, *e), (F + .005, *p), (F + .005, *q)], n - (1, 0, 0)): d = d / np.linalg.norm(d); [M.add(m, [w[k] for k in t], [d] * 3) for t in ((0, 1, 2), (0, 2, 3))]
    M.flat("coupler_body", O, F + .045, 1, [up(rrect(-.146, .146, -.126, .126, .02))])
    for p, v in zip(pipes, (-.136, .136)): M.tube("coupler_hollow", p, F, F + .008, True); M.flat("coupler_pole", p, F + .008, -1, [ring(.012, v)]); M.flat("coupler_hollow", ring(.012, v), F + .009, -1)
    R = [[(F + a, *p) for p in up(rrect(y0, y1, -h, h, .012))] for a, y0, y1, h in ((0, -.137, 0, .088), (.09, -.137, 0, .088), (DEEP, -.095, -.025, .050))]; M.loft("coupler_hollow", R, True); M.flat("coupler_hollow", [p[1:] for p in R[-1]], F + DEEP, -1)
    # the pole: its inner side runs along the middle, all sides draw in to a blunt tip
    S = [(0, .004, .133, .084, .014), (.055, .004, .133, .084, .015), (.080, .005, .129, .081, .017), (.105, .010, .120, .074, .020), (.130, .019, .107, .063, .021), (.152, .030, .093, .049, .021), (.170, .041, .081, .034, .018), (.183, .051, .071, .019, .010), (POLE, .058, .064, .007, .003)]
    R = [[(F - a, *p) for p in up(rrect(y0, y1, -h, h, r, 4))] for a, y0, y1, h, r in S]; M.loft("coupler_pole", R, crease=50); M.flat("coupler_pole", [p[1:] for p in R[-1]], F - POLE, -1)
    # the head behind the face, drawing in to the drawbar, and the drawbar
    H = [(.045, .146, .126), (head, .146, .126), (head + .10, .066, .066), (end - F, .066, .066)]; M.loft("coupler_body", [[(F + a, *p) for p in up(rrect(-w, w, -h, h, .02 if a <= head else .045))] for a, w, h in H], crease=30); M.flat("coupler_body", up(rrect(-.066, .066, -.066, .066, .045)), end, 1)
    if not box: return M.tri
    # electric coupler: a box with roll covers in front, hung from the head
    w, z0, z1 = box; out = max(c[1] for c in covers) * .55; B = rrect(-w, w, z0, z1, .025, 2); x0 = F + .003 + out; x1 = x0 + .25; M.flat("coupler_box", B, x0, -1); M.tube("coupler_box", B, x0, x1); M.flat("coupler_box", B, x1, 1)
    for sd in (-1, 1): Q = rrect(sd * .10 - .03, sd * .10 + .03, z1 - .01, z - .12, .004, 1); M.tube("coupler_body", Q, F + .10, F + .20)
    for c, r, hw, y in covers:
        d = x0 + r - out; t = np.arccos(np.clip((d - x0) / r, -1, 1)); T = np.linspace(-t, t, 9); m = "coupler_pole" if shiny else "coupler_box"; C = [(d - r * np.cos(a), c + r * np.sin(a), (-np.cos(a), 0, np.sin(a))) for a in T]
        for (xa, za, na), (xb, zb, nb) in zip(C, C[1:]):
            P = [(xa, y - hw, za), (xa, y + hw, za), (xb, y + hw, zb), (xb, y - hw, zb)]; N = [na, na, nb, nb]
            for q in ((0, 1, 2), (0, 2, 3)): M.add(m, [P[u] for u in q], [N[u] for u in q])
            for sd in (-1, 1): M.add(m, [(x0, y + sd * hw, c), (xa, y + sd * hw, za), (xb, y + sd * hw, zb)], [(0, sd, 0)] * 3)
        M.box("coupler_pole", x0 - .022, x0, y + hw + .008, y + hw + .034, c - .014, c + .014)                    # its catch
    return M.tri
def _box(s, m, x0, x1, y0, y1, z0, z1): O = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; s.tube(m, O, x0, x1); s.flat(m, O, x0, -1); s.flat(m, O, x1, 1)
Part.box = _box

SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}; KIND = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
def raw(js, b, i):
    a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]; t = KIND[a["componentType"]]; n = SIZE[a["type"]]; assert "byteStride" not in v
    return np.frombuffer(bytes(b), t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
def pack(js, b):
    """leaves only what is used in the file"""
    use = {p["attributes"][k] for m in js["meshes"] for p in m["primitives"] for k in p["attributes"]} | {p["indices"] for m in js["meshes"] for p in m["primitives"] if "indices" in p} | {s[k] for a in js.get("animations", []) for s in a["samplers"] for k in ("input", "output")}
    order = sorted(use); acc = [js["accessors"][i] for i in order]; new = {o: i for i, o in enumerate(order)}; views = sorted({a["bufferView"] for a in acc} | {i["bufferView"] for i in js.get("images", []) if "bufferView" in i}); out = bytearray(); V = []; at = {}
    for v in views:
        q = dict(js["bufferViews"][v]); o = q.get("byteOffset", 0)
        while len(out) % 4: out += b"\0"
        q["byteOffset"] = len(out); out += b[o:o + q["byteLength"]]; at[v] = len(V); V.append(q)
    for a in acc: a["bufferView"] = at[a["bufferView"]]
    for i in js.get("images", []):
        if "bufferView" in i: i["bufferView"] = at[i["bufferView"]]
    for m in js["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: new[v] for k, v in p["attributes"].items()}
            if "indices" in p: p["indices"] = new[p["indices"]]
    for a in js.get("animations", []):
        for s in a["samplers"]: s["input"], s["output"] = new[s["input"]], new[s["output"]]
    js["accessors"], js["bufferViews"] = acc, V; return out

def fit(path, kind, **own):
    K = {**KINDS[kind], **own}; js, b = read_glb(path); gone = {}; root = js["nodes"][js["scenes"][0]["nodes"][0]]; had = [i for i, n in enumerate(js["nodes"]) if n.get("name") == "coupler"]
    if not had:
        for p in js["meshes"][root["mesh"]]["primitives"]:
            for m, x0, x1, y0, y1, z0, z1 in K["old"]:
                if js["materials"][p["material"]]["name"] != m: continue
                P = raw(js, b, p["attributes"]["POSITION"]); I = raw(js, b, p["indices"]).ravel() if "indices" in p else np.arange(len(P)); T = P[I].reshape(-1, 3, 3); lo, hi = T.min(1), T.max(1)
                out = (lo[:, 0] >= x0) & (hi[:, 0] <= x1) & (lo[:, 1] >= z0) & (hi[:, 1] <= z1) & (lo[:, 2] >= -y1) & (hi[:, 2] <= -y0); J = I.reshape(-1, 3)[~out].ravel(); gone[m] = gone.get(m, 0) + int(out.sum())
                if not out.any(): continue
                if not len(J): p["gone"] = True; continue
                u, J = np.unique(J, return_inverse=True); old = p["attributes"]; p["attributes"] = {k: add_accessor(js, b, raw(js, b, v)[u], js["accessors"][v]["type"], minmax=k == "POSITION") for k, v in old.items()}; p["indices"] = index(js, b, J)
        q = js["meshes"][root["mesh"]]; q["primitives"] = [p for p in q["primitives"] if not p.pop("gone", False)]
        assert all(gone.get(o[0], 0) for o in K["old"]), (path, "an old block was not found", gone)
    prims = []; count = 0
    for m, T in build(**K).items():
        (c, metal, rough) = MATS[m]; k = next((i for i, q in enumerate(js["materials"]) if q["name"] == m), None); q = {"name": m, "pbrMetallicRoughness": {"baseColorFactor": [round(float((v / 255) ** 2.2), 4) for v in c] + [1.0], "metallicFactor": metal, "roughnessFactor": rough}}
        if k is None: js["materials"].append(q); k = len(js["materials"]) - 1
        else: js["materials"][k] = q
        A = np.round(np.array([np.hstack([P, N]) for P, N in T]).reshape(-1, 6), 5); A = A[:, [0, 2, 1, 3, 5, 4]] * (1, 1, -1, 1, 1, -1); u, J = np.unique(A, axis=0, return_inverse=True); count += len(T)
        prims.append({"attributes": {"POSITION": add_accessor(js, b, u[:, :3], minmax=True), "NORMAL": add_accessor(js, b, u[:, 3:])}, "indices": index(js, b, J.ravel()), "material": k})
    if had: js["meshes"][js["nodes"][had[0]]["mesh"]]["primitives"] = prims
    else: js["meshes"].append({"name": "coupler", "primitives": prims}); js["nodes"].append({"name": "coupler", "mesh": len(js["meshes"]) - 1}); root.setdefault("children", []).append(len(js["nodes"]) - 1)
    write_glb(path, js, pack(js, b)); print(path.split("/")[-1], "coupler", count, "triangles; taken out:", gone)
def index(js, b, J):
    while len(b) % 4: b += b"\0"
    t = np.uint16 if J.max() < 65535 else np.uint32; d = J.astype(t).tobytes(); js["bufferViews"].append({"buffer": 0, "byteOffset": len(b), "byteLength": len(d), "target": 34963}); b += d
    js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1, "componentType": 5123 if t is np.uint16 else 5125, "count": len(J), "type": "SCALAR"}); return len(js["accessors"]) - 1

if __name__ == "__main__":
    a = sys.argv[1:]; own = {k: float(a.pop(a.index("--" + k) + 1)) for k in ("face", "end", "z") if "--" + k in a}
    for f in [x for x in a[1:] if not x.startswith("--")]: fit(f, a[0], **own)
