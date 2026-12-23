"""Lays the Tomix POINT 2 three-quarter drawing of the 223-0 cab over a render from the camera that
fit_camera_tomix.py fitted to it. usage: xvfb-run -a python3 overlay_tomix_3q.py RENDER_DIR CAR.glb OUT.png DRAWING CAM.json [x0,y0,x1,y1]"""
import sys, json; sys.path.insert(0, sys.argv[1])
import render as R
from PIL import Image, ImageChops
cam=json.load(open(sys.argv[5]))
glb,out=sys.argv[2],sys.argv[3]; crop=sys.argv[6] if len(sys.argv)>6 else None
c=R.load_glb(glb)[0]
S=3; W,H=578*S,400*S
im=R.three_quarter(c,W,H,tgt=tuple(cam['tgt']),eye=tuple(cam['eye']),fov=cam['fov'],camlight=0.3).convert('RGB')
ph=Image.open(sys.argv[4]).convert('RGB').resize((W,H),Image.LANCZOS)
# edges of drawing as dark lines over the render
g=ph.convert('L'); import numpy as np
a=np.asarray(g).astype(float); m=(a<110)
ov=np.asarray(im).copy(); ov[m]=(220,30,30)
bl=Image.blend(im,ph,0.5)
res=Image.new('RGB',(W*2,H)); res.paste(Image.fromarray(ov),(0,0)); res.paste(bl,(W,0))
if crop:
    x0,y0,x1,y1=[int(v)*S for v in crop.split(',')]
    a1=Image.fromarray(ov).crop((x0,y0,x1,y1)); a2=bl.crop((x0,y0,x1,y1))
    res=Image.new('RGB',(a1.width*2,a1.height)); res.paste(a1,(0,0)); res.paste(a2,(a1.width,0))
res.save(out)
