"""Gives the inside of a finished car its plain interior colour.

    xvfb-run -a python3 inner.py CAR.glb [CAR.glb ...] [--out DIR] [--jobs 4]      (without --out the files are changed in place)

The walls of a cab and the leaves of the doors are single sheets, so without this their stripes, lettering and door lines show from the inside too. The script looks round
the cab and the saloon, with the doors shut and open, finds every painted surface whose back can be seen from there, and lays a plain sheet of the colour `lining` a few
millimetres behind it. That sheet has one side only: from outside it is not drawn at all, so the outside of the car stays exactly as it is, from near and from far.
It belongs to the same part as the surface it covers, so the one on a door leaf slides with the leaf.

Run it after outward.py (it goes by the side that a surface faces), before or after coupler.py. Run it again on a car that has the sheets, and they are made anew.
Flat pieces are melted together first and rounded ones thinned out, so a middle car gets 200 to 1,200 triangles more and a cab car 1,300 to 3,600, or up to 5,800 with a long nose.
"""
import argparse, os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, moderngl, shapely
from shapely.geometry import Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import flush as F, render as R, outward as O
from glbio import read_glb, write_glb, add_accessor

COLOUR = ((234, 232, 224), .65)                             # of the lining, for a car that has none: colour, roughness
DEPTH, OVER = .006, .007                                    # metres from a painted surface to the sheet behind it; how far flat sheets run on past their edges, so that no line of paint shows there
FEW = 20                                                    # fewer pixels than this, out of a hundred million, are a chink that nobody looks through
THIN = .003                                                 # how far a thinned out rounded sheet may stray
GLASS = ("glass", "glass_inner", "cabgl")
# What stays as it is: the interior's own surfaces, dark and rubber parts, lamps, displays, whatever is on the roof and under the floor. Everything else is paint
PLAIN = re.compile(r"(lining|ceiling|lightstrip|floor|carpet|doorfl|curtain|inner|cabint|cablin|g?seat[a-z]*|desk|screen|toilet|wc.*|step|steprim|sill"
                   r"|black|dark|rubber|gasket|reveal|glass.*|cabgl|gangway|bellows|hollow|shield|lampblk"
                   r"|head|headoff|tail|tailoff|lens|lamp.*|sidelamp|display.*|roof|roofbox|ac|accap|unit|aerial|antenna|mast|vent|insul|panto|carrier|gutter|hv|horn"
                   r"|bogie|wheel|equip2?|under|cover|foot|collar|damper|skirt|skirtd|rail|post|bar|coupler.*|sticker.*)$")
def label(m):
    """its name; the reveal round a door or window counts as paint where it has the colour of the livery and not that of the interior"""
    c = m.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1])[:3]; return "painted reveal" if m["name"] == "reveal" and max(c) - min(c) > .12 else m["name"]
def paints(mat):
    """which of these materials are paint. A `frame` is the outside's (the white posts of a cab front), but on a Shinkansen it belongs to the windscreen"""
    own = "cablin" in set(mat); return np.array([not (PLAIN.match(m) or own and m == "frame") for m in mat], bool)
# The interior's surfaces that one can stand on, or look down on
FLOORS = re.compile(r"(floor|carpet|doorfl|g?seat[a-z]*|desk|toilet|wc.*|inner|lining|step|sill|cablin|cabint|dark|rubber|screen)$")

def pieces(js, bb, pose=0.):
    """(node, primitive, material, points and normals of the triangles' corners) of every mesh; pose 1: with the passenger doors open"""
    out = []
    for k, n in enumerate(js["nodes"]):
        if "mesh" not in n: continue
        t = np.array(n.get("translation", [0, 0, 0]), float); d = n.get("extras", {}).get("door")
        if d: t = t + pose * np.array(d["openOffset"], float)
        a = np.radians(pose * d.get("openTurn", 0)) if d else 0; turn = np.array([[1, 0, 0], [0, np.cos(a), np.sin(a)], [0, -np.sin(a), np.cos(a)]])      # a folding step swings about its hinge
        for q in js["meshes"][n["mesh"]]["primitives"]:
            P = F.acc(js, bb, q["attributes"]["POSITION"]).astype(float); N = F.acc(js, bb, q["attributes"]["NORMAL"]).astype(float)
            I = F.acc(js, bb, q["indices"]).ravel().astype(int) if "indices" in q else np.arange(len(P))
            out.append((k, q, js["materials"][q["material"]], (P[I] @ turn if a else P[I]).reshape(-1, 3, 3) + t, (N[I] @ turn if a else N[I]).reshape(-1, 3, 3)))
    return out

def reach(o, d, T):
    """how far it is from each point o along the axis d (such as (0, -1, 0)) to the nearest triangle, and which one that is"""
    k = int(np.argmax(np.abs(d))); i, j = [a for a in range(3) if a != k]; A, B, C = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; det = B[:, i] * C[:, j] - B[:, j] * C[:, i]; no = np.where(np.abs(det) > 1e-10)[0]
    lo, hi = T.min(1), T.max(1); far, who = np.full(len(o), np.inf), np.full(len(o), -1); L, H = (np.ascontiguousarray(q[no][:, [i, j]].T) for q in (lo, hi))
    for n, p in enumerate(o):
        q = no[(L[0] <= p[i]) & (H[0] >= p[i]) & (L[1] <= p[j]) & (H[1] >= p[j])]
        if not len(q): continue
        x, y = p[i] - A[q, i], p[j] - A[q, j]; u = (x * C[q, j] - y * C[q, i]) / det[q]; v = (y * B[q, i] - x * B[q, j]) / det[q]; t = (A[q, k] + u * B[q, k] + v * C[q, k] - p[k]) * d[k]; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-5)
        if ok.any(): m = np.argmin(np.where(ok, t, np.inf)); far[n], who[n] = t[m], q[m]
    return far, who

