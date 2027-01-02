"""Renderer for textured cars: render.py's lights and camera helpers plus base colour, alpha and lit textures, with
mipmaps and anisotropic filtering. Flat-colour cars look the same here as in render.py."""
import sys, os, io, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, moderngl
from PIL import Image
import render as R
from render import look_at, persp, ortho, to_srgb

VS = """#version 330
uniform mat4 mvp; in vec3 in_p; in vec3 in_n; in vec2 in_t; out vec3 v_n; out vec3 v_p; out vec2 v_t;
void main(){ gl_Position = mvp*vec4(in_p,1.0); v_n = in_n; v_p = in_p; v_t = in_t; }"""
FS = """#version 330
uniform vec4 fac; uniform int tex; uniform int emis; uniform sampler2D atlas; uniform vec3 eye; uniform vec3 L1; uniform vec3 L2; uniform float metal; uniform float camlight;
in vec3 v_n; in vec3 v_p; in vec2 v_t; out vec4 f;
vec3 enc(vec3 c){ c = clamp(c,0.,1.); return mix(c*12.92, 1.055*pow(c,vec3(1/2.4))-0.055, step(0.0031308,c)); }
void main(){
  vec4 b = fac; if(tex==1) b *= texture(atlas, v_t);
  vec3 col = enc(b.rgb);
  if(emis==1){ f = vec4(col,1.0); return; }
  vec3 n = normalize(v_n); vec3 V = normalize(eye - v_p); if(dot(n,V)<0.0 && n.y<0.5) n=-n;
  float d = 0.62*max(dot(n,L1),0.0) + 0.22*max(dot(n,L2),0.0);
  float sky = 0.30 + 0.10*n.y + camlight*max(dot(n,V),0.0);
  vec3 c = col*(sky+d);
  vec3 H = normalize(L1+V); c += metal*0.25*pow(max(dot(n,H),0.0),24.0);
  f = vec4(c, b.a);
}"""

