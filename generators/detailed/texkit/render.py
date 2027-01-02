"""Tiny offscreen GLB renderer (moderngl, run under xvfb-run) for previews and silhouettes.
Reads the .glb files written by the train generators (non-indexed triangles, POSITION/NORMAL, one mesh)."""
import json, struct, math
import numpy as np
import moderngl
from PIL import Image

def to_srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def turned(P, N, door, doors):
    """Corners and normals of a door part that swings about its hinge, such as a folding step (extras.door.openTurn, degrees about the length of the car): doors 0 to 1"""
    a = math.radians(doors * (door or {}).get("openTurn", 0))
    if not a: return P, N
    m = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]], np.float32); return P @ m, N @ m

def load_glb(path, doors=0.0, sides=("left", "right")):
    """Reads every mesh node, applying the node translations. doors: 0 = closed, 1 = fully open, for the passenger
    door leaves on the given sides (each opens by extras.door.openOffset; the root node is the car's origin)."""
    data = open(path, "rb").read()
    jl, _ = struct.unpack_from("<II", data, 12)
    js = json.loads(data[20:20 + jl])
    bo = 20 + jl + 8
    binb = data[bo:]
    def acc(i):
        a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        if a["componentType"] == 5126:
            return np.frombuffer(binb, np.float32, a["count"] * n, off).reshape(-1, n)
        dt = {5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        return np.frombuffer(binb, dt, a["count"], off)
    nodes = js.get("nodes") or [dict(mesh=i) for i in range(len(js["meshes"]))]
    out = []
    for nd in nodes:
        if "mesh" not in nd: continue
        t = np.array(nd.get("translation", [0, 0, 0]), np.float32)
        ex = nd.get("extras", {}).get("door")
        moved = doors if ex and ex.get("side") in sides else 0
        if moved: t = t + doors * np.array(ex["openOffset"], np.float32)
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            P, N = turned(acc(p["attributes"]["POSITION"]), acc(p["attributes"]["NORMAL"]), ex, moved)
            if "indices" in p:
                idx = acc(p["indices"]); P = P[idx]; N = N[idx]
            mat = js["materials"][p["material"]]
            pbr = mat.get("pbrMetallicRoughness", {})
            bc = pbr.get("baseColorFactor", [1, 1, 1, 1])
            em = mat.get("emissiveFactor")
            out.append(dict(name=mat.get("name", ""), P=np.array(P, np.float32) + t, N=np.array(N, np.float32),
                            col=to_srgb(em if em else bc[:3]), alpha=bc[3], emissive=bool(em),
                            metal=pbr.get("metallicFactor", 0.0)))
    tris = sum(len(o["P"]) // 3 for o in out)
    return out, tris

def place(parts, dx=0.0, flip=False, carlen=20.0):
    res = []
    for o in parts:
        P = o["P"].copy(); N = o["N"].copy()
        if flip:
            P[:, 0] = carlen - P[:, 0]; P[:, 2] = -P[:, 2]; N[:, 0] *= -1; N[:, 2] *= -1
        P[:, 0] += dx
        res.append(dict(o, P=P, N=N))
    return res

VS = """#version 330
uniform mat4 mvp; in vec3 in_p; in vec3 in_n; out vec3 v_n; out vec3 v_p;
void main(){ gl_Position = mvp*vec4(in_p,1.0); v_n = in_n; v_p = in_p; }"""
FS = """#version 330
uniform vec3 col; uniform float alpha; uniform int emis; uniform int flat_; uniform vec3 eye; uniform vec3 L1; uniform vec3 L2; uniform float metal; uniform float camlight;
in vec3 v_n; in vec3 v_p; out vec4 f;
void main(){
  if(flat_==1){ f = vec4(col,1.0); return; }
  if(emis==1){ f = vec4(col,1.0); return; }
  vec3 n = normalize(v_n); vec3 V = normalize(eye - v_p); if(dot(n,V)<0.0) n=-n;
  float d = 0.62*max(dot(n,L1),0.0) + 0.22*max(dot(n,L2),0.0);
  float sky = 0.30 + 0.10*n.y + camlight*max(dot(n,V),0.0);
  vec3 c = col*(sky+d);
  vec3 H = normalize(L1+V); c += metal*0.25*pow(max(dot(n,H),0.0),24.0);
  f = vec4(c, alpha);
}"""

def look_at(eye, tgt, up=(0, 1, 0)):
    eye, tgt, up = map(lambda v: np.array(v, float), (eye, tgt, up))
    f = tgt - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    M = np.eye(4); M[0, :3] = s; M[1, :3] = u; M[2, :3] = -f
    M[:3, 3] = -M[:3, :3] @ eye
    return M

def persp(fov, aspect, n, f):
    t = 1 / math.tan(math.radians(fov) / 2)
    M = np.zeros((4, 4)); M[0, 0] = t / aspect; M[1, 1] = t; M[2, 2] = (f + n) / (n - f); M[2, 3] = 2 * f * n / (n - f); M[3, 2] = -1
    return M

def ortho(l, r, b, t, n, f):
    M = np.eye(4); M[0, 0] = 2 / (r - l); M[1, 1] = 2 / (t - b); M[2, 2] = -2 / (f - n)
    M[0, 3] = -(r + l) / (r - l); M[1, 3] = -(t + b) / (t - b); M[2, 3] = -(f + n) / (f - n)
    return M

_ctx = None
def ctx():
    global _ctx
    if _ctx is None: _ctx = moderngl.create_standalone_context()
    return _ctx

def render(parts, W, H, view, proj, eye, bg=(0.93, 0.94, 0.96), ss=2, flat=None, skip_glass=False, camlight=0.0):
    """flat: None for shaded, or an RGB triple to draw every triangle in one colour (silhouette)."""
    c = ctx()
    fbo = c.simple_framebuffer((W * ss, H * ss), components=4, samples=0)
    fbo.use(); fbo.clear(*bg, 1.0)
    c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE)
    prog = c.program(vertex_shader=VS, fragment_shader=FS)
    mvp = (proj @ view).astype("f4")
    prog["mvp"].write(mvp.T.tobytes())
    prog["eye"].value = tuple(map(float, eye))
    l1 = np.array([0.45, 0.80, 0.55]); l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.6, 0.3, -0.5]); l2 /= np.linalg.norm(l2)
    prog["L1"].value = tuple(l1); prog["L2"].value = tuple(l2)
    prog["flat_"].value = 1 if flat is not None else 0
    prog["camlight"].value = camlight
    order = sorted(parts, key=lambda o: o["alpha"] < 1)
    for o in order:
        if flat is not None and skip_glass and o["alpha"] < 1: continue
        blend = o["alpha"] < 1 and flat is None
        if blend:
            c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; c.depth_mask = False
        else:
            c.disable(moderngl.BLEND); c.depth_mask = True
        vb = c.buffer(np.hstack([o["P"], o["N"]]).astype("f4").tobytes())
        va = c.vertex_array(prog, [(vb, "3f 3f", "in_p", "in_n")])
        prog["col"].value = tuple(map(float, flat if flat is not None else o["col"]))
        prog["alpha"].value = 1.0 if flat is not None else float(o["alpha"])
        prog["emis"].value = 1 if o["emissive"] else 0
        prog["metal"].value = float(o["metal"])
        va.render(moderngl.TRIANGLES)
        va.release(); vb.release()
    c.depth_mask = True
    img = Image.frombytes("RGBA", fbo.size, fbo.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM).convert("RGB")
    fbo.release()
    return img.resize((W, H), Image.LANCZOS) if ss > 1 else img

def three_quarter(parts, W=1600, H=900, tgt=(4.0, 2.0, 0.0), eye=(-9.0, 4.2, 11.5), fov=32, bg=(0.93, 0.94, 0.96), camlight=0.0):
    return render(parts, W, H, look_at(eye, tgt), persp(fov, W / H, 0.1, 400), eye, bg=bg, camlight=camlight)

def ortho_view(parts, kind, W, H, x0, x1, y0, y1, flat=None, bg=(1, 1, 1), skip_glass=False, camlight=0.0):
    """kind 'side' looks at the +Z side (right side when facing +X... seen from +Z), 'front' looks along +X from -X."""
    if kind == "side":
        eye = ((x0 + x1) / 2, (y0 + y1) / 2, 50); view = look_at(eye, (eye[0], eye[1], 0)); hw = (x1 - x0) / 2
    elif kind == "front":
        eye = (-50, (y0 + y1) / 2, 0); view = look_at(eye, (0, eye[1], 0)); hw = (x1 - x0) / 2
    hh = (y1 - y0) / 2
    proj = ortho(-hw, hw, -hh, hh, 0.1, 200)
    return render(parts, W, H, view, proj, eye, bg=bg, flat=flat, skip_glass=skip_glass, camlight=camlight)
