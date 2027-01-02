"""Texture kit for the JP Trains 2 sets.

Takes finished car .glb files (made with lowpoly_kit.py) and gives each car one picture that carries the fine detail:
window rubbers and pane bars, door outlines, door buttons, car number, hatches, roof ribs, air conditioner mesh, bogie
and underfloor detail. The look is that of a clean model railway car. Everything is drawn here in code.

The kit reads the car's layout (doors, windows, stripes, roof, air conditioners, underfloor boxes) from the model
itself. A set only supplies what the model can't tell: see Spec below and HOWTO.md.

Three outputs, all from the same shape:
  full   the full colour car
  base   the recolourable car: stripe materials become plain greys; the picture holds no livery colour
  flat   the same shape without a picture, in case a program can't use pictures
Destination and train number displays are blank dark panels in all three, each on its own material (display_front_destination,
display_front_number, display_side_destination) whose texture coordinates run from 0 to 1 across the panel, the right
way round, so a program can put its own text there.

Needs numpy, scipy and pillow, plus the Inter and IPAGothic fonts.
"""
import sys, os, io, json, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbio import read_glb, write_glb, get_accessor, add_accessor

SS, PAD = 3, 6              # pieces are drawn at three times the size; spare pixels round each piece
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
PREFIX = "キセ"             # car type lettering in front of the number, on every car

def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
LUT = lin(np.arange(256)).astype(np.float32)
def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055) * 255

# finished surface colours, and the material colours that the picture is multiplied by (a little lighter, so that the
# picture can hold highlights as well as shadows)
BASE = {"stain": (194, 198, 204), "leaf": (184, 188, 194), "white": (244, 245, 241), "roof": (112, 116, 124),
        "ac": (170, 173, 180), "equip": (58, 60, 64), "equip2": (72, 74, 79), "bogie": (44, 44, 48), "wheel": (112, 110, 108)}
FAC = {"stain": (236, 239, 243), "leaf": (232, 235, 240), "white": (250, 250, 248), "roof": (170, 173, 180),
       "ac": (236, 238, 242), "equip": (120, 122, 127), "equip2": (130, 132, 138), "bogie": (120, 120, 126), "wheel": (200, 200, 204)}
SEAM, SOFT, HI, RUBBER = (126, 130, 137), (166, 170, 177), (232, 235, 239), (26, 28, 30)
GLASS, GLASS_A = (30, 52, 46), 150
DARK, SHADE = (112, 116, 122), (150, 154, 160)
GREY1, GREY2, GREY3 = ("livery_stripe", (48, 48, 48)), ("livery_stripe_2", (128, 128, 128)), ("livery_stripe_3", (88, 88, 88))

class Spec:
    """What a set tells the kit. Give only what differs from the defaults.
    livery      {material: (name in the base version, grey)}: every material the player should be able to recolour
    cars        {file name without .glb: dict(...)}: per car, see `car` below
    body        side materials: bare metal, or paint (list painted ones in livery too if the player may recolour them)
    leaves      door leaf materials; nose: cab front shell material(s)
    displays    materials used for lit displays
    face        function(chart, car): draws the cab front, seen from the front (u to the viewer's right, metres; z up).
                None: the front keeps its plain colours
    face_box    (u0, u1, z0, z1) covered by the front piece; face_depth: how far back it reaches (m)
    taper       function(x): how much the body narrows across at x (1 = full width)
    bars        function(width, height): pane bars of a side window, as fractions of its width
    base, fac   extra or changed colours, as BASE and FAC
    jamb        width of the frame strip either side of a doorway
    shoulder_from   height on the curve above the side wall from which the roof colour starts (None: bare metal up to the gutter)
    density     pixels per metre on the sides
    Per car: number ("15"), type_no ("E231-8048"), plates (x of speaker plates in the band above the windows, or {-1: (...), 1: (...)} when the two sides differ), hatches (x),
    marks [(kind, x, z, size)], buttons (door buttons: 1 on the rear side of each doorway, -1 on the front side, "outer" away from the middle of the car, 0 none), ac (options for the drawn air conditioner), density (this car only), ribs_from (m of smooth roof before the ribs start, on cab cars), edge_strip (False when the raised strip along the roof edge is modelled, see parts.shoulder_strip), tall (double-deck cars built with double_deck.py: height of the edge of the grey roof, 3.525), type_at ((x, z) of the car type and number, at the left end as you look at either side), plus anything `face` wants."""
    def __init__(s, livery, cars, **k):
        s.livery, s.cars = livery, cars
        s.body, s.leaves, s.nose, s.displays = ("stain",), ("leaf", "dleaf", "leafs"), ("white",), ("led_o", "led_w", "led", "lcd", "dest", "disp")
        s.face, s.face_box, s.face_depth, s.taper = None, (-1.46, 1.46, 0.1, 3.5), 0.45, lambda x: np.ones_like(np.asarray(x, float))
        s.bars = lambda w, h: (0.18, 0.82) if w > 1.5 else ()
        s.shoulder_from = None; s.base, s.fac, s.jamb, s.density, s.plate_w = dict(BASE), dict(FAC), 0.05, 280, 0.24
        for q in ("base", "fac"): getattr(s, q).update(k.pop(q, {}))
        for a in [a for a in k if hasattr(s, a)]: setattr(s, a, k.pop(a))
        s.metal = next((m for m in s.body if m not in s.livery), "stain")         # the bare surface the side pieces are drawn for
        for m in (*s.leaves, *s.nose, *s.body): s.base.setdefault(m, s.base["leaf" if m in s.leaves else "stain" if m in s.body else "white"])
        for m, c in s.base.items(): s.fac.setdefault(m, tuple(min(255, int(v * 1.2 + 10)) for v in c))
        for a, v in k.items():
            if not hasattr(s, a): raise TypeError(f"Spec has no setting {a!r}")
            setattr(s, a, v)

# ================================================================ drawing
class Chart:
    """One piece of the picture. u, v are metres on the car; du, dv are pixels per metre."""
    def __init__(s, u0, u1, v0, v1, du, dv=None, fac=None, bg=(255, 255, 255)):
        s.u0, s.u1, s.v0, s.v1, s.du, s.dv, s.fac = u0, u1, v0, v1, du, dv or du, fac
        s.w = max(1, int(np.ceil((u1 - u0) * s.du))); s.h = max(1, int(np.ceil((v1 - v0) * s.dv)))
        W, H = (s.w + 2 * PAD) * SS, (s.h + 2 * PAD) * SS
        s.im = Image.new("RGBA", (W, H), tuple(bg) + (255,)); s.d = ImageDraw.Draw(s.im)
        s.liv = Image.new("L", (W, H), 0); s.ld = ImageDraw.Draw(s.liv)      # 255 where a livery material shows
    def X(s, u): return ((u - s.u0) * s.du + PAD) * SS
    def Y(s, v): return ((s.v1 - v) * s.dv + PAD) * SS
    def P(s, L): return [(s.X(u), s.Y(v)) for u, v in L]
    def B(s, u0, v0, u1, v1):
        u0, u1 = sorted((u0, u1)); v0, v1 = sorted((v0, v1)); a, b, c, d = s.X(u0), s.Y(v1), s.X(u1) - 1, s.Y(v0) - 1
        return [a, b, max(a, c), max(b, d)]
    def rect(s, u0, v0, u1, v1, c, a=255): s.d.rectangle(s.B(u0, v0, u1, v1), fill=tuple(c) + (a,))
    def rr(s, u0, v0, u1, v1, r, c=None, a=255, line=None, lw=0.01):
        s.d.rounded_rectangle(s.B(u0, v0, u1, v1), radius=r * s.du * SS, fill=None if c is None else tuple(c) + (a,),
                              outline=None if line is None else tuple(line) + (255,), width=max(1, round(lw * s.du * SS)))
    def line(s, u0, v0, u1, v1, c, w=0.01): s.d.line(s.P([(u0, v0), (u1, v1)]), fill=tuple(c) + (255,), width=max(1, round(w * s.du * SS)))
    def hline(s, v, c, w=0.01, u0=None, u1=None):
        s.rect(s.u0 - 1 if u0 is None else u0, v - w / 2, s.u1 + 1 if u1 is None else u1, v + w / 2, c)
    def vline(s, u, c, w=0.01, v0=None, v1=None):
        s.rect(u - w / 2, s.v0 - 1 if v0 is None else v0, u + w / 2, s.v1 + 1 if v1 is None else v1, c)
    def disc(s, u, v, r, c, line=None, lw=0.01):
        s.d.ellipse(s.B(u - r, v - r, u + r, v + r), fill=None if c is None else tuple(c) + (255,),
                    outline=None if line is None else tuple(line) + (255,), width=max(1, round(lw * s.du * SS)))
    def poly(s, L, c, a=255): s.d.polygon(s.P(L), fill=tuple(c) + (a,))
    def text(s, u, v, t, h, font, c, anchor="mm", bold=0):
        """Text with capital height h metres, anchored (l, m or r) at u, centred on v."""
        f = ImageFont.truetype(font, 200); b = f.getbbox("0" if "Inter" in font else "国"); k = h * s.dv * SS / (b[3] - b[1])
        bb = f.getbbox(t, stroke_width=bold); m = Image.new("L", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), 0)
        ImageDraw.Draw(m).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=255, stroke_width=bold)
        m = m.resize((max(1, round(m.width * k * s.du / s.dv)), max(1, round(m.height * k))), Image.LANCZOS)
        x = s.X(u) - (m.width / 2 if anchor[0] == "m" else 0 if anchor[0] == "l" else m.width)
        s.im.paste(tuple(c) + (255,), (round(x), round(s.Y(v) - m.height / 2)), m)
        return m.width / SS / s.du
    def unlivery(s, u0, v0, u1, v1): s.ld.rectangle(s.B(u0, v0, u1, v1), fill=0)
    def bake(s, fac):
        """Final pixels: the wanted colour divided by the material colour (glTF multiplies the two), reduced in linear light."""
        a = np.asarray(s.im); L = LUT[a[..., :3]]
        if s.fac:
            m = np.asarray(s.liv, np.float32)[..., None] / 255; L = L * m + np.clip(L / lin(fac[s.fac]).astype(np.float32), 0, 1) * (1 - m)
        h, w = L.shape[0] // SS, L.shape[1] // SS
        L = L.reshape(h, SS, w, SS, 3).mean((1, 3)); al = (a[..., 3:].astype(np.float32) / 255).reshape(h, SS, w, SS, 1).mean((1, 3))
        return np.concatenate([srgb(L), al * 255], -1).round().astype(np.uint8)

