import json, numpy as np
def load(path):
    c = json.load(open(path)); W, H = c['W'], c['H']
    f = (H / 2) / np.tan(np.radians(c['fov']) / 2); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.]])
    eye = np.array(c['eye']); fwd = np.array(c['tgt']) - eye; fwd /= np.linalg.norm(fwd); up = np.array(c['up'])
    yc = -up; xc = np.cross(yc, fwd); xc /= np.linalg.norm(xc); yc = np.cross(fwd, xc)
    R = np.stack([xc, yc, fwd]); t = -R @ eye
    def pr(P):
        P = np.atleast_2d(P); q = (K @ ((R @ P.T).T + t).T); return (q[:2] / q[2]).T
    return pr
