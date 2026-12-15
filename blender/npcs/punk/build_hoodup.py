"""Street punk's hood, up (15 Dec 2026, Cam: redesign the street punk on the new bases like the scrappers; his 2D look has the hood up).
A shell round the approved Head + buzz cut (rays from inside the skull, outermost hit, roomier on top and at the back with a soft peak),
open at the face in an oval, kept 12 mm off the hoodie at the neck, cut at the neckline, given 8 mm thickness (inside a dark shade),
weighted to the head and easing into the neck and chest at the bottom. Rebuilt from npc_humans.py's hood for the new head.
python3 -I build_hoodup.py <models dir> <reduced hoodie blend> <out blend>   env LEVEL hi|lo"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
MD, TOPB, OUT = A[:3]; LV = os.environ.get('LEVEL', 'hi'); US, VS = (18, 11) if LV == 'hi' else (14, 8)
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); sc = bpy.context.scene; rig = bpy.data.objects['Marlowe_rig']
for o in list(sc.objects):
    if o.type == 'MESH': bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (a, b): b.objects = ['Head', 'Hair_buzz']
with bpy.data.libraries.load(TOPB, link=False) as (a, c): c.objects = [n for n in a.objects if n.startswith('Top_')][:1]
def bv(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
HD, HR, TT = bv(b.objects[0]), bv(b.objects[1]), bv(c.objects[0])
hb = [v.co for v in b.objects[0].data.vertices if v.co.z > 1.5]
C = V((0, (min(v.y for v in hb) + max(v.y for v in hb)) / 2 + .005, 1.63))
def outer(d):
    best = None
    for T in (HD, HR):
        h = T.ray_cast(C + d * .4, -d, .4)
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    return (best[0] - C).length if best else .1
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=US, v_segments=VS, radius=1)
for v in bm.verts:
    d = v.co.normalized(); r = outer(d)
    off = .024 + .012 * max(0, d.z) + .012 * max(0, d.y)   # roomier on top and at the back
    v.co = C + d * (r + off)
    if d.z > .3 and d.y > 0: v.co += V((0, .012, .008)) * d.z * d.y * 2   # soft peak at the top back
for v in bm.verts:   # below the skull: keep off the hoodie
    if v.co.z < 1.52:
        h = TT.find_nearest(v.co)
        if h[0] and (v.co - h[0]).length < .012: v.co = h[0] + h[1] * .012
bm.faces.ensure_lookup_table(); dead = []
OX, OZ, OH = .074, 1.622, .108
for f in bm.faces:
    c = f.calc_center_median()
    if c.z < 1.44: dead.append(f); continue
    if c.y < C.y - .02 and ((c.x / OX) ** 2 + ((c.z - OZ) / OH) ** 2 < 1 or (c.z < OZ and abs(c.x) < OX * 1.05)): dead.append(f)   # open at the front right down to the neck
bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for v in bm.verts:   # the face opening round, just in front of the face
    if v.is_boundary and v.co.y < C.y - .02 and v.co.z < OZ and v.co.z > 1.445:   # below the cheeks the edges drop straight
        v.co.x = math.copysign(OX, v.co.x); continue
    if v.is_boundary and v.co.y < C.y - .02 and v.co.z > 1.47:
        dx, dz = v.co.x / OX, (v.co.z - OZ) / OH; k = 1 / max(1e-6, math.hypot(dx, dz))
        v.co.x *= k; v.co.z = OZ + (v.co.z - OZ) * k
        h = HD.ray_cast(V((v.co.x, C.y - .4, v.co.z)), V((0, 1, 0)))
        if h[0]: v.co.y = min(v.co.y, h[0].y - .006)
me = bpy.data.meshes.new('Hood_up'); bm.to_mesh(me); bm.free()
ho = bpy.data.objects.new('Hood_up', me); sc.collection.objects.link(ho); ho.parent = rig
for p in me.polygons: p.use_smooth = True
def mat(n, hexc):
    m = bpy.data.materials.new(n); m.use_nodes = True; h = hexc.lstrip('#')
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,); return m
me.materials.append(mat('hoodie', '#7a2626')); me.materials.append(mat('hood_in', '#2a1010'))
mo = ho.modifiers.new('s', 'SOLIDIFY'); mo.thickness = .008; mo.offset = -1; mo.material_offset = 1
bpy.context.view_layer.objects.active = ho; ho.select_set(True); bpy.ops.object.modifier_apply(modifier='s')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
me.set_sharp_from_angle(angle=math.radians(60))
for n in ('head', 'neck', 'chest'): ho.vertex_groups.new(name=n)
for v in me.vertices:
    z = v.co.z; t = max(0, min(1, (z - 1.47) / .07))
    ho.vertex_groups['head'].add([v.index], t, 'REPLACE')
    if t < 1:
        u = max(0, min(1, (z - 1.44) / .04))
        ho.vertex_groups['neck'].add([v.index], (1 - t) * u, 'REPLACE')
        if u < 1: ho.vertex_groups['chest'].add([v.index], (1 - t) * (1 - u), 'REPLACE')
ho.modifiers.new('a', 'ARMATURE').object = rig
print('HOOD', LV, sum(len(p.vertices) - 2 for p in me.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