def places(T, mat, step, rng=None):
    """points in the cab and the saloon: over something one can stand on, with walls on both sides and a roof above"""
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); xs = np.arange(lo[0] + .25, hi[0] - .15, step)
    G = np.array([(x, y, z) for x in xs for y in (.75, 1.5, 2.15, 2.8, 3.2) for z in (-1.05, -.5, 0, .5, 1.05)])
    if rng is not None: G = np.c_[rng.uniform(lo[0] + .2, hi[0] - .2, len(G)), rng.uniform(.6, 3.4, len(G)), rng.uniform(-1.25, 1.25, len(G))]
    floor = np.array([bool(FLOORS.match(m)) for m in mat]); dn, w = reach(G, (0, -1, 0), T); k = (w >= 0) & floor[w] & (dn > .05) & (dn < 2.4)
    cab = (mat == "desk").any()
    if not cab or (mat == "cablin").any():                  # the closed space behind a long nose, and small rooms at the ends of a middle car, may have no floor: one looks down on the frame there
        frame = np.array([bool(re.match(r"(under|wheel|bogie|equip2?)$", m)) for m in mat]); k |= (w >= 0) & frame[w] & (dn < 3) & (G[:, 1] > 1.4) & (G[:, 0] > (T[mat == "desk"][..., 0].max() + .3 if cab else -np.inf))
    G = G[k]
    if (mat == "desk").any():                               # and where the driver's head is
        D = T[mat == "desk"].reshape(-1, 3); x, y = D[:, 0].max(), D[:, 1].max(); H = np.array([(x + a, y + b, z) for a in (.1, .45, .8, 1.15) for b in (.2, .4, .6) for z in (-.6, -.3, 0, .3, .6)])
        if rng is not None: H = H + rng.uniform(-.12, .12, H.shape)
        G = np.concatenate([G, H])
    up, a, b, c, d = (reach(G, v, T)[0] for v in ((0, 1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)))
    return G[(up > .06) & (up < 3) & (a + b < 3.6) & (a + b > 1.2) & (np.minimum(a, b) > .06) & (np.minimum(c, d) > .06) & np.isfinite(c + d)]

def round_about(E, size=192, near=.02, far=30.):
    P = np.diag([1., 1., (far + near) / (near - far), 0]); P[2, 3] = 2 * far * near / (near - far); P[3, 2] = -1
    for e in E:
        for d, up in (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, 1, 0)), ((0, 1, 0), (1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (0, 1, 0)), ((0, 0, -1), (0, 1, 0))):
            f, up = np.array(d, float), np.array(up, float); r = np.cross(f, up); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, np.cross(r, f), -f; V[:3, 3] = -V[:3, :3] @ e; yield P @ V, size, size

def looks(js, bb, step, rng=None):
    """how many pixels show the back of each triangle, seen from inside, and how many its front"""
    L = pieces(js, bb); mat = np.concatenate([[label(m)] * len(P) for _, _, m, P, _ in L]); solid = ~np.isin(mat, GLASS); out = np.zeros((len(mat), 2)); E = None
    for pose in (0., 1.):
        T = np.concatenate([q[3] for q in pieces(js, bb, pose)])
        if E is None: E = places(T, mat, step, rng)
        out[solid] += O.votes(T[solid], round_about(E[::3] if pose else E))
    return L, mat, out[:, 1], out[:, 0]

def is_sheet(m): return m["name"] == "lining" and not m.get("doubleSided")
BAY = "steprim"                                             # the recess of a folding step
SEAM = "seam"                                               # mark of the strips of seam(), in the extras of their primitive

def seam(T, N, lo, hi):
    """which triangles of a door leaf's rubber run along its edge: narrow upright strips at lo or hi, its ends along the car"""
    x = T[:, :, 0]; n = np.abs(N.mean(1)); return (n[:, 2] > .7) & ((x.max(1) < lo + .025) | (x.min(1) > hi - .025))

# ---------------------------------------------------------------- shapes

def corners(E, n, C):
    """which of the edges E (points a, b) of a plane with the normal n are corners of the car: another surface of C goes inwards from there. A sheet must not run on past those"""
    lo, hi = C.min(1) - .0015, C.max(1) + .0015; m = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-15; steep = np.abs(m @ n) < .94; out = np.zeros(len(E), bool)
    for i, (a, b) in enumerate(E):
        for f in (.5, .15, .85, .05, .25, .35, .65, .75, .95):    # there may be a stripe on part of it only
            p = a + f * (b - a); k = np.where(steep & (lo <= p).all(1) & (hi >= p).all(1))[0]; k = k[np.abs(((p - C[k, 0]) * m[k]).sum(1)) < .0015]
            if not len(k): continue
            t = C[k]; w = np.stack([np.einsum("ij,ij->i", np.cross(t[:, (j + 1) % 3] - t[:, j], p - t[:, j]), m[k]) / (np.linalg.norm(t[:, (j + 1) % 3] - t[:, j], axis=1) + 1e-15) for j in range(3)])
            if ((w.min(0) > -.0015) & (((t - p) @ n).min(1) < -.004)).any(): out[i] = True; break
    return out

