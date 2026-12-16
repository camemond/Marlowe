"""Blazer (16 Dec 2026, for Ruth and Ellis; designed by Claude from the 2D blazer: jacket in the top colour, shirt showing in a V).
The approved story Top_collared with its shape unchanged, so the body under it uses Fit_collared and nothing needs refitting:
  - the shirt's collar stays as the shirt's collar (material blazer_shirt), and the body's front inside a V from the neck down to
    the button (z ZB) is cut out as shirt too (two bisect cuts, no point moves); the shirt's placket and top buttons show in the V
  - notched lapels and the collar above the notch: the front's own faces cut along their outlines and recoloured (blazer_lapel)
  - the placket below the V is removed; the two lowest shirt buttons become the blazer's buttons (bigger, blazer_button)
  - front edge line from the button to the hem, two hip pocket flaps and a chest welt pocket on his left (blazer_trim), cut in the same way
    (laid-on pieces were tried first and sank into the chest between their points)
Materials are plain colours the page tints: blazer = top colour, blazer_lapel / blazer_trim / blazer_button darker shades,
blazer_shirt = the look's under / trim colour, blazer_shbtn its buttons.
Usage: python3 -I build_blazer.py <models dir> <out.blend>   env SRC=<blend with a (reduced) Top_collared>, NAME (Top_blazer)"""
import bpy, bmesh, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT = sys.argv[-2:]
SRC = os.environ.get('SRC', MD + '/Marlowe player story parts.blend'); NAME = os.environ.get('NAME', 'Top_blazer')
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
MATS = ('blazer', 'blazer_shirt', 'blazer_lapel', 'blazer_trim', 'blazer_button', 'blazer_shbtn')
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
V = lambda z: SL * (z - ZB)
region([(0, ZB), (V(1.56), 1.56), (-V(1.56), 1.56)], 1)                      # the shirt in the V
for s in (1, -1):
    region([(0, ZB), (s * .097, 1.378), (s * V(1.405), 1.405)], 2, 0)        # lapel
    region([(s * V(1.413), 1.413), (s * .102, 1.407), (s * .096, 1.50), (s * V(1.50), 1.50)], 2, 0)  # the collar above the notch
    region([(s * .075, 1.052), (s * .148, 1.052), (s * .148, 1.086), (s * .075, 1.086)], 3, 0)       # hip pocket flap
region([(.088, 1.278), (.136, 1.278), (.136, 1.291), (.088, 1.291)], 3, 0)   # chest welt pocket, his left
region([(-.007, .9), (-.001, .9), (-.001, ZB), (-.007, ZB)], 3, 0)          # front edge below the button
# take out the cut lines that ended up inside one colour (the cuts ran across the whole band): flat neighbours of one material join again
fr = [f for f in bm.faces if front(f)]
bmesh.ops.dissolve_limit(bm, angle_limit=.004, use_dissolve_boundaries=False, verts=list({v for f in fr for v in f.verts}), edges=list({e for f in fr for e in f.edges}), delimit={'MATERIAL', 'SHARP', 'SEAM'})
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bodyset = {f for f in bm.faces if f.material_index in (0, 1, 2, 3) and f not in set(collar) and f not in set(placket)}
# the placket: only inside the V
pl = set(placket)
for s in (1, -1):
    geom = list(pl) + list({e for f in pl for e in f.edges}) + list({v for f in pl for v in f.verts})
    r = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=Vector((s * -.003, 0, ZB)), plane_no=Vector((s, 0, -SL)).normalized(), clear_outer=True)
    pl = {g for g in r['geom'] if isinstance(g, bmesh.types.BMFace) and g.is_valid} | {f for f in pl if f.is_valid}
for f in pl: f.material_index = 1
# buttons: the shirt's above the V's point stay (if inside the V), the two lowest become the blazer's
kill = []
for p in buttons:
    c = sum((f.calc_center_median() for f in p), Vector()) / len(p)
    vs = {v for f in p for v in f.verts}
    if c.z > ZB:
        if abs(c.x) + .008 < SL * (c.z - ZB): 
            for f in p: f.material_index = 5
        else: kill += p
    else:
        pt, n = cast(c.x, c.z)
        for v in vs: v.co = Vector((c.x + (v.co.x - c.x) * 1.7, pt.y - .0025, c.z + (v.co.z - c.z) * 1.7))
        for f in p: f.material_index = 4
bmesh.ops.delete(bm, geom=kill, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.normal_update(); bm.to_mesh(me); bm.free()
def mat(name, hexc, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    h = hexc.lstrip('#'); lin = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
    bs.inputs['Base Color'].default_value = (*lin, 1); bs.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*lin, 1); m.use_backface_culling = False; return m
for i, (nm, c) in enumerate(zip(MATS, ('#5a5a60', '#e8e4dc', '#515156', '#4a4a4f', '#2e2e32', '#aeaba5'))):
    old = me.materials[i]; me.materials[i] = mat(nm, c); bpy.data.materials.remove(old); me.materials[i].name = nm
print('BLAZER tris', sum(len(p.vertices) - 2 for p in me.polygons), 'by mat', [sum(len(p.vertices) - 2 for p in me.polygons if p.material_index == i) for i in range(6)])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
