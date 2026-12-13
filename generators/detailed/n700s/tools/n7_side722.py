"""Side overlay on the Kamome N700S-8000 photo (same nose as the J set), taken square on from across the tracks.
Scale from the two doors behind the nose (1.05 m apart, 118 px) and the door sill at 1.20 m."""
import sys; sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from render import load_glb, ortho_view
S = 112.4; TIPX = 1133; SILL = 293
TOP = [(250,50),(350,56.7),(450,68),(550,86.7),(650,120),(716.7,150),(783.3,180),(850,194.7),(916.7,206.7),(983.3,226.7),(1050,253.3),(1096.7,276.7),(1123.3,300),(1133.3,326.7)]
BOT = [(1130,340),(1116.7,353.3),(1083.3,373.3),(1016.7,396.7),(916.7,413.3),(783.3,423.3),(683.3,421.3),(516.7,416.7),(383.3,413.3),(250,410)]
def run(glb, out, label='after'):
    W, H = 1210, 480
    photo = Image.open('/home/user/w/refs/side_722_8102.jpg').convert('RGB').crop((150, 240, 1360, 720))
    pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(TOP + BOT, fill=255); pm = np.asarray(pm) > 0
    parts, n = load_glb(glb)
    parts = [p for p in parts if p['name'] not in ('wheel', 'bogie', 'rubber')]   # running gear sits in shadow under the skirt
    x0, x1 = (TIPX - W) / S, TIPX / S
    z1 = (SILL - 0) / S + 1.20; z0 = (SILL - H) / S + 1.20
    sil = ortho_view(parts, 'side', W, H, x0, x1, z0, z1, flat=(1, 1, 1), bg=(0, 0, 0))
    sil = np.asarray(sil.convert('L'))[:, ::-1] > 127   # side view shows +x to the right; the photo has the nose on the right
    # the renderer's x axis: ortho side view spans world x from -x1..-x0? keep generic by mirroring
    R = np.zeros_like(pm); R[:, 250:] = True
    A_, B_ = sil & R, pm & R
    iou = (A_ & B_).sum() / (A_ | B_).sum()
    a = (np.asarray(photo) * 0.7).astype(np.uint8)
    def edge(m): return m & ~(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0)
    g = np.asarray(Image.fromarray((edge(pm) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    r = np.asarray(Image.fromarray((edge(sil) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    a[g] = (40, 230, 60); a[r] = (255, 40, 40)
    a[:, 248:251] = (255, 255, 0)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.text((10, 450), f'{label}: red = model, green = photo outline, {iou*100:.1f}% in common right of the yellow line', fill=(255, 255, 255))
    im.save(out)
    return iou
if __name__ == '__main__':
    print(round(run(sys.argv[1], sys.argv[2]) * 100, 1))
