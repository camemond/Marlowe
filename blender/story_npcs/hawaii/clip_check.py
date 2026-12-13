"""Hawaiian shirt clip check (13 Dec 2026): does any of the six thrift pants' waist poke out through Top_hawaii?
Relaxed + Walk + Jog, regular and heavy body (Manny's belly field on both). Usage: python3 -I clip_check.py <models dir>"""
import bpy, sys, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
MD = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player thrift pants.blend')
RIG = bpy.data.objects['Marlowe_rig']
def grab(f, names):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = names
    for o in d.objects:
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
    return d.objects
T = grab(MD + '/Marlowe player hawaiian.blend', ['Top_hawaii'])[0]
P = [bpy.data.objects['Bottom_jeans']]
for f, n in (('thrift ripped jeans', 'Bottom_ripped'), ('thrift cargo pants', 'Bottom_cargo'), ('thrift track pants', 'Bottom_track'), ('thrift chinos', 'Bottom_chinos'), ('thrift shorts', 'Bottom_shorts')):
    P += grab(MD + '/Marlowe player %s.blend' % f, [n])
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2):
    d2.actions = [a for a in ('Walk', 'Jog', 'Relaxed') if a not in bpy.data.actions]
def g(d2, s): return math.exp(-d2 / (2 * s * s))
def cl(x, a=0, b=1): return max(a, min(b, x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)
def body(co):
    x, y, z = co; k = g(x * x * .5 + (z - 1.08) ** 2, .14) * (1 - sm((abs(x) - .26) / .06))
    if y < .03: y -= .1 * k * cl((.03 - y) / .12)
    x *= 1 + .16 * k; y *= 1 + .06 * k
    return V((x, y, z))
ORIG = {o.name: [v.co.copy() for v in o.data.vertices] for o in [T] + P}
def heavy(on):
    for o in [T] + P:
        for v, c in zip(o.data.vertices, ORIG[o.name]): v.co = body(c) if on else c
        o.data.update()
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return vs, fs
res = {}
for hv in (0, 1):
    heavy(hv)
    for act, frames in [('Relaxed', [1]), ('Walk', range(1, 28, 3)), ('Jog', range(1, 20, 3))]:
        a = bpy.data.actions[act]; RIG.animation_data_create(); RIG.animation_data.action = a
        try: RIG.animation_data.action_slot = a.slots[0]
        except Exception: pass
        for f in frames:
            bpy.context.scene.frame_set(f)
            tv, tf = ev(T); bvh = BVHTree.FromPolygons(tv, tf); top = max(q.z for q in tv); bot = min(q.z for q in tv)
            hips = RIG.matrix_world @ RIG.pose.bones['hips'].head; sp = RIG.matrix_world @ RIG.pose.bones['spine'].head
            for J in P:
                jv, _ = ev(J); n = 0; mx = 0
                for p in jv:
                    if p.z < bot + .01 or p.z > top: continue
                    k = (p.z - hips.z) / max(1e-6, sp.z - hips.z); c = hips.lerp(sp, k); c.z = p.z
                    dv = p - c; L = dv.length
                    if L < 1e-6: continue
                    hit = bvh.ray_cast(c, dv.normalized(), L + .05)
                    if hit[0] is not None and hit[3] < L: n += 1; mx = max(mx, L - hit[3])
                key = ('heavy ' if hv else '') + J.name
                if n and (key not in res or mx > res[key][1]): res[key] = (n, mx, act, f)
print('CLIP', {k: (v[0], round(v[1] * 1000, 1), v[2], v[3]) for k, v in res.items()} or 'none')
