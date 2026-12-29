"""blender -b --python-exit-code 1 -P kittest.py      builds simple forms with the kit and measures them (a few seconds)"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, bpy, kit as K
bad = 0
def ok(n, c, t=""):
    global bad; bad += not c; print("ok  " if c else "FAIL", n, t)
K.start(); K.PAL.update(coat=("#4A7FB0", "#2C5078"), hair=("#6A4A3A", "#402A20"))
body = K.sections("Body", [(z, 3.5, 2.2, 2.2) for z in np.linspace(-10, 0, 30)], "coat"); arms = [K.tube("Arm", [(s * 2, 0, -1.5), (s * 5, 0, -4), (s * 8, 0, -8)], lambda t: 1., "coat") for s in (-1, 1)]
c = K.one_cloth([body] + arms); v = K.co(c); ok("arms and body are one cloth", v[:, 0].max() > 7.5 and v[:, 0].min() < -7.5)
import bmesh; b = bmesh.new(); b.from_mesh(c.data); ok("the cloth is closed", not any(e.is_boundary for e in b.edges)); seen = set(); st = [next(iter(b.verts))]
while st:
    q = st.pop()
    if q in seen: continue
    seen.add(q); st += [e.other_vert(q) for e in q.link_edges]
ok("one single piece", len(seen) == len(b.verts)); b.free(); K.soften(K.melt(c, 8, lambda v: np.abs(v[:, 0]) > 2)); K.ink(c)
leg = K.tube("Leg", [(0, 0, -20), (0, 0, -25), (0, 0, -30)], lambda t: 1.2, "coat"); d = leg.data; b = bmesh.new(); b.from_mesh(d); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4], context="FACES_ONLY"); b.to_mesh(d); b.free(); L = K.co(K.one_cloth([leg])); ok("an open trouser leg does not vanish", L[:, 2].min() < -29.6 and L[:, 2].max() > -20.4)
l = K.drawn_line("Fold", [(-1, -4), (0, -4.4), (1, -4)], K.tree(c)); ok("a drawn line lies on the cloth", l is not None and abs(K.co(l)[:, 1].mean() + 2.2) < .25)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.4, segments=64, ring_count=32); h = bpy.context.object; H = K.ShortHair(h, (0, 0, 0), K.tone("hair")); cap = H.cap([(-180, -40), (-90, 0), (0, 30), (90, 0), (180, -40)]); r = np.linalg.norm(K.co(cap), axis=1); ok("the cap covers the skull and ends at the skin", 2.38 < r.min() < 2.45 and r.max() > 2.8)
k = H.lock(20, 70, 0, .4); q = K.co(k).reshape(46, 20, 3); w = np.linalg.norm(q - q.mean(1)[:, None], axis=2).max(1); ok("a lock is thick in the middle and sharp at the end", w[18] > .3 and w[-1] < .03)
h.shape_key_add(name="Basis"); s = h.shape_key_add(name="blinkL"); [setattr(p, "co", p.co - p.co.__class__((0, 0, .3))) for p in s.data]; K.keep_temple(h, 1.5, 1.8); D = np.array([(a.co - b.co).length for a, b in zip(s.data, h.data.shape_keys.key_blocks[0].data)]); x = np.abs(K.co(h)[:, 0]); ok("the lid leaves the temple alone", D[x > 1.8].max() < 1e-5 and D[x < 1.4].min() > .29)
K.warp([h], lambda v: v * [1.1, 1, 1]); ok("a new face form reaches every shape", abs(max(p.co.x for p in s.data) - 2.64) < .02)
print(bad, "faults, kit")
if bad: raise SystemExit(1)
