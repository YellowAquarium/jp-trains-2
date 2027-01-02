"""Car ends of a Shinkansen set: what stands inside the full-width hood between two cars. Used by gangways.py --ends KEY.

A hood alone is only the outer skin. Behind it there are the end wall of the body, the bellows that people walk through, a steel plate to walk on, and the end door with its
frame, window and handle. This puts them on finished cars, at every end that has a hood, and takes out what stood in their place (a black plate, a plain panel).
The door is there from inside as well, on the end panel of the vestibule.
The parts are a node `car_ends` with its own mesh, and their materials all start with `gangway`. Run it again on a car that has them, and they are made anew.

The bellows reach the plane where the two cars meet, on the bottom of a fold, and a tongue runs on into those of the next car, as in gangways.py.
Axes as in coupler.py: metres, x = 0 at the front of the car, +y on the left as you look at the front, z above the rail. In the file: (x, z, -y)."""
import numpy as np, shapely
from shapely.geometry import Polygon, box
from glbio import add_accessor
from coupler import Part, raw, index, rrect

MATS = {"gangway": ((26, 26, 28), 0, .9), "gangway_plate": ((150, 153, 158), .5, .45), "gangway_door": ((206, 208, 210), .25, .45), "gangway_frame": ((138, 142, 148), .4, .45),
        "gangway_glass": ((24, 31, 36), .2, .12), "gangway_handle": ((38, 40, 44), .3, .6), "gangway_wall": ((226, 225, 219), .05, .5), "gangway_fitting": ((236, 236, 232), .1, .5)}
# wall: distance of the end wall from the plane. bellows: half width, bottom and top. walk: the same of the passage inside. door: half width, bottom and top of the leaf. old: flat pieces that
# go, as (material, from, to) measured from the plane. pale: the dark end wall is made anew in the pale colour, down to this height. skin: the hood gets its inner side. fittings: brackets on the wall
KINDS = {"n700s": dict(wall=.25, bellows=(.62, .97, 3.30), walk=(.53, 1.235, 3.215), door=(.43, 1.30, 3.13), old=[("rubber", .0, .07), ("lining", .2495, .2505)], skin=True, fittings=True),
         "e5": dict(wall=.28, bellows=(.60, 1.14, 3.27), walk=(.51, 1.235, 3.185), door=(.42, 1.30, 3.10), old=[("lining", .27, .278)], pale=.80),
         "e6": dict(wall=.25, bellows=(.58, 1.14, 3.22), walk=(.49, 1.265, 3.135), door=(.41, 1.33, 3.05), old=[("lining", .24, .248)], pale=.80)}
FOLD, FOLDS, REACH, SLIM = .028, 3, .12, .012                      # depth and number of the folds, length of the tongue and how much thinner it is
RIM = .04                                                          # the edge of a pale wall stays dark, so that no light line shows round the hood

def door(M, x, s, half, z0, z1):
    """the end door on a wall at x, looking towards s"""
    F = rrect(-half - .055, half + .055, z0 - .004, z1 + .055, .05); O = rrect(-half, half, z0 - .002, z1, .03); a, b = x + s * .030, x + s * .012
    M.tube("gangway_frame", F, x, a); M.flat("gangway_frame", F, a, s, [O]); M.tube("gangway_frame", O, a, b, True)
    W = rrect(-.13, .13, z0 + .78, z1 - .20, .05); V = rrect(-.155, .155, z0 + .755, z1 - .175, .07); H = rrect(half - .135, half - .075, z0 + .82, z0 + 1.14, .025)
    M.flat("gangway_door", O, b, s, [V, H]); M.flat("gangway_frame", V, b, s, [W]); M.tube("gangway_frame", W, b, b - s * .006, True); M.flat("gangway_glass", W, b - s * .006, s)
    M.tube("gangway_handle", H, b, b - s * .008, True); M.flat("gangway_handle", H, b - s * .008, s)

def bellows(M, x, s, K):
    """x: the plane. s: 1 at the back of the car"""
    h, z0, z1 = K["bellows"]; w, a0, a1 = K["walk"]; W = K["wall"]; ring = lambda d, t: [(x - s * d, y, z) for y, z in rrect(-h + t, h - t, z0 + t, z1 - t, .10)]
    R = [ring(0, FOLD)]; step = W / FOLDS
    for k in range(FOLDS): R += [ring(step * (k + .28), 0), ring(step * (k + .72), 0), ring(step * (k + 1), FOLD)]
    M.loft("gangway", R, crease=20); I = rrect(-w, w, a0, a1, .07); M.tube("gangway", I, x, x - s * W, True); E = [p[1:] for p in R[0]]; M.flat("gangway", E, x, s, [I])
    t = FOLD + SLIM; T = rrect(-h + t, h - t, z0 + t, z1 - t, .10); J = rrect(-w - SLIM, w + SLIM, a0 - SLIM, a1 + SLIM, .07)
    M.tube("gangway", T, x, x + s * REACH); M.tube("gangway", J, x, x + s * REACH, True); M.flat("gangway", T, x + s * REACH, s, [J])
    f = K["door"][1]; M.box("gangway_plate", *sorted((x - s * W, x - s * .002)), -w + .05, w - .05, a0 + .012, f - .004)

def brackets(M, x, s):
    for v in (-1, 1):
        for z in (1.62, 2.62): M.box("gangway_fitting", *sorted((x, x + s * .03)), v * 1.03 - .09, v * 1.03 + .09, z - .012, z + .012)            # steps for the staff
        M.box("gangway_fitting", *sorted((x, x + s * .015)), v * 1.02 - .10, v * 1.02 + .10, 2.15, 2.36); M.box("gangway_fitting", *sorted((x + s * .015, x + s * .11)), v * 1.02 - .045, v * 1.02 + .045, 2.20, 2.31)

