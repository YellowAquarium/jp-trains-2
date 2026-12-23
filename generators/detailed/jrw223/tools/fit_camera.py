"""pinhole + radial distortion (k1) fit. usage: fit_camera.py W H OUT.json < points (X Y Z u v); prints per-point residuals.
Writes the camera and k1; the overlay tool undistorts the photo with k1 before blending."""
import numpy as np, cv2, json, sys, os
W, H = int(sys.argv[1]), int(sys.argv[2])
rows = [list(map(float, l.split()[:5])) for l in sys.stdin if l.strip() and not l.startswith('#')]
P3 = np.array([r[:3] for r in rows]); P2 = np.array([r[3:5] for r in rows])
best = None
ks = [float(k) for k in os.environ.get("KS", "-0.3,-0.2,-0.15,-0.1,-0.05,0,0.05,0.1").split(",")]
for fov in np.arange(float(os.environ.get("FOV0", 5)), float(os.environ.get("FOV1", 60)), 0.5):
    f = (H / 2) / np.tan(np.radians(fov) / 2); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]])
    for k1 in ks:
        D = np.array([k1, 0, 0, 0], float)
        try: ok, r, t = cv2.solvePnP(P3, P2, K, D, flags=cv2.SOLVEPNP_SQPNP)
        except cv2.error: ok, r, t = cv2.solvePnP(P3, P2, K, D, flags=cv2.SOLVEPNP_ITERATIVE)
        if not ok: continue
        ok, r, t = cv2.solvePnP(P3, P2, K, D, r, t, True, flags=cv2.SOLVEPNP_ITERATIVE)
        pr, _ = cv2.projectPoints(P3, r, t, K, D); e = np.sqrt(((pr[:, 0] - P2) ** 2).sum(1))
        if best is None or e.mean() < best[0]: best = (e.mean(), fov, k1, r, t, pr, K, e)
e, fov, k1, r, t, pr, K, ee = best; R, _ = cv2.Rodrigues(r)
eye = (-R.T @ t).ravel(); fwd = R.T @ np.array([0, 0, 1.]); up = -(R.T @ np.array([0, 1., 0]))
print("mean err px", round(e, 2), "max", round(ee.max(), 1), "fov", fov, "k1", k1, "eye", eye.round(2), "fwd", fwd.round(3))
for a, b, c in zip(P2, pr[:, 0], ee): print(np.round(a, 1), np.round(b, 1), round(c, 1))
json.dump(dict(fov=float(fov), k1=float(k1), eye=eye.tolist(), tgt=(eye + fwd * 15).tolist(), up=up.tolist(), W=W, H=H), open(sys.argv[3], 'w'))
