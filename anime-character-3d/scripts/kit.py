"""Building kit for a figure made by script. Import it in the character's own build script:

    import sys; sys.path.insert(0, "<skill>/scripts"); import kit as K
    K.PAL.update(coat=("#2F7F8A", "#1E5560"), hair=("#7A4A30", "#4A2A1E"))        # name: (light, dark)
    K.start()                                                                     # empty scene
    body = K.sections("Jacket", rows, "coat")                                     # rows: (height, half width, front, back)
    coat = K.one_cloth([body, arm_l, arm_r], voxel=.10)                           # arms grow out of the shoulders
    K.soften(coat); K.ink(coat, .05)

The figure looks along -Y, its left is +X, Z is up. Lengths are free: ink and voxel sizes below fit a head about 6 units high."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PAL = {"skin": ("#F7C9A6", "#D49A7A")}; SUN = Vector((-.50, -.62, .60)).normalized(); INKCOL = "#08080B"; _INK = {}
lin = lambda h: tuple(((c / 255) / 12.92 if c / 255 <= .04045 else ((c / 255 + .055) / 1.055) ** 2.4) for c in bytes.fromhex(h[1:])) + (1,)
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); _INK.clear(); s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.view_settings.view_transform = "Standard"; return s
def co(o): v = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3).astype(float)
def put(o, v): o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); o.data.update()
def table(xs, ys):
    """a table of numbers with rounded corners: no kinks in a silhouette"""
    xs = np.array(xs, float); g = np.linspace(xs[0], xs[-1], 400); v = np.interp(g, xs, ys); k = np.hanning(33); k /= k.sum(); w = np.convolve(np.pad(v, 16, mode="reflect", reflect_type="odd"), k, "valid"); return lambda q: np.interp(q, g, w)
def spline(P, n):
    P = np.asarray(P, float); m = len(P); t = np.linspace(0, m - 1, n); i = np.minimum(t.astype(int), m - 2); u = (t - i)[:, None]; g = lambda j: P[np.clip(j, 0, m - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)

# ---- two-tone material and ink
def material(name, light, dark=None, edge=.05, normals=None):
    """one light and one dark colour with a hard edge. normals = name of a point attribute that replaces the real normals (hair, face)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = SUN; d.name = "Sun"
    if normals: s = N.new("ShaderNodeAttribute"); s.attribute_name = normals; L.new(s.outputs["Vector"], d.inputs[0])
    else: s = N.new("ShaderNodeNewGeometry"); L.new(s.outputs["Normal"], d.inputs[0])
    g = N.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = edge; L.new(d.outputs["Value"], g.inputs[0]); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; c = [i for i in x.inputs if i.type == "RGBA"]; c[0].default_value = lin(dark or light); c[1].default_value = lin(light); L.new(g.outputs[0], x.inputs[0])
    e = N.new("ShaderNodeEmission"); L.new(next(o for o in x.outputs if o.type == "RGBA"), e.inputs[0]); o = N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], o.inputs[0]); m.use_backface_culling = False; return m
def tone(k): return bpy.data.materials.get("Tone " + k) or material("Tone " + k, *PAL[k])
def inkmat(col=INKCOL):
    if col not in _INK: m = material("Ink " + col, col); m.use_backface_culling = True; _INK[col] = m
    return _INK[col]
def ink(o, w=.05, col=INKCOL, fade=None):
    """outline as a shell turned inside out. fade = 0..1 per point: thin at roots and tips"""
    if fade is not None: g = o.vertex_groups.new(name="ink"); [g.add([i], float(q), "REPLACE") for i, q in enumerate(fade)]
    o.data.materials.append(inkmat(col)); s = o.modifiers.new("Ink", "SOLIDIFY"); s.thickness = w * 1.38; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = 9; s.use_quality_normals = True
    if fade is not None: s.vertex_group = "ink"
    return o

# ---- forms
def grid(n, k, closed=True): return [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
def caps(n, k): return [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
def outward(o): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def mesh(name, v, f, mat, line=0.):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f]); d.materials.append(tone(mat) if isinstance(mat, str) else mat); d.polygons.foreach_set("use_smooth", [True] * len(d.polygons)); o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); outward(o); return ink(o, line) if line else o
def sections(name, rows, mat, k=72, square=.86, wob=None, line=0.):
    """a body from sections (z, half width, front, back): torso, hips, shirt hem. square < 1 = flatter chest and sides"""
    V = []
    for z, hw, f, b in rows:
        for a in np.linspace(0, 2 * math.pi, k + 1)[:-1]: s, c = math.sin(a), math.cos(a); q = 1 + (wob(z, a) if wob else 0); V.append((hw * np.sign(s) * abs(s) ** square * q, -(f if c > 0 else b) * np.sign(c) * abs(c) ** .92 * q, z))
    return mesh(name, V, grid(len(rows), k) + caps(len(rows), k), mat, line)
def tube(name, P, r, mat, k=32, n=90, flat=1., wob=None, line=0., up=(0, -1, 0)):
    """arm, leg, strap: a tube along points P, r = radius as a function of 0..1, always closed at both ends"""
    c = spline(P, n); t = np.linspace(0, 1, n); g = np.gradient(c, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; s = np.cross(g, np.asarray(up, float)); s /= np.linalg.norm(s, axis=1)[:, None]; w = np.cross(s, g); a = np.linspace(0, 2 * math.pi, k + 1)[:-1]; R = np.array([[r(q) * (1 + (wob(q, b) if wob else 0)) for b in a] for q in t])
    return mesh(name, (c[:, None] + s[:, None] * (np.cos(a)[None] * R)[..., None] + w[:, None] * (np.sin(a)[None] * R * flat)[..., None]).reshape(-1, 3), grid(n, k) + caps(n, k), mat, line)
def one_cloth(parts, voxel=.10, name=None):
    """joins closed forms to one skin (sleeves and body, legs and hips). Open ends are closed first: an open tube would vanish. Stops when a part got lost"""
    for o in parts:
        o.modifiers.clear(); b = bmesh.new(); b.from_mesh(o.data); e = [q for q in b.edges if q.is_boundary]
        if e: bmesh.ops.holes_fill(b, edges=e, sides=0); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data)
        b.free()
    A = np.concatenate([co(o) for o in parts]); lo, hi = A.min(0), A.max(0)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = parts[0]; m = o.modifiers.new("R", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; m.use_smooth_shade = True; bpy.ops.object.modifier_apply(modifier="R"); v = co(o)
    if not len(v) or max(np.abs(v.min(0) - lo).max(), np.abs(v.max(0) - hi).max()) > 4 * voxel: raise RuntimeError(f"one_cloth: a part of '{o.name}' got lost. Is every part a closed form thicker than {2 * voxel:.2f}?")
    o.name = name or o.name; return o
def melt(o, times=16, where=None):
    """smooths the surface, where = 0..1 per point (function of the points): only at the joint, never over the whole cloth"""
    v = co(o); e = np.array([q.vertices[:] for q in o.data.edges])
    for _ in range(times):
        s = np.zeros_like(v); c = np.zeros(len(v)); np.add.at(s, e[:, 0], v[e[:, 1]]); np.add.at(s, e[:, 1], v[e[:, 0]]); np.add.at(c, e.ravel(), 1); w = np.broadcast_to(np.asarray(.5 if where is None else .5 * where(v), float), len(v))[:, None]; v = v * (1 - w) + s / np.maximum(c, 1)[:, None] * w
    put(o, v); return o
def soften(o, times=22):
    """the light sees one calm cloth: averaged normals, the form stays"""
    e = np.array([q.vertices[:] for q in o.data.edges]); N = np.array([q.normal[:] for q in o.data.vertices])
    for _ in range(times): s = N.copy(); np.add.at(s, e[:, 0], N[e[:, 1]]); np.add.at(s, e[:, 1], N[e[:, 0]]); N = s / np.maximum(1e-6, np.linalg.norm(s, axis=1))[:, None]
    o.data.normals_split_custom_set_from_vertices([tuple(q) for q in N]); return o
def tree(*objs):
    V, F = [], []
    for o in objs: m = len(V); V += [Vector(q) for q in co(o)]; F += [tuple(i + m for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)
def drawn_line(name, P, on, r=.045, back=False, n=44, col=INKCOL):
    """a fold, seam or pocket: points (x, z) seen from the front or back, laid on the cloth, thin at both ends. on = tree(cloth)"""
    d = Vector((0, -1 if back else 1, 0)); q = [on.ray_cast(Vector((x, 99 if back else -99, z)), d)[0] for x, z in spline(P, n)]; q = [np.array(h) - np.array(d) * .015 for h in q if h is not None]
    return tube(name + " line", q, lambda t: r * (.15 + .85 * math.sin(math.pi * min(1, max(0, t))) ** .7), inkmat(col), 6, len(q), up=(.03, .12, .98)) if len(q) > 5 else None

# ---- neck and shoulders as one skin
NECK = dict(z=[.27, .19, .10, .03, 0, -.065, -.113, -.16, -.21, -.266, -.315, -.37], half=[.17, .184, .185, .182, .182, .189, .22, .28, .395, .515, .57, .58], front=[-.113, -.13, -.153, -.18, -.184, -.168, -.144, -.132, -.152, -.197, -.235, -.266], back=[.21, .21, .206, .216, .226, .252, .28, .31, .342, .374, .395, .403])
def neck_shoulders(head, mat, chin=(0, 0, 0), wide=1., name="Neck", n=120, k=80, data=NECK):
    """measured on a slender teenager, in shares of the head's height (chin to top of the hair). chin = the point of the chin's height with y = middle between forehead and back of the head.
    Straight sides, a clear corner under the jaw, the middle of the neck under the ear, leaning forward, then a sudden slope into the shoulders. wide = 1.1 to 1.2 for a strong man, .9 for a girl. The upper end stands inside the head"""
    q = lambda key: table(data["z"][::-1], data[key][::-1]); H, F, B = q("half"), q("front"), q("back"); V = []
    for z in np.linspace(data["z"][0], data["z"][-1], n):
        c = .04 + .056 * float(np.clip((-z - .065) / .226, 0, 1))
        for a in np.linspace(0, 2 * math.pi, k + 1)[:-1]: s_, c_ = math.sin(a), math.cos(a); V.append(((H(z) * wide * np.sign(s_) * abs(s_) ** .94) * head + chin[0], (c + (F(z) - c if c_ > 0 else -(B(z) - c)) * np.sign(c_) * abs(c_) ** .95) * head + chin[1], z * head + chin[2]))
    V = np.array(V); p = (V - np.array(chin)) / head; V[:, 1] += head * .026 * np.exp(-((p[:, 0] / .042) ** 2 + ((p[:, 2] + .23) / .035) ** 2)) * (p[:, 1] < 0); return mesh(name, V, grid(n, k), mat)

# ---- clothes as layers of their own
def cut_open(o, field):
    """cuts openings into a closed cloth: field(points) < 0 is taken away (neck, open front, hem). Returns the points of the new edges"""
    v = co(o); b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.where(np.asarray(field(v)) < 0)[0]], context="VERTS"); b.to_mesh(o.data); b.free(); n = {}
    for p in o.data.polygons:
        for e in p.edge_keys: n[e] = n.get(e, 0) + 1
    return np.array(sorted({i for e, m in n.items() if m == 1 for i in e}), int)
def fold_shade(o, folds, name="fs", back=False):
    """drawn shades of folds as a soft field on the cloth (> 0 inside), so their edge is clean on a coarse net. folds = [(points (x, z), width, side: 1 below the line, -1 above), ...]; the line lies on the cloth, long, pointed at both ends"""
    v, T = co(o), tree(o); F = np.full(len(v), -9.); d = Vector((0, -1 if back else 1, 0))
    for P, w, side in folds:
        Q = [T.ray_cast(Vector((x, 99 if back else -99, z)), d)[0] for x, z in spline(P, 60)]; Q = np.array([q for q in Q if q is not None])
        if len(Q) < 9: continue
        D = v[:, None] - Q[None]; r = np.linalg.norm(D, axis=2); k = r.argmin(1); g = np.gradient(Q, axis=0)[k]; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; s = np.sign(g[:, 0].mean() or 1) * side; h = -(D[np.arange(len(v)), k][:, 0] * -g[:, 2] + D[np.arange(len(v)), k][:, 2] * g[:, 0]) * s; t = k / (len(Q) - 1); F = np.maximum(F, np.where((k > 0) & (k < len(Q) - 1) & (r.min(1) < 3 * w), np.minimum(h, w * np.sin(math.pi * t) ** .8 - h) - .02 * w, -9))
    o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", F.astype(np.float32)); return F
def band_on_edge(o, points, centre, height, mat, inward=.42, thick=.12, open_front=True, name="Collar", line=.05, k=90):
    """a collar that stands on the cut neck edge that is really there: points = indices of the edge, centre = (x, y) of the neck"""
    v = co(o)[points]; a = np.arctan2(v[:, 0] - centre[0], -(v[:, 1] - centre[1])) % (2 * math.pi); i = np.argsort(a); v, a = v[i], a[i]; A = np.linspace(a[0], a[-1], k) if open_front else np.linspace(0, 2 * math.pi, k + 1)[:-1]; E = np.stack([np.interp(A, a, v[:, q], period=None if open_front else 2 * math.pi) for q in range(3)], 1)
    for _ in range(6): E[1:-1] = (E[:-2] + 2 * E[1:-1] + E[2:]) / 4
    V = []
    for t, q in ((-.1, .1), (0, .7), (.25, 1.), (.7, .8), (1., .1), (1.02, -.8), (.6, -1.), (0, -1.1)):
        for p in E: r = np.array([p[0] - centre[0], p[1] - centre[1], 0]); r /= np.linalg.norm(r); V.append(p + (np.array([0, 0, .95]) - r * inward) * height * t + r * thick * q)
    return mesh(name, V, grid(8, k, not open_front), mat, line)

