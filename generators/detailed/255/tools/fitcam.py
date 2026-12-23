"""Fit a pinhole camera to point pairs (build xyz -> photo px), then render the car from it over the photo.
usage: xvfb-run -a python3 fitcam.py RENDER_DIR CAR.glb PHOTO OUT.png PAIRS.json [scale]"""
import sys, json, math; sys.path.insert(0, sys.argv[1])
import numpy as np, render as R
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
car, photo, out, pairs = sys.argv[2:6]; sc = float(sys.argv[6]) if len(sys.argv) > 6 else 0.25
pp = json.load(open(pairs))
Xb = np.array([p[0] for p in pp], float); U = np.array([p[1] for p in pp], float)
G = np.stack([Xb[:, 0], Xb[:, 2], -Xb[:, 1]], 1)          # build -> glTF axes
ph = Image.open(photo).convert("RGB"); W, H = ph.size
def rot(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    f = np.array([cp * cy, sp, cp * sy])                     # forward
    up0 = np.array([0, 1, 0.]); s = np.cross(f, up0); s /= np.linalg.norm(s); u = np.cross(s, f)
    s2 = cr * s + sr * u; u2 = -sr * s + cr * u
    return s2, u2, f
def proj(q, X):
    e = q[:3]; s, u, f = rot(*q[3:6]); foc = q[6]
    d = X - e
    xc, yc, zc = d @ s, d @ u, d @ f
    return np.stack([W / 2 + foc * xc / zc, H / 2 - foc * yc / zc], 1)
def res(q): return (proj(q, G) - U).ravel()
c = G.mean(0)
best = None
for yaw0 in np.radians(np.arange(5, 61, 5)):
  for dist in (8, 12, 18, 25, 40):
    for fm in (1.0, 2.0, 4.0):
        # camera in front of the car (at -x), looking back along +x towards the nose, offset sideways
        if True:
         e = c + np.array([-dist * math.cos(yaw0), 0.3, -dist * math.sin(yaw0)])
         pass
        d = c - e; yaw = math.atan2(d[2], d[0]); pitch = math.atan2(d[1], math.hypot(d[0], d[2]))
        q = np.array([*e, yaw, pitch, 0.0, W * fm])
        lam = 1e-2
        for it in range(120):
            r = res(q); J = np.zeros((len(r), len(q)))
            for k in range(len(q)):
                dq = np.zeros(len(q)); dq[k] = 1e-5 * max(1.0, abs(q[k])); J[:, k] = (res(q + dq) - r) / dq[k]
            A_ = J.T @ J; g = J.T @ r
            step = np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-9), -g)
            if np.sum(res(q + step) ** 2) < np.sum(r ** 2): q = q + step; lam *= 0.5
            else: lam *= 5
        e2 = np.sqrt(np.mean(res(q) ** 2))
        if best is None or e2 < best[0]: best = (e2, q)
err, q = best
print("rms px", round(err, 2), "eye", np.round(q[:3], 2), "fov", round(math.degrees(2 * math.atan(H / 2 / q[6])), 2))
for p, r in zip(pp, proj(q, G)): print(p[2] if len(p) > 2 else "", np.round(p[1]), np.round(r))
# render from the fitted camera
w, h = int(W * sc), int(H * sc)
s, u, f = rot(*q[3:6]); e = q[:3]
V = np.eye(4); V[0, :3] = s; V[1, :3] = u; V[2, :3] = -f; V[:3, 3] = -V[:3, :3] @ e
fov = math.degrees(2 * math.atan(H / 2 / q[6]))
P = R.persp(fov, W / H, 0.1, 400)
parts = R.load_glb(car)[0]
im = R.render(parts, w, h, V, P, e, camlight=0.3)
sil = R.render(parts, w, h, V, P, e, flat=(0, 0, 0))
m = np.asarray(sil.convert("L")) < 128
edge = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
phs = ph.resize((w, h), Image.LANCZOS)
b = np.asarray(Image.blend(phs, im, 0.5)).copy(); b[edge] = (255, 0, 255)
o2 = np.asarray(phs).copy(); o2[edge] = (255, 0, 255)
for (x, y) in U * sc:
    o2[max(0, int(y) - 3):int(y) + 4, max(0, int(x) - 3):int(x) + 4] = (0, 255, 255)
O = Image.new("RGB", (w * 3, h)); O.paste(Image.fromarray(b), (0, 0)); O.paste(Image.fromarray(o2), (w, 0)); O.paste(im, (2 * w, 0))
O.save(out)
