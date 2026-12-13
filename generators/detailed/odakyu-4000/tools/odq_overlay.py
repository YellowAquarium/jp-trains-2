"""Overlay the Odakyu 4000 reference drawing (K.Y.Chung) on the model at true scale.
Drawing scale 45.8 px per metre in every view. Car 10 side view: rail at row 282, foremost point of the face at column 956,
cab facing right (so it shows the car's right-hand side; the model is turned round 180 degrees to show the same side).
Car 9 side view: rail at row 557, body 0.25 m to 19.75 m at columns 54 to 947, low x on the left.
Front view: centre line at column 1090.5, rail at row 282.
The reference is enlarged S times for display; the match figure is worked out at that size."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render as R
from odq_ref import load, fgmask
from PIL import Image, ImageDraw, ImageFont

PPM0 = 45.8
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
VIEWS = {   # name: (rail row, column of model coordinate 0, column direction, rotate model 180)
    'cab_side': (282.0, 956.0, -1, True),
    'mid_side': (557.0, 54.0 - 0.25 * PPM0, 1, False),
    'front':    (282.0, 1090.5, 1, False),
}

def turn(parts):
    out = []
    for o in parts:
        P = o['P'].copy(); N = o['N'].copy()
        P[:, 0] *= -1; P[:, 2] *= -1; N[:, 0] *= -1; N[:, 2] *= -1
        out.append(dict(o, P=P, N=N))
    return out

def ref_crop(view, x0, x1, y0, y1, S):
    rail, c0, sg, _ = VIEWS[view]
    a = load(); m = fgmask(a)
    # image columns for render range [x0, x1] in render coordinates (render x = model x, or -model x when turned)
    cL = c0 + x0 * PPM0; cR = c0 + x1 * PPM0
    rT = rail - y1 * PPM0; rB = rail - y0 * PPM0
    box = (cL, rT, cR, rB)
    W, H = int(round((x1 - x0) * PPM0 * S)), int(round((y1 - y0) * PPM0 * S))
    im = Image.fromarray(a.astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    mm = Image.fromarray((m * 255).astype(np.uint8)).transform((W, H), Image.EXTENT, box, Image.BILINEAR)
    return im, np.array(mm) > 127

def edges(m, grow=3):
    from PIL import ImageFilter
    e = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    return np.array(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow))) > 0

def run(glb, view, out, title, x0, x1, y0=-0.05, y1=4.15, S=3, ycut=3.70, stack=False):
    parts, _ = R.load_glb(glb)
    rail, c0, sg, rot = VIEWS[view]
    if rot: parts = turn(parts)
    kind = 'front' if view == 'front' else 'side'
    W, H = int(round((x1 - x0) * PPM0 * S)), int(round((y1 - y0) * PPM0 * S))
    sh = R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, bg=(0.80, 0.82, 0.85), camlight=0.55)
    mm = np.array(R.ortho_view(parts, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
    ref, rm = ref_crop(view, x0, x1, y0, y1, S)
    zrow = y1 - (np.arange(H)[:, None] + 0.5) / (PPM0 * S)
    res = {}
    for nm, cut in (('body', ycut), ('all', 99)):
        v = np.broadcast_to(zrow < cut, mm.shape)
        res[nm] = (mm & rm & v).sum() / max(1, ((mm | rm) & v).sum())
    blend = np.array(ref).astype(float) * 0.5 + 255 * 0.5
    blend[edges(rm)] = (220, 30, 30); blend[edges(mm)] = (30, 80, 230)
    panels = [ref, sh, Image.fromarray(blend.astype(np.uint8))]
    g = 14
    if stack:
        canvas = Image.new('RGB', (max(W + 2 * g, 1100), 3 * H + 4 * g + 80), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g, 80 + k * (H + g)))
    else:
        canvas = Image.new('RGB', (max(3 * W + 4 * g, 1100), H + 90), 'white')
        for k, p in enumerate(panels): canvas.paste(p, (g + k * (W + g), 80))
    d = ImageDraw.Draw(canvas)
    d.text((g, 8), f"{title}: {kind} view at true scale (drawing 45.8 px per metre, shown x{S})", fill=(0, 0, 0), font=F)
    d.text((g, 34), f"drawing, model, overlay (red = drawing outline, blue = model outline).  Match: body {res['body']*100:.1f}%, "
                    f"with roof gear {res['all']*100:.1f}%", fill=(60, 60, 60), font=F)
    canvas.save(out)
    return res

if __name__ == '__main__':
    print(run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), float(sys.argv[6]),
              S=float(sys.argv[7]) if len(sys.argv) > 7 else 3, stack=len(sys.argv) > 8))
