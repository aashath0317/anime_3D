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
K.PAL.update(skin=("#F7C9A6", "#D49A7A")); N = K.neck_shoulders(6., "skin"); nv = K.co(N) / 6; w = lambda z: np.abs(nv[np.abs(nv[:, 2] - z) < .012][:, 0]).max(); ok("the neck has straight sides and then a sudden slope", abs(w(.05) - w(-.06)) < .012 and w(-.27) > 2.4 * w(-.03)); f = lambda z, s: (nv[np.abs(nv[:, 2] - z) < .012][:, 1] * s).max() * s; ok("the neck leans forward", f(-.16, 1) - f(.05, 1) > .07)
jk = K.sections("Shell", [(z, 3, 2.2, 2.2) for z in np.linspace(-12, -2, 90)], "coat"); jk = K.one_cloth([jk], .12); field = lambda v: np.minimum(np.where(v[:, 1] < -1, np.abs(v[:, 0]) - .8, 9), np.minimum(-2.4 - v[:, 2], v[:, 2] + 11.6)); E = K.cut_open(jk, field); jv = K.co(jk); ok("the front is open", not ((np.abs(jv[:, 0]) < .75) & (jv[:, 1] < -1)).any() and len(E) > 50)
top = E[jv[E][:, 2] > -2.75]; cb = K.band_on_edge(jk, top, (0, 0), .9, "coat"); cz = K.co(cb)[:, 2]; ok("the collar stands on the cut edge", abs(cz.min() - -2.6) < .35 and cz.max() > -1.8)
F = K.fold_shade(jk, [([(1.2, -6), (1.8, -6.5), (2.4, -6.2)], .4, 1)]); q = jv[F > 0]; ok("a fold shade is long, small and in its place", 3 < len(q) < 200 and q[:, 2].min() > -7.2 and q[:, 2].max() < -5.8 and q[:, 1].max() < 0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=2.4, segments=64, ring_count=32); h = bpy.context.object; H = K.ShortHair(h, (0, 0, 0), K.tone("hair")); cap = H.cap([(-180, -40), (-90, 0), (0, 30), (90, 0), (180, -40)]); r = np.linalg.norm(K.co(cap), axis=1); ok("the cap covers the skull and ends at the skin", 2.38 < r.min() < 2.45 and r.max() > 2.8)
k = H.lock(20, 70, 0, .4); q = K.co(k).reshape(46, 20, 3); w = np.linalg.norm(q - q.mean(1)[:, None], axis=2).max(1); ok("a lock is thick in the middle and sharp at the end", w[18] > .3 and w[-1] < .03)
M = K.HairMass([h], (0, 0, 0)); tp = [(a, -.6, .2) for a in range(-160, 181, 40)]; o = M.shell("Hair mass", tp, lambda A: .4, lambda e: .25, K.tone("hair"), K=360); z = K.co(o); ok("a hair mass is one form that ends in points", len(o.data.vertices) > 9000 and z[:, 2].min() < -.55 and np.linalg.norm(z, axis=1).min() > 2.38)
ok("the outline of the hair is not inside out", sum(p.normal @ p.center > 0 for p in o.data.polygons) > .8 * len(o.data.polygons)); b_ = K.co(M.blade([(0, 0, 2.3), (0, -.3, 3), (.3, -.9, 3.4)], .3, K.tone("hair"))); ok("a tuft ends sharp", np.ptp(b_[-18:], axis=0).max() < .02)
e_ = K.co(M.neck_edge([h], [(a, -1.2 - .3 * (i % 2)) for i, a in enumerate(range(120, 241, 10))], -.6, K.tone("hair"), axis=(0, 0))); ok("the neck edge lies on the skin", abs(np.linalg.norm(e_, axis=1) - 2.43).max() < .09 and e_[:, 2].min() < -1.45)
lo = K.co(M.shell("Hair shade", [(a, -1.6, 0) for a in range(-160, 181, 40)], lambda A: -1.5, lambda e: float(np.interp(e, [-45, -10], [.05, .24])), K.tone("hair"), K=360, ink_edge=False, sharp=1.)); up = K.co(M.shell("Hair light", [(a, -.6, 0) for a in range(-160, 181, 40)], lambda A: 0., lambda e: .25, K.tone("hair"), K=360, relief=0., ink_edge=lambda A: np.abs(A) < 90)); ring = lambda v, z: np.linalg.norm(v[np.abs(v[:, 2] - z) < .05], axis=1).max(); ok("light and shaded hair meet without a step", abs(ring(up, -.5) - ring(lo, -.65)) < .06)
fnv = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.attributes["fn"].data.foreach_get("vector", fnv); fnv = fnv.reshape(-1, 3); zz = K.co(o); lit = lambda sun: (fnv @ np.array(sun)) > .1; ok("the shade of the hair follows the light", lit((0, -1, 0))[zz[:, 1] < -1.5].mean() > .95 and lit((0, 1, 0))[zz[:, 1] < -1.5].mean() < .05)
h.shape_key_add(name="Basis"); s = h.shape_key_add(name="blinkL"); [setattr(p, "co", p.co - p.co.__class__((0, 0, .3))) for p in s.data]; K.keep_temple(h, 1.5, 1.8); D = np.array([(a.co - b.co).length for a, b in zip(s.data, h.data.shape_keys.key_blocks[0].data)]); x = np.abs(K.co(h)[:, 0]); ok("the lid leaves the temple alone", D[x > 1.8].max() < 1e-5 and D[x < 1.4].min() > .29)
K.warp([h], lambda v: v * [1.1, 1, 1]); ok("a new face form reaches every shape", abs(max(p.co.x for p in s.data) - 2.64) < .02)
fz = np.array([.1, .2, .35, .5, .7, .9, 1.2, 1.5, 1.8]); U = np.stack([[.48, .67, .85, 1.01, 1.21, 1.35, 1.50, 1.61, 1.69], -np.ones(9) * 1.6, fz], 1); want = [.37, .50, .69, .89, 1.12, 1.31, 1.54, 1.62, 1.74]; Jv = K.jaw(U, 0, 2.73, -.7, .9)[:, 0]; ok("a measured round face gets the measured drawn jaw", np.abs(Jv - want).max() < .06, np.abs(Jv - want).max().round(3))
B_ = U + [0, 9, 0]; ok("the back of the head keeps its form", np.allclose(K.jaw(B_, 0, 2.73, -.7, .9), B_))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=128, ring_count=96); fh = bpy.context.object; fv = K.co(fh); s_ = np.sign(fv); fv = np.stack([1.95 * s_[:, 0] * np.abs(fv[:, 0]) ** .8, np.where(fv[:, 1] < 0, 2.5, 2.2) * s_[:, 1] * np.abs(fv[:, 1]) ** .55, 2.7 + 2.9 * fv[:, 2]], 1); K.put(fh, fv); e0 = K.form_error(fh, 0, 2.73, -2.55)[3:16, 1]; w0 = np.abs(K.co(fh)[:, 0]).max(); e1 = K.to_form(fh, [], 0, 2.73, -2.55, .6)[3:16, 1]; ok("a flat face is bent to the form lines", np.nanmax(np.abs(e0)) > .12 and np.nanmax(np.abs(e1)) < .045 and abs(np.abs(K.co(fh)[:, 0]).max() - w0) < 1e-4, (np.nanmax(np.abs(e0)).round(3), np.nanmax(np.abs(e1)).round(3))); fl = K.form_lines(fh, 0, 2.73, -2.55); ok("the form lines are drawn", len(fl) == 11)
print(bad, "faults, kit")
if bad: raise SystemExit(1)
