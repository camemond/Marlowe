"""Does the new jeans' waist poke out through any thrift top? Relaxed + Walk + Jog frames. Usage: python3 -I clip_tops.py <jeans.blend> <models dir>"""
import os
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
JB, MD = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=JB)
RIG = bpy.data.objects['Marlowe_rig']
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = [n for n in s.objects if n.startswith('Top_')]
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2):
    d2.actions = [a for a in ('Jog',) if a not in bpy.data.actions]
tops = []
for o in d.objects:
    bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
    tops.append(o)
J = bpy.data.objects[os.environ.get('PANTS', 'Bottom_jeans')]
watch = [v.index for v in J.data.vertices if v.co.z > .93]
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
worst = {}
for act, frames in [('Relaxed', [1]), ('Walk', range(1, 28, 3)), ('Jog', range(1, 20, 3))]:
    a = bpy.data.actions[act]; RIG.animation_data_create(); RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    for f in frames:
        bpy.context.scene.frame_set(f)
        jv, _ = ev(J); hips = RIG.matrix_world @ RIG.pose.bones['hips'].head; sp = RIG.matrix_world @ RIG.pose.bones['spine'].head
        for t in tops:
            tv, tf = ev(t); bvh = BVHTree.FromPolygons(tv, tf)
            n = 0; mx = 0
            for i in watch:
                p = jv[i]; z = p.z
                if z > max(tv, key=lambda q: q.z).z: continue
                k = (z - hips.z) / max(1e-6, sp.z - hips.z); c = hips.lerp(sp, k); c.z = z
                dvec = p - c; L = dvec.length
                if L < 1e-6: continue
                hit = bvh.ray_cast(c, dvec.normalized(), L + .05)
                if hit[0] is not None and hit[3] < L:
                    n += 1; mx = max(mx, L - hit[3])
            key = t.name
            if n and (key not in worst or mx > worst[key][1]): worst[key] = (n, mx, act, f)
print('CLIP', {k: (v[0], round(v[1] * 1000, 1), v[2], v[3]) for k, v in worst.items()} or 'none')
