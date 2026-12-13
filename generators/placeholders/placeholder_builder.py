"""Placeholder models for the Japanese Trains mod (Subway Builder).

Each placeholder is a plain white box at the train's real car length, width and height, standing on octagonal
wheels set to the train's track gauge. No other detail.

Same conventions as the low poly sets (lowpoly_kit.py): metres, built Z-up with the car along +X from x = 0 to
x = carLength, Y across the car (centre line y = 0), rail top at z = 0, written to .glb as Y-up.

Usage: python placeholder_builder.py <japanese-trains repo> <out dir> [skip ids comma separated]
"""
import csv, glob, json, os, struct, sys
import numpy as np

# ---------------------------------------------------------------- materials (same colours as lowpoly_kit.py)
MAT = {"white": dict(c=(244, 245, 241), metal=0.0, rough=0.45),
       "wheel": dict(c=(118, 114, 108), metal=0.7, rough=0.4)}

def lin(c):
    c = np.array(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist()

class Mesh:
    def __init__(self): self.t = {k: [] for k in MAT}
    def tri(self, m, a, b, c): self.t[m].append((a, b, c))
    def quad(self, m, a, b, c, d): self.tri(m, a, b, c); self.tri(m, a, c, d)
    def box(self, m, x0, x1, y0, y1, z0, z1):
        p = lambda x, y, z: np.array((x, y, z), float)
        v = [p(x0, y0, z0), p(x1, y0, z0), p(x1, y1, z0), p(x0, y1, z0), p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)]
        for a, b, c, d in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            self.quad(m, v[a], v[b], v[c], v[d])
    def wheel(self, x, zc, r, y0, y1, n=8):
        """Octagonal wheel (or tyre), axis along y, from y0 to y1."""
        ang = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n
        ring = lambda y: [np.array((x + r * np.cos(t), y, zc + r * np.sin(t))) for t in ang]
        A, B = ring(y0), ring(y1)
        for i in range(n):
            j = (i + 1) % n
            self.quad("wheel", A[i], A[j], B[j], B[i])
        ca, cb = np.array((x, y0, zc)), np.array((x, y1, zc))
        for i in range(n):
            j = (i + 1) % n
            self.tri("wheel", ca, A[j], A[i]); self.tri("wheel", cb, B[i], B[j])

def write_glb(M, path, name, extras=None):
    bin_ = bytearray(); views, accs, prims, mats = [], [], [], []; ntri = 0
    for m, L in M.t.items():
        if not L: continue
        P = np.array([[[p[0], p[2], -p[1]] for p in tr] for tr in L], np.float32)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ln = np.linalg.norm(n, axis=1)
        keep = ln > 1e-10; P = P[keep]; n = (n[keep] / ln[keep, None]).astype(np.float32)
        ntri += len(P)
        pos = P.reshape(-1, 3); nor = np.repeat(n[:, None, :], 3, axis=1).reshape(-1, 3)
        for arr, typ in ((pos, "POSITION"), (nor, "NORMAL")):
            off = len(bin_); b = arr.astype(np.float32).tobytes(); bin_ += b
            while len(bin_) % 4: bin_ += b"\0"
            views.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=34962))
            acc = dict(bufferView=len(views) - 1, componentType=5126, count=len(arr), type="VEC3")
            if typ == "POSITION": acc.update(min=arr.min(0).tolist(), max=arr.max(0).tolist())
            accs.append(acc)
        prims.append(dict(attributes=dict(POSITION=len(accs) - 2, NORMAL=len(accs) - 1), material=len(mats)))
        d = MAT[m]
        mats.append(dict(name=m, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin(d["c"]) + [1.0],
                         metallicFactor=d["metal"], roughnessFactor=d["rough"])))
    node = dict(name=name, mesh=0)
    if extras: node["extras"] = extras
    gl = dict(asset=dict(version="2.0", generator="JP Trains placeholder builder"), scene=0, scenes=[dict(nodes=[0])],
              nodes=[node], meshes=[dict(name=name, primitives=prims)], materials=mats,
              accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))])
    js = json.dumps(gl, separators=(",", ":")).encode()
    while len(js) % 4: js += b" "
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942)); f.write(bin_)
    return ntri

# ---------------------------------------------------------------- gauges
# Standalone trains (no gauge in their track list), real track gauges in mm.
STANDALONE_GAUGE = {
    "tyo-1000-ginza": 1435, "tyo-12-600-oedo-linear": 1435, "fko-3000-subway": 1435, "kob-5000-kaigan-linear": 1435,
    "sen-2000-tozai": 1435, "ngy-n1000-higashiyama-subway": 1435, "ngy-2000-meijo-subway": 1435,
    "ngy-6050-sakura-dori-subway": 1067, "osa-hankai-1001-tram": 1435, "kyo-eizan-900-kirara": 1067,
    "tyo-enoden-2000": 1067, "nis-1000-tram": 1435,
}
AGT = {"tyo-nippori-liner-330", "tyo-yurikamome-7300", "tyo-new-shuttle-2000", "tyo-yamaman-1000-yukarigaoka",
       "tyo-seibu-8500-yamaguchi", "ast-6000-astram-agt", "osa-new-tram-200", "kob-port-liner-2000", "kob-rokko-3000"}
