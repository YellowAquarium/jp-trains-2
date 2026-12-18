"""Fits the camera of the three-quarter photo (refs/photo_three_quarter.png) by solvePnP, searching the focal length."""
import numpy as np, cv2, json, os
pts = [  # render coords (x back, height, u right-as-you-face) -> photo px
 ((-0.006,1.645,-0.905),(110.0,241.7)), ((-0.006,1.645,0.905),(242.7,242.7)),
 ((0.0,1.82,-1.30),(85,230.7)), ((0.0,1.82,1.30),(269.3,231.7)),
 ((0.005,1.47,-1.30),(85,255)), ((0.005,1.47,1.30),(269.3,256)),
 ((-0.035,1.14,-1.40),(77.3,280)), ((-0.035,1.14,1.40),(280,281.7)),
 ((19.9,1.47,1.385),(375,233.6)), ((19.9,1.82,1.385),(375,216)),
]
O = np.array([p for p,_ in pts],np.float64); I = np.array([q for _,q in pts],np.float64)
best=None
for f in np.arange(400,6000,25):
    K=np.array([[f,0,292],[0,f,194.5],[0,0,1]],float)
    ok,r,t=cv2.solvePnP(O,I,K,None,flags=cv2.SOLVEPNP_ITERATIVE)
    pr,_=cv2.projectPoints(O,r,t,K,None); e=np.sqrt(((pr[:,0]-I)**2).sum(1)).mean()
    if best is None or e<best[0]: best=(e,f,r,t,pr[:,0])
e,f,r,t,pr=best; print('err',e,'f',f); print(np.round(pr-I,1))
R,_=cv2.Rodrigues(r); cam=-R.T@t.ravel(); print('cam',cam.round(2))
json.dump(dict(f=float(f),R=R.tolist(),t=t.ravel().tolist()),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'e233_2000_photo_camera.json'),'w'))