# ---- short hair
class ShortHair:
    """a cap close to the skull and large pointed locks. A = way round the head in degrees (0 = forehead, + = the figure's left), el = height angle"""
    def __init__(s, head, centre, mat, top=.45, gap=.17, col=INKCOL): s.T = tree(head); s.c = np.array(centre, float); s.mat = mat; s.top = top; s.gap = gap; s.col = col
    def at(s, A, el, off=0.):
        a = math.radians(A); D = lambda e: np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); d = D(math.radians(el)); r = 0
        for g in (0, 2, -2, 4, -4, 7):                                          # eye openings give no hit: ask beside them
            q = D(math.radians(el + g)); h = s.T.ray_cast(Vector(s.c + q * 99), Vector(-q))[0]
            if h is not None: r = np.linalg.norm(np.array(h) - s.c); break
        u = np.clip((el - 12) / 62, 0, 1); return s.c + d * (r + off + s.top * u * u * (3 - 2 * u) * (off > .001)), d
    def cap(s, hairline, n=40, k=120):
        """hairline = [(A, el), ...] from -180 to 180. The cap comes down to the skin there: hair is no helmet"""
        V = [s.at(A, 89.5 + (np.interp(A, *zip(*hairline)) - 89.5) * t, s.gap * min(1, (1 - t) / .18) ** .6 + .015)[0] for t in np.linspace(0, 1, n) for A in np.linspace(-180, 180, k + 1)[:-1]]; return ink(mesh("Hair cap", V, grid(n, k) + [tuple(range(k))], s.mat), .045, s.col)
    def lock(s, A, e0, e1, w, lift=.2, dA=0., up=0., off=.12, thick=.42, root=.55, n=46, k=20, name="Hair lock"):
        """from (A, e0) to (A + dA, e1): root under the hair, thick middle, sharp end. lift = how far the point stands off, up = bends upwards"""
        t = np.linspace(0, 1, n); q = [s.at(A + dA * x ** 1.4, e0 + (e1 - e0) * x, off + lift * x ** 1.8 - .2 * max(0, 1 - x / .16)) for x in t]; c = np.array([p + [0, 0, up * x ** 2.6] for (p, _), x in zip(q, t)]); O = np.array([d for _, d in q]); h = np.hanning(9); h /= h.sum()
        for i in range(3): c[:, i] = np.convolve(np.pad(c[:, i], 4, mode="reflect", reflect_type="odd"), h, "valid")
        g = np.gradient(c, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; O -= (O * g).sum(1)[:, None] * g; O /= np.linalg.norm(O, axis=1)[:, None]; S = np.cross(g, O); W = w * np.interp(t, [0, .12, .38, .65, .85, 1], [root * .6, root * 1.25, 1., .78, .42, .012]); H = np.minimum(thick * w * np.interp(t, [0, .3, .7, 1], [.7, 1., .8, .05]), W * .8); a = np.linspace(0, 2 * math.pi, k + 1)[:-1]; z = np.sin(a)
        V = c[:, None] + S[:, None] * (np.cos(a)[None] * W[:, None])[..., None] + O[:, None] * (np.sign(z) * np.abs(z) ** .85 * np.where(z > 0, 1., .45))[None, :, None] * H[:, None, None]
        return ink(mesh(name, V.reshape(-1, 3), grid(n, k) + caps(n, k), s.mat), .042, s.col, np.repeat(np.clip((t - .05) / .15, 0, 1) * np.clip(.15 + (1 - t) / .18, 0, 1), k))

class HairMass:
    """short or half-long hair as a FEW BIG GROUPS (use this before ShortHair): ONE hair that flows from the crown to the neck. Give every part the SAME material, material("Hair", light, dark, .1, normals="fn"): only the light makes the shade, never a second hair colour. Same thickness where parts meet, no step, no drawn line there. The edge of the light ends in points, a crown whose points stand out, one or two tufts.
    parts = head and neck, centre = middle of the skull. Points are (A, z, lift[, lean]): A = way round in degrees (0 = forehead, + = the figure's left), z = real height, lift = how far the point stands off, lean = degrees it bends sideways"""
    def __init__(s, parts, centre, col=INKCOL):
        s.c = np.array(centre, float); s.col = col; T = tree(*parts); s.R = np.zeros((61, 43))
        for i, A in enumerate(range(-180, 181, 6)):
            for j, e in enumerate(range(-80, 91, 4)):
                for g in (0, 2, -2, 4, -4, 7):
                    d = s.dir(A, e + g); h = T.ray_cast(Vector(s.c + d * 99), Vector(-d))[0]
                    if h is not None: s.R[i, j] = np.linalg.norm(np.array(h) - s.c); break
        bad = s.R == 0; s.R[bad] = np.median(s.R[~bad]); n = np.r_[0:60, 0]
        for _ in range(2): s.R = (np.roll(s.R[:-1], 1, 0)[n] + 2 * s.R + np.roll(s.R[:-1], -1, 0)[n]) / 4
    def light(s, d):
        """normals for the light: the round head, with small points along the strands, so the border of the shade is drawn like hair. The same on every part, one material for all of them"""
        a = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); return d + np.array([0, 0, 1.]) * (.06 + .13 * (1 - 2 * np.abs((a / 13 + .35 * np.sin(np.radians(a * 3))) % 2 - 1)))[:, None]
    @staticmethod
    def dir(A, el): a, e = math.radians(A), math.radians(el); return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    def radius(s, A, el): a = (np.asarray(A, float) + 180) % 360 / 6; e = (np.clip(el, -80, 87.9) + 80) / 4; i, j = np.floor(a).astype(int), np.minimum(np.floor(e).astype(int), 41); u, w = a - i, e - j; k = np.minimum(i + 1, 60); return (s.R[i, j] * (1 - w) + s.R[i, j + 1] * w) * (1 - u) + (s.R[k, j] * (1 - w) + s.R[k, j + 1] * w) * u
    def height(s, A, z, off):
        e = 0.
        for _ in range(30): e = .4 * e + .6 * math.degrees(math.asin(np.clip((z - s.c[2]) / (float(s.radius(A, e)) + off), -.99, .99)))
        return e
    def shell(s, name, tips, notch, thick, mat, whorl=(180, 80), relief=.03, line=.042, ink_at=None, sharp=.9, gaps=(), ink_edge=True, ink_from=.8, K=900, n=46):
        """one closed mass with a pointed edge. notch(A) = height of the edge between two points, thick(el) = thickness by height angle. sharp < 1 = full blades, > 1 = thin spikes. gaps = [(A, z), ...]: own places for notches; a notch close to a point gives a blade with one steep and one slanted side. ink_edge = False or function(A) -> 0..1: no drawn edge where light and dark hair are the same hair. ink_at = [A, ...]: the edge is drawn only near these points (a crown must not get a drawn ring)"""
        w360 = lambda a: (a + 180) % 360 - 180; T = sorted(tuple(q) + (0,) * (4 - len(q)) for q in tips); T = [(T[-1][0] - 360,) + T[-1][1:]] + T + [(T[0][0] + 360,) + T[0][1:]]; Q = []
        for p, q in zip(T[:-1], T[1:]):
            g = [(x[0] + t, x[1]) for x in gaps for t in (-360, 0, 360) if p[0] < x[0] + t < q[0]]; m, zg = g[0] if g else ((p[0] + q[0]) / 2, notch(w360((p[0] + q[0]) / 2))); Q += [(p[0], s.height(w360(p[0]), p[1], .3 + p[2]), p[2], p[3], 1), (m, s.height(w360(m), zg, .3), 0, 0, 0)]
        Q.append((T[-1][0],) + Q[0][1:]); X, E, L, S, KD = map(np.array, zip(*Q)); A = np.unique(np.r_[np.linspace(-180, 180, K, endpoint=False), X[(X >= -180) & (X < 180)]]); k = np.clip(np.searchsorted(X, A, side="right") - 1, 0, len(X) - 2); u = (A - X[k]) / (X[k + 1] - X[k]); up = KD[k] == 0; f = np.where(up, u, 1 - u) ** sharp; tp = np.where(up, k + 1, k); no = np.where(up, k, k + 1)
        el = np.radians(E[no] + (E[tp] - E[no]) * f); Ae = np.radians(A + S[tp] * f ** 1.5); lf = L[tp] * f ** 1.6; dist = np.where(up, 1 - u, u); D1 = np.stack([np.sin(Ae) * np.cos(el), -np.cos(Ae) * np.cos(el), np.sin(el)], 1); D0 = s.dir(*whorl); W = np.arccos(np.clip(D1 @ D0, -1, 1)); V, N, t_ = [], [], []; m = len(A)
        for q in np.linspace(.03, 1, n):
            d = (np.sin((1 - q) * W) / np.sin(W))[:, None] * D0 + (np.sin(q * W) / np.sin(W))[:, None] * D1; a, e = np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1))); r = s.radius(a, e) + np.array([thick(x) for x in e]) + lf * q ** 4.5 + relief * np.cos(dist * math.pi) * q ** 7; V.append(s.c + d * r[:, None]); N.append(s.light(d)); t_.append(np.full(m, q))
        for i, g in ((n - 1, .05), (n - 5, .13), (n - 13, .13)): c = V[i] - s.c; V.append(s.c + c * (1 - g / np.linalg.norm(c, axis=1)[:, None])); N.append(N[i]); t_.append(t_[i])
        o = mesh(name, np.concatenate(V), grid(n + 3, m) + [tuple(range(m))[::-1]], mat); P = o.data.polygons
        if sum(1 if p.normal @ (p.center - Vector(s.c)) > 0 else -1 for p in P[:(n - 1) * m]) < 0: o.data.flip_normals()
        o.data.attributes.new("fn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.concatenate(N).astype(np.float32).ravel()); t_ = np.concatenate(t_); fade = np.ones(len(t_))
        if ink_at is not None: near = np.min([np.abs(w360(np.tile(A, n + 3) - a)) for a in ink_at], 0); fade = np.where(t_ > .72, np.clip(1.6 - near / 7, 0, 1), 1.)
        if ink_edge is not True: fade = np.where(t_ > ink_from, fade * (ink_edge(w360(np.tile(A, n + 3))) if callable(ink_edge) else 0), fade)
        return ink(o, line, s.col, fade)
    def neck_edge(s, skin, teeth, top, mat, axis=(0, .4), off=.045, line=.032, n=420, m=12):
        """the hair edge at the neck: one piece on the skin, teeth = [(A, z), ...] from ear to ear over 180 (tips and notches). The shell above ends higher with ink_edge=False"""
        T = tree(*skin); X, Y = map(np.array, zip(*sorted(teeth))); A = np.linspace(X[0], X[-1], n); V, W = [], []
        for a, z0 in zip(A, np.interp(A, X, Y)):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0])
            for t in np.linspace(0, 1, m): z = max(top, z0 + .25) * (1 - t) + z0 * t; h = T.ray_cast(Vector((axis[0], axis[1], z)) + Vector(d) * 99, Vector(-d))[0]; V.append(np.array(h) + d * off * (1 if t > .15 else -.4)); W.append(np.clip((t - .55) / .25, 0, 1))
        o = mesh("Hair neck edge", V, grid(n, m, False), mat); P = o.data.polygons; d = np.array(V) - s.c; o.data.attributes.new("fn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", s.light(d / np.linalg.norm(d, axis=1)[:, None]).astype(np.float32).ravel())
        if sum(1 if p.normal @ (p.center - Vector((axis[0], axis[1], p.center.z))) > 0 else -1 for p in P) < 0: o.data.flip_normals()
        return ink(o, line, s.col, W)
    def blade(s, P, w, mat, up=(0, 0, 1), name="Hair tuft"):
        """a tuft with a thick root inside the hair and a sharp end"""
        return ink(tube(name, P, lambda t: w * max(.004, min(1., .75 + t) * (1 - t) ** .95 * 1.2), mat, 18, 46, .55, up=up), .042, s.col, np.repeat(np.clip((np.linspace(0, 1, 46) - .1) / .2, 0, 1) * np.clip(.25 + (1 - np.linspace(0, 1, 46)) / .2, 0, 1), 18))

# ---- face
def warp(objs, f):
    """one soft change of space for skin, eyes, lids, mouth and teeth together, in every shape key: another face without parts that slide apart"""
    for o in objs:
        for k in (o.data.shape_keys.key_blocks if o.data.shape_keys else []): k.data.foreach_set("co", np.asarray(f(np.array([q.co[:] for q in k.data])), np.float32).ravel())
        put(o, f(co(o)))
JAW = dict(z=[-.37, -.07, .02, .055, .13, .18, .26, .33, .42, .51, .62, 2.6], young=[.84, .82, .80, .79, .82, .875, .93, .98, 1.03, 1.015, 1., 1.])
def jaw(v, chin, eye, front, back, factors=JAW["young"], zs=JAW["z"]):
    """gives a round face a jaw: straight cheeks, a corner at the height of the mouth, nearly straight lines to a small chin. Heights in shares of chin -> eyes. chin, eye = heights; the change fades out between y = front (full) and back (none). Use it inside warp(), so that skin, mouth and teeth go together.
    factors < 1 make the face narrower there: measure half widths on the drawing and on the model at the same heights, the factor is drawing / model"""
    v = np.asarray(v, float).copy(); q = (v[:, 2] - chin) / (eye - chin); w = np.clip((back - v[:, 1]) / (back - front), 0, 1); v[:, 0] *= 1 + w * (table(zs, factors)(q) - 1); return v
