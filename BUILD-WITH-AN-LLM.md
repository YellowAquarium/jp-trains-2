# Building a train for jp-trains-2: instructions for your LLM

**For you, the contributor.** Paste this whole text into your LLM as the first message, then tell it which train you want to build. You don't need any 3D experience. Have these ready:

- **Photos of the train:** the front straight on, the side, and an angled view of the front (front and side in one picture). Also useful: the roof from above, the underside of the front, the car ends, and every special car (Green Car, pantograph car, toilet car). Large, uncropped photos work best. Use your own, or ones you are allowed to look at for measuring.
- **Drawings or official dimensions,** if you can find them: a side drawing to trace the windows, doors and stripes from, and a front one for the outline of the cab.
- **The train's data:** the order of the cars with their types and numbers, car length, width, height, track gauge, and which cars have pantographs and toilets.
- **Tools:** [Python 3](https://www.python.org/downloads/) with `pip install numpy pillow scipy opencv-python-headless`, and [Blender](https://www.blender.org/download/) for the preview pictures. An LLM that can run code can do most of it by itself. Otherwise it writes the scripts, and you run them and send back what they print and draw.
- **A GitHub account,** for the pull request at the end.

Everything below is written to the LLM.

---

## 1. Your job

You are helping a contributor build a detailed train for the Japanese Trains mod: one `.glb` file per car, built by a Python script, for the repo https://github.com/YellowAquarium/jp-trains-2. [CONTRIBUTING.md](https://github.com/YellowAquarium/jp-trains-2/blob/main/CONTRIBUTING.md) is the rule book. If you can open it, read it first; where it differs from this text, it wins. Finished trains can be seen at https://jptrains-viewer.pages.dev.

**The look:** a clean model railway car, scaled up to real size. Correct proportions, smooth curves, crisp lines, plain colours. Every car has a texture with its fine lines and lettering. No dirt, rust or photos in it.

**How to work**

1. Explain things in plain words. Ask for one thing at a time, and only for what you can't work out.
2. Go in this order and let the contributor look at pictures after each step: measurements, one middle car, the cab, the other cars, textures, checks, README, pull request.
3. Never claim that something fits or passes unless you ran the check or saw the picture. If you can't run code or see pictures, say so and ask for the output.
4. If you don't know a fact, say so and list it under "Not checked" in the README. Never invent a car number, a formation or a source.
5. Trace freely from any source for outlines and positions, pictures of other 3D models included: scale them to the real size first, and name them under the README's sources. Don't convert or copy the files of any 3D model outside this repo, or parts of them: every shape is built anew. Parts of the models in the repo may be reused with a disclaimer and credit, see "The standard to reach" below. The photos and drawings themselves, and pictures made from them, stay out of the repo and the pull request, unless they are the contributor's own.
6. Keep every script and measurement in files, so that a new chat can carry on.

**The standard to reach**

My own finished sets are the baseline for quality. Before you build, open one or two of the same kind as your train: in the [viewer](https://jptrains-viewer.pages.dev), with the doors open and in wireframe, and as `.glb` files with their README in `models/detailed/`. Your cars should be as good in shape, smoothness, texture detail, moving doors and interior, at about the same triangle count and file size. If you can't open links or files, ask the contributor to download them and send you pictures, and go by these numbers.

| Kind | Baseline set | Triangles: middle car | Triangles: cab car | File: middle car | File: cab car | Picture |
|---|---|---|---|---|---|---|
| Commuter | [`e231-1000`](https://github.com/YellowAquarium/jp-trains-2/tree/main/models/detailed/e231-1000) | 6,900 to 7,800, double-deck 11,200 | 9,200 to 9,700 | 430 to 630 KB | 560 to 580 KB | 4096 x 2048 |
| Suburban, JR West | [`223-2000`](https://github.com/YellowAquarium/jp-trains-2/tree/main/models/detailed/223-2000) | 9,200 to 9,900 | 15,300 to 16,100 | 560 to 600 KB | 770 to 820 KB | 4096 x 2048 |
| Limited express | [`e259`](https://github.com/YellowAquarium/jp-trains-2/tree/main/models/detailed/e259) | 10,600 to 12,000 | 31,300 to 32,100 | 540 to 610 KB | 1.5 to 1.6 MB | 4096 x 2048 |
| Shinkansen | [`n700s`](https://github.com/YellowAquarium/jp-trains-2/tree/main/models/detailed/n700s) | 12,200 to 14,900 | 29,900 to 30,900 | 560 to 660 KB | 1.1 MB | 4096 x 1024, cab cars 4096 x 2048 |

Measure your work against them. You may also reuse parts of any set in the repo, whoever made it, such as shapes, textures and scripts, in a train that is contributed to this repo, with a disclaimer and credit in its README (section 11). The author is the one named in that set's README, or YellowAquarium where it names nobody. Any other use stays off limits: the models are [All Rights Reserved](https://github.com/YellowAquarium/jp-trains-2/blob/main/ASSETS-LICENSE.md). A reused part still has to fit the real train, so check it against the photos like any other.

## 2. Claim the train

The contributor does this before any work: open the [model status sheet](https://docs.google.com/spreadsheets/d/1URaLPjy6TpjeZTuXcceuxzoQgTTagWy5_R_2yymwy4w/edit), pick a train that is "Not started" with no name beside it, enter their username and set it to "In progress". If they stop, they clear both again.

## 3. Rules every file must meet

| Subject | Rule |
|---|---|
| Units | metres, real size |
| Axes | X along the car, Y up, Z across. Rail top at Y = 0, centre line at Z = 0 |
| Ends | front coupler face at X = 0, rear one at X = car length. A cab car has its cab at X = 0 |
| Sides | left is +Z, right is -Z, as seen looking towards X = 0 |
| Wheels, 1,067 mm gauge | 1,000 mm back to back: treads from 0.500 to 0.620 m out from the centre line |
| Wheels, 1,372 mm gauge | 1,297 mm back to back: from 0.6485 to 0.7735 m |
| Wheels, 1,435 mm gauge | 1,360 mm back to back: from 0.680 to 0.805 m |
| Folder | `models/detailed/<set>/`, lower case, such as `e231-1000`: one `.glb` per car, `formation.json`, `README.md` |
| File names | `car01_kuha_e000_0.glb`: number, type, series, all lower case |
| Script | `generators/detailed/<set>/` |
| Texture | one picture per car, inside its `.glb`, on every car (section 8) |

**Size:** 5,000 to 10,000 triangles suits an ordinary car, up to about 30,000 a cab with a complicated nose. A file is usually 400 to 700 KB.

**formation.json** lists the cars from front to rear. `flip` is true for a car that is turned round, such as the rear cab car: its own cab stays at X = 0 in the file. `gap` is extra space in front of the car, normally 0, and 0.4 to 0.5 where two cabs meet inside a train. `length` is the length that the car takes up in the train. Give it for every car, also when they are all the same.

```json
[
 {"file": "car01_kuha_e000_0", "flip": false, "gap": 0.0, "length": 20.0},
 {"file": "car02_moha_e000_0", "flip": false, "gap": 0.0, "length": 20.0},
 {"file": "car03_kuha_e001_0", "flip": true, "gap": 0.0, "length": 20.0}
]
```

**Doors**

- Every passenger door leaf is its own node, a child of the car's root node, with its pivot in the middle of the shut leaf.
- Names: `door_L1a`, `door_L1b`, `door_R2a`. L or R is the side, the number counts doorways from the X = 0 end, `a` is the leaf nearer X = 0. A single leaf has no letter: `door_L1`.
- `extras.door` on each leaf, for example `{"side": "left", "number": 1, "leaf": "a", "openOffset": [-0.65, 0, 0]}`. `openOffset` is the way from shut to open in metres.
- Six clips per car: `doors_open_left`, `doors_open_right`, `doors_open_both`, `doors_close_left`, `doors_close_right`, `doors_close_both`. Opening takes 2.0 seconds, closing 2.5, with a slow start and finish.
- Model every leaf shut, in its real place, with a real opening in the body behind it.
- The doorways of a set match in size and height on every car, and sit at the same places left and right, unless the real train differs. If it does, or if a passenger door is unusually narrow, say so in the README.
- A plug door first moves about 0.06 m inwards, then slides.
- Crew doors stay shut and are part of the body. Check on photos which door is which: on some cab cars the second door behind the cab is a passenger door and must open.

**Colours and materials**

- A train with more than one livery is sent in grey: `livery_stripe` is sRGB 48, 48, 48 (the main colour), `livery_stripe_2` is 128, 128, 128, then `livery_stripe_3` and so on. Everything else keeps its real colour. Write the real livery colours in the README, so that the viewer can be given them.
- A train that has only ever had one livery keeps its colours.
- Every material has a colour of its own that looks right with the texture turned off. The texture only adds lines and lettering to it.
- Use the same material names as the finished sets: `floor`, `ceiling`, `lining`, `lightstrip`, `seat`, `seatbase`, `desk`, `glass`, `cabgl`, `leaf`, `roof`, `wheel`, `bogie`. Add a name of your own only for a part that has none here.
- Displays are blank dark panels, because the game writes on them: `display_front_destination`, `display_front_number`, `display_side_destination`. Each is a real panel in its real place, the side ones at the same place on both sides unless the real train differs.
- Lamps: `head` and `tail` glow, `headoff` and `tailoff` don't. The leading cab has its headlamps on, the last cab its tail lamps. Cabs that meet inside the train have all lamps off.
- glTF stores colours as linear values. The kit below converts them from sRGB.

## 4. The tools

Save the next three blocks as files in one folder. They are small examples made for this guide: copy them into the train's own script and change what you need. The repo's `generators/` folder is there to read and to reuse with credit as well (section 1), but nothing here depends on it, and [ASSETS-LICENSE.md](https://github.com/YellowAquarium/jp-trains-2/blob/main/ASSETS-LICENSE.md) sets what may be done with it.

### carkit.py: shapes, doors, clips and the .glb file

```python
import json, math, struct
from contextlib import contextmanager
import numpy as np

# name: (sRGB colour 0-255, metallic, roughness[, dict(alpha=...) or dict(glow=...)])
MATERIALS = {
    "stain": ((236, 239, 243), .45, .40), "leaf": ((232, 235, 240), .45, .38), "roof": ((170, 173, 180), .2, .7),
    "white": ((250, 250, 248), 0, .45), "reveal": ((110, 114, 120), .3, .55), "black": ((24, 25, 28), .1, .6),
    "glass": ((58, 80, 76), .2, .05, dict(alpha=.4)), "cabgl": ((24, 30, 36), .3, .05, dict(alpha=.55)),
    "ac": ((236, 238, 242), .3, .45), "equip": ((120, 122, 127), .25, .6), "bogie": ((120, 120, 126), .25, .7),
    "wheel": ((200, 200, 204), .7, .4), "floor": ((150, 150, 146), 0, .85), "lining": ((234, 232, 224), 0, .65),
    "ceiling": ((244, 244, 240), 0, .7), "seat": ((52, 82, 160), 0, .85), "seatbase": ((168, 170, 174), .35, .45),
    "desk": ((70, 74, 80), .1, .6), "lightstrip": ((255, 250, 238), 0, .6, dict(glow=1.5)),
    "head": ((255, 244, 214), 0, .6, dict(glow=6)), "tail": ((255, 34, 24), 0, .6, dict(glow=6)),
    "headoff": ((214, 218, 222), .5, .25), "tailoff": ((100, 28, 24), .4, .3),
    "display_front_destination": ((14, 14, 16), 0, .35), "display_front_number": ((14, 14, 16), 0, .35),
    "display_side_destination": ((14, 14, 16), 0, .35),
    "livery_stripe": ((48, 48, 48), 0, .45), "livery_stripe_2": ((128, 128, 128), 0, .45),
}

SMOOTH = {"roof", "ac", "wheel", "white"}                      # curved surfaces are shaded smoothly; flat walls are not, or their shading smears

class Mesh:
    """Triangles by material. Every shape is told which way is out, so no surface ends up facing the wrong way."""
    def __init__(self): self.body = {}; self.doors = []; self.now = self.body
    def tri(self, m, a, b, c, out):
        a, b, c = (np.array(p, float) for p in (a, b, c)); n = np.cross(b - a, c - a)
        if np.linalg.norm(n) < 1e-9: return
        if n @ np.array(out, float) < 0: b, c = c, b
        self.now.setdefault(m, []).append((a, b, c))
    def fan(self, m, P, out):                                   # flat convex outline
        for i in range(1, len(P) - 1): self.tri(m, P[0], P[i], P[i + 1], out)
    def strip(self, m, A, B, closed=True, inward=False):        # joins two outlines; faces away from their middle, or towards it
        A, B = np.array(A, float), np.array(B, float); mid = np.r_[A, B].mean(0); n = len(A)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; out = ((A[i] + A[j] + B[i] + B[j]) / 4 - mid) * (-1 if inward else 1)
            self.tri(m, A[i], A[j], B[j], out); self.tri(m, A[i], B[j], B[i], out)
    def box(self, m, x, y, z):
        c = np.array([sum(x), sum(y), sum(z)]) / 2
        P = lambda i, j, k: np.array([x[i], y[j], z[k]], float)
        for q in ([(0,0,0),(1,0,0),(1,1,0),(0,1,0)], [(0,0,1),(1,0,1),(1,1,1),(0,1,1)], [(0,0,0),(1,0,0),(1,0,1),(0,0,1)],
                  [(0,1,0),(1,1,0),(1,1,1),(0,1,1)], [(0,0,0),(0,1,0),(0,1,1),(0,0,1)], [(1,0,0),(1,1,0),(1,1,1),(1,0,1)]):
            F = [P(*i) for i in q]; self.fan(m, F, sum(F) / 4 - c)
    def panel(self, m, x0, x1, y0, y1, hole, at, out):          # wall piece with ONE hole from rounded(); at(x, y) gives the 3D point
        C = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
        if hole is None: return self.fan(m, [at(*p) for p in C], out)
        k = len(hole) // 4
        for i in range(4):
            h = hole[i * k:(i + 1) * k]; self.fan(m, [at(*p) for p in [C[i], *h]], out)
            self.fan(m, [at(*p) for p in (C[i], h[-1], hole[(i + 1) * k % len(hole)], C[(i + 1) % 4])], out)
    @contextmanager
    def leaf(self, side, number, letter, pivot, slide, plug=0.0):
        """All that is drawn inside the with block is one door leaf. side: +1 left (+Z), -1 right. slide: metres along X. plug: metres inwards first."""
        d = dict(side=side, number=number, letter=letter, pivot=np.array(pivot, float), slide=slide, plug=plug, t={})
        self.doors.append(d); self.now = d["t"]
        try: yield
        finally: self.now = self.body

def rounded(x0, x1, y0, y1, r=.1, seg=3):
    P = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        P += [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.radians(np.linspace(a, a + 90, seg + 1))]
    return P

def normals(T, crease=38):
    """Smooth where faces of one material meet at less than `crease` degrees, sharp elsewhere."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); u = n / np.linalg.norm(n, axis=1)[:, None]; at = {}
    K = [[tuple(k) for k in t] for t in np.round(T * 2000).astype(int)]
    for i, t in enumerate(K):
        for k in t: at.setdefault(k, []).append(i)
    N = np.empty_like(T); c = math.cos(math.radians(crease))
    for i, t in enumerate(K):
        for j, k in enumerate(t):
            q = at[k]; s = n[q][u[q] @ u[i] > c].sum(0); N[i, j] = s / np.linalg.norm(s)
    return N

def move(d, u):
    """Where a leaf is at u (0 shut, 1 open), eased. A plug door steps in during the first quarter, then slides."""
    e = lambda v: v * v * (3 - 2 * v)
    a, b = (e(min(u / .25, 1)), e(max((u - .25) / .75, 0))) if d["plug"] else (0, e(u))
    return np.array([d["slide"] * b, 0, -d["side"] * d["plug"] * a])

def write_glb(M, path, name, png=None, uv=None):
    """png: the car's picture (bytes). uv: {material: function(points, normals) -> (n, 2) picture coordinates, (0, 0) at the top left}."""
    G = dict(asset=dict(version="2.0", generator="own script"), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], materials=[],
             accessors=[], bufferViews=[], animations=[]); B = bytearray(); ids = {}
    def view(data, target=None):
        while len(B) % 4: B.append(0)
        G["bufferViews"].append(dict(buffer=0, byteOffset=len(B), byteLength=len(data), **(dict(target=target) if target else {}))); B.extend(data)
        return len(G["bufferViews"]) - 1
    def acc(a, target=None, box=False):
        a = np.asarray(a); a = a.astype("<u4" if a.dtype.kind in "iu" else "<f4")
        d = dict(bufferView=view(a.tobytes(), target), componentType=5125 if a.dtype.kind == "u" else 5126, count=len(a),
                 type="SCALAR" if a.ndim == 1 else f"VEC{a.shape[1]}")
        if box: d.update(min=np.atleast_1d(a.min(0)).tolist(), max=np.atleast_1d(a.max(0)).tolist())
        G["accessors"].append(d); return len(G["accessors"]) - 1
    def material(m):
        if m in ids: return ids[m]
        c, metal, rough, *more = MATERIALS[m]; o = more[0] if more else {}; c = np.array(c) / 255
        c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).tolist()          # glTF colours are linear, not sRGB
        p = dict(baseColorFactor=c + [o.get("alpha", 1)], metallicFactor=metal, roughnessFactor=rough); d = dict(name=m, doubleSided=True, pbrMetallicRoughness=p)
        if "alpha" in o: d["alphaMode"] = "BLEND"
        if "glow" in o:
            p["baseColorFactor"] = [.02, .02, .02, 1]; d.update(emissiveFactor=c, extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=o["glow"])))
            G["extensionsUsed"] = ["KHR_materials_emissive_strength"]
        if png and m in (uv or {}): p["baseColorTexture"] = dict(index=0)
        ids[m] = len(G["materials"]); G["materials"].append(d); return ids[m]
    def mesh(tris, label, pivot=np.zeros(3)):
        prims = []
        for m in sorted(tris):
            T = np.array(tris[m]); N = normals(T, 38 if m in SMOOTH else 1); f = (uv or {}).get(m); V = [T.reshape(-1, 3) - pivot, N.reshape(-1, 3)]
            if png and f: V.append(f(T.reshape(-1, 3), N.reshape(-1, 3)))
            elif m.startswith("display_"):                      # 0 to 1 across the panel, upright, right way round from outside
                P = T.reshape(-1, 3); s = np.cross([0, 1, 0], N.reshape(-1, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; a = (P * s).sum(1); b = -P[:, 1]
                V.append(np.c_[(a - a.min()) / np.ptp(a), (b - b.min()) / np.ptp(b)])
            U, i = np.unique(np.round(np.hstack(V), 6).astype("<f4"), axis=0, return_inverse=True)
            at = dict(POSITION=acc(U[:, :3], 34962, True), NORMAL=acc(U[:, 3:6], 34962))
            if U.shape[1] > 6: at["TEXCOORD_0"] = acc(U[:, 6:], 34962)
            prims.append(dict(attributes=at, indices=acc(i.ravel(), 34963), material=material(m)))
        G["meshes"].append(dict(name=label, primitives=prims)); return len(G["meshes"]) - 1
    root = dict(name=name, mesh=mesh(M.body, name), children=[]); G["nodes"].append(root)
    way = {1: "left", -1: "right"}; spec = dict(left=[], right=[]); D = sorted(M.doors, key=lambda d: (-d["side"], d["number"], d["letter"]))
    for d in D:
        s = way[d["side"]]; label = f"door_{s[0].upper()}{d['number']}{d['letter']}"; root["children"].append(len(G["nodes"])); d["node"] = len(G["nodes"])
        G["nodes"].append(dict(name=label, mesh=mesh(d["t"], label, d["pivot"]), translation=d["pivot"].tolist(),
                               extras=dict(door=dict(side=s, number=d["number"], leaf=d["letter"], openOffset=move(d, 1).tolist()))))
        if not spec[s] or spec[s][-1]["number"] != d["number"]: spec[s].append(dict(number=d["number"], leaves=[]))
        spec[s][-1]["leaves"].append(label)
    for act, sec in (("open", 2.0), ("close", 2.5)):
        for which in ("left", "right", "both"):
            A = dict(name=f"doors_{act}_{which}", channels=[], samplers=[])
            for d in D:
                if which not in ("both", way[d["side"]]): continue
                u = np.linspace(0, 1, 17 if d["plug"] else 9); P = [d["pivot"] + move(d, v if act == "open" else 1 - v) for v in u]
                A["channels"].append(dict(sampler=len(A["samplers"]), target=dict(node=d["node"], path="translation")))
                A["samplers"].append(dict(input=acc(u * sec, box=True), output=acc(np.array(P)), interpolation="LINEAR"))
            if A["channels"]: G["animations"].append(A)
    if D: root["extras"] = dict(doors=dict(**spec, clips=[a["name"] for a in G["animations"]], openSeconds=2.0, closeSeconds=2.5))
    if png:
        G.update(images=[dict(bufferView=view(png), mimeType="image/png", name=name)], textures=[dict(source=0, sampler=0)],
                 samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])
    if not G["animations"]: del G["animations"]
    while len(B) % 4: B.append(0)
    G["buffers"] = [dict(byteLength=len(B))]; J = json.dumps(G, separators=(",", ":")).encode(); J += b" " * (-len(J) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(J) + len(B), len(J), 0x4E4F534A) + J + struct.pack("<II", len(B), 0x4E4942) + B)
    return sum(len(t) for q in (M.body, *(d["t"] for d in D)) for t in q.values())
```

### look.py: pictures, camera fit and overlays

```python
import json, struct
import numpy as np
from PIL import Image

def read(path, doors=0):
    """The car as triangles: points (n, 3, 3), normals (n, 3, 3), material, node name, colour. doors: 0 shut, 1 open."""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; G = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = G["accessors"][i]; v = G["bufferViews"][a["bufferView"]]; k = dict(SCALAR=1, VEC2=2, VEC3=3)[a["type"]]
        return np.frombuffer(B, {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    T, N, M, O, C = [], [], [], [], []
    for node in G["nodes"]:
        for p in G["meshes"][node["mesh"]]["primitives"] if "mesh" in node else ():
            P, Q = acc(p["attributes"]["POSITION"]), acc(p["attributes"]["NORMAL"]); i = acc(p["indices"]).ravel() if "indices" in p else np.arange(len(P))
            m = G["materials"][p["material"]]; c = m.get("emissiveFactor") or m["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1]); k = len(i) // 3
            shift = np.array(node.get("translation", [0, 0, 0])) + doors * np.array(node.get("extras", {}).get("door", {}).get("openOffset", [0, 0, 0]))
            T.append(P[i].reshape(-1, 3, 3) + shift); N.append(Q[i].reshape(-1, 3, 3))
            M += [m["name"]] * k; O += [node["name"]] * k; C += [[255 * v ** (1 / 2.2) for v in c[:3]]] * k
    return G, acc, np.concatenate(T).astype(float), np.concatenate(N).astype(float), np.array(M), np.array(O), np.array(C)

# A camera is a dict: R, t (world to camera: x right, y down, z ahead), f in pixels, W, H, flat (True: no perspective, f = pixels per metre)
def look_at(eye, target, f, W, H, flat=False, up=(0, 1, 0)):
    z = np.array(target, float) - eye; z /= np.linalg.norm(z); x = np.cross(z, up); x /= np.linalg.norm(x); R = np.array([x, np.cross(z, x), z])
    return dict(R=R, t=-R @ np.array(eye, float), f=f, W=W, H=H, flat=flat)

def project(P, c):
    X = np.asarray(P, float) @ c["R"].T + c["t"]; d = np.ones(X.shape[:-1]) if c["flat"] else X[..., 2]
    return np.stack([c["f"] * X[..., 0] / d + c["W"] / 2, c["f"] * X[..., 1] / d + c["H"] / 2], -1), X[..., 2]

def draw(T, c):
    """Which triangle each pixel shows: its number + 1, minus if its back is seen, 0 for nothing."""
    ids = np.zeros((c["H"], c["W"]), int); near = np.full(ids.shape, -np.inf); S, z = project(T, c); k = -z if c["flat"] else 1 / np.maximum(z, 1e-6)
    lo = np.maximum(np.ceil(S.min(1) - .5), 0).astype(int); hi = np.minimum(np.floor(S.max(1) - .5), [c["W"] - 1, c["H"] - 1]).astype(int)
    for i in np.where((z.min(1) > .05) & (hi >= lo).all(1))[0]:
        (ax, ay), (bx, by), (dx, dy) = S[i]; A = (bx - ax) * (dy - ay) - (by - ay) * (dx - ax)
        if abs(A) < 1e-9: continue
        X = np.arange(lo[i, 0], hi[i, 0] + 1) + .5; Y = (np.arange(lo[i, 1], hi[i, 1] + 1) + .5)[:, None]
        v = ((X - ax) * (dy - ay) - (Y - ay) * (dx - ax)) / A; w = ((bx - ax) * (Y - ay) - (by - ay) * (X - ax)) / A; q = k[i, 0] + v * (k[i, 1] - k[i, 0]) + w * (k[i, 2] - k[i, 0])
        r = (slice(lo[i, 1], hi[i, 1] + 1), slice(lo[i, 0], hi[i, 0] + 1)); g = (v >= -1e-9) & (w >= -1e-9) & (v + w <= 1 + 1e-9) & (q > near[r])
        near[r][g] = q[g]; ids[r][g] = (i + 1) * (1 if A < 0 else -1)
    return ids

def picture(path, c, out=None, doors=0):
    _, _, T, N, M, O, C = read(path, doors); ids = draw(T, c); k = np.abs(ids) - 1; n = N.mean(1); n /= np.linalg.norm(n, axis=1)[:, None]
    light = .45 + .55 * np.clip(n @ (np.array([-.4, .8, .45]) / 1.0), 0, 1); im = np.where(ids[..., None] == 0, 215, np.clip(C * light[:, None], 0, 255)[k]).astype("uint8")
    if out: Image.fromarray(im).save(out)
    return im, ids

def fit(points, W, H):
    """points: [((x, y, z) in metres on the car, (px, py) in the photo), ...]. W, H: the size of the whole, uncropped photo."""
    import cv2; from scipy.optimize import least_squares
    P = np.array([p for p, _ in points], float); q = np.array([p for _, p in points], float); best = None
    cam = lambda v: dict(R=cv2.Rodrigues(v[:3])[0], t=v[3:6], f=np.exp(v[6]), W=W, H=H, flat=False); err = lambda v: (project(P, cam(v))[0] - q).ravel()
    for f in W * np.geomspace(.4, 12, 25):                                 # phone to long telephoto
        ok, r, t = cv2.solvePnP(P, q, np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.]]), None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok or (project(P, cam(np.r_[r.ravel(), t.ravel(), np.log(f)]))[1] < .1).any(): continue
        s = least_squares(err, np.r_[r.ravel(), t.ravel(), np.log(f)], loss="soft_l1", f_scale=3, x_scale="jac")
        if best is None or s.cost < best.cost: best = s
    e = np.linalg.norm(err(best.x).reshape(-1, 2), axis=1); print(f"error px: mean {e.mean():.1f}, worst {e.max():.1f} = {100 * e.mean() / H:.2f}% of the height; each: {e.round(1)}"); return cam(best.x)

def on_plane(c, pixel, axis, value):
    """The point on the car behind a pixel, if it lies on the plane axis (0 x, 1 y, 2 z) = value, e.g. the side wall z = 1.475."""
    d = c["R"].T @ np.array([(pixel[0] - c["W"] / 2) / c["f"], (pixel[1] - c["H"] / 2) / c["f"], 1]); eye = -c["R"].T @ c["t"]; return eye + d * (value - eye[axis]) / d[axis]

def overlay(photo, path, c, out):
    """The model laid half transparent over the photo, with its outlines in red."""
    p = np.asarray(Image.open(photo).convert("RGB")).astype(float); im, ids = picture(path, c); M = read(path)[4]
    m = np.where(ids == 0, "", M[np.abs(ids) - 1]); e = np.zeros(ids.shape, bool); e[:, 1:] |= m[:, 1:] != m[:, :-1]; e[1:] |= m[1:] != m[:-1]
    o = np.where(ids[..., None] == 0, p, (p + im) / 2); o[e] = (255, 0, 0); Image.fromarray(o.astype("uint8")).save(out)
```

### check.py: the checks

`python check.py FOLDER 1.000` checks a finished folder. The number is the wheels' back to back distance in metres. A car takes 10 to 20 seconds.

```python
import glob, json, os, sys
import numpy as np
from look import read, draw, look_at
INSIDE = {"floor", "ceiling", "lining", "seat", "seatbase", "lightstrip", "toilet", "desk", "partition"}   # add every interior material you use
WHEEL = float(sys.argv[2]) if len(sys.argv) > 2 else 1.000                                           # back to back: 1.000, 1.297 or 1.360
CLIPS = [f"doors_{a}_{b}" for a in ("open", "close") for b in ("left", "right", "both")]

def doors(G, acc):
    bad = []; D = {i: n for i, n in enumerate(G["nodes"]) if n["name"].startswith("door_")}; A = {a["name"]: a for a in G.get("animations", [])}
    if sorted(A) != sorted(CLIPS): bad.append(f"clips are {sorted(A)}")
    if set(D) - set(G["nodes"][G["scenes"][0]["nodes"][0]].get("children", [])): bad.append("a door leaf is not a child of the root node")
    for i, n in D.items():
        e = n["extras"]["door"]; t = n["translation"]
        if (e["side"] == "left") != (t[2] > 0) or n["name"] != f"door_{e['side'][0].upper()}{e['number']}{e['leaf']}": bad.append(f"{n['name']}: name, side and place disagree")
        x = np.concatenate([acc(p["attributes"]["POSITION"])[:, 0] for p in G["meshes"][n["mesh"]]["primitives"]])
        if abs(x.min() + x.max()) > .05: bad.append(f"{n['name']}: the pivot is not in the middle of the leaf")
    for name, a in A.items():
        side = name.split("_")[2]; want = {i for i, n in D.items() if side in ("both", n["extras"]["door"]["side"])}
        if {c["target"]["node"] for c in a["channels"]} != want: bad.append(f"{name} moves the wrong leaves")
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; t, v = acc(s["input"]).ravel(), acc(s["output"]); n = D[c["target"]["node"]]; p = np.array(n["translation"]); q = p + n["extras"]["door"]["openOffset"]
            if not (np.allclose(v[0], p if "open" in name else q, atol=1e-4) and np.allclose(v[-1], q if "open" in name else p, atol=1e-4)): bad.append(f"{name}: {n['name']} starts or stops in the wrong place")
            if abs(t[-1] - (2.0 if "open" in name else 2.5)) > .001: bad.append(f"{name} lasts {t[-1]} s")
    return bad

def seen(T, M):
    """From outside, doors shut, glass counted as solid: no inside material and no back of a surface may show."""
    bad = {}; c = np.array([(T[..., 0].min() + T[..., 0].max()) / 2, 2.3, 0]); L = np.ptp(T[..., 0]) + 2
    for a in range(7, 360, 30):                             # odd angles, so that no wall is seen exactly edge on
        for e in (-15, 5, 35):
            d = np.array([np.cos(np.radians(a)) * np.cos(np.radians(e)), np.sin(np.radians(e)), np.sin(np.radians(a)) * np.cos(np.radians(e))]); w = max(abs(d[2]) * L, 6 + abs(d[0]) * 2)
            i = draw(T, look_at(c + d * 40, c, 70, int(w * 70), 520, flat=True)); k = np.abs(i[i != 0]) - 1; back = i[i != 0] < 0; glass = np.isin(M[k], ["glass", "cabgl"])
            for what, q in (("inside part shows", np.isin(M[k], list(INSIDE))), ("back of a surface shows", back & ~glass)):
                for t, n in zip(*np.unique(k[q], return_counts=True)): bad.setdefault((what, M[t]), []).append((n, t, a, e))
    out = []
    for (what, m), q in bad.items():
        n = sum(v[0] for v in q); _, t, a, e = max(q)
        if n > 25: out.append(f"{what}: {m}, {n} pixels in all, most at {T[t].mean(0).round(2).tolist()} seen from {a} degrees round, {e} up")
    return out

def layers(T, M):
    """Two materials in one plane, on top of each other or less than 3 mm apart: they flicker."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s = np.linalg.norm(n, axis=1); n = n / s[:, None]; lo, hi, c = T.min(1), T.max(1), T.mean(1); out = {}
    for i in np.where(s > 4e-4)[0]:
        near = np.where((M != M[i]) & (lo - .003 <= c[i]).all(1) & (hi + .003 >= c[i]).all(1))[0]
        for j in near:
            if abs(n[i] @ n[j]) > .999 and abs((T[j, 0] - c[i]) @ n[i]) < .003:
                e = [np.cross(T[j, (k + 1) % 3] - T[j, k], c[i] - T[j, k]) @ n[j] for k in range(3)]
                if min(e) > 1e-6: out.setdefault(tuple(sorted((M[i], M[j]))), c[i].round(2).tolist())
    return [f"{a} and {b} lie on top of each other at {p}" for (a, b), p in out.items()]

def shading(T, N, M, O):
    """An edge where the light breaks at one end and not at the other shows as a crease in a smooth surface."""
    E = {}; K = np.round(T * 2000).astype(int)
    for i in range(len(T)):
        for a in range(3):
            p, q = (tuple(K[i, a]), a), (tuple(K[i, (a + 1) % 3]), (a + 1) % 3); p, q = sorted((p, q)); E.setdefault((M[i], O[i], p[0], q[0]), []).append((i, p[1], q[1]))
    out = {}; ang = lambda u, v: np.degrees(np.arccos(np.clip(u @ v, -1, 1)))
    for (m, *_), f in E.items():
        if len(f) == 2:
            (i, a, b), (j, c, d) = f; g = sorted((ang(N[i, a], N[j, c]), ang(N[i, b], N[j, d]))); l = np.linalg.norm(T[i, a] - T[i, b])
            if g[0] < 1 and g[1] > 8 and l > .03: out.setdefault(m, []).append(T[i].mean(0).round(2).tolist())
    return [f"shading of {m} breaks along part of an edge in {len(v)} places, first at {v[0]}" for m, v in out.items()]

def floating(T, M):
    """Groups of joined triangles whose box touches no other group."""
    ids = {}; up = list(range(len(T)))
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for i, t in enumerate(np.round(T * 500).astype(int)):
        for p in map(tuple, t): up[top(i)] = top(ids.setdefault(p, i))
    g = np.array([top(i) for i in range(len(T))]); U = np.unique(g); lo = np.array([T[g == u].min((0, 1)) for u in U]) - .004; hi = np.array([T[g == u].max((0, 1)) for u in U]) + .004
    return [f"{M[u]} at {((lo[k] + hi[k]) / 2).round(2).tolist()} touches nothing" for k, u in enumerate(U) if ((lo <= hi[k]) & (hi >= lo[k])).all(1).sum() < 2]

if __name__ == "__main__":
    d = sys.argv[1]; F = json.load(open(f"{d}/formation.json")); have = {os.path.basename(p)[:-4] for p in glob.glob(f"{d}/*.glb")}; bad = 0
    if {c["file"] for c in F} != have: bad += 1; print("formation.json and the files differ:", {c["file"] for c in F} ^ have)
    for c in F:
        if set(c) < {"file", "flip", "gap", "length"}: bad += 1; print(c["file"], "lacks one of file, flip, gap, length")
    for name in sorted(have):
        G, acc, T, N, M, O, _ = read(f"{d}/{name}.glb"); L = next((c["length"] for c in F if c["file"] == name), 20); w = np.abs(T[M == "wheel"]); b = doors(G, acc) + seen(T, M) + layers(T, M) + shading(T, N, M, O) + floating(T, M)
        if not G.get("images"): b.append("no picture yet: every car needs its texture")
        for p in [p for m in G["meshes"] for p in m["primitives"] if "baseColorTexture" in G["materials"][p["material"]].get("pbrMetallicRoughness", {})]:
            q = acc(p["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in p["attributes"] else np.array([-1])
            if q.min() < 0 or q.max() > 1: b.append(f"{G['materials'][p['material']]['name']} reaches outside the picture")
        disc = w[np.ptp(w[..., 2], axis=1) < 1e-4][..., 2]; inner = disc[disc > .3].min() * 2
        if abs(inner - WHEEL) > .006: b.append(f"wheels are {inner:.3f} m back to back, not {WHEEL}")
        lo, hi = T.min((0, 1)), T.max((0, 1))
        if not -.05 < lo[1] < .02 or lo[0] < -.4 or hi[0] > L + .15 or abs(lo[2] + hi[2]) > .05: b.append(f"size or place: from {lo.round(2).tolist()} to {hi.round(2).tolist()} in a length of {L}")
        if (np.einsum("ijk,ik->ij", N, np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])) < 0).any(): b.append("some normals point against their triangle")
        bad += len(b); print(f"{name}: {len(T)} triangles, {os.path.getsize(f'{d}/{name}.glb') // 1024} KB,", "OK" if not b else "\n   " + "\n   ".join(b))
    sys.exit(bad > 0)
```

## 5. Measure before you build

A photo becomes a measuring tool once you know where its camera stood. `fit` works that out from points whose place on the car is known. Then you can lay the model over the photo, and read new places off it.

1. **Start from known sizes:** car length, body width, roof height, distance between bogie centres (often 13.8 m on a 20 m car), wheelbase (often 2.1 m), wheel diameter (often 0.86 m), rail top at 0. Look each of them up for the train.
2. **Scale a drawing, then trace it.** If a 20,000 mm car is 1,600 pixels long, that is 80 pixels per metre, so a window 110 pixels wide is 1.375 m.
3. **Fit a camera** to each photo with 8 or more points that can be found exactly: corners of doors and windows, ends of the roof line, wheel centres.
4. **Read off the rest** with `on_plane`, for example every window edge on the side wall.
5. **Write a table** of all measurements with the source of each, and show it to the contributor.

```python
from look import *
W, H = Image.open("front34.jpg").size
cam = fit([((0.15, 0.93, 1.37), (412, 688)), ((0.15, 3.10, 1.475), (405, 301)), ((0.15, 3.10, -1.475), (171, 309)),
           ((4.10, 1.88, 1.475), (655, 497)), ((10.87, 2.85, 1.475), (873, 402)), ((19.85, 3.10, 1.475), (1010, 398))], W, H)   # and more
print(on_plane(cam, (702, 455), 2, 1.475))            # the place on the left side wall behind this pixel
overlay("front34.jpg", "car01_kuha_e000_0.glb", cam, "overlay.png")
```

**What goes wrong here**

- **All points on one plane.** A fit on the front face alone looks perfect and is wrong. Use the front and the side wall together.
- **A cropped photo.** The fit assumes that the lens pointed at the middle of the picture. Ask for the original.
- **A large error.** The average should be under 0.3% of the picture's height: 3 pixels in a photo 1,000 high. One point far off is usually a mistyped or misread point.
- **Trusting a depth from one photo.** How far a nose or a lip sticks out hardly shows from the front. Fit the same shape to two or three photos from different angles before you believe it.
- **Drawing against photo.** They sometimes disagree, even by 0.3 m on a window. Follow the photo and note it.
- **Comparing side by side.** It hides errors that an overlay shows at once. Always overlay.

## 6. Build one middle car

This script builds a complete simple car: 20 m long, 2.95 m wide, four double doors a side. Run it first to see that everything works, then replace its numbers with the measured ones. `python build_e000_0.py out`, then `python check.py out`, should report 3,084 triangles and one line, "no picture yet". That line goes away in section 8.

```python
import json, os, sys
from carkit import *
# half body section: (distance from the centre line, height), from the foot of the side to the middle of the roof
HALF = [(1.37, .93), (1.42, 1.30), (1.475, 1.55), (1.475, 3.10), (1.435, 3.25), (1.30, 3.365), (1.00, 3.465), (.55, 3.55), (0, 3.575)]
X0, X1, LENGTH = .15, 19.85, 20.0                    # end walls, and the length the car takes up in the train
SILL, HEAD, IN, FLOOR = 1.08, 2.95, 1.40, 1.165      # doorway bottom and top, inside face of the wall, floor
DOORS, WINDOWS = [2.45, 7.49, 12.51, 17.55], [(4.10, 5.84), (9.13, 10.87), (14.16, 15.90)]
W, H = zip(*HALF)
side_z = lambda y: float(np.interp(y, H[:4], W[:4]))
roof_y = lambda z: float(np.interp(-abs(z), [-w for w in W[3:]], H[3:]))
paint = lambda y: "livery_stripe" if 1.30 < y < 1.55 else "stain"          # the stripe IS the wall there; nothing is laid on top
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def wall(M, s, x0, x1, y0, y1, m=None, inset=0.0):                         # follows the section, split at each of its corners
    ys = [y0] + [h for h in H[:4] if y0 + 1e-6 < h < y1 - 1e-6] + [y1]
    for a, b in zip(ys, ys[1:]): M.fan(m or paint((a + b) / 2), [(x, y, s * (side_z(y) - inset)) for x, y in rect(x0, x1, a, b)], (0, 0, s))

def window(M, s, x0, x1, w):                                               # one wall piece per window, x0 and x1 half way to its neighbours
    h = rounded(w[0], w[1], 1.88, 2.85); at = lambda z: (lambda x, y: (x, y, s * z)); ring = lambda z: [at(z)(*p) for p in h]
    wall(M, s, x0, x1, H[0], 1.55); M.panel("stain", x0, x1, 1.55, 3.10, h, at(1.475), (0, 0, s))
    M.strip("reveal", ring(1.475), ring(IN), inward=True); M.fan("glass", ring(1.445), (0, 0, s))
    M.panel("lining", x0, x1, 1.55, 2.98, h, at(IN), (0, 0, -s)); M.fan("lining", [(x, y, s * 1.34) for x, y in rect(x0, x1, FLOOR, 1.55)], (0, 0, -s))
    M.fan("lining", [(x0, 1.55, s * 1.34), (x1, 1.55, s * 1.34), (x1, 1.55, s * IN), (x0, 1.55, s * IN)], (0, 1, 0))

def doorway(M, s, n, d, x0, x1, half=.65):                                 # two leaves, .06 m behind the wall, that slide into it
    a, b = d - half, d + half; wall(M, s, a, b, H[0], SILL); wall(M, s, a, b, HEAD, 3.10)
    for u, v in ((x0, a), (b, x1)):
        wall(M, s, u, v, H[0], 3.10); M.fan("lining", [(x, y, s * 1.34) for x, y in rect(u, v, FLOOR, 2.98)], (0, 0, -s))
    M.fan("lining", [(x, y, s * 1.34) for x, y in rect(a, b, HEAD, 2.98)], (0, 0, -s))
    ys = [SILL, 1.30, 1.55, HEAD]
    for x, o in ((a, 1), (b, -1)):
        for p, q in zip(ys, ys[1:]): M.fan("reveal", [(x, p, s * side_z(p)), (x, q, s * side_z(q)), (x, q, s * (side_z(q) - .06)), (x, p, s * (side_z(p) - .06))], (o, 0, 0))
    for y, o in ((SILL, 1), (HEAD, -1)): M.fan("reveal", [(a, y, s * side_z(y)), (b, y, s * side_z(y)), (b, y, s * 1.34), (a, y, s * 1.34)], (0, o, 0))
    M.fan("reveal", [(a, SILL, s * 1.34), (b, SILL, s * 1.34), (b, FLOOR, s * 1.34), (a, FLOOR, s * 1.34)], (0, 0, s))
    for letter, u, v, way in (("a", a - .01, d, -1), ("b", d, b + .01, 1)):     # 1 cm wider than the opening, so no slit shows beside it
        with M.leaf(s, n, letter, ((u + v) / 2, 2.0, s * 1.415), way * half):
            h = rounded(u + .12, v - .12, 1.88, 2.80, .07); at = lambda x, y: (x, y, s * 1.415)
            wall(M, s, u, v, SILL - .01, 1.55, "leaf", .06); M.panel("leaf", u, v, 1.55, HEAD + .01, h, at, (0, 0, s)); M.fan("glass", [at(*p) for p in h], (0, 0, s))

def end(M, x, o):                                                          # o: +1 or -1, the way this end wall faces
    G, T = .45, 3.02; ys = sorted({*H, FLOOR, T}); z = lambda y: side_z(y) if y <= 3.10 else float(np.interp(y, H[3:], W[3:]))
    for a, b in zip(ys, ys[1:]):
        for s in (-1, 1):
            i = G if FLOOR <= a < T else 0
            M.fan("stain", [(x, a, s * i), (x, a, s * z(a)), (x, b, s * z(b)), (x, b, s * i)], (o, 0, 0))
    hole = rounded(-.25, .25, 2.1, 2.8, .07); at = lambda z, y: (x - o * .06, y, z); q = rect(-G, G, FLOOR, T)
    M.panel("leaf", -G, G, FLOOR, T, hole, at, (o, 0, 0)); M.fan("glass", [at(*p) for p in hole], (o, 0, 0))
    M.strip("reveal", [(x, y, z) for z, y in q], [at(*p) for p in q], inward=True)
    M.fan("lining", [(x - o * .07, y, z) for z, y in rect(-1.33, -G, FLOOR, 2.98)], (-o, 0, 0)); M.fan("lining", [(x - o * .07, y, z) for z, y in rect(G, 1.33, FLOOR, 2.98)], (-o, 0, 0))

def bogie(M, c, inner=.50, outer=.62):                                     # inner, outer: tread faces for 1,067 mm gauge
    for x in (c - 1.05, c + 1.05):
        rim = lambda r, z: [(x + r * np.cos(t), .43 + r * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False) + np.pi / 16]
        M.strip("wheel", [(px, py, -.90) for px, py, _ in rim(.08, 0)], [(px, py, .90) for px, py, _ in rim(.08, 0)])
        for s in (-1, 1):
            for r, z0, z1 in ((.46, inner, inner + .02), (.43, inner + .02, outer)):     # flange, then tread
                M.strip("wheel", rim(r, s * z0), rim(r, s * z1)); M.fan("wheel", rim(r, s * z1), (0, 0, s))
            M.fan("wheel", rim(.46, s * inner), (0, 0, -s)); M.box("bogie", (x - .16, x + .16), (.33, .61), sorted((s * .86, s * 1.10)))
    for s in (-1, 1): M.box("bogie", (c - 1.3, c + 1.3), (.60, .84), sorted((s * .90, s * 1.04)))
    M.box("bogie", (c - .28, c + .28), (.56, .95), (-.90, .90))

def air_conditioner(M, x0, x1, half=1.02, top=3.97):                       # arched; its foot goes 3 cm into the roof, so no gap shows
    f = roof_y(half) - .03; P = [(-half, f)] + [(half * np.sin(t), f + (top - f) * np.cos(t) ** .5) for t in np.radians(np.linspace(-80, 80, 13))] + [(half, f)]
    A, B = [[(x, y, z) for z, y in P] for x in (x0, x1)]; M.strip("ac", A, B, closed=False); M.fan("ac", A, (-1, 0, 0)); M.fan("ac", B, (1, 0, 0))

def middle_car():
    M = Mesh(); stops = [X0] + [x for d in DOORS for x in (d - .80, d + .80)] + [X1]
    for s in (-1, 1):
        for n, d in enumerate(DOORS, 1): doorway(M, s, n, d, d - .80, d + .80)
        for w, x0, x1 in zip(WINDOWS, stops[2:-1:2], stops[3:-1:2]): window(M, s, x0, x1, w)
        for x0, x1 in (stops[:2], stops[-2:]):
            wall(M, s, x0, x1, H[0], 3.10); M.fan("lining", [(x, y, s * 1.34) for x, y in rect(x0, x1, FLOOR, 2.98)], (0, 0, -s))
        for x0, x1 in zip(stops[2:-1:2], stops[3:-1:2]):                    # seats end short of the lining at every height
            M.box("seatbase", (x0 + .1, x1 - .1), (FLOOR - .01, 1.55), sorted((s * .96, s * 1.31))); M.box("seat", (x0 + .09, x1 - .09), (1.50, 1.62), sorted((s * .86, s * 1.32)))
    top = [(-w, h) for w, h in HALF[3:]] + [(w, h) for w, h in HALF[3:-1][::-1]]
    for (za, ya), (zb, yb) in zip(top, top[1:]):
        M.fan("stain" if min(ya, yb) < 3.24 else "roof", [(X0, ya, za), (X1, ya, za), (X1, yb, zb), (X0, yb, zb)], (0, ya + yb - 5, za + zb))
    for x, o in ((X0, -1), (X1, 1)): end(M, x, o)
    level = lambda m, y, z, up, i=0: M.fan(m, [(X0 + i, y, -z), (X1 - i, y, -z), (X1 - i, y, z), (X0 + i, y, z)], (0, up, 0))
    level("floor", FLOOR, 1.34, 1, .07); level("ceiling", 2.98, 1.40, -1, .07); level("black", H[0], W[0], -1)     # floor and ceiling stop inside the end doors
    for c in (3.1, 16.9): bogie(M, c)
    M.box("equip", (7.2, 9.6), (.42, .95), (-1.16, 1.16)); M.box("equip", (10.2, 12.4), (.50, .95), (-1.16, 1.16)); air_conditioner(M, 7.9, 12.1)
    return M

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); name = "car01_saha_e000_0"
    print(name, write_glb(middle_car(), f"{out}/{name}.glb", name), "triangles")
    json.dump([dict(file=name, flip=False, gap=0.0, length=LENGTH)], open(f"{out}/formation.json", "w"), indent=1)
```

**Body**

- Take the body section from an end-on photo or drawing. The lower side usually curves inwards. Its foot is level with the foot of the cab, often about 0.90 to 0.95 m above the rail. Too high a foot is easy to miss and shows as a step behind the cab.
- One wall piece per window, meeting half way between two windows.
- **Paint stripes into the wall, never onto it.** Cut the wall where the colour changes. A strip laid 1 mm above the wall flickers from 100 m away, one laid 1 cm above it from 300 m.
- Let parts run a little into each other. Two surfaces in the same plane flicker, and two parts that only just meet show a slit.
- Every window must end before the end of the car.
- Middle cars have a front and a rear too. Check on photos which end carries the pantograph and where the air conditioner sits.

**Roof**

- The roof is curved, so a flat-bottomed box leaves a gap of 4 to 9 cm under its edges. Sink the foot of every air conditioner, ventilator, aerial and insulator about 3 cm into the roof at its outermost point, as `air_conditioner` does.
- Most air conditioners have an arched top and round shoulders. A square box of the right height looks too tall.
- Pantograph: check which way the elbow points. Model it raised, at its real height: its head is usually 4.8 to 5.0 m above the rail.

**Underfloor and bogies**

- Different car types have different boxes. Place them from side photos and let them reach the floor. Hang tanks on two straps.
- Give wheels 16 or more sides, and change `inner` and `outer` for the train's gauge.
- An ordinary car has two bogies with two axles each. Keep every wheel in `wheel` and every bogie frame in `bogie`, and use those two names for nothing else.

**Interior**

- Keep it simple: floor, ceiling, seats, end walls, partitions. It shows through the windows and the open doors.
- The ceiling lights are long strips in `lightstrip`, just under the ceiling. The example car leaves them out, so add them.
- Small fittings, such as straps and poles, aren't needed.
- The lower wall slopes in, so seats that fit at window height can stick out at the bottom.
- The gangways of two cars meet. The frame or bellows at each car end reaches the end of the car's length, and from there a tongue that is 1 cm thinner on every side runs 12 cm further, into the walls of the next car's frame. So they look like one block, on a curve too. `generators/detailed/texkit/gangways.py` adds this to finished cars.
- A toilet stands in one corner of the car end, from the side wall to the edge of the gangway door and no further. Its aisle wall is often curved. Keep the gangway door and its window clear, and end the block inside the end wall.

## 7. The cab

This is the part people look at. Expect several rounds.

1. **Take the outline of the front** from a straight front photo, and the depth from the side and angled photos.
2. **Build the shell as one smooth surface.** For a flat front with rounded edges, `cab_corner` below joins the front to the body. For a streamlined nose, make cross-sections at 20 or more places along X, all with the same number of points in the same order, and join each to the next with `strip(..., closed=False)`.
3. **Cut the windscreen, lamps, displays and colour areas into the front** as pieces of the same surface, with `panel` or your own strips. Put the glass a little behind its frame.
4. **Skirt:** a thin plate, about 3 cm thick, with a back. The space between skirt and cab is open on the real train. It only looks black because it is in shadow, so never fill it with a block. Model just the coupler and the brackets there, each running up into the body, and close the underside of the cab with a dark sheet.
5. **Inside the cab:** a simple `desk` block, a driver's seat, and the wall behind the driver with its door shut.
6. **The rest:** wipers, crew door with its handrails, aerials.

```python
def cab_corner(M, m, face, section, radius, steps=7):
    """The rounded edge between the cab front and the body, as one smooth surface. face, section: the same number of (z, y) points, in the same order,
    the outline of the flat front at x = 0 and of the body behind it. Both ends run on without a crease."""
    face, section = np.array(face, float), np.array(section, float); rings = []
    for a in np.radians(np.linspace(90, 0, steps)):
        P = section + (face - section) * (1 - np.cos(a)); rings.append([(radius * (1 - np.sin(a)), y, z) for z, y in P])
    for A, B in zip(rings, rings[1:]): M.strip(m, A, B, closed=False)
```

**What goes wrong here**

- **Wedge-shaped gaps at the corners.** If the front bends at some height, the corner pieces must have a point at that same height. Both sides of every joint need the same points.
- **Stripes that jump at the corner.** A stripe runs on round it. Cut each piece exactly along the border of the colour instead of giving whole pieces one colour.
- **A frame that is too thick.** The rim round the glass is often thinner and more even than you expect. Measure it.
- **A lip that sticks out too far.** Most joints under the windscreen are shallow creases.
- **Where the roof colour ends.** Look at which line it stops at, and at the top corners.
- **Creases on a smooth nose.** `normals` smooths faces that meet at less than 38 degrees. If a nose has some edges just above and some just below that, it gets half a crease. Add more sections, or work out the directions from the surface itself.
- **Stripes on the inside.** A cab wall or a door leaf made of one sheet shows its paint from the inside too, through the windows. Give each of them an inner face in `lining`, about 2 cm behind the painted one and facing into the car, inside the same `with M.leaf(...)` block for a door.
- **Triangles facing inwards.** They look right until shadows are drawn, and then the car is striped. Give every shape its `out` direction, mirrored parts too.

## 8. Textures

Every car needs a texture, and a set isn't finished until every car has one. Add them when the shape is right, because a changed shape means drawing them again. Each car gets one picture, which holds the fine detail that would be wasteful as geometry. Anything that matters from a distance, such as a stripe, a lamp or a grille that stands out, is geometry with its own material.

**What every car's texture shows**

- Sides: window rubbers and pane bars, door frames, the edges where door leaves meet, handles and buttons, service hatches.
- Lettering: the train's real car numbers, from one real set, and signs such as those for wheelchairs or Green Cars, where the real car has them.
- Roof: ribs or panel lines, and the fans and mesh of the air conditioner.
- Underfloor: the doors of the equipment boxes, and simple lines on bogies and wheels.
- Cab cars: windscreen rubber, wipers if they aren't modelled, the crew door with its handle, and the panel lines of the front.

**How to draw it**

- Take every position from the photos and the table of measurements, as for the shape.
- The picture is multiplied with the material's colour: white leaves the colour as it is, grey and black darken it. So draw dark lines on white.
- Never put a livery colour in it. Displays stay blank, without a texture.
- Draw it like the printing on a model train: crisp, even lines. No dirt, no shadows, no pieces of photos.
- At most 256 colours and 4096 x 2048 pixels, with 200 to 280 pixels per metre on the sides.

Save this as `paint.py`. It textures the example car: `python paint.py out`, then `python check.py out`, now ends in OK. Give it your train's measurements, a line for each car, and a drawing of the cab front with its own view from X = 0.

```python
import io, json, sys
from PIL import Image, ImageDraw, ImageFont
from build_e000_0 import *
PX, WIDE, HIGH = 200, 4096, 2048                                            # pixels per metre, size of the picture
LEFT, RIGHT, ABOVE, LOW_L, LOW_R = 10, 500, 990, 1600, 1825                 # where each view starts: left side, right side, roof, underfloor left and right

def place(u, v, blank): return np.c_[np.where(blank, WIDE - 8, u) / WIDE, np.where(blank, 1000, v) / HIGH]        # faces that no view shows go to a white spot
def along(P, N): return np.where(N[:, 2] > 0, P[:, 0], LENGTH - P[:, 0]) * PX + 20
def side(P, N): return place(along(P, N), np.where(N[:, 2] > 0, LEFT, RIGHT) + (3.3 - P[:, 1]) * PX, np.abs(N[:, 2]) < .5)
def above(P, N): return place(P[:, 0] * PX + 20, ABOVE + (P[:, 2] + 1.5) * PX, np.abs(N[:, 0]) > .7)
def below(P, N): return place(along(P, N), np.where(N[:, 2] > 0, LOW_L, LOW_R) + (1.05 - P[:, 1]) * PX, np.abs(N[:, 2]) < .5)
UV = dict(stain=side, livery_stripe=side, leaf=side, roof=above, ac=above, equip=below, bogie=below, wheel=below)

def paint(number):
    im = Image.new("RGB", (WIDE, HIGH), "white"); d = ImageDraw.Draw(im); dark, mid, pale = (45,) * 3, (120,) * 3, (190,) * 3
    for row, left in ((LEFT, True), (RIGHT, False)):
        at = lambda x, y: ((x if left else LENGTH - x) * PX + 20, row + (3.3 - y) * PX)
        def frame(x0, x1, y0, y1, colour, w, r=0): (a, b), (c, e) = at(x0, y1), at(x1, y0); d.rounded_rectangle([min(a, c), b, max(a, c), e], r * PX, outline=colour, width=w)
        for x0, x1 in WINDOWS: frame(x0 - .03, x1 + .03, 1.85, 2.88, dark, 6, .12)                                # window rubber
        for n in DOORS:
            frame(n - .67, n + .67, SILL - .02, HEAD + .02, mid, 3); d.line([at(n, SILL), at(n, HEAD)], fill=dark, width=5)           # door frame, meeting edges
            for x in (n - .33, n + .33): frame(x - .23, x + .23, 1.86, 2.82, dark, 5, .08)                        # rubbers of the leaf windows
            frame(n - .10, n - .06, 1.70, 1.78, mid, 2); frame(n + .06, n + .10, 1.70, 1.78, mid, 2)              # handles
        for x in (3.5, 8.4, 13.5): frame(x, x + .5, .98, 1.26, mid, 2)                                            # service hatches
        d.text(at(10, 1.70), number, fill=dark, font=ImageFont.load_default(24), anchor="mm")
    top = lambda x, z: (x * PX + 20, ABOVE + (z + 1.5) * PX)
    for z in np.arange(-1.2, 1.21, .2): d.line([top(X0, z), top(X1, z)], fill=pale, width=2)                      # roof ribs
    d.rectangle([*top(7.9, -1.1), *top(12.1, 1.1)], fill="white")                                                # the air conditioner: plain, then fans and mesh
    for x in (8.8, 11.2):
        d.ellipse([*top(x - .4, -.4), *top(x + .4, .4)], outline=mid, width=4)
        for z in np.arange(-.3, .31, .1): d.line([top(x - .3, z), top(x + .3, z)], fill=mid, width=2)
    for row, left in ((LOW_L, True), (LOW_R, False)):                                                             # equipment box doors
        for x0, x1, y in ((7.2, 9.6, .42), (10.2, 12.4, .50)):
            for a in np.arange(x0 + .05, x1 - .5, .58):
                p, q = sorted((v if left else LENGTH - v) * PX + 20 for v in (a, a + .52)); d.rectangle([p, row + .13 * PX, q, row + (1.0 - y) * PX], outline=mid, width=3)
    b = io.BytesIO(); im.quantize(256).save(b, "PNG", optimize=True); return b.getvalue()

if __name__ == "__main__":
    for name, number, car in (("car01_saha_e000_0", "E000-1", middle_car),):                                      # one line per car
        print(name, write_glb(car(), f"{sys.argv[1]}/{name}.glb", name, png=paint(number), uv=UV), "triangles")
```

Look at each textured car in Blender or the viewer, from both sides and from above, because `look.py` shows no textures. Lettering must not be mirrored, frames must sit round their openings, and lines must meet at the doors.

## 9. Check, compare, fix

Run these on **every car**, not only the first, and report each line with its result.

| Check | Passes when |
|---|---|
| `check.py` on the folder | every car ends in OK, or each line left has a reason that you can name |
| Overlays | front, side and angled front line up with the photos, and so do Green Cars and other special cars |
| Close-ups of both cab corners, top and bottom, from both sides | no slits, notches, steps or stray triangles |
| Low view of the front | skirt, coupler and brackets hang from something, and light passes through the gap |
| `picture(..., doors=1)` from both sides | leaves slide into the wall; floor and door frame have no holes |
| Both car ends, looked at end on | nothing but the gangway door shows through its opening |
| Both sides straight on | seats, toilet and floor stay inside the walls; pantographs and air conditioners are at the right end |
| Textures on every car, looked at from both sides, above and the front | all the details listed in section 8 are there, in the right places, and no lettering is mirrored |
| Optional: the [glTF validator](https://github.khronos.org/glTF-Validator/) | no errors |

`check.py` finds: wrong door names, sides, pivots, offsets and clips; inside parts or the backs of surfaces that show from outside (slits, holes, a toilet through the wall, reversed triangles); two materials in one plane; half creases in smooth surfaces; parts that touch nothing; wrong gauge; cars without a texture; and files that don't match `formation.json`. It only knows the materials you list, so add yours to `INSIDE`. It can't tell whether the train looks right.

**Then ask what looks off.** Put the model beside and over each photo and write a list of every difference: place, size in centimetres, and which photo shows it. Fix them from the largest down, draw the overlays again, and repeat until what is left is under about 3 cm or can't be seen in any photo. Give the contributor the final list, with what you left and why.

**Then compare it with the baseline.** Take the baseline set of the same kind (section 1) and draw one of its cab cars and one of its middle cars with the script in section 10, from the same angles as yours. Put each pair side by side and list where yours falls short: smoothness, clean joints and borders, texture detail, doors, interior. The trains differ, so compare how well they are made, not their shape. Fix what you listed, and draw them again.

## 10. Preview pictures

Preview pictures need shadows, or the train looks unnatural and faults stay hidden. This script draws one car from the front, the side, an angle and from low down. For the whole train, import every car, put each at the sum of the lengths and gaps before it, turn those with `flip` round, and keep car 1 at the front.

```python
# blender --background --python blender_preview.py -- CAR.glb OUT_DIR       (or: pip install bpy, then python blender_preview.py CAR.glb OUT_DIR)
import bpy, math, sys
from mathutils import Vector
car, out = sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=car); S = bpy.context.scene
for o in S.objects: o.animation_data_clear()                                  # doors stay shut
def add(data, name, place=(0, 0, 0)): o = bpy.data.objects.new(name, data); o.location = place; S.collection.objects.link(o); return o
ground = bpy.data.meshes.new("ground"); ground.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); add(ground, "ground")
m = bpy.data.materials.new("ground"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.22, .23, .22, 1); ground.materials.append(m)
sun = add(bpy.data.lights.new("sun", "SUN"), "sun"); sun.data.energy = 2; sun.data.angle = math.radians(4); sun.rotation_euler = (math.radians(42), 0, math.radians(-35))
S.world = bpy.data.worlds.new("sky"); S.world.use_nodes = True; b = S.world.node_tree.nodes.get("Background") or S.world.node_tree.nodes.new("ShaderNodeBackground"); b.inputs[0].default_value = (.8, .86, .9, 1); b.inputs[1].default_value = .5
S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.device = "CPU"; S.view_settings.view_transform = "Standard"; cam = add(bpy.data.cameras.new("cam"), "cam"); S.camera = cam
# Blender turns the car upright: its x stays, its left side (+Z in the file) is -Y here, up is Z
for name, eye, target, lens, size in (("front", (-16, 0, 2.0), (0, 0, 2.0), 85, (1000, 1000)), ("side", (10, -60, 2.2), (10, 0, 2.2), 95, (1600, 420)),
                                      ("oblique", (-9, -9, 4), (5.5, 0, 1.7), 40, (1600, 900)), ("low", (-5, -4, .5), (1.5, 0, 1.0), 35, (1600, 900))):
    cam.location = eye; cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    S.render.resolution_x, S.render.resolution_y = size; S.render.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True)
```

Run it with Blender: `blender --background --python blender_preview.py -- car01.glb pictures`. Preview pictures stay out of the repo, but are welcome in the pull request's text.

## 11. README and pull request

1. **The set's README:** copy the template in section 4 of CONTRIBUTING.md and fill it in. Keep the title in the form `# E000-0 (Example Line)` and the car table's headings `Car | File | Type | Notes`, because the viewer reads them. Keep the Author / Copyright line, with the contributor's name. If any part comes from another set in the repo, fill in this line under it, one for each set:

   ```markdown
   Reused parts: [the bogies and the air conditioners] come from [E231-1000](../e231-1000/README.md) by [YellowAquarium], [unchanged / changed: say what]. They are not my work and stay Copyright (c) 2026 [YellowAquarium], All Rights Reserved. They are reused here under ASSETS-LICENSE.md, for the Japanese Trains mod only.
   ```

   Also give the real livery colours, the track gauge, the body width, the colour of the display lettering, and which cab car has its headlamps on. List everything guessed under "Not checked", and the sources with links.
2. **The main README:** add a row to the "Detailed sets" table: `| E000-0 (Example Line, 10 cars, livery in grey) | JRE E000 Commuter (`tyo-e000-commuter`) | 1,067 mm |`. The middle column names the placeholder that the set takes the place of, with its name and id from `models/trains.csv`. Look there for the train under other names too, such as "Commuter" or "Suburban" for a subseries, and ask the contributor if it isn't clear. Write `none yet` only if there is no placeholder for it.
3. **The placeholder and the viewer's list:** run `python viewer/build_list.py --check` in the repo's main folder. If the train still has its placeholder, it names each thing to change: the folder to remove, the row in `models/trains.csv` and the ids in `viewer/liveries.json`. Do those and run it again until it passes. Then run `python viewer/build_list.py`. It must not print a note about the new set.
4. **Look at it in the viewer:** run `python -m http.server` in the same folder and open http://localhost:8000/viewer/. Look at every car, open the doors with the space bar, and try the wireframe.
5. **Bake it:** the train that you built is the raw version. `python tools/bake/bake.py e000-0` makes the baked one from it, with plain colours in place of the texture and doors that only slide, for programs that can't use the raw one. It checks its own work: open `models/baked/_check/report.txt` and the overview picture beside it, and correct the raw train until the report is in order. [Its README](tools/bake/README.md) explains every line of the report. Don't edit a baked file: if the raw train changes afterwards, bake it again. `models/baked/e000-0/` goes into the pull request with the raw set. Then the contributor makes the blueprints with the [blueprint generator](https://jptrains-viewer.pages.dev/blueprint-generator/), a web page: enter the personal key that YellowAquarium gives to contributors, drag the folder `models/detailed/e000-0/` onto it, check the credit (their name and YellowAquarium's), press **Draw**, then **Save everything**, and unpack the .zip file in the main folder of the repo. Never change these files: each has a stamp that breaks at any change. Without a key yet, leave the blueprints out and ask for one in the pull request. Run `python viewer/build_list.py` once more after that. [Its README](viewer/blueprint-generator/README.md) has every step.
6. **Pull request:** the contributor forks the repo on GitHub, adds the set's folder, its baked version in `models/baked/`, its blueprints in `blueprints/`, the script, the two README changes, what the check in step 3 asked for and `viewer/trains.json` on a new branch, and opens the pull request. Change nothing else.
7. **The checklist in the pull request is the contributor's to read and tick,** not yours. It covers ownership and the licence. Send only work that they made, parts reused from this repo with their credit, or work that they have written permission to submit. [CONTRIBUTING.md](https://github.com/YellowAquarium/jp-trains-2/blob/main/CONTRIBUTING.md#3-ownership-licence-and-trademarks) has the terms.

## 12. Before you say it is finished

Answer each of these with yes, no or not checked:

1. Is every car in `formation.json` there, in the real order, with the right cars turned round?
2. Does `check.py` pass for every car?
3. Do the overlays line up for the front, the side, the angled front and every special car?
4. Do all passenger doors open and close on the correct side, with crew doors shut?
5. Does every car have its texture, with the real car numbers?
6. Are the livery parts grey (or is the train a single livery one), and are the displays blank?
7. Are the lamps right on the first, last and inner cabs?
8. With the texture turned off, does every part still have the right colour?
9. Do the material names match the list in section 3, with a `desk` in every cab and `lightstrip` in every car?
10. Does every car in `formation.json` have its `length`?
11. Has the contributor seen the preview pictures and the list of remaining differences?
12. Does it hold up beside the baseline set, from the same angles?
13. Does the README name its author, its sources and what wasn't checked?
14. If parts come from other sets in the repo, does the README name the parts, the set, its author, and whether they were changed?
15. Does `python viewer/build_list.py --check` pass, so that no placeholder of this train is left?
16. Is the report of `python tools/bake/bake.py` in order for every car, and was it run after the last change to the raw train?

Now ask the contributor which train they want to build and what they have for it.
