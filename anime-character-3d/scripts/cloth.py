"""Cloth for a 3D character: the designed shape is the shape at rest, every fabric swings in its own way, threads keep their length, the body pushes the cloth out.
    import cloth
    coat  = cloth.Net(points, rows, cols, "wool coat", free)          points (rows*cols, 3) in the space of the body, row 0 = seam; free 0 (held) .. 1 (loose edge)
    coat.outside = [cloth.ellipses(z, cx, cy, rx, ry, gap=.15)]        what the cloth may not enter; any function points -> points works
    tail  = cloth.Chain(nodes, free)                                   hair: nodes from the root to the tip
    res   = cloth.simulate({"coat": coat, "tail": tail}, frames, root, wind, sewn=[("left", ids, "right", ids)])
    res["coat"][frame] = movement of every point, add it to the resting points. root(t) = (turn in radians, (x, y, z)), wind(t) = (x, y, z) in units per second, t in seconds
For walking give long cloth its weight: dict(cloth.FABRIC["wool coat"], hang=30.). Before it, ask swings_up(fabric, steps per second).
Units: a figure of about 48 units. Other sizes: pass size=<height of the figure>, wind and movement stay in your units."""
import math
import numpy as np
FABRIC = {"wool coat": dict(w=7.0, z=.32, bend=.7, big=.6, air=.5), "knit scarf": dict(w=13., z=.38, bend=.35, air=.5), "wound scarf": dict(w=34., z=.95, bend=.35, air=.10), "light sash": dict(w=4.6, z=.17, bend=.12, air=1.35), "thin skirt": dict(w=5.5, z=.20, bend=.2, air=1.1), "leather": dict(w=11., z=.45, bend=.95, big=.8, air=.25), "hair": dict(w=5.6, z=.26, bend=0, air=.8)}
def swings_up(fabric, pushes):
    """movement of the cloth against the body, as a share of the body's own up and down, when the body pushes it `pushes` times a second (one push for each step). Above 1.0 it bounces: change w, away from 6.28 * pushes"""
    f = FABRIC[fabric] if isinstance(fabric, str) else fabric; r = 6.283 * pushes / f["w"]; return r * r / math.sqrt((1 - r * r) ** 2 + (2 * f["z"] * r) ** 2)
def soft(x, a, b): q = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def ellipses(z, cx, cy, rx, ry, gap=.15):
    """a leg, a body, an arm that hangs: an ellipse at every height (tables along z, rising)"""
    z = np.asarray(z, float); T = [np.broadcast_to(np.asarray(a, float), z.shape) for a in (cx, cy, rx, ry)]
    def push(P):
        c, d, a, b = (np.interp(P[:, 2], z, t) for t in T); a, b = a + gap, b + gap; u, v = P[:, 0] - c, P[:, 1] - d; q = np.sqrt((u / a) ** 2 + (v / b) ** 2); m = (q < 1) & (P[:, 2] >= z[0]) & (P[:, 2] <= z[-1]); s = np.where(m, 1 / np.maximum(q, .05), 1); o = P.copy(); o[:, 0], o[:, 1] = c + u * s, d + v * s; return o
    return push
def side(sign, limit=0.):
    """one half of a coat stays on its own side of the middle"""
    def push(P): o = P.copy(); o[:, 0] = np.where(o[:, 0] * sign < limit, sign * limit, o[:, 0]); return o
    return push