def flat(T, n, C, dark, bay=()):
    """triangles of one plane, as few larger ones: they are melted together, and seams under 2 mm close. C: every triangle of the same part of the car.
    dark: its rubber seals. Last comes which triangles reach out of the sheet with a thin tip. Before that comes a list of the edges beside those (point, point, way out): the sheet gets a dark rim there, or a flat look into the seam between two door leaves would meet paint.
    bay: triangles of an open recess in this wall, such as the one of a folding step: no sheet runs on in front of those, where it would show from outside"""
    u = np.cross(n, np.eye(3)[np.argmin(np.abs(n))]); u /= np.linalg.norm(u); w = np.cross(n, u); o = T[0, 0]; Q = np.stack([(T - o) @ u, (T - o) @ w], -1)
    wide = lambda A, d: A.buffer(d, join_style="mitre", mitre_limit=2.)
    A = wide(shapely.union_all([wide(Polygon(q), .001) for q in Q]), -.001).simplify(8e-4); A = wide(wide(A, -.003), .003).simplify(8e-4)
    def on(r):
        """a ring with each side moved out by OVER, but for those that are corners of the car"""
        P = np.array(shapely.geometry.polygon.orient(Polygon(r)).exterior.coords)[:-1]; E = np.roll(P, -1, 0) - P; l = np.linalg.norm(E, axis=1); P = P[l > 1e-4]
        if len(P) < 3: return None
        E = np.roll(P, -1, 0) - P; E /= np.linalg.norm(E, axis=1)[:, None]; W = o + P[:, :1] * u + P[:, 1:] * w; go = np.where(corners(list(zip(W, np.roll(W, -1, 0))), n, C), 0, OVER); out = []
        for i in range(len(P)):                              # each point goes to where its two moved sides meet; out is to the right, as the ring runs anticlockwise
            e, f, d, c = E[i - 1], E[i], go[i - 1], go[i]; x = e[0] * f[1] - e[1] * f[0]
            if abs(x) < .1: out.append(P[i] + np.array([f[1], -f[0]]) * min(c, d))
            else: out.append(P[i] + (e * c - f * d) / x)
        out = np.array(out)
        for i in range(len(P)):
            j = (i + 1) % len(P); a, b = W[i], W[j]; m = (a + b) / 2
            if go[i] and len(dark) and abs(b[1] - a[1]) > .9 * np.linalg.norm(b - a) and ((dark.min(1) - .004 <= m) & (dark.max(1) + .004 >= m)).all(1).any(): rims.append((*(o + q[0] * u + q[1] * w for q in (out[i], out[j])), E[i][1] * u - E[i][0] * w))
        return out
    parts, rims = [], []
    for g in shapely.get_parts(A):
        if g.geom_type != "Polygon" or g.area < 1e-6: continue
        p = on(g.exterior); q = Polygon(p) if p is not None else g
        if not q.is_valid or abs(q.area - Polygon(g.exterior).area) > .02 * g.length: q = Polygon(g.exterior)
        for h in g.interiors: q = q.difference(wide(Polygon(h), -OVER) if not corners([(o + h.coords[0][0] * u + h.coords[0][1] * w, o + h.coords[1][0] * u + h.coords[1][1] * w)], n, C)[0] else Polygon(h))
        parts.append(q)
    A = shapely.union_all(parts)
    gone = []
    for t in bay:                                            # its back, its walls and what stands in it, put into this plane straight across the car
        d = (o - t) @ n
        if abs(n[2]) > .9 and d.min() > -.02 and d.max() < .12 and d.max() > .02:
            p = Polygon(np.stack([((q := t + np.outer(d / n[2], (0, 0, 1))) - o) @ u, (q - o) @ w], -1))
            if p.area > 1e-8: gone.append(wide(p, 5e-4))
    if gone: A = wide(wide(A.difference(shapely.union_all(gone).simplify(3e-4)), -5e-4), 5e-4)
    A = shapely.set_precision(A, 1e-4); V, I = [], []; at = {}
    for g in shapely.get_parts(A):
        if g.geom_type != "Polygon" or g.area < 1e-6: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            if t.area < 1e-8: continue
            q = list(t.exterior.coords)[:3]; q = q[::-1] if t.exterior.is_ccw else q      # clockwise seen from outside: its front looks inwards
            for p in q:
                if p not in at: at[p] = len(V); V.append(o + u * p[0] + w * p[1])
            I.append([at[p] for p in q])
    return np.array(V).reshape(-1, 3), np.array(I, int).reshape(-1, 3), rims, np.array([Polygon(q).difference(A).area > 3e-6 for q in Q])

def thin(V, I):
    """a rounded sheet with fewer triangles: a corner goes into its neighbour where the surface moves less than THIN; the sheet's edges and creases keep their course"""
    I = [tuple(t) for t in I]; faces = dict(enumerate(I)); of = {}
    for k, t in faces.items():
        for v in t: of.setdefault(v, set()).add(k)
    nor = lambda t: np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); err = np.zeros(len(V)); again = True
    def edge(v):
        """neighbours of v across the edges that only one triangle has"""
        c = {}
        for k in of[v]:
            for u in faces[k]:
                if u != v: c[u] = c.get(u, 0) + 1
        return c, [u for u, n in c.items() if n != 2]
    while again:
        again = False
        for v in sorted(of, key=lambda v: len(of[v])):
            if not of.get(v): continue
            c, rim = edge(v)
            if len(rim) not in (0, 2): continue
            old = [nor(faces[k]) for k in of[v]]; old = [n / (np.linalg.norm(n) + 1e-15) for n in old]; m = np.sum(old, 0); m /= np.linalg.norm(m) + 1e-15
            if min(n @ m for n in old) < .82: continue
            best = None
            for u in rim or c:
                if rim:
                    a, b = V[rim[0]], V[rim[1]]; q = b - a; d = np.linalg.norm(V[v] - a - q * np.clip((V[v] - a) @ q / (q @ q + 1e-15), 0, 1))
                    if d > THIN / 2 or (len(edge(u)[1]) != 2): continue
                new = [tuple(u if x == v else x for x in faces[k]) for k in of[v] if u not in faces[k]]; N = [nor(t) for t in new]
                if not new or min(np.linalg.norm(n) for n in N) < 1e-7: continue
                N = [n / np.linalg.norm(n) for n in N]
                if min(n @ m for n in N) < .8: continue
                if len(set(c) & set(edge(u)[0])) > (1 if rim else 2): continue              # or two triangles would fall together
                h = max(abs((V[v] - V[t[0]]) @ n) for t, n in zip(new, N)); s = err[v] + h
                if s < THIN and (best is None or s < best[0]): best = (s, u)
            if not best: continue
            s, u = best; err[u] = max(err[u], s); again = True
            for k in list(of.pop(v)):
                t = faces[k]
                if u in t:
                    for x in t: of.get(x, set()).discard(k)
                    del faces[k]
                else: faces[k] = tuple(u if x == v else x for x in t); of[u].add(k)
    return np.array(list(faces.values()), int).reshape(-1, 3)

