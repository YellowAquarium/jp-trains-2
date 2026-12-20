"""Software rasteriser (numba) with deferred shading, sun shadow map and sky-visibility maps."""
import math
import numpy as np
from numba import njit, prange


def look_at(eye, tgt, up=(0, 1, 0)):
    eye, tgt, up = (np.array(v, float) for v in (eye, tgt, up))
    f = tgt - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    M = np.eye(4); M[0, :3] = s; M[1, :3] = u; M[2, :3] = -f
    M[:3, 3] = -M[:3, :3] @ eye
    return M


def persp(fov, aspect, n, f):
    t = 1 / math.tan(math.radians(fov) / 2)
    M = np.zeros((4, 4)); M[0, 0] = t / aspect; M[1, 1] = t
    M[2, 2] = (f + n) / (n - f); M[2, 3] = 2 * f * n / (n - f); M[3, 2] = -1
    return M


def ortho(l, r, b, t, n, f):
    M = np.eye(4); M[0, 0] = 2 / (r - l); M[1, 1] = 2 / (t - b); M[2, 2] = -2 / (f - n)
    M[0, 3] = -(r + l) / (r - l); M[1, 3] = -(t + b) / (t - b); M[2, 3] = -(f + n) / (f - n)
    return M


def clip_near(P, near_w):
    """P: (N,3,4) clip coords. Returns triangles with w >= near_w, splitting those that cross. Also index map."""
    w = P[:, :, 3]
    inside = w >= near_w
    cnt = inside.sum(1)
    keep = np.where(cnt == 3)[0]
    out = [P[keep]]; idx = [keep]
    for t in np.where((cnt == 1) | (cnt == 2))[0]:
        poly = []
        V = P[t]
        for i in range(3):
            a, b = V[i], V[(i + 1) % 3]
            ia, ib = a[3] >= near_w, b[3] >= near_w
            if ia: poly.append(a)
            if ia != ib:
                s = (near_w - a[3]) / (b[3] - a[3])
                poly.append(a + s * (b - a))
        for k in range(1, len(poly) - 1):
            out.append(np.array([[poly[0], poly[k], poly[k + 1]]])); idx.append(np.array([t]))
    return np.concatenate(out), np.concatenate(idx)


def project(V, M, W, H, near_w=None):
    """V: (N,3,3) world tris. Returns screen x,y (N,3), q (N,3) and kept triangle index."""
    N = V.shape[0]
    P = np.concatenate([V, np.ones((N, 3, 1))], 2) @ M.T
    if near_w is not None:
        P, idx = clip_near(P, near_w)
        q = 1.0 / P[:, :, 3]
        nd = P[:, :, :3] * q[:, :, None]
    else:
        idx = np.arange(N)
        nd = P[:, :, :3]
        q = -nd[:, :, 2]
    sx = (nd[:, :, 0] * 0.5 + 0.5) * W
    sy = (0.5 - nd[:, :, 1] * 0.5) * H
    return np.ascontiguousarray(sx), np.ascontiguousarray(sy), np.ascontiguousarray(q), idx


@njit(cache=True)
def raster(sx, sy, sq, ids, W, H, qbuf, idbuf):
    n = sx.shape[0]
    for t in range(n):
        x0, x1, x2 = sx[t, 0], sx[t, 1], sx[t, 2]
        y0, y1, y2 = sy[t, 0], sy[t, 1], sy[t, 2]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if area == 0.0 or not (area == area):
            continue
        minx = max(int(math.floor(min(x0, min(x1, x2)))), 0)
        maxx = min(int(math.ceil(max(x0, max(x1, x2)))), W - 1)
        miny = max(int(math.floor(min(y0, min(y1, y2)))), 0)
        maxy = min(int(math.ceil(max(y0, max(y1, y2)))), H - 1)
        if minx > maxx or miny > maxy:
            continue
        ia = 1.0 / area
        q0, q1, q2 = sq[t, 0], sq[t, 1], sq[t, 2]
        tid = ids[t]
        for py in range(miny, maxy + 1):
            cy = py + 0.5
            for px in range(minx, maxx + 1):
                cx = px + 0.5
                w0 = ((x1 - cx) * (y2 - cy) - (x2 - cx) * (y1 - cy)) * ia
                if w0 < 0: continue
                w1 = ((x2 - cx) * (y0 - cy) - (x0 - cx) * (y2 - cy)) * ia
                if w1 < 0: continue
                w2 = 1.0 - w0 - w1
                if w2 < 0: continue
                q = w0 * q0 + w1 * q1 + w2 * q2
                if q > qbuf[py, px]:
                    qbuf[py, px] = q
                    idbuf[py, px] = tid


