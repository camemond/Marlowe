"""Innolugu's scalp under hair C (18 Dec 2026, Cam: "back of his head goes bald while typing"). Hair C is a tall fan on the crown,
so the back and sides of his skull under and below the spikes showed bare skin; at the rack his back faces you. This copies the Head
faces above his hairline (lower at the back, down to the nape line of the fan, rising round the sides to the front hairline),
pushes them out 2.5 mm and colours them the hair's dark root colour: object Scalp_innoC, with the Head's own skin weights.
Designed by Claude, no reference. python3 -I scalp_patch.py <suit.blend>   (saves the blend in place)"""
import bpy, bmesh, sys, math
from mathutils import Vector as V
B = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=B)
rig = bpy.data.objects['Marlowe_rig']; H = bpy.data.objects['Head']; hair = bpy.data.objects['Hair_innoC']
if 'Scalp_innoC' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['Scalp_innoC'])
# where the patch stops, by direction round the head (0 = straight back, 180 = the face): the fan's lowest point behind,
# the ears at the sides, the hairline at the front
CUT = [(0, 1.475), (35, 1.485), (65, 1.54), (90, 1.625), (115, 1.685), (140, 1.705), (180, 1.715)]
def cut(a):
    a = abs((a + 180) % 360 - 180)
    for (a0, z0), (a1, z1) in zip(CUT, CUT[1:]):
        if a <= a1: return z0 + (z1 - z0) * (a - a0) / (a1 - a0)
    return CUT[-1][1]
C0 = V((0, .005, 0))
W = H.matrix_world
bm = bmesh.new(); bm.from_mesh(H.data); bm.transform(W)
sm = H.data.materials.find('skin')
keep = []
for f in bm.faces:
    if f.material_index != sm: continue
    c = f.calc_center_median()
    if c.z < 1.43: continue
    a = math.degrees(math.atan2(c.x - C0.x, c.y - C0.y))
    if c.z > cut(a): keep.append(f)
out = bmesh.new(); m = {}
for f in keep:
    vs = []
    for v in f.verts:
        if v.index not in m: m[v.index] = out.verts.new(v.co + v.normal.normalized() * .0025)
        vs.append(m[v.index])
    out.faces.new(vs)
out.verts.index_update()
m = {k: v for k, v in m.items()}
idx = {k: v.index for k, v in m.items()}
me = bpy.data.meshes.new('Scalp_innoC'); out.to_mesh(me); out.free(); bm.free()
o = bpy.data.objects.new('Scalp_innoC', me); bpy.context.scene.collection.objects.link(o); o.parent = rig
mat = bpy.data.materials.new('inno_scalp'); mat.use_nodes = True; bs = mat.node_tree.nodes['Principled BSDF']
h2 = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
bs.inputs['Base Color'].default_value = h2('#2a2a2e') + (1,); bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0
me.materials.append(mat)
# the patch bends with the head's own skin weights (head and neck), so the skin under it can't push through when he looks down
gn = {g.index: g.name for g in H.vertex_groups}; VG = {}
for si, nv in idx.items():
    for ge in H.data.vertices[si].groups:
        if ge.weight < .001: continue
        n = gn[ge.group]
        if n not in VG: VG[n] = o.vertex_groups.new(name=n)
        VG[n].add([nv], ge.weight, 'REPLACE')
md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
for p in me.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=B)
print('Scalp_innoC', sum(len(p.vertices) - 2 for p in me.polygons), 'tris', len(keep), 'faces')
