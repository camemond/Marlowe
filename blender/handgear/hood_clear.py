"""Welding hood clear of the head (15 Dec 2026). python3 -I hood_clear.py <models dir> <out held items blend>
The hood rides rigidly on the head bone, the head's skin does not (its head-bone weight falls to .8 at the ears), so in the
weld's nod the skin rose through the head band. For every WeldStart/WeldLoop frame the head is taken into the hood's own
frame; each point of the head band is moved straight out from the head centre until it is MARG (env, 10 mm: room
for a buzz cut pressed under it) outside the head in every frame; each point then takes the largest move within 25 mm of it,
so the band moves out as a whole and keeps its thickness. Only Held_hood changes."""
import bpy, sys, os, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
M, OUT = sys.argv[-2], sys.argv[-1]; MARG = float(os.environ.get("MARG", .010))
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, "Marlowe player rigged.blend"))
RIG = bpy.data.objects["Marlowe_rig"]
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name == "Head": bpy.data.objects.remove(o)
with bpy.data.libraries.load(os.path.join(M, "Marlowe player story parts.blend"), link=False) as (s, d): d.objects = ["Head"]
with bpy.data.libraries.load(os.path.join(M, "Marlowe player animations.blend"), link=False) as (s, d2): d2.actions = ["WeldStart", "WeldLoop"]
HD = d.objects[0]; bpy.context.scene.collection.objects.link(HD); HD.parent = RIG
for md in HD.modifiers:
    if md.type == "ARMATURE": md.object = RIG
if HD.data.shape_keys:
    for k in HD.data.shape_keys.key_blocks: k.value = 0
with bpy.data.libraries.load(os.path.join(M, "Marlowe held items.blend"), link=False) as (s, d3): d3.objects = ["Held_hood"]
H = d3.objects[0]
g = list(H["grip"]); G = Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
dg = bpy.context.evaluated_depsgraph_get(); ad = RIG.animation_data_create()
CC = Vector((0, 0, 1.66))
hv = [v.co.copy() for v in H.data.vertices]
need = [0.0] * len(hv)
band = [False] * len(hv)  # only the head band moves (the shell and lens hang in front of the face)
for pg in H.data.polygons:
    if H.data.materials[pg.material_index].name == 'item_hood_band':
        for v in pg.vertices: band[v] = True
for an in ("WeldStart", "WeldLoop"):
    a = bpy.data.actions[an]; ad.action = a
    if hasattr(ad, "action_slot") and a.slots: ad.action_slot = a.slots[0]
    for f in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1):
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        l, r, _ = (RIG.matrix_world @ RIG.pose.bones["head"].matrix).decompose()
        HM = Matrix.Translation(l) @ r.to_matrix().to_4x4() @ G; inv = HM.inverted()
        e = HD.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
        pts = [inv @ (e.matrix_world @ v.co) for v in me.vertices]; tris = [tuple(t.vertices) for t in me.loop_triangles]
        e.to_mesh_clear(); B = BVHTree.FromPolygons(pts, tris)
        for i, p in enumerate(hv):
            if not band[i]: continue
            dr = (p - CC).normalized(); hit = B.ray_cast(CC + dr * .2, -dr, .2)  # from 20 cm out: the Head mesh also holds the body
            if not hit[0]: continue
            want = (hit[0] - CC).length + MARG; have = (p - CC).length
            need[i] = max(need[i], want - have)
kd = KDTree(len(hv))
for i, p in enumerate(hv): kd.insert(p, i)
kd.balance()
mv = [max([need[j] for _, j, _ in kd.find_range(p, .025)] + [0]) for p in hv]
n = 0
for i, v in enumerate(H.data.vertices):
    if mv[i] > 1e-5: v.co = v.co + (v.co - CC).normalized() * mv[i]; n += 1
print("hood points moved", n, "most mm", round(max(mv) * 1000, 1))
if os.environ.get("DBG"):
    vm={}
    for p in H.data.polygons:
        for v in p.vertices: vm[v]=H.data.materials[p.material_index].name
    for i in sorted(range(len(hv)),key=lambda i:-need[i])[:25]:
        if need[i]>0: print(i,vm.get(i),tuple(round(c,3) for c in hv[i]),'need mm',round(need[i]*1000,1))
# save into the held items blend (only Held_hood's mesh changes)
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, "Marlowe held items.blend"))
T = bpy.data.objects["Held_hood"]
for i, v in enumerate(T.data.vertices): v.co = hv[i] + ((hv[i] - CC).normalized() * mv[i] if mv[i] > 1e-5 else Vector())
T.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