@njit(cache=True)
def raster_glass(sx, sy, sq, rgba, W, H, qbuf, col):
    """Blend triangles (already sorted far to near) over col where in front of opaque depth."""
    n = sx.shape[0]
    for t in range(n):
        x0, x1, x2 = sx[t, 0], sx[t, 1], sx[t, 2]
        y0, y1, y2 = sy[t, 0], sy[t, 1], sy[t, 2]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if area == 0.0 or not (area == area):
            continue
        minx = max(int(math.floor(min(x0, min(x1, x2)))), 0)
        maxx = min(int(math.ceil(max(x0, max(x1, x2)))), W - 1)
        miny = max(int(math.floor(min(y0, min(y1, y2)))), 0)
        maxy = min(int(math.ceil(max(y0, max(y1, y2)))), H - 1)
        if minx > maxx or miny > maxy:
            continue
        ia = 1.0 / area
        q0, q1, q2 = sq[t, 0], sq[t, 1], sq[t, 2]
        a = rgba[t, 3]
        for py in range(miny, maxy + 1):
            cy = py + 0.5
            for px in range(minx, maxx + 1):
                cx = px + 0.5
                w0 = ((x1 - cx) * (y2 - cy) - (x2 - cx) * (y1 - cy)) * ia
                if w0 < 0: continue
                w1 = ((x2 - cx) * (y0 - cy) - (x0 - cx) * (y2 - cy)) * ia
                if w1 < 0: continue
                w2 = 1.0 - w0 - w1
                if w2 < 0: continue
                q = w0 * q0 + w1 * q1 + w2 * q2
                if q > qbuf[py, px]:
                    for c in range(3):
                        col[py, px, c] = col[py, px, c] * (1 - a) + rgba[t, c] * a


@njit(cache=True)
def _lookup(M, S, qmap, x, y, z, bias, pcf):
    px = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z + M[0, 3]
    py = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z + M[1, 3]
    pz = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z + M[2, 3]
    u = (px * 0.5 + 0.5) * S
    v = (0.5 - py * 0.5) * S
    q = -pz
    iu = int(u); iv = int(v)
    tot = 0.0; cnt = 0.0
    for dy in range(-pcf, pcf + 1):
        for dx in range(-pcf, pcf + 1):
            uu = iu + dx; vv = iv + dy
            cnt += 1.0
            if uu < 0 or vv < 0 or uu >= S or vv >= S:
                tot += 1.0
                continue
            if q + bias >= qmap[vv, uu]:
                tot += 1.0
    return tot / cnt


