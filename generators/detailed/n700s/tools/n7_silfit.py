"""Fit a camera to a photo by matching the model's outline to a traced photo outline (Nelder-Mead on the overlap),
then draw both outlines on the photo. Used for the front and three-quarter photos, where no landmark is measurable."""
import sys, json; sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from camfit import silhouette, gl, initial, rot
from render import load_glb

def nm(f, x0, step, iters=400):
    n = len(x0); P = [np.array(x0, float)] + [np.array(x0, float) + np.eye(n)[i] * step[i] for i in range(n)]
    F = [f(p) for p in P]
    for _ in range(iters):
        o = np.argsort(F); P = [P[i] for i in o]; F = [F[i] for i in o]
        c = np.mean(P[:-1], 0); xr = c + (c - P[-1]); fr = f(xr)
        if fr < F[0]:
            xe = c + 2 * (c - P[-1]); fe = f(xe)
            P[-1], F[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < F[-2]: P[-1], F[-1] = xr, fr
        else:
            xc = c + 0.5 * (P[-1] - c); fc = f(xc)
            if fc < F[-1]: P[-1], F[-1] = xc, fc
            else:
                P = [P[0]] + [P[0] + 0.5 * (p - P[0]) for p in P[1:]]; F = [F[0]] + [f(p) for p in P[1:]]
    i = int(np.argmin(F)); return P[i], F[i]

def run(photo, poly, region_x, glb, q0, out, steps, scale=0.5, label='', iters=300, cam_out=None, fixed=None, lock=None):
    im = Image.open(photo).convert('RGB'); W, H = im.size
    w, h = int(W * scale), int(H * scale)
    pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(poly, fill=255); pm = np.asarray(pm) > 0
    pms = np.asarray(Image.fromarray((pm * 255).astype(np.uint8)).resize((w, h))) > 127
    parts, n = load_glb(glb)
    parts = [p for p in parts if p['name'] not in ('wheel', 'bogie', 'rubber')]
    R = np.zeros((H, W), bool); R[:, region_x[0]:region_x[1]] = True
    Rs = np.zeros((h, w), bool); Rs[:, int(region_x[0] * scale):int(region_x[1] * scale)] = True
    cx, cy = W / 2, H / 2
    def iou(q, ss=scale, Rm=Rs, P=pms, ww=w, hh=h):
        qq = q.copy(); qq[6] *= ss
        s = silhouette(parts, qq, ww, hh, cx * ss, cy * ss)
        A_, B_ = s & Rm, P & Rm
        return (A_ & B_).sum() / max(1, (A_ | B_).sum()), s
    if fixed is None:
        if lock is None:
            q, fv = nm(lambda q: -iou(q)[0], q0, steps, iters)
        else:
            free = [i for i in range(7) if i not in lock]; base = np.array(q0, float)
            def full(p): b = base.copy(); b[free] = p; return b
            p, fv = nm(lambda p: -iou(full(p))[0], base[free], [steps[i] for i in free], iters)
            q = full(p)
    else:
        q = np.array(fixed, float)
    val, sil = iou(q, 1.0, R, pm, W, H)
    a = (np.asarray(im) * 0.7).astype(np.uint8)
    def edge(m):
        e = m & ~(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0)
        return np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    a[edge(pm)] = (40, 230, 60); a[edge(sil)] = (255, 40, 40)
    a[:, max(region_x[0] - 1, 0):region_x[0] + 1] = (255, 255, 0)
    img = Image.fromarray(a); d = ImageDraw.Draw(img)
    d.text((10, H - 20), f'{label}: red = model, green = photo outline, {val*100:.1f}% in common right of the yellow line', fill=(255, 255, 255))
    img.save(out)
    if cam_out: json.dump(dict(q=list(map(float, q)), cx=cx, cy=cy, W=W, H=H), open(cam_out, 'w'))
    return val, q
