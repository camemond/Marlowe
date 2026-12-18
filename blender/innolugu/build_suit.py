"""Innolugu's suit preview (18 Dec 2026): the grey suit from his examine text and the old drops: the game's blazer in grey,
grey trousers, white shirt, a cream tie with gold stripes and a pocket square. On top of glasses.blend (hair C, Relaxed).
  A  two-piece: tie + puffed cream pocket square
  B  three-piece: waistcoat in the jacket's V, tie, flat-folded gold square
Each with the tie/square/waistcoat at two triangle counts (hi / lo). python3 -I build_suit.py <models dir> <out blend> <out glb>
Designed by Claude, no reference (the blazer is the approved 793-tri piece, unchanged apart from colour)."""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
M, OB, OG = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, 'preview', 'innolugu', 'glasses.blend'))
rig = bpy.data.objects['Marlowe_rig']
for n in ('Shades_up', 'Shades_collar', 'Top_collared'): bpy.data.objects.remove(bpy.data.objects[n])
with bpy.data.libraries.load(os.path.join(M, 'Marlowe player blazer.blend')) as (a, b): b.objects = ['Top_blazer']
bz = b.objects[0]; bpy.context.scene.collection.objects.link(bz); mw = bz.matrix_world.copy(); bz.parent = rig; bz.matrix_world = mw
for md in bz.modifiers:
    if md.type == 'ARMATURE': md.object = rig
for o in list(bpy.data.objects):
    if o.name.startswith('Marlowe_rig.'): bpy.data.objects.remove(o)
# his hands and shoes (the preview body had none; in the game the page adds them): the slim joined hands and the sneakers, black
with bpy.data.libraries.load(os.path.join(M, 'Marlowe player rigged.blend')) as (a, b): b.objects = ['Hands', 'Shoes']
for o in b.objects:
    bpy.context.scene.collection.objects.link(o); w_ = o.matrix_world.copy(); o.parent = rig; o.matrix_world = w_
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.object = rig
for o in list(bpy.data.objects):
    if o.name.startswith('Marlowe_rig.'): bpy.data.objects.remove(o)
