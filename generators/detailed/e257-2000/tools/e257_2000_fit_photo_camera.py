"""Fits the camera of the NA-13 three-quarter photo (refs/5546be03.png, 1024 x 768) by solvePnP, searching the focal
length. 3D points come from the generator (glTF axes: x back from the nose, y up, z to the car's left)."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, sys.argv[1]); import e257_2000_lowpoly as G
def face(z, u):          # point on the streamlined face at height z, u across (+ = car's right)
    D0, T0 = G.DPLAN["sl"]; W = G.oy(z)
    return (G.xf("sl", z) + G.plan_dx(D0, W, T0, abs(u)), z, -u)
pts = [((3.81, 2.72, 1.473), (525.5, 327)), ((3.81, 1.76, 1.473), (527, 426)),
       (face(1.69, 1.15), (152.5, 455)), (face(1.69, -1.15), (420, 460)),
       (face(1.07, 1.40), (127.5, 520)), (face(1.07, -1.40), (452.5, 525)),
       (face(2.45, 0.0), (290, 359)), (face(2.32, 0.0), (290, 376.5))]
O = np.array([p for p, _ in pts], np.float64); I = np.array([q for _, q in pts], np.float64)
best = None
for f in np.arange(400, 15000, 25):
    K = np.array([[f, 0, 512], [0, f, 384], [0, 0, 1]], float)
    ok, r, t = cv2.solvePnP(O, I, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
    pr, _ = cv2.projectPoints(O, r, t, K, None); e = np.sqrt(((pr[:, 0] - I) ** 2).sum(1)).mean()
    if best is None or e < best[0]: best = (e, f, r, t, pr[:, 0])
e, f, r, t, pr = best; print("err", round(e, 2), "f", f); print(np.round(pr - I, 1))
R, _ = cv2.Rodrigues(r); print("cam", (-R.T @ t.ravel()).round(2))
json.dump(dict(f=float(f), R=R.tolist(), t=t.ravel().tolist(), cx=512, cy=384),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "e257_2000_photo_camera.json"), "w"))
