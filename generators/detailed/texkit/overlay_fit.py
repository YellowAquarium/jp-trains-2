"""Fits a camera to a photo from matched points (car metres to photo pixels) and lays the photo half clear over the model."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
import render_tex as T
def tp(x): return 0.95 + 0.05 * np.clip(x / 1.43, 0, 1)
def gl(p): x, y, z = p; return np.array([x, z, -y * tp(x)])
def cam(q):
    eye = q[:3]; yaw, pitch, roll, lf = q[3:7]
    f = np.array([np.cos(pitch) * np.cos(yaw), np.sin(pitch), np.cos(pitch) * np.sin(yaw)]); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); u = np.cross(s, f)
    s, u = s * np.cos(roll) + u * np.sin(roll), u * np.cos(roll) - s * np.sin(roll)
    M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = s, u, -f; M[:3, 3] = -M[:3, :3] @ eye; return M, np.exp(lf), eye
def project(q, P, W, H):
    M, f, _ = cam(q); X = (M[:3, :3] @ P.T).T + M[:3, 3]
    return np.c_[W / 2 + f * X[:, 0] / -X[:, 2], H / 2 - f * X[:, 1] / -X[:, 2]]
def fit(pts, W, H, eye, tgt, f0, fixed=False):
    import cv2
    P = np.array([gl(p) for p, _ in pts]); q2 = np.array([p for _, p in pts], float); best = None
    for f in ([f0] if fixed else f0 * np.geomspace(0.3, 6, 25)):          # pose for each lens, then refine all together
        K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.0]])
        ok, r, t = cv2.solvePnP(P, q2, K, None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok: continue
        Rm = cv2.Rodrigues(r)[0]; e = -Rm.T @ t[:, 0]; fw, up = Rm[2], -Rm[1]
        s0 = np.cross(fw, [0, 1, 0]); s0 /= np.linalg.norm(s0); u0 = np.cross(s0, fw)
        q0 = np.r_[e, np.arctan2(fw[2], fw[0]), np.arcsin(fw[1]), np.arctan2(-(up @ s0), up @ u0), np.log(f)]
        g = (lambda q: (project(np.r_[q, np.log(f0)], P, W, H) - q2).ravel()) if fixed else (lambda q: (project(q, P, W, H) - q2).ravel())
        z = q0[:6] if fixed else q0
        try: o = least_squares(g, z, loss="soft_l1", f_scale=3, x_scale="jac", max_nfev=2000)
        except ValueError: continue
        if best is None or o.cost < best[0]: best = (o.cost, np.r_[o.x, np.log(f0)] if fixed else o.x)
    x = best[1]; e = np.linalg.norm(project(x, P, W, H) - q2, axis=1); print("fit error px: mean %.1f max %.1f" % (e.mean(), e.max()), e.round(1), "eye", x[:3].round(1), "f", round(np.exp(x[6]))); return x
def shot(parts, q, W, H, scale=1, **k):
    M, f, eye = cam(q); n, fa = 0.5, 300.0
    P = np.zeros((4, 4)); P[0, 0] = 2 * f / W; P[1, 1] = 2 * f / H; P[2, 2] = (fa + n) / (n - fa); P[2, 3] = 2 * fa * n / (n - fa); P[3, 2] = -1
    return T.render(parts, W * scale, H * scale, M, P, eye, **k)
