"""Does the sweatshirt poke through a plate carrier? Standing (Relaxed), Walk and Jog (every 3rd frame).
For each sweatshirt torso point under the carrier: a ray from the body's centre at that height (middle of the
slice's extent) out through the point; if the carrier is crossed before the point (or within 2 mm past it), it
counts, with how deep. Usage: python -I carrier_clip_check.py "Marlowe player armor tiers.blend" Name [Name ...]
(the blend must hold Top_hoodie and Marlowe_rig too)"""
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRC, NAMES = sys.argv[1], sys.argv[2:]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; TOP = bpy.data.objects["Top_hoodie"]; RIG = bpy.data.objects["Marlowe_rig"]
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; fs = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return vs, fs
def frames():
    out = [("Relaxed", 1)]
    for a in ("Walk", "Jog"):
        act = bpy.data.actions.get(a)
        if act: out += [(a, f) for f in range(1, int(act.frame_range[1]) + 1, 3)]
    return out
for n in NAMES:
    C = bpy.data.objects[n]; zs = [v.co.z for v in C.data.vertices]; z0, z1 = min(zs), max(zs)
    TI = [v.index for v in TOP.data.vertices if z0 + 0.02 < v.co.z < z1 - 0.02 and (abs(v.co.x) < 0.2 or v.co.z < 1.25)]
    total, worst = 0, 0.0
    for name, f in frames():
        act = bpy.data.actions.get(name); RIG.animation_data_create(); RIG.animation_data.action = act
        try: RIG.animation_data.action_slot = act.slots[0]
        except Exception: pass
        sc.frame_set(f); bpy.context.view_layer.update()
        hv, _ = ev(TOP); cv, cf = ev(C); T = BVHTree.FromPolygons(cv, cf)
        tv = [hv[i] for i in TI]
        for i in TI:
            p = hv[i]; sl = [q for q in tv if abs(q.z - p.z) < 0.05]
            ax = Vector(((min(q.x for q in sl) + max(q.x for q in sl)) / 2, (min(q.y for q in sl) + max(q.y for q in sl)) / 2, p.z))
            d = p - ax; L = d.length
            if L < 1e-4: continue
            hit = T.ray_cast(ax, d / L, L + 0.002)
            if hit[0] is None: continue
            pen = L + 0.002 - hit[3]
            if pen > 0.03: continue                      # the carrier isn't over this point (open sides)
            total += 1; worst = max(worst, pen)
    print(f"{n}: {total} shirt points through or within 2 mm, worst {worst*1000:.1f} mm")
