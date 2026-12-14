"""Brass knuckles and hand wraps rebuilt on the slim joined hands (14 Dec 2026, Cam: check the knuckles and wraps on the new hands;
both were built on the old, thicker hands and floated off the new ones).
Brass_knuckles (right hand, hand.R): a brass band round the hand where the fingers start (x .797-.833), cast from the hand's own
cross-section there (OUT mm out, THK thick), with four raised knuckle bumps on the back of the hand (+z in the T-pose, thumb at -y).
Held_wraps (both hands): the hand faces from the wrist to the knuckles (|x| < XK) plus the skin body's wrist (|x| .655-.703, from Head's
`torso` part), pushed OFF mm out along their normals, same weights as the skin under them; material item_wraps with a baked
off-white wrap texture (tex_wraps.py, diagonal turns) on UVs round the arm axis.
Usage: python3 -I build_handgear.py <models dir> <wraps texture> <out blend>   env OUT (4), THK (3.5), OFF (2.5), XK (.80)"""
import bpy, bmesh, sys, os, math
from mathutils import Vector
MD, TEX, OUTB = sys.argv[-3:]
OUT = float(os.environ.get('OUT', 2.5)) / 1000; THK = float(os.environ.get('THK', 3.5)) / 1000
OFF = float(os.environ.get('OFF', 2.5)) / 1000; XK = float(os.environ.get('XK', .80))
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); sc = bpy.context.scene
RIG = bpy.data.objects['Marlowe_rig']; H = bpy.data.objects['Hands']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands',): bpy.data.objects.remove(o)
def mat(name, rgb, rough, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*rgb, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = 0
    if img:
        im = bpy.data.images.load(img); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
        m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    m.diffuse_color = (*rgb, 1); return m
# ---------- knuckles ----------
hv = [v.co.copy() for v in H.data.vertices]
X0, X1 = -.797, -.833
sec = [Vector((0, c.y, c.z)) for c in hv if X1 - .006 <= c.x <= X0 + .006]
cy = (min(c.y for c in sec) + max(c.y for c in sec)) / 2; cz = (min(c.z for c in sec) + max(c.z for c in sec)) / 2
N = 16
from mathutils.bvhtree import BVHTree
_b = bmesh.new(); _b.from_mesh(H.data); HB = BVHTree.FromBMesh(_b)
def radius(a, x):  # the hand's surface straight out from the centre line in direction a (ray from outside in)
    d = Vector((0, math.cos(a), math.sin(a))); o = Vector((x, cy, cz)) + d * .2
    h = HB.ray_cast(o, -d, .2)
    return (.2 - h[3]) if h[0] is not None else .01
RA = {x: [radius(2 * math.pi * k / N, x) for k in range(N)] for x in (X0, X1, (X0 + X1) / 2)}
R = [max(RA[X0][k], RA[X1][k], RA[(X0 + X1) / 2][k]) for k in range(N)]
bm = bmesh.new()
def ring(x, extra, bump=0):
    out = []
    for k in range(N):
        a = 2 * math.pi * k / N; d = Vector((0, math.cos(a), math.sin(a)))
        b = bump * max(0, math.sin(a)) ** 3  # raised on the back of the hand (+z)
        out.append(bm.verts.new(Vector((x, cy, cz)) + d * (R[k] + extra + b)))
    return out
Ri0 = ring(X0, OUT); Ri1 = ring(X1, OUT); Ro0 = ring(X0 + .002, OUT + THK, .003); Ro1 = ring(X1 - .002, OUT + THK, .003)
def band(A, B, flip=False):
    for k in range(N):
        q = [A[k], A[(k + 1) % N], B[(k + 1) % N], B[k]]
        f = bm.faces.new(q[::-1] if flip else q)
band(Ro0, Ro1, True); band(Ri1, Ri0, True); band(Ri0, Ro0); band(Ro1, Ri1)
# four knuckle bumps across the back of the band
bumps = []
for i in range(4):
    a = math.radians(55 + 23.3 * i); d = Vector((0, math.cos(a), math.sin(a))); xm = (X0 + X1) / 2
    rr = R[round(a / (2 * math.pi) * N) % N] + OUT + THK + .003
    c = Vector((xm, cy, cz)) + d * rr; t = Vector((0, -math.sin(a), math.cos(a)))
    base = [bm.verts.new(c + Vector((dx, 0, 0)) + t * dt - d * .001) for dx, dt in ((.012, -.007), (.012, .007), (-.012, .007), (-.012, -.007))]
    top = [bm.verts.new(c + d * .006 + Vector((dx, 0, 0)) + t * dt) for dx, dt in ((.008, -.004), (.008, .004), (-.008, .004), (-.008, -.004))]
    bm.faces.new(top[::-1])
    for k in range(4): bm.faces.new([base[k], base[(k + 1) % 4], top[(k + 1) % 4], top[k]][::-1])
    bumps += base + top
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:  # outward from the hand axis
    c = f.calc_center_median(); r = Vector((0, c.y - cy, c.z - cz))
    if abs(f.normal.x) < .7 and f.normal.dot(r) < 0 and f in []: f.normal_flip()
me = bpy.data.meshes.new('Brass_knuckles'); bm.to_mesh(me); bm.free()
K = bpy.data.objects.new('Brass_knuckles', me); sc.collection.objects.link(K); K.parent = RIG
g = K.vertex_groups.new(name='hand.R'); g.add(list(range(len(me.vertices))), 1., 'REPLACE')
K.modifiers.new('Armature', 'ARMATURE').object = RIG
for m in (mat('brass', (.584, .361, .042), .5), mat('brass_shadow', (.323, .195, .019), .6), mat('brass_hi', (.863, .644, .195), .45)): me.materials.append(m)
nb = len(me.polygons) - 4 * 5
for i, p in enumerate(me.polygons):
    p.material_index = 2 if i >= nb else (1 if i >= N * 1 and i < N * 2 else 0)  # bumps highlighted, inner face darker
for p in me.polygons: p.use_smooth = False
# ---------- wraps ----------
def copy_part(src, keep, name):
    o = src.copy(); o.data = src.data.copy(); sc.collection.objects.link(o); o.name = name
    if o.data.shape_keys:
        o.active_shape_key_index = 0; o.shape_key_clear()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free(); return o
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d): d.objects = ['Head']
Hd = d.objects[0]; sc.collection.objects.link(Hd)
TA = Hd.data.attributes['torso']
tor = {i for i, a in enumerate(TA.data) if a.value}
wh = copy_part(H, lambda f: abs(f.calc_center_median().x) < XK + .03, 'Held_wraps')
# clean straight edge at the knuckles: cut the hand copy at |x| = XK (bisect keeps the weights) instead of dropping whole faces,
# which left a zigzag edge with skin showing in the notches (Cam: "Hand wraps are clipping")
_b2 = bmesh.new(); _b2.from_mesh(wh.data)
for sg in (1, -1):
    g = [e for e in _b2.verts[:] + _b2.edges[:] + _b2.faces[:]]
    bmesh.ops.bisect_plane(_b2, geom=g, plane_co=(sg * XK, 0, 0), plane_no=(sg, 0, 0), clear_outer=True)
