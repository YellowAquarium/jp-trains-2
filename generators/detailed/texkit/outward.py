"""Turns every surface so that its front faces the side it is seen from: outside surfaces face out of the car, the saloon's surfaces face into it.
usage: xvfb-run -a python3 outward.py SET_DIR      (the folder that holds full, base and flat), or a list of .glb files
Shape and picture stay the same; only the order of a triangle's corners and the sign of its normals change. A surface turned the wrong way
looks right in most viewers, because the materials are two-sided, but it is shaded as if it lay in its own shadow wherever shadows are
cast: stripes, or one half of a mirrored part darker than the other. Each triangle is judged by the pixels in which it is the nearest
surface: first seen from outside the car, then (glass taken away) from points along the saloon and the cab."""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, moderngl
import flush as F, render as R
VS = """#version 330
uniform mat4 mvp; in vec3 p; in float i; flat out float id; void main(){ gl_Position = mvp * vec4(p, 1.0); id = i; }"""
FS = """#version 330
flat in float id; out vec4 f; void main(){ int k = int(id + .5); f = vec4(float(k & 255), float((k >> 8) & 255), float((k >> 16) & 255), gl_FrontFacing ? 255. : 128.) / 255.; }"""
GLASS = ("glass", "glass_inner", "cabgl")
KEEP = ("steprim",)                                         # the recess behind a folding step: the step hides it from every view, and the set's own generator has it the right way round

def tris(js, bb):
    names = [m["name"] for m in js["materials"]]; out = []
    for nd in js["nodes"]:
        if "mesh" not in nd or "sticker" in nd["name"]: continue
        t = np.array(nd.get("translation", [0, 0, 0]), float)
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            I = F.acc(js, bb, p["indices"]).ravel().astype(int); P = F.acc(js, bb, p["attributes"]["POSITION"])[I].reshape(-1, 3, 3) + t; out.append((p, names[p["material"]], I, P))
    return out

def views(lo, hi):
    c, s = (lo + hi) / 2, (hi - lo) / 2 + 0.05
    for d in [(x, y, z) for x in (-1, -.35, 0, .35, 1) for y in (-.6, 0, .5, 1) for z in (-1, 0, 1)] + [(0, -1, 0.01), (0, 1, 0.01)]:
        d = np.array(d, float); 
        if np.linalg.norm(d) < .1: continue
        d /= np.linalg.norm(d); up = np.array([0, 1.0, 0]) if abs(d[1]) < .95 else np.array([1.0, 0, 0]); r = np.cross(up, d); r /= np.linalg.norm(r); u = np.cross(d, r); w, h = (np.abs(r) * s).sum(), (np.abs(u) * s).sum()
        V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, d; V[:3, 3] = -V[:3, :3] @ (c + d * 50); P = np.diag([1 / w, 1 / h, -2 / 100, 1.0]); P[2, 3] = -1.0; W = int(np.clip(w * 160, 500, 2600)); yield P @ V, W, int(np.clip(h * 200, 400, 900))
def inside(lo, hi):
    n, f = 0.04, 60.0; P = np.diag([1.0, 1.0, (f + n) / (n - f), 0]); P[2, 3] = 2 * f * n / (n - f); P[3, 2] = -1
    for x in np.arange(lo[0] + 0.75, hi[0] - 0.4, 1.3):
        for y, z in ((1.75, 0.0), (2.45, 0.35), (2.45, -0.35)):
            for d, up in (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, 1, 0)), ((0, 1, 0), (1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (0, 1, 0)), ((0, 0, -1), (0, 1, 0))):
                fw, up = np.array(d, float), np.array(up, float); r = np.cross(fw, up); u = np.cross(r, fw); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -fw; V[:3, 3] = -V[:3, :3] @ np.array([x, y, z]); yield P @ V, 420, 420