def kise(c, u, v, no, h=0.074, ink=(38, 40, 44)):
    """Car type and number in one line, centred at u, v: the letters of the kit's lettering (IPAGothic and Inter Medium)."""
    f = lambda path, t: (lambda F: F.getlength(t))(ImageFont.truetype(path, 200))
    I = ImageFont.truetype(INTER % "Medium", 200); cap = -I.getbbox("0", anchor="ls")[1]; k = h * c.dv * SS / cap; px = 200 * k
    A, B = ImageFont.truetype(JP, round(px)), ImageFont.truetype(INTER % "Medium", round(px))
    wa, gap = A.getlength(PREFIX), 0.10 * px; wb = B.getlength(no); x = c.X(u) - (wa + gap + wb) / 2; y = c.Y(v) + h * c.dv * SS / 2
    c.d.text((x, y), PREFIX, font=A, fill=tuple(ink) + (255,), anchor="ls", stroke_width=max(0, round(0.012 * px)), stroke_fill=tuple(ink) + (255,))
    c.d.text((x + wa + gap, y), no, font=B, fill=tuple(ink) + (255,), anchor="ls")

def window(c, x0, x1, z0, z1, r, bars=(), frame=True, gasket=0.028, glass=GLASS, ga=GLASS_A, poly=None):
    """A window as on a model: bright pressed frame, black rubber, clear tinted pane, crisp pane bars. poly: outline of an odd shape."""
    g = gasket
    if poly is not None:
        m = np.mean(poly, 0); grow = lambda d: [tuple(p + (p - m) / max(np.hypot(*(p - m)), 1e-6) * d * 1.25) for p in np.asarray(poly, float)]
        if frame: c.poly(grow(0.045), SEAM); c.poly(grow(0.037), HI)
        c.poly(grow(0.006), RUBBER); c.poly(grow(-g), glass, ga); return
    if frame:
        c.rr(x0 - 0.050, z0 - 0.050, x1 + 0.050, z1 + 0.050, r + 0.05, SEAM)
        c.rr(x0 - 0.042, z0 - 0.042, x1 + 0.042, z1 + 0.042, r + 0.042, HI)
        c.rr(x0 - 0.012, z0 - 0.012, x1 + 0.012, z1 + 0.012, r + 0.012, SHADE)
    c.rr(x0 - 0.004, z0 - 0.004, x1 + 0.004, z1 + 0.004, r, RUBBER)
    c.rr(x0 + g, z0 + g, x1 - g, z1 - g, max(r - g, 0.01), glass, ga)
    for f in bars:
        xm = x0 + (x1 - x0) * f
        c.rect(xm - 0.022, z0 + g, xm + 0.022, z1 - g, RUBBER); c.rect(xm - 0.006, z0 + g, xm + 0.006, z1 - g, (120, 124, 130))

BLUE, WHITE, GREEN = (32, 72, 168), (248, 248, 248), (40, 150, 70)
def mark(c, kind, x, z, k, car):
    """Small printed signs. k: half size. kinds: number, wheelchair, pushchair, green_car, hatch, button, or a function(chart, x, z, k, car)."""
    p = lambda a, b: (x + a * k, z + b * k)
    if callable(kind): kind(c, x, z, k, car); return                 # a sign of the set's own
    if kind == "number":
        c.rr(x - k, z - k, x + k, z + k, 0.012, (44, 46, 50)); c.text(x, z, str(car.get("number", "")), 1.18 * k if len(str(car.get("number", ""))) > 1 else 1.3 * k, INTER % "Bold", WHITE)
    elif kind == "type_no": kise(c, x, z, car["type_no"], k)
    elif kind == "wheelchair":
        c.rr(x - k, z - k, x + k, z + k, 0.012, BLUE); c.disc(*p(-0.12, 0.62), 0.15 * k, WHITE)
        c.line(*p(-0.12, 0.42), *p(-0.05, -0.08), WHITE, 0.17 * k); c.line(*p(-0.10, 0.18), *p(0.32, 0.18), WHITE, 0.12 * k)
        c.line(*p(-0.05, -0.08), *p(0.38, -0.08), WHITE, 0.16 * k); c.line(*p(0.36, -0.08), *p(0.58, -0.62), WHITE, 0.15 * k)
        c.disc(*p(-0.10, -0.26), 0.44 * k, None, WHITE, 0.11 * k); c.poly([p(-0.20, 0.30), p(-0.02, 0.30), p(0.02, 0.02), p(-0.14, 0.02)], WHITE)
    elif kind == "pushchair":
        c.rr(x - k, z - k, x + k, z + k, 0.012, BLUE)
        c.poly([p(-0.05 + 0.52 * np.cos(a), 0.05 + 0.50 * np.sin(a)) for a in np.linspace(0, np.pi, 14)], WHITE)
        c.poly([p(-0.57, -0.02), p(0.47, -0.02), p(0.30, -0.36), p(-0.38, -0.36)], WHITE); c.line(*p(0.44, 0.02), *p(0.72, 0.42), WHITE, 0.12 * k)
        for a in (-0.32, 0.26): c.disc(*p(a, -0.58), 0.16 * k, WHITE)
    elif kind == "green_car":                       # four-leaf sign of the first class cars, with its lettering; k: half its height
        for d, col in ((0.030, WHITE), (0.0, GREEN)):
            for a in range(4):                         # each leaf: a wedge with rounded outer corners
                q = np.radians(90 * a); t = lambda u, v: (x + u * np.cos(q) - v * np.sin(q), z + u * np.sin(q) + v * np.cos(q)); L = [(0.0, 0.0), (0.58, -0.60), (0.80, -0.60), (0.96, -0.52), (1.0, -0.38), (1.0, 0.38), (0.96, 0.52), (0.80, 0.60), (0.58, 0.60)]
                P = [t(u * k, v * k) for u, v in L]; c.poly(P, col)
                if d: c.d.line(c.P(P + P[:2]), fill=tuple(col) + (255,), width=max(1, round(2 * d * c.du * SS)), joint="curve")
        for a in (45, 135): q = np.radians(a); c.line(x - 0.86 * k * np.cos(q), z - 0.86 * k * np.sin(q), x + 0.86 * k * np.cos(q), z + 0.86 * k * np.sin(q), WHITE, 0.016)
        c.text(x, z - 1.40 * k, "GREEN CAR", 0.31 * k, INTER % "Medium", GREEN)
    elif kind == "panel":                           # small flush cover with rounded corners on the lower deck
        c.rr(x - 0.165, z - 0.085, x + 0.165, z + 0.085, 0.03, None, line=(128, 132, 138), lw=0.009)
        for a in (-0.13, 0.13): c.disc(x + a, z, 0.008, (128, 132, 138))
    elif kind == "hatch":
        c.rr(x - 0.118, z - 0.12, x + 0.118, z + 0.12, 0.012, (214, 217, 221), line=(120, 124, 130), lw=0.008); c.rect(x - 0.032, z - 0.105, x + 0.032, z - 0.02, (70, 73, 78))
    elif kind == "button":
        c.rr(x - 0.045, z - 0.145, x + 0.045, z + 0.145, 0.018, (212, 215, 219), line=(96, 99, 105), lw=0.008)
        c.rr(x - 0.030, z + 0.04, x + 0.030, z + 0.12, 0.008, (222, 190, 70)); c.disc(x, z - 0.06, 0.034, (60, 62, 66)); c.disc(x, z - 0.06, 0.023, (176, 66, 44))
    else: raise ValueError(f"no sign called {kind!r}")