bmesh.ops.delete(_b2, geom=[v for v in _b2.verts if not v.link_faces], context='VERTS')
_b2.to_mesh(wh.data); _b2.free()
ww = copy_part(Hd, lambda f: all(v.index in tor for v in f.verts) and .655 < abs(f.calc_center_median().x) < .703, 'wrist')
bpy.data.objects.remove(Hd)
for o in (wh, ww):
    o.parent = RIG; o.matrix_parent_inverse.identity()
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.object = RIG
bpy.ops.object.select_all(action='DESELECT'); wh.select_set(True); ww.select_set(True); bpy.context.view_layer.objects.active = wh; bpy.ops.object.join()
W = wh; me = W.data
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0015); bm.normal_update()
# turned-in edge: every open edge gets a lip folding back down to the skin, so no gap shows between the wrap and the hand
bd = [e for e in bm.edges if e.is_boundary]
base = {v: v.co.copy() for e in bd for v in e.verts}
for v in bm.verts: v.co += v.normal * OFF
dl = bm.verts.layers.deform.verify(); nv = {}
for v, c in base.items():
    w = bm.verts.new(c - v.normal * .0004); w[dl] = v[dl]; nv[v] = w  # just under the skin
for e in bd:
    a, b = e.verts; f = bm.faces.new([a, b, nv[b], nv[a]])
bm.to_mesh(me); bm.free()
for a in list(me.attributes):
    if a.name not in ('position', 'sharp_face', 'material_index', '.edge_verts', '.corner_vert', '.corner_edge', '.select_vert', '.select_edge', '.select_poly') and not a.name.startswith('.') and a.domain != 'CORNER':
        try: me.attributes.remove(a)
        except Exception: pass
# keep only the arm/hand bones' groups (the body copy brought the rest)
for g in list(W.vertex_groups):
    if g.name not in ('forearm.L', 'hand.L', 'forearm.R', 'hand.R'): W.vertex_groups.remove(g)
gi = {g.index: g for g in W.vertex_groups}
for v in me.vertices:
    t = sum(g.weight for g in v.groups)
    if t > 0:
        for g in list(v.groups): gi[g.group].add([v.index], g.weight / t, 'REPLACE')
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
uv = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    q = []
    for li in p.loop_indices:
        c = me.vertices[me.loops[li].vertex_index].co
        a = math.atan2(c.z - 1.41, c.y + .005); q.append([.5 + a / (2 * math.pi), (abs(c.x) - .64) / .22])
    us = [a[0] for a in q]
    if max(us) - min(us) > .5:
        for a in q:
            if a[0] < .5: a[0] += 1
    for li, a in zip(p.loop_indices, q): uv.data[li].uv = a
me.materials.clear(); me.materials.append(mat('item_wraps', (.62, .58, .5), .9, TEX))
for p in me.polygons: p.material_index = 0; p.use_smooth = True
print('KNUCKLES tris', sum(len(p.vertices) - 2 for p in K.data.polygons), 'WRAPS tris', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
