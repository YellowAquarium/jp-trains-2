"""Fits a pinhole camera to the Tomix POINT 2 drawing (578 x 400 px) from cab landmarks: through door, display,
windscreen corners, crew door and the first side door. usage: python3 fit_camera_tomix.py CAM_OUT.json"""
import numpy as np, cv2, json, sys
W,H=578,400
P3=np.array([(1.05,2.95,1.475),(1.59,2.95,1.475),(2.35,2.95,1.475),(2.35,1.165,1.475),(3.65,2.95,1.475),(0.433,3.06,-0.37),(0.433,3.06,0.37),(0.44,3.36,-0.32),(0.44,3.36,0.32),(0.35,1.91,-0.43),(0.35,1.91,0.43)],float)
P2=np.array([(206.7,148.3),(220,148.3),(238.3,150),(238.3,271.7),(268.3,150.7),(77.3,145),(118.3,145),(80,123.3),(116.7,123.3),(73.3,225),(121.7,225)],float)
best=None
for fov in np.arange(3,60,0.25):
    f=(H/2)/np.tan(np.radians(fov)/2); K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1]])
    # opencv: y down. our world Y up -> flip handled by camera rotation
    ok,r,t=cv2.solvePnP(P3,P2,K,None,flags=cv2.SOLVEPNP_ITERATIVE)
    if not ok: continue
    pr,_=cv2.projectPoints(P3,r,t,K,None); e=np.sqrt(((pr[:,0]-P2)**2).sum(1)).mean()
    if best is None or e<best[0]: best=(e,fov,r,t,pr)
e,fov,r,t,pr=best; R,_=cv2.Rodrigues(r)
eye=(-R.T@t).ravel(); fwd=R.T@np.array([0,0,1.]); up=-(R.T@np.array([0,1.,0]))
print("err px",round(e,2),"fov",fov,"eye",eye.round(3),"fwd",fwd.round(3),"up",up.round(3))
print(np.c_[P2,pr[:,0]].round(1))
json.dump(dict(fov=float(fov),eye=eye.tolist(),tgt=(eye+fwd*15).tolist(),up=up.tolist()),open(sys.argv[1],'w'))