# ================================================================ reading the model
def comps(T):
    """Connected pieces of a list of triangles (n, 3, 3): label per triangle."""
    if not len(T): return np.zeros(0, int)
    _, v = np.unique(np.round(T.reshape(-1, 3) * 2000).astype(np.int64), axis=0, return_inverse=True); v = v.reshape(-1, 3)
    e = np.concatenate([v[:, [0, 1]], v[:, [1, 2]]]); n = v.max() + 1
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][v[:, 0]]
def normals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); return n / np.where(l < 1e-12, 1, l)[:, None], l
def cast(O, D, T):
    """First hit distance of each ray (O, D: n x 3) on triangles T; inf where nothing is hit."""
    v0, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; out = np.full(len(O), np.inf)
    if not len(T): return out
    for k in range(0, len(O), 128):
        o, d = O[k:k + 128, None], np.broadcast_to(D, O.shape)[k:k + 128, None]
        p = np.cross(d, e2[None]); det = (p * e1).sum(-1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = o - v0[None]; u = (s * p).sum(-1) * inv; q = np.cross(s, e1[None]); v = (d * q).sum(-1) * inv; t = (e2 * q).sum(-1) * inv
        out[k:k + 128] = np.where(ok & (u > -1e-7) & (v > -1e-7) & (u + v < 1 + 1e-7) & (t > 1e-6), t, np.inf).min(1)
    return out

HZ, HY = np.array([1.05, 1.30, 1.55, 3.10]), np.array([1.30, 1.42, 1.475, 1.475])      # outer wall of the lowpoly_kit body
class Car:
    """All triangles of a car in build space (x along the car from its front, y across, z up): M materials, T points, N node index."""
    def __init__(s, path, spec):
        s.js, s.bb = read_glb(path); s.spec = spec; M, T, N = [], [], []; s.keep = []; s.tri_in = 0
        for ni, nd in enumerate(s.js["nodes"]):
            if "mesh" not in nd: continue
            t = np.array(nd.get("translation", [0, 0, 0]), float)
            for p in s.js["meshes"][nd["mesh"]]["primitives"]:
                P = get_accessor(s.js, s.bb, p["attributes"]["POSITION"])
                if "indices" in p: raise ValueError("give the kit the generator's own .glb, not a finished textured one")
                name = s.js["materials"][p["material"]]["name"]; s.tri_in += len(P) // 3
                if nd["name"].endswith("sticker") or name.startswith("sticker"): s.keep.append((ni, name, P, get_accessor(s.js, s.bb, p["attributes"]["NORMAL"]))); continue
                W = P + t; W = np.stack([W[:, 0], -W[:, 2], W[:, 1]], 1).reshape(-1, 3, 3)
                T.append(W); M += [name] * len(W); N += [ni] * len(W)
        s.T = np.concatenate(T); s.M = np.array(M, object); s.N = np.array(N); s.door = {i for i, n in enumerate(s.js["nodes"]) if "door" in n.get("extras", {})}
        s.cab = bool(np.isin(s.M, ["cabgl", "desk"]).any())
    def drop(s, k): s.T, s.M, s.N = s.T[~k], s.M[~k], s.N[~k]
    def groups(s, mask):
        i = np.where(mask)[0]
        if not len(i): return []
        l = comps(s.T[i]); return [i[l == k] for k in range(l.max() + 1)]

def tidy(car, log):
    """Small position fixes that a picture would otherwise show up, and parts that the picture replaces."""
    T, M = car.T, car.M; sp = car.spec
    for m, lo in (("lining", 1.168),):                         # inside wall down to the floor, so nothing shows through a window
        k = M == m; Z = T[..., 2]; q = k[:, None] & (np.abs(Z - 1.30) < 1e-3); Z[q] = lo
    k = np.isin(M, ["seatbase", "doorfl", "floor", "lining", "seat"])[:, None] & (T[..., 2] < 1.5) & (T[..., 2] > 1.0)      # floor-level parts stop inside the sloping lower wall
    lim = np.interp(T[..., 2], HZ, HY) * sp.taper(T[..., 0]) - 0.075; Y = T[..., 1]; Y[k] = np.clip(Y, -lim, lim)[k]
    leafy = {}
    for ni in car.door:                                          # door panes flush with their leaf
        a = car.N == ni; f = a & np.isin(M, sp.leaves) & (np.ptp(T[..., 1], axis=1) < 1e-4); g = a & (M == "glass")
        if f.any() and g.any(): T[g, :, 1] = np.median(T[f][..., 1])
    for g in car.groups(M == "dark"):                            # motor boxes stopped short of the bogie's cross beam; let them reach it
        lo, hi = T[g].reshape(-1, 3).min(0), T[g].reshape(-1, 3).max(0)
        if abs(lo[2] - 0.32) < .01 and abs(hi[2] - 0.62) < .01 and abs(hi[0] - lo[0] - 0.46) < .01 and hi[1] < 0.5:
            xb = T[M == "bogie"][..., 0]; xb = xb[np.abs(xb - (lo[0] + hi[0]) / 2) < 2.2]; bc = (xb.min() + xb.max()) / 2; e = hi[0] if bc > hi[0] else lo[0]; q = T[g]; q[..., 0] = np.where(np.abs(q[..., 0] - e) < 1e-3, bc - np.sign(bc - e) * 0.25, q[..., 0]); T[g] = q
    n, ln = normals(T); k = (ln < 1e-9)
    # raised pane bars (now drawn), air conditioner grilles (now drawn)
    bar = (M == "reveal") & (np.abs(T[..., 1]).min(1) > 1.2) & (np.ptp(T[..., 1], axis=1) < 1e-4) & (np.abs(np.ptp(T[..., 0], axis=1) - 0.06) < 2e-3) & (np.ptp(T[..., 2], axis=1) > 0.4)
    gr = (M == "grille")
    log(f"left out, now drawn: {int(bar.sum())} pane bar and {int(gr.sum())} grille triangles")
    car.drop(k | bar | gr)

def seat_parts(car, log, sink=0.03, reach=0.15):
    """Lets every part that stands on the roof reach down into it. A part with a flat base on the curved roof leaves a gap under its outer edges."""
    what = {}; zt = 3.2; up = car.T[..., 2].min(1) > zt; moved = 0
    skin = np.isin(car.M, ["roof", *car.spec.body, *car.spec.nose, *car.spec.livery])
    parts = [g for m in sorted(set(car.M[up])) for g in car.groups(up & (car.M == m)) if np.ptp(car.T[g][..., 0]) < 8 and np.ptp(car.T[g][..., 2]) > 0.02
             and not (car.M[g[0]] in (*car.spec.body, *car.spec.nose, *car.spec.livery, "ceiling", "lining", "lightstrip", "glass", "black", *car.spec.displays))]
    for g in parts:
        P = car.T[g]; z0 = P[..., 2].min(); low = P[..., 2] < z0 + 0.004; pts = P[low]; other = np.ones(len(car.T), bool); other[g] = False
        c = pts.mean(0); O = np.c_[pts[:, 0] + (c[0] - pts[:, 0]) * 0.002, pts[:, 1] + (c[1] - pts[:, 1]) * 0.002, np.full(len(pts), 9.0)]
        h = 9.0 - cast(O, np.array([0, 0, -1.0]), car.T[skin & other & (car.T[..., 2].max(1) < z0 + 0.25)]); gap = pts[:, 2] - h
        rest = car.T[other & ~skin & (car.T[..., 2].max(1) < z0 + 0.25)]; on = pts[:, 2] - (9.0 - cast(O, np.array([0, 0, -1.0]), rest)) if len(rest) else np.full(len(pts), np.inf)
        if (np.abs(on) < 0.005).any(): continue                  # stands on another part
        if not np.isfinite(gap).any() or gap[np.isfinite(gap)].min() > 0.10: continue
        k = np.isfinite(gap) & (gap > 0.001) & (gap < reach)
        if not k.any(): continue
        new = np.where(k, h - sink, pts[:, 2]); P[low] = np.c_[pts[:, :2], new]; car.T[g] = P; moved += 1; what[car.M[g[0]]] = max(what.get(car.M[g[0]], 0), float(gap[k].max()))
    log(f"roof parts let down into the roof: {moved}" + (" (" + ", ".join(f"{m} up to {v * 1000:.0f} mm" for m, v in what.items()) + ")" if moved else ""))

def hang_parts(car, log):
    """Tanks and boxes under the floor that touch nothing get two flat straps up to the floor."""
    low = car.T[..., 2].max(1) < 1.02; new = []; B = car.T.min(1), car.T.max(1)
    if not (car.T[..., 2].min(1)[~low] < 1.06).any(): return
    todo = [g for m in sorted(set(car.M[low])) for g in car.groups(low & (car.M == m)) if m not in ("wheel", "bogie", "rubber")]; q = 0
    for g in todo:
        a, b = car.T[g].reshape(-1, 3).min(0), car.T[g].reshape(-1, 3).max(0); o = np.ones(len(car.T), bool); o[g] = False
        if b[2] > 0.975 or b[0] - a[0] < 0.25 or ((B[0][o] <= b + 0.004) & (B[1][o] >= a - 0.004)).all(1).any(): continue
        y = (a[1] + b[1]) / 2; z = (a[2] + b[2]) / 2 + 0.35 * (b[2] - a[2]); w = min(0.05, (b[0] - a[0]) * 0.1); q += 1
        for x in (a[0] + 0.2 * (b[0] - a[0]), b[0] - 0.2 * (b[0] - a[0])):
            P = [np.array(v) for v in ((x - w, y, z), (x + w, y, z), (x + w, y, 1.02), (x - w, y, 1.02))]; new += [[P[0], P[1], P[2]], [P[0], P[2], P[3]]]
    if new:
        mat = "black" if "black" in car.M else "dark"; car.T = np.concatenate([car.T, np.array(new)]); car.M = np.concatenate([car.M, np.array([mat] * len(new), object)]); car.N = np.concatenate([car.N, np.full(len(new), car.N[car.M[:len(car.N)] == mat][0] if (car.M[:len(car.N)] == mat).any() else 0)])
        log(f"parts under the floor given straps: {q}")

class Layout:
    """Doorways, panels between them, windows and stripes, read from the triangles of each side."""
    def __init__(s, car):
        T, M, N = car.T, car.M, car.N; sp = car.spec; n, _ = normals(T); s.n = n; ay = np.abs(T[..., 1])
        body = np.isin(M, sp.body); flat = body & (np.abs(n[:, 1]) > 0.999); W = np.median(ay[flat & (np.ptp(T[..., 2], axis=1) > 0.10)]) if flat.any() else ay[body].max(); s.W = W
        big_ = flat & (ay.min(1) > W - 0.03) & (np.ptp(T[..., 2], axis=1) > 0.10); s.top = T[big_][..., 2].max(); c = T.mean(1); s.sideof = np.where(c[:, 1] > 0, 1, -1)
        s.side = (np.abs(n[:, 1]) > 0.6) & (ay.min(1) > 0.80 * W)
        if car.tall: s.side = (np.abs(n[:, 1]) > 0.33) & (ay.min(1) > 0.75 * W) & (np.abs(n[:, 0]) < 0.3); s.top = car.tall       # double deck: the side runs on round the shoulder to this height
        s.x0, s.x1 = T[body & s.side][..., 0].min(), T[body & s.side][..., 0].max(); s.ways = {}; s.panels = {}
        isdoor = np.isin(N, list(car.door))
        for sd in (-1, 1):
            on = s.side & (s.sideof == sd); L = []
            for ni in car.door:
                q = on & (N == ni)
                if q.any(): L.append([T[q][..., 0].min(), T[q][..., 0].max(), True])
            for g in car.groups(on & np.isin(M, sp.leaves) & ~isdoor): L.append([T[g][..., 0].min(), T[g][..., 0].max(), False])
            L.sort(); ways = []
            for a, b, p in L:
                if ways and a < ways[-1][1] + 0.03 and p == ways[-1][2]: ways[-1][1] = max(b, ways[-1][1]); ways[-1][3] += 1
                else: ways.append([a, b, p, 1])
            s.ways[sd] = [tuple(w) for w in ways]; J = sp.jamb
            e = [s.x0] + [v for w in ways for v in (w[0] - J, w[1] + J)] + [s.x1]; s.panels[sd] = [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a > 0.02]
        s.isdoor = isdoor

def outline(T):
    """Boundary points of a flat piece (x, z), its corner radius, and whether it is a plain rounded rectangle."""
    P = T.reshape(-1, 3)[:, [0, 2]]; x0, z0 = P.min(0); x1, z1 = P.max(0); topx = P[P[:, 1] > z1 - 1e-3][:, 0]; r = float(np.clip(topx.min() - x0, 0, 0.3))
    F = T * np.array([1.0, 0, 1.0]); a = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); area = np.linalg.norm(a, axis=1).sum() / 2; full = (x1 - x0) * (z1 - z0) - 0.86 * r * r
    if abs(area / full - 1) < 0.06: return (x0, x1, z0, z1, max(r, 0.015), None)
    u = np.unique(P.round(4), axis=0); m = u.mean(0); u = u[np.argsort(np.arctan2(*(u - m).T[::-1]))]
    return (x0, x1, z0, z1, 0.02, u)