def votes(T, vs):
    """pixels in which each triangle is the nearest surface, seen from the front and from the back"""
    n = len(T); out = np.zeros((n, 2)); c = R.ctx(); vb = c.buffer(np.c_[T.reshape(-1, 3), np.repeat(np.arange(1, n + 1), 3)].astype("f4").tobytes()); pr = c.program(vertex_shader=VS, fragment_shader=FS)
    va = c.vertex_array(pr, [(vb, "3f 1f", "p", "i")]); fb = {}
    for M, W, H in vs:
        if (W, H) not in fb: fb[W, H] = c.framebuffer([c.renderbuffer((W, H), 4)], c.depth_renderbuffer((W, H)))
        b = fb[W, H]; b.use(); b.clear(0, 0, 0, 0); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE); pr["mvp"].write(M.astype("f4").T.tobytes()); va.render()
        a = np.frombuffer(b.read(components=4), np.uint32); k = (a & 0xffffff).astype(np.int32)      # number of the triangle, and in the top byte which side of it
        out += np.bincount(k * 2 + (a <= 0xc8ffffff), minlength=2 * n + 2)[2:].reshape(n, 2)
    for b in fb.values(): b.release()
    vb.release(); va.release(); return out

def outward(path):
    js, bb = F.load(path); L = tris(js, bb); T = np.concatenate([q[3] for q in L]); G = np.concatenate([np.full(len(q[3]), q[1] in GLASS) for q in L]); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    v = votes(T, views(lo, hi)); flip = v[:, 1] > v[:, 0]; seen = v.sum(1) >= 12; o = np.where(~G)[0]; w = np.zeros_like(v); w[o] = votes(T[o], [*views(lo, hi), *inside(lo, hi)]); seen |= (v.sum(1) >= 6) & (v.min(1) == 0); k = ~seen & (w.sum(1) >= 6); flip[k] = w[k, 1] > w[k, 0]; blobs = {}; a = 0
    seen |= k; m = np.concatenate([np.full(len(q[3]), i) for i, q in enumerate(L)])                        # what no view shows goes with the triangles of its own flat surface
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; key = {}
    for i, q in enumerate(np.c_[m, np.round(n * np.sign(np.where(np.abs(n) == np.abs(n).max(1)[:, None], n, 0).sum(1))[:, None], 2) * 100, np.round(np.einsum("ij,ij->i", n, T[:, 0]) * np.sign(np.where(np.abs(n) == np.abs(n).max(1)[:, None], n, 0).sum(1)), 2) * 100].round().astype(int)): key.setdefault(tuple(q), []).append(i)
    sg = np.sign(np.where(np.abs(n) == np.abs(n).max(1)[:, None], n, 0).sum(1))
    for q in key.values():
        q = np.array(q); s = seen[q]
        if s.any() and not s.all(): t = (np.where(flip[q][s], -1, 1) * sg[q][s] * v[q][s].sum(1).clip(1)).sum(); flip[q[~s]] = sg[q[~s]] * (1 if t >= 0 else -1) < 0
    for p, name, I, P in L:
        f = flip[a:a + len(P)] & (name not in KEEP); a += len(P); at = p["attributes"]; keys = [s for s in ("POSITION", "NORMAL", "TEXCOORD_0") if s in at]; V = np.concatenate([F.acc(js, bb, at[s]) for s in keys], 1)[I].reshape(len(P), 3, -1).astype(float)
        V[f] = V[f][:, ::-1]; fn = np.cross(V[:, 1, :3] - V[:, 0, :3], V[:, 2, :3] - V[:, 0, :3]); bad = np.einsum("ijk,ik->ij", V[..., 3:6], fn) < 0; V[..., 3:6][bad] *= -1
        if not f.any() and not bad.any(): continue
        U, ix = np.unique(np.round(V.reshape(-1, V.shape[2]), 6).astype(np.float32), axis=0, return_inverse=True); c = 0
        for s in keys: w_ = 2 if s == "TEXCOORD_0" else 3; blobs[at[s]] = U[:, c:c + w_]; c += w_
        blobs[p["indices"]] = ix.ravel().astype(np.uint16 if len(U) < 65535 else np.uint32)[:, None]
    if blobs: F.store(path, js, bb, blobs)
    return int(flip.sum()), len(T), int((~seen).sum())
def one(f): return f, outward(f)
if __name__ == "__main__":
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    A = sys.argv[1:]; A = sorted(glob.glob(A[0] + "/*/*.glb") or glob.glob(A[0] + "/*.glb")) if len(A) == 1 and os.path.isdir(A[0]) else A
    with ProcessPoolExecutor(4, mp_context=mp.get_context("spawn")) as ex:
        for f, (a, b, c) in ex.map(one, A): print(f"{os.path.basename(f)}: {a} of {b} triangles turned, {c} never seen", flush=True)