# form lines of a bare head, read from a drawing with lines on the surface. Shares of the height chin -> eyes, depth 0 = tip of the nose: height, middle line, front/side border (half width, depth)
FORM = np.array([[.24, -2.35, .64, -1.73], [.44, -2.36, .77, -1.67], [.64, -2.35, .90, -1.63], [.84, -2.51, 1.0, -1.61], [1.04, -2.49, 1.07, -1.61], [1.23, -2.63, 1.13, -1.63], [1.43, -2.59, 1.19, -1.64], [1.63, -2.91, 1.25, -1.63], [1.83, -2.99, 1.33, -1.59], [2.03, -2.85, 1.45, -1.44], [2.23, -2.70, 1.56, -1.24], [2.43, -2.58, 1.63, -1.10], [2.63, -2.48, 1.65, -1.05], [2.83, -2.45, 1.66, -1.09], [3.03, -2.50, 1.64, -1.18], [3.22, -2.55, 1.60, -1.31], [3.42, -2.55, 1.54, -1.45], [3.62, -2.52, 1.51, -1.46], [3.82, -2.48, 1.52, -1.38], [4.02, -2.43, 1.55, -1.25]]); FORM = np.stack([FORM[:, 0] / 2.73, (FORM[:, 1] + 3) / 2.73, FORM[:, 2] / 2.73, (FORM[:, 3] + 3) / 2.73], 1)
def form_error(face, chin, eye, nose, col=2):
    """how far the face stands in front of (-) or behind (+) the lines at the border of front and side, per height, in shares of chin -> eyes. nan = no surface there. col=0: the same on the middle line"""
    T, u = tree(face), eye - chin; out = []
    for z, ym, x, y in FORM: h = T.ray_cast(Vector((0 if col == 0 else x * u, -99, chin + z * u)), Vector((0, 1, 0)))[0]; out.append((z, np.nan if h is None else (h.y - nose) / u - (ym if col == 0 else y)))
    return np.array(out)
def to_form(face, parts, chin, eye, nose, back):
    """bends a flat face back to the lines: nothing on the middle line, most at the border of front and side, nothing behind y = back. The front outline does not change. parts = everything that sits in the face (eyes, lids, mouth, teeth, ears) goes with it, in every shape"""
    e = form_error(face, chin, eye, nose); ok_ = ~np.isnan(e[:, 1]); u = eye - chin; z = e[ok_, 0]; d = -e[ok_, 1]; D = table(np.r_[z[0] - .3, z, z[-1] + .35], np.r_[0, d, 0]); X = table(np.r_[z[0] - .3, FORM[:, 0][ok_], z[-1] + .35], np.r_[FORM[ok_, 2][0], FORM[ok_, 2], FORM[ok_, 2][-1]])
    def f(v): v = np.asarray(v, float).copy(); q = (v[:, 2] - chin) / u; a = np.abs(v[:, 0]) / u / X(q); w = np.clip((back - v[:, 1]) / (back - nose) * 2.4, 0, 1); v[:, 1] += D(q) * u * np.where(a < 1, a ** 2, 1 + .15 * np.clip(a - 1, 0, 1)) * w * w * (3 - 2 * w); return v
    warp([face] + [p for p in parts if p is not face], f); return form_error(face, chin, eye, nose)
def form_lines(face, chin, eye, nose, r=.02, mid=0.):
    """draws the lines on the bare head to look at it: red middle line, blue rings, orange border of front and side. mid = y of the middle of the head. Compare front, 35 degrees and side with a drawing"""
    T, u = tree(face), eye - chin; hit = lambda p, d: T.ray_cast(Vector(p) - Vector(d) * 99, Vector(d))[0]; ring = lambda a, z: hit((0, mid, chin + z * u), (-math.sin(a), math.cos(a), 0)); L = [("red", (.75, .05, .06), [ring(0, z) for z in np.linspace(.02, 1.9, 120)])]
    L += [("blue", (.1, .15, .8), [ring(a, z) for a in np.linspace(-1.5, 1.5, 100)]) for z in (.11, .37, .6, .81, 1., 1.19, 1.37, 1.57)]; L += [("orange", (.95, .42, .05), [hit((s * np.interp(z, FORM[:, 0], FORM[:, 2]) * u, 0, chin + z * u), (0, 1, 0)) for z in np.linspace(FORM[0, 0], FORM[-1, 0], 80)]) for s in (-1, 1)]; o = []
    for n, c, P in L:
        P = [np.array(p) for p in P if p is not None]
        if len(P) > 5: m = bpy.data.materials.get("Form " + n) or material("Form " + n, "#%02X%02X%02X" % tuple(int(q ** (1 / 2.2) * 255) for q in c)); m.diffuse_color = (*c, 1); o.append(tube("Form line " + n, P, lambda t: r, m, 6, len(P), up=(.31, .22, .92)))
    return o
def keep_temple(face, start, end, keys=("blink", "smileEye", "eyesWide", "squint")):
    """eye shapes fade out between |x| = start and end: a lid that pulls the temple leaves dark specks beside the ear"""
    B = face.data.shape_keys.key_blocks; b = np.array([q.co[:] for q in B[0].data]); w = np.clip((end - np.abs(b[:, 0])) / (end - start), 0, 1); w = (w * w * (3 - 2 * w))[:, None]
    for k in B[1:]:
        if k.name.startswith(tuple(keys)): q = np.array([p.co[:] for p in k.data]); k.data.foreach_set("co", (b + (q - b) * w).astype(np.float32).ravel())


def match_points(A, B, soft=0., wide=0.):
    """returns f(points): moves every point A[i] exactly to B[i] and everything between them smoothly (thin plate in space). A, B: named points on a free base head and on the drawing (front gives x and height, side gives depth and height). Points beside the middle line are mirrored by the function. Use it for the face, not for the skull. wide > 0 (about .15 of chin to eyes): every point pulls a round hill instead of a cone, needed when a few points move smooth skin; soft > 0: points need not be hit exactly"""
    A, B = np.asarray(A, float), np.asarray(B, float); m = np.abs(B[:, 0]) > 1e-6; F_ = np.array([-1, 1, 1]); A, B = np.r_[A, A[m] * F_], np.r_[B, B[m] * F_]; n = len(A); ker = lambda p_: np.sqrt(((p_[:, None] - A[None]) ** 2).sum(2) + wide ** 2); K_ = ker(A) - soft * np.eye(n); M = np.c_[np.ones(n), A]; W = np.linalg.solve(np.block([[K_, M], [M.T, np.zeros((4, 4))]]), np.r_[B - A, np.zeros((4, 3))])
    return lambda p: p + np.concatenate([ker(c) @ W[:n] + np.c_[np.ones(len(c)), c] @ W[n:] for c in np.array_split(np.asarray(p, float), max(1, len(p) // 4000))])
def dome(v, S, c, lo=.04, hi=.30):
    """the skull above the brows as one smooth ball. S: rows height, half width, front y, back y, read from the front and side outline up to the top; c = centre (0, y, z) at the widest height. It starts with exactly the outline the head has just above c, so no step appears at the temples"""
    v = np.asarray(v, float); S = np.asarray(S, float); c = np.asarray(c, float); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); T_ = {}
    for k in (1, 2, 3): z = S[:, 0] - c[2]; r = np.abs(S[:, k] - (0 if k == 1 else c[1])); a = np.arctan2(z, r); q = np.linspace(a[0], np.pi / 2, 600); y = np.interp(q, a, np.hypot(z, r)); h = np.hanning(41); T_[k] = (q, np.convolve(np.pad(y, 20, mode="edge"), h / h.sum(), "valid"))
    d = v - c; r = np.linalg.norm(d, axis=1); d = d / np.maximum(r, 1e-9)[:, None]; h = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9); el = np.arctan2(d[:, 2], h); az = np.arctan2(np.abs(d[:, 0]), -d[:, 1]); y = np.where(d[:, 1] < 0, np.interp(el, *T_[2]), np.interp(el, *T_[3])); t = ((np.abs(d[:, 0]) / h / np.interp(el, *T_[1])) ** 2 + (np.abs(d[:, 1]) / h / y) ** 2) ** -.5
    g = (el > lo) & (el < hi) & (r > .6 * t); q = np.linspace(0, np.pi, 91); a = np.r_[az[g], -az[g], 2 * np.pi - az[g]]; W = np.exp(-((q[:, None] - a[None]) / .13) ** 2); m = (W * np.tile(r[g] / t[g], 3)).sum(1) / W.sum(1); t = t * (1 + (np.interp(az, q, m) - 1) * (1 - st(el, .15, 1.2))); return v + d * ((t - r) * st(el, lo, hi) * st(r / t, .5, .7))[:, None]


def depth_line(parts, P, view, width, mat=None, reach=.1, full=.035, least=.006, name="Depth line", ends=.15, n=120, mirror=True, step=False):
    """a drawn line only where depth happens. step = True for the edge of a big form (jaw over neck): counts only how much more the skin drops on one side than on the other, a round cheek drops the same on both and gets no line. P = path on the skin, seen from the front (x, z) or from the side (y, z). Beside the path, at the distance reach, it measures how far the skin drops or rises against the skin on the path (the bend of the form). No line under least, full width from full on, so the line grows and fades with the depth. Lies on the skin, throws no shadow, same from every side. Returns (objects, depth along the path)"""
    T = tree(*parts); P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, l[-1], n); g = np.hanning(19); g /= g.sum(); sm = lambda x: np.convolve(np.pad(x, 9, mode="reflect", reflect_type="odd"), g, "valid"); C = np.stack([sm(np.interp(q, l, P[:, i])) for i in (0, 1)], 1); X, N = [], []
    for a, z in C:
        h = T.ray_cast(Vector((a, -99, z)), Vector((0, 1, 0))) if view == "front" else T.ray_cast(Vector((99, a, z)), Vector((-1, 0, 0)))
        if h[0] is None:
            if not X: continue
            h = T.find_nearest(X[-1])
        X.append(h[0]); N.append(h[1])
    X, N = np.array(X), np.array(N); X, N = (np.stack([sm(A[:, i]) for i in range(3)], 1) for A in (X, N)); N /= np.linalg.norm(N, axis=1)[:, None]; m = len(X); tg = np.gradient(X, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; B = np.cross(tg, N); dep = np.zeros(m)
    for i in range(m):
        h = []
        for s in (1, -1):
            k = T.ray_cast(Vector(X[i] + s * B[i] * reach + N[i] * reach * 1.5), Vector(-N[i]))[0]; h.append(-reach * 1.5 if k is None else float((np.array(k) - X[i]) @ N[i]))
        dep[i] = abs(h[0] - h[1]) if step else max(abs(h[0]), abs(h[1]))
    dep = np.maximum(0, sm(dep)); t = np.linspace(0, 1, m); r = width / 2 * np.clip((dep - least) / (full - least), 0, 1) ** .7 * np.clip(t / ends, 0, 1) * np.clip((1 - t) / ends, 0, 1); out = []; a = np.linspace(0, 2 * np.pi, 9)[:-1]
    if r.max() < width * .06: return out, dep
    r = np.maximum(r, 1e-5)
    for s in ((1, -1) if mirror else (1,)):
        V = (X[:, None] + N[:, None] * (width * .1 + r[:, None, None] * np.sin(a)[None, :, None]) + B[:, None] * (r[:, None, None] * np.cos(a)[None, :, None])).reshape(-1, 3) * [s, 1, 1]; me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(m - 1) for j in range(8)]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; out.append(o)
        if mat: me.materials.append(mat)
    return out, dep


class StrandHair(HairMass):
    """hair strand by strand along its flow (best way, clay and colour). The crown is the pole of a globe, every strand is a slice from the pole to its own point: a closed solid form, side by side, each a little over the next. parts = head WITHOUT ears, centre = middle of the skull, crown = (A, height angle) of the place where all hair starts"""
    def __init__(s, parts, centre, crown=(180, 84), col=INKCOL): HairMass.__init__(s, parts, centre, col); s.w = s.dir(*crown); e = np.array([0, -1., 0]); e -= s.w * (e @ s.w); s.e1 = e / np.linalg.norm(e); s.e2 = np.cross(s.e1, s.w); s.e2 *= np.sign(s.e2[0]) or 1
    def pol(s, A, z, off=.3): d = s.dir(A, s.height((A + 180) % 360 - 180, z, off)); return math.acos(float(np.clip(d @ s.w, -1, 1))), math.atan2(float(d @ s.e2), float(d @ s.e1))
    def strand(s, name, tip, left, right, mat, base=.12, h=.17, bend=0., over=.14, lift=0., root=.02, n=74, k=15, sway=0., late=4.2):
        """sway = the strand swings sideways in an S. late = when the end lifts off: 4 early, 8 only the very end curls. tip, left, right = pol(...) of the point and of the notches beside it. base = distance from the skin, h = height of its back, lift = how far the end stands off, bend > 0: the point curves to the figure's left. root = where it starts (angle from the crown)"""
        tt, pt = tip; un = lambda p: pt + (p - pt + math.pi) % (2 * math.pi) - math.pi; (tl, pl), (tr, pr) = (left[0], un(left[1])), (right[0], un(right[1])); wd = pr - pl; pl -= over * wd; pr += over * wd; q = np.linspace(0, 1, n); th = root + (tt - root) * q; g = np.hanning(11); g /= g.sum()
        ed = lambda t0, p0, pw: np.convolve(np.pad(np.where(th < t0, p0, p0 + (pt - p0) * np.clip((th - t0) / (tt - t0), 0, 1) ** pw), 5, mode="reflect", reflect_type="odd"), g, "valid"); L = ed(min(tl, tt * .97), pl, 1.22 * math.exp(-bend)); R = np.maximum(ed(min(tr, tt * .97), pr, 1.22 * math.exp(bend)), L + 1e-4); y = sway * np.sin(np.pi * np.clip((q - .15) / .85, 0, 1)); L, R = L + y, R + y; w = np.clip((R - L) / (pr - pl), 0, 1); u = np.linspace(-1, 1, k); V = []
        for j, x in enumerate(np.r_[u, u[1:-1][::-1]]):
            ph = (L + R) / 2 + (R - L) / 2 * x; d = np.cos(th)[:, None] * s.w + np.sin(th)[:, None] * (np.cos(ph)[:, None] * s.e1 + np.sin(ph)[:, None] * s.e2); a, e = np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1))); V.append(s.c + d * (s.radius(a, e) + base + h * w ** .55 * np.clip(q / .1, .25, 1) * ((1 - abs(x) ** 2.4) if j < k else -.22 * (1 - x * x)) + lift * q ** late)[:, None])
        m = 2 * k - 2; V = np.stack(V, 1).reshape(-1, 3); o = mesh(name, V, grid(n, m) + [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))], mat); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); dd = V - s.c; o.data.attributes.new("fn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", s.light(dd / np.linalg.norm(dd, axis=1)[:, None]).astype(np.float32).ravel()); return o
    def row(s, name, tips, gaps, mat, base=.12, **kw):
        """tips = [(A, z, lift, bend)], gaps = [(A, z)] the notches between them, one more place or closed all round. Neighbours lie at four different heights, so valleys and overlaps appear"""
        G = sorted(gaps); g = [s.pol(a, z) for a, z in G]; ga = [a for a, _ in G]; out = []
        for i, (a, z, lf, bd) in enumerate(sorted(tips)): k = int(np.searchsorted(ga, a)); out.append(s.strand(name, s.pol(a, z), g[k - 1], g[k % len(g)], mat, base=base + (0, .075, .03, .09)[i % 4], lift=lf, bend=bd, **kw))
        return out
    def valley(s, strands, gap, start=.4, w=.017, full=.055):
        """line between two strands, only where there is a valley, as strong as it is deep: (points, half widths) from the notch towards the crown, for tube(). None when there is no depth"""
        T = tree(*strands); tg, pg = s.pol(*gap); P, D, p0 = [], [], pg
        for t in np.linspace(tg * .985, tg * start, 58):
            c = []
            for x in np.linspace(-.11, .11, 15): d = math.cos(t) * s.w + math.sin(t) * (math.cos(p0 + x) * s.e1 + math.sin(p0 + x) * s.e2); h = T.ray_cast(Vector(s.c + d * 99), Vector(-d))[0]; c += [] if h is None else [(float(np.linalg.norm(np.array(h) - s.c)), d, p0 + x)]
            if len(c) < 9: continue
            j = min(range(len(c)), key=lambda i: c[i][0] + .25 * abs(c[i][2] - p0)); P.append(s.c + c[j][1] * (c[j][0] + .012)); D.append(min(max(q[0] for q in c[:j + 1]), max(q[0] for q in c[j:])) - c[j][0]); p0 = pg + float(np.clip(p0 * .55 + c[j][2] * .45 - pg, -.12, .12))
        if len(P) < 20: return None
        g = np.hanning(15); g /= g.sum(); sm = lambda x: np.convolve(np.pad(x, 7, mode="reflect", reflect_type="odd"), g, "valid"); P = np.array(P); t = np.linspace(0, 1, len(P)); r = w * np.clip(sm(np.maximum(0, D)) / full, 0, 1) ** .8 * np.clip((1 - t) / .55, 0, 1) ** .8 + 1e-5; return None if r.max() < w * .15 else (np.stack([sm(P[:, i]) for i in range(3)], 1), r)
    def shade(s, strands, skip=(), rows=110, cols=240, wide=.05):
        """less light in the depth: writes the attribute "dp" on every strand, how far each place lies above (+) or under (-) the softened outer surface around it. In the material: shade tone where dp is under about .035. skip = strands that stand off and must not darken what lies below them"""
        T = tree(*[o for o in strands if o not in skip]); th = np.linspace(.03, 2.55, rows); ph = np.linspace(-np.pi, np.pi, cols, endpoint=False); R = np.full((rows, cols), np.nan)
        for i, t in enumerate(th):
            for j, p in enumerate(ph): d = math.cos(t) * s.w + math.sin(t) * (math.cos(p) * s.e1 + math.sin(p) * s.e2); h = T.ray_cast(Vector(s.c + d * 99), Vector(-d))[0]; R[i, j] = np.nan if h is None else np.linalg.norm(np.array(h) - s.c)
        M = np.isfinite(R).astype(float); X = np.where(M > 0, np.nan_to_num(R), 0.); g = np.exp(-.5 * (np.arange(cols // 2 + 1)[None] * np.clip(wide * 1.25 / np.maximum(np.sin(th), .06), 0, .9)[:, None]) ** 2); f = lambda A: np.fft.irfft(np.fft.rfft(A, axis=1) * g, cols, axis=1); d = np.exp(-.5 * ((th[:, None] - th[None]) / wide) ** 2); B = (d @ f(X)) / np.maximum(d @ f(M), 1e-3)
        for o in strands:
            v = co(o) - s.c; r0 = np.linalg.norm(v, axis=1); u = v / r0[:, None]; i = np.clip((np.arccos(np.clip(u @ s.w, -1, 1)) - th[0]) / (th[1] - th[0]), 0, rows - 1.001); j = (np.arctan2(u @ s.e2, u @ s.e1) + np.pi) / (2 * np.pi) * cols; a, b = i.astype(int), j.astype(int); x, y = i - a, j - b; b, c = b % cols, (b + 1) % cols; m = (B[a, b] * (1 - y) + B[a, c] * y) * (1 - x) + (B[a + 1, b] * (1 - y) + B[a + 1, c] * y) * x; o.data.attributes.new("dp", "FLOAT", "POINT").data.foreach_set("value", (r0 - m).astype(np.float32))


def slices(o, z):
    """closed curves of a mesh at height z, each as points. Torso, arms and legs come apart by themselves: a curve across x = 0 is the torso, the others are limbs. The highest z with air between torso and arm is the armpit"""
    V = co(o); E = np.array([e.vertices[:] for e in o.data.edges]); A, B = V[E[:, 0], 2] - z, V[E[:, 1], 2] - z; ids = np.where(A * B < 0)[0]; pos = {int(k): n for n, k in enumerate(ids)}; t = A[ids] / (A[ids] - B[ids]); X = V[E[ids, 0]] + (V[E[ids, 1]] - V[E[ids, 0]]) * t[:, None]; par = list(range(len(ids)))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for p in o.data.polygons:
        g = [pos[o.data.loops[i].edge_index] for i in p.loop_indices if o.data.loops[i].edge_index in pos]
        for a in g[1:]: par[fd(a)] = fd(g[0])
    r = np.array([fd(a) for a in range(len(ids))]); return [X[r == k] for k in np.unique(r)] if len(ids) else []
def calm(o, weight, n=20):
    """smooths small bumps and keeps the volume (forward and back step). weight = array per vertex or function(points) -> 0..1. Plain smoothing makes a chest shrink"""
    V = co(o); E = np.array([e.vertices[:] for e in o.data.edges]); w = np.asarray(weight(V) if callable(weight) else weight, float)[:, None]; c = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]
    for _ in range(n):
        for f in (1., -1.04): S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); V = V + (S / c - V) * w * f
    put(o, V)
def bend_chain(P, joints, axis, degrees, soft=.09, own=None):
    """bends a finger (or toe) at its own joints. P = points, joints = chain from knuckle to tip, axis = the line of the knuckles, degrees = one angle per joint, own = mask of the points of this finger. Returns new points and new joints. Every joint turns with its own rotation, the skin blends over `soft`"""
    P = np.array(P, float); J = np.array(joints, float); m = np.ones(len(P), bool) if own is None else np.asarray(own); Q = P[m]; k = np.asarray(axis, float) / np.linalg.norm(axis)
    def turn(p, c, a): d = p - c; C, S = np.cos(a)[:, None], np.sin(a)[:, None]; return c + d * C + np.cross(np.broadcast_to(k, d.shape), d) * S + (d @ k)[:, None] * k * (1 - C)
    for i, g in enumerate(degrees):
        u = J[i + 1] - J[i]; t = np.clip(((Q - J[i]) @ (u / np.linalg.norm(u)) + soft) / (2 * soft), 0, 1); a = np.radians(g); Q = turn(Q, J[i], a * t * t * (3 - 2 * t)); J[i + 1:] = turn(J[i + 1:], J[i], np.full(len(J) - i - 1, a))
    P[m] = Q; return P, J
def round_tip(P, a, b, r, strength=.85):
    """gives a toe or finger a round tip: the points are laid on a capsule from a to b with radius r, more and more towards the tip. Takes away sharp nail edges"""
    P = np.array(P, float); a, b = np.asarray(a, float), np.asarray(b, float); u = (b - a) / np.linalg.norm(b - a); e = b - u * r; t = np.clip((P - a) @ (e - a) / ((e - a) @ (e - a)), 0, 1); on = a + t[:, None] * (e - a); d = P - on; w = np.clip((t - .05) / .5, 0, 1); w = w * w * (3 - 2 * w) * strength
    return P + (on + d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None] * r - P) * w[:, None]