# ================================================================ the pieces
class Painter:
    def __init__(s, car, lay, info, log):
        s.car, s.lay, s.info, s.sp, s.log = car, lay, info, car.spec, log; s.C = {}; s.made = {}; s.notes = {}
    def chart(s, key, make):
        if key not in s.C: s.C[key] = make()
        return key
    def note(s, t): s.notes[t] = s.notes.get(t, 0) + 1
    def flat(s, m):
        if m in s.sp.livery: return s.chart("flat_livery", lambda: Chart(0, .1, 0, .1, 80)), None, m
        return s.chart("flat_" + m, lambda: Chart(0, .1, 0, .1, 80, fac=m, bg=s.sp.base[m])), None, m

    # ---- sides
    def side_piece(s, sd, a, b, way=None):
        """Chart for the stretch a..b of one side. way: the doorway it holds."""
        car, lay, sp, I = s.car, s.lay, s.sp, s.info; k = (sd, round(a, 3), round(b, 3))
        if k in s.made: return s.made[k]
        T, M = car.T, car.M; c_ = T.mean(1); mid = (a + b) / 2; signs = [q for q in list(I.get("marks", ())) + s.loose.get(sd, []) if a < q[1] < b and way is None]
        f = -sd if signs else 1                                     # lettering reads the right way round on both sides; a stretch without any shares one piece
        U = lambda x: (np.asarray(x) - mid) * f
        on = lay.side & (lay.sideof == sd) & (T[..., 0].min(1) > a - 0.02) & (T[..., 0].max(1) < b + 0.02)
        mine = on & (np.isin(M, (*sp.leaves, *sp.livery)) | np.isin(M, sp.body) & ((T[..., 2].min(1) < lay.top - 1e-3) | (np.ptp(T[..., 0], axis=1) < 0.5))); z0 = T[mine][..., 2].min(); z1 = max(lay.top, T[mine][..., 2].max()) + 0.005
        wins = []
        for g in car.groups(on & (M == "glass")):
            x0, x1, w0, w1, r, P = outline(T[g]); q = sorted((float(U(x0)), float(U(x1)))); wins.append((*q, w0, w1, r, None if P is None else np.c_[U(P[:, 0]), P[:, 1]]))
        wins.sort(key=lambda w: (w[0], w[2]))
        livs = [(T[g][..., [0, 2]], T[g][..., 2].min(), T[g][..., 2].max(), T[g][..., 0].min(), T[g][..., 0].max()) for m in sp.livery for g in car.groups(on & (M == m))]
        marks = []
        if way is None:
            marks += [("hatch", x, 1.255, 0.12) for x in I.get("hatches", ())] + signs
            marks = [(m, float(U(x)), z, h) for m, x, z, h in marks if a < x < b]
            if I.get("buttons", 1):                                # beside each passenger doorway: 1 towards the rear of the car, -1 towards the front, 0 none
                for w in lay.ways[sd]:
                    if w[2]:
                        e = I.get("buttons", 1); e = (1 if w[0] > (lay.x0 + lay.x1) / 2 else -1) if e == "outer" else e; x = (w[1] if e > 0 else w[0]) + e * 0.15
                        if a < x < b: marks.append(("button", float(U(x)), 2.045, 0))
        plates = I.get("plates", ()); plates = [float(U(x)) for x in (plates[sd] if isinstance(plates, dict) else plates) if a < x < b]
        cab_edge = way is None and car.cab and abs(a - lay.x0) < 1e-3
        ends = tuple(round(float(U(e)), 3) for e in (a, b) if abs(e - lay.x0) > 1e-3 or not car.cab) if way is None else ()
        sig = lambda *v: tuple(round(float(q) * 200) for q in v)
        key = ("side", sig(b - a, z0, z1), way[2:] if way else None, tuple(sig(*w[:5]) for w in wins), tuple(sorted(sig(v[1], v[2], *sorted((U(v[3]), U(v[4])))) for v in livs)),
               tuple((m[0],) + sig(*m[1:]) for m in marks), tuple(sig(p) for p in plates), ends, cab_edge, tuple(way[:2]) if way and not way[2] else None)
        def make():
            h = (b - a) / 2; c = Chart(-h, h, z0, z1, I.get("density", sp.density) * (1.15 if way else 1.0), fac=sp.metal, bg=sp.base[sp.metal]); B = sp.base[sp.metal]
            lo = [v[1] for v in livs if v[1] < 1.8]; main = [w for w in wins if w[3] - w[2] > 0.8]
            low = min(lo) if lo else None
            if low: c.rect(-99, 0, 99, low, tuple(min(255, q + 12) for q in B)); c.hline(low - 0.04, (188, 192, 198), 0.008)
            if z0 > 0.8:
                sill = min((w[2] for w in main), default=1.86); head = max((w[3] for w in main), default=2.85)
                sill, head = getattr(s, "lines", (sill - 0.09, head + 0.105)); s.lines = (sill, head)      # the same pressed lines all along the car
                for z in (sill, head): c.hline(z, SEAM, 0.008); c.hline(z + 0.012, HI, 0.012)
            c.rect(-99, z0, 99, z0 + 0.025, SHADE)                                  # sole bar shadow
            for tri, v0, v1, xa, xb in livs:                                        # stripes: no colour of their own, only edge shading
                for t in tri:
                    P = c.P([(U(x), z) for x, z in t]); c.d.polygon(P, fill=(255,) * 4, outline=(255,) * 4); c.ld.polygon(P, fill=255, outline=255)
                area = sum(abs(np.cross(np.append(t[1] - t[0], 0), np.append(t[2] - t[0], 0))[2]) / 2 for t in tri)
                if abs(area / max((v1 - v0) * (xb - xa), 1e-6) - 1) < 0.03 and v1 - v0 > 0.05:
                    for z, k_ in ((v0 + 0.004, 214), (v1 - 0.004, 232)): c.rect(U(xa), z - 0.004, U(xb), z + 0.004, (k_,) * 3)
            for p in plates:
                w = sp.plate_w / 2; c.rr(p - w + 0.008, 3.005, p + w - 0.008, 3.165, 0.012, (206, 209, 213), line=(120, 124, 130), lw=0.008)
            if way: (s.doorway if way[2] else s.crewdoor)(c, way, wins, z0, h, livs, U)
            else:
                for u0, u1, w0, w1, r, P in wins: window(c, u0, u1, w0, w1, r, sp.bars(u1 - u0, w1 - w0), poly=P)
                for e in ends:
                    for v0, v1 in s.gaps([v for v in livs if v[3] < a + 0.06 or v[4] > b - 0.06], z0, z1): c.vline(e, SHADE, 0.02, v0, v1)
                for m, u, z, k_ in marks: mark(c, m, u, z, k_, I)
            return c
        s.made[k] = (s.chart(key, make), mid, f); return s.made[k]
    @staticmethod
    def gaps(livs, z0, z1):
        """Heights between the stripes."""
        e = sorted({(v[1], v[2]) for v in livs}); out = []; z = z0
        for a, b in e:
            if a > z + 0.02: out.append((z, a))
            z = max(z, b)
        return out + ([(z, z1)] if z1 > z + 0.02 else [])
    def doorway(s, c, way, wins, z0, h, livs, U):
        """A passenger doorway: frame, one or two leaves and their windows."""
        J = s.sp.jamb; w = h - J; two = way[3] > 1; T = s.car.T; lay = s.lay
        q = np.isin(s.car.M, s.sp.leaves) & lay.isdoor & (T[..., 0].min(1) > way[0] - 0.01) & (T[..., 0].max(1) < way[1] + 0.01); q = q if q.any() else lay.isdoor & (T[..., 0].min(1) > way[0] - 0.01) & (T[..., 0].max(1) < way[1] + 0.01) & (lay.side); zb, zt = T[q][..., 2].min(), T[q][..., 2].max(); lf = s.sp.base["leaf"]
        body = lambda: [v for v in livs if v[1] < zt - 0.02]
        painted = bool(body())
        c.rect(-h, zb - 0.03, h, zt + 0.035, (176, 180, 186)) if not painted else None
        if not painted:
            c.rr(-w - 0.015, zb - 0.05, w + 0.015, zt + 0.018, 0.05, HI, line=SEAM, lw=0.008)
            c.rect(-h, zb - 0.03, h, zb - 0.002, DARK); c.hline(zb - 0.002, HI, 0.006)
        for a, b in (((-w, 0.0), (0.0, w)) if two else ((-w, w),)):
            if not painted:
                c.rect(a, zb, b, zt, lf); c.rr(a + 0.012, zb + 0.015, b - 0.012, zt - 0.01, 0.05, tuple(q + 6 for q in lf), line=(148, 152, 158), lw=0.008)
                c.rect(a + 0.02, zb + 0.03, b - 0.02, zb + 0.05, (170, 174, 180)); c.hline(zb + 0.055, HI, 0.006, a + 0.02, b - 0.02)
            else: c.rr(a + 0.012, zb + 0.015, b - 0.012, zt - 0.01, 0.05, None, line=(150, 150, 150), lw=0.008)
        for u0, u1, w0, w1, r, P in wins: window(c, u0, u1, w0, w1, r, gasket=0.024, poly=P)
        if two:
            for u in (-0.018, 0.018): c.vline(u, (120, 124, 130), 0.006, zb, zt)
            c.rr(0.055, zb + 0.22, 0.085, zb + 0.34, 0.008, (120, 124, 130))        # recessed handle
        else: c.rr(w - 0.10, zb + 0.75, w - 0.065, zb + 0.95, 0.008, (120, 124, 130))
    def crewdoor(s, c, way, wins, z0, h, livs, U):
        """Crew door: window rubber, handle, lock, hand rails, and the step plate where the paint stops short of the sill."""
        foot = z0
        w = h - s.sp.jamb; L = [v for v in livs if v[2] > 2.0 and v[1] < 2.4]; paint = bool(L); zt = max([v[2] for v in L], default=2.95); zp = min([v[1] for v in L], default=z0 + 0.03)
        for a, b in s.gaps(livs, z0, s.lay.top) if paint else []: c.rect(-h, a, -w, b, (176, 180, 186)); c.rect(w, a, h, b, (176, 180, 186))
        if paint:
            for u in (-w + 0.005, w - 0.005): c.vline(u, (120,) * 3, 0.010, zp, zt)
            c.hline(zt - 0.005, (120,) * 3, 0.010, -w, w)
        else:
            for a, b in s.gaps(livs, z0, s.lay.top): c.rect(-w, max(a, z0 + 0.03), w, min(b, zt), s.sp.base["leaf"])
            c.rr(-w, z0 + 0.03, w, zt, 0.04, None, line=SEAM, lw=0.010); zp = z0 + 0.03
        for u0, u1, w0, w1, r, P in wins:
            if P is None: c.unlivery(u0 - 0.006, w0 - 0.021, u1 + 0.006, w1 + 0.021); c.rect(u0 - 0.006, w0 - 0.021, u1 + 0.006, w1 + 0.021, RUBBER)
            window(c, u0, u1, w0, w1, r, frame=False, gasket=0.022, poly=P)
        c.rr(w - 0.095, 1.62, w - 0.035, 1.80, 0.014, (52,) * 3); c.rect(w - 0.145, 1.745, w - 0.05, 1.768, (30,) * 3)
        for u in (-w - 0.025, w + 0.025): c.vline(u, (70, 73, 78), 0.040, 1.25, 2.55); c.vline(u, (240, 242, 244), 0.020, 1.27, 2.53)
        if zp > 1.3:
            q = np.isin(s.car.M, (*s.sp.leaves, *s.sp.livery)) & (s.car.T[..., 0].min(1) > way[0] - 0.01) & (s.car.T[..., 0].max(1) < way[1] + 0.01); c.rect(-w, z0, w, zp, (176, 180, 186)); zs = s.car.T[q][..., 2].min() if q.any() else z0
            if zs > z0 + 0.06 and zs < zp: c.hline(zs, SEAM, 0.010, -w, w); z0 = zs - 0.07      # the grille stays on the leaf, above the sill
            c.hline(zp - 0.005, SEAM, 0.010, -w, w); c.rr(-0.18, z0 + 0.10, 0.18, zp - 0.06, 0.012, (200, 203, 208), line=DARK, lw=0.008)
            for z in np.arange(z0 + 0.15, zp - 0.08, 0.06): c.rect(-0.14, z - 0.012, 0.14, z + 0.012, (92, 95, 101))
        c.rect(-h, foot, h, foot + 0.028, DARK)

    # ---- lettering strip: the lowest strip of the middle panel at higher resolution, so the number is crisp
    def strips(s):
        s.strip = {}; s.loose = {}
        if not s.info.get("type_no"): return
        for sd in (-1, 1):
            P = [p for p in s.lay.panels[sd] if p[1] - p[0] > 1.2]
            if not P: continue
            if "type_at" in s.info: q = s.info["type_at"]; s.loose[sd] = [("type_no", q[0] if sd < 0 else s.lay.x0 + s.lay.x1 - q[0], q[1], 0.074)]; continue      # at the left end as you look at either side
            xc = s.info.get("type_x", (s.lay.x0 + s.lay.x1) / 2); a, b = min(P, key=lambda p: abs((p[0] + p[1]) / 2 - xc) - 0.01 * (p[0] < xc < p[1])); T, M = s.car.T, s.car.M
            q = s.lay.side & (s.lay.sideof == sd) & np.isin(M, s.sp.body) & (T[..., 0].min(1) > a - .01) & (T[..., 0].max(1) < b + .01)
            z0 = T[q][..., 2].min(); k = q & (T[..., 2].min(1) < z0 + 1e-3); z1 = T[k][..., 2].max()
            if 0.15 < z1 - z0 < 0.40: s.strip[sd] = (a, b, z0, z1)
            else: s.loose[sd] = [("type_no", xc, z0 + 0.13, 0.074)]
    def strip_piece(s, sd):
        a, b, z0, z1 = s.strip[sd]; h = (b - a) / 2; B = tuple(min(255, q + 12) for q in s.sp.base[s.sp.metal])
        def make():
            c = Chart(-h, h, z0, z1, 560, fac=s.sp.metal, bg=B); c.rect(-99, z0, 99, z0 + 0.025, SHADE)
            for e in (-h, h): c.vline(e, SHADE, 0.02)
            kise(c, 0, z0 + 0.115, s.info["type_no"]); return c
        return s.chart(("strip", round(h, 2)), make), (a + b) / 2, -sd

    # ---- roof and air conditioners: unrolled across the car, both halves share one piece
    def unrolled(s, g, kind):
        T = s.car.T[g]; x0, x1 = T[..., 0].min(), T[..., 0].max(); P = T.reshape(-1, 3); sec = np.unique(np.c_[np.abs(P[:, 1]), P[:, 2]][P[:, 0] > (x0 + x1) / 2].round(2), axis=0)
        sec = np.array(sorted(sec.tolist(), key=lambda q: (-round(q[0], 2), q[1]))); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(sec, axis=0).T))]
        return x0, x1, sec, arc
    def roof_piece(s, x0, x1, sec, arc):
        L, A = x1 - x0, arc[-1]; m = s.info.get("ribs_from", 0.25)
        def make():
            c = Chart(0, L, 0, A + 0.005, 62, 220, fac="roof", bg=s.sp.base["roof"]); d = lambda k: tuple(max(0, q + k) for q in s.sp.base["roof"])
            w = m * 0.55 if m > 0.5 else 0.0                                                                   # the edge strip starts with a slanted end behind a cab
            if s.info.get("edge_strip", True): c.poly([(w, 0), (w + (0.25 if w else 0), 0.375), (L + 1, 0.375), (L + 1, 0)], d(7))
            c.rect(m, 0.36, L - 0.25, 0.375, d(-34)); c.rect(m, 0.375, L - 0.25, 0.395, d(20))                    # the step up to the ribbed part
            for v in np.arange(0.43, A, 0.062): c.rect(m, v, L - 0.25, v + 0.020, d(-20)); c.rect(m, v + 0.020, L - 0.25, v + 0.034, d(14))
            c.rect(L - 0.25, 0.36, L - 0.23, 9, d(-26))
            return c
        return s.chart(("roof", round(L, 2), round(A, 2), m), make)
    def ac_whole(s, x0, x1, sec, arc, flip):
        """The same drawing for a unit whose lid has no edge along its centre line: both halves side by side, v runs across the car."""
        k = s.ac_piece(x0, x1, sec, arc, flip); half = s.C[k]
        def make():
            c = Chart(0, x1 - x0, -arc[-1], arc[-1], 200, fac="ac"); q = np.asarray(half.im)[PAD * SS:-PAD * SS, PAD * SS:-PAD * SS]; f = np.concatenate([q[::-1], q])
            f = np.asarray(Image.fromarray(f).resize((c.w * SS, c.h * SS))); c.im = Image.fromarray(np.pad(f, ((PAD * SS,) * 2, (PAD * SS,) * 2, (0, 0)), "edge")); return c
        n = s.chart((*k, "whole"), make); return n
    def ac_piece(s, x0, x1, sec, arc, flip):
        """flip: the mesh end is towards the front of the car."""
        L, A = x1 - x0, arc[-1]; o = s.info.get("ac", {}); wall = arc[np.where(sec[:, 0] > sec[0, 0] - 0.10)[0].max()]; B = s.sp.base["ac"]; lm = o.get("mesh", 0.47) * L; MESH, MD = SHADE, (58, 61, 66)
        def make():
            c = Chart(0, L, 0, A, 200, fac="ac", bg=B)
            def mesh(u0, v0, u1, v1, p=0.068):
                c.rect(u0, v0, u1, v1, MD); n = int(np.ceil(((u1 - u0) + (v1 - v0)) / p)) + 1; tmp = Image.new("L", c.im.size, 0); t = ImageDraw.Draw(tmp); w = max(1, round(0.016 * c.du * SS))
                for k in range(-n, n + 1):
                    for p0, p1 in (((u0 + k * p, v0), (u0 + k * p + (v1 - v0), v1)), ((u0 + k * p, v1), (u0 + k * p + (v1 - v0), v0))): t.line(c.P([p0, p1]), fill=255, width=w)
                k = Image.new("L", c.im.size, 0); ImageDraw.Draw(k).rectangle(c.B(u0, v0, u1, v1), fill=255)
                c.im.paste(MESH + (255,), (0, 0), Image.composite(tmp, Image.new("L", c.im.size, 0), k)); c.rr(u0, v0, u1, v1, 0.01, None, line=(120, 124, 130), lw=0.012)
            box = wall > 0.40; case = 0.17 if box else wall; LIGHT = (222, 224, 227)
            c.rect(0, 0, L, 0.035, DARK); c.rect(0, 0.035, L, case, LIGHT); c.hline(case, SEAM, 0.012); c.hline(case + 0.012, HI, 0.010)      # light side casing with rows of holes
            hz = case - 0.035 - 0.03; k = max(2, int(hz / 0.045))
            for u0, u1 in ((0.10, 0.34), (L - lm + 0.06, L - 0.62), (L - 0.56, L - 0.10)):
                for j in range(k):
                    for u in np.arange(u0 + (j % 2) * 0.022, u1, 0.044): c.disc(u, 0.055 + (j + 0.5) * hz / k, 0.0155, (62, 65, 70))
            for u in (0.55, L - lm - 0.08): c.vline(u, SOFT, 0.008, 0.04, case)
            c.vline(L - lm, SEAM, 0.012, case, 9); c.vline(L - lm + 0.014, HI, 0.010, case, 9)
            for u in (0.06, L - 0.05): c.vline(u, SOFT, 0.010, case, 9)
            n = max(1, round((lm - 0.12) / 0.30)); step = (lm - 0.12) / n; rows = [(case + 0.04, wall - 0.04), (wall + 0.08, wall + 0.40)] if box else [(case + 0.06, case + 0.40)]
            for v0, v1 in rows:
                for i in range(n): u = L - lm + 0.06 + i * step; mesh(u, v0, u + step - 0.02, v1)
            r = min(0.32, (lm - 0.3) / 4 if o.get("fans", 2) == 2 else 0.32)
            for i in range(o.get("fans", 2)):
                u = L - lm + 0.06 + r + i * (lm - 0.12 - 2 * r) / max(1, o.get("fans", 2) - 1)
                c.disc(u, A, r, (186, 190, 195), (110, 114, 120), 0.014); c.disc(u, A, r - 0.045, MD)
                for q in np.arange(0.06, r - 0.045, 0.042): c.disc(u, A, q, None, MESH, 0.013)
                for t in np.arange(0, np.pi, np.pi / 6): c.line(u - (r - .05) * np.cos(t), A - (r - .05) * np.sin(t), u + (r - .05) * np.cos(t), A + (r - .05) * np.sin(t), MESH, 0.013)
                c.disc(u, A, 0.06, (170, 174, 180))
            return c
        return s.chart(("ac", round(L, 2), round(A, 2)), make)
    def ac_end(s, w, z0, z1):
        def make():
            c = Chart(-w, w, z0, z1, 170, fac="ac", bg=s.sp.base["ac"]); zm = z1 - z0
            for i, z in enumerate((z0 + 0.42 * zm, z0 + 0.58 * zm, z0 + 0.74 * zm)):               # three pressed ribs, shorter towards the top
                e = w * (0.80 - 0.16 * i); c.rr(-e, z - 0.012, e, z + 0.012, 0.010, (142, 146, 153)); c.hline(z + 0.012, HI, 0.010, -e + 0.02, e - 0.02)
            return c
        return s.chart(("ac_end", round(w, 2), round(z1 - z0, 2)), make)

    # ---- running gear, underfloor, car ends
    def equip(s, w, h, m):
        def make():
            c = Chart(0, w, 0, h, 200, fac=m, bg=s.sp.base[m]); col = s.sp.base[m]; n = max(1, round(w / 0.55)); k = w / n
            for i in range(n):
                a, b = i * k + 0.025, (i + 1) * k - 0.025; c.rr(a, 0.03, b, h - 0.035, 0.015, tuple(q + 8 for q in col), line=tuple(max(0, q - 24) for q in col), lw=0.012); c.hline(h - 0.045, tuple(q + 34 for q in col), 0.008, a + 0.02, b - 0.02)
                if n > 1 and i % 3 == 1:
                    for z in np.arange(0.12, h - 0.10, 0.05): c.rect(a + 0.07, z, b - 0.07, z + 0.022, tuple(max(0, q - 28) for q in col))
                else:
                    for q in (a + 0.09, b - 0.09): c.rr(q - 0.012, 0.4 * h, q + 0.012, 0.4 * h + 0.10, 0.008, tuple(v + 44 for v in col))
            return c
        return s.chart(("equip", round(w, 2), round(h, 2), m), make)
    def bogie(s):
        def make():
            bb = s.sp.base["bogie"]; up = lambda k: tuple(max(0, q + k) for q in bb); c = Chart(-1.32, 1.32, 0.31, 0.99, 215, fac="bogie", bg=bb); c.line(-1.30, 0.825, 1.30, 0.825, up(30), 0.012)
            c.d.line(c.P([(-1.30, 0.68), (-0.60, 0.68), (-0.42, 0.54), (0.42, 0.54), (0.60, 0.68), (1.30, 0.68)]), fill=up(-18) + (255,), width=round(0.02 * c.du * SS))
            for u in (-0.27, 0.27): c.disc(u, 0.69, 0.095, up(12), up(44), 0.014); c.disc(u, 0.69, 0.035, up(40))
            for u in (-0.62, 0.62, -1.24, 1.24): c.disc(u, 0.755, 0.022, up(50))
            for u in (-1.05, 1.05):
                c.rect(u - 0.17, 0.32, u + 0.17, 0.56, up(4)); c.rr(u - 0.145, 0.345, u + 0.145, 0.535, 0.02, up(10), line=up(34), lw=0.010); c.disc(u, 0.44, 0.075, up(24), up(58), 0.010); c.disc(u, 0.44, 0.022, up(66))
            c.rect(-0.25, 0.84, 0.25, 0.99, (34, 34, 38))
            for z in (0.875, 0.91, 0.945): c.hline(z, (60, 60, 64), 0.010, -0.25, 0.25)
            return c
        return s.chart("bogie", make)
    def wheel(s):
        def make():
            c = Chart(-1, 1, -1, 1, 100, fac="wheel", bg=(92, 90, 90)); c.disc(0, 0, 1, (126, 126, 129)); c.disc(0, 0, 0.80, (62, 61, 63)); c.disc(0, 0, 0.745, (92, 90, 90))
            c.disc(0, 0, 0.575, None, (76, 75, 76), 0.026); c.disc(0, 0, 0.266, (112, 110, 110), (58, 57, 60), 0.03); c.disc(0, 0, 0.117, (150, 149, 150))
            for t in np.arange(0, 2 * np.pi, np.pi / 3): c.disc(0.426 * np.cos(t), 0.426 * np.sin(t), 0.043, (54, 53, 56))
            return c
        return s.chart("wheel", make)
    def end(s, W, z0, z1, gang):
        def make():
            B = s.sp.base[s.sp.metal]; c = Chart(-W, W, z0, z1, 150, fac=s.sp.metal, bg=B); lf = s.sp.base["leaf"]
            if s.car.tall:                                                              # pressed ribs across the end, either side of the gangway
                for z in np.arange(z0 + 0.17, 3.02, 0.175):
                    for k in (-1, 1): a, b = sorted((k * 0.66, k * (W - 0.10))); c.rr(a, z, b, z + 0.030, 0.012, tuple(q + 14 for q in B)); c.rect(a, z - 0.010, b, z + 0.002, SHADE)
            else:
              for u in (-1.10, -0.78, 0.78, 1.10): c.vline(u, SOFT, 0.012, z0 + 0.15, z1 - 0.4); c.vline(u + 0.012, HI, 0.010, z0 + 0.15, z1 - 0.4)
              for z in (1.5, 2.1, 2.7):
                for k in (-1, 1): c.rect(k * 0.62, z, k * 1.42, z + 0.012, SOFT)
            if gang:
                x, a, b = gang; c.rr(-x - 0.15, a - 0.08, x + 0.15, b + 0.15, 0.05, (70, 73, 78)); c.rr(-x - 0.11, a - 0.06, x + 0.11, b + 0.11, 0.04, (104, 108, 114)); c.rect(-x, a - 0.12, x, b, lf)
                c.rr(-x + 0.03, a + 0.03, x - 0.03, b - 0.03, 0.03, tuple(q + 6 for q in lf), line=(140, 144, 150), lw=0.012); c.rect(-x + 0.07, 1.95, -x + 0.11, 2.25, (90, 93, 99)); window(c, -0.25, 0.25, 2.1, 2.8, 0.07, frame=False, gasket=0.03)
            return c
        return s.chart(("end", round(W, 2), round(z1, 2), bool(s.car.tall)), make)

