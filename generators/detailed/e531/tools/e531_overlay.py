"""Lay the E531 models over the user's references at true scale and work out how well they match.
usage: xvfb-run -a python3 e531_overlay.py GLBDIR OUTDIR   (references from E531_REFS, default /home/user/w/e531/refs)

front: the user's front drawing of the basic (left) and add-on (right) cabs, left face used; 239 px per metre across
       (centre line at column 415), 245 px per metre up, white band bottom edge (1.44 m) at row 695.
scan:  the user's line scan photo of KuHa E531-5, 1200 x 318 px; cab face at column 27, rear end at 1172 (19.57 m),
       so 58.5 px per metre along; rail at row 288, 55.8 px per metre up.
draw:  the user's side drawing (cab car and the next car), about 31.2 px per metre along (face at column 113, rear end
       of the cab car at 723) and 31.5 px per metre up (rail at row 125).
Figures: outline = shared area / combined area of the two silhouettes (body above 0.97 m, and everything above 0.15 m);
openings = the same for the glazing only (windows, door windows and the windscreen)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REFS = os.environ.get('E531_REFS', '/home/user/w/e531/refs')
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
GLAZE = {"glass", "cabgl"}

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

def med(m, k=3): return np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(k))) > 127

def ref_front():
    a = np.array(Image.open(f"{REFS}/c6d9b11e-image.png").convert('RGB')).astype(int)[:, :800]
    bg = a.min(2) > 244
    bg[:, :4] = True; bg[:, -4:] = True; bg[:4, :] = True
    m = fill_outside(bg)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    op = med((b > 200) & (g > 190) & (r < 180))          # light blue windscreen
    return a, m, op

def ref_scan():
    a = np.array(Image.open(f"{REFS}/b3c49e02-image.png").convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    sky = a.min(2) > 238
    tree = (g > r + 4) & (g >= b - 2)
    m = ~(sky | tree)
    m[:, :24] = False; m[:, 1176:] = False                # neighbouring cars on both sides
    m = close(med(m, 5), 5)
    rows = np.arange(a.shape[0])[:, None]
    op = (a.sum(2) < 300) & (rows > 288 - 3.12 * 55.8) & (rows < 288 - 1.85 * 55.8)
    op[:, :24] = False; op[:, 1176:] = False
    op = med(op, 3)
    return a, m, op

def ref_draw():
    a = np.array(Image.open(f"{REFS}/433ce489-image.png").convert('RGB')).astype(int)
    bg = a.min(2) > 236
    bg[:, :2] = True; bg[:2, :] = True
    m = fill_outside(bg)
    m[:, :100] = False                                    # the front view drawn at the left
    return a, m, None

def edges(m, grow=3):
    e = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    return np.array(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow))) > 0

def iou(a, b, v): return (a & b & v).sum() / max(1, ((a | b) & v).sum())

DOORS_SCAN = [1.71, 3.71, 7.33, 12.26, 16.82]
REF = {"front": (ref_front, 239.0, 245.0, 695 + 1.44 * 245, lambda u: 415.0 + u * 239.0),
       "scan": (ref_scan, 58.5, 55.8, 288.0, lambda x: 27.0 + x * 58.5),
       "draw": (ref_draw, 31.2, 31.5, 125.0, lambda x: 113.0 + x * 31.2)}

def run(parts, ref, out, title, x0, x1, y0=-0.05, y1=4.30, S=1.0, xclip=None):
    fn, sx, sz, rail, colof = REF[ref]
    a, m, op = fn()
    kind = "front" if ref == "front" else "side"
    W = int(round((x1 - x0) * sx * S)); H = int(round((y1 - y0) * sz * S))
    sh = R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, bg=(0.80, 0.82, 0.85), camlight=0.55)
    mm = np.array(R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
    box = (colof(x0), rail - y1 * sz, colof(x1), rail - y0 * sz)
    tr = lambda arr: np.array(Image.fromarray((arr * 255).astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BILINEAR)) > 127
    refim = Image.fromarray(a.astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    rm = tr(m)
    zrow = y1 - (np.arange(H)[:, None] + 0.5) / (sz * S)
    xcol = x0 + (np.arange(W)[None, :] + 0.5) / (sx * S)
    valid = np.ones((H, W), bool) if xclip is None else ((xcol >= xclip[0]) & (xcol <= xclip[1]))
    if ref == "scan":        # trees and wires behind the roof make the photo's roof line unreliable
        valid = valid & (zrow < 3.50)
    res = dict(body=iou(mm, rm, valid & (zrow > 0.97)), all=iou(mm, rm, valid & (zrow > 0.15)))
    blend = np.array(refim).astype(float) * 0.5 + 255 * 0.5
    blend[edges(rm) & valid] = (220, 30, 30); blend[edges(mm)] = (30, 80, 230)
    panels = [refim, sh, Image.fromarray(blend.astype(np.uint8))]
    line2 = f"Match: outline of the body {res['body']*100:.1f}%, everything {res['all']*100:.1f}%"
    if op is not None:
        po = [o for o in parts if o['name'] in GLAZE]
        if ref == "front":   # only the windscreen, not the cab back wall seen through it
            po = [dict(o, P=o['P'].reshape(-1, 3, 3)[o['P'].reshape(-1, 3, 3)[:, :, 0].min(1) < 0.5].reshape(-1, 3),
                       N=o['N'].reshape(-1, 3, 3)[o['P'].reshape(-1, 3, 3)[:, :, 0].min(1) < 0.5].reshape(-1, 3)) for o in po]
            po = [o for o in po if len(o['P'])]
        om = np.array(R.ortho_view(po, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
        ro = tr(op)
        gv = valid
        if ref == "scan":     # the photo's door windows show the bright inside, so only the side windows count
            om &= (zrow > 1.85) & (zrow < 3.12)
            gv = valid & ~np.any([np.abs(xcol - d) < 0.72 for d in DOORS_SCAN], axis=0)
        om &= gv; ro &= gv; valid = gv
        res['openings'] = iou(om, ro, valid)
        ov = np.array(refim).astype(float) * 0.35 + 255 * 0.65
        ov[ro & ~om] = (220, 60, 60); ov[om & ~ro] = (60, 100, 230); ov[om & ro] = (120, 60, 160)
        panels.append(Image.fromarray(ov.astype(np.uint8)))
        line2 += f", glazing {res['openings']*100:.1f}%"
    g = 14
    if W > H * 1.6:
        canvas = Image.new('RGB', (max(W + 2 * g, 1000), len(panels) * (H + g) + g + 80), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g, 80 + k * (H + g)))
    else:
        canvas = Image.new('RGB', (max(len(panels) * (W + g) + g, 1100), H + 94), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g + k * (W + g), 84))
    d = ImageDraw.Draw(canvas)
    d.text((g, 8), f"{title}: {kind} view at true scale", fill=(0, 0, 0), font=F)
    leg = "reference, model, outlines (red = reference, blue = model)" + (", glazing (red = reference only, blue = model only, purple = both)" if op is not None else "")
    d.text((g, 32), leg, fill=(60, 60, 60), font=F)
    d.text((g, 56), line2, fill=(0, 0, 0), font=F)
    canvas.save(out)
    return res

if __name__ == '__main__':
    O, OUT = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    cab_t, _ = R.load_glb(f"{O}/car10_kuha_e531_0.glb")       # toilet cab car, as in the line scan
    cab_n, _ = R.load_glb(f"{O}/car15_kuha_e531_1000.glb")    # cab car without a toilet, as in the side drawing
    mid, _ = R.load_glb(f"{O}/car02_moha_e530_0.glb")
    r = {}
    r['front'] = run(cab_t, "front", f"{OUT}/overlay_front_drawing.png", "Cab face over your front drawing (basic set cab)", -1.70, 1.70, y0=0.10, y1=4.25, S=0.6)
    r['scan'] = run(cab_t, "scan", f"{OUT}/overlay_side_kuha_e531_5.png", "KuHa E531 (toilet) over the line scan of KuHa E531-5", -0.4, 20.0, xclip=(-0.05, 19.62))
    both = cab_n + R.place(mid, dx=19.82)
    r['draw'] = run(both, "draw", f"{OUT}/overlay_side_drawing.png", "KuHa E531-1000 and MoHa E530 over your side drawing", -0.4, 26.4, S=3.0, xclip=(-0.1, 26.2))
    for k, v in r.items(): print(k, {a: round(b * 100, 1) for a, b in v.items()})