class Net:
    def __init__(s, points, rows, cols, fabric="wool coat", free=None, ring=False, outside=(), rounds=5):
        s.R = np.asarray(points, float); s.n, s.k = rows, cols; assert len(s.R) == rows * cols, "points must be rows * cols"
        s.f = dict(FABRIC[fabric]) if isinstance(fabric, str) else dict(fabric); s.free = np.repeat(np.linspace(0, 1, rows), cols) if free is None else np.asarray(free, float); s.outside, s.rounds = list(outside), rounds
        s.pin = s.free < .02; s.w = np.where(s.pin, 400., s.f["w"] * (1 + 7 * (1 - soft(s.free, 0, .55)) ** 2)); s.im = np.where(s.pin, 0., 1.); s.x = None; s.T0 = None; I = np.arange(rows * cols).reshape(rows, cols); s.P = []
        L = [(1, 0, 1.), (0, 1, 1.), (1, 1, .5), (2, 0, s.f["bend"]), (0, 2, s.f["bend"])] + ([(4, 0, s.f["big"]), (0, 5, s.f["big"])] if "big" in s.f else [])
        for di, dj, st in L:                                                     # links in groups that do not touch each other; ring = the ROWS close round a neck or waist
            if di >= rows or dj >= cols: continue
            if ring and di: A, B = I[:, :cols - dj], np.roll(I, -di, 0)[:, dj:]
            else: A, B = I[:rows - di, :cols - dj], I[di:, dj:]
            ax = 0 if di else 1; m = max(di, dj); g = (np.arange(A.shape[ax]) // m) % 2
            if ring and di and rows % (2 * m): g = g.copy(); g[-(rows % (2 * m)):] = 2
            for c in np.unique(g):
                a, b = (A[g == c], B[g == c]) if ax == 0 else (A[:, g == c], B[:, g == c]); a, b = a.ravel(), b.ravel()
                if len(a): s.P.append((a, b, np.linalg.norm(s.R[a] - s.R[b], axis=1), st))
    def normals(s): q = s.x.reshape(s.n, s.k, 3); c = np.cross(np.gradient(q, axis=0).reshape(-1, 3), np.gradient(q, axis=1).reshape(-1, 3)); return c / np.maximum(np.linalg.norm(c, axis=1), 1e-9)[:, None]
    def step(s, M, p, dt, t, wind, size):
        T = s.R @ M.T + p; tv = (T - s.T0) / dt if s.T0 is not None else 0 * T; s.T0 = T
        if s.x is None: s.x, s.v = T.copy(), 0 * T
        h = 48. / size; ph = s.R[:, 0] * h * .28 + s.R[:, 2] * h * .20; g = wind[None] * (.75 + .45 * np.sin(5.1 * t + ph) + .25 * np.sin(8.7 * t - 1.7 * ph))[:, None]; n = s.normals(); a = g - s.v; fr = s.free[:, None]; f = ((a * n).sum(1)[:, None] * n * 2.6 + a * .35) * s.f["air"] * fr
        w, z = s.w[:, None], s.f["z"]
        if "hang" in s.f: w = np.concatenate([w, w, np.maximum(w, s.f["hang"])], 1); z = np.array([z, z, 1.])          # its weight pulls it straight: up and down it follows at once, only sideways it swings
        v = (s.v + dt * (w * w * (T - s.x) + 2 * z * w * tv + f)) / (1 + 2 * z * w * dt + w * w * dt * dt); x0 = s.x; pin = s.pin[:, None]; x = np.where(pin, T, x0 + dt * v)
        for _ in range(s.rounds):
            for i, j, L, st in s.P:
                d = x[i] - x[j]; l = np.linalg.norm(d, axis=1); a, b = s.im[i], s.im[j]; q = (st * (l - L) / np.maximum(l, 1e-9) / np.maximum(a + b, 1e-9))[:, None] * d; x[i] -= q * a[:, None]; x[j] += q * b[:, None]
            if s.outside:
                y = (x - p) @ M
                for push in s.outside: y = push(y)
                x = np.where(pin, x, y @ M.T + p)
        s.v = (x - x0) / dt; s.x = x
class Chain:
    def __init__(s, nodes, free=None, fabric="hair"):
        s.R = np.asarray(nodes, float); s.f = dict(FABRIC[fabric]) if isinstance(fabric, str) else dict(fabric); s.free = np.linspace(0, 1, len(s.R)) if free is None else np.asarray(free, float); s.w = s.f["w"] * (1 + 6 * (1 - soft(s.free, 0, .7)) ** 2); s.L = np.linalg.norm(np.diff(s.R, axis=0), axis=1); s.x = None; s.T0 = None
    def step(s, M, p, dt, t, wind, size):
        T = s.R @ M.T + p; tv = (T - s.T0) / dt if s.T0 is not None else 0 * T; s.T0 = T
        if s.x is None: s.x, s.v = T.copy(), 0 * T
        w = s.w[:, None]; z = s.f["z"]; q = s.R[:, 2] * 48. / size; g = wind[None] * (.7 + .5 * np.sin(4.6 * t + q * .45) + .25 * np.sin(9 * t + q * .8))[:, None]; v = (s.v + dt * (w * w * (T - s.x) + 2 * z * w * tv + (g - s.v) * 1.4 * s.f["air"] * s.free[:, None])) / (1 + 2 * z * w * dt + w * w * dt * dt); x0 = s.x; x = np.where(s.free[:, None] < .01, T, x0 + dt * v)
        for _ in range(3):
            for i in range(1, len(x)):
                if s.free[i] >= .01: d = x[i] - x[i - 1]; x[i] = x[i - 1] + d * s.L[i - 1] / max(1e-9, np.linalg.norm(d))
        s.v = v * .5 + .5 * (x - x0) / dt; s.x = x
def simulate(parts, frames, root, wind=lambda t: (0, 0, 0), sewn=(), fps=30, sub=3, size=48., settle=20):
    dt = 1 / fps / sub; out = {k: np.zeros((frames, len(c.R), 3), np.float32) for k, c in parts.items()}
    for f in range(-settle, frames):
        for q in range(sub):
            t = max(0., (f + q / sub) / fps); a, p = root(t); c, s = math.cos(a), math.sin(a); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); p = np.asarray(p, float); w = np.asarray(wind(t), float)
            for o in parts.values(): o.step(M, p, dt, t, w, size)
            for A, ia, B, ib in sewn: A, B = parts[A], parts[B]; m = (A.x[ia] + B.x[ib]) / 2; v = (A.v[ia] + B.v[ib]) / 2; A.x[ia] = B.x[ib] = m; A.v[ia] = B.v[ib] = v
        if f >= 0:
            D = {k: (o.x - p) @ M - o.R for k, o in parts.items()}
            for _ in range(5):                                                   # heavy cloth: no small crumbs in the light; sewn seams stay closed
                for k, o in parts.items():
                    if "big" in o.f: d = D[k].reshape(o.n, o.k, 3); e = np.pad(d, ((1, 1), (1, 1), (0, 0)), mode="edge"); g = (4 * d + e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 8; g[0] = d[0]; D[k] = g.reshape(-1, 3)
                for A, ia, B, ib in sewn: m = (parts[A].R[ia] + D[A][ia] + parts[B].R[ib] + D[B][ib]) / 2; D[A][ia] = m - parts[A].R[ia]; D[B][ib] = m - parts[B].R[ib]
            for k in parts: out[k][f] = D[k]
    return out
def bend(points, key, nodes, moved):
    """hair that hangs on a chain: points turn with it. key = height (or any rising number) of each point, nodes/moved = [(key, x, y, z)...] sorted by key"""
    N, W = np.asarray(nodes, float), np.asarray(moved, float); H, r, n = N[:, 0], N[:, 1:], W[:, 1:]; ta, tb = np.gradient(r, axis=0), np.gradient(n, axis=0); ta /= np.linalg.norm(ta, axis=1)[:, None]; tb /= np.linalg.norm(tb, axis=1)[:, None]; ax, c = np.cross(ta, tb), (ta * tb).sum(1); i = np.clip(np.searchsorted(H, key) - 1, 0, len(H) - 2); u = np.clip((key - H[i]) / (H[i + 1] - H[i]), 0, 1)[:, None]; o = 0
    for j, w in ((i, 1 - u), (i + 1, u)): v = points - r[j]; a = ax[j]; o = o + w * (n[j] + v * c[j][:, None] + np.cross(a, v) + a * ((a * v).sum(1) / (1 + np.maximum(c[j], -.9)))[:, None])
    return o
def ride(points, base, moved, near=4):
    """seams, pockets, lines, lights: they take the movement of the nearest cloth points"""
    from mathutils.kdtree import KDTree
    k = KDTree(len(base)); [k.insert(q, i) for i, q in enumerate(base)]; k.balance(); d = np.asarray(moved) - np.asarray(base); o = np.array(points, float)
    for i, q in enumerate(np.array(points, float)): L = k.find_n(q, near); w = np.array([1 / (l[2] + 1e-6) for l in L]); o[i] = q + (d[[l[1] for l in L]] * w[:, None]).sum(0) / w.sum()
    return o