# ---- clothes laid on a drawing: clean edges, real folds, a border between two parts of one cloth
def clean_edge(o, n=25):
    """a cut edge (cut_open on a remeshed cloth) is a staircase. Averages the edge points along the edge only, the cloth behind stays. Returns the edge points"""
    c = {}
    for p in o.data.polygons:
        for e in p.edge_keys: c[e] = c.get(e, 0) + 1
    E = np.array([e for e, m in c.items() if m == 1]).reshape(-1, 2); v = co(o); d = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)[:, None]; b = np.unique(E)
    for _ in range(n): S = np.zeros_like(v); np.add.at(S, E[:, 0], v[E[:, 1]]); np.add.at(S, E[:, 1], v[E[:, 0]]); v[b] = .5 * v[b] + .5 * (S / d)[b]
    put(o, v); return b
def real_folds(o, folds, calm=40, gain=2.4, small=3, name="fn"):
    """folds as real form, so light and not paint makes the shade. folds = [(view "front" | "back" | "side", points (x or y, z), width, depth), ...]; a path with a negative x lies on one side only, others on both; "side" is always on both. A valley with a rounded ridge above it, thin at both ends.
    Writes the attribute `name`: normals of the calm big form plus the folds. Give it to the light, then a coat has one clear shade and clear folds instead of blots. Returns the valley paths for thin lines"""
    E = np.array([e.vertices[:] for e in o.data.edges]); v = co(o); T = tree(o); mv = np.zeros(len(v)); out = []
    def N_(): a = np.zeros(len(v) * 3, np.float32); o.data.vertices.foreach_get("normal", a); return a.reshape(-1, 3).astype(float)
    def soft(N, n):
        for _ in range(n): s = N.copy(); np.add.at(s, E[:, 0], N[E[:, 1]]); np.add.at(s, E[:, 1], N[E[:, 0]]); N = s / np.maximum(1e-9, np.linalg.norm(s, axis=1))[:, None]
        return N
    N0 = N_(); B = soft(N0, calm)
    for view, P, w, dep in folds:
        for sx in ((1,) if view != "side" and min(a for a, _ in P) < 0 else (1, -1)):
            Q = []
            for a, z in spline(P, 50):
                h = T.ray_cast(Vector((sx * 99, a, z)), Vector((-sx, 0, 0)))[0] if view == "side" else T.ray_cast(Vector((sx * a, -99 if view == "front" else 99, z)), Vector((0, 1 if view == "front" else -1, 0)))[0]
                if h is not None: Q.append(h[:])
            if len(Q) < 8: print("real_folds: path beside the cloth", view, P[0]); continue
            Q = np.array(Q); k = np.linalg.norm(v[:, None] - Q[None], axis=2).argmin(1); m_ = len(Q) - 1; r = np.full(len(v), 1e9); pt = np.zeros_like(v); u = np.zeros(len(v))
            for k0 in (np.clip(k - 1, 0, m_ - 1), np.clip(k, 0, m_ - 1)):      # exact nearest place on the line between its points: a long fold gets no ripples like a ladder
                ab = Q[k0 + 1] - Q[k0]; h = np.clip(np.einsum("ij,ij->i", v - Q[k0], ab) / np.maximum(np.einsum("ij,ij->i", ab, ab), 1e-12), 0, 1); x = Q[k0] + ab * h[:, None]; l = np.linalg.norm(v - x, axis=1); b = l < r; r[b] = l[b]; pt[b] = x[b]; u[b] = (k0 + h)[b]
            g = np.gradient(Q, axis=0); g = np.stack([np.interp(u, np.arange(len(Q)), g[:, i]) for i in range(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; c = np.cross(g, N0); q = np.einsum("ij,ij->i", c, v - pt); s = q * np.sign(c[:, 2].mean() or 1); e = np.sin(np.pi * np.clip(u / m_, .02, .98)) ** .6
            mv += dep * e * (-np.exp(-(r / (.55 * w)) ** 2) + .75 * np.exp(-((s - w) / (.8 * w)) ** 2 - (np.sqrt(np.maximum(r * r - q * q, 0)) / (.8 * w)) ** 2)) * (r < 4 * w); out.append(Q)
    put(o, v + N0 * mv[:, None]); n = B + gain * (soft(N_(), small) - soft(N0, small)); n /= np.linalg.norm(n, axis=1)[:, None]; o.data.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", n.astype(np.float32).ravel()); return out
def part_border(o, inner, lift, name="border", calm=14):
    """the seam between two parts of one joined cloth (sleeve on a body): where the outer part leaves the form of the inner one. inner = tree(body) taken BEFORE joining. Writes the distance to the seam, > 0 on the outer part; colour by its sign, black line where it is smaller than half the line width. A border drawn with straight limits breaks at the armpit"""
    from mathutils.kdtree import KDTree
    v = co(o); E = np.array([e.vertices[:] for e in o.data.edges]); f = np.array([(lambda h: (np.array(p) - np.array(h[0])) @ np.array(h[1]))(inner.find_nearest(Vector(p))) for p in v]); c = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)
    for _ in range(calm): S = np.zeros(len(v)); np.add.at(S, E[:, 0], f[E[:, 1]]); np.add.at(S, E[:, 1], f[E[:, 0]]); f = .4 * f + .6 * S / c
    f -= lift; a, b = E[:, 0], E[:, 1]; x = f[a] * f[b] < 0
    if not x.any(): raise RuntimeError("part_border: no seam found, lift is too large or inner is not the body")
    t = (f[a] / (f[a] - f[b] + 1e-12))[x][:, None]; C = v[a[x]] * (1 - t) + v[b[x]] * t; K_ = KDTree(len(C)); [K_.insert(Vector(p), i) for i, p in enumerate(C)]; K_.balance(); d = np.sign(f) * np.array([K_.find(Vector(p))[2] for p in v]); o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", d.astype(np.float32)); return d
def tuck_under(o, covers, centre, gap=.12, where=None, spread=160):
    """lays a form just below what covers it (skull under finished hair, body under a coat): measured on rays from the centre, moved inwards only, spread softly so no dent remains. covers = trees, where = 0..1 per point (function of the points): keep face, ears and forehead out. Returns how far each point moved"""
    v = co(o); c = np.asarray(centre, float); d = v - c; l = np.linalg.norm(d, axis=1); u = d / np.maximum(l, 1e-9)[:, None]; near = np.full(len(v), 1e9); w = np.ones(len(v)) if where is None else np.asarray(where(v), float)
    for T in covers: near = np.minimum(near, [(lambda h: h[3] if h[0] is not None else 1e9)(T.ray_cast(Vector(c), Vector(p))) for p in u])
    m = np.maximum(l - (near - gap), 0) * w; E = np.array([e.vertices[:] for e in o.data.edges]); n = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1)
    def mean(x): S = np.zeros(len(v)); np.add.at(S, E[:, 0], x[E[:, 1]]); np.add.at(S, E[:, 1], x[E[:, 0]]); return S / n
    for _ in range(spread): m = np.maximum(m, mean(m) * .995)
    for _ in range(spread // 4): m = .5 * m + .5 * mean(m)
    m *= np.clip(w * 4, 0, 1); put(o, v - u * m[:, None]); return m
def fit_face_lines(head, profile, outline, hold=(), others=(), rounds=5, behind=None, wide=.12):
    """lays a head exactly on the lines of a drawing, row by row, after the named points (`match_points`) are set. profile = [(z, y of the front edge)] from the side picture, outline = [(z, half width)] from the front picture, below the ears only. hold = points that must not move (eyes, cheeks). behind = function(z) -> largest y that still belongs to the face, so the neck is not taken for the jaw. others = objects that move along (eyeballs). Returns the largest distance left"""
    V = co(head); F = [tuple(p.vertices) for p in head.data.polygons]; W = [co(o) for o in others]; H = np.asarray(hold, float).reshape(-1, 3); far = 0.
    for r in range(rounds + 1):
        T = BVHTree.FromPolygons([Vector(q) for q in V], F); a, b = [], []
        for z, y in profile:
            q = T.ray_cast(Vector((.001, -99, z)), Vector((0, 1, 0)))[0]
            if q is not None: a.append((0, q.y, z)); b.append((0, y, z))
        for z, w in outline:
            n = np.where((np.abs(V[:, 2] - z) < .035) & (V[:, 1] < (99 if behind is None else behind(z))))[0]
            if len(n): n = n[np.abs(V[n, 0]).argmax()]; a.append((abs(V[n, 0]), V[n, 1], V[n, 2])); b.append((w, V[n, 1], V[n, 2]))
        a, b = np.array(a), np.array(b); far = float(np.abs(a - b).max())
        if r == rounds: break
        g = match_points(np.r_[a, H], np.r_[a + (b - a) * .85, H], soft=.004, wide=wide); V = g(V); W = [g(q) for q in W]
    put(head, V); [put(o, q) for o, q in zip(others, W)]; return far
def calm_face_light(o, centre, where, squash=(.5, 1, .5), up=.35, attribute="fn"):
    """an anime face is almost all light: the light sees the face as one calm round form (normals of a flattened ball), underside of jaw and nose and the neck keep their own. where = 0..1 per point. Still real light: it moves when the lamp moves"""
    v = co(o); n = np.zeros(len(v) * 3, np.float32); o.data.vertices.foreach_get("normal", n); n = n.reshape(-1, 3).astype(float); b = (v - np.asarray(centre, float)) * np.asarray(squash, float) + [0, 0, up]; b /= np.linalg.norm(b, axis=1)[:, None]; w = np.asarray(where(v), float)[:, None]; n = n * (1 - w) + b * w; n /= np.linalg.norm(n, axis=1)[:, None]; o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    if attribute: (o.data.attributes.get(attribute) or o.data.attributes.new(attribute, "FLOAT_VECTOR", "POINT")).data.foreach_set("vector", n.astype(np.float32).ravel())      # material(..., normals=attribute); the skin keeps its true normals
    else: o.data.normals_split_custom_set_from_vertices([tuple(q) for q in n])
    return n
def edge_line(o, centre, start=-90., end=-34., width=.046, mat=None, inside=None, calm=70, name="Jaw line", n=110):
    """a drawn line on the real edge of a form (jaw), so it falls together with the outline from the front and stays on the ridge from every other side: never a second line beside the outline. centre = (x, z) of the bow, angles in degrees in the front view (-90 = straight down, the chin), inside = mask function of the points (face without neck and ears). Mirrored at x = 0, thin at both ends, throws no shadow"""
    v = co(o); m = (v[:, 0] > -.01) & (np.ones(len(v), bool) if inside is None else np.asarray(inside(v), bool)); v = v[m]; c = np.asarray(centre, float); P = []
    for a in np.radians(np.linspace(start, end, n)): d = np.array([math.cos(a), math.sin(a)]); q = (v[:, [0, 2]] - c) @ d; P.append(v[q > q.max() - .006].mean(0))
    P = np.array(P); P[0, 0] = 0
    for _ in range(calm): e = np.r_[[P[1] * [-1, 1, 1]], P, [2 * P[-1] - P[-2]]]; P = (e[:-2] + 2 * e[1:-1] + e[2:]) / 4
    d = P[:, [0, 2]] - c; d /= np.linalg.norm(d, axis=1)[:, None]; P[:, [0, 2]] += d * width * .5; L = np.r_[P[::-1] * [-1, 1, 1], P[1:]]; t = np.abs(np.linspace(-1, 1, len(L))); r = width * .52 * np.interp(t, [0, .25, .6, .85, 1], [1.05, 1.15, 1., .5, .02]); g = np.gradient(L, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; s = np.cross(g, [0, -1, 0]); s /= np.linalg.norm(s, axis=1)[:, None]; w = np.cross(s, g); a = np.linspace(0, 2 * np.pi, 9)[:-1]
    x = mesh(name, (L[:, None] + s[:, None] * (np.cos(a)[None] * r[:, None])[..., None] + w[:, None] * (np.sin(a)[None] * r[:, None])[..., None]).reshape(-1, 3), grid(len(L), 8), mat or inkmat()); x.visible_shadow = False; return x
def jaw_edge(head, centre=(0, -.35, 1.15), last=112, n=120, end=.45, unit=1.):
    """where the bend of the jaw ENDS: cuts the head like a cake round a vertical line through its middle. In every cut the skin comes down the cheek, bends round the jaw and runs on to the neck. Returns (ridge, end): the strongest bend and the place where it is over, points on the skin from the chin to the corner of the jaw, figure's left side. Chin at the origin, distance chin to eyes 2.73 units, face to -Y"""
    T = tree(head); c = np.array(centre, float) * unit; sm = lambda x, s: (lambda g: np.stack([np.convolve(np.pad(x[:, i], s // 2, mode="reflect", reflect_type="odd"), g / g.sum(), "valid") for i in range(x.shape[1])], 1))(np.hanning(s)); A, B, G, miss = [], [], [], 0      # a sharp chin or a small dent may hide the bend in a few cuts: up to a tenth of the cuts in a row are bridged
    for f in np.radians(np.linspace(0, last, n)):
        if miss > max(3, n // 10): break
        h = np.array([math.sin(f), -math.cos(f), 0]); P = []
        for e in np.radians(np.linspace(18, -86, 210)):
            d = Vector(h * math.cos(e) + np.array([0, 0, math.sin(e)])); o, q = Vector(c), None
            for _ in range(14):                                # through mouth and teeth to the outer skin
                x = T.ray_cast(o, d)
                if x[0] is None or (x[0] - Vector(c)).length > 2.7 * unit: break
                if x[1].dot(d) > 0: q = x[0]
                o = x[0] + d * .002 * unit
            if q is None:
                if P: break
                continue
            if P and np.linalg.norm(np.array(q) - P[-1]) > .35 * unit: break
            P.append(np.array(q))
        miss += 1
        if len(P) < 30: continue
        P = np.array(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(l[-1] / (.02 * unit)); s = np.linspace(0, l[-1], m); P = np.stack([np.interp(s, l, P[:, i]) for i in range(3)], 1); Q = sm(P, 13); a = np.unwrap(np.arctan2(np.gradient(Q[:, 2]), np.gradient(Q @ h))); k = sm(-np.gradient(a, .02)[:, None], 17)[:, 0]; near = np.abs(P[:, 2]) < .5 * unit if not A else np.linalg.norm(P - A[-1], axis=1) < (.18 + .04 * miss) * unit; ok = near & (np.arange(m) > 8) & (np.arange(m) < m - 8)
        if not ok.any(): continue
        i = int(np.where(ok, k, -9).argmax()); j = i
        if k[i] < .35 or (A and i > 0 and not near[i]): continue
        while j < m - 2 and k[j] > end * k[i]: j += 1
        while B and j > i and np.linalg.norm(P[j] - B[-1]) > (.26 + .04 * miss) * unit: j -= 1      # the end may not jump
        if B and np.linalg.norm(P[j] - B[-1]) > (.26 + .04 * miss) * unit: continue
        A.append(P[i]); B.append(P[j]); G.append(f); miss = 0
    gf = np.arange(0, G[-1] + 1e-9, math.radians(last) / (n - 1)); A, B = (list(np.stack([np.interp(gf, G, np.array(q)[:, i]) for i in range(3)], 1)) for q in (A, B)); out = []
    m = int(np.array(B)[:, 2].argmax()) + 1 if np.ptp(np.array(B)[:, 2]) > .3 * unit else len(B)      # the corner is the highest place, behind it the line would hook back
    for P in (A[:m], B[:m]): P = np.array(P); w = min(25, len(P) - 1); P = np.r_[P[1:w + 1][::-1] * [-1, 1, 1], P]; P = sm(sm(P, 41), 21)[w:]; P[0, 0] = 0; out.append(np.array([np.array(T.find_nearest(Vector(p))[0]) for p in P]))
    return out
def jaw_line(head, mat=None, width=.046, name="Jaw line", **kw):
    """a drawn jaw line that lies on the skin exactly where the bend of the jaw ends, from corner to corner, thick at the side of the chin, thin at both ends"""
    E = jaw_edge(head, **kw)[1]; T = tree(head); L = np.r_[E[::-1] * [-1, 1, 1], E[1:]]; L = spline(L[::3], 260); N = np.array([np.array(T.find_nearest(Vector(p))[1]) for p in L]); L = np.array([np.array(T.find_nearest(Vector(p))[0]) for p in L]); g = np.gradient(L, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; S = np.cross(g, N); S /= np.linalg.norm(S, axis=1)[:, None]; t = np.abs(np.linspace(-1, 1, len(L))); r = width / 2 * np.interp(t, [0, .15, .45, .8, 1], [.85, 1.1, 1., .5, .02]); a = np.linspace(0, 2 * np.pi, 9)[:-1]
    V = L[:, None] + S[:, None] * (np.cos(a)[None] * r[:, None])[..., None] + N[:, None] * (np.sin(a)[None] * r[:, None] * .7 + r[:, None] * .25)[..., None]; o = mesh(name, V.reshape(-1, 3), grid(len(L), 8) + caps(len(L), 8), mat or inkmat()); o.visible_shadow = False; return o
def jaw_shade(head, name="fn", unit=1., **kw):
    """the shade under the jaw starts exactly at the jaw line: above it the skin takes the light like the cheek, below it like skin that looks down. Works on the light normals (attribute name), the form stays as it is"""
    v = co(head); rd, en = jaw_edge(head, unit=unit, **kw); T = tree(head); di = en[-1] - en[-12]; di /= np.linalg.norm(di)
    for _ in range(10): x = np.array(T.find_nearest(Vector(en[-1] + di * .1 * unit))[0]); rd = np.r_[rd, [x + rd[-1] - en[-1]]]; en = np.r_[en, [x]]      # behind the corner of the jaw on towards the ear: hair does not always cover it
    st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); q = v * [1, 1, 1]; q[:, 0] = np.abs(q[:, 0]); near = np.where((q[:, 2] < en[:, 2].max() + .35 * unit) & (q[:, 2] > en[:, 2].min() - unit))[0]; d = np.linalg.norm(q[near][:, None] - en[None], axis=2); j = d.argmin(1); dm = d.min(1) / unit; up = rd - en; up /= np.maximum(np.linalg.norm(up, axis=1), 1e-9)[:, None]; s = ((q[near] - en[j]) * up[j]).sum(1) / unit; last = 1 - st(j, len(en) - 5, len(en) - 1); f = np.zeros(len(v) * 3, np.float32)
    if name in head.data.attributes: head.data.attributes[name].data.foreach_get("vector", f)
    else: head.data.vertices.foreach_get("normal", f); head.data.attributes.new(name, "FLOAT_VECTOR", "POINT")
    f = f.reshape(-1, 3).astype(float); f /= np.maximum(np.linalg.norm(f, axis=1), 1e-9)[:, None]; a = np.arctan2(v[near][:, 0], -(v[near][:, 1] + .35 * unit)); h = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); hi, lo = h * .9 + [0, 0, .42], h * .35 + [0, 0, -.94]; w1 = (s > 0) * (1 - st(s, .18, .62)) * (dm < .7) * last; w2 = (s <= 0) * (1 - st(-s, .35, .9)) * (dm < 1.) * last; g = f[near] * (1 - w1 - w2)[:, None] + hi / np.linalg.norm(hi, axis=1)[:, None] * w1[:, None] + lo / np.linalg.norm(lo, axis=1)[:, None] * w2[:, None]; f[near] = g / np.linalg.norm(g, axis=1)[:, None]; head.data.attributes[name].data.foreach_set("vector", f.astype(np.float32).ravel())
def neck_shadow(head, mat, deep=0., reach=.8, tone=.70, soft=.012, unit=1., **kw):
    """face and neck without a line: the neck lies in the shadow of the head, the clean edge of the shadow is the jaw. deep 0 = the normal shade of the skin, 1 = a darker shade right under the jaw (tone times the normal one), reach = how far down it goes. mat = toon skin with one colour ramp in front of its emission. Hands with the same material stay as they are"""
    v = co(head); rd, en = jaw_edge(head, unit=unit, **kw); T = tree(head); di = en[-1] - en[-12]; di /= np.linalg.norm(di)
    for _ in range(12): x = np.array(T.find_nearest(Vector(en[-1] + di * .1 * unit))[0]); rd = np.r_[rd, [x + rd[-1] - en[-1]]]; en = np.r_[en, [x]]
    for _ in range(12): en[1:-1] = (en[:-2] + 2 * en[1:-1] + en[2:]) / 4; rd[1:-1] = (rd[:-2] + 2 * rd[1:-1] + rd[2:]) / 4
    up = rd - en; up /= np.maximum(np.linalg.norm(up, axis=1), 1e-9)[:, None]; q = v.copy(); q[:, 0] = np.abs(q[:, 0]); s = np.full(len(v), 1.); near = np.where(q[:, 2] < en[:, 2].max())[0]
    for a in np.array_split(near, max(1, len(near) // 4000)): j = np.linalg.norm(q[a][:, None] - en[None], axis=2).argmin(1); s[a] = ((q[a] - en[j]) * up[j]).sum(1) / unit
    e = np.empty(len(head.data.edges) * 2, int); head.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); w = np.clip(np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1), 1e-6, None) ** -1.; n_ = len(v); dg = np.bincount(e[:, 0], w, n_) + np.bincount(e[:, 1], w, n_); fr = (np.abs(s) < 1.6) & (dg > 0)
    for _ in range(45): m_ = (np.bincount(e[:, 0], w * s[e[:, 1]], n_) + np.bincount(e[:, 1], w * s[e[:, 0]], n_)) / np.maximum(dg, 1e-9); s = np.where(fr, .4 * s + .6 * m_, s)      # a clean edge, not the steps of the mesh
    a = head.data.attributes.get("neck") or head.data.attributes.new("neck", "FLOAT", "POINT"); a.data.foreach_set("value", np.clip(.5 - s, 0, 9).astype(np.float32))
    t = mat.node_tree; N, L = t.nodes, t.links; em = next(n for n in N if n.type == "EMISSION"); rp = next(n for n in N if n.type == "VALTORGB"); c = np.array(rp.color_ramp.elements[0].color); at = N.new("ShaderNodeAttribute"); at.attribute_name = "neck"
    def edge(at_):
        m = N.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = at_ - soft; m.inputs["From Max"].default_value = at_ + soft; L.new(at.outputs["Fac"], m.inputs["Value"]); return m.outputs[0]
    def mix(f, a_, col):
        m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; L.new(f, m.inputs[0]); L.new(a_, m.inputs[6]); m.inputs[7].default_value = col; return m.outputs[2]
    out = rp.outputs[0]
    if deep > 0: d = c.copy(); d[:3] *= 1 - (1 - tone) * deep * np.array([.8, 1.1, 1.05]); out = mix(edge(.5), out, d); out = mix(edge(.5 + reach), out, c)
    else: out = mix(edge(.5), out, c)
    L.new(out, em.inputs["Color"]); return s
def profile(head, heights, half=1.2, unit=1.):
    """the side line of the face: the most forward skin at every height (positive = forwards), nan where there is none"""
    T = tree(head); out = []
    for z in heights: q = [h.y for h in (T.ray_cast(Vector((x * unit, -20 * unit, z)), Vector((0, 1, 0)))[0] for x in np.arange(0, half, .04)) if h is not None]; out.append(-min(q) if q else np.nan)
    return np.array(out)
def fit_profile(head, others, line, most=.14, unit=1., rounds=3, wide=((0, .85), (.45, .75), (.8, .62), (1.05, .55), (1.45, .42), (1.7, .30), (2., .26), (2.4, .32), (2.8, .42), (3.1, .5))):
    """moves the side line of the face onto a traced outline, row by row. line = [(height, forwards), ...] in units of the head (chin 0, eyes 2.73). others = outline shell, nose, lips and marks that go along; eyes and lids stay. wide = how far to the side a height moves along: chin broad, ridge of the nose narrow, so the cheeks stay. Returns the largest rest"""
    t = np.array(sorted(line), float); Z = np.arange(t[0, 0] + .02, t[-1, 0], .02); G = np.interp(Z, t[:, 0], t[:, 1]); st = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); fade = st(Z, Z[0], Z[0] + .09) * (1 - st(Z, Z[-1] - .26, Z[-1])); w_ = np.array(wide, float); h = np.hanning(11)[1:-1]; h /= h.sum()
    for _ in range(rounds):
        d = np.nan_to_num(np.clip(G - profile(head, Z * unit, unit=unit) / unit, -most, most) * fade); d = np.convolve(np.pad(d, 4, mode="edge"), h, "valid")
        for o in [head, *others]: v = co(o); z = v[:, 2] / unit; w = np.interp(z, w_[:, 0], w_[:, 1]); v[:, 1] -= unit * np.interp(z, Z, d, left=0, right=0) * (1 - st(np.abs(v[:, 0]) / unit, .25 * w, 1.55 * w)) * st(-v[:, 1] / unit, 1., 1.7); put(o, v)
    return float(np.nanmax(np.abs((G - profile(head, Z * unit, unit=unit) / unit)[fade > .9])))
def curl_finger(p, chain, palm, degrees, soft=.09, tip=.85):
    """bends one straight finger (or thumb) at its own joints. p = its points, chain = knuckle, middle joint, end joint, tip; palm = the way the palm looks; degrees = one angle for each joint, positive = into the palm.
    What moves with a joint is decided on the straight finger (a bent tip lies beside the palm and would take skin of the palm along), and the direction is set once for the whole finger. The end gets a round pad as thick as the part before it. Returns points and joints"""
    p0 = np.array(p, float); c0 = np.array(chain, float); q, c = p0.copy(), c0.copy(); un = lambda a: a / np.linalg.norm(a); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L = np.linalg.norm(c0[3] - c0[0]); soft = soft * L; ax = un(np.cross(un(c0[3] - c0[0]), np.array(palm, float)))
    def turn(x, o, th): d = x - o; C, S = np.cos(th)[:, None], np.sin(th)[:, None]; return o + d * C + np.cross(np.broadcast_to(ax, d.shape), d) * S + (d @ ax)[:, None] * ax * (1 - C)
    for i in range(3): th = np.radians(degrees[i]); q = turn(q, c[i], th * st((p0 - c0[i]) @ un(c0[i + 1] - c0[i]), -soft, soft)); c[i + 1:] = turn(c[i + 1:], c[i], np.full(3 - i, th))
    if tip:
        u = un(c0[2] - c0[1]); t = (p0 - c0[1]) @ u / np.linalg.norm(c0[2] - c0[1]); m = (t > .35) & (t < .85); r = np.median(np.linalg.norm(p0[m] - c0[1] - np.outer((p0[m] - c0[1]) @ u, u), axis=1)); e = c[3] - un(c[3] - c[2]) * r * .75; a = np.clip((q - c[2]) @ (e - c[2]) / ((e - c[2]) @ (e - c[2])), 0, 1); on = c[2] + a[:, None] * (e - c[2]); d = q - on; w = tip * st((p0 - c0[2]) @ (c0[3] - c0[2]) / ((c0[3] - c0[2]) @ (c0[3] - c0[2])), .05, .45)
        q += (on + d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None] * r * (1 - .1 * a[:, None]) - q) * w[:, None]
    return q, c
def body_line(o, heights, side=None, thick=.18):
    """middle of a part from the side (y) at some heights: put shoulder, hip, knee and ankle under each other with it. side = only what lies further out than this (an arm)"""
    v = co(o); out = []
    for z in heights: q = v[np.abs(v[:, 2] - z) < thick]; q = q if side is None else q[np.abs(q[:, 0]) > side]; out.append(float((q[:, 1].min() + q[:, 1].max()) / 2) if len(q) else float("nan"))
    return out
def stand_straight(objects, shift):
    """moves everything forwards or backwards by its height: shift = [(z, move in y), ...], softly in between. All layers at one height move together, so none goes through another. Give it body, clothes, outlines and lines together. Arms: build them again at their new place, pushing them bends the shoulder"""
    t = sorted(shift); g = np.linspace(t[0][0], t[-1][0], 900); y = np.interp(g, *zip(*t)); h = np.hanning(71); h /= h.sum(); y = np.convolve(np.pad(y, 35, mode="edge"), h, "valid")
    for o in objects: m = np.array(o.matrix_world); v = np.array([p.co for p in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; v[:, 1] += np.interp(v[:, 2], g, y); n = np.linalg.inv(m); put(o, v @ n[:3, :3].T + n[:3, 3])
class Leg:
    """a dressed leg that bends without a skeleton: every cross-section stays as it is and is turned and moved along the centre line, so trousers, boot, shoe and seams stay together.
    line = [(z, x, y), ...] centre from the hip down to the sole; knee, ankle = heights. thigh, shin = degrees forwards (-y), side = degrees outwards for +x, stretch about 1"""
    def __init__(s, line, knee, ankle, thigh=0., shin=0., side=0., stretch=1., drop=0., n=500):
        t = np.array(sorted(line, reverse=True), float); s.z = np.linspace(t[0, 0], t[-1, 0], n); s.c = np.stack([np.interp(-s.z, -t[:, 0], t[:, i]) for i in (1, 2)], 1); L = s.z[0] - s.z[-1]
        ss = lambda a: (lambda q: q * q * (3 - 2 * q))(np.clip(a, 0, 1)); h = s.z[0] - s.z; k_, a_ = s.z[0] - knee, s.z[0] - ankle
        e = ss(h / (.15 * L)) * (1 - ss((h - a_ + .085 * L) / (.085 * L))); s.a = np.radians(thigh + (shin - thigh) * ss((h - k_ + .08 * L) / (.16 * L))) * e; s.b = np.radians(side) * e
        dx, dy = np.gradient(s.c[:, 0]), np.gradient(s.c[:, 1]); d = np.full(n, stretch * L / (n - 1)); down = d * np.cos(s.b) - dx * np.sin(s.b); X = dx * np.cos(s.b) + d * np.sin(s.b); F = -dy * np.cos(s.a) + down * np.sin(s.a); P = down * np.cos(s.a) + dy * np.sin(s.a)
        s.C = np.stack([s.c[0, 0] + np.r_[0, np.cumsum(X[1:])], s.c[0, 1] - np.r_[0, np.cumsum(F[1:])], s.z[0] - drop - np.r_[0, np.cumsum(P[1:])]], 1)
    def at(s, z): return np.array([np.interp(-z, -s.z, s.C[:, i]) for i in range(3)])
    def move(s, v):
        v = np.asarray(v, float); f = lambda q: np.interp(-v[:, 2], -s.z, q); a, b = f(s.a), f(s.b); x = v[:, 0] - f(s.c[:, 0]); fw = -(v[:, 1] - f(s.c[:, 1])); p = np.clip(v[:, 2], s.z[-1], s.z[0]) - v[:, 2]
        X = x * np.cos(b) + p * np.sin(b); dn = p * np.cos(b) - x * np.sin(b); return np.stack([f(s.C[:, 0]) + X, f(s.C[:, 1]) - (fw * np.cos(a) + dn * np.sin(a)), f(s.C[:, 2]) - (dn * np.cos(a) - fw * np.sin(a))], 1)
    @staticmethod
    def to(target, line, knee, ankle, drop=0., carries=False):
        """finds the angles that bring the ankle to target (x, y, z). carries = the straight leg that carries the weight, else the knee bends"""
        mk = (lambda q: Leg(line, knee, ankle, q[0], q[0], q[1], q[2], drop)) if carries else (lambda q: Leg(line, knee, ankle, q[0], q[1], q[2], 1., drop)); q = np.array([0., 0., 1.] if carries else [9., -4., 0.])
        for _ in range(50): y = mk(q).at(ankle) - target; J = np.stack([(mk(q + e).at(ankle) - target - y) / e.max() for e in np.diag([1e-3, 1e-3, 1e-5 if carries else 1e-3])], 1); q = q - np.linalg.lstsq(J, y, rcond=None)[0]
        l = mk(q); l.angles = q; return l
def swept_ring(name, front, side, back, mat, centre=(0, 0), n=220, m=72, wave=0., line=0.):
    """one cloth round a body (scarf, cowl, hood edge): a closed profile swept round, given in front, at the side and behind as [(distance from the centre, z), ...] with the same number of points in the same order: inner edge, top, upper roll, crease, lower roll, underside. Read them from the front and the side picture; the crease lies deeper than both rolls. wave = height of soft irregular waves"""
    def prof(P): P = np.array(P, float); k = len(P); q = spline(np.r_[P[-3:], P, P[:4]], (k + 6) * 24 + 1)[72:72 + k * 24 + 1]; t = np.linspace(0, 1, m + 1)[:-1]; u = np.linspace(0, 1, len(q)); return np.stack([np.interp(t, u, q[:, i]) for i in (0, 1)], 1)
    if not len(front) == len(side) == len(back): raise ValueError("swept_ring: the three profiles need the same number of points")
    f, s, b = prof(front), prof(side), prof(back); V = []
    for i in range(n):
        a = 2 * math.pi * i / n; c, d = math.cos(a), math.sin(a); e = f if c > 0 else b; w = abs(c) ** 1.7; z = s[:, 1] * (1 - w) + e[:, 1] * w + wave * (.58 * math.sin(3 * a + .8) + .42 * math.sin(5 * a)) * (.5 + .5 * np.sin(np.linspace(0, 2 * np.pi, m))); V.append(np.stack([centre[0] + s[:, 0] * np.sign(d) * abs(d) ** .92, centre[1] - e[:, 0] * np.sign(c) * abs(c) ** .95, z], 1))
    return mesh(name, np.concatenate(V), [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)], mat, line)


class TiedHair:
    """long hair that is tied back, in TWO FLOWS: combed hair from the hairline to the tie, front hair from the crown down to fringe and side locks. Every strand is a real form.
    form = [(height, half width, front, back), ...] of the OUTER form of the hair, read on the front and the side picture, from the lowest lock up to the crown (there nearly 0). Places are (A, z): A = way round in degrees, 0 = forehead, + = the figure's left. avoid = head, scarf ...: no lock goes through them"""
    def __init__(s, head, form, avoid=()):
        T = np.array(sorted(form), float); s.z, s.top = T[:, 0], T[-1, 0]; s.t = [table(T[:, 0], T[:, i]) for i in (1, 2, 3)]; s.head = tree(head); s.av = [s.head] + [tree(o) for o in avoid]
    def at(s, A, z):
        a = np.radians(A); c = np.cos(a); w, f, b = (np.asarray(q(np.clip(z, s.z[0], s.top)), float) for q in s.t); return np.stack([w * np.sin(a), -c * np.where(c > 0, f, b), np.broadcast_to(np.asarray(z, float), np.shape(w * a))], -1)
    def out(s, A, z): n = np.cross(s.at(A + .5, z) - s.at(A - .5, z), s.at(A, z + .02) - s.at(A, z - .02)); return n / np.maximum(np.linalg.norm(n, axis=-1), 1e-9)[..., None]
    def strand(s, name, left, tip, right, mat, to=None, base=0., h=.16, bend=0., over=.12, late=2.4, n=110, k=25):
        """left, right = notches beside the point, where the strand gets free of its neighbours; tip = its end. bend sweeps the point sideways (- to the figure's right). to = real place (x, y, z) of the end when a lock leaves the form. The upper half stays calm: strands show towards their points, on the crown they are one surface"""
        (A0, z0), (At, zt), (A1, z1) = left, tip, right; w = A1 - A0; zz = np.linspace(s.top - .02, zt, 500); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.at(np.full(500, (A0 + A1) / 2), zz), axis=0), axis=1))]; q = np.linspace(0, 1, n); z = np.interp(q * l[-1], l, zz); ln = lambda v: np.interp(-v, -zz, l); g = np.hanning(31); g /= g.sum(); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
        def edge(A, zn, p): zn = max(zn, zt + .15); return np.convolve(np.pad(np.where(z > zn, A, A + (At - A) * np.clip((q * l[-1] - ln(zn)) / (l[-1] - ln(zn)), 0, 1) ** p), 15, mode="reflect", reflect_type="odd"), g, "valid")
        L = edge(A0 - over * w, z0, .86 * math.exp(-bend)); R = np.maximum(edge(A1 + over * w, z1, .86 * math.exp(bend)), L + 1e-3); m_ = (L + R) / 2; d = (R - L) / 2 * np.where(q > .985, np.clip((1 - q) / .015, .02, 1), 1); u = np.linspace(-1, 1, k); X = np.r_[u, u[1:-1][::-1]]; m = len(X); A = m_[:, None] + d[:, None] * X; Z = z[:, None] * np.ones(m); P, N = s.at(A, Z), s.out(A, Z); hh = np.minimum(h, .42 * np.linalg.norm(P[:, 0] - P[:, k - 1], axis=1))[:, None]; c = (.1 + .9 * st(q, .38, .82))[:, None]; top = np.r_[np.ones(k), np.zeros(k - 2)] > 0
        P = P + N * (base * st(q, .25, .7)[:, None] + hh * c * np.where(top, 1 - np.abs(X) ** 2.4, -.45 * (1 - X ** 2)) - .1 + hh * (1 - c) * .55)[..., None]
        if to is not None: P = P + ((np.array(to, float) - P[-1].mean(0)) * (np.clip((q - .25) / .75, 0, 1) ** late)[:, None])[:, None]
        for T in s.av:                                         # push out what would go through skin, ear or cloth, softly along the whole strand
            e = np.zeros(n)
            for i in range(n):
                for j in range(0, k, 3): c0 = np.array([0, 0, P[i, j, 2]]); v = P[i, j] - c0; r = np.linalg.norm(v); v /= r; x = T.ray_cast(Vector(c0 + v * 9), Vector(-v))[0]; e[i] = max(e[i], np.linalg.norm(np.array(x) - c0) + .05 + .4 * hh[i, 0] - r) if x else e[i]
            e = np.max([np.pad(e, 9, mode="edge")[t:t + n] for t in range(19)], 0)      # widest push first, then soft: softening alone lets the lock sink in
            v = P * [1, 1, 0]; P = P + v / np.maximum(np.linalg.norm(v, axis=-1), 1e-9)[..., None] * np.convolve(np.pad(e, 9, mode="edge"), np.hanning(19) / np.hanning(19).sum(), "valid")[:, None, None]
        o = outward(mesh(name, P.reshape(-1, 3), grid(n, m) + caps(n, m), mat)); o.data.attributes.new("fn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", N.reshape(-1, 3).astype(np.float32).ravel()); return o
    def combed(s, name, tie, hairline, mat, centre, strands=30, under=.13, h=.13, hole=.2, seed=1, n=900, m=80):
        """tie = (x, y, z) of the place where the hair is bound. hairline = [(A 0..180, z)] on the skin, both sides alike, keep it clear of the ear. Rounded strands of different width and height, flat at the tie, down to the skin at the edge"""
        C, rn = np.array(centre, float), np.random.default_rng(seed); st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); p = np.linspace(-180, 180, n, endpoint=False); H = sorted(hairline); zh = np.interp(np.abs(p), *zip(*H)); g = np.hanning(25); g /= g.sum(); zh = np.convolve(np.r_[zh[-12:], zh, zh[:12]], g, "valid"); E = []
        for a, z in zip(np.radians(p), zh): d = Vector((math.sin(a), -math.cos(a), 0)); E.append(s.head.ray_cast(Vector((0, 0, z)) + d * 9, -d)[0][:])
        E = np.array(E) - C; re = np.linalg.norm(E, axis=1); E /= re[:, None]; t0 = np.array(tie, float) - C; t0 /= np.linalg.norm(t0); om = np.arccos(np.clip(E @ t0, -1, 1)); q = np.linspace(0, 1, m); f = (hole / om)[:, None] * (1 - q) + q; d = (np.sin((1 - f) * om[:, None]) / np.sin(om)[:, None])[..., None] * t0 + (np.sin(f * om[:, None]) / np.sin(om)[:, None])[..., None] * E[:, None]; lo, hi = np.zeros((n, m)), np.full((n, m), 9.)
        for _ in range(34):
            r = (lo + hi) / 2; x = C + d * r[..., None]; zc = np.clip(x[..., 2], s.z[0], s.top); w, fr, bk = (np.asarray(t(zc.ravel()), float).reshape(n, m) for t in s.t); ins = (x[..., 2] < s.top) & ((x[..., 0] / w) ** 2 + (x[..., 1] / np.where(x[..., 1] < 0, fr, bk)) ** 2 < 1); lo, hi = np.where(ins, r, lo), np.where(ins, hi, r)
        def skin(v): x = s.head.ray_cast(Vector(C + v * (.8 if v[2] < .2 and v[1] > .35 else 9)), Vector(v if v[2] < .2 and v[1] > .35 else -v))[0]; return np.linalg.norm(np.array(x) - C) if x else np.nan
        rs = np.array([[skin(v) for v in row[::5]] for row in d[::5]]); rs = np.where(np.isnan(rs), np.nanmedian(rs), rs); rs = np.stack([np.interp(np.arange(m), np.arange(m)[::5], v) for v in rs]); rs = np.stack([np.interp(np.arange(n), np.r_[np.arange(n)[::5], n], np.r_[rs[:, j], rs[0, j]]) for j in range(m)], 1)
        b = st(q, .32, .95); lay = .045 * (1 - q ** 6) - .012; r = np.maximum((lo - under) * (1 - b) + (rs + lay) * b, rs + lay + .1 * (1 - b)); r[:, -1] = re - .02; wd = rn.uniform(.7, 1.4, strands); bd = np.r_[0, np.cumsum(wd)] / wd.sum() * 360 - 180; i = np.clip(np.searchsorted(bd, p, side="right") - 1, 0, strands - 1); u = (p - bd[i]) / (bd[i + 1] - bd[i]) * 2 - 1; lev = rn.permutation(np.resize([0, .05, .02, .07, .035], strands))
        off = (h * (1 - np.abs(u) ** 2.4) + lev[i] * st(1 - np.abs(u), 0, .16))[:, None] * (.15 + .85 * st(q, .05, .45)) * (1 - .8 * st(q, .7, 1)); V = np.concatenate([C + d * (r + off)[..., None], C + d[:, -1:] * (re - .16)[:, None, None]], 1).transpose(1, 0, 2); N = np.concatenate([d, d[:, -1:]], 1).transpose(1, 0, 2); o = outward(mesh(name, V.reshape(-1, 3), grid(m + 1, n), mat)); o.data.attributes.new("fn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", N.reshape(-1, 3).astype(np.float32).ravel()); return o
    def swing(s, name, line, strands, mat, n=170, k=25):
        """ponytail as ONE swing. line = [(y, z, half thickness, half width), ...]: its middle line rises from the tie, goes over the top and falls, read on the side picture (y, z, thickness) and the back picture (width). strands = [(way round in degrees: 0 = outside, 180 = inside, half its width in degrees, height of its point, place of the point or None, distance from the form), ...]: every strand starts at the tie and ends at its own height. Behind everything in avoid"""
        T = spline(line, 900); L = np.r_[0, np.cumsum(np.hypot(*np.diff(T[:, :2], axis=0).T))]; dt = np.gradient(T[:, :2], L, axis=0); dt /= np.linalg.norm(dt, axis=1)[:, None]; top = int(T[:, 1].argmax()); out = []; st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
        for i, (mid, half, zt, to, base) in enumerate(strands):
            q = np.linspace(0, 1, n); e = float(np.interp(-zt, -T[top:, 1], L[top:])); l = .02 * L[-1] + (e - .02 * L[-1]) * q; r = np.clip((e - l) / (.3 * L[-1]), 0, 1); w = np.maximum(np.radians(half) * 1.14 * (1 - (1 - r) ** 2.1) ** .9, .004); u = np.linspace(-1, 1, k); X = np.r_[u, u[1:-1][::-1]]; m = len(X); up = np.r_[np.ones(k), np.zeros(k - 2)] > 0; A = math.radians(mid) + math.radians((-1) ** i * 4) * np.sin(np.pi * q)[:, None] + w[:, None] * X
            y, z, d, b = (np.interp(l, L, T[:, j])[:, None] for j in range(4)); ty, tz = (np.interp(l, L, dt[:, j])[:, None] for j in (0, 1)); P = np.stack([b * np.sin(A), y - tz * d * np.cos(A), z + ty * d * np.cos(A)], -1); N = np.stack([np.sin(A) / b, -tz * np.cos(A) / d, ty * np.cos(A) / d], -1); N /= np.linalg.norm(N, axis=-1)[..., None]; hh = np.minimum(.15, .4 * np.linalg.norm(P[:, 0] - P[:, k - 1], axis=1))[:, None] * (.42 + .58 * st(q, .12, .5))[:, None]; P = P + N * (base * st(q, .15, .45)[:, None] + hh * np.where(up, 1 - np.abs(X) ** 2.4, -.5 * (1 - X ** 2)) - .06)[..., None]
            if to is not None: P = P + ((np.array(to, float) - P[-1].mean(0)) * ((1 - r) ** 1.8)[:, None])[:, None]
            f = np.zeros(n)
            for a in range(n):
                for j in range(0, m, 3):
                    for t in s.av: h = t.ray_cast(Vector((P[a, j, 0], 99, P[a, j, 2])), Vector((0, -1, 0)))[0]; f[a] = max(f[a], h.y + .05 - P[a, j, 1]) if h and P[a, j, 1] > 0 else f[a]
            f = np.max([np.pad(f, 12, mode="edge")[t:t + n] for t in range(25)], 0); g = np.hanning(25); P[..., 1] += np.convolve(np.pad(f, 12, mode="edge"), g / g.sum(), "valid")[:, None]; o = outward(mesh(name, P.reshape(-1, 3), grid(n, m) + caps(n, m), mat)); o.data.attributes.new("fn", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", N.reshape(-1, 3).astype(np.float32).ravel()); out.append(o)
        return out


# ---- layers of clothes, combed-back hair, beard, ear (learned on a grown man in vest, rolled sleeves and boots)
def cut_line(o, field, calm=14, jump=4.):
    """like cut_open, but cuts exactly where field(points) is 0: every crossed edge gets a point on the line, points close to it move onto it. No teeth, whatever the mesh. jump = a bigger difference than this along one edge is a border between two rules of the field, not a line"""
    f = np.asarray(field(co(o)), float); b = bmesh.new(); b.from_mesh(o.data); lay = b.verts.layers.float.new("f"); snap = {}
    for q, x in zip(b.verts, f): q[lay] = x
    hit = lambda e: e.verts[0][lay] * e.verts[1][lay] < 0 and abs(e.verts[0][lay] - e.verts[1][lay]) < jump
    for e in b.edges:
        if hit(e):
            p, q = e.verts; t = p[lay] / (p[lay] - q[lay])
            for w, s, r in ((p, t, q), (q, 1 - t, p)):
                if s < .42 and (w not in snap or s < snap[w][0]): snap[w] = (s, r.co.copy(), w.co.copy())
    for w, (s, c1, c0) in snap.items(): w.co = c0 + (c1 - c0) * s; w[lay] = 0.
    for e in list(b.edges):
        if hit(e): p, q = e.verts; w = bmesh.utils.edge_split(e, p, p[lay] / (p[lay] - q[lay]))[1]; w[lay] = 0.
    bmesh.ops.connect_verts(b, verts=[q for q in b.verts if q[lay] == 0.]); bmesh.ops.delete(b, geom=[q for q in b.verts if q[lay] < -1e-6], context="VERTS"); bmesh.ops.triangulate(b, faces=[p for p in b.faces if len(p.verts) > 4])
    for _ in range(3): bmesh.ops.delete(b, geom=[p for p in b.faces if sum(e.is_boundary for e in p.edges) >= len(p.edges) - 1], context="FACES"); bmesh.ops.delete(b, geom=[q for q in b.verts if not q.link_faces], context="VERTS")
    b.verts.layers.float.remove(lay); b.to_mesh(o.data); b.free(); o.data.update(); return clean_edge(o, calm)
def binding(o, mat, r=.06, where=None, out=0., least=30, name="Border"):
    """a narrow sewn border along every open edge of a cloth: it hides the cut and gives the edge thickness. where(points) picks edges. Call it BEFORE the cloth gets its thickness. Returns the borders"""
    b = bmesh.new(); b.from_mesh(o.data); b.normal_update(); nb = {}; seen = set(); res = []
    for e in b.edges:
        if e.is_boundary: p, q = e.verts; nb.setdefault(p, []).append(q); nb.setdefault(q, []).append(p)
    for p0 in list(nb):
        if p0 in seen: continue
        L = [p0]; seen.add(p0)
        while True:
            q = next((x for x in nb[L[-1]] if x not in seen), None)
            if q is None: break
            L.append(q); seen.add(q)
        if len(L) < least: continue
        P, N = (np.array([getattr(q, a)[:] for q in L]) for a in ("co", "normal")); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]; n = max(60, int(d[-1] / (1.15 * r))); t = np.linspace(0, d[-1], n, endpoint=False); w = np.hanning(9); w /= w.sum()
        sm = lambda A: np.stack([np.convolve(np.r_[c[-4:], c, c[:4]], w, "valid") for c in (np.interp(t, d, np.r_[A[:, i], A[:1, i]]) for i in range(3))], 1); C, Q = sm(P), sm(N); Q /= np.linalg.norm(Q, axis=1)[:, None]
        if where is not None and not where(C): continue
        g = np.roll(C, -1, 0) - np.roll(C, 1, 0); g /= np.linalg.norm(g, axis=1)[:, None]; S = np.cross(g, Q); C = C + Q * out; V = np.stack([C + S * math.cos(a) * r * 1.5 + Q * math.sin(a) * r for a in np.linspace(0, 2 * np.pi, 11)[:-1]], 1).reshape(-1, 3)
        x = outward(mesh(name, V, [(i * 10 + j, i * 10 + (j + 1) % 10, ((i + 1) % n) * 10 + (j + 1) % 10, ((i + 1) % n) * 10 + j) for i in range(n) for j in range(10)], mat)); x.data.polygons.foreach_set("use_smooth", [True] * len(x.data.polygons)); res.append(x)
    b.free(); return res
def lay_over(o, inner, gap=.18, rounds=5, where=None, reach=1.2):
    """an outer layer lies outside the inner one everywhere, softly. inner must be ONE skin that faces outwards (before it gets thickness) and the part it really lies on: measure a vest on the shirt WITHOUT sleeves, or the armhole is pushed out by the arm. where = points that may move. Returns how many points were still too deep in the last round"""
    T = tree(inner); E = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); n_ = np.maximum(np.bincount(E.ravel(), minlength=len(o.data.vertices)), 1)[:, None]; c = 0
    for _ in range(rounds):
        v = co(o); mv = np.zeros_like(v); c = 0
        for i in (range(len(v)) if where is None else np.where(where)[0]):
            q, n, _, _ = T.find_nearest(Vector(v[i]), reach)
            if q is not None:
                h = (Vector(v[i]) - q).dot(n)
                if h < gap: mv[i] = np.array(n) * (gap - h); c += 1
        w = mv.copy(); l = np.linalg.norm(mv, axis=1)
        for _ in range(6): s = np.zeros_like(w); np.add.at(s, E[:, 0], w[E[:, 1]]); np.add.at(s, E[:, 1], w[E[:, 0]]); w = s / n_; k = l > np.linalg.norm(w, axis=1); w[k] = mv[k]
        put(o, v + w)
    return c
def turned_edge(name, mat, centre, half, prof, tilt=(0, 0), n=96, wave=0., seed=1):
    """a turned-back edge (rolled sleeve, boot top): the closed profile [(outwards, z), ...] led round an oval with half axes half = (x, y). tilt = how much lower the edge gets towards +x and +y, wave = cloth is never an exact ring"""
    ph = np.random.default_rng(seed).uniform(0, 6.28, 4); P = spline(np.array(list(prof) + [prof[0]], float), 4 * len(prof) + 1)[:-1]; k = len(P); V = []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        s, c = math.sin(a), math.cos(a); wv = wave * (math.sin(3 * a + ph[0]) + .6 * math.sin(5 * a + ph[1]))
        for j, (o_, z) in enumerate(P): u = 2 * np.pi * j / k; V.append((centre[0] + (half[0] + o_ + wv * math.sin(u + ph[2])) * s, centre[1] - (half[1] + o_ + .6 * wv * math.cos(2 * u + ph[3])) * c, centre[2] + z - tilt[0] * s + tilt[1] * c + .8 * wv * math.sin(2 * a + ph[2])))
    o = outward(mesh(name, V, [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)], mat)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def swept_lock(name, pts, w, skin, hull, centre, mat, h=.10, base=-.02, rise=.2, start=.35, full=.4, end=1.3, fly=0., n=100, k=23):
    """a lock of combed-back hair. pts = rough places from the hairline to the tip, they are laid on the form: skin and hull are trees (head, outer form of the hair). It starts in the skin, rises within the share rise, bends with the head across its width w and runs out in a point. fly = how far the tip leaves the head, always in the direction of the flow: a tip that stands upright looks like a horn"""
    un = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1), 1e-9)[..., None]; st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); C = np.array(centre, float)
    def rad(t, d): q = t.ray_cast(Vector(C), Vector(d))[0]; return np.nan if q is None else np.linalg.norm(np.array(q) - C)
    P = spline(np.array(pts, float), n); t = np.linspace(0, 1, n); d = un(P - C); rh = np.array([rad(hull, x) for x in d]); rs = np.array([rad(skin, x) for x in d]); rs = np.where(np.isnan(rs), rh - .2, rs); up = st(t, 0, rise); r = (rs - .05) * (1 - up) + np.maximum(rh + base, rs + .08) * up + fly * np.clip((t - .52) / .48, 0, 1) ** 2
    M = C + d * r[:, None]; tg = un(np.gradient(M, axis=0)); nn = un(d - tg * (d * tg).sum(1)[:, None]); sd = np.cross(tg, nn); W = np.maximum(w * np.where(t < full, start + (1 - start) * st(t, 0, full), np.clip(1 - ((t - full) / (1 - full)) ** end, 0, 1) ** .85), .003)
    u = np.linspace(-1, 1, k); X = np.r_[u, u[1:-1][::-1]]; m = len(X); top = np.r_[np.ones(k), np.zeros(k - 2)] > 0; hh = np.minimum(h, .55 * W) * (.35 + .65 * st(t, 0, .2)); Q = M[:, None] + sd[:, None] * (W[:, None] * X)[..., None]; dq = un(Q - C); rr = np.array([[rad(hull, y) for y in x] for x in dq[:, :k]]); rr = np.concatenate([rr, rr[:, 1:-1][:, ::-1]], 1)
    Q = C + dq * (np.linalg.norm(Q - C, axis=-1) + np.nan_to_num(rr - rh[:, None]) * up[:, None] * .85)[..., None] + nn[:, None] * (hh[:, None] * np.where(top, 1 - np.abs(X) ** 2.2, -.30 * (1 - X ** 2)))[..., None]
    o = outward(mesh(name, Q.reshape(-1, 3), grid(n, m) + caps(n, m), mat)); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def skin_hair(head, field, mat, near=None, thick=.08, soft=.13, jag=.035, cuts=2, name="Beard"):
    """beard, stubble, sideburns: no separate shell but the skin itself, made finer and lifted. field(points, normals) = distance to the edge of the hairy area in units, + inside (read it on the front view near the middle, on the side view at the cheek). It grows from nothing at the edge to thick, a number or a function (points, normals); jag = little points at the edge. near(points) limits the work"""
    st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); q = head.copy(); q.data = head.data.copy(); bpy.context.scene.collection.objects.link(q); b = bmesh.new(); b.from_mesh(q.data)
    if near is not None: b.verts.ensure_lookup_table(); k = np.asarray(near(co(q)), bool); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.where(~k)[0]], context="VERTS")
    if cuts: bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=cuts, use_grid_fill=True, smooth=.6)
    b.normal_update(); v = np.array([p.co[:] for p in b.verts]); n = np.array([p.normal[:] for p in b.verts]); b.verts.index_update(); F = [tuple(p.index for p in f.verts) for f in b.faces]; b.free(); bpy.data.objects.remove(q)
    a = np.degrees(np.arctan2(v[:, 0], -v[:, 1])); m = np.asarray(field(v, n), float) + jag * (2 * np.abs((a / 3.1 + v[:, 2] * 1.7) % 1 * 2 - 1) - 1); keep = [f for f in F if all(m[i] > 0 for i in f)]; ix = np.unique(np.concatenate([list(f) for f in keep])); mp = -np.ones(len(v), int); mp[ix] = np.arange(len(ix)); th = thick(v, n) if callable(thick) else thick
    o = mesh(name, (v + n * (.012 + th * st(m, 0, soft))[:, None])[ix], [tuple(mp[list(f)]) for f in keep], mat); o.data.polygons.foreach_set("use_smooth", [True] * len(keep)); return o
