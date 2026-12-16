"""Field jacket (16 Dec 2026, the 2D top option `field`; designed by Claude from the 2D drawing: an olive jacket with a darker collar
and chest pocket). The approved story Top_collared with its shape unchanged (build_blazer.py's method), so the body under it uses
Fit_collared and nothing needs refitting:
  - the shirt's collar becomes the jacket's collar (field_collar, the trim colour)
  - the button placket becomes a covered storm flap (field_flap); the five buttons become dark snaps on it (field_snap)
  - four bellows pockets, two on the chest and two bigger ones at the hips: the front's own faces cut along their outlines
    and recoloured (pocket field_pocket, flap field_flap), with a snap on each flap
Plain colours the page tints: field = top colour, field_pocket / field_flap darker shades, field_collar = trim colour.
Usage: python3 -I build_field.py <models dir> <out.blend>   env SRC=<blend with a (reduced) Top_collared>, NAME (Top_field)"""
import bpy, bmesh, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT = sys.argv[-2:]
SRC = os.environ.get('SRC', MD + '/Marlowe player story parts.blend'); NAME = os.environ.get('NAME', 'Top_field')
ZB = 1.185; SL = .215
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(SRC, link=False) as (s, d): d.objects = ['Top_collared']
ob = d.objects[0]; bpy.context.scene.collection.objects.link(ob); ob.name = NAME; ob.data.name = NAME
ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
for a in list(bpy.data.objects):
    if a.type == 'ARMATURE' and a is not RIG: bpy.data.objects.remove(a)
me = ob.data; me.materials.clear()
MATS = ('field', 'field_collar', 'field_pocket', 'field_flap', 'field_snap')
for nm in MATS: me.materials.append(bpy.data.materials.new('_' + nm))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
def islands():
    seen = set(); parts = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; p = []; seen.add(f)
        while st:
            g = st.pop(); p.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        parts.append(p)
    return sorted(parts, key=len, reverse=True)
parts = islands(); body = parts[0]; rest = parts[1:]
buttons = sorted([p for p in rest if len(p) < 10], key=lambda p: -p[0].calc_center_median().z)
others = [p for p in rest if p not in buttons]
collar = max(others, key=lambda p: min(v.co.z for f in p for v in f.verts))
placket = [p for p in others if p is not collar][0]
for f in body: f.material_index = 0
for f in collar: f.material_index = 1
bodyset = set(body)
_faces = list(bm.faces); bvh = BVHTree.FromBMesh(bm)
def cast(x, z):
    """the body's front at (x, z)"""
    o = Vector((x, -1, z))
    while True:
        h = bvh.ray_cast(o, Vector((0, 1, 0)))
        if h[0] is None: raise RuntimeError('no body at %s %s' % (x, z))
        if _faces[h[2]] in bodyset: return h[0], h[1]
        o = h[0] + Vector((0, 1e-4, 0))
def front(f):
    c = f.calc_center_median(); return f in bodyset and c.y < -.02 and abs(c.x) < .2
def region(poly, mat, only=None):
    """paint the body's front inside a convex polygon of (x, z) points: the faces are cut along each side first (no point moves)"""
    cx = sum(p[0] for p in poly) / len(poly); cz = sum(p[1] for p in poly) / len(poly)
    x0 = min(p[0] for p in poly) - .01; x1 = max(p[0] for p in poly) + .01; z0 = min(p[1] for p in poly) - .01; z1 = max(p[1] for p in poly) + .01
    sides = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        n = Vector((b[1] - a[1], 0, -(b[0] - a[0]))).normalized()
        if n.x * (cx - a[0]) + n.z * (cz - a[1]) > 0: n = -n  # outward
        sides.append((Vector((a[0], 0, a[1])), n))
    for co, n in sides:
        fr = [f for f in bm.faces if front(f) and max(v.co.x for v in f.verts) > x0 and min(v.co.x for v in f.verts) < x1 and max(v.co.z for v in f.verts) > z0 and min(v.co.z for v in f.verts) < z1]
        geom = fr + list({e for f in fr for e in f.edges}) + list({v for f in fr for v in f.verts})
        r = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=co, plane_no=n)
        bodyset.update(g for g in r['geom'] if isinstance(g, bmesh.types.BMFace))
    for f in bm.faces:
        if not front(f) or (only is not None and f.material_index != only): continue
        c = f.calc_center_median()
        if all((c.x - co.x) * n.x + (c.z - co.z) * n.z < 0 for co, n in sides): f.material_index = mat
snaps = []
for s in (1, -1):
    region([(s * .048, 1.248), (s * .128, 1.248), (s * .128, 1.322), (s * .048, 1.322)], 2, 0)      # chest pocket
    region([(s * .044, 1.318), (s * .132, 1.318), (s * .132, 1.346), (s * .044, 1.346)], 3)         # its flap
    region([(s * .058, 1.012), (s * .152, 1.012), (s * .152, 1.104), (s * .058, 1.104)], 2, 0)      # hip pocket
    region([(s * .054, 1.100), (s * .156, 1.100), (s * .156, 1.132), (s * .054, 1.132)], 3)         # its flap
    snaps += [(s * .088, 1.326), (s * .105, 1.108)]
fr = [f for f in bm.faces if front(f)]
bmesh.ops.dissolve_limit(bm, angle_limit=.004, use_dissolve_boundaries=False, verts=list({v for f in fr for v in f.verts}), edges=list({e for f in fr for e in f.edges}), delimit={'MATERIAL', 'SHARP', 'SEAM'})
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
for f in placket: 
    if f.is_valid: f.material_index = 3
for p in buttons:
    for f in p: f.material_index = 4
# a snap on each pocket flap: a small square 2 mm off the cloth
_faces = list(bm.faces); bvh = BVHTree.FromBMesh(bm); bodyset = {f for f in bm.faces if f.material_index in (0, 2, 3) and f not in set(placket)}
for x, z in snaps:
    pt, n = cast(x, z); r = .0055
    vs = [bm.verts.new(Vector((x + dx * r, pt.y - .002, z + dz * r))) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs); f.material_index = 4
    if f.normal.y > 0: f.normal_flip()
bm.normal_update()
for f in bm.faces:
    if f.material_index == 4 and len(f.verts) == 4 and f.calc_area() < 2e-4 and f.normal.y > 0: f.normal_flip()
bm.to_mesh(me); bm.free()
# the snaps move with the cloth under them
import numpy as np
from mathutils.kdtree import KDTree
cl = [v for v in me.vertices if v.groups]; kd = KDTree(len(cl))
for i_, v in enumerate(cl): kd.insert(v.co, i_)
kd.balance()
for v in me.vertices:
    if not v.groups:
        src = cl[kd.find(v.co)[1]]
        for g in src.groups: ob.vertex_groups[g.group].add([v.index], g.weight, 'REPLACE')
def mat(name, hexc, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    h = hexc.lstrip('#'); lin = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
    bs.inputs['Base Color'].default_value = (*lin, 1); bs.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*lin, 1); m.use_backface_culling = False; return m
for i, (nm, c) in enumerate(zip(MATS, ('#4a5038', '#3a4030', '#434932', '#3b402c', '#22241c'))):
    old = me.materials[i]; me.materials[i] = mat(nm, c); bpy.data.materials.remove(old); me.materials[i].name = nm
print('FIELD tris', sum(len(p.vertices) - 2 for p in me.polygons), 'by mat', [sum(len(p.vertices) - 2 for p in me.polygons if p.material_index == i) for i in range(5)])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
