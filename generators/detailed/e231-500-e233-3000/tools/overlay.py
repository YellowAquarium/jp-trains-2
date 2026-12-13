"""True-scale overlay check: earlier detailed model (red outline) over the new low poly model (shaded, blue outline).
Side view looks at the car's +Z side (glTF), front view looks along +X at the x=0 end."""
import sys; sys.path.insert(0, '/home/user/tools')
import numpy as np
import render as R
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PX = 100  # pixels per metre

def masks_and_shade(old, new, kind):
    if kind == "side":
        x0, x1, y0, y1 = -0.8, 20.8, -0.2, 5.3
    else:
        x0, x1, y0, y1 = -1.9, 1.9, -0.2, 5.3
    W, H = int((x1 - x0) * PX), int((y1 - y0) * PX)
    mo = np.array(R.ortho_view(old, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0)).convert("L")) < 128
    mn = np.array(R.ortho_view(new, kind, W, H, x0, x1, y0, y1, flat=(0, 0, 0)).convert("L")) < 128
    sh = R.ortho_view(new, kind, W, H, x0, x1, y0, y1, bg=(1, 1, 1))
    return mo, mn, sh, (x0, x1, y0, y1)

def overlay(old_glb, new_glb, kind, out, title):
    old, _ = R.load_glb(old_glb); new, _ = R.load_glb(new_glb)
    mo, mn, sh, (x0, x1, y0, y1) = masks_and_shade(old, new, kind)
    img = np.array(sh).astype(float)
    img = 255 - (255 - img) * 0.55            # fade the shaded model so the outlines read
    eo = np.array(Image.fromarray((mo * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    en = np.array(Image.fromarray((mn * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
    eo = np.array(Image.fromarray((eo * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    img[en] = (40, 90, 220)
    img[eo] = (225, 30, 30)
    iou = (mo & mn).sum() / max(1, (mo | mn).sum())
    im = Image.fromarray(img.astype(np.uint8))
    W, H = im.size
    CW = max(W, 900); ox = (CW - W) // 2
    canvas = Image.new("RGB", (CW, H + 70), "white"); canvas.paste(im, (ox, 70))
    d = ImageDraw.Draw(canvas)
    try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except Exception: f = ImageFont.load_default()
    d.text((10, 8), f"{title}  ({kind} view, 1 m = {PX} px)", fill=(0, 0, 0), font=f)
    d.text((10, 38), f"red: earlier model, blue: new low poly, match {iou * 100:.1f}%", fill=(60, 60, 60), font=f)
    # 1 m ticks along the rail line
    yr = 70 + int((y1 - 0.0) * PX)
    lo, hi = (0, 20) if kind == "side" else (-1, 1)
    for m in range(lo, hi + 1):
        xp = ox + int((m - x0) * PX); d.line([(xp, yr), (xp, yr - (12 if m % 5 == 0 else 6))], fill=(0, 0, 0), width=2)
    d.line([(ox + int((lo - x0) * PX), yr), (ox + int((hi - x0) * PX), yr)], fill=(0, 0, 0), width=1)
    canvas.save(out)
    return iou

if __name__ == "__main__":
    print(overlay(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]))
