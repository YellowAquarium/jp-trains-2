"""Solve the camera of a three-quarter view from known points (model metres, glTF axes: x along, y up, z = -y_model)."""
import numpy as np, cv2, json, sys
def G(x, y, z): return (x, z, -y)          # model (x along, y left, z up) -> glTF
pts = [  # (model point), (image px)
    (G(0.561, 1.015, 3.115), (635, 120)),     # left headlight
    (G(0.561, -1.015, 3.115), (1005, 150)),   # right headlight
    (G(0.356, 0.85, 1.275), (707.5, 562.5)),  # left lower lamp
    (G(0.316, 0.475, 1.93), (802.5, 400)),    # band top at the gangway door edge
    (G(0.316, 0.475, 1.58), (802.5, 485)),    # band bottom at the gangway door edge
    (G(1.03, 1.40, 2.85), (500, 188)),        # crew door front edge, top
    (G(1.03, 1.40, 1.08), (500, 540)),        # crew door front edge, bottom
    (G(1.89, 1.40, 2.80), (447.5, 202)),      # small window front edge, top
    (G(1.89, 1.40, 1.88), (447.5, 377)),      # small window front edge, bottom
    (G(2.20, 1.40, 2.80), (467, 205)),        # small window back edge, top
]
P = np.array([p for p, _ in pts], float); I = np.array([q for _, q in pts], float)
W, H = 1280, 720
best = None
for f in np.linspace(500, 2500, 201):
    K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]])
    ok, rv, tv = cv2.solvePnP(P, I, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
    if not ok: continue
    ok, rv, tv = cv2.solvePnP(P, I, K, None, rv, tv, True, flags=cv2.SOLVEPNP_ITERATIVE)
    pr, _ = cv2.projectPoints(P, rv, tv, K, None)
    e = np.sqrt(((pr[:, 0] - I) ** 2).sum(1))
    if best is None or e.mean() < best[0]: best = (e.mean(), f, rv, tv, e)
m, f, rv, tv, e = best
print("focal", round(f), "mean px error", round(m, 2), "per point", np.round(e, 1))
R, _ = cv2.Rodrigues(rv); C = (-R.T @ tv).ravel()
print("camera centre (glTF)", np.round(C, 3))
json.dump(dict(f=float(f), R=R.tolist(), t=tv.ravel().tolist(), W=W, H=H), open(sys.argv[1] if len(sys.argv) > 1 else "cam024.json", "w"))
