"""Orthographic side and front overlays of a cab car GLB on the N700-7000 drawing (user reference, 14 December).
python ortho_overlay.py car.glb out_prefix
Drawing scale: 83.5 px per metre, rail top at y = 535, nose tip at x = 517 (side view), centre line x = 201.5 (front view).
Writes out_prefix_side.png and out_prefix_front.png with the model outline in red, the drawing outline in green and the
model's dark glass (windscreen and lamp lenses) outlined in cyan; prints the share of pixels in common (IoU)."""
import sys, struct, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
REF = '/home/user/work/n7/ref3dx/user_3efeb17b-image.png'
S, RAIL, TIPX, CX = 83.5, 535.0, 517.0, 201.5

def load(path):
    d = open(path, 'rb').read(); jl, _ = struct.unpack_from('<II', d, 12); js = json.loads(d[20:20 + jl]); b = d[20 + jl + 8:]
    def acc(i):
        a = js['accessors'][i]; v = js['bufferViews'][a['bufferView']]; off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        n = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']]
        if a['componentType'] == 5126: return np.frombuffer(b, np.float32, a['count'] * n, off).reshape(-1, n)
        return np.frombuffer(b, {5123: np.uint16, 5125: np.uint32}[a['componentType']], a['count'], off)
    out = []
    for m in js['meshes']:
        for p in m['primitives']:
            mat = js['materials'][p['material']]['name'] if 'material' in p else ''
            V = acc(p['attributes']['POSITION'])
            T = V[acc(p['indices']).reshape(-1, 3)] if 'indices' in p else V.reshape(-1, 3, 3)
            out.append((mat, T))
    return out

def ref_mask():
    im = np.asarray(Image.open(REF).convert('RGB')).astype(float) / 255
    mx, mn = im.max(2), im.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    return (sat < 0.10) & (mx > 0.25), Image.open(REF).convert('RGB')

def edge(m):
    e = m & ~(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0)
    return np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0

def main(glb, pre):
    parts = load(glb)
    allv = np.concatenate([t.reshape(-1, 3) for _, t in parts])
    ax = int(np.argmax(np.ptp(allv, 0)))          # length axis; y (1) is up; the remaining one is lateral
    lat = [i for i in range(3) if i not in (ax, 1)][0]
    lo, hi = allv[:, ax].min(), allv[:, ax].max()
    near_lo = allv[allv[:, ax] < lo + 0.3][:, 1].max(); near_hi = allv[allv[:, ax] > hi - 0.3][:, 1].max()
    sgn, x0 = (1, lo) if near_lo < near_hi else (-1, hi)       # nose is the low end
    RM, img = ref_mask(); H, W = RM.shape
    res = {}
    for view in ('side', 'front'):
        M = Image.new('L', (W, H), 0); G = Image.new('L', (W, H), 0); dm, dg = ImageDraw.Draw(M), ImageDraw.Draw(G)
        for mat, T in parts:
            X = (T[:, :, ax] - x0) * sgn
            if view == 'side':
                keep = X.max(1) < 9.3
                u = TIPX + X * S; v = RAIL - T[:, :, 1] * S
            else:
                keep = np.ones(len(T), bool)
                u = CX + T[:, :, lat] * S; v = RAIL - T[:, :, 1] * S
            for k in np.where(keep)[0]:
                poly = list(zip(u[k], v[k]))
                dm.polygon(poly, fill=255)
                if mat == 'screen':
                    if view == 'side' or X[k].max() < 9.3: dg.polygon(poly, fill=255)
        mm = np.asarray(M) > 0; gm = np.asarray(G) > 0
        R = np.zeros_like(RM)
        if view == 'side': R[150:600, int(TIPX) - 10:int(TIPX + 9.2 * S)] = True
        else: R[150:600, 30:380] = True
        A, B = mm & R, RM & R
        iou = (A & B).sum() / max(1, (A | B).sum()); res[view] = iou
        a = np.asarray(img).copy()
        if view == 'side': a = a[150:600, 480:1292].copy(); sl = (slice(150, 600), slice(480, 1292))
        else: a = a[150:600, 30:380].copy(); sl = (slice(150, 600), slice(30, 380))
        a = (a * 0.75).astype(np.uint8)
        a[edge(B[sl])] = (40, 230, 60); a[edge(A[sl])] = (255, 40, 40); a[edge(gm[sl])] = (0, 230, 255)
        o = Image.fromarray(a); o = o.resize((o.width * 2, o.height * 2), Image.NEAREST)
        ImageDraw.Draw(o).text((10, o.height - 22), f'{view}: red = model, green = drawing, cyan = model glass; {iou*100:.1f}% in common', fill=(255, 255, 255))
        o.save(f'{pre}_{view}.png')
    print(pre, ' '.join(f'{k} {v*100:.1f}%' for k, v in res.items()))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
