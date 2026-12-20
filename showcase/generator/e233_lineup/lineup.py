"""E233 depot line-up: six E233 cab cars nose-out on berths 26 to 31, recreated from the reference photo.
usage: python3 lineup.py MODELS_DIR OUT.png [W H SS] [camera json]
MODELS_DIR holds one folder per set (formation.json + car GLBs), as in each set's lowpoly_glb zip."""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene as S
from scene import box, strut, lin, part

S.MODELS = sys.argv[1]
OUT = sys.argv[2]
W, H, SS = (int(v) for v in (sys.argv[3:6] if len(sys.argv) > 5 else (1920, 1280, 3)))
CAM = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}

# left (nearest) to right, as in the photo
SETS = ["e233-8000", "e233-7000", "e233-6000", "e233-5000", "e233-3000", "e233-0"]
SP = CAM.get("spacing", 4.4)                     # track centres
STAG = CAM.get("stagger", [0, 0, 0, 0, 0, 0])    # nose set-back of each set along the track
FONT = os.path.join(HERE, "archivo-narrow-latin-500-normal.woff")   # Archivo Narrow Medium (OFL), stand-in for the board numerals
FIRST_BERTH = 26
X0, X1 = -60.0, 120.0
YB = -0.36


def glyph_tris(text, xface, yc, zc, h, aspect=1.0):
    """Text as thin boxes on a plane facing -X at x = xface, centred (yc, zc), cap height h.
    Built from the font's bitmap, one box per run of dark pixels in each row."""
    px = 96
    ft = ImageFont.truetype(FONT, int(px * 1.36))
    l, t, r, b = ft.getbbox(text)
    im = Image.new("L", (r - l + 4, b - t + 4), 0)
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, font=ft, fill=255)
    a = np.array(im) > 127
    ys = np.where(a.any(1))[0]
    a = a[ys.min():ys.max() + 1]
    xs = np.where(a.any(0))[0]
    a = a[:, xs.min():xs.max() + 1]
    rows, cols = a.shape
    m = h / rows                        # metres per pixel (vertical)
    mx = m * aspect
    T = []
    for i in range(rows):
        row = a[i]
        d = np.diff(np.r_[0, row.astype(int), 0])
        st, en = np.where(d == 1)[0], np.where(d == -1)[0]
        y1 = yc + h / 2 - i * m
        for s0, e0 in zip(st, en):
            za = zc + (s0 - cols / 2) * mx
            zb = zc + (e0 - cols / 2) * mx
            T.append(box(xface - 0.012, xface, y1 - m, y1, za, zb))
    return np.concatenate(T)


def track(zc, P):
    ytop = -0.175
    T = []
    sec = [(-2.35, YB), (-1.75, ytop), (1.75, ytop), (2.35, YB)]
    for i in range(3):
        (za, ya), (zb, yb2) = sec[i], sec[i + 1]
        for xa in np.arange(X0, X1, 20.0):
            xb = xa + 20
            T += [[[xa, ya, zc + za], [xb, ya, zc + za], [xb, yb2, zc + zb]], [[xa, ya, zc + za], [xb, yb2, zc + zb], [xa, yb2, zc + zb]]]
    P.append(part(T, lin((150, 146, 140)), kind=2))
    sl = [box(x - 0.11, x + 0.11, -0.2, -0.155, zc - 1.0, zc + 1.0) for x in np.arange(X0 + 0.3, X1, 0.62)]
    P.append(part(np.concatenate(sl), lin((128, 124, 118))))
    for s, zi in [(-1, zc - S.GAUGE_NARROW / 2), (1, zc + S.GAUGE_NARROW / 2)]:
        zo = zi + s * 0.065
        za, zb = sorted([zi, zo]); zm = (za + zb) / 2
        head, web, foot, top_ = [], [], [], []
        for xa in np.arange(X0, X1, 10.0):
            xb = xa + 10
            head.append(box(xa, xb, -0.05, -0.004, za, zb))
            top_.append(box(xa, xb, -0.004, 0.0, za + 0.008, zb - 0.008))
            web.append(box(xa, xb, -0.135, -0.05, zm - 0.008, zm + 0.008))
            foot.append(box(xa, xb, -0.153, -0.135, zm - 0.065, zm + 0.065))
        P.append(part(np.concatenate(head + web + foot), lin((104, 62, 44))))
        P.append(part(np.concatenate(top_), lin((160, 156, 150)), metal=0.6))