def load(path, doors=0.0, sides=("left", "right")):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); bb = b[28 + n:]
    def acc(i):
        a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]; k = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        ty = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        return np.frombuffer(bb, ty, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    img = None
    if js.get("images"):
        v = js["bufferViews"][js["images"][0]["bufferView"]]; img = Image.open(io.BytesIO(bb[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])).convert("RGBA")
    out = []
    for nd in js["nodes"]:
        if "mesh" not in nd: continue
        t = np.array(nd.get("translation", [0, 0, 0]), np.float32); ex = nd.get("extras", {}).get("door")
        moved = doors if ex and ex["side"] in sides else 0
        if moved: t = t + doors * np.array(ex["openOffset"], np.float32)
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            at = p["attributes"]; P, N = R.turned(acc(at["POSITION"]), acc(at["NORMAL"]), ex, moved); P = P + t
            I = acc(p["indices"]).ravel() if "indices" in p else slice(None); P, N = P[I], N[I]
            m = js["materials"][p["material"]]; pbr = m.get("pbrMetallicRoughness", {}); em = m.get("emissiveFactor")
            tx = "emissiveTexture" in m or "baseColorTexture" in pbr
            fac = (list(em) + [1.0]) if em else pbr.get("baseColorFactor", [1, 1, 1, 1])
            out.append(dict(name=m["name"], P=P, N=N, T=acc(at["TEXCOORD_0"])[I] if "TEXCOORD_0" in at else np.zeros((len(P), 2), np.float32),
                            fac=fac, tex=tx, emis=bool(em), blend=m.get("alphaMode") == "BLEND", metal=pbr.get("metallicFactor", 0.0), img=img))
    return out

_t = {}
def render(parts, W, H, view, proj, eye, bg=(0.93, 0.94, 0.96), ss=3, camlight=0.0, rgba=False):
    c = R.ctx(); fbo = c.framebuffer([c.renderbuffer((W * ss, H * ss), 4)], c.depth_renderbuffer((W * ss, H * ss)))
    fbo.use(); fbo.clear(*bg, 0.0 if rgba else 1.0); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE)
    pr = c.program(vertex_shader=VS, fragment_shader=FS); pr["mvp"].write((proj @ view).astype("f4").T.tobytes())
    def u(k, v):
        if k in pr: pr[k].value = v
    u("eye", tuple(map(float, eye))); l1 = np.array([0.45, 0.80, 0.55]); l2 = np.array([-0.6, 0.3, -0.5])
    u("L1", tuple(l1 / np.linalg.norm(l1))); u("L2", tuple(l2 / np.linalg.norm(l2))); u("camlight", camlight); u("atlas", 0)
    def far(o): return -np.linalg.norm(o["P"].mean(0) - np.array(eye))
    solid = [o for o in parts if not o["blend"]]
    tr = []                                                       # clear panes: one draw per triangle group, far to near
    for o in parts:
        if o["blend"]:
            P = o["P"].reshape(-1, 3, 3); side = np.sign(P[:, :, 2].mean(1)) * (P[:, :, 0].mean(1) > 0.3)
            for s in np.unique(side):
                k = np.repeat(side == s, 3); tr.append(dict(o, P=o["P"][k], N=o["N"][k], T=o["T"][k]))
    tr.sort(key=far)
    for o in solid + tr:
        if o["blend"]: c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ONE, moderngl.ONE; fbo.depth_mask = False
        else: c.disable(moderngl.BLEND); fbo.depth_mask = True
        if o["tex"]:
            k = id(o["img"])
            if k not in _t:
                a = np.asarray(o["img"], float) / 255; L = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); L[..., 3] = a[..., 3]
                t = c.texture(o["img"].size, 4, L.astype("f2").tobytes(), dtype="f2"); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 16.0; t.repeat_x = t.repeat_y = False; _t[k] = (t, o["img"])
            _t[k][0].use(0)
        u("fac", tuple(map(float, o["fac"]))); u("tex", int(o["tex"])); u("emis", int(o["emis"])); u("metal", float(o["metal"]))
        vb = c.buffer(np.hstack([o["P"], o["N"], o["T"]]).astype("f4").tobytes()); va = c.vertex_array(pr, [(vb, "3f 3f 2f", "in_p", "in_n", "in_t")])
        va.render(moderngl.TRIANGLES); va.release(); vb.release()
    fbo.depth_mask = True
    im = Image.frombytes("RGBA", fbo.size, fbo.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM); fbo.release()
    if not rgba: im = im.convert("RGB")
    return im.resize((W, H), Image.LANCZOS)

def view34(parts, W=1600, H=900, tgt=(4.5, 2.0, 0), eye=(-5.5, 4.6, 10), fov=30, **k):
    return render(parts, W, H, look_at(eye, tgt), persp(fov, W / H, 0.8, 80), eye, **k)
def flat_view(parts, kind, W, H, a0, a1, y0, y1, **k):
    """Straight-on view. side: left side, a is x; right: right side; front: a is the viewer's right; top: from above."""
    c = ((a0 + a1) / 2, (y0 + y1) / 2); up = (0, 1, 0)
    if kind == "side": eye = (c[0], c[1], 30); tgt = (c[0], c[1], 0)
    elif kind == "right": eye = (-c[0], c[1], -30); tgt = (-c[0], c[1], 0)
    elif kind == "front": eye = (-30, c[1], c[0]); tgt = (0, c[1], c[0])
    elif kind == "top": eye = (c[0], 40, -c[1]); tgt = (c[0], 0, -c[1]); up = (0, 0, -1)
    return render(parts, W, H, look_at(eye, tgt, up), ortho(-(a1 - a0) / 2, (a1 - a0) / 2, -(y1 - y0) / 2, (y1 - y0) / 2, 1, 60), eye, **k)
