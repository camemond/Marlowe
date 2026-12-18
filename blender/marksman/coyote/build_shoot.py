"""Coyote-leather shooting jacket (level-40 Marksmanship, 17 Dec 2026; preview): the padded jacket's build (build_padj.py, the
Story track jacket shape, set back 2 mm outside it) with the leather texture from tex_shoot.py and coyote materials.
Generated from build_padj.py; same usage and env (TRIS, KEEPF, BR, BUMP, OFF)."""
"""Padded jacket (jacket, 14 Dec 2026, Marksmanship 30 body; preview). Cam: "use ... the track jacket as the template", no more than 800 tris.
The story Top_track (Wen full-zip, 1,088 tris) is the shape. Its four sleeve stripes are dropped, the body and collar are decimated
(Collapse, X symmetry) to fit the budget, then every point is set back at least OFF (2 mm) outside the track jacket's own surface so
the shape stays the track jacket's (the body's Fit_track key fits under it). One textured material `padj` (tex_padj.py: quilting,
rib hem and cuffs painted), collar `padj_band`, zip and pull `padj_zip`.
Usage: python3 -I build_padj.py <models dir> <texture.png> <out.blend>   env TRIS (800|600|450)"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, TEX, OUT = sys.argv[-3:]
TRIS = int(os.environ.get('TRIS', 800)); BR = float(os.environ.get('BR', 5)) / 100
# BUMP='x,y,z,mm;...': extra set-back round body points that came through after decimating (mirrored in x)
BUMP = [tuple(float(a) for a in b.split(',')) for b in os.environ.get('BUMP', '').split(';') if b]
OFF = float(os.environ.get('OFF', 2)) / 1000
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d): d.objects = ['Top_track']
ob = d.objects[0]; sc = bpy.context.scene; sc.collection.objects.link(ob)
ob.name = 'Top_shooting_jacket'; ob.data.name = 'Top_shooting_jacket'; ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
me = ob.data; MN = [m.name for m in me.materials]
# original surface for the set-back
bm0 = bmesh.new(); bm0.from_mesh(me); BV = BVHTree.FromBMesh(bm0)
# parts
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
seen = set(); parts = []
for f in bm.faces:
    if f.index in seen: continue
    st = [f]; p = []; seen.add(f.index)
    while st:
        g = st.pop(); p.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); st.append(h)
    parts.append(p)
parts.sort(key=len, reverse=True)
tag = {}
for i, p in enumerate(parts):
    mats = {MN[f.material_index] for f in p}
    if i == 0: k = 'body'
    elif 'track_zip' in mats: k = 'zip'
    elif 'track_pull' in mats: k = 'pull'
    elif len(p) > 50: k = 'collar'
    else: k = 'stripe'
    for f in p: tag[f.index] = k
bmesh.ops.delete(bm, geom=[f for f in bm.faces if tag[f.index] == 'stripe'], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
K = {'body': 0, 'collar': 1, 'zip': 2, 'pull': 2}
bm.faces.ensure_lookup_table()
grp = [tag[f.index] for f in bm.faces]  # survives delete? indices shift; recompute from material instead
for f in bm.faces:
    mn = MN[f.material_index]
    f.material_index = 2 if mn in ('track_zip', 'track_pull') else (1 if (f.calc_center_median().z > 1.44 and abs(f.calc_center_median().x) < .1 and mn == 'track_trim') else 0)
bm.to_mesh(me); bm.free()
# split by material into objects, decimate body/collar, join
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
objs = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith('Top_shooting_jacket')]
by = {}
print("OBJS", [(o.name, sorted({p.material_index for p in o.data.polygons})) for o in objs])
IDX = {'track': 0, 'track_trim': 1, 'track_zip': 2}
for o in objs: by[IDX[o.data.materials[o.data.polygons[0].material_index].name]] = o
zt = tris(by[2]); share = {800: (.84, .16), 600: (.85, .15), 450: (.86, .14)}.get(TRIS, (.84, .16))
left = TRIS - zt - int(os.environ.get('SLACK', 22))  # room for the open zip's cut
for mi, sh in ((0, share[0]), (1, share[1])):
    o = by[mi]; tgt = int(left * sh)
    if tris(o) > tgt:
        dm = o.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'; dm.ratio = tgt / tris(o)
        dm.use_symmetry = True; dm.symmetry_axis = 'X'
        if mi == 0 and float(os.environ.get('KEEPF', 0)) > 0:  # optional: keep the armpits detailed: big faces there fold inside out when the arm is down
            kg = o.vertex_groups.new(name='_keep')
            for v in o.data.vertices:
                c = v.co; w = 0.
                if (.16 < abs(c.x) < .34 and 1.25 < c.z < 1.55) or .40 < abs(c.x) < .56: w = 1.  # armpits and shoulder caps, elbows
                kg.add([v.index], 1. - w, 'REPLACE')
            dm.vertex_group = '_keep'; dm.vertex_group_factor = float(os.environ.get('KEEPF', 20))
        bpy.context.view_layer.objects.active = o
        # decimate must come before the armature
        while o.modifiers[0].name != 'dec': bpy.ops.object.modifier_move_up(modifier='dec')
        bpy.ops.object.modifier_apply(modifier='dec')
bpy.ops.object.select_all(action='DESELECT')
for o in by.values(): o.select_set(True)
bpy.context.view_layer.objects.active = by[0]; bpy.ops.object.join(); ob = by[0]; ob.name = 'Top_shooting_jacket'; me = ob.data; me.name = 'Top_shooting_jacket'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
for o in [ob]:
    if '_keep' in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups['_keep'])
# weights: copied from the track jacket (nearest face, interpolated) so it bends exactly like the track jacket
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s2, d2): d2.objects = ['Top_track']
src = d2.objects[0]; sc.collection.objects.link(src)
for m in list(src.modifiers): src.modifiers.remove(m)
for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
for g in src.vertex_groups: ob.vertex_groups.new(name=g.name)
dt = ob.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = src; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.context.view_layer.objects.active = ob
while ob.modifiers[0].name != 'dt': bpy.ops.object.modifier_move_up(modifier='dt')
bpy.ops.object.modifier_apply(modifier='dt'); bpy.data.objects.remove(src)
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
# set back: every point at least OFF outside the track jacket's surface (along that surface's normal)
NB = 0
for v in me.vertices:
    hit = BV.find_nearest(v.co)
    if hit[0] is None: continue
    loc, nrm = hit[0], hit[1]
    dd = (v.co - loc).dot(nrm)
    want = OFF
    for (bx, by_, bz, bmm) in BUMP:
        for sx in (1, -1):
            r = (Vector((sx * bx, by_, bz)) - loc).length
            if r < BR: want = max(want, OFF + bmm / 1000 * (1 - r / BR) ** 1.5)
    if want > OFF: NB += 1
    if dd < want: v.co = v.co + nrm * (want - dd)
MI = {'track': 0, 'track_trim': 1, 'track_zip': 2}
for p in me.polygons: p.material_index = MI[me.materials[p.material_index].name]
# open zip (Cam: "Unzip the zipper an inch", then "Unzip it another inch. Spread open the collar where it's unzipped"): the zip
# stops UNZ (2 in) below its top, the front of the body and the collar are cut open at x=0 above that point and both sides fold
# apart into a V: each side SPREAD at the collar top, fading out WIDE to the side; the collar's front opens 1.8x as far
UNZ = float(os.environ.get('UNZ', 5.08)) / 100; SPREAD = float(os.environ.get('SPREAD', 3.0)) / 100; WIDE = float(os.environ.get('WIDE', 8)) / 100
import bmesh as _b
b3 = _b.new(); b3.from_mesh(me)
zipv = [v for f in b3.faces if f.material_index == 2 for v in f.verts]
ZT = max(v.co.z for v in zipv); ZC = ZT - UNZ
dz = [f for f in b3.faces if f.material_index == 2 and f.calc_center_median().z > ZC]
_b.ops.delete(b3, geom=dz, context='FACES'); _b.ops.delete(b3, geom=[v for v in b3.verts if not v.link_faces], context='VERTS')
zipf = [f for f in b3.faces if f.material_index == 2]
ZMAX = max(v.co.z for f in b3.faces if f.material_index != 2 for v in f.verts if abs(v.co.x) < .03 and v.co.y < 0)
front = [f for f in b3.faces if f.material_index != 2 and any(v.co.z > ZC - .004 for v in f.verts)
         and any(v.co.y < 0 for v in f.verts) and min(abs(v.co.x) for v in f.verts) < .03]
geom = list({x for f in front for x in list(f.verts) + list(f.edges)}) + front
r = _b.ops.bisect_plane(b3, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0), dist=1e-5)
cut = [e for e in b3.edges if all(abs(v.co.x) < 2e-4 and v.co.y < 0 for v in e.verts) and min(v.co.z for v in e.verts) > ZC - 1e-4
       and len(e.link_faces) == 2 and e.link_faces[0].material_index != 2]
_b.ops.split_edges(b3, edges=cut)
dl = b3.verts.layers.deform.verify()
mv = []
for v in b3.verts:
    if abs(v.co.x) < WIDE and v.co.z > ZC and v.co.y < 0 and v.link_faces and not all(f.material_index == 2 for f in v.link_faces):
        if abs(v.co.x) < 2e-4:
            ox = [u.co.x for f in v.link_faces for u in f.verts if abs(u.co.x) > 2e-4]
            if not ox: continue
            sg = 1 if sum(ox) > 0 else -1
        else: sg = 1 if v.co.x > 0 else -1
        t = min(1., (v.co.z - ZC) / max(1e-4, ZMAX - ZC)) ** .5
        col = any(f.material_index == 1 for f in v.link_faces)
        mv.append((v, sg, t * (1 - abs(v.co.x) / WIDE) * (1.8 if col else 1)))
for v, sg, t in mv:
    v.co.x += sg * SPREAD * t
    v.co.y -= .25 * SPREAD * t  # the open edges lift a little off the chest as they fold out
# the pull (deleted with the open part of the zip) hangs again from the new top of the zip, 1.5 mm in front of it
zv2 = list({v for f in zipf for v in f.verts}); top = max(zv2, key=lambda v: v.co.z)
mid = [v for v in zv2 if abs(v.co.z - top.co.z) < .003]; c = sum((v.co for v in mid), Vector()) / len(mid)
n = sum((f.normal for f in zipf), Vector()).normalized(); W = dict(top[dl].items())
base = c + n * .0015 + Vector((0, 0, -.004))
tv = [b3.verts.new(base + Vector(o)) for o in ((-.005, 0, .003), (.005, 0, .003), (.0035, 0, -.022), (-.0035, 0, -.022))]
for v in tv:
    for g, x in W.items(): v[dl][g] = x
tf = b3.faces.new(tv); tf.material_index = 2; tf.normal_update()
if tf.normal.dot(n) < 0: tf.normal_flip()
_b.ops.triangulate(b3, faces=b3.faces)
b3.to_mesh(me); b3.free()
print('ZIP open from', round(ZC, 3), 'to', round(ZMAX, 3), 'cut edges', len(cut))
# UVs
uvl = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    c = p.center; uv = []
    sleeve = abs(c.x) > .235 and c.z > 1.15
    for li in p.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        if p.material_index != 0: uv.append([.99, .99]); continue
        if sleeve:
            a = math.atan2(co.y, co.z - 1.40); u = .5 + a / (2 * math.pi) * (1 if co.x > 0 else -1)
            v = max(.02, min(.45, (abs(co.x) - .18) / .54 * .45))
        else:
            a = math.atan2(co.x, -(co.y - .0)); u = .5 + a / (2 * math.pi)
            v = max(.47, min(1, .47 + (co.z - .95) / .60 * .53))
        uv.append([u, v])
    us = [q[0] for q in uv]
    if max(us) - min(us) > .5:
        for q in uv:
            if q[0] < .5: q[0] += 1
    for li, q in zip(p.loop_indices, uv): uvl.data[li].uv = q
def mat(name, hexc, rough=.75, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    h = hexc.lstrip('#'); lin = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
    bs.inputs['Base Color'].default_value = (*lin, 1); bs.inputs['Roughness'].default_value = rough
    if img:
        im = bpy.data.images.load(img); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
        m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    m.diffuse_color = (*lin, 1); return m
ms = [mat('shoot', '#8a6c4c', .85, TEX), mat('shoot_band', '#4f3b29', .9), mat('shoot_zip', '#4a4d50', .5)]
old = list(me.materials)
while len(me.materials) < 3: me.materials.append(None)
for i, m in enumerate(ms): me.materials[i] = m
while len(me.materials) > 3: me.materials.pop(index=len(me.materials) - 1)
for m in old:
    if m and m.users == 0: bpy.data.materials.remove(m)
# glTF keeps 4 weights a point
gi = {g.index: g for g in ob.vertex_groups}
for v in me.vertices:
    gs = sorted(v.groups, key=lambda g: -g.weight)
    for g in gs[4:]: gi[g.group].remove([v.index])
    t = sum(g.weight for g in gs[:4])
    if t > 0:
        for g in gs[:4]: gi[g.group].add([v.index], g.weight / t, 'REPLACE')
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
# smooth, with sharp edges only on the hem and cuff rims and the collar (decimating lost the track jacket's split normals; sharp
# edges everywhere by angle made a flat dark patch where the sleeve folds against the side at the armpit)
import bmesh as _bm
for p in me.polygons: p.use_smooth = True
b2 = _bm.new(); b2.from_mesh(me); SA = math.radians(float(os.environ.get('SMA', 50)))
sharp = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
b2.edges.ensure_lookup_table()
for e in b2.edges:
    c = (e.verts[0].co + e.verts[1].co) / 2; ok = False
    if len(e.link_faces) == 2 and e.calc_face_angle(0) > SA:
        ok = c.z < 1.0 or abs(c.x) > .68 or any(f.material_index == 1 for f in e.link_faces)
    sharp.data[e.index].value = ok
b2.free()
print("BUMPED", NB); print('PADJ tris', tris(ob), 'by mat', [sum(len(p.vertices) - 2 for p in me.polygons if p.material_index == i) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
