"""blender -b --python-exit-code 1 -P healtest.py     a small right model is broken in every known way: the fault must be found, healed, and nothing else touched"""
import bpy, sys, os, math, json, tempfile, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import heal
T = tempfile.mkdtemp(prefix="heal"); R0 = heal.rules(); heal.RULES = os.path.join(T, "faults.json"); heal.LOG = os.path.join(T, "log.jsonl"); json.dump(R0, open(heal.RULES, "w", encoding="utf8")); fails = []; t0 = time.time()
CH = {"layers": ["body", "coat", "scarf"], "parts": {"body": ["Body"]}, "states": [{"name": "at rest", "keys": {}}, {"name": "asleep, side", "keys": {"blinkL": 1, "side": 1}}, {"name": "laughing, side", "keys": {"mouthLaugh": 1, "side": 1, "mouthLaughSide": 1}}]}
def ok(n, c, i=""): print(("ok   " if c else "FAIL ") + n, i); c or fails.append(n)
def put(n, V, F): d = bpy.data.meshes.new(n); d.from_pydata([tuple(map(float, v)) for v in V], [], F); o = bpy.data.objects.new(n, d); bpy.context.scene.collection.objects.link(o); return o
def ball(n, c, r, a=24, b=32): V = [(c[0], c[1], c[2] + r[2])] + [(c[0] + r[0] * math.sin(t) * math.cos(p), c[1] + r[1] * math.sin(t) * math.sin(p), c[2] + r[2] * math.cos(t)) for t in np.linspace(0, math.pi, a)[1:-1] for p in np.linspace(0, 2 * math.pi, b + 1)[:-1]] + [(c[0], c[1], c[2] - r[2])]; m = len(V) - 1; q = lambda i, j: 1 + i * b + j % b; F = [(0, q(0, j), q(0, j + 1)) for j in range(b)] + [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(a - 3) for j in range(b)] + [(q(a - 3, j), m, q(a - 3, j + 1)) for j in range(b)]; return put(n, V, F)
def pipe(n, r, z0, z1, k=40, m=14): return put(n, [(r * math.cos(p), r * math.sin(p), z) for z in np.linspace(z0, z1, m) for p in np.linspace(0, 2 * math.pi, k + 1)[:-1]], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m - 1) for j in range(k)])
def box(n, w, d, h, z, y=-1.62): return put(n, [(x * w / 2, y + q * d / 2, z + s * h / 2) for s in (-1, 1) for x, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def key(o, n, f):
    if not o.data.shape_keys: o.shape_key_add(name="Basis", from_mix=False)
    k = o.shape_key_add(name=n, from_mix=False); k.value = 0; v = heal.base(o); k.data.foreach_set("co", np.array([f(p) for p in v], np.float32).ravel()); return k
def mouthkeys(o): key(o, "mouthLaugh", lambda p: p); key(o, "mouthLaughSide", lambda p: (p[0], p[1] + .14, p[2])); key(o, "side", lambda p: p)
def lashes(): 
    V = []
    for i in range(20):
        for j in range(4): a = -.55 + .055 * i; x = .9 + a; z = 2.7 + .25 * math.cos(a * 2) + .05 * j; V.append((x, -math.sqrt(max(.01, 1 - (x / 1.9) ** 2 - ((z - 2) / 2.4) ** 2)) * 2.0 - .04, z))
    o = put("Lash", V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(19) for j in range(3)]); on = lambda x, z: -math.sqrt(max(.01, 1 - (x / 1.9) ** 2 - ((z - 2) / 2.4) ** 2)) * 2.0 - .04
    key(o, "blinkL", lambda p: (p[0], on(p[0], p[2] - .3), p[2] - .3)); key(o, "side", lambda p: (p[0], p[1] - .02, p[2])); return o
def right():
    bpy.ops.wm.read_factory_settings(use_empty=True); f = ball("Face", (0, 0, 2), (1.9, 2.0, 2.4), 40, 60); key(f, "blinkL", lambda p: (p[0], p[1], p[2] - .1 * math.exp(-((p[2] - 3) ** 2 + (p[0] - .9) ** 2) / .5) * (p[1] < 0))); key(f, "side", lambda p: (p[0], p[1] + .01, p[2]))
    [mouthkeys(box(n_, 1.4, .16, .27, z_, y_)) for n_, z_, y_ in (("Teeth upper", 1.1, -1.53), ("Teeth lower", .8, -1.38))]; b = ball("Bun", (0, 1.4, 5), (.7, .7, .6)); key(b, "back", lambda p: (p[0], p[1] + .3, p[2])); lashes(); pipe("Body", 2.0, -12, -2); pipe("Coat", 2.4, -11, -2.2); pipe("Scarf", 2.9, -4, -2); e = ball("Ear", (2.1, .7, 2.6), (.12, .4, .7), 12, 16); key(e, "side", lambda p: p); pipe("Hair line", .02, 6, 7, 6, 8); i_ = ball("Eye iris", (.8, -1.9, 2.6), (.3, .14, .3), 10, 16); key(i_, "side", lambda p: p)
class Now:                                                                       # always the objects of the file that is open now
    def __getitem__(s, n): return bpy.data.objects[n]
O = Now()
def moved(o, f, kn=None):
    for b in ([heal.keys(o)[kn].data] if kn else [k.data for k in heal.keys(o)] + [o.data.vertices]): v = heal.read(b); b.foreach_set("co", np.array([f(p) for p in v], np.float32).ravel())
def b_nan(): moved(O["Coat"], lambda p: (float("nan"),) * 3 if abs(p[2] + 11) < .01 and p[0] > 2.3 else p)
def b_on(): heal.keys(O["Bun"])["back"].value = 1
def b_flip(): O["Bun"].data.flip_normals()
def b_bun(): moved(O["Bun"], lambda p: (p[0], p[1], p[2] + .8), "back")
def b_ear(): moved(O["Ear"], lambda p: (p[0], p[1] - .5, p[2]), "side")
def b_line(): O["Hair line"].data.flip_normals()
def b_paper():
    o = O["Teeth upper"]; bpy.data.objects.remove(o); o = put("Teeth upper", [(-.7, -1.61, .97), (.7, -1.61, .97), (.7, -1.61, 1.23), (-.7, -1.61, 1.23)], [(0, 1, 2, 3)]); mouthkeys(o)
def b_high(): moved(O["Teeth lower"], lambda p: (p[0], p[1], .8 + (p[2] - .8) * 2.4))
def b_stretch():
    c = [0]
    def f(p): c[0] += 1; return (p[0], p[1], p[2] - (.55 if c[0] % 9 == 0 else 0))
    moved(O["Lash"], f, "blinkL")
def b_fold(): moved(O["Face"], lambda p: (p[0], p[1], p[2] - 1.3 * math.exp(-((p[2] - 3) / .25) ** 2) * (p[1] < 0)), "blinkL")
def b_sunk(): moved(O["Lash"], lambda p: (p[0], p[1] + .16, p[2]), "side")
def b_far(): moved(O["Teeth upper"], lambda p: (p[0], p[1] + .55, p[2]))
def b_out(): moved(O["Teeth upper"], lambda p: (p[0], p[1] - .14, p[2]), "mouthLaughSide")
def b_cross(): moved(O["Coat"], lambda p: (p[0] * (1 - .25 * math.exp(-((p[2] + 7) / 1.2) ** 2)), p[1] * (1 - .25 * math.exp(-((p[2] + 7) / 1.2) ** 2)), p[2]))
def b_cross2(): moved(O["Scarf"], lambda p: (p[0] - .75 * (p[0] > 0) * math.exp(-(p[1] / 1.2) ** 2), p[1], p[2]))
right(); F = heal.find(heal.character(CH)); heal.show(F); ok("the right model has no faults", not F)
for n, f, i in (("lost points", b_nan, "broken-points"), ("key left on", b_on, "key-switched-on"), ("inside out", b_flip, "inside-out"), ("rising knot", b_bun, "bun-keeps-height"), ("sliding ear", b_ear, "ear-stays"), ("hollow line", b_line, "lines-outside-out"), ("paper teeth", b_paper, "teeth-not-paper"), ("high teeth", b_high, "teeth-low"), ("stretched lash", b_stretch, "lid-not-stretched"), ("folded skin", b_fold, "skin-not-folded"), ("sunken lash", b_sunk, "lash-on-skin"), ("teeth far behind the lip", b_far, "teeth-at-lip"), ("teeth out of the mouth from the side", b_out, "teeth-inside-from-side"), ("body through coat", b_cross, "layers-apart"), ("coat through scarf", b_cross2, "layers-apart")):
    right(); f(); ids = {r["id"] for r, _ in heal.find(heal.character(CH))}; ok(n + ": found", i in ids, sorted(ids)); _, L = heal.heal(CH, quiet=True); ok(n + ": healed", not L, [(r["id"], round(x[0], 3), x[1]) for r, x in L][:3])
right(); moved(O["Face"], lambda p: (p[0], p[1] + .45 * (abs(p[0]) > 1.25 and p[1] < 0), p[2])); ids = {r["id"] for r, _ in heal.find(heal.character(CH))}; ok("mask pressed on the head: found", "face-smooth" in ids, sorted(ids))
right(); moved(O["Teeth upper"], lambda p: (p[0], p[1] - .12, p[2])); ids = {r["id"] for r, _ in heal.find(heal.character(CH))}; ok("teeth through the lip: found", "teeth-not-through-lip" in ids, sorted(ids))
right(); moved(O["Eye iris"], lambda p: (p[0], -1.9 + (p[1] + 1.9) * 1.9, p[2])); ids = {r["id"] for r, _ in heal.find(heal.character(CH))}; ok("eye that looks at us from the side: found", ids == {"iris-narrow-from-side"}, sorted(ids))
right(); moved(O["Eye iris"], lambda p: (p[0], p[1] - .2, p[2]), "side"); ids = {r["id"] for r, _ in heal.find(heal.character(CH))}; ok("eye that changes with the camera: found", ids == {"one-shape"}, sorted(ids)); _, L = heal.heal(CH, quiet=True); ok("eye that changes with the camera: healed", not L)
# learning
def wide(): right(); moved(O["Bun"], lambda p: (p[0] * 3, p[1], p[2]))
def deep(): right(); moved(O["Lash"], lambda p: (p[0], p[1], p[2] - .9))
N = {"id": "bun-not-wide", "measure": "width", "part": "bun", "limit": .6, "say": "A knot is narrower than the face."}; ok("a proven rule is learned", heal.learn(N, wide, right, CH) and any(r["id"] == "bun-not-wide" for r in heal.rules())); wide(); ok("and is used from then on", "bun-not-wide" in {r["id"] for r, _ in heal.find(heal.character(CH))})
ok("a rule that hits the right model is refused", not heal.learn({**N, "id": "x1", "limit": .1}, wide, right, CH)); ok("a rule that misses the fault is refused", not heal.learn({**N, "id": "x2", "limit": 9}, wide, right, CH)); ok("a repair that does not help is refused", not heal.learn({**N, "id": "x3", "repair": "switch_off"}, wide, right, CH)); ok("an unknown measure is refused", not heal.learn({**N, "id": "x4", "measure": "beauty"}, wide, right, CH)); ok("refused rules are not kept", not {"x1", "x2", "x3", "x4"} & {r["id"] for r in heal.rules()})
right(); b_high(); b_bun(); before = heal.shape(O["Coat"]).copy(); heal.heal(CH, quiet=True); ok("two faults at once are healed", not heal.find(heal.character(CH))); ok("healthy parts are not touched", np.abs(heal.shape(O["Coat"]) - before).max() < 1e-6)
print(f"{len(fails)} faults, {time.time() - t0:.0f} s"); sys.stdout.flush()
if fails: raise SystemExit(1)
