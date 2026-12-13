"""Fit a pinhole camera to a reference photo from landmarks, then render the model's silhouette from that camera.
World coordinates are the glTF ones (Y-up): model (x, y, z) -> (x, z, -y).
Camera: eye E, yaw/pitch/roll in degrees, focal length f in pixels, principal point (cx, cy) fixed."""
import sys, math
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from render import render, load_glb, place

def gl(p): return np.array([p[0], p[2], -p[1]], float)

def rot(yaw, pitch, roll):
    y, p, r = np.radians([yaw, pitch, roll])
    Ry = np.array([[math.cos(y), 0, -math.sin(y)], [0, 1, 0], [math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), math.sin(p)], [0, -math.sin(p), math.cos(p)]])
    Rz = np.array([[math.cos(r), math.sin(r), 0], [-math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return Rz @ Rx @ Ry

def project(q, X, cx, cy):
    E = q[:3]; R = rot(*q[3:6]); f = q[6]
    c = (R @ (np.asarray(X) - E).T).T
    return np.c_[cx + f * c[:, 0] / -c[:, 2], cy - f * c[:, 1] / -c[:, 2]]

def initial(eye, tgt, f):
    """yaw/pitch from a look-at."""
    d = np.asarray(tgt, float) - np.asarray(eye, float); d /= np.linalg.norm(d)
    # camera looks along -Z of its frame; with R = Rx Ry, forward(-Z) in world = R^T (0,0,-1)
    yaw = math.degrees(math.atan2(-d[0], -d[2]))
    pitch = math.degrees(math.asin(d[1]))
    q = np.r_[eye, yaw, -pitch, 0.0, f]
    # check sign of pitch numerically
    best = None
    for pv in (pitch, -pitch):
        for yv in (yaw, yaw + 180, -yaw, 180 - yaw):
            qq = np.r_[eye, yv, pv, 0.0, f]
            R = rot(*qq[3:6]); fwd = R.T @ np.array([0, 0, -1.0])
            e = np.linalg.norm(fwd - d)
            if best is None or e < best[0]: best = (e, qq)
    return best[1]

def fit(q0, X, uv, cx, cy, free=(0, 1, 2, 3, 4, 5, 6), iters=200):
    q = np.array(q0, float); lam = 1e-2
    X = np.array([gl(p) for p in X]); uv = np.asarray(uv, float)
    def res(q):
        a, b = (q[7], q[8]) if len(q) > 7 else (cx, cy)
        return (project(q, X, a, b) - uv).ravel()
    r = res(q); err = r @ r
    for _ in range(iters):
        J = np.zeros((len(r), len(free)))
        for k, i in enumerate(free):
            h = 1e-4 * max(1.0, abs(q[i])); dq = q.copy(); dq[i] += h
            J[:, k] = (res(dq) - r) / h
        A_ = J.T @ J; g = J.T @ r
        while True:
            step = np.linalg.solve(A_ + lam * np.diag(np.diag(A_) + 1e-9), -g)
            qn = q.copy(); qn[list(free)] += step
            rn = res(qn); en = rn @ rn
            if en < err: q, r, err = qn, rn, en; lam = max(lam / 3, 1e-9); break
            lam *= 4
            if lam > 1e9: break
        if lam > 1e9 or np.linalg.norm(step) < 1e-9: break
    return q, math.sqrt(err / len(uv))

def gl_matrices(q, W, H, cx, cy, near=0.5, far=2000.0):
    E = q[:3]; R = rot(*q[3:6]); f = q[6]
    V = np.eye(4); V[:3, :3] = R; V[:3, 3] = -R @ E
    P = np.zeros((4, 4))
    P[0, 0] = 2 * f / W; P[0, 2] = -(2 * cx / W - 1)
    P[1, 1] = 2 * f / H; P[1, 2] = -(1 - 2 * cy / H)
    P[2, 2] = (far + near) / (near - far); P[2, 3] = 2 * far * near / (near - far); P[3, 2] = -1
    return V, P

def silhouette(parts, q, W, H, cx, cy, ss=1):
    V, P = gl_matrices(q, W, H, cx, cy)
    img = render(parts, W, H, V, P, q[:3], bg=(0, 0, 0), ss=ss, flat=(1, 1, 1), skip_glass=False)
    return np.asarray(img.convert('L')) > 127

def shaded(parts, q, W, H, cx, cy, bg=(0.93, 0.94, 0.96)):
    V, P = gl_matrices(q, W, H, cx, cy)
    return render(parts, W, H, V, P, q[:3], bg=bg, ss=2)