def rounded(T):
    """triangles of rounded surfaces, their fronts outside: the sheet behind them"""
    U, ix = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True); near = cKDTree(U).query_pairs(.0015, output_type="ndarray")
    _, w = connected_components(coo_matrix((np.ones(len(near)), (near[:, 0], near[:, 1])), (len(U), len(U))), directed=False); U = np.stack([np.bincount(w, U[:, k]) for k in range(3)], 1) / np.bincount(w)[:, None]; I = w[ix.ravel()].reshape(-1, 3)      # points under 1.5 mm apart are one
    I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]
    if not len(I): return None                              # nothing but specks
    I = np.unique(np.array([np.roll(t, -np.argmin(t)) for t in I]), axis=0)
    n = np.cross(U[I[:, 1]] - U[I[:, 0]], U[I[:, 2]] - U[I[:, 0]]); N = np.zeros_like(U)
    for k in range(3): np.add.at(N, I[:, k], n)
    m = N[I].sum(1) - 3 * n; back = np.einsum("ij,ij->i", m, n) < -.8 * np.linalg.norm(m, axis=1) * np.linalg.norm(n, axis=1); I[back] = I[back][:, ::-1]        # a sliver that faces the wrong way in the file
    for k in range(3): np.add.at(N, I[back][:, k], -2 * n[back])
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15; J = thin(U, I)[:, ::-1]; V = U - N * DEPTH; f = np.cross(V[J[:, 1]] - V[J[:, 0]], V[J[:, 2]] - V[J[:, 0]]); a = f / (np.linalg.norm(f, axis=1)[:, None] + 1e-15); own = [[] for _ in V]
    for k, t in enumerate(J):
        for v in t: own[v].append(k)
    C = np.array([[*V[v], *(lambda q: q / (np.linalg.norm(q) + 1e-15))(sum(f[j] for j in own[v] if a[j] @ a[k] > .8))] for k, t in enumerate(J) for v in t]); C, ix = np.unique(C.round(5), axis=0, return_inverse=True)      # smooth, but for the creases
    return C[:, :3], C[:, 3:], ix.reshape(-1, 3)

def sheet(T, N, C, dark, own=None, bay=()):
    """points, normals and triangles of the sheet behind the triangles T, whose corners have the normals N, then the triangles of its rims with their normals; C, dark: see flat; own: which of T get one more of their own; bay: see flat"""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); k = a > 1e-9; own = np.zeros(k.sum(), bool) if own is None else own[k]; T, N, n = T[k], N[k], n[k] / a[k][:, None]
    if not len(T): return None
    small = a[k] < .004                                     # a sliver that faces the other way than all round it: its sheet would lie outside
    if small.any():
        near = cKDTree(T.reshape(-1, 3)).query_pairs(.0015, output_type="ndarray"); _, w = connected_components(coo_matrix((np.ones(len(near)), (near[:, 0], near[:, 1])), (3 * len(T), 3 * len(T))), directed=False)
        m = np.zeros((w.max() + 1, 3)); np.add.at(m, w, np.repeat(n * a[k][:, None], 3, 0)); m = m[w].reshape(-1, 3, 3).sum(1) - 3 * n * a[k][:, None]; m /= np.linalg.norm(m, axis=1)[:, None] + 1e-15
        f = small & (np.einsum("ij,ij->i", m, n) < -.8); T, N, n = T.copy(), N.copy(), n.copy(); T[f], n[f] = T[f][:, ::-1], -n[f]; N[f] = n[f][:, None]
    rim = []; bent = (np.einsum("ijk,ik->ij", N, n) < np.cos(np.radians(1.5))).any(1); out = []; key = {}
    for i in np.where(~bent)[0]:
        d = n[i] @ T[i].mean(0)
        for q in key:
            if q[:3] @ n[i] > .99998 and abs(q[3] - d) < 6e-4: key[q].append(i); break
        else: key[Plane((*n[i], d))] = [i]
    for q, g in list(key.items()):                          # a facet of a rounded surface
        area = a[k][g].sum() / 2
        if area < .015: bent[g] = True; del key[q]
    bent |= own
    for q, g in key.items():
        V, I, rims, tips = flat(T[g], np.array(q[:3]) / np.linalg.norm(q[:3]), C, dark, bay)
        bent[np.array(g)[tips]] = True                      # these get one more of their own
        if len(I): out.append((V - np.array(q[:3]) * DEPTH, np.tile(-np.array(q[:3]), (len(V), 1)), I))
        for p0, p1, way in rims:
            Q = np.array([p0, p1, p1 - np.array(q[:3]) * DEPTH, p0 - np.array(q[:3]) * DEPTH]); J = np.array([[0, 1, 2], [0, 2, 3]])
            rim += [(Q[j], np.tile(way, (3, 1))) for j in (J if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ way > 0 else J[:, ::-1])]
    if bent.any():
        q = rounded(T[bent])
        if q and len(dark) and out:                               # a door leaf: the rounded part ends where the flat ones do
            x = np.concatenate([p[0][:, 0] for p in out]); lo, hi = x.min(), x.max(); q[0][:, 0] = np.where(q[0][:, 0] < lo + .02, lo, np.where(q[0][:, 0] > hi - .02, hi, q[0][:, 0]))
        if q: out.append(q)
    if not out: return None
    at = np.cumsum([0] + [len(q[0]) for q in out]); return np.concatenate([q[0] for q in out]), np.concatenate([q[1] for q in out]), np.concatenate([q[2] + k for q, k in zip(out, at)]), rim

