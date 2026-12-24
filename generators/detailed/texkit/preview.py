"""Preview pictures with real shadows (Blender's Cycles, used as a python module): the car or set stands on a clean model railway
track, under a soft sun, so it is dark under the body, behind the skirt and round the bogies. Nothing here changes a model or a
texture: light and shadow exist in the picture only.

    pip install bpy                       (once; no screen needed)
    python preview.py OUT_DIR CAR.glb [CAR.glb ...] [--views forward,side,oblique,rear,close,low] [--size 1600] [--samples 48]
    python preview.py OUT_DIR --set DIR   [--views set_side,set_oblique,set_front]           DIR holds formation.json and its cars

Own angles, before and after, close-ups: import it.
    import preview as P
    P.stage([("old.glb", 0, False)])                      # (file, x of its front end in m, turned round); clears what was there
    P.shot("old.png", eye=(-6, -5, 1.6), tgt=(1, 0, 1.2), fov=30, size=(1600, 900))
    P.shot("side.png", *P.VIEWS["side"](20.0), size=(1600, 420))
    P.stack("before_after.png", ["old.png", "new.png"], ["Before", "After"])
Axes: x along the car from its cab, y across (the driver's left is +), z up from the rail, in metres."""
import sys, os, json, math, contextlib
import warnings; warnings.filterwarnings("ignore", category=DeprecationWarning)
import numpy as np
import bpy
from mathutils import Vector

GAUGE = 1.067; SIZE = 1600; SAMPLES = 48; BACK = (0.80, 0.86, 0.90)

@contextlib.contextmanager
def quiet():
    """Blender prints a lot; keep the terminal readable."""
    sys.stdout.flush(); keep = os.dup(1); null = os.open(os.devnull, os.O_WRONLY); os.dup2(null, 1)
    try: yield
    finally: sys.stdout.flush(); os.dup2(keep, 1); os.close(keep); os.close(null)

def _mat(name, rgb, rough=0.8, metal=0.0, noise=0.0, scale=40.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    c = [((v / 255) ** 2.2) for v in rgb]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if noise:                                             # fine stones, as on model railway ballast
        co = t.nodes.new("ShaderNodeNewGeometry"); v = t.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = scale; t.links.new(co.outputs["Position"], v.inputs["Vector"])
        r = t.nodes.new("ShaderNodeMapRange"); t.links.new(v.outputs["Color"], r.inputs["Value"]); r.inputs["To Min"].default_value = 1 - noise; r.inputs["To Max"].default_value = 1 + noise
        x = t.nodes.new("ShaderNodeVectorMath"); x.operation = "SCALE"; x.inputs[0].default_value = c; t.links.new(r.outputs[0], x.inputs["Scale"]); t.links.new(x.outputs[0], b.inputs["Base Color"])
        u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = 0.6; u.inputs["Distance"].default_value = 0.03; t.links.new(v.outputs["Distance"], u.inputs["Height"]); u.invert = True; t.links.new(u.outputs[0], b.inputs["Normal"])
    return m

def _mesh(name, V, F, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def _boxes(name, B, mat):
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in B:
        n = len(V); V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F += [tuple(n + i for i in q) for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0))]
    return _mesh(name, V, F, mat)

def _track(x0, x1, y=0.0):
    r = GAUGE / 2; B = [(x0, x1, y + s * (r + 0.0325) - 0.0325, y + s * (r + 0.0325) + 0.0325, -0.045, 0.0) for s in (-1, 1)] + [(x0, x1, y + s * (r + 0.0325) - 0.009, y + s * (r + 0.0325) + 0.009, -0.13, -0.045) for s in (-1, 1)] + [(x0, x1, y + s * (r + 0.0325) - 0.06, y + s * (r + 0.0325) + 0.06, -0.15, -0.13) for s in (-1, 1)]
    _boxes("rails", B, _mat("rail", (150, 140, 130), 0.35, 0.8))
    _boxes("sleepers", [(x, x + 0.22, y - 1.0, y + 1.0, -0.25, -0.15) for x in np.arange(x0, x1, 0.62)], _mat("sleeper", (150, 146, 138), 0.85))
    P = [(-1.95, -0.48), (-1.35, -0.19), (1.35, -0.19), (1.95, -0.48)]; V = [(x, y + a, b) for x in (x0, x1) for a, b in P]
    _mesh("ballast", V, [(i, i + 1, i + 5, i + 4) for i in range(3)] + [(3, 2, 1, 0), (4, 5, 6, 7)], _mat("ballast", (158, 154, 148), 0.95, noise=0.32, scale=26))