STRADDLE = {"tyo-monorail-10000", "osa-monorail-3000", "oka-yui-rail-1000"}
SUSPENDED = {"tyo-shonan-monorail-5000", "tyo-chiba-monorail-1000", "tyo-chiba-monorail-0"}
RUBBER_METRO = {"spk-sapporo-5000-subway", "spk-sapporo-8000-subway", "spk-sapporo-9000-subway"}
LINEAR = {"tyo-12-600-oedo-linear", "fko-3000-subway", "kob-5000-kaigan-linear", "sen-2000-tozai",
          "osa-70-nagahori-linear", "osa-80-imazatosuji-linear", "tyo-yokohama-10000-green"}
SMALL_SUBWAY = {"tyo-1000-ginza", "tyo-2000-marunouchi", "tyo-02-marunouchi", "ngy-n1000-higashiyama-subway",
                "ngy-2000-meijo-subway", "kyo-50-tozai", "kyo-keihan-800-keishin"}
LOCO = {"jp-jrf-ef210", "jp-jrf-ef510", "jp-jrf-df200"}

# heights above rail (roof line, without pantographs or roof gear), metres
HEIGHT = {
    "jp-0-shinkansen": 4.00, "jp-100-shinkansen": 4.00, "jp-200-shinkansen": 4.00,
    "jp-e1-max": 4.485, "jp-e4-max": 4.485, "jp-e3-tsubasa": 4.08, "jp-400-tsubasa": 4.08,
    "jp-500-shinkansen": 3.69, "jp-e2-shinkansen": 3.70,
    "jp-l0-chuo-maglev": 3.10, "ngy-linimo-100-maglev": 3.45,
    "jp-jrf-ef210": 3.98, "jp-jrf-ef510": 3.98, "jp-jrf-df200": 4.08,
}
CLASS_HEIGHT = {"rail": 3.65, "shinkansen": 3.65, "small_subway": 3.50, "linear": 3.10, "tram": 3.60, "agt": 3.30,
                "straddle": 3.90, "suspended": 2.90, "rubber_metro": 3.60, "maglev": 3.10, "loco": 3.98}

def classify(e):
    i, n = e["id"], e["name"]
    if i in AGT: return "agt"
    if i in STRADDLE: return "straddle"
    if i in SUSPENDED: return "suspended"
    if i in RUBBER_METRO: return "rubber_metro"
    if "maglev" in i: return "maglev"
    if i in LOCO: return "loco"
    if i in LINEAR: return "linear"
    if i in SMALL_SUBWAY: return "small_subway"
    if "Tram" in n or i.endswith("-tram"): return "tram"
    if "Shinkansen" in n or "1435JP" in n: return "shinkansen"
    return "rail"

def gauge_of(e):
    """Track gauge in mm from the train's own track codes; the dual gauge entries only allow running, so they are ignored."""
    codes = sorted({c.split("-")[0] for c in e.get("compatibleTrackTypes", []) if c[:1].isdigit() and "/" not in c})
    gs = sorted({int(c[:4]) for c in codes})
    if len(gs) == 1: return gs[0], "track codes " + ", ".join(codes)
    if len(gs) > 1: raise ValueError(f"{e['id']}: several gauges {gs}")
    if e["id"] in STANDALONE_GAUGE: return STANDALONE_GAUGE[e["id"]], "real-world line (no gauge in the mod data)"
    return None, "no rail gauge (rubber tyres, monorail beam or maglev guideway)"

