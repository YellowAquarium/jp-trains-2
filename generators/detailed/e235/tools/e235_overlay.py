"""Lay the E235 models over the references at true scale and work out how well they match.
side:  line scan photo of a Yamanote E235 by Dllu (Wikimedia Commons, CC BY-SA 4.0), 1920 px wide copy. Rail at row 258,
       42.8 px per metre in height, 43.5 px per metre along the car (cab face of KuHa E234-9 at column 1832, its rear end
       at column 980.7 = 19.57 m). In a line scan the background is the same all along each row, so the train is every
       pixel that differs from that row's background (taken from the empty columns right of the face).
front: close-up of the face of Yokosuka set J-10 by MaedaAkihiko (CC BY-SA 4.0), 286 px per metre, centre line at
       column 445, rail at row 1112 (coupler centre 0.88 m above rail at row 860).
Two figures: outline = shared area / combined area of the two silhouettes (body above 0.97 m, and everything);
openings = the same for the windows and doors only (where they are, how big they are)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REFS = os.environ.get('E235_REFS', '/home/user/w/e235/refs')
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
OPEN = {"glass", "cabgl", "leaf", "dleaf", "reveal"}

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

def ref_side():
    a = np.array(Image.open(f"{REFS}/linescan_1920.png").convert('RGB')).astype(int)
    rowbg = np.median(a[:, 1865:1915], axis=1)
    m = np.abs(a - rowbg[:, None, :]).max(2) > 28
    m = close(m, 5); m = fill_outside(~m)
    # openings: dark glass and the green door leaves, inside the body band
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    op = ((a.sum(2) < 260) | ((g - r > 10) & (g - b > 18)))
    rows = np.arange(a.shape[0])[:, None]
    op &= (rows > 258 - 3.12 * 42.8) & (rows < 258 - 1.05 * 42.8) & m
    op = np.array(Image.fromarray((op * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) > 127
    return a, m, op

def ref_front():
    a = np.array(Image.open(f"{REFS}/j10_front_close.png").convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = ((g > r + 8) & (g >= b - 4)) | (a.sum(2) > 690)
    bg[:, :8] = True; bg[:, -8:] = True
    m = fill_outside(bg); m = close(m, 7)
    return a, m, None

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

def run(glb, view, out, title, x0, x1, c0=1832.0, y0=-0.05, y1=4.30, S=1.0):
    parts, _ = R.load_glb(glb)
    if view == 'side':
        a, m, op = ref_side(); sx, sz, rail = 43.5, 42.8, 258.0; kind = 'side'
        parts = turn(parts); colof = lambda x: c0 + x * sx          # render x = -model x, face to the right as in the scan
    else:
        a, m, op = ref_front(); sx = sz = 286.0; rail = 1112.0; kind = 'front'; colof = lambda x: 445.0 + x * sx
    W = int(round((x1 - x0) * sx * S)); H = int(round((y1 - y0) * sz * S))
    sh = R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, bg=(0.80, 0.82, 0.85), camlight=0.55)
    mm = np.array(R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
    box = (colof(x0), rail - y1 * sz, colof(x1), rail - y0 * sz)
    tr = lambda arr: np.array(Image.fromarray((arr * 255).astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BILINEAR)) > 127
    ref = Image.fromarray(a.astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    rm = tr(m)
    zrow = y1 - (np.arange(H)[:, None] + 0.5) / (sz * S)
    res = dict(body=iou(mm, rm, np.broadcast_to(zrow > 0.97, mm.shape)), all=iou(mm, rm, np.broadcast_to(zrow > 0.15, mm.shape)))
    blend = np.array(ref).astype(float) * 0.5 + 255 * 0.5
    blend[edges(rm)] = (220, 30, 30); blend[edges(mm)] = (30, 80, 230)
    panels = [ref, sh, Image.fromarray(blend.astype(np.uint8))]
    line2 = f"Match: outline of the body {res['body']*100:.1f}%, everything {res['all']*100:.1f}%"
    if op is not None:
        po = [o for o in parts if o['name'] in OPEN]
        om = np.array(R.ortho_view(po, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
        om &= np.broadcast_to((zrow > 1.05) & (zrow < 3.12), om.shape)
        ro = tr(op)
        res['openings'] = iou(om, ro, np.ones_like(om))
        ov = np.array(ref).astype(float) * 0.35 + 255 * 0.65
        ov[ro & ~om] = (220, 60, 60); ov[om & ~ro] = (60, 100, 230); ov[om & ro] = (120, 60, 160)
        panels.append(Image.fromarray(ov.astype(np.uint8)))
        line2 += f", windows and doors {res['openings']*100:.1f}%"
    g = 14
    if W > H * 1.6:
        canvas = Image.new('RGB', (W + 2 * g, len(panels) * (H + g) + g + 80), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g, 80 + k * (H + g)))
    else:
        canvas = Image.new('RGB', (max(3 * W + 4 * g, 1100), H + 90), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g + k * (W + g), 80))
    d = ImageDraw.Draw(canvas)
    d.text((g, 8), f"{title}: {kind} view at true scale", fill=(0, 0, 0), font=F)
    leg = "reference, model, outlines (red = reference, blue = model)" + (", openings (red = reference only, blue = model only, purple = both)" if op is not None else "")
    d.text((g, 32), leg, fill=(60, 60, 60), font=F)
    d.text((g, 54), line2, fill=(0, 0, 0), font=F)
    canvas.save(out)
    return res

if __name__ == '__main__':
    O, OUT = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    cab = os.environ.get('CAB', 'car10_kuha_e234'); mid = os.environ.get('MID', 'car03_moha_e234')
    print('side cab', run(f"{O}/{cab}.glb", 'side', f"{OUT}/overlay_side_cab_car.png", "KuHa E234 over the line scan of KuHa E234-9", -20.0, 0.6))
    print('side cab end', run(f"{O}/{cab}.glb", 'side', f"{OUT}/overlay_side_cab_end.png", "Cab end over the line scan of KuHa E234-9", -6.0, 0.6, S=2.5))
    print('side mid', run(f"{O}/{mid}.glb", 'side', f"{OUT}/overlay_side_intermediate.png", "MoHa E234 over the line scan of MoHa E234-27",
                          -20.2, 0.2, c0=962.0 + 0.25 * 43.5))
    if os.environ.get('FRONT', '1') == '1':
        print('front', run(f"{O}/{cab}.glb", 'front', f"{OUT}/overlay_front_j10.png", "Cab face over the photo of J-10", -1.62, 1.62, y0=0.10, y1=3.85, S=0.8))