class Plane(tuple):
    def __getitem__(s, k): q = tuple.__getitem__(s, k); return np.array(q) if isinstance(k, slice) else q

# ---------------------------------------------------------------- the car

def strip(js):
    """the car without the sheets of an earlier run (their data stays behind until the file is packed, see pack)"""
    for m in js["meshes"]: m["primitives"] = [q for q in m["primitives"] if not is_sheet(js["materials"][q["material"]]) and not q.get("extras", {}).get(SEAM)]

def pack(js, bb):
    """drops the lists that nothing uses any more, and keeps the rest byte for byte and in order"""
    used = {i for m in js["meshes"] for q in m["primitives"] for i in [*q["attributes"].values(), *([q["indices"]] if "indices" in q else [])]} | {i for a in js.get("animations", []) for s in a["samplers"] for i in (s["input"], s["output"])}
    if len(used) == len(js["accessors"]): return js, bb
    A = sorted(used); to = {a: k for k, a in enumerate(A)}; js["accessors"] = [js["accessors"][a] for a in A]
    for m in js["meshes"]:
        for q in m["primitives"]:
            q["attributes"] = {k: to[v] for k, v in q["attributes"].items()}
            if "indices" in q: q["indices"] = to[q["indices"]]
    for a in js.get("animations", []):
        for s in a["samplers"]: s["input"], s["output"] = to[s["input"]], to[s["output"]]
    views = sorted({a["bufferView"] for a in js["accessors"]} | {i["bufferView"] for i in js.get("images", [])}); to = {v: k for k, v in enumerate(views)}; out = bytearray(); new = []
    for v in views:
        q = dict(js["bufferViews"][v]); d = bb[q.get("byteOffset", 0):q.get("byteOffset", 0) + q["byteLength"]]
        while len(out) % 4: out += b"\0"
        q["byteOffset"] = len(out); out += d; new.append(q)
    js["bufferViews"] = new
    for x in js["accessors"] + js.get("images", []): x["bufferView"] = to[x["bufferView"]]
    return js, out

def covered(chosen, L, deep=.035):
    """which of the chosen triangles have a face of the car's own close behind them, all over; and which faces of paint those are"""
    T = np.concatenate([q[3] for q in L]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; lo, hi = T.min(1) - .001, T.max(1) + .001; out = np.zeros(len(T), bool); own = np.zeros(len(T), bool); mat = np.concatenate([[label(q[2])] * len(q[3]) for q in L]); paint = paints(mat); use = ~np.isin(mat, GLASS)
    for i in np.where(chosen)[0]:
        k0 = np.where(use & (lo <= T[i].max(0) + deep).all(1) & (hi >= T[i].min(0) - deep).all(1) & (n @ n[i] < -.9))[0]
        if not len(k0): continue
        c = T[i].mean(0); hit = []
        for p in (c, *(.1 * c + .9 * T[i])):
            q = p - n[i] * deep; k = k0[(lo[k0] <= np.maximum(p, q)).all(1) & (hi[k0] >= np.minimum(p, q)).all(1)]; A = T[k]; m = n[k]
            if not len(k): break
            t = ((A[:, 0] - p) * m).sum(1) / (m @ -n[i]); h = p - n[i] * t[:, None]; ok = (t > DEPTH) & (t < deep)
            for j in range(3): ok &= (np.cross(A[:, (j + 1) % 3] - A[:, j], h - A[:, j]) * m).sum(1) > -1e-9
            if not ok.any(): break
            hit.append(k[ok][np.argmin(t[ok])])
        else: out[i] = True; own[hit] = True
    flat = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); k = np.concatenate([np.full(len(q[3]), q[0]) for q in L])
    for j in np.unique(k[chosen]):                         # a door that has an inner face of its own: that one covers its edges too
        w = chosen & (k == j)
        if flat[w & out].sum() > .9 * flat[w].sum(): out |= w
    return out, own & paint & (np.abs(n[:, 2]) > .7)       # those of side walls and doors only: the back of a display box over the windscreen stays black

def low(lo, hi):
    """views from beside the car, a little above the ground: what they see of the inside of its foot"""
    n, f = .5, 60.; P = np.diag([1.6 / 1.2 / 2.2, 1.6, (f + n) / (n - f), 0]); P[2, 3] = 2 * f * n / (n - f); P[3, 2] = -1
    for x in np.linspace(lo[0], hi[0], 9):
        for z in (-8., -4.5, 4.5, 8.):
            for turn in (-.5, 0, .5):
                e = np.array([x, .35, z]); d = np.array([turn, .06, -np.sign(z)]); d /= np.linalg.norm(d); r = np.cross(d, (0, 1, 0)); r /= np.linalg.norm(r); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, np.cross(r, d), -d; V[:3, 3] = -V[:3, :3] @ e; yield P @ V, 1320, 600

