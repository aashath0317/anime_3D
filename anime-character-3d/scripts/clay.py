"""The bare form in grey, as a modeller looks at it: no colours, no drawn lines, no hair. Two flat anime tones hide every bump, grey shows it.
    blender -b her.blend -P clay.py -- --out=folder [--keep=Face,Neck,Ear,Eye,Lid] [--middle=0,0,2.9] [--size=8.4] [--angles=0,-32,-60,-90,-120,45,180]
Writes clay-00.png ... into the folder. --size = height of the picture in units of the model. View keys of the figure are left as they are saved."""
import bpy, math, os, sys
from mathutils import Vector
A = dict(a[2:].split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if a.startswith("--") and "=" in a); out = A.get("out", "clay"); keep = tuple(A.get("keep", "Face,Neck,Ear,Eye,Lid").split(",")); ang = [float(q) for q in A.get("angles", "0,-32,-60,-90,-120,45,180").split(",")]; os.makedirs(out, exist_ok=True); sc = bpy.context.scene; P = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    if not o.name.startswith(keep) or "line" in o.name.lower(): o.hide_render = True
    else: P += [o.matrix_world @ Vector(c) for c in o.bound_box]
    for m in o.modifiers:
        if m.type == "SOLIDIFY" and "ink" in m.name.lower(): m.show_render = False                      # the outline
assert P, "no part begins with " + ", ".join(keep)
lo, hi = (Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max)); mid = Vector(float(q) for q in A["middle"].split(",")) if "middle" in A else (lo + hi) / 2; size = float(A.get("size", max(hi - lo) * 1.12))
sc.render.engine = "BLENDER_WORKBENCH"; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "SINGLE"; s.single_color = (.72, .72, .72); s.show_cavity = True; s.cavity_type = "BOTH"; sc.display.render_aa = "8"; sc.render.resolution_x = sc.render.resolution_y = 640; c = bpy.data.objects.new("Clay camera", bpy.data.cameras.new("Clay camera")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.clip_end = size * 40; c.data.ortho_scale = size
for i, d in enumerate(ang): a = math.radians(d); c.location = mid + Vector((math.sin(a), -math.cos(a), 0)) * size * 12; c.rotation_euler = (math.pi / 2, 0, a); sc.render.filepath = os.path.abspath(os.path.join(out, f"clay-{i:02d}.png")); bpy.ops.render.render(write_still=True)
print("CLAY", len(ang), "pictures in", os.path.abspath(out))
