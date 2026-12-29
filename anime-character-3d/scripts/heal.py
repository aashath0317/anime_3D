"""The model checks and repairs itself.
    blender -b her.blend -P heal.py -- check  [--character=character.json]                     what is wrong
    blender -b her.blend -P heal.py -- heal   [--character=character.json] [--save=out.blend]  repair, check again; the source file is never overwritten
    blender -b -P heal.py -- learn --rule=rule.json --bad=broken.blend --good=right.blend [--character=...]   a new fault becomes a rule, only after it has proved itself
    blender -b -P heal.py -- list | forget --id=<id>
In a build script: import heal; heal.heal("character.json") at the end, before saving.
Rules: faults.json. A rule names a MEASURE, the part it looks at, a limit and a REPAIR. Every repair is kept only if its fault gets smaller and nothing else gets worse."""
import bpy, bmesh, json, math, os, sys, re, datetime, hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); RULES = os.path.join(HERE, "..", "faults.json"); LOG = os.path.join(os.path.expanduser("~"), ".claude", "anime3d-lessons", "log.jsonl")
DEFAULT = {"parts": {"face": ["Face"], "teeth": ["Teeth"], "tongue": ["Tongue"], "iris": ["Eye iris", "Iris"], "solid parts": ["Face", "Eye", "Lash", "Brow", "Fringe", "Hair crown", "Side strand"], "lash": ["Lash"], "brow": ["Brow"], "bun": ["Bun", "Knot of hair"], "ponytail": ["Tail", "Ponytail"], "ear": ["Ear"], "scarf": ["Scarf"], "coat": ["Coat"], "hair": ["Hair", "Fringe", "Side strand"]},
           "layers": [], "ok": [], "hidden": [], "ignore": ["line", "light", "dark", "shade"], "view_keys": ["front", "side", "back", "nearR", "nearL", "swing"], "pose_keys": ["blink*", "smile*", "mouth*", "brow*", "frown", "grin", "smirk"], "states": [{"name": "at rest", "keys": {}}]}
# ---------------------------------------------------------------- the model as numbers
def character(path=None):
    c = json.loads(json.dumps(DEFAULT)); d = json.load(open(path, encoding="utf8")) if isinstance(path, str) and path else path or {}
    for k, v in d.items(): c[k] = {**c[k], **v} if isinstance(v, dict) else v
    return c
def fits(n, pats): return any(re.fullmatch(p.replace("*", ".*").replace("?", "."), n) for p in pats)
def objects(ch, part=None):
    L = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and len(o.data.vertices) and not any(q in o.name for q in ch["ignore"])]; return L if part in (None, "all") else [o for o in L if any(o.name.startswith(p) for p in ch["parts"].get(part, [part]))]
def read(b): a = np.empty(len(b) * 3, np.float32); b.foreach_get("co", a); return a.reshape(-1, 3).astype(float)
def keys(o): return o.data.shape_keys.key_blocks if o.data.shape_keys else []
def base(o): return read(keys(o)[0].data) if len(keys(o)) else read(o.data.vertices)
def shape(o, st=None, world=True):
    v = b = base(o)
    for k in keys(o)[1:]:
        w = (st or {}).get(k.name, 0)
        if w: v = v + w * (read(k.data) - b)
    return v @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation) if world else v
def write(o, d, st=None):
    """moves points by d (space of the object). without a state: in every shape; with one: only in its strongest key"""
    SIG.pop(o.name, None)
    st = {k: w for k, w in (st or {}).items() if k in [q.name for q in keys(o)] and abs(w) > .2}; put = lambda b, a: b.foreach_set("co", a.astype(np.float32).ravel())
    if st: k = max(st, key=lambda q: abs(st[q])); b = keys(o)[k]; put(b.data, read(b.data) + d / st[k])
    else:
        for b in keys(o): put(b.data, read(b.data) + d)
        put(o.data.vertices, read(o.data.vertices) + d)
    o.data.update()
