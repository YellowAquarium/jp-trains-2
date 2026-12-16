"""Lay the E259 models over the user's reference drawing at true scale and work out how well they match.
Reference: side elevation and front view by K.Y.Chung (Nanyue Express, CC BY-NC-ND 4.0), as sent by the user.
  sides: 1300 x 1550 px, 44.83 px per metre up, 45.95 px per metre along. Top car KuRo E259, face at column 237, rail at
         row 278.5; second car MoHa E259-500, coupler face at column 275, rail 554; bottom car KuHa E258 (face to the right),
         rail 1504.5.
  cab:   enlarged cab, 1112 x 442 px, 90.3 px per metre up, about 92.55 along, rail at row 402.5; front view centre line
         at column 176 (91.6 px per metre across).
Figures: outline = shared area / combined area of the two silhouettes (body above 0.97 m, and everything above 0.15 m);
openings = the same for the dark areas inside the body band (windows, window band, door windows).
usage: e259_overlay.py GLBDIR OUTDIR REFDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
OPEN = {"glass", "cabgl", "band"}

def fill_outside(bg):
    from collections import deque
    H, W = bg.shape; seen = np.zeros_like(bg, dtype=bool); q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < H and 0 <= xx < W and bg[yy, xx] and not seen[yy, xx]: seen[yy, xx] = True; q.append((yy, xx))
    return ~seen

def close(m, k):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.array(im.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k))) > 127

def ref(path):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = ((b - g > 8) | ((r - g > 12) & (r - g < 100))) & (a.max(2) < 236)
    m = close(fill_outside(bg), 5)
    op = (a.sum(2) < 200) & m
    op = np.array(Image.fromarray((op * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) > 127
    return a, m, op

def turn(parts):
    out = []
    for o in parts:
        P = o['P'].copy(); N = o['N'].copy(); P[:, 0] *= -1; P[:, 2] *= -1; N[:, 0] *= -1; N[:, 2] *= -1
        out.append(dict(o, P=P, N=N))
    return out

def edges(m, grow=3):
    e = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    return np.array(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow))) > 0

def iou(a, b, v): return (a & b & v).sum() / max(1, ((a | b) & v).sum())

def run(glb, refimg, kind, out, title, x0, x1, c0, rail, sx, sz, flip=False, y0=0.0, y1=4.3, S=1.0, crop=None, openings=True):
    parts, _ = R.load_glb(glb)
    if flip: parts = turn(parts)
    a, m, op = ref(refimg)
    if crop is not None:          # keep only one car's rows of the reference
        keep = np.zeros_like(m); keep[crop[0]:crop[1]] = True; m &= keep; op &= keep
    colof = lambda x: c0 + x * sx
    W = int(round((x1 - x0) * sx * S)); H = int(round((y1 - y0) * sz * S))
    sh = R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, bg=(0.80, 0.82, 0.85), camlight=0.55)
    mm = np.array(R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
    box = (colof(x0), rail - y1 * sz, colof(x1), rail - y0 * sz)
    tr = lambda arr: np.array(Image.fromarray((arr * 255).astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BILINEAR)) > 127
    refim = Image.fromarray(a.astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    rm = tr(m)
    zrow = y1 - (np.arange(H)[:, None] + 0.5) / (sz * S)
    res = dict(body=iou(mm, rm, np.broadcast_to(zrow > 0.97, mm.shape)), all=iou(mm, rm, np.broadcast_to(zrow > 0.15, mm.shape)))
    blend = np.array(refim).astype(float) * 0.5 + 255 * 0.5
    blend[edges(rm)] = (220, 30, 30); blend[edges(mm)] = (30, 80, 230)
    panels = [refim, sh, Image.fromarray(blend.astype(np.uint8))]
    line2 = f"Match: outline of the body {res['body']*100:.1f}%, everything {res['all']*100:.1f}%"
    if openings:
        po = [o for o in parts if o['name'] in OPEN]
        om = np.array(R.ortho_view(po, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
        band = np.broadcast_to((zrow > 1.05) & (zrow < 3.12), om.shape)
        om &= band; ro = tr(op) & band
        res['openings'] = iou(om, ro, np.ones_like(om))
        ov = np.array(refim).astype(float) * 0.35 + 255 * 0.65
        ov[ro & ~om] = (220, 60, 60); ov[om & ~ro] = (60, 100, 230); ov[om & ro] = (120, 60, 160)
        panels.append(Image.fromarray(ov.astype(np.uint8)))
        line2 += f", dark window areas {res['openings']*100:.1f}%"
    g = 14
    if W > H * 1.6:
        canvas = Image.new('RGB', (W + 2 * g, len(panels) * (H + g) + g + 80), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g, 80 + k * (H + g)))
    else:
        canvas = Image.new('RGB', (max(len(panels) * (W + g) + g, 1100), H + 90), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g + k * (W + g), 80))
    d = ImageDraw.Draw(canvas)
    d.text((g, 8), f"{title}: {kind} view at true scale", fill=(0, 0, 0), font=F)
    leg = "drawing, model, outlines (red = drawing, blue = model)" + (", dark areas (red = drawing only, blue = model only, purple = both)" if openings else "")
    d.text((g, 32), leg, fill=(60, 60, 60), font=F)
    d.text((g, 54), line2, fill=(0, 0, 0), font=F)
    canvas.save(out)
    return res

if __name__ == '__main__':
    O, OUT, REF = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(OUT, exist_ok=True)
    sides, cab = f"{REF}/kychung_e259_sides.png", f"{REF}/kychung_e259_cab.png"
    R1 = []
    R1.append(('KuRo E259 side', run(f"{O}/car12_kuro_e259.glb", sides, 'side', f"{OUT}/overlay_side_kuro.png",
               "Car 12 KuRo E259 over the drawing", -0.6, 21.6, 237.0, 278.5, 45.95, 44.83, crop=(60, 300))))
    R1.append(('MoHa E259-500 side', run(f"{O}/car11_moha_e259_500.glb", sides, 'side', f"{OUT}/overlay_side_moha_e259_500.png",
               "Car 11 MoHa E259-500 over the drawing", -0.3, 20.8, 275.0, 554.0, 45.95, 44.83, y1=5.2, crop=(320, 575))))
    R1.append(('KuHa E258 side', run(f"{O}/car01_kuha_e258.glb", sides, 'side', f"{OUT}/overlay_side_kuha.png",
               "Car 1 KuHa E258 over the drawing (turned, cab to the right)", -21.6, 0.6, 1247.5, 1504.5, 45.95, 44.83, flip=True, crop=(1300, 1550))))
    R1.append(('cab side', run(f"{O}/car12_kuro_e259.glb", cab, 'side', f"{OUT}/overlay_side_cab_close.png",
               "Cab of car 12 over the enlarged cab drawing", -0.6, 7.0, 438.0, 402.5, 92.55, 90.3, S=1.0, crop=(0, 442))))
    R1.append(('front', run(f"{O}/car12_kuro_e259.glb", cab, 'front', f"{OUT}/overlay_front.png",
               "Cab face over the front view in the enlarged drawing", -1.75, 1.75, 176.0, 402.5, 91.6, 90.3, y0=0.0, y1=4.3, S=1.6, openings=False)))
    for k, v in R1: print(k, {a: round(b * 100, 1) for a, b in v.items()})
