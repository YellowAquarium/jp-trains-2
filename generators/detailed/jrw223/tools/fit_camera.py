"""fit a pinhole camera to landmarks. usage: fit_camera.py W H CAM_OUT.json  (points from stdin: X Y Z u v per line; X along, Y up, Z lateral (glTF))"""
import numpy as np, cv2, json, sys
W, H = int(sys.argv[1]), int(sys.argv[2])
rows = [list(map(float, l.split()[:5])) for l in sys.stdin if l.strip() and not l.startswith('#')]
P3 = np.array([r[:3] for r in rows]); P2 = np.array([r[3:5] for r in rows])
best = None
for fov in np.arange(float(__import__("os").environ.get("FOV0", 3)), float(__import__("os").environ.get("FOV1", 70)), 0.25):
    f = (H / 2) / np.tan(np.radians(fov) / 2); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]])
    try: ok, r, t = cv2.solvePnP(P3, P2, K, None, flags=cv2.SOLVEPNP_SQPNP)
    except cv2.error: ok, r, t = cv2.solvePnP(P3, P2, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
    if not ok: continue
    ok, r, t = cv2.solvePnP(P3, P2, K, None, r, t, True, flags=cv2.SOLVEPNP_ITERATIVE)
    pr, _ = cv2.projectPoints(P3, r, t, K, None); e = np.sqrt(((pr[:, 0] - P2) ** 2).sum(1)).mean()
    if best is None or e < best[0]: best = (e, fov, r, t, pr, K)
e, fov, r, t, pr, K = best; R, _ = cv2.Rodrigues(r)
eye = (-R.T @ t).ravel(); fwd = R.T @ np.array([0, 0, 1.]); up = -(R.T @ np.array([0, 1., 0]))
print("err px", round(e, 2), "fov", fov, "eye", eye.round(3), "fwd", fwd.round(3), "up", up.round(3))
print(np.c_[P2, pr[:, 0]].round(1))
json.dump(dict(fov=float(fov), eye=eye.tolist(), tgt=(eye + fwd * 15).tolist(), up=up.tolist(), W=W, H=H), open(sys.argv[3], 'w'))