def faces(o): return [tuple(p.vertices) for p in o.data.polygons]
def edges(o): a = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get("vertices", a); return a.reshape(-1, 2)
SIG, TREES, SEEN = {}, {}, {}                                                      # what has not changed is not measured again
def sign(o):
    if o.name not in SIG: h = hashlib.md5(b"".join([read(k.data).astype(np.float32).tobytes() + k.name.encode() + str(round(k.value, 4)).encode() for k in keys(o)] or [read(o.data.vertices).astype(np.float32).tobytes()])); l = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", l); h.update(l.tobytes()); SIG[o.name] = h.hexdigest()
    return SIG[o.name]
def tree(L, st=None):
    names = {k.name for o in L for k in keys(o)}; id_ = (tuple((o.name, sign(o)) for o in L), tuple(sorted((k, w) for k, w in (st or {}).items() if k in names)))
    if id_ not in TREES: TREES[id_] = plant(L, st)
    return TREES[id_]
def plant(L, st):
    V, F = [], []
    for o in L: n = len(V); V += shape(o, st).tolist(); F += [tuple(i + n for i in f) for f in faces(o)]
    return BVHTree.FromPolygons(V, F)
def spread(d, e, n):                                                             # soft over the net of the part
    for _ in range(n): s = d.copy(); c = np.ones((len(d), 1)); np.add.at(s, e[:, 0], d[e[:, 1]]); np.add.at(s, e[:, 1], d[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); d = s / c
    return d
def closed(o): c = np.zeros(len(o.data.edges), int); [c.__setitem__(i, c[i] + 1) for p in o.data.polygons for i in [o.data.loops[l].edge_index for l in p.loop_indices]]; return len(c) and (c == 2).all()
def size(L, st=None): V = np.concatenate([shape(o, st) for o in L]); return np.ptp(V, 0)
def unit(ch): f = objects(ch, "face") or objects(ch); return float(size(f)[0])   # everything is measured in widths of the face
# ---------------------------------------------------------------- measures: fn(rule, character) -> [(value, where, objects, state)]
def m_broken(r, ch): return [(float((~np.isfinite(base(o))).any(1).sum() + sum(p.area < 1e-12 for p in o.data.polygons)), o.name, [o], None) for o in objects(ch, r.get("part"))]
def m_switched_on(r, ch): return [(max([abs(k.value) for k in keys(o)[1:] if not k.mute] or [0]), o.name, [o], None) for o in objects(ch, r.get("part")) if len(keys(o)) and not o.data.shape_keys.animation_data]
def m_inside_out(r, ch):
    R = []
    for o in objects(ch, r.get("part")):
        if not closed(o): continue
        v = shape(o); q = sum(np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]])) for f in faces(o) for i in range(1, len(f) - 1)); R.append((1. if q < 0 else 0., o.name, [o], None))
    return R
def inkline(o): w = o.name.lower(); return o.type == "MESH" and not o.hide_render and len(o.data.polygons) > 3 and ("line" in w or w.startswith(("seam", "ink"))) and np.isfinite(read(o.data.vertices)).all()
def m_lines_turned(r, ch):                                                       # a drawn line is a thin tube, its ends may be open; turned inside out only a hollow rim is seen
    R = []
    for o in bpy.data.objects:
        if inkline(o): v = base(o); v = v - v.mean(0); q = sum(np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]])) for f in faces(o) for i in range(1, len(f) - 1)); R.append((1. if q < 0 else 0., o.name, [o], None))
    return R
def m_rough(r, ch):                                                              # share of the edges that bend sharply on a skin that should be smooth. Rims of openings, crown and chin do not count
    R = []; u = unit(ch)
    for o in objects(ch, r.get("part")):
        v = base(o); F = faces(o); N = np.array([np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]) if len(f) == 3 else np.cross(v[f[2]] - v[f[0]], v[f[3]] - v[f[1]]) if len(f) == 4 else (0., 0., 0.) for f in F], float); L = np.linalg.norm(N, axis=1); N = N / np.maximum(L, 1e-12)[:, None]; E = {}
        for i, f in enumerate(F):
            for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(a, b), max(a, b)), []).append(i)
        P = [(e, l) for e, l in E.items() if len(l) == 2 and min(L[l[0]], L[l[1]]) > 1e-12]
        if not P: continue
        m = np.array([(v[e[0]] + v[e[1]]) / 2 for e, _ in P]); a = np.degrees(np.arccos(np.clip([N[l[0]] @ N[l[1]] for _, l in P], -1, 1))); rim = np.array([v[q] for q in {q for e, l in E.items() if len(l) == 1 for q in e}]); z0, z1 = v[:, 2].min(), v[:, 2].max(); k = (m[:, 2] < z1 - .12 * (z1 - z0)) & (m[:, 2] > z0 + .05 * (z1 - z0)) & (a > r.get("angle", 10))
        n = int(((m[:, 2] < z1 - .12 * (z1 - z0)) & (m[:, 2] > z0 + .05 * (z1 - z0))).sum()); ix = np.where(k)[0]; far = [i for i in ix if not len(rim) or ((rim - m[i]) ** 2).sum(1).min() > (.09 * u) ** 2]; R.append((len(far) / max(1, n), o.name, [o], None))
    return R