def _light(strength=3.8, sky=0.70, azimuth=242, height=36):
    """Sun from the front left of the camera's usual side, with a soft edge, and an even pale sky."""
    a, h = math.radians(azimuth), math.radians(height); d = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
    L = bpy.data.lights.new("sun", "SUN"); L.energy = strength; L.angle = math.radians(4); L.color = (1.0, 0.97, 0.92); o = bpy.data.objects.new("sun", L); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (0.80, 0.88, 1.0, 1); b.inputs[1].default_value = sky
    t = w.node_tree; c = t.nodes.new("ShaderNodeBackground"); c.inputs[0].default_value = (*BACK, 1); m = t.nodes.new("ShaderNodeMixShader"); p = t.nodes.new("ShaderNodeLightPath"); u = next(n for n in t.nodes if n.type == "OUTPUT_WORLD")
    t.links.new(p.outputs["Is Camera Ray"], m.inputs[0]); t.links.new(b.outputs[0], m.inputs[1]); t.links.new(c.outputs[0], m.inputs[2]); t.links.new(m.outputs[0], u.inputs[0])      # the backdrop you see; the sky above only gives light

def stage(cars, ground=True, track=(-14, 14), rows=(0.0,)):
    """cars: [(glb, x of the front end, turned round[, y of its track[, length]])]. Clears the scene first."""
    with quiet(): bpy.ops.wm.read_factory_settings(use_empty=True)
    ends = [0.0]
    for c in cars:
        path, x, flip, y, length = (*c, *(0.0, 20.0)[len(c) - 3:]); before = set(bpy.data.objects)
        with quiet(): bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
        new = [o for o in bpy.data.objects if o not in before]
        for o in new: o.animation_data_clear()            # doors stay shut
        e = bpy.data.objects.new("car", None); bpy.context.scene.collection.objects.link(e)
        for o in new:
            if o.parent is None: o.parent = e
        e.location = (x + length if flip else x, y, 0); e.rotation_euler = (0, 0, math.pi if flip else 0); ends += [x + length]
    if ground:
        for y in rows: _track(track[0] + min(0, *ends), track[1] + max(ends), y)
        g = 4000.0; _mesh("ground", [(-g, -g, -0.48), (g, -g, -0.48), (g, g, -0.48), (-g, g, -0.48)], [(0, 1, 2, 3)], _mat("ground", (206, 208, 206), 0.95))
    _light(); return max(ends)

def shot(out, eye, tgt, fov=30, size=(1600, 900), ortho=None, samples=None):
    """fov: angle of the view across the picture. ortho: width in metres of a view without perspective."""
    S = bpy.context.scene; c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); S.collection.objects.link(o); S.camera = o
    o.location = eye; o.rotation_euler = (Vector(eye) - Vector(tgt)).to_track_quat("Z", "Y").to_euler(); c.clip_end = 6000; c.sensor_fit = "HORIZONTAL"
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    else: c.angle = math.radians(fov)
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = samples or SAMPLES; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 24; S.cycles.use_adaptive_sampling = True
    S.view_settings.view_transform = "Standard"; S.view_settings.exposure = -0.45; S.render.resolution_x, S.render.resolution_y = size; S.render.resolution_percentage = 100; S.render.image_settings.file_format = "PNG"; S.render.filepath = os.path.abspath(out)
    with quiet(): bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o); return out

