"""Which parts go through each other? blender -b her.blend -P collide.py -- [--skip=Eye,Teeth,line] [--ok=Lapel+Coat,Cuff+Coat] [--group=Tail,Fringe] [--views=<folder with view_shape.py> --angles=0,-32,-90,180]
Objects are grouped by the start of their name (Tail, Tail.001 = Tail; --group joins longer names). --ok = built into each other on purpose and hidden. Ends with code 1 when something crosses"""
import bpy, sys, re
from mathutils.bvhtree import BVHTree
def groups(skip, join):
    G = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or any(s and s in o.name for s in skip): continue
        n = re.sub(r"\.\d+$", "", o.name); n = next((g for g in join if g and n.startswith(g)), n); G.setdefault(n, []).append(o)
    return G
def crossings(skip=(), ok=(), join=()):
    G, T, off = groups(skip, join), {}, []
    for L in G.values():
        for o in L:
            for m in o.modifiers:
                if m.type == "SOLIDIFY" and m.use_flip_normals and m.show_viewport: m.show_viewport = False; off.append(m)      # the ink shell is not a part
    bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get()
    for g, L in G.items():
        V, F = [], []
        for o in L: e = o.evaluated_get(d); m = e.to_mesh(); b = len(V); V += [o.matrix_world @ v.co for v in m.vertices]; F += [tuple(i + b for i in p.vertices) for p in m.polygons]; e.to_mesh_clear()
        if F: T[g] = (BVHTree.FromPolygons(V, F), V, F)
    for m in off: m.show_viewport = True
    ok = {frozenset(p.split("+")) for p in ok if p}; k = sorted(T); R = []
    for i, a in enumerate(k):
        for b in k[i + 1:]:
            if frozenset((a, b)) in ok: continue
            q = T[a][0].overlap(T[b][0])
            if q: P = [T[a][1][T[a][2][x][0]] for x, _ in q]; R.append((len(q), a, b, tuple(round(sum(p[c] for p in P) / len(P), 2) for c in range(3))))
    return sorted(R, reverse=True)
if __name__ == "__main__":
    A = dict(a[2:].split("=", 1) for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if "=" in a); g = lambda k: A.get(k, "").split(","); n = 0; vs = None
    if A.get("views"): sys.path.insert(0, A["views"]); import view_shape as vs
    for a in (g("angles") if vs and A.get("angles") else [None]):
        if a is not None: vs.apply(float(a))
        R = crossings(g("skip"), g("ok"), g("group")); n += len(R); print("VIEW", a or "as saved", "-", len(R), "pairs cross"); [print(f"  {b} x {c}: {m} faces near {p}") for m, b, c, p in R]
    sys.stdout.flush(); sys.exit(1 if n else 0)
