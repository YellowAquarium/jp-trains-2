"""Fits the camera of the three-quarter Commons photo of H028 (refs/h028_oblique.png) by solvePnP on 12 points
(headlights, front band corners and the side stripes at both ends of car 8), searching the focal length."""
import numpy as np, cv2, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import e233_3000_lowpoly as B
xf = B.xf
def pts(sg):
    S = 1.475 * sg
    return [((xf(3.37) + 0.044, 3.37, 0.97 * sg), (901, 248.5)), ((xf(3.37) + 0.044, 3.37, -0.97 * sg), (1173.5, 248.5)),
            ((xf(1.83), 1.83, 1.173 * sg), (876.5, 477.5)), ((xf(1.83), 1.83, -1.173 * sg), (1216, 477.5)),
            ((xf(1.44), 1.44, 1.17 * sg), (881, 531.5)), ((xf(1.44), 1.44, -1.17 * sg), (1211.5, 531)),
            ((0.5, 1.78, S), (819.3, 469.3)), ((0.5, 1.44, S), (820, 528.3)), ((0.5, 3.24, S), (819.3, 268.3)),
            ((19.9, 1.78, S), (546, 441.7)), ((19.9, 1.44, S), (546, 480)), ((19.9, 3.24, S), (546, 309.3))]
best = None
for sg in (1, -1):
    P = pts(sg); O = np.array([p for p, _ in P], float); I = np.array([q for _, q in P], float)
    for f in np.arange(500, 12000, 50):
        K = np.array([[f, 0, 720], [0, f, 406.5], [0, 0, 1]], float)
        ok, r, t = cv2.solvePnP(O, I, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
        pr, _ = cv2.projectPoints(O, r, t, K, None); e = np.sqrt(((pr[:, 0] - I) ** 2).sum(1)).mean()
        if best is None or e < best[0]: best = (e, f, r, t, pr[:, 0] - I, sg)
e, f, r, t, d, sg = best
print("err", round(e, 2), "f", f, "sign", sg); print(np.round(d, 1))
R, _ = cv2.Rodrigues(r); print("cam", (-R.T @ t.ravel()).round(2))
json.dump(dict(f=float(f), R=R.tolist(), t=t.ravel().tolist(), cx=720, cy=406.5), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "e233_6000_photo_camera.json"), "w"))