def m_slide(r, ch):                                                              # how far a part that sits on the bone travels between the views
    u = unit(ch); return [(float(np.linalg.norm((read(k.data) - base(o)).mean(0))) / u, f"{o.name} in view '{k.name}'", [o], {k.name: 1}) for o in objects(ch, r.get("part")) for k in keys(o)[1:] if fits(k.name, ch["view_keys"])]
def m_height_change(r, ch):                                                      # top and lower end over all view keys
    R = []; u = unit(ch)
    for o in objects(ch, r.get("part")):
        b = shape(o)[:, 2]
        for k in keys(o)[1:]:
            if fits(k.name, ch["view_keys"]): z = shape(o, {k.name: 1})[:, 2]; R.append((max(abs(z.max() - b.max()), abs(z.min() - b.min())) / u, f"{o.name} in view '{k.name}'", [o], {k.name: 1}))
    return R
def m_flat(r, ch):                                                               # thickness against height: volume / front area; an open sheet has none
    R = []
    for o in objects(ch, r.get("part")):
        s = np.ptp(shape(o), 0); v = shape(o); vol = abs(sum(np.dot(v[f[0]], np.cross(v[f[i]], v[f[i + 1]])) for f in faces(o) for i in range(1, len(f) - 1)) / 6) if closed(o) else 0.; ar = sum(np.linalg.norm(np.cross(v[f[i]] - v[f[0]], v[f[i + 1]] - v[f[0]])) / 2 for f in faces(o) for i in range(1, len(f) - 1)) / 2; R.append((vol / max(ar, 1e-9) / max(s[2], 1e-9), o.name, [o], None))
    return R
def m_height(r, ch): u = unit(ch); return [(float(size([o])[2]) / u, o.name, [o], None) for o in objects(ch, r.get("part"))]
def m_width(r, ch): u = unit(ch); return [(float(size([o])[0]) / u, o.name, [o], None) for o in objects(ch, r.get("part"))]
def folded(o, k):
    a, b = shape(o), shape(o, {k: 1}); t = np.array([f[:3] for f in faces(o)]); n = lambda v: np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); p, q = n(a), n(b); l = np.linalg.norm(p, axis=1) * np.linalg.norm(q, axis=1); return t, (np.where(l > 1e-14, (p * q).sum(1) / np.maximum(l, 1e-14), 1) < -.2)
def m_folded(r, ch): return [(float(f.mean()), f"{o.name} in pose '{k.name}'", [o], {k.name: 1}) for o in objects(ch, r.get("part")) for k in keys(o)[1:] if fits(k.name, r.get("keys") or ch["pose_keys"]) for _, f in [folded(o, k.name)]]
def m_stretched(r, ch):                                                          # the longest pull of an edge, without the outermost 2 %
    R = []
    for o in objects(ch, r.get("part")):
        e = edges(o); a = shape(o); la = np.linalg.norm(a[e[:, 0]] - a[e[:, 1]], axis=1); m = np.median(la) if len(la) else 1
        for k in keys(o)[1:]:
            if fits(k.name, r.get("keys") or ch["pose_keys"]) and len(e): b = shape(o, {k.name: 1}); lb = np.linalg.norm(b[e[:, 0]] - b[e[:, 1]], axis=1); R.append((float(np.percentile((lb + .1 * m) / (la + .1 * m), 98)), f"{o.name} in pose '{k.name}'", [o], {k.name: 1}))
    return R
