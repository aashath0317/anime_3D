import bpy, sys, os, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cloth, collide
bad = []; t0 = time.time()
def ok(n, c, i=""): print(("ok   " if c else "FAIL ") + n, i); c or bad.append(n)
R, K = 24, 40; Z = np.linspace(0, -12, R); A = np.linspace(.05, math.pi, K)
half = lambda s: np.array([(s * (3 + .22 * i) * math.sin(a), -(3 + .22 * i) * math.cos(a), z) for i, z in enumerate(Z) for a in A])
legs = [cloth.ellipses([-14, -1], c, 0, 1.15, 1.3) for c in (-1.6, 1.6)]; back = np.arange(12) * K + K - 1
def run(root, wind, frames=60, fab="wool coat"): return cloth.simulate({"R": cloth.Net(half(-1), R, K, fab, outside=legs + [cloth.side(-1)]), "L": cloth.Net(half(1), R, K, fab, outside=legs + [cloth.side(1)]), "tail": cloth.Chain(np.stack([0 * Z, 0 * Z + 3, Z], 1))}, frames, root, wind, sewn=[("R", back, "L", back)])
still = run(lambda t: (0, (0, 0, 0)), lambda t: (0, 0, 0), 30); ok("a standing figure keeps the designed shape", max(np.abs(v).max() for v in still.values()) < .12, max(round(float(np.abs(v).max()), 3) for v in still.values()))
e = lambda t: 2 * math.pi * float(cloth.soft(t, .1, 1.5)); turn = run(lambda t: (e(t), (0, 0, 0)), lambda t: (0, 0, 0), 150); g = np.abs(turn["R"]).max((1, 2)); ok("the coat flies in a turn", g.max() > 1.5, round(float(g.max()), 2)); ok("and comes to rest again", g[-1] < .35, round(float(g[-1]), 2))
P = half(-1) + turn["R"][25]; ok("no cloth inside a leg", all(np.abs(q(P) - P).max() < .02 for q in legs)); d = (half(-1) + turn["R"][25])[back] - (half(1) + turn["L"][25])[back]; ok("the seam stays sewn", np.abs(d[2:]).max() < .4, round(float(np.abs(d[2:]).max()), 3))
T = np.stack([0 * Z, 0 * Z + 3, Z], 1) + turn["tail"][25]; ok("hair keeps its length", abs(np.linalg.norm(np.diff(T, axis=0), axis=1).sum() / 12 - 1) < .05)
h = run(lambda t: (e(t), (0, 0, 0)), lambda t: (0, 0, 0), 40, "leather"); ok("leather moves less than wool", np.abs(h["R"]).max() < .8 * g.max(), round(float(np.abs(h["R"]).max()), 2)); w = run(lambda t: (0, (0, 0, 0)), lambda t: (-30, 5, 0), 40); ok("wind moves the coat", np.abs(w["R"]).max() > .5, round(float(np.abs(w["R"]).max()), 2)); ok("all numbers are real", all(np.isfinite(v).all() for r in (still, turn, h, w) for v in r.values()))
ring = np.array([((3 + .4 * j) * math.cos(a), (3 + .4 * j) * math.sin(a), -.3 * j) for a in np.linspace(0, 2 * math.pi, 46)[:-1] for j in range(10)]); s = cloth.simulate({"s": cloth.Net(ring, 45, 10, "knit scarf", np.tile(np.linspace(0, .6, 10), 45), ring=True)}, 20, lambda t: (e(t), (0, 0, 0))); ok("a closed scarf works", np.isfinite(s["s"]).all() and np.abs(s["s"]).max() < 3)
bpy.ops.wm.read_factory_settings(use_empty=True)
for n, x in (("Coat", 0), ("Leg", .8), ("Hat", 5)): bpy.ops.mesh.primitive_uv_sphere_add(location=(x, 0, 0)); bpy.context.object.name = n
q = collide.crossings(); ok("crossing parts are found", len(q) == 1 and {q[0][1], q[0][2]} == {"Coat", "Leg"}); ok("allowed pairs are quiet", not collide.crossings(ok=["Coat+Leg"]))
print(f"{len(bad)} faults, {time.time() - t0:.0f} s"); sys.stdout.flush()
if bad: raise SystemExit(1)