def ear_shade(head, box, name="fn", share=11, lit=(.35, -.85, .45), dark=(.3, .75, -.6), calm=.15):
    """calm light on the ears: only the deep bowl and the back lie in shade. Depth = the way outwards to the hull of the ear (not the nearest side: the ear is thin, that may be its back), averaged, so many small folds make no patches. box(points) = the ears; share = per cent of the ear in shade. Writes the light normals into the attribute name (made from the normals of the head if it is missing). Returns the share for both ears"""
    v = co(head); own = np.zeros(len(v) * 3, np.float32); head.data.vertices.foreach_get("normal", own); own = own.reshape(-1, 3); at = head.data.attributes.get(name)
    if at is None: at = head.data.attributes.new(name, "FLOAT_VECTOR", "POINT"); f = own.copy()
    else: f = np.zeros(len(v) * 3, np.float32); at.data.foreach_get("vector", f); f = f.reshape(-1, 3)
    er = np.asarray(box(v), bool); res = []
    for s in (1, -1):
        ix = np.where(er & (v[:, 0] * s > 0))[0]
        if len(ix) < 20: continue
        b = bmesh.new(); [b.verts.new(p) for p in v[ix]]; bmesh.ops.convex_hull(b, input=b.verts[:]); T = BVHTree.FromBMesh(b); ray = Vector((s, -.3, 0)).normalized(); d = np.array([T.ray_cast(Vector(p) + ray * 1e-4, ray)[3] or 0. for p in v[ix]]); b.free(); m = np.empty(len(ix))
        for a in np.array_split(np.arange(len(ix)), max(1, len(ix) // 1500)): w = np.exp(-(np.linalg.norm(v[ix][a][:, None] - v[ix][None], axis=2) / calm) ** 2); m[a] = (w @ d) / w.sum(1)
        c = np.clip((m - np.percentile(m, 100 - share)) / .008, 0, 1) * (own[ix, 0] * s > -.15); l, k = (np.array(q) * [s, 1, 1] for q in (lit, dark)); q = l * (1 - c)[:, None] + k * c[:, None]; q /= np.linalg.norm(q, axis=1)[:, None]; q[own[ix, 0] * s * .6 - own[ix, 1] * .8 < -.30] = k / np.linalg.norm(k); f[ix] = q; res.append(float((c > .5).mean()))
    at.data.foreach_set("vector", f.astype(np.float32).ravel()); return res
def round_line(name, points, on, mat, r=.022, lift=.006, ends=(.2, .8), mirror=True, n=150, rounds=3):
    """a drawn line that is equally strong from EVERY angle: a thin round thread on the skin instead of a flat ribbon, which gets thin where the skin turns away (jaw, chin). points = its course, roughly; it is laid on the tree on and calmed. r = half thickness, ends = share of it at the start and at the end. Returns the parts, the figure's left one first"""
    L = spline(np.array(points, float), n)
    for _ in range(rounds): L = np.array([np.array(on.find_nearest(Vector(p))[0]) for p in L]); L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    N = np.array([np.array(on.find_nearest(Vector(p))[1]) for p in L]); g = np.hanning(15); g /= g.sum(); N = np.stack([np.convolve(np.pad(N[:, i], 7, mode="edge"), g, "valid") for i in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None]; P = L + N * lift; res = []
    for s in ((1, -1) if mirror else (1,)): o = tube(name, [tuple(p) for p in P * [s, 1, 1]], lambda t: r * float(np.interp(t, [0, .12, .9, 1], [ends[0], 1, 1, ends[1]])), mat, k=10, n=n); o.visible_shadow = False; res.append(o)
    return res
