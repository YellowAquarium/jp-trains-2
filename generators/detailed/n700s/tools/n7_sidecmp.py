"""Kamome N700S-8000 side photo (top) above the model rendered at the same scale (bottom), for the lower hull and skirt."""
import sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from render import load_glb, ortho_view
S=112.4; TIPX=1133; SILL=293; W,H=1210,480
photo=Image.open('/home/user/w/refs/side_722_8102.jpg').convert('RGB').crop((150,240,1360,720))
parts,_=load_glb(sys.argv[1])
x0,x1=(TIPX-W)/S,TIPX/S; z1=SILL/S+1.2; z0=(SILL-H)/S+1.2
im=ortho_view(parts,'side',W,H,x0,x1,z0,z1,bg=(235,238,242)).transpose(Image.FLIP_LEFT_RIGHT)
out=Image.new('RGB',(W,H*2)); out.paste(photo,(0,0)); out.paste(im,(0,H)); out.save(sys.argv[2])