def assign(car, lay, info, log):
    """Finds the piece, and the place on it, for every triangle. Returns (painter, list of (chart key, uv in metres, material))."""
    T, M, n = car.T, car.M, lay.n; sp = car.spec; p = Painter(car, lay, info, log); p.strips(); R = [None] * len(T); c = T.mean(1); an = np.abs(n); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]
    sidemats = (*sp.body, *sp.leaves, "glass", *sp.livery); face = np.zeros(len(T), bool)
    # displays: blank panels with their own materials
    D = [g for m in sp.displays for g in car.groups(M == m)]; front = [g for g in D if an[g[0], 0] > 0.6]
    big = max(front, key=lambda g: (np.ptp(T[g][..., 1]) * np.ptp(T[g][..., 2])), default=None)
    for g in D:
        sd = lay.sideof[g[0]]; fr = an[g[0], 0] > 0.6; P = T[g]; name = "display_side_destination" if not fr else "display_front_destination" if g is big else "display_front_number"
        u = -P[..., 1] * (1 if c[g[0], 0] < 10 else -1) if fr else P[..., 0] * -sd; v = P[..., 2]
        uv = np.stack([(u - u.min()) / np.ptp(u), 1 - (v - v.min()) / np.ptp(v)], -1)
        for i, q in zip(g, uv): R[i] = (None, q, name)
    # cab front
    if car.cab and sp.face:
        cand = np.where((X.min(1) < sp.face_depth) & (an[:, 0] > 0.55) & np.isin(M, (*sp.nose, "cabgl", "black", *sp.livery)))[0]
        solid = np.isin(M, (*sp.nose, "cabgl", "black", *sp.livery)); O = c[cand].copy(); O[:, 0] = -3; t = cast(O, np.array([1.0, 0, 0]), T[solid]) - 3
        u0, u1, z0, z1 = sp.face_box
        for i, x in zip(cand, t):
            if c[i, 0] > x + 0.045: continue                         # something else stands in front of it
            if M[i] == "black" and not (Z[i].max() < z1 and c[i, 2] > 1.06 and np.ptp(X[i]) < 0.2): continue
            U = -Y[i] / sp.taper(X[i])
            if U.min() < u0 - .02 or U.max() > u1 + .02 or Z[i].min() < z0 - .02 or Z[i].max() > z1 + .02: continue
            def make():
                f = Chart(u0, u1, z0, z1, 296, fac=sp.nose[0], bg=sp.base[sp.nose[0]])
                lv = np.where(np.isin(M, list(sp.livery)) & (an[:, 0] > 0.55) & (X.min(1) < sp.face_depth))[0]
                for j in lv: P = f.P(np.c_[-Y[j] / sp.taper(X[j]), Z[j]].tolist()); f.d.polygon(P, fill=(255,) * 4, outline=(255,) * 4); f.ld.polygon(P, fill=255, outline=255)
                sp.face(f, info); return f
            m = M[i] if M[i] != "black" else sp.nose[0]; R[i] = (p.chart("face", make), np.c_[U, Z[i]], m); face[i] = True
    # car ends
    for xe, sg in ((X[lay.side].min(), -1), (X[lay.side].max(), 1)):
        if sg < 0 and car.cab: continue
        q = (np.abs(c[:, 0] - xe) < 0.08) & (an[:, 0] > 0.9) & np.isin(M, (*sp.body, *sp.leaves, "glass")) & ~lay.isdoor
        if not q.any(): continue
        w = np.abs(Y[q]).max(); lf = q & np.isin(M, sp.leaves); G = (np.abs(Y[lf]).max(), Z[lf].min(), Z[lf].max()) if lf.any() else None; k = p.end(w, Z[q].min(), Z[q].max(), G)
        for i in np.where(q)[0]: R[i] = (k, np.c_[Y[i], Z[i]], M[i])
    # roof strips and air conditioners
    for g in car.groups((M == "roof") & (an[:, 0] < 0.3)):
        x0, x1, sec, arc = p.unrolled(g, "roof")
        if x1 - x0 < 1.5 or np.ptp(np.abs(Y[g])) < 0.8: continue
        k = p.roof_piece(x0, x1, sec, arc); tr = cKDTree(sec)
        for i in g: R[i] = (k, np.c_[X[i] - x0, arc[tr.query(np.c_[np.abs(Y[i]), Z[i]])[1]]], "roof")
    for g in car.groups(M == "ac"):
        x0, x1, sec, arc = p.unrolled(g, "ac"); L = x1 - x0; tr = cKDTree(sec); m = info.get("ac", {}).get("mesh_end", "rear"); flip = m == "front" or (m == "outer" and (x0 + x1) / 2 < 10)
        whole = sec[-1, 0] > 0.05                               # flat lid: no edge along the centre line
        if whole: sec = np.r_[sec, [[0, sec[-1, 1]]]]; arc = np.r_[arc, arc[-1] + sec[-2, 0]]; tr = cKDTree(sec)
        k = (p.ac_whole if whole else p.ac_piece)(x0, x1, sec, arc, flip); e = p.ac_end(sec[0, 0], sec[0, 1], sec[:, 1].max())
        for i in g:
            if an[i, 0] > 0.8: R[i] = (e, np.c_[Y[i], Z[i]], "ac")
            else:
                v = arc[tr.query(np.c_[np.abs(Y[i]), Z[i]])[1]]; R[i] = (k, np.c_[x1 - X[i] if flip else X[i] - x0, np.sign(Y[i]) * (arc[-1] - v) if whole else v], "ac")
    # running gear
    bz = np.where((M == "bogie") & (an[:, 1] > 0.7))[0]; bc = []
    if len(bz):
        for g in car.groups((M == "bogie") & (an[:, 1] > 0.7)):
            x = (X[g].min() + X[g].max()) / 2
            if abs(np.ptp(X[g]) - 2.6) < 0.1 and all(abs(x - q) > 0.5 for q in bc): bc.append(x)
    near = lambda x: min(bc, key=lambda q: abs(q - x)) if bc else None
    for g in car.groups(M == "wheel"):
        P = T[g]; w = np.ptp(P[..., 0]); cx, cz = (P[..., 0].min() + P[..., 0].max()) / 2, (P[..., 2].min() + P[..., 2].max()) / 2
        for i in g:
            if w > 0.6 and an[i, 1] > 0.9: R[i] = (p.wheel(), np.c_[X[i] - cx, Z[i] - cz] / (w / 2), "wheel")
    shoulder = lambda i: (p.chart("shoulder", mk_shoulder), np.c_[np.full(3, 0.05), np.clip(Z[i], shz0, shz1)], M[i])
    up = np.isin(M, sp.body) & lay.side & (Z.min(1) > lay.top - 0.30); sh = [i for i in np.where(np.isin(M, sp.body) & (an[:, 1] > 0.5) & (Z.min(1) > 2.9) & (np.ptp(X, axis=1) > 2.5))[0]]
    shz0, shz1 = (min(Z[i].min() for i in sh), max(Z[i].max() for i in sh)) if sh else (3.1, 3.28)
    def mk_shoulder():
        c_ = Chart(0, 0.1, shz0, shz1, 80, 260, fac=sp.metal, bg=sp.base[sp.metal]); 
        if sp.shoulder_from: c_.rect(-9, sp.shoulder_from, 9, 99, sp.base["roof"]); c_.hline(sp.shoulder_from, HI, 0.010); c_.hline(sp.shoulder_from + 0.010, (90, 93, 100), 0.008); return c_
        c_.hline(shz0 + 0.09, SOFT, 0.012); c_.hline(shz1 - 0.018, SEAM, 0.02); c_.hline(shz1 - 0.04, HI, 0.012); return c_
    for i in range(len(T)):
        if R[i] is not None: continue
        m = M[i]; sd = lay.sideof[i]
        if car.tall and m in sp.body and sd and Z[i].min() > car.tall - 0.05: R[i] = p.flat(m); continue      # nearly level edge beside the roof
        if car.tall and m in sp.body and Z[i].max() < 0.95 and Z[i].min() < 0.92 and any(w[0] - sp.jamb - 0.6 < c[i, 0] < w[1] + sp.jamb + 0.6 and not any(a - 0.02 <= X[i].min() and X[i].max() <= b + 0.02 for a, b in lay.panels[sd]) for w in lay.ways[sd]): R[i] = p.flat(m); continue      # beside the wheel cut-outs
        if lay.side[i] and m in sidemats and not (m in sp.nose):
            if not car.tall and (m in sp.body and Z[i].min() >= lay.top - 1e-3 and np.ptp(X[i]) > 0.5) or not car.tall and (m in sp.body and i in sh and Z[i].min() > 3.05 and an[i, 1] < 0.99): R[i] = shoulder(i); continue
            hit = None
            for w in lay.ways[sd]:
                a, b = w[0] - sp.jamb, w[1] + sp.jamb
                if a - 2e-3 <= X[i].min() and X[i].max() <= b + 2e-3: hit = p.side_piece(sd, a, b, w)
            if hit is None:
                for a, b in lay.panels[sd]:
                    if a - 0.012 <= X[i].min() and X[i].max() <= b + 0.012:
                        st = p.strip.get(sd)
                        hit = p.strip_piece(sd) if st and m in sp.body and st[0] == a and Z[i].max() <= st[3] + 1e-3 else p.side_piece(sd, a, b)
            if hit: k, mid, f = hit; R[i] = (k, np.c_[(X[i] - mid) * f, Z[i]], m); continue
            if m != "glass" and X[i].min() > lay.x0 - 0.01 and Z[i].min() < lay.top: p.note(f"{m}: spans more than one panel or doorway, left plain")
        if m in ("equip", "equip2") and an[i, 1] > 0.9 and np.ptp(X[i]) > 0.3 and np.ptp(Z[i]) > 0.2 and c[i, 2] < 1.0:
            R[i] = (p.equip(np.ptp(X[i]), np.ptp(Z[i]), m), np.c_[(X[i] - X[i].min()) if sd < 0 else X[i].max() - X[i], Z[i] - Z[i].min()], m); continue
        if bc and m in ("bogie", "rubber", "dark") and an[i, 1] > 0.7 and np.abs(Y[i]).min() > 0.85 and Z[i].max() < 1.0 and np.abs(X[i] - near(c[i, 0])).max() < 1.32: R[i] = (p.bogie(), np.c_[X[i] - near(c[i, 0]), Z[i]], "bogie"); continue
        if m in sp.livery or m in sp.base: R[i] = p.flat(m)
        elif m == "glass": R[i] = (None, None, "glass_inner")
        else: R[i] = (None, None, m)
    for t, k in p.notes.items(): log(f"note: {t} ({k})")
    return p, R