def add(js, bb, chosen, L, seen=None, inward=None, lids=()):
    """a sheet behind each chosen triangle, in the node the triangle belongs to; seen: those that show all the same, which get one more of their own; inward: those whose front is seen from inside, and next to never from outside; lids: see chinks()"""
    look = next((k for k, m in enumerate(js["materials"]) if is_sheet(m)), None)
    if look is None:
        own = next((m["pbrMetallicRoughness"] for m in js["materials"] if m["name"] == "lining"), None) or dict(baseColorFactor=[round(((c / 255 + .055) / 1.055) ** 2.4, 4) for c in COLOUR[0]] + [1.0], metallicFactor=0.0, roughnessFactor=COLOUR[1])
        js["materials"].append(dict(name="lining", pbrMetallicRoughness=dict(own))); look = len(js["materials"]) - 1
    hid, skin = covered(chosen, L); chosen = chosen & ~hid; skin = skin & inward if inward is not None else skin & False; parts, a = {}, 0
    for k, _, m, P, N in L:
        c = chosen[a:a + len(P)]; o = np.zeros(len(P), bool) if seen is None else seen[a:a + len(P)]; w = skin[a:a + len(P)]; a += len(P); move = np.array(js["nodes"][k].get("translation", [0, 0, 0]), float)
        if c.any(): parts.setdefault(k, []).append((P[c] - move, N[c], o[c]))
        if w.any(): parts.setdefault(k, []).append((P[w][:, ::-1] - move, -N[w][:, ::-1], o[w]))         # the car's own inner face of a door or a wall: the sheet goes in front of it
    for k, P in lids: move = np.array(js["nodes"][k].get("translation", [0, 0, 0]), float); parts.setdefault(k, []).append((P - move, np.tile([0., 0, np.sign(P[..., 2].mean())], (len(P), 3, 1)), np.zeros(len(P), bool)))
    users = {}
    for n in js["nodes"]:
        if "mesh" in n: users[n["mesh"]] = users.get(n["mesh"], 0) + 1
    total, have = 0, {}
    def once(kind, a, make):
        """the same list is kept once, for all door leaves alike"""
        q = (kind, a.shape, a.tobytes())
        if q not in have: have[q] = make()
        return have[q]
    def order(i):
        while len(bb) % 4: bb.append(0)
        js["bufferViews"].append(dict(buffer=0, byteOffset=len(bb), byteLength=i.nbytes, target=34963)); bb.extend(i.tobytes())
        js["accessors"].append(dict(bufferView=len(js["bufferViews"]) - 1, componentType=5123 if i.dtype == np.uint16 else 5125, count=int(i.size), type="SCALAR")); return len(js["accessors"]) - 1
    for k, q in parts.items():
        move = np.array(js["nodes"][k].get("translation", [0, 0, 0]), float); C = np.concatenate([P for j, _, _, P, _ in L if j == k]) - move; dark = [P for j, _, m, P, _ in L if j == k and m["name"] in ("black", "rubber")] if "door" in js["nodes"][k].get("extras", {}) else []
        bay = np.concatenate([np.zeros((0, 3, 3)), *(P - move for j, _, m, P, _ in L if j == k and m["name"] == BAY)])
        S = sheet(np.concatenate([p for p, _, _ in q]), np.concatenate([n for _, n, _ in q]), C, np.concatenate(dark) - move if dark else dark, np.concatenate([o for _, _, o in q]), bay); mesh = js["nodes"][k]["mesh"]; assert users[mesh] == 1, "two parts share a mesh"
        if not S: continue
        V, N = (np.round(a, 4).astype(np.float32) + np.float32(0) for a in S[:2]); i = S[2].astype(np.uint16 if len(V) < 65535 else np.uint32); total += len(i)
        at = dict(POSITION=once("place", V, lambda: add_accessor(js, bb, V, minmax=True)), NORMAL=once("way", N, lambda: add_accessor(js, bb, N)))
        js["meshes"][mesh]["primitives"].append(dict(attributes=at, indices=once("order", i, lambda: order(i)), material=look, mode=4))
        if not len(dark): continue
        ends = [np.concatenate([p for p, _, _ in q])[:, :, 0].min(), np.concatenate([p for p, _, _ in q])[:, :, 0].max()]     # the paint may run on under the rubber between two leaves: from inside that is dark too
        rim = S[3]                                          # dark as the rubber it stands beside, or it would show as a light line from far away outside
        for last, (j, prim, m, P, N) in enumerate([x for x in L if x[0] == k and x[2]["name"] in ("black", "rubber")], 1 - len(dark)):
            f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); c = seam(P - move, N, *ends) & (np.linalg.norm(f, axis=1) > 1e-9)
            if c.any():                                         # only where paint does run on under it
                T = np.concatenate([p for p, _, _ in q]); lo, hi = T.min(1) + .0015, T.max(1) - .0015; c[c] = [((lo[:, :2] < p.max(0)[:2]) & (hi[:, :2] > p.min(0)[:2])).all(1).any() for p in P[c] - move]
            if not c.any() and (last < 0 or not rim): continue
            f = f[c] / np.linalg.norm(f[c], axis=1)[:, None]; V = ((P[c] - move) - f[:, None] * .002)[:, ::-1].reshape(-1, 3); X_ = np.repeat(-f, 3, 0)
            if rim: V, X_ = np.concatenate([V, *(p for p, _ in rim)]), np.concatenate([X_, *(w for _, w in rim)]); rim = []
            U, ix = np.unique(np.c_[V, X_].round(4).astype(np.float32) + np.float32(0), axis=0, return_inverse=True); i = ix.ravel().astype(np.uint16); total += len(i) // 3; at = dict(POSITION=once("place", U[:, :3].copy(), lambda: add_accessor(js, bb, U[:, :3], minmax=True)), NORMAL=once("way", U[:, 3:].copy(), lambda: add_accessor(js, bb, U[:, 3:])))
            if "TEXCOORD_0" in prim["attributes"]:
                I = F.acc(js, bb, prim["indices"]).ravel().astype(int) if "indices" in prim else np.arange(3 * len(P)); t = F.acc(js, bb, prim["attributes"]["TEXCOORD_0"])[I].reshape(-1, 3, 2)[c if c.any() else slice(None)].mean((0, 1)); at["TEXCOORD_0"] = add_accessor(js, bb, np.tile(t, (len(U), 1)), "VEC2")
            js["meshes"][mesh]["primitives"].append(dict(attributes=at, indices=once("order", i, lambda: order(i)), material=prim["material"], mode=4, extras={SEAM: True}))
    return total