def pairs(ch): L = ch["layers"]; ok = {frozenset(p.split("+")) for p in ch["ok"]}; return [(a, b) for i, a in enumerate(L) for b in L[i + 1:] if frozenset((a, b)) not in ok]
def m_crossing(r, ch):                                                           # layers from inside to outside
    R = []
    for st in ch["states"]:
        T = {p: tree(L, st["keys"]) for p in ch["layers"] for L in [objects(ch, p)] if L}
        R += [(float(len(T[a].overlap(T[b]))), f"{b} goes through {a}, {st['name']}", (objects(ch, a), objects(ch, b)), st["keys"]) for a, b in pairs(ch) if a in T and b in T]
    return R
def under(o, T, st, gap, deep):
    v = shape(o, st); d = np.zeros_like(v)
    for i, q in enumerate(v):
        p, n, _, l = T.find_nearest(Vector(q))
        h = None if p is None else (Vector(q) - p).dot(n)
        if h is not None and l < deep and h < gap: d[i] = np.array(n) * (gap - h)               # straight out, never along the surface
    return d
def m_sunk(r, ch):                                                               # share of a part that lies under the surface it belongs on
    R = []; u = unit(ch)
    for st in ch["states"]:
        S = objects(ch, r["against"]); T = tree(S, st["keys"]) if S else None
        for o in [q for q in objects(ch, r["part"]) if q.name not in ch["hidden"]] if T else []: d = under(o, T, st["keys"], 0., .12 * u); R.append((float((np.abs(d).sum(1) > 0).mean()), f"{o.name} under {r['against']}, {st['name']}", (S, [o]), st["keys"]))
    return R
def when(r, ch): return [st for st in ch["states"] if r.get("when") is None or (st["keys"].get("side", 0) > .5) == ("side" in r["when"]) and ("open" not in r["when"] or any(k.startswith("mouth") and w for k, w in st["keys"].items()))]      # "front", "side", "side, open mouth": a rule may hold for one view only
def m_slim(r, ch): return [(float(s[1] / max(1e-9, s[2])), f"{o.name}, {st['name']}", [o], st["keys"]) for st in when(r, ch) for o in objects(ch, r["part"]) for s in [size([o], st["keys"])]]      # depth against height: how wide a part looks from the side
def m_ahead(r, ch):                                                              # share of a part, seen from the front, that has come out through the surface just behind it
    R = []; u = unit(ch); D = Vector((0, 1, 0))
    for st in when(r, ch):
        S = objects(ch, r["against"]); T = tree(S, st["keys"]) if S else None
        for o in objects(ch, r["part"]) if T else []:
            own = tree([o], st["keys"]); n = c = 0
            for q in shape(o, st["keys"]):
                a = own.ray_cast(Vector((q[0], -1000, q[2])), D)[0]
                if a is not None and a[1] < q[1] - .004 * u: continue
                n += 1; h = T.ray_cast(Vector((q[0], -1000, q[2])), D)[0]; c += h is not None and .001 * u < h[1] - q[1] < .03 * u
            R.append((c / max(1, n), f"{o.name} through {r['against']}, {st['name']}", [o], st["keys"]))
    return R