# ---------------------------------------------------------------- running gear layout per class
def running_gear(cls, L, gauge):
    """Returns wheel diameter, wheel width, half track (centre of wheel, mm-free metres), list of (axle x) and the
    z of the wheel centre. Rail wheels: back-to-back = gauge - 75 mm, 125 mm wide."""
    if cls == "agt":       d, w, yc, axles = 0.75, 0.25, 0.85, [L * 0.2, L * 0.8]
    elif cls == "straddle": d, w, yc, axles = 1.00, 0.30, 0.20, bogies(L, 0.35, 0.75)
    elif cls == "suspended": d, w, yc, axles = 0.80, 0.25, 0.30, bogies(L, 0.35, 0.60)
    elif cls == "rubber_metro": d, w, yc, axles = 0.90, 0.30, 0.95, bogies(L, 0.35, 1.05)
    elif cls == "maglev":  d, w, yc, axles = 0.60, 0.20, 0.85, bogies(L, 0.35, 1.00)
    else:
        w = 0.125
        yc = (gauge / 1000 - 0.075) / 2 + w / 2
        if cls == "loco":       d, axles = 1.12, [a for c in (0.18, 0.5, 0.82) for a in (L * c - 1.25, L * c + 1.25)]
        elif cls == "shinkansen": d, axles = 0.86, bogies(L, 0.35, 1.25)
        elif cls == "linear":   d, axles = 0.68, bogies(L, 0.35, 0.95)
        elif cls == "tram":
            d = 0.66
            if L > 20: axles = [a for c in (0.15, 0.5, 0.85) for a in (L * c - 0.9, L * c + 0.9)]
            else: axles = bogies(L, 0.25 if L < 16 else 0.32, 0.9)
        elif cls == "small_subway": d, axles = 0.82, bogies(L, 0.35, 1.0)
        else:                   d, axles = 0.86, bogies(L, 0.345, 1.05)
    return d, w, yc, axles

def bogies(L, f, hw):
    return [a for c in (L / 2 - L * f, L / 2 + L * f) for a in (c - hw, c + hw)]

def build(e, cls, gauge):
    s = e["stats"]; L = float(s["carLength"]); W = float(s["trainWidth"])
    H = HEIGHT.get(e["id"], CLASS_HEIGHT[cls])
    d, w, yc, axles = running_gear(cls, L, gauge)
    M = Mesh(); r = d / 2; rc = r * np.cos(np.pi / 8)   # an octagon side rests flat on the rail
    if cls == "suspended":     # body hangs under the girder; tyres run inside the girder above the roof
        z0, z1, zw = 0.0, H, H + 0.9 + r
    else:                      # straddle monorails: tyres on the beam top (z = 0), box above them
        z0, z1, zw = d + 0.12, H, rc
    M.box("white", 0, L, -W / 2, W / 2, z0, z1)
    for x in axles:
        for sgn in (-1, 1):
            M.wheel(x, zw, r, sgn * (yc - w / 2), sgn * (yc + w / 2))
    dims = dict(carLength=L, width=W, height=round(z1 - z0, 3), bodyBottom=round(z0, 3), bodyTop=round(z1, 3),
                wheelDiameter=d, wheelCentreSpacing=round(2 * yc, 4), axles=len(axles),
                gauge_mm=gauge)
    return M, dims

def main():
    repo, out = sys.argv[1], sys.argv[2]
    skip = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else set()
    rows = []
    for fn in sorted(glob.glob(os.path.join(repo, "src/data/trains/cities/*.json"))):
        city = os.path.basename(fn)[:-5]
        for e in json.load(open(fn, encoding="utf-8")):
            if e.get("invisible") == "train": continue          # track entries, not trains
            cls = classify(e); gauge, gsrc = gauge_of(e)
            if gauge is None and cls not in ("agt", "straddle", "suspended", "rubber_metro", "maglev"):
                raise ValueError(f"no gauge for {e['id']}")
            s = e["stats"]
            n = 1 if cls == "loco" else int(s["maxCars"])
            row = dict(city=city, id=e["id"], name=e["name"], cls=cls, gauge_mm=gauge or "", gauge_source=gsrc,
                       carLength=s["carLength"], width=s["trainWidth"], minCars=s["minCars"], maxCars=s["maxCars"],
                       formationCars=n, height=HEIGHT.get(e["id"], CLASS_HEIGHT[cls]),
                       height_source="series figure (not checked against a source)" if e["id"] in HEIGHT else "class estimate (not checked against a source)",
                       model="detailed" if e["id"] in skip else "placeholder")
            rows.append(row)
            if e["id"] in skip: continue
            M, dims = build(e, cls, gauge)
            d = os.path.join(out, city, e["id"]); os.makedirs(d, exist_ok=True)
            ntri = write_glb(M, os.path.join(d, e["id"] + ".glb"), e["name"], extras=dims)
            form = [dict(file=e["id"], flip=False, gap=0.0, length=float(s["carLength"])) for _ in range(n)]
            json.dump(form, open(os.path.join(d, "formation.json"), "w"), indent=1)
            row["triangles"] = ntri; row["wheelCentreSpacing"] = dims["wheelCentreSpacing"]
            row["wheelDiameter"] = dims["wheelDiameter"]
    with open(os.path.join(out, "trains.csv"), "w", newline="", encoding="utf-8") as f:
        keys = list(rows[0].keys()) + ["wheelDiameter", "wheelCentreSpacing", "triangles"]
        wr = csv.DictWriter(f, keys); wr.writeheader(); wr.writerows(rows)
    print(len(rows), "trains,", sum(r["model"] == "placeholder" for r in rows), "placeholders")

if __name__ == "__main__":
    main()