def pack(C):
    """Fits the pieces into the smallest picture that holds them (free rectangle method)."""
    orders = (lambda c: (-max(c.h, c.w / 3), -c.w), lambda c: (-c.w * c.h,), lambda c: (-c.w, -c.h), lambda c: (-c.h, -c.w), lambda c: (-max(c.w, c.h), -min(c.w, c.h)), lambda c: (-(c.w + c.h),))
    def fit(W, H, order):
        free = [(0, 0, W, H)]; pos = {}
        for key, c in sorted(C.items(), key=lambda q: order(q[1])):
            w, h = c.w + 2 * PAD, c.h + 2 * PAD; best = min(((min(fw - w, fh - h), fy, fx) for fx, fy, fw, fh in free if fw >= w and fh >= h), default=None)
            if best is None: return None
            _, y, x = best; pos[key] = (x, y); nf = set()
            for fx, fy, fw, fh in free:
                if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy: nf.add((fx, fy, fw, fh)); continue
                if x > fx: nf.add((fx, fy, x - fx, fh))
                if x + w < fx + fw: nf.add((x + w, fy, fx + fw - x - w, fh))
                if y > fy: nf.add((fx, fy, fw, y - fy))
                if y + h < fy + fh: nf.add((fx, y + h, fw, fy + fh - y - h))
            free = [r for r in nf if not any(r != q and r[0] >= q[0] and r[1] >= q[1] and r[0] + r[2] <= q[0] + q[2] and r[1] + r[3] <= q[1] + q[3] for q in nf)]
        return pos
    for W, H in ((1024, 1024), (2048, 1024), (2048, 2048), (4096, 1024), (4096, 2048)):
        if sum((c.w + 2 * PAD) * (c.h + 2 * PAD) for c in C.values()) > W * H: continue
        for order in orders:
            r = fit(W, H, order)
            if r: return r, (W, H)
    return None

