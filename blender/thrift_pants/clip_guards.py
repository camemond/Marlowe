"""Do the new jeans poke through the leg guards (brass + tiers)? Relaxed, Walk, Jog. Usage: python3 -I clip_guards.py <jeans.blend> <models dir>"""
import os
import bpy, sys
from mathutils import Vector
from mathutils.geometry import intersect_point_line
from mathutils.bvhtree import BVHTree
JB, MD = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=JB)
RIG = bpy.data.objects['Marlowe_rig']
G = []
for f, names in [('Marlowe player brass set.blend', ['Brass_leg_guards']), ('Marlowe player armor tiers.blend', [t + '_leg_guards' for t in ('Cardboard', 'Tin', 'Aluminium', 'Steel')])]:
    with bpy.data.libraries.load(MD + '/' + f, link=False) as (s, d):
        d.objects = names
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
        G.append(o)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2):
    d2.actions = [a for a in ('Jog',) if a not in bpy.data.actions]
J = bpy.data.objects[os.environ.get('PANTS', 'Bottom_jeans')]
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
rest = [v.co.copy() for v in J.data.vertices]
worst = {}
for act, frames in [('Relaxed', [1]), ('Walk', range(1, 28, 2)), ('Jog', range(1, 20, 2))]:
    a = bpy.data.actions[act]; RIG.animation_data_create(); RIG.animation_data.action = a
    try: RIG.animation_data.action_slot = a.slots[0]
    except Exception: pass
    for f in frames:
        bpy.context.scene.frame_set(f); jv, _ = ev(J)
        pb = RIG.pose.bones; segs = {}
        for s in 'LR':
            segs[s] = [(RIG.matrix_world @ pb['thigh.' + s].head, RIG.matrix_world @ pb['thigh.' + s].tail), (RIG.matrix_world @ pb['shin.' + s].head, RIG.matrix_world @ pb['shin.' + s].tail)]
        for g in G:
            gv, gf = ev(g); bvh = BVHTree.FromPolygons(gv, gf); n = 0; mx = 0
            for i, p in enumerate(jv):
                if rest[i].z > .80 or abs(rest[i].x) < .01: continue
                s = 'L' if rest[i].x > 0 else 'R'; best = None
                for h, t in segs[s]:
                    q, k = intersect_point_line(p, h, t); k = min(1, max(0, k)); q = h.lerp(t, k)
                    if best is None or (p - q).length < (p - best).length: best = q
                dv = p - best; L = dv.length
                hit = bvh.ray_cast(best, dv.normalized(), L + .02)
                if hit[0] is not None and hit[3] < L: n += 1; mx = max(mx, L - hit[3])
            if n and (g.name not in worst or mx > worst[g.name][1]): worst[g.name] = (n, mx, act, f)
print('GUARDS', {k: (v[0], round(v[1] * 1000, 1), v[2], v[3]) for k, v in worst.items()} or 'none')