SHOEMATS = {m.name for m in bpy.data.objects['Shoes'].data.materials}
HANDMATS = {m.name for m in bpy.data.objects['Hands'].data.materials}
me = bz.data; W = bz.matrix_world
bvh = BVHTree.FromPolygons([W @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
kd = KDTree(len(me.vertices))
for v in me.vertices: kd.insert(W @ v.co, v.index)
kd.balance()
gn = {g.index: g.name for g in bz.vertex_groups}
def front(x, z, off):
    h = bvh.ray_cast(V((x, -.4, z)), V((0, 1, 0)), 1.)
    return V((x, h[0].y - off, z)) if h[0] else V((x, -.12 - off, z))
def mat(name, col, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0
    h2 = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Closest'; m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value = h2(col) + (1,)
    return m
def tie_img():
    W_, H_ = 16, 64; img = bpy.data.images.new('inno_tie', W_, H_); px = []
    cr, gd = (.93, .9, .8), (.8, .64, .3)
    for j in range(H_):
        for i in range(W_):
            s = ((i + j) % 12) < 2          # thin diagonal gold stripes on cream
            c = gd if s else cr; px += [c[0] ** 2.2, c[1] ** 2.2, c[2] ** 2.2, 1]
    img.pixels = px; img.pack(); return img
TIE = mat('inno_tie', None, tie_img())
def mk(name, verts, faces, uvs=None, m=None):
    mm = bpy.data.meshes.new(name); mm.from_pydata([tuple(v) for v in verts], [], faces); mm.update()
    o = bpy.data.objects.new(name, mm); bpy.context.scene.collection.objects.link(o); o.parent = rig
    if m: mm.materials.append(m)
    if uvs:
        ul = mm.uv_layers.new()
        for p in mm.polygons:
            for li, vi in zip(p.loop_indices, p.vertices): ul.data[li].uv = uvs[vi]
    # skin weights from the nearest blazer vertex
    for i, v in enumerate(mm.vertices):
        _, j, _ = kd.find(v.co)
        for g in me.vertices[j].groups:
            nm = gn[g.group]; vg = o.vertex_groups.get(nm) or o.vertex_groups.new(name=nm); vg.add([i], g.weight, 'REPLACE')
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig
    return o
def tie(name, rows, cols):
    """knot at the collar, blade widening to a point that tucks under the buttoned jacket"""
    zs = [1.468, 1.438] + [1.438 - (1.438 - 1.17) * (k + 1) / rows for k in range(rows)]
    hw = lambda z: .016 if z > 1.44 else (.011 if z > 1.43 else .011 + (.031 - .011) * (1.43 - z) / (1.43 - 1.17))
    verts, uvs, faces = [], [], []
    for r, z in enumerate(zs):
        for c in range(cols + 1):
            t = c / cols; x = (t * 2 - 1) * hw(z)
            bulge = .004 * (1 - abs(t * 2 - 1)) if cols > 1 else .003
            p = front(x, z, .0065 + (.005 if r == 0 else 0) + bulge); verts.append(p); uvs.append((t, (1.47 - z) / .3))
    n = cols + 1
    for r in range(len(zs) - 1):
        for c in range(cols): faces.append((r * n + c, r * n + c + 1, (r + 1) * n + c + 1, (r + 1) * n + c))
    # point: last row's middle drops 2.5 cm
    k = len(verts); verts.append(front(0, 1.145, .0065)); uvs.append((.5, 1.1))
    lr = (len(zs) - 1) * n
    for c in range(cols): faces.append((lr + c, lr + c + 1, k))
    return mk(name, verts, faces, uvs, TIE)
def square(name, puff, col):
    m = mat(name + '_m', col); x0, z0 = .108, 1.335       # wearer's left breast pocket
    base = [front(x0 + d, z0, .006) for d in (-.026, .026)]
    if puff:   # three soft peaks
        pk = [(-.02, .022), (-.002, .03), (.018, .02)]
        verts = base + [front(x0 + dx, z0 + dz, .007) for dx, dz in pk] + [front(x0 + d, z0, .003) for d in (-.009, .009)]
        faces = [(0, 5, 2), (5, 6, 3), (6, 1, 4), (5, 3, 2), (6, 4, 3)]
    else:      # flat TV fold
        verts = base + [front(x0 + .026, z0 + .017, .007), front(x0 - .026, z0 + .017, .007)]
        faces = [(0, 1, 2, 3)]
    o = mk(name, verts, faces, None, m)
    return o
def waistcoat(name, rows):
    m = mat(name + '_m', '#686a72'); verts, faces = [], []
    zs = [1.39 - (1.39 - 1.18) * k / rows for k in range(rows + 1)]
    for z in zs:
        hw = .03 + (.094 - .03) * (1.39 - z) / .21 if z < 1.39 else .03
        for x in (-hw, -.018 if z > 1.3 else -.0, 0, .018 if z > 1.3 else .0, hw): verts.append(front(x, z, .0035))
    for r in range(rows):
        for c in range(4):
            if r * 0 == 0 and c in (1, 2) and zs[r + 1] > 1.29: continue   # the V stays open for the tie
            faces.append((r * 5 + c, r * 5 + c + 1, (r + 1) * 5 + c + 1, (r + 1) * 5 + c))
    o = mk(name, verts, faces, None, m)
    bm = mat(name + '_btn', '#3a3a3e'); o.data.materials.append(bm)
    return o
parts = {}
for lv, rows, cols in (('hi', 6, 2), ('lo', 3, 1)):
    parts['TieA_' + lv] = tie('TieA_' + lv, rows, cols)
    parts['TieB_' + lv] = tie('TieB_' + lv, rows, cols)
    parts['SqA_' + lv] = square('SqA_' + lv, lv == 'hi', '#e8dcb8')
    parts['SqB_' + lv] = square('SqB_' + lv, False, '#c9a24a')
    parts['Vest_' + lv] = waistcoat('Vest_' + lv, 4 if lv == 'hi' else 2)
# colours: grey suit, white shirt
COL = {'blazer': '#8c8e96', 'blazer_lapel': '#7e8088', 'blazer_trim': '#74767e', 'blazer_button': '#2a2a2e', 'blazer_shirt': '#ecebe6', 'blazer_shbtn': '#c8c8c4',
       'jeans': '#8c8e96', 'jeans_seam': '#7e8088'}
for n in SHOEMATS: COL.setdefault(n, '#1a1614')
for n in HANDMATS: COL.setdefault(n, '#4a2e1e')
h2 = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
for m in bpy.data.materials:
    if m.name in COL:
        m.use_nodes = True; bs = m.node_tree.nodes.get('Principled BSDF')
        for l in list(m.node_tree.links):
            if l.to_node == bs and l.to_socket.name == 'Base Color': m.node_tree.links.remove(l)
        bs.inputs['Base Color'].default_value = h2(COL[m.name]) + (1,); bs.inputs['Roughness'].default_value = 1; bs.inputs['Metallic'].default_value = 0
bpy.ops.wm.save_as_mainfile(filepath=OB)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OG, use_selection=True, export_animations=True, export_morph=False, export_apply=False)
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
print('blazer', tri(bz)); [print(k, tri(o)) for k, o in parts.items()]
