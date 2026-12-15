"""Lower-triangle copy of an approved base top for an NPC (15 Dec 2026, Cam: "keep triangles on each clothes piece under 800").
The source top's shape is kept: its big loose parts (body, hood, collar) are Collapse-decimated with X symmetry, small parts
(zip, buttons, drawstrings, pull) are kept as they are; weights are copied back from the source (nearest face, interpolated),
then every point is set back at least OFF (2 mm) outside the source's surface, so the skin body's Fit_<top> key still fits under it.
Usage: python3 -I reduce_top.py <source blend> <object> <tris> <out blend> [new object name]   env OFF (mm), SMALL (faces), DROP (materials, comma list)"""
import bpy, bmesh, sys, os
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, NAME, TRIS, OUT = A[0], A[1], int(A[2]), A[3]; NEW = A[4] if len(A) > 4 else NAME
OFF = float(os.environ.get('OFF', 2)) / 1000; SMALL = int(os.environ.get('SMALL', 60)); KEEPF = float(os.environ.get('KEEPF', 0))
DROP = [s for s in os.environ.get('DROP', '').split(',') if s]
MD = os.path.dirname(os.path.abspath(SRC))
bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe player rigged.blend'))
sc = bpy.context.scene; RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o)
def grab():
    with bpy.data.libraries.load(SRC, link=False) as (s, d): d.objects = [NAME]
    o = d.objects[0]; sc.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
    for a in list(bpy.data.objects):
        if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
    return o
ob = grab(); ob.name = NEW; ob.data.name = NEW; me = ob.data
if ob.data.shape_keys: raise SystemExit('source has shape keys')
if DROP:
    bm = bmesh.new(); bm.from_mesh(me); MN = [m.name if m else '' for m in me.materials]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if MN[f.material_index] in DROP], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free()
def nohood(me):
    bmh = bmesh.new(); bmh.from_mesh(me); seen = set(); kill = []
    for f in bmh.faces:
        if f.index in seen: continue
        st = [f]; comp = []; seen.add(f.index)
        while st:
            g = st.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        if len(comp) > SMALL and min(v.co.z for g in comp for v in g.verts) > 1.25: kill += comp
    bmesh.ops.delete(bmh, geom=kill, context='FACES'); bmesh.ops.delete(bmh, geom=[v for v in bmh.verts if not v.link_faces], context='VERTS')
    bmh.to_mesh(me); bmh.free()
if os.environ.get('NOHOOD'): nohood(me)   # drop the lying-down hood from the source too, so the set-back follows the shirt, not the hood
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); BV = BVHTree.FromBMesh(bm0)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
T0 = tris(ob)
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
parts = [o for o in sc.objects if o.type == 'MESH']
if os.environ.get('NOHOOD'):   # hood up (street punk): drop the hood lying on the back (big loose parts wholly above z 1.25)
    for o in list(parts):
        if tris(o) > SMALL and min(v.co.z for v in o.data.vertices) > 1.25: parts.remove(o); bpy.data.objects.remove(o)
big = [o for o in parts if tris(o) > SMALL]; small = [o for o in parts if tris(o) <= SMALL]
HOODW = float(os.environ.get('HOODW', 1))  # weight of parts lying wholly above z 1.25 (a hood lying down) in the share of the budget
def wt(o): return tris(o) * (HOODW if min(v.co.z for v in o.data.vertices) > 1.25 else 1)
keep = sum(tris(o) for o in small); left = TRIS - keep; tb = sum(wt(o) for o in big)
print('SRC', NAME, T0, 'parts', [tris(o) for o in parts], 'kept', keep)
for o in big:
    tgt = max(24, int(left * wt(o) / tb))
    if tris(o) <= tgt: continue
    dm = o.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = tgt / tris(o) * .985
    if KEEPF > 0:  # keep the armpits (and shoulder caps) denser: big faces there let the body through when the arm swings
        kg = o.vertex_groups.new(name='_keep')
        for v in o.data.vertices:
            c = v.co; w = 1. if (.13 < abs(c.x) < .34 and 1.20 < c.z < 1.52) else 0.
            kg.add([v.index], 1. - w, 'REPLACE')
        dm.vertex_group = '_keep'; dm.vertex_group_factor = KEEPF
    dm.use_symmetry = abs(sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)) < .02; dm.symmetry_axis = 'X'
    bpy.context.view_layer.objects.active = o
    while o.modifiers[0].name != 'dec': bpy.ops.object.modifier_move_up(modifier='dec')
    bpy.ops.object.modifier_apply(modifier='dec')
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
main = max(parts, key=tris); bpy.context.view_layer.objects.active = main; bpy.ops.object.join(); ob = main
ob.name = NEW; ob.data.name = NEW; me = ob.data
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
# weights back from the source
src = grab(); src.name = '_src'
if os.environ.get('NOHOOD'): nohood(src.data)
for m in list(src.modifiers): src.modifiers.remove(m)
for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
for g in src.vertex_groups: ob.vertex_groups.new(name=g.name)
dt = ob.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = src; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.context.view_layer.objects.active = ob
while ob.modifiers[0].name != 'dt': bpy.ops.object.modifier_move_up(modifier='dt')
bpy.ops.object.modifier_apply(modifier='dt'); bpy.data.objects.remove(src)
# 4 bones a point, like glTF
gi = {g.index: g for g in ob.vertex_groups}
for v in me.vertices:
    gs = sorted(v.groups, key=lambda g: -g.weight)
    for g in gs[4:]: gi[g.group].remove([v.index])
    t = sum(g.weight for g in gs[:4])
    if t > 0:
        for g in gs[:4]: gi[g.group].add([v.index], g.weight / t, 'REPLACE')
# set back outside the source surface
n = 0
for v in me.vertices:
    loc, nrm, i, d = BV.find_nearest(v.co)
    if loc is None: continue
    dd = (v.co - loc).dot(nrm)
    if dd < OFF: v.co = v.co + nrm * (OFF - dd); n += 1
# the source's own split normals don't survive the decimation (they shaded whole fronts black): plain smooth normals, with the
# hard edges kept only at open rims (hems, cuffs, collar edges)
if me.has_custom_normals:
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.mode_set(mode='OBJECT')
for p in me.polygons: p.use_smooth = True
# hard edges where the cloth turns sharply (hems and cuffs turning in, pocket edges, collar rims): with the big decimated faces a smooth
# normal there shaded the whole lower front dark
me.set_sharp_from_angle(angle=__import__('math').radians(float(os.environ.get('SHARP', 50))))
print('TRIS', NEW, T0, '->', tris(ob), 'set back', n)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in (NEW,): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
