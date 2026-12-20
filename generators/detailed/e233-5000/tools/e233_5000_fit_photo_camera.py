"""Fits the camera of a three-quarter photo by solvePnP, searching the focal length.
usage: python3 e233_5000_fit_photo_camera.py POINTS.json OUT_CAMERA.json
POINTS.json: {"cx":..,"cy":.., optional "f" (focal length in px, from the photo's EXIF), "pts": [[[x back, height, u right-as-you-face], [photo px x, y]], ...]}"""
import sys, json, numpy as np, cv2
d = json.load(open(sys.argv[1])); pts = d["pts"]
O = np.array([p for p, _ in pts], np.float64); I = np.array([q for _, q in pts], np.float64)
best = None
for f in ([d["f"]] if "f" in d else np.arange(400, 20000, 25)):
    K = np.array([[f, 0, d["cx"]], [0, f, d["cy"]], [0, 0, 1]], float)
    if "eye_guess" in d:   # start from a rough camera position in front of the cab (avoids the mirror solution of near flat points)
        eye = np.array(d["eye_guess"], float); fw = -eye / np.linalg.norm(eye); up = np.array([0, 1.0, 0])
        s_ = np.cross(fw, up); s_ /= np.linalg.norm(s_); u_ = np.cross(s_, fw)
        R0 = np.array([s_, -u_, fw]); r0, _ = cv2.Rodrigues(R0); t0 = -R0 @ eye
        ok, r, t = cv2.solvePnP(O, I, K, None, r0, t0.reshape(3, 1), useExtrinsicGuess=True, flags=cv2.SOLVEPNP_ITERATIVE)
    else:
        ok, r, t = cv2.solvePnP(O, I, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
    pr, _ = cv2.projectPoints(O, r, t, K, None); e = np.sqrt(((pr[:, 0] - I) ** 2).sum(1)).mean()
    if best is None or e < best[0]: best = (e, f, r, t, pr[:, 0])
e, f, r, t, pr = best; print("mean err px", round(e, 2), "f", f); print(np.round(pr - I, 1))
R, _ = cv2.Rodrigues(r); print("cam", (-R.T @ t.ravel()).round(2))
json.dump(dict(f=float(f), cx=d["cx"], cy=d["cy"], R=R.tolist(), t=t.ravel().tolist(), err=float(e)), open(sys.argv[2], "w"))
