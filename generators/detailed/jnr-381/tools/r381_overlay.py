"""Overlay the user's 381 references on the model at true scale and work out how well the outlines match.
front: the drawing of three cab ends, middle one (100-type cab). 203.1 px per metre, centre line at column 963.5, rail at row 840.
       The left one (gangway cab) is centred at column 335.5 with the same scale.
side:  the photo of the KuMoHa 381-507 model, cab to the right. 55.7 px per metre in height (rail at row 312, roof 3.385 m),
       54.87 px per metre along the car (nose at column 1172, rear end at column 29 = 20.80 m body). The photo is a perspective
       shot, so the ends come out a little short; the two scales allow for that.
Match = shared area / combined area of the two outlines, worked out on the body only (above ycut) and on everything."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter

UP = '/mnt/user-data/uploads/'
FRONT = UP + '5c44e1b2-381_front_drawings.png'
SIDE = UP + '7b951ba1-381_model_side.png'
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)

def fill_outside(bg):
    """Foreground = everything not connected to the image border through background pixels.
    (Pillow's floodfill does nothing in this Pillow build, so this is a plain breadth-first fill.)"""
    from collections import deque
    H, W = bg.shape
    seen = np.zeros_like(bg, dtype=bool)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < H and 0 <= xx < W and bg[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True; q.append((yy, xx))
    return ~seen

def ref_front(centre):
    a = np.array(Image.open(FRONT).convert('RGB')).astype(int)
    bg = a.sum(2) > 735
    m = fill_outside(bg)
    keep = np.zeros_like(m); c = int(centre); keep[:, c - 320:c + 320] = True
    return a, m & keep

def ref_side():
    a = np.array(Image.open(SIDE).convert('RGB')).astype(int)
    mn, mx = a.min(2), a.max(2)
    bg = (mn > 178) & (mx - mn < 34)
    bg[306:, :] = True                       # track and ballast are not part of the car
    m = fill_outside(bg)
    m = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
                 .filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))) > 127   # close the see-through cab windows
    return a, m

def turn(parts):
    out = []
    for o in parts:
        P = o['P'].copy(); N = o['N'].copy()
        P[:, 0] *= -1; P[:, 2] *= -1; N[:, 0] *= -1; N[:, 2] *= -1
        out.append(dict(o, P=P, N=N))
    return out

def edges(m, grow=3):
    e = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    return np.array(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow))) > 0

def run(glb, view, out, title, x0, x1, y0=-0.05, y1=4.10, S=1.0, ycut=99.0, ymin=0.86, centre=963.5):
    parts, _ = R.load_glb(glb)
    if view == 'front':
        a, m = ref_front(centre); sx = sz = 203.1; c0 = centre; rail = 840.0; kind = 'front'
        colof = lambda x: c0 + x * sx
    else:
        a, m = ref_side(); sx, sz = 54.87, 55.7; rail = 312.0; kind = 'side'
        parts = turn(parts)       # nose to the right, as in the photo
        colof = lambda x: 1172.0 + x * sx     # render x = -model x
    W = int(round((x1 - x0) * sx * S)); H = int(round((y1 - y0) * sz * S))
    sh = R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, bg=(0.80, 0.82, 0.85), camlight=0.55)
    mm = np.array(R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
    box = (colof(x0), rail - y1 * sz, colof(x1), rail - y0 * sz)
    ref = Image.fromarray(a.astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    rm = np.array(Image.fromarray((m * 255).astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BILINEAR)) > 127
    zrow = y1 - (np.arange(H)[:, None] + 0.5) / (sz * S)
    res = {}
    for nm, lo, hi in (('body', ymin, ycut), ('all', -9, 99)):
        v = np.broadcast_to((zrow > lo) & (zrow < hi), mm.shape)
        res[nm] = (mm & rm & v).sum() / max(1, ((mm | rm) & v).sum())
    blend = np.array(ref).astype(float) * 0.5 + 255 * 0.5
    blend[edges(rm)] = (220, 30, 30); blend[edges(mm)] = (30, 80, 230)
    panels = [ref, sh, Image.fromarray(blend.astype(np.uint8))]
    g = 14
    if W > H * 1.6:
        canvas = Image.new('RGB', (W + 2 * g, 3 * H + 4 * g + 80), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g, 80 + k * (H + g)))
    else:
        canvas = Image.new('RGB', (max(3 * W + 4 * g, 1100), H + 90), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g + k * (W + g), 80))
    d = ImageDraw.Draw(canvas)
    d.text((g, 8), f"{title}: {kind} view at true scale", fill=(0, 0, 0), font=F)
    d.text((g, 34), f"reference, model, overlay (red = reference outline, blue = model outline).  Match: body {res['body']*100:.1f}%, "
                    f"everything {res['all']*100:.1f}%", fill=(60, 60, 60), font=F)
    canvas.save(out)
    return res

if __name__ == '__main__':
    O, OUT = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    print('front', run(f"{O}/car6_kumoha_381.glb", 'front', f"{OUT}/overlay_front.png", "KuMoHa 381 / KuHa 381 cab front over the middle drawing (100-type cab)",
                       -1.6, 1.6, S=0.9))
    print('front gangway', run(f"{O}/spare_kuha_381_0_gangway.glb", 'front', f"{OUT}/overlay_front_gangway.png",
                               "Spare KuHa 381-0 gangway cab over the left drawing", -1.6, 1.6, S=0.9, centre=335.5))
    print('side', run(f"{O}/car6_kumoha_381.glb", 'side', f"{OUT}/overlay_side.png", "KuMoHa 381 side over the model photo",
                      -21.2, 0.6, S=1.4))
    print('side cab', run(f"{O}/car6_kumoha_381.glb", 'side', f"{OUT}/overlay_side_cab.png", "KuMoHa 381 cab end over the model photo",
                          -6.5, 0.6, S=3.0))
