"""Overlay the user's E233 reference drawing (e233_reference.png) on the model at true scale.
Scale: 130 px per metre (body width 2.95 m = 383 px in the front view); rail level at pixel row 556,
taken from the coupler centre (0.88 m above rail, row 442) in both views."""
import sys; sys.path.insert(0, '/home/user/tools')
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REF = '/mnt/user-data/uploads/9bc4e923-e233_reference.png'
PPM, RAIL = 130.0, 556.0
FRONT_CX = 630.5      # centre line of the front view
SIDE_X0 = 235.0       # foremost point of the cab face in the side view (cab faces right)
Y0, Y1 = -0.05, 3.95
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)

def ref_mask(a):
    a = a.astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = ((r - b) > 30) & ((g - b) > 20) & (r < 215) & (g < 180)
    m = ~bg
    return np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127

def crop_ref(kind, x0, x1):
    im = Image.open(REF).convert('RGB')
    W, H = int(round((x1 - x0) * PPM)), int(round((Y1 - Y0) * PPM))
    top = RAIL - Y1 * PPM
    if kind == 'front':
        left = FRONT_CX + x0 * PPM
        c = Image.new('RGB', (W, H), (179, 156, 107)); c.paste(im.crop((int(left), int(top), int(left) + W, int(top) + H)), (0, 0))
        return c
    # side: model x grows into the car; in the drawing that is leftwards, so mirror the drawing
    left = SIDE_X0 - x1 * PPM
    c = Image.new('RGB', (W, H), (179, 156, 107))
    L = int(round(left)); src = im.crop((max(L, 0), int(top), L + W, int(top) + H))
    c.paste(src, (max(0, -L), 0))
    return c.transpose(Image.FLIP_LEFT_RIGHT)

def edges(m, grow=1):
    e = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    if grow > 1: e = np.array(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(grow))) > 0
    return e

def run(glb, kind, out, title, x0=None, x1=None, ycut=3.72):
    parts, _ = R.load_glb(glb)
    if x0 is None: x0, x1 = ((-1.72, 1.72) if kind == 'front' else (-0.6, 1.8))
    W, H = int(round((x1 - x0) * PPM)), int(round((Y1 - Y0) * PPM))
    # renderer: front view looks along +X (image right = +Z), side view looks from +Z (image right = +X)
    sh = R.ortho_view(parts, kind, W, H, x0, x1, Y0, Y1, bg=(0.80, 0.82, 0.85), camlight=0.55)
    mm = np.array(R.ortho_view(parts, kind, W, H, x0, x1, Y0, Y1, flat=(0, 0, 0), bg=(1, 1, 1)).convert('L')) < 128
    ref = crop_ref(kind, x0, x1); rm = ref_mask(np.array(ref))
    rows = np.arange(H)[:, None]; zrow = Y1 - (rows + 0.5) / PPM
    valid = np.broadcast_to(zrow < ycut, mm.shape)      # roof equipment above the drawn roof line is left out of the score
    iou = (mm & rm & valid).sum() / max(1, ((mm | rm) & valid).sum())
    blend = np.array(ref).astype(float) * 0.55 + 255 * 0.45
    blend[edges(rm, 3)] = (220, 30, 30)
    blend[edges(mm, 3)] = (30, 80, 230)
    for z in np.arange(0, 4.0, 0.5):   # height ticks
        r = int(round((Y1 - z) * PPM))
        if 0 <= r < H: blend[r, :8] = (0, 0, 0)
    panels = [ref, sh, Image.fromarray(blend.astype(np.uint8))]
    gap = 16; CW = max(W * 3 + gap * 4, 1180); canvas = Image.new('RGB', (CW, H + 90), 'white')
    d = ImageDraw.Draw(canvas)
    d.text((gap, 8), f"{title}: {kind} view, true scale, 1 m = {int(PPM)} px", fill=(0, 0, 0), font=F)
    d.text((gap, 34), f"left: your reference ({'mirrored to face left' if kind == 'side' else 'as drawn'}), middle: model, "
                      f"right: red = reference outline, blue = model outline, match {iou * 100:.1f}%", fill=(60, 60, 60), font=F)
    for k, p in enumerate(panels): canvas.paste(p, (gap + k * (W + gap), 80))
    canvas.save(out)
    return iou

if __name__ == '__main__':
    print(run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'E233-3000 cab'))
