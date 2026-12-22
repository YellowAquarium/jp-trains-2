"""close-ups for QC. usage: xvfb-run -a python3 closeup.py GLB OUT.png tgt_x tgt_y tgt_z eye_x eye_y eye_z fov"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
c = R.load_glb(sys.argv[1])[0]
v = [float(a) for a in sys.argv[3:10]]
R.three_quarter(c, 900, 700, tgt=tuple(v[0:3]), eye=tuple(v[3:6]), fov=v[6], camlight=0.25).save(sys.argv[2])