def m_away(r, ch):                                                               # how far a part stands behind the surface it belongs to (its nearest tenth)
    R = []; u = unit(ch)
    for st in when(r, ch):
        S = objects(ch, r["against"]); T = tree(S, st["keys"]) if S else None
        for o in objects(ch, r["part"]) if T else []: l = sorted(T.find_nearest(Vector(q))[3] for q in shape(o, st["keys"])); R.append((float(np.median(l[:max(1, len(l) // 10)])) / u, f"{o.name} away from {r['against']}, {st['name']}", [o], st["keys"]))
    return R
MEASURE = {n[2:]: f for n, f in list(globals().items()) if n.startswith("m_")}
# ---------------------------------------------------------------- repairs: fn(rule, character, finding)
def f_clean(r, ch, x):                                                           # a lost point goes back between its neighbours
    for o in x[2]:
        e = edges(o)
        for b in [q.data for q in keys(o)] + [o.data.vertices]:
            v = read(b); lost = ~np.isfinite(v).all(1)
            if lost.any():
                w = np.where(lost, 0., 1.); v[lost] = 0
                for _ in range(200): t = v * w[:, None]; n = w.copy(); np.add.at(t, e[:, 0], v[e[:, 1]] * w[e[:, 1], None]); np.add.at(t, e[:, 1], v[e[:, 0]] * w[e[:, 0], None]); np.add.at(n, e[:, 0], w[e[:, 1]]); np.add.at(n, e[:, 1], w[e[:, 0]]); m = lost & (n > 0); v[m] = t[m] / n[m, None]; w[m] = 1
            b.foreach_set("co", v.astype(np.float32).ravel())
        if not any(len(keys(q)) for q in [o]): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.dissolve_degenerate(b, dist=1e-6, edges=b.edges); b.to_mesh(o.data); b.free()
        o.data.update()
def f_switch_off(r, ch, x):
    for o in x[2]:
        for k in keys(o)[1:]: k.value = 0
def f_turn_out(r, ch, x): [o.data.flip_normals() for o in x[2]]
def f_stay(r, ch, x):                                                            # the part keeps its resting place in this view
    for o in x[2]:
        for n in x[3]: keys(o)[n].data.foreach_set("co", base(o).astype(np.float32).ravel())
        o.data.update()
def f_keep_height(r, ch, x):                                                     # the key keeps its movement in depth and sideways, height stays as at rest
    for o in x[2]:
        for n in x[3]: k = keys(o)[n]; v = read(k.data); v[:, 2] = base(o)[:, 2]; k.data.foreach_set("co", v.astype(np.float32).ravel())
        o.data.update()
def f_thicken(r, ch, x):                                                         # a strip becomes a wall
    for o in x[2]:
        if closed(o) and x[0] > 0: continue
        t = max(r["limit"] * 1.6 * float(np.ptp(shape(o), 0)[2]), 1e-4) / max(1e-9, float(np.mean(np.abs(o.matrix_world.to_scale())))); S = [(k.name, read(k.data) - base(o)) for k in keys(o)[1:]]; n0 = len(o.data.vertices); b0 = base(o)
        if len(keys(o)): o.shape_key_clear(); o.data.vertices.foreach_set("co", b0.astype(np.float32).ravel())
        b = bmesh.new(); b.from_mesh(o.data); L = b.verts.layers.int.new("from"); [v.__setitem__(L, i) for i, v in enumerate(b.verts)]; bmesh.ops.recalc_face_normals(b, faces=b.faces); g = bmesh.ops.solidify(b, geom=b.faces[:], thickness=t); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.verts.ensure_lookup_table(); src = [v[L] if 0 <= v[L] < n0 else 0 for v in b.verts]; b.to_mesh(o.data); b.free(); o.data.update()
        if S:
            o.shape_key_add(name="Basis", from_mix=False); c = base(o)
            for n, d in S: k = o.shape_key_add(name=n, from_mix=False); k.value = 0; k.data.foreach_set("co", (c + d[src]).astype(np.float32).ravel())
def f_lower(r, ch, x):                                                           # height back to the limit; the edge that is seen (r["keep"]: top, bottom, middle) stays
    for o in x[2]: v = base(o); z = v[:, 2]; c = {"top": z.max(), "bottom": z.min()}.get(r.get("keep"), (z.max() + z.min()) / 2); d = np.zeros_like(v); d[:, 2] = (c - z) * (1 - .97 * r["limit"] / x[0]); write(o, d)
def f_bring_near(r, ch, x):                                                      # the whole part moves towards the surface, it is not bent
    u = unit(ch); S = objects(ch, r["against"]); T = tree(S, x[3])
    for o in x[2]: q = sorted(((h[3], tuple(np.array(h[0]) - v)) for v in shape(o, x[3]) for h in [T.find_nearest(Vector(v))])); n = q[:max(1, len(q) // 10)]; d = np.mean([a[1] for a in n], 0); l = np.linalg.norm(d); m = d / max(l, 1e-9) * max(0, x[0] - r["limit"] * .85) * u; write(o, np.tile(np.linalg.inv(np.array(o.matrix_world.to_3x3())) @ m, (len(base(o)), 1)))
def f_set_back(r, ch, x):                                                        # only in the side view: further back, the front view stays as it is
    for o in x[2]:
        n = [k.name for k in keys(o)]; k = [q for q, w in (x[3] or {}).items() if w and q.endswith("Side") and q in n] or [q for q in ("side",) if q in n]
        if k: write(o, np.tile(np.linalg.inv(np.array(o.matrix_world.to_3x3())) @ np.array([0, (r["limit"] * 1.1 - x[0]) * unit(ch), 0]), (len(base(o)), 1)), {k[0]: 1})
def f_smooth_pose(r, ch, x):                                                     # the movement is spread over the net until nothing folds or tears
    for o in x[2]:
        e = edges(o)
        for n in x[3]: k = keys(o)[n]; b = base(o); d = read(k.data) - b; k.data.foreach_set("co", (b + spread(d, e, 6)).astype(np.float32).ravel())
        o.data.update()
def push(o, T, st, gap, deep):
    d = under(o, T, st, gap, deep); m = np.abs(d).sum(1) > 0; v = shape(o, st); F = faces(o)
    for i in {i for _, f in T.overlap(BVHTree.FromPolygons(v.tolist(), F)) for i in F[f]} - set(np.where(m)[0]):  # faces that still cut the edge of the inner part
        p, n, _, l = T.find_nearest(Vector(v[i])); d[i] = np.array(n) * gap; m[i] = True
    if not m.any(): return
    e = edges(o); q = spread(d, e, 3) if len(e) else d; l, k = np.linalg.norm(d, axis=1), np.linalg.norm(q, axis=1); q = np.where(m[:, None], d, q); inv = np.linalg.inv(np.array(o.matrix_world.to_3x3())); write(o, q @ inv.T, st)
def f_push_out(r, ch, x):
    I, O = x[2]; u = unit(ch); T = tree(I, x[3])
    for o in O: push(o, T, x[3], r.get("gap", .012) * u, r.get("deep", .30) * u)
REPAIR = {n[2:]: f for n, f in list(globals().items()) if n.startswith("f_")}
# ---------------------------------------------------------------- the loop
def rules(): return json.load(open(RULES, encoding="utf8"))
def bad(r, v): return v < r["limit"] if r.get("side") == "min" else v > r["limit"]
def over(r, v): return max(0., (r["limit"] - v) if r.get("side") == "min" else (v - r["limit"])) / max(1e-6, abs(r["limit"]) or 1)
def find(ch, R=None):
    SIG.clear(); F = []; c_ = json.dumps(ch, sort_keys=True)
    for r in R or rules():
        L = [o for p in (ch["layers"] if r["measure"] == "crossing" else [r.get("part"), *([r["against"]] if "against" in r else []), "face"]) for o in objects(ch, p)] + ([o for o in bpy.data.objects if inkline(o)] if r["measure"] == "lines_turned" else []); id_ = (json.dumps(r, sort_keys=True), c_, tuple((o.name, sign(o)) for o in L))
        if id_ not in SEEN: SEEN[id_] = [(x[0], x[1], [[o.name for o in g] for g in x[2]] if isinstance(x[2], tuple) else [o.name for o in x[2]], x[3]) for x in MEASURE[r["measure"]](r, ch) if bad(r, x[0])]
        ob = bpy.data.objects; F += [(r, (v, w, tuple([ob[n] for n in g] for g in q) if q and isinstance(q[0], list) else [ob[n] for n in q], st)) for v, w, q, st in SEEN[id_]]
    return F
def save_state(): return {o.name: (o.data.copy(), {k.name: k.value for k in keys(o)}) for o in bpy.data.objects if o.type == "MESH"}
def load_state(S):
    for n, (d, v) in S.items():
        o = bpy.data.objects[n]; o.data = d.copy()
        for k in keys(o): k.value = v.get(k.name, k.value)
def score(F): t = {}; [t.__setitem__(r["id"], t.get(r["id"], 0) + over(r, x[0])) for r, x in F]; return t
def show(F, word="FAULT"): [print(f"{word} {r['id']}: {x[1]} = {x[0]:.3g} (limit {'at least' if r.get('side') == 'min' else 'at most'} {r['limit']}). {r['say']}") for r, x in F]
def heal(path=None, rounds=8, quiet=False, R=None):
    """repairs what it can; returns (healed, left). Every step is taken back if it does not help or if it harms something else"""
    ch = character(path); R = R or rules(); F = find(ch, R); first = {r["id"] for r, _ in F}; stuck = set()
    if not quiet: show(F)
    for _ in range(rounds):
        todo = [i for i in dict.fromkeys(r["id"] for r, _ in F) if i not in stuck]
        if not todo: break
        for i in todo:
            mine = [(r, x) for r, x in F if r["id"] == i]
            if not mine or not mine[0][0].get("repair"): stuck.add(i); continue
            S = save_state(); a = score(F); SIG.clear(); [REPAIR[r["repair"]](r, ch, x) for r, x in mine]; G = find(ch, R); b = score(G)
            if b.get(i, 0) < a[i] * .98 and all(b[k] <= a.get(k, 0) * 1.02 + 1e-6 for k in b if k != i): F = G
            else: load_state(S); F = find(ch, R); stuck.add(i)
    left = {r["id"] for r, _ in F}; done = sorted(first - left)
    if not quiet: [print("HEALED", i) for i in done]; show(F, "LEFT"); print(f"{len(done)} kinds of faults healed, {len(left)} left for you"); note({"healed": done, "left": sorted(left)})
    return done, F
def note(d):                                                                     # private on this computer
    try: os.makedirs(os.path.dirname(LOG), exist_ok=True); open(LOG, "a", encoding="utf8").write(json.dumps({"when": datetime.datetime.now().isoformat(timespec="minutes"), "file": os.path.basename(bpy.data.filepath), **d}) + "\n")
    except OSError: pass
def prove(r, broken, right, path=None):
    """a rule counts only if it finds the broken model, leaves the right one alone, and its repair really repairs. Returns the reason against it, or None"""
    for k in ("id", "measure", "limit", "say"):
        if k not in r: return f"'{k}' is missing"
    if r["measure"] not in MEASURE: return f"no measure '{r['measure']}': " + ", ".join(sorted(MEASURE))
    if r.get("repair") and r["repair"] not in REPAIR: return f"no repair '{r['repair']}': " + ", ".join(sorted(REPAIR))
    ch = character(path); right(); 
    if find(ch, [r]): return "it finds a fault in the right model"
    broken()
    if not find(ch, [r]): return "it does not find the fault in the broken model"
    if r.get("repair") and heal(path, quiet=True, R=[r] + [q for q in rules() if q["id"] != r["id"]])[1] and find(ch, [r]): return "its repair does not repair the broken model"
def learn(r, broken, right, path=None):
    no = prove(r, broken, right, path)
    if no: print("NOT LEARNED", r.get("id"), "-", no); return False
    L = [q for q in rules() if q["id"] != r["id"]] + [r]; json.dump(L, open(RULES, "w", encoding="utf8", newline="\n"), indent=1, ensure_ascii=False); print("LEARNED", r["id"], "-", r["say"]); note({"learned": r["id"]}); return True
if __name__ == "__main__" and "--" in sys.argv:
    A = sys.argv[sys.argv.index("--") + 1:]; K = dict(a[2:].split("=", 1) for a in A[1:] if a.startswith("--") and "=" in a); c = K.get("character"); code = 0
    if A[0] == "check": F = find(character(c)); show(F); print(len(F), "faults"); code = 1 if F else 0
    elif A[0] == "heal":
        _, F = heal(c); out = os.path.abspath(K.get("save") or os.path.splitext(bpy.data.filepath)[0] + ".healed.blend")
        if os.path.normcase(out) == os.path.normcase(bpy.data.filepath): raise SystemExit("give another name: the source is never overwritten")
        bpy.ops.wm.save_as_mainfile(filepath=out, copy=True); print("SAVED", out); code = 1 if F else 0
    elif A[0] == "learn": code = 0 if learn(json.load(open(K["rule"], encoding="utf8")), lambda: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(K["bad"])), lambda: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(K["good"])), c) else 1
    elif A[0] == "list": [print(r["id"], "-", r["say"]) for r in rules()]
    elif A[0] == "forget": L = rules(); json.dump([r for r in L if r["id"] != K["id"]], open(RULES, "w", encoding="utf8", newline="\n"), indent=1, ensure_ascii=False); print("FORGOTTEN" if any(r["id"] == K["id"] for r in L) else "not there", K["id"])
    sys.stdout.flush(); sys.exit(code)