def astray(sure, maybe, L):
    """which of maybe are part of the same surface as one of sure, corner to corner, but face the other way"""
    T = np.concatenate([q[3] for q in L]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; node = np.concatenate([np.full(len(q[3]), q[0]) for q in L]); on = np.where(sure | maybe)[0]; out = np.zeros(len(T), bool)
    if not maybe.any(): return out
    V = (T[on] + 100. * node[on][:, None, None]).reshape(-1, 3); near = cKDTree(V).query_pairs(.0015, output_type="ndarray"); a, b = on[near[:, 0] // 3], on[near[:, 1] // 3]; a, b = np.r_[a, b], np.r_[b, a]; dot = (n[a] * n[b]).sum(1); known = sure.copy()
    for _ in range(60):
        way = np.where(out[a], -1, 1) * dot; k = known[a] & maybe[b] & ~known[b]; turn = np.zeros(len(T), bool); keep = turn.copy(); turn[b[k & (way < -.9)]] = True; keep[b[k & (way > .9)]] = True; new = turn & ~keep
        if not (new.any() or (keep & ~known).any()): break
        out |= new; known |= new | keep
    return out

def chinks(js, L, low):
    """low: paint under the floor that is seen from inside, but would show from beside the track if it got a sheet. It is seen past the edge of the floor in a doorway, so that chink gets a lid,
    which looks upwards and is not drawn from below. As flat triangles that look down, each with the node it goes into"""
    T = np.concatenate([q[3] for q in L]); node = np.concatenate([np.full(len(q[3]), q[0]) for q in L]); F_ = [q[3] for q in L if q[2]["name"] == "floor"]; out = []
    if not low.any() or not F_: return out
    F_ = np.concatenate(F_).reshape(-1, 3); z = np.abs(F_[:, 2]).max(); W = np.where(low)[0]
    for k in sorted({q[0] for q in L if "door" in js["nodes"][q[0]].get("extras", {})}):
        P = T[node == k].reshape(-1, 3); a, b, s = P[:, 0].min() - .25, P[:, 0].max() + .25, np.sign(P[:, 2].mean()); w = W[(T[W][..., 0].min(1) < b) & (T[W][..., 0].max(1) > a) & (T[W][..., 2].mean(1) * s > z - .05)]
        if not len(w): continue
        y = T[w][..., 1].max() + .01; e = np.abs(T[w][..., 2]).max() + .002      # just over the top of that paint, from under the floor to the wall
        c = [(a, y, s * (z - .02)), (b, y, s * (z - .02)), (b, y, s * e), (a, y, s * e)]; q = np.array([[c[0], c[1], c[2]], [c[0], c[2], c[3]]]); q = q if s > 0 else q[:, ::-1]; assert (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 1] < 0).all(); out.append((int(node[w[0]]), q))
    return out

def behind_glass(which, T, mat, deep=.08):
    """which of them stand close behind a window, such as a display box: what is seen from outside there is not the outside of the car"""
    G = T[np.isin(mat, GLASS)]; out = np.zeros(len(T), bool)
    if not len(G): return out
    A, B, C = G[:, 0], G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]; n = np.cross(B, C)
    for i in np.where(which)[0]:
        d = -np.cross(T[i, 1] - T[i, 0], T[i, 2] - T[i, 0]); d /= np.linalg.norm(d) + 1e-15; e = T[i].mean(0) - A; f = -(n @ d); f[np.abs(f) < 1e-14] = 1e-14; t = (n * e).sum(1) / f; q = np.cross(d, e); u, v = -(C * q).sum(1) / f, (B * q).sum(1) / f
        out[i] = ((t > 0) & (t < deep) & (np.minimum(u, v) >= -.01) & (u + v <= 1.01)).any()
    return out

def islands(T):
    """the corner points of each group of triangles that hang together"""
    P = T.reshape(-1, 3); near = cKDTree(P).query_pairs(.0015, output_type="ndarray"); I = np.arange(len(P)).reshape(-1, 3); e = np.concatenate([near, I[:, :2], I[:, 1:]]); n, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P), len(P))), directed=False)
    return [P[c == i] for i in range(n)]

def whole(chosen, may, L):
    """chosen, and the small triangles between them that no view caught: all three corners are those of chosen ones. They would stay behind as flecks of paint"""
    T = np.concatenate([q[3] for q in L]).reshape(-1, 3) + np.repeat(np.concatenate([np.full(len(q[3]), 100. * q[0]) for q in L]), 3)[:, None]; w = np.where(np.repeat(may, 3))[0]; near = cKDTree(T[w]).query_pairs(.0015, output_type="ndarray")
    _, c = connected_components(coo_matrix((np.ones(len(near)), (near[:, 0], near[:, 1])), (len(w), len(w))), directed=False); I = c.reshape(-1, 3); on = chosen[may]
    for _ in range(3):
        v = np.zeros(c.max() + 1, bool); v[I[on].ravel()] = True; on = on | v[I].all(1)
    out = chosen.copy(); out[may] = on; return out