def cut(js, b, p, keep):
    J = raw(js, b, p["indices"]).ravel().reshape(-1, 3)[keep].ravel()
    if not len(J): return False
    u, J = np.unique(J, return_inverse=True); p["attributes"] = {k: add_accessor(js, b, raw(js, b, v)[u], js["accessors"][v]["type"], minmax=k == "POSITION") for k, v in p["attributes"].items()}; p["indices"] = index(js, b, J); return True

def build(js, b, length, kind):
    from gangways import outline
    K = KINDS[kind]; root = js["nodes"][js["scenes"][0]["nodes"][0]]; mesh = js["meshes"][root["mesh"]]; M = Part(); name = lambda p: js["materials"][p["material"]]["name"]
    tris = lambda p: raw(js, b, p["attributes"]["POSITION"]).astype(float)[raw(js, b, p["indices"]).ravel().reshape(-1, 3)]
    for s, x in ((-1, 0.), (1, length)):
        d = lambda T: (x - T[..., 0]) * s                                                                   # distance from the plane, into the car
        face = [T[(abs(d(T)) < 1e-3).all(1)] for p in mesh["primitives"] if name(p) in ("hood", "gasket") for T in [tris(p)]]; face = [T for T in face if len(T)]
        if not face: continue                                                                               # a cab
        flip = lambda g: shapely.transform(g, lambda c: c * (-1, 1))                                         # outline() measures across in the axes of the file
        for p in list(mesh["primitives"]):
            T = tris(p); m = name(p); D = d(T); hit = np.zeros(len(T), bool)
            for q, lo, hi in K["old"]:
                if q == m: hit |= (D > lo).all(1) & (D < hi).all(1)
            if m == "under" and "pale" in K:
                w = (abs(D - K["wall"]) < 1e-3).all(1)
                if w.any():
                    hit |= w; g = shapely.make_valid(flip(outline(T[w]))).buffer(.002, join_style="mitre").buffer(-.002, join_style="mitre")          # closes hairline cracks between its triangles
                    up = shapely.intersection(g.buffer(-RIM, join_style="mitre"), box(-3, K["pale"], 3, 9), grid_size=1e-5)
                    for n, part in (("gangway_wall", up), ("under", shapely.difference(g, up, grid_size=1e-5))):
                        for q in shapely.get_parts(part): M.flat(n, list(q.exterior.coords)[:-1], x - s * K["wall"], s, [list(r.coords)[:-1] for r in q.interiors])
            if hit.any() and not cut(js, b, p, ~hit): mesh["primitives"].remove(p)
        if K.get("skin"):
            g = flip(outline(np.concatenate(face))); r = max(shapely.get_parts(g), key=lambda q: q.area).interiors[0]; M.tube("gangway_wall", list(r.coords)[:-1], x, x - s * (K["wall"] - .001), True)
        bellows(M, x, s, K); door(M, x - s * K["wall"], s, *K["door"])
        if K.get("fittings"): brackets(M, x - s * K["wall"], s)
        # inside: on the panel that ends the vestibule, where there is one
        L = [T[q] for p in mesh["primitives"] if name(p) == "lining" for T in [tris(p)] for q in [(np.ptp(T[..., 0], 1) < 1e-3) & (d(T).min(1) > K["wall"] - .01) & (d(T).max(1) < 1.4)]]; L = np.concatenate(L) if L else np.zeros((0, 3, 3)); best = None
        for a in np.unique(np.round(d(L)[:, 0], 3)) if len(L) else ():
            t = L[abs(d(L)[:, 0] - a) < 1e-3]
            if np.ptp(t[..., 2]) > 2 and np.ptp(t[..., 1]) > 1.5 and (best is None or a < best + .02): best = a
        if best is not None: door(M, x - s * (best + .001), -s, K["door"][0], K["door"][1], K["door"][2] - .07)
    had = [n for n in js["nodes"] if n.get("name") == "car_ends"]; prims = []
    for m, T in M.tri.items():
        k = next((i for i, q in enumerate(js["materials"]) if q["name"] == m), None)
        if m in MATS:
            c, metal, rough = MATS[m]; q = {"name": m, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [round(float((v / 255) ** 2.2), 4) for v in c] + [1.0], "metallicFactor": metal, "roughnessFactor": rough}}
            if k is None: js["materials"].append(q); k = len(js["materials"]) - 1
            else: js["materials"][k] = q
        A = np.round(np.array([np.hstack([P, N]) for P, N in T]).reshape(-1, 6), 5)[:, [0, 2, 1, 3, 5, 4]] * (1, 1, -1, 1, 1, -1); u, J = np.unique(A, axis=0, return_inverse=True)
        prims.append({"attributes": {"POSITION": add_accessor(js, b, u[:, :3], minmax=True), "NORMAL": add_accessor(js, b, u[:, 3:])}, "indices": index(js, b, J.ravel()), "material": k})
    if had: old = js["meshes"][had[0]["mesh"]]["primitives"]; js["meshes"][had[0]["mesh"]]["primitives"] = sorted(prims + [p for p in old if name(p) not in M.tri], key=name)
    else: js["meshes"].append({"name": "car_ends", "primitives": sorted(prims, key=name)}); js["nodes"].append({"name": "car_ends", "mesh": len(js["meshes"]) - 1}); root.setdefault("children", []).append(len(js["nodes"]) - 1)
    return sum(len(t) for t in M.tri.values())