def scenery(ztracks, gx, board_tracks):
    P = []
    zmin, zmax = min(ztracks) - 3.0, max(ztracks) + 3.0
    # ground and ballast field
    P.append(part([[[-3000, YB - 0.02, -3000], [3000, YB - 0.02, 3000], [3000, YB - 0.02, -3000]],
                   [[-3000, YB - 0.02, -3000], [-3000, YB - 0.02, 3000], [3000, YB - 0.02, 3000]]], lin((128, 124, 116)), kind=2))
    P.append(part([[[X0, YB, zmin - 6], [X1, YB, zmax + 6], [X1, YB, zmin - 6]], [[X0, YB, zmin - 6], [X0, YB, zmax + 6], [X1, YB, zmax + 6]]],
                  lin((146, 142, 136)), kind=2))
    for z in ztracks:
        track(z, P)
    steel = lin((168, 170, 172)); dark = lin((66, 68, 70)); wire = lin((40, 40, 44))
    mast, poles, wires = [], [], []
    # gantry across the berths: two masts, a light truss beam and the berth number boards on top
    yh = CAM.get("beam_top", 7.5); yl = yh - 0.5
    for zc in (zmin, zmax):
        mast.append(box(gx - 0.15, gx + 0.15, YB, yh + 0.1, zc - 0.15, zc + 0.15))
    for dx in (-0.25, 0.25):
        for y in (yl, yh):
            mast.append(strut((gx + dx, y, zmin), (gx + dx, y, zmax), 0.07))
        n = int((zmax - zmin) / 0.9)
        zs = np.linspace(zmin, zmax, n + 1)
        for i in range(n):
            y0, y1 = (yl, yh) if i % 2 == 0 else (yh, yl)
            mast.append(strut((gx + dx, y0, zs[i]), (gx + dx, y1, zs[i + 1]), 0.035))
    boards, frames, digits = [], [], []
    for k, zc in board_tracks:
        bx = gx - 0.28
        mast.append(strut((bx + 0.03, yh, zc), (bx + 0.03, yh + 0.35, zc), 0.05))
        y0, y1 = yh + 0.35, yh + 1.15
        hw = 0.40
        boards.append(box(bx - 0.03, bx, y0, y1, zc - hw, zc + hw))
        f = 0.025      # dark frame round the face
        frames += [box(bx - 0.034, bx - 0.03, y0, y0 + f, zc - hw, zc + hw), box(bx - 0.034, bx - 0.03, y1 - f, y1, zc - hw, zc + hw),
                   box(bx - 0.034, bx - 0.03, y0, y1, zc - hw, zc - hw + f), box(bx - 0.034, bx - 0.03, y0, y1, zc + hw - f, zc + hw)]
        digits.append(glyph_tris(str(FIRST_BERTH + k), bx - 0.034, (y0 + y1) / 2, zc, 0.58))
        # catenary hangers and dark feeder poles rising above the beam between berths
        wires.append(strut((gx, yl, zc), (gx, 6.2, zc), 0.03))
        poles.append(box(gx + 0.6 - 0.11, gx + 0.6 + 0.11, yh, yh + 1.5, zc + SP / 2 - 0.11, zc + SP / 2 + 0.11))
    P.append(part(np.concatenate(mast), steel, metal=0.3))
    P.append(part(np.concatenate(poles), dark, metal=0.2))
    P.append(part(np.concatenate(boards), lin((196, 198, 198))))
    P.append(part(np.concatenate(frames + digits), lin((34, 36, 38))))
    # overhead wires along each track, plus higher feeders
    for z in ztracks:
        for xa in np.arange(X0, X1, 5.0):
            xb = xa + 5
            wires.append(strut((xa, 5.2, z + 0.15), (xb, 5.2, z + 0.15), 0.02))
            wires.append(strut((xa, 6.2, z + 0.15), (xb, 6.2, z + 0.15), 0.018))
            wires.append(strut((xa + 2.5, 5.2, z + 0.15), (xa + 2.5, 6.2, z + 0.15), 0.008))
    for z in (zmin - 1.0, zmin + 6.0, zmin + 14.0):
        for xa in np.arange(X0, X1, 5.0):
            wires.append(strut((xa, 9.0, z), (xa + 5, 9.0, z), 0.022))
    P.append(part(np.concatenate(wires), wire))
    # generic office building behind the far berths: concrete frame with dark glass bands
    ox0, ox1, oz0, oz1, floors, fh = (*CAM.get("office", [10.0, 40.0, 75.0, 95.0]), 4, 3.6)
    P.append(part(box(ox0, ox1, YB, floors * fh + 1.0, oz0, oz1), lin((214, 214, 210))))
    bands = []
    for i in range(floors):
        ya, yb2 = 1.3 + i * fh, 1.3 + i * fh + 1.8
        bands.append(box(ox0 - 0.05, ox0, ya, yb2, oz0 + 1.0, oz1 - 1.0))          # face toward the camera (-X)
        bands.append(box(ox0 + 1.0, ox1 - 1.0, ya, yb2, oz0 - 0.05, oz0))          # face toward the tracks (-Z)
    P.append(part(np.concatenate(bands), lin((58, 74, 88)), metal=0.5))
    P.append(part(box(ox0 + 4, ox0 + 12, floors * fh + 1.0, floors * fh + 3.4, oz0 + 4, oz0 + 10), lin((180, 180, 176))))
    return P


def build():
    parts = []
    for k, name in enumerate(SETS):
        tp, _ = S.train(name, ncars=2, reverse=True)
        parts += S.move(tp, dx=STAG[k], dz=k * SP)
    ztr = [k * SP for k in range(-4, 10)]
    gx = CAM.get("gantry_x", 27.7)
    # fitted to the photo: the board gantry stands well behind the noses, so from this angle board 26
    # lines up over the nearest set although it sits two tracks further over
    b0 = CAM.get("board_track0", 2)
    parts += scenery(ztr, gx, [(k, (k + b0) * SP) for k in range(7)])
    return parts


if __name__ == "__main__":
    parts = build()
    eye = CAM.get("eye", [-14.7, 1.13, -7.7])
    yaw, pitch, fov = CAM.get("yaw", 0.876), CAM.get("pitch", 0.076), CAM.get("fov", 30.5)
    f = np.array([math.cos(pitch) * math.sin(yaw), math.sin(pitch), math.cos(pitch) * math.cos(yaw)])
    tgt = list(np.array(eye) + f * 20)
    S.render(parts, eye, tgt, fov, W, H, SS, [[-20, -1, -25], [70, 12, 40]], OUT,
             L=CAM.get("L", (0.35, 0.55, -0.75)), sunS=CAM.get("sunS", 8192), skyS=CAM.get("skyS", 3072),
             amb=CAM.get("amb", 1.25), sun=CAM.get("sun", 1.4), exposure=CAM.get("exp", 1.0),
             sky=((190, 196, 204), (236, 236, 234), 1.05))
