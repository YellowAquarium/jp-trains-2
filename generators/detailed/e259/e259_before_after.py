"""Your three-quarter photo beside the cab before and after the remodel, all from the photo's viewpoint (camera fitted
to the photo). Usage: python3 e259_before_after.py <previous glb dir> <new glb dir> <out png> [label before] [label after]"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import render as R
PREV, NEW, OUT = sys.argv[1:4]
LAB = sys.argv[4:6] if len(sys.argv) > 5 else ["Before", "After"]
REF = os.environ.get("E259_REFS", os.path.expanduser("~/e259/refs"))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
EYE, TGT, FOV = (-26.695, 7.516, -13.788), (28.498, -1.992, 7.544), 11.871
def lead_two(d):
    man = json.load(open(f"{d}/formation.json"))
    man = man["cars"] if isinstance(man, dict) else man
    parts = []; x = 0.0
    for e in man[:2]:
        x += e["gap"]; parts += R.place(R.load_glb(f"{d}/{e['file']}.glb")[0], dx=x, flip=e["flip"], carlen=e["length"]); x += e["length"]
    return parts
ph = Image.open(f"{REF}/photo_cab_threequarter.png").convert("RGB"); S = 2; W, H = ph.size
box = tuple(v * S for v in (330, 100, 760, 500))
tiles = [("Your photo", ph.resize((W * S, H * S)).crop(box))]
for t, d in ((LAB[0], PREV), (LAB[1], NEW)):
    tiles.append((t, R.three_quarter(lead_two(d), W=W * S, H=H * S, eye=EYE, tgt=TGT, fov=FOV, camlight=0.6).crop(box)))
tw = tiles[0][1].width
c = Image.new("RGB", (tw * 3 + 40, tiles[0][1].height + 50), "white"); dr = ImageDraw.Draw(c)
for i, (t, im) in enumerate(tiles):
    c.paste(im, (i * (tw + 20), 50)); dr.text((i * (tw + 20) + 8, 14), t, fill=(0, 0, 0), font=F)
c.save(OUT)