def inner(path, dst=None, log=print):
    js, bb = read_glb(path); size = os.path.getsize(path); strip(js); js, bb = pack(js, bb); L, mat, n, front = looks(js, bb, .7); paint = paints(mat); leaf = np.concatenate([np.full(len(q[3]), "door" in js["nodes"][q[0]].get("extras", {})) for q in L]); Y = np.concatenate([q[3][..., 1] for q in L]); floor = [q[3][..., 1].min() for q in L if q[2]["name"] == "floor"]; above = Y.max(1) > (min(floor) - .02 if floor else 0)     # what lies wholly under the floor could be seen from outside, under the car: such a triangle gets a sheet only where that is not so
    T = np.concatenate([q[3] for q in L]); solid = ~np.isin(mat, GLASS); under = np.zeros((len(mat), 2)); under[solid] = O.votes(T[solid], low(T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)))
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); out = np.zeros((len(mat), 2)); out[solid] = O.votes(T[solid], [*O.views(lo, hi), *low(lo, hi)])
    wrong = paint & (out[:, 1] > 20 + 5 * out[:, 0]) & (front >= n); wrong |= astray(paint & above & (n > FEW), paint & ~wrong & (front > np.maximum(FEW, n)) & (out[:, 0] < 5 + .2 * front), L); a = 0      # its back is the side seen from outside: turned round for all that follows
    pane = behind_glass(wrong, T, mat)
    for m in np.unique(mat[wrong]): w = wrong & (mat == m); wrong &= ~w | ((w.sum() > 2) & (pane[w].mean() < .5))      # one or two alone are part of a box as well
    for i, (k, q, m, P, N) in enumerate(L): w = wrong[a:a + len(P)]; a += len(P); P, N = P.copy(), N.copy(); P[w], N[w] = P[w][:, ::-1], -N[w][:, ::-1]; L[i] = (k, q, m, P, N)
    n, front = np.where(wrong, front, n), np.where(wrong, n, front); out[wrong] = out[wrong][:, ::-1]; inward = (out[:, 0] < .2 * front) & (front > 10 * FEW); above |= np.where(wrong, under[:, 0], under[:, 1]) < 3; above &= ~((mat == "cabroof") & (np.abs(T[..., 2]).min(1) > .9) & (np.ptp(T[..., 1], axis=1) < .03))     # nor the eaves of a cab roof, which show from beside the track
    steps = np.concatenate([np.full(len(q[3]), "openTurn" in js["nodes"][q[0]].get("extras", {}).get("door", {})) for q in L])      # a folding step is outside altogether, and so is the strip of the wall between its recess and the floor
    B = T[(mat == BAY) & ~leaf]
    if len(B):
        for x0, x1, y, s in {(*P[:, [0]].min(0).round(2), *P[:, [0]].max(0).round(2), P[:, 1].max().round(3), np.sign(P[:, 2].mean())) for P in islands(B)}:
            steps |= (T[..., 0].min(1) > x0 - .02) & (T[..., 0].max(1) < x1 + .02) & (T[..., 1].min(1) > y - .002) & (T[..., 1].max(1) < min(floor, default=y) + .002) & (T[..., 2].mean(1) * s > 1)
    above &= ~steps; lids = chinks(js, L, paint & ~above & ~steps & (n > 5 * FEW) & (T[..., 1].max(1) < min(floor, default=0)))
    chosen = paint & above & (leaf | (n > FEW)); rng = np.random.default_rng(7)
    import copy
    seen = np.zeros(len(mat), bool)
    for turn in range(3):
        chosen = whole(chosen, paint & above, L)
        J, B = copy.deepcopy(js), bytearray(bb); total = add(J, B, chosen, L, seen, inward, lids); _, m2, n2, f2 = looks(J, B, .9, rng); p2 = paints(m2); left = np.where(wrong[paint], f2[p2], n2[p2]); assert len(left) == paint.sum()
        more = np.zeros(len(mat), bool); more[np.where(paint)[0][left > FEW]] = True; more &= above; past = np.zeros(len(mat), bool); past[np.where(paint)[0][left > 10 * FEW]] = True; past &= chosen & ~leaf & ~seen; more &= ~chosen
        if not more.any() and not past.any(): break
        seen |= past
        chosen |= more                                      # found from the other places
    write_glb(dst or path, J, B); w = np.where(paint)[0]
    return dict(car=os.path.basename(path), triangles=len(mat), sheets=total, of=int(chosen.sum()), turns=turn + 1, left=int(left.sum()), left_by={str(m): int(left[mat[w] == m].sum()) for m in np.unique(mat[w][left > FEW])}, found=sorted({str(m) for m in mat[chosen]}), bytes=(size, os.path.getsize(dst or path)))
def one(a): return inner(*a)

if __name__ == "__main__":
    import multiprocessing as mp
    ap = argparse.ArgumentParser(); ap.add_argument("cars", nargs="+"); ap.add_argument("--out"); ap.add_argument("--jobs", type=int, default=4); o = ap.parse_args()
    if o.out: os.makedirs(o.out, exist_ok=True)
    A = [(c, os.path.join(o.out, os.path.basename(c)) if o.out else None) for c in o.cars]
    with mp.get_context("spawn").Pool(min(o.jobs, len(A))) as pool:
        for r in pool.imap(one, A): print(r, flush=True)