def palette(img):
    """The picture as a 256 colour PNG: about half the size, no visible change on flat drawn art."""
    flat = img.reshape(-1, 4).copy().view(np.uint32).ravel(); start = np.r_[0, np.where(flat[1:] != flat[:-1])[0] + 1]; run = np.diff(np.r_[start, len(flat)])      # runs of one colour: far fewer than pixels
    u, ri = np.unique(flat[start], return_inverse=True); cnt = np.bincount(ri, run); inv = np.repeat(ri, run); U = u.view(np.uint8).reshape(-1, 4).astype(float)
    if len(U) > 256:
        w = np.sqrt(cnt); K = np.unique(np.array(Image.fromarray(img).quantize(256, Image.Quantize.FASTOCTREE).getpalette("RGBA")).reshape(-1, 4), axis=0).astype(float)
        if len(K) < 256: K = np.r_[K, U[np.argsort(-cnt)][: 256 - len(K)]]
        for _ in range(12):
            d, l = cKDTree(K).query(U); s = np.zeros_like(K); t = np.zeros(len(K)); np.add.at(s, l, U * w[:, None]); np.add.at(t, l, w); K = np.where(t[:, None] > 0, s / np.maximum(t, 1e-9)[:, None], K)
            z = np.where(t == 0)[0]; K[z] = U[np.argsort(-d * w)[:len(z)]]
        K = K.round().clip(0, 255); l = cKDTree(K).query(U)[1]
    else: K, l = U, np.arange(len(U))
    pi = Image.fromarray(l[inv].reshape(img.shape[:2]).astype(np.uint8), "P"); pi.putpalette(K[:, :3].astype(np.uint8).ravel().tolist()); buf = io.BytesIO()
    pi.save(buf, "PNG", optimize=True, transparency=bytes(K[:, 3].astype(np.uint8).tolist())); return buf.getvalue()