@njit(parallel=True, cache=True)
def shade(qbuf, idbuf, Vinv, p00, p11, W, H, tri_n, tri_c, tri_kind, tri_metal,
          sunM, sunS, sunq, sun_bias, L, sun_col, skyMs, skyS, skyqs, sky_bias, amb_col,
          eye, sky_top, sky_hor, fog_col, fog_dist, out):
    K = skyMs.shape[0]
    for py in prange(H):
        for px in range(W):
            q = qbuf[py, px]
            xn = (px + 0.5) / W * 2 - 1
            yn = 1 - (py + 0.5) / H * 2
            # view ray
            vx = xn / p00; vy = yn / p11; vz = -1.0
            dx = Vinv[0, 0] * vx + Vinv[0, 1] * vy + Vinv[0, 2] * vz
            dy = Vinv[1, 0] * vx + Vinv[1, 1] * vy + Vinv[1, 2] * vz
            dz = Vinv[2, 0] * vx + Vinv[2, 1] * vy + Vinv[2, 2] * vz
            dl = math.sqrt(dx * dx + dy * dy + dz * dz)
            dx /= dl; dy /= dl; dz /= dl
            hy = max(dy, 0.0)
            tsky = hy ** 0.55
            skyr = sky_hor[0] * (1 - tsky) + sky_top[0] * tsky
            skyg = sky_hor[1] * (1 - tsky) + sky_top[1] * tsky
            skyb = sky_hor[2] * (1 - tsky) + sky_top[2] * tsky
            if q <= 0:
                out[py, px, 0] = skyr; out[py, px, 1] = skyg; out[py, px, 2] = skyb
                continue
            zv = -1.0 / q
            xv = xn * (-zv) / p00; yv = yn * (-zv) / p11
            wx = Vinv[0, 0] * xv + Vinv[0, 1] * yv + Vinv[0, 2] * zv + Vinv[0, 3]
            wy = Vinv[1, 0] * xv + Vinv[1, 1] * yv + Vinv[1, 2] * zv + Vinv[1, 3]
            wz = Vinv[2, 0] * xv + Vinv[2, 1] * yv + Vinv[2, 2] * zv + Vinv[2, 3]
            t = idbuf[py, px]
            nx, ny, nz = tri_n[t, 0], tri_n[t, 1], tri_n[t, 2]
            if nx * dx + ny * dy + nz * dz > 0:
                nx = -nx; ny = -ny; nz = -nz
            kind = tri_kind[t]
            cr, cg, cb = tri_c[t, 0], tri_c[t, 1], tri_c[t, 2]
            if kind == 1:  # emissive
                r, g, b = cr, cg, cb
            else:
                if kind == 2:  # ballast noise
                    ix = int(math.floor(wx / 0.04 + 0.37 * math.sin(wz * 7.1))); iz = int(math.floor(wz / 0.04 + 0.37 * math.sin(wx * 6.3)))
                    h = (ix * 73856093) ^ (iz * 19349663)
                    h = (h ^ (h >> 13)) * 1274126177
                    h = h ^ (h >> 16)
                    f1 = ((h & 1023) / 1023.0)
                    f2 = (((h >> 10) & 1023) / 1023.0)
                    m = 0.72 + 0.5 * f1
                    cr = cr * m * (0.92 + 0.16 * f2); cg = cg * m; cb = cb * m * (1.06 - 0.12 * f2)
                    # occasional rust-brown stones
                    if f2 > 0.85:
                        cr *= 1.25; cb *= 0.8
                ndl = nx * L[0] + ny * L[1] + nz * L[2]
                sh = 0.0
                if ndl > 0:
                    sh = _lookup(sunM, sunS, sunq, wx + nx * 0.03, wy + ny * 0.03, wz + nz * 0.03, sun_bias, 1)
                vis = 0.0
                for k in range(K):
                    vis += _lookup(skyMs[k], skyS, skyqs[k], wx + nx * 0.05, wy + ny * 0.05, wz + nz * 0.05, sky_bias, 0)
                vis /= K
                skyw = 0.6 + 0.4 * ny  # facing up sees more sky
                gb = 0.35 * (1 - ny)   # ground bounce for faces looking down / sideways
                ar = amb_col[0] * (skyw * vis + gb * 0.45)
                ag = amb_col[1] * (skyw * vis + gb * 0.42)
                ab = amb_col[2] * (skyw * vis + gb * 0.38)
                dd = max(ndl, 0.0) * sh
                r = cr * (ar + sun_col[0] * dd)
                g = cg * (ag + sun_col[1] * dd)
                b = cb * (ab + sun_col[2] * dd)
                mt = tri_metal[t]
                if mt > 0 and sh > 0:
                    hx = L[0] - dx; hy2 = L[1] - dy; hz = L[2] - dz
                    hl = math.sqrt(hx * hx + hy2 * hy2 + hz * hz)
                    sp = max((nx * hx + ny * hy2 + nz * hz) / hl, 0.0) ** 40 * mt * sh * 0.6
                    r += sp; g += sp; b += sp
                # sky reflection on glossy (metal) surfaces facing sideways
                if mt > 0:
                    rd = dx - 2 * (dx * nx + dy * ny + dz * nz) * nx
                    ry = dy - 2 * (dx * nx + dy * ny + dz * nz) * ny
                    fr = 0.08 * mt * max(ry, 0.0) * vis
                    r += fr * sky_top[0]; g += fr * sky_top[1]; b += fr * sky_top[2]
            dist = math.sqrt((wx - eye[0]) ** 2 + (wy - eye[1]) ** 2 + (wz - eye[2]) ** 2)
            fg = 1 - math.exp(-dist / fog_dist)
            out[py, px, 0] = r * (1 - fg) + fog_col[0] * fg
            out[py, px, 1] = g * (1 - fg) + fog_col[1] * fg
            out[py, px, 2] = b * (1 - fg) + fog_col[2] * fg


def depth_map(V, M, S):
    sx, sy, q, idx = project(V, M, S, S)
    qbuf = np.full((S, S), -1e30, np.float32)
    idb = np.zeros((S, S), np.int32)
    raster(sx, sy, q.astype(np.float64), idx.astype(np.int32), S, S, qbuf, idb)
    return qbuf


def light_matrix(Ldir, bbmin, bbmax):
    Ldir = np.asarray(Ldir, float); Ldir /= np.linalg.norm(Ldir)
    c = (bbmin + bbmax) / 2
    up = (0, 1, 0) if abs(Ldir[1]) < 0.95 else (1, 0, 0)
    Vm = look_at(c + Ldir * 1000, c, up)
    corners = np.array([[x, y, z, 1] for x in (bbmin[0], bbmax[0]) for y in (bbmin[1], bbmax[1]) for z in (bbmin[2], bbmax[2])])
    cv = corners @ Vm.T
    lo = cv.min(0); hi = cv.max(0)
    P = ortho(lo[0], hi[0], lo[1], hi[1], -hi[2] - 1, -lo[2] + 1)
    return P @ Vm