# eye, target, field of view, picture size (share of the width), width in metres for views without perspective. L: length of the car or set
VIEWS = {
    "forward": lambda L: dict(eye=(-26, 0, 2.2), tgt=(0, 0, 1.95), fov=9.4, size=(0.75, 0.80)),
    "side":    lambda L: dict(eye=(L / 2, -60, 6.5), tgt=(L / 2, 0, 1.95), ortho=L + 1.6, size=(1, 0.28)),
    "oblique": lambda L: dict(eye=(-10.0, -9.5, 4.4), tgt=(6.0, 0.2, 1.35), fov=38, size=(1, 0.56)),
    "rear":    lambda L: dict(eye=(L + 10.0, -9.5, 4.4), tgt=(L - 6.0, 0.2, 1.35), fov=38, size=(1, 0.56)),
    "close":   lambda L: dict(eye=(-5.8, -4.9, 2.7), tgt=(0.9, -0.1, 1.80), fov=40, size=(1, 0.80)),
    "low":     lambda L: dict(eye=(-3.6, -2.7, 0.95), tgt=(0.5, 0, 0.72), fov=34, size=(1, 0.60)),
    "set_side":    lambda L: dict(eye=(L / 2, -400, 40), tgt=(L / 2, 0, 1.95), ortho=L + 4, size=(2.5, 0.075)),
    "set_oblique": lambda L: dict(eye=(-16, -13, 6.0), tgt=(14, 0, 1.2), fov=40, size=(1, 0.56)),
    "set_front":   lambda L: dict(eye=(-30, -7, 2.4), tgt=(4, 0, 2.0), fov=16, size=(1, 0.62)),
}
def view(name, out, L=20.0, width=None, **k):
    v = VIEWS[name](L); a, b = v.pop("size"); w = width or SIZE; v.update(k); return shot(out, size=(int(w * a), int(w * b)), **v)

def formation(d):
    """The cars of a set in place, from its formation.json, and the set's length."""
    x, cars = 0.0, []
    for c in json.load(open(os.path.join(d, "formation.json"))):
        L = c.get("length", 20.0); x += c.get("gap", 0.0); cars.append((os.path.join(d, c["file"] + ".glb"), x, bool(c.get("flip")), 0.0, L)); x += L
    return cars, x

def stack(out, files, labels=None, across=False):
    """Pictures under (or beside) each other, with a small label: for before and after."""
    from PIL import Image, ImageDraw, ImageFont
    I = [Image.open(f).convert("RGB") for f in files]; W = sum(i.width for i in I) if across else max(i.width for i in I); H = max(i.height for i in I) if across else sum(i.height for i in I); S = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(S); p = 0
    try: f = ImageFont.load_default(max(18, I[0].width // 50))
    except TypeError: f = ImageFont.load_default()
    for k, i in enumerate(I):
        S.paste(i, (p, 0) if across else (0, p))
        if labels: d.text(((p if across else 0) + 16, (0 if across else p) + 10), labels[k], fill=(30, 32, 36), font=f)
        p += i.width if across else i.height
    S.save(out); return out

if __name__ == "__main__":
    import argparse
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("cars", nargs="*"); a.add_argument("--set"); a.add_argument("--views"); a.add_argument("--size", type=int, default=SIZE); a.add_argument("--samples", type=int, default=SAMPLES); q = a.parse_args()
    SIZE, SAMPLES = q.size, q.samples; os.makedirs(q.out, exist_ok=True)
    if q.set:
        C, L = formation(q.set); stage(C)
        for v in (q.views or "set_side,set_oblique,set_front").split(","): print(view(v, os.path.join(q.out, v + ".png"), L), flush=True)
    for f in q.cars:
        stage([(f, 0.0, False)]); n = os.path.splitext(os.path.basename(f))[0]
        for v in (q.views or "forward,side,oblique,close").split(","): print(view(v, os.path.join(q.out, f"{n}_{v}.png")), flush=True)