DISPLAY = dict(doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=lin((14, 14, 16)).tolist() + [1.0], metallicFactor=0.0, roughnessFactor=0.35))
def build(src, dsts, spec, log=print, atlas_png=None):
    """src: a generator's .glb. dsts: {"full": path, "base": path, "flat": path}, any of them. Returns a dict of figures."""
    name = os.path.splitext(os.path.basename(src))[0]; info = dict(spec.cars.get(name, {})); lines = []; L = lambda t: lines.append(t)
    car = Car(src, spec); car.tall = info.get("tall"); tidy(car, L); seat_parts(car, L); hang_parts(car, L); front_displays(car, L); lay = Layout(car); png = None; size = (0, 0); keep = len(lines)
    for shrink in (1, 0.85, 0.7, 0.55):                              # a car with many different panels gets slightly coarser sides rather than a bigger picture
        info["density"] = spec.cars.get(name, {}).get("density", spec.density) * shrink; p, R = assign(car, lay, info, L); fit = pack(p.C)
        if fit: break
        del lines[keep:]
    if not fit: raise ValueError("the pieces don't fit a 4096 x 2048 picture: lower the density, or leave out some detail")
    if shrink < 1: L(f"sides drawn at {info['density']:.0f} pixels per metre to fit")
    if "full" in dsts or "base" in dsts:
        pos, size = fit; img = np.zeros((size[1], size[0], 4), np.uint8); img[..., :3] = 128; img[..., 3] = 255
        for k, c in p.C.items(): x, y = pos[k]; b = c.bake(spec.fac); img[y:y + b.shape[0], x:x + b.shape[1]] = b
        png = palette(img)
        if atlas_png: open(atlas_png, "wb").write(png)
    UV = np.zeros((len(R), 3, 2)); mats = []; over = {}
    for i, (k, q, m) in enumerate(R):
        mats.append(m)
        if k is None: UV[i] = 0 if q is None else q; continue
        c = p.C[k]; x, y = pos[k] if png else (0, 0)
        if q is None: UV[i] = [(x + PAD + c.w / 2), (y + PAD + c.h / 2)]
        else:
            o = max(c.u0 - q[:, 0].min(), q[:, 0].max() - c.u1, c.v0 - q[:, 1].min(), q[:, 1].max() - c.v1)
            if o > 0.015: over[str(k)[:60]] = max(over.get(str(k)[:60], 0), round(float(o), 3))
            UV[i] = np.c_[x + PAD + (np.clip(q[:, 0], c.u0, c.u1) - c.u0) * c.du, y + PAD + (c.v1 - np.clip(q[:, 1], c.v0, c.v1)) * c.dv]
        if png: UV[i] /= size
    if over: L(f"outside its piece: {over}")
    tex = np.array([k is not None for k, _, _ in R]); mats = np.array(mats, object); res = {"car": name, "triangles_in": car.tri_in, "picture": size, "png": len(png) if png else 0}
    for mode, dst in dsts.items(): res[mode] = emit(car, lay, mats, tex, UV, png, spec, mode, dst, name); res["triangles"] = res[mode][0]
    log(f"{name}: {res['triangles_in']} -> {res['triangles']} triangles, picture {size[0]}x{size[1]} {res['png'] // 1024} KB, " + ", ".join(f"{m} {res[m][1] // 1024} KB" for m in dsts))
    for t in lines: log("   " + t)
    res["atlas"] = pos if png else None; return res

def front_displays(car, log):
    """A front display modelled behind the glass is brought just in front of it, or a dark windscreen would hide it."""
    n, _ = normals(car.T); gl = car.T[car.M == "cabgl"]
    if not len(gl): return
    for m in car.spec.displays:
        for g in car.groups(car.M == m):
            P = car.T[g]
            if abs(n[g[0], 0]) < 0.6: continue
            t = cast(np.array([[-3.0, *P.reshape(-1, 3).mean(0)[1:]]]), np.array([1.0, 0, 0]), gl)[0] - 3; d = P[..., 0].mean() - t
            if np.isfinite(d) and -0.002 < d < 0.4: car.T[g, :, 0] -= d + 0.006; log(f"front display moved {d + 0.006:.3f} m forward, to the front of the glass")

def smooth(car, spec, angle=38.0):
    """Corner normals that make the curved shells look round: where neighbouring faces of the same part meet at less than `angle`,
    they share one direction, weighted by area, so large flat faces stay flat. Costs no triangles."""
    n, _ = normals(car.T); area = np.linalg.norm(np.cross(car.T[:, 1] - car.T[:, 0], car.T[:, 2] - car.T[:, 0]), axis=1); out = np.repeat(n[:, None], 3, 1)
    for grp in ((*spec.nose, *spec.body, "roof"), ("ac",), ("collar",), ("foot",), tuple(spec.leaves), *[(m,) for m in spec.livery], tuple(getattr(spec, "soft", ()))):      # spec.soft: further curved parts, such as a rounded skirt
        i = np.where(np.isin(car.M, grp))[0]
        if not len(i): continue
        P = np.c_[np.repeat(car.N[i], 3) * 1000, car.T[i].reshape(-1, 3)]; _, v = np.unique(np.round(P * 2500).astype(np.int64), axis=0, return_inverse=True); v = v.ravel(); f = np.repeat(i, 3)
        o = np.argsort(v, kind="stable"); e = np.r_[0, np.where(np.diff(v[o]))[0] + 1, len(o)]
        for a, b in zip(e, e[1:]):
            q = o[a:b]
            if b - a < 2: continue
            N = n[f[q]]; D = N @ N.T; W = np.where(np.abs(D) > np.cos(np.radians(angle)), np.sign(D), 0) * area[f[q]]; r = W @ N; r /= np.linalg.norm(r, axis=1)[:, None]
            for j, k in enumerate(q): out[i[k // 3], k % 3] = r[j]
    return out

def emit(car, lay, mats, tex, UV, png, spec, mode, dst, name):
    js = car.js; new = {k: json.loads(json.dumps(js[k])) for k in ("asset", "scene", "scenes", "nodes", "animations", "extensionsUsed") if k in js}
    new.update(meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[{"byteLength": 0}]); out = bytearray(); midx = {}; use = mode != "flat"; cache = {}
    for a in new.get("animations", []):                              # door clips: copied across unchanged
        for q in a["samplers"]:
            for k in ("input", "output"):
                i = q[k]
                if i not in cache: cache[i] = add_accessor(new, out, get_accessor(js, car.bb, i), js["accessors"][i]["type"], None, True)
                q[k] = cache[i]
    def material(m, t):
        if (m, t) in midx: return midx[m, t]
        if m.startswith("display_"): d = dict(name=m, **json.loads(json.dumps(DISPLAY)))
        else:
            o = next(q for q in js["materials"] if q["name"] == ("glass" if m == "glass_inner" else m)); d = json.loads(json.dumps(o)); d["name"] = m; pbr = d["pbrMetallicRoughness"]
            if t and use:
                pbr["baseColorTexture"] = dict(index=0)
                if m in spec.fac and m not in spec.livery: pbr["baseColorFactor"] = lin(spec.fac[m]).tolist() + [1.0]
                if m in ("glass", "cabgl"): pbr["baseColorFactor"] = [1, 1, 1, 1]; d["alphaMode"] = "BLEND"
            if mode == "base" and m in spec.livery: d["name"] = spec.livery[m][0]; pbr["baseColorFactor"] = lin(spec.livery[m][1]).tolist() + [1.0]
        new["materials"].append(d); midx[m, t] = len(new["materials"]) - 1; return midx[m, t]
    def prim(P, N, uv, m, t):
        """One surface, with shared corner points stored once."""
        A = np.concatenate([P, N] + ([uv] if uv is not None else []), 1).astype(np.float32); u, inv = np.unique(np.round(A, 6), axis=0, return_inverse=True); inv = inv.ravel()
        at = dict(POSITION=add_accessor(new, out, u[:, :3], minmax=True), NORMAL=add_accessor(new, out, u[:, 3:6]))
        if uv is not None: at["TEXCOORD_0"] = add_accessor(new, out, u[:, 6:], "VEC2")
        while len(out) % 4: out.append(0)
        d = inv.astype(np.uint16 if len(u) < 65535 else np.uint32); new["bufferViews"].append(dict(buffer=0, byteOffset=len(out), byteLength=d.nbytes, target=34963)); out.extend(d.tobytes())
        new["accessors"].append(dict(bufferView=len(new["bufferViews"]) - 1, componentType=5123 if d.dtype == np.uint16 else 5125, count=len(d), type="SCALAR"))
        return dict(attributes=at, indices=len(new["accessors"]) - 1, material=material(m, t))
    n, ln = normals(car.T); ok = ln > 1e-9; ntri = 0; sn = smooth(car, spec)
    if getattr(spec, 'surface', None):                                # a set that knows its curved surface gives the directions itself; left alone where a face stands across it (edges, reveals)
        g = spec.surface(car); g = g * np.where(np.einsum('ijk,ik->ij', g, n) < 0, -1, 1)[..., None]; k = np.isfinite(g).all(-1) & (np.einsum('ijk,ik->ij', g, n) > .6); sn[k] = g[k]
    for ni, nd in enumerate(new["nodes"]):
        if "mesh" not in nd: continue
        t = np.array(nd.get("translation", [0, 0, 0]), float); prims = []; q = (car.N == ni) & ok
        for m, tx in sorted({(a, bool(b)) for a, b in zip(mats[q], tex[q])}):
            k = q & (mats == m) & (tex == tx); P = car.T[k].reshape(-1, 3); P = np.c_[P[:, 0], P[:, 2], -P[:, 1]] - t; N = sn[k].reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; ntri += int(k.sum())
            prims.append(prim(P, N, UV[k].reshape(-1, 2) if m.startswith("display_") or (tx and use) else None, m, tx))
        for i, m, P, N in car.keep:
            if i == ni: prims.append(prim(P, N, None, m, False)); ntri += len(P) // 3
        new["meshes"].append(dict(name=js["meshes"][nd["mesh"]]["name"], primitives=prims)); nd["mesh"] = len(new["meshes"]) - 1
    if use:
        while len(out) % 4: out.append(0)
        new["bufferViews"].append(dict(buffer=0, byteOffset=len(out), byteLength=len(png))); out += png
        new["images"] = [dict(bufferView=len(new["bufferViews"]) - 1, mimeType="image/png", name=name)]
        new["samplers"] = [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]; new["textures"] = [dict(source=0, sampler=0)]
    if new.get("extensionsUsed"):
        s = json.dumps(new["materials"]); new["extensionsUsed"] = [e for e in new["extensionsUsed"] if e in s]
        if not new["extensionsUsed"]: del new["extensionsUsed"]
    write_glb(dst, new, out); return ntri, os.path.getsize(dst)
