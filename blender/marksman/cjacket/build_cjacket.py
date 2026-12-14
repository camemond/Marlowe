"""Canvas work jacket (cjacket, 14 Dec 2026, Marksmanship 10 body; preview).
Cam: "use the collared button up as a base. Replace the buttons with a silver zipper. Make the body tan and make the collar brown",
then "you should not be changing the shape of this shirt at all simply adding a zipper and changing the color".
So: the approved story Top_collared exactly as it is (no geometry change); the 5 buttons are removed, the button placket becomes the
zipper (material cj_zip, silver) and a small pull tab hangs from its top (cj_pull); body cj_canvas (tan), collar cj_collar (brown).
Same shape as the collared shirt, so the body under it uses Fit_collared.
The zipper has a texture (tex_zip.py: silver teeth on tan tape; UVs only on the placket, u across, v down).
Chest pocket (Cam: "add a chest pocket ... same color as the body. You can just paint it on"): cj_canvas has a texture from tex_pocket.py
(flat tan with the pocket on his left chest); front body faces are mapped flat (u = (x+.2)/.4, v = (z-1)/.5), all other faces sit on a
plain tan corner of the image, so the pocket only shows on the front.
Usage: python3 -I build_cjacket.py <models dir> <zip.png> <body.png> <out.blend>   env TAN, BROWN, SILVER (hex) to try other colours"""
import bpy, bmesh, sys, os
from mathutils import Vector
MD, ZIP, BODY, OUT = sys.argv[-4:]
TAN = os.environ.get('TAN', '#b08d5c'); BROWN = os.environ.get('BROWN', '#5a3c26'); SILVER = os.environ.get('SILVER', '#b8bcc2')
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d): d.objects = ['Top_collared']
ob = d.objects[0]; bpy.context.scene.collection.objects.link(ob); ob.name = 'Top_canvas_jacket'; ob.data.name = 'Top_canvas_jacket'
ob.parent = RIG; ob.matrix_parent_inverse.identity()
for m in ob.modifiers:
    if m.type == 'ARMATURE': m.object = RIG
me = ob.data
me.materials.clear()
for nm in ('cj_canvas', 'cj_collar', 'cj_zip', 'cj_pull'): me.materials.append(bpy.data.materials.new('_' + nm))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv.verify()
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
body = parts[0]
rest = parts[1:]
buttons = [p for p in rest if len(p) < 10]  # the 5 six-triangle buttons
others = [p for p in rest if p not in buttons]
collar = max(others, key=lambda p: min(v.co.z for f in p for v in f.verts))
placket = [p for p in others if p is not collar][0]
for f in body:
    f.material_index = 0
    fr = f.normal.y < -.2 and abs(f.calc_center_median().x) < .2
    for lo in f.loops:
        lo[uvl].uv = (((lo.vert.co.x + .2) / .4, (lo.vert.co.z - 1.0) / .5) if fr else (.99, .99))
for f in collar: f.material_index = 1
for f in placket: f.material_index = 2
PX = [v.co.x for f in placket for v in f.verts]; x0, x1 = min(PX), max(PX)
for f in placket:
    for lo in f.loops: lo[uvl].uv = ((lo.vert.co.x - x0) / (x1 - x0), lo.vert.co.z * 20)
# pull tab: hangs from the top of the zipper, 1.5 mm in front of it
pv = {v for f in placket for v in f.verts}
top = max(pv, key=lambda v: v.co.z)
mid = [v for v in pv if abs(v.co.z - top.co.z) < .003]
c = sum((v.co for v in mid), Vector()) / len(mid)
n = sum((f.normal for f in placket), Vector()).normalized()
dl = bm.verts.layers.deform.verify(); W = dict(top[dl].items())
base = c + n * .0015 + Vector((0, 0, -.006))
P = [base + Vector(o) for o in ((-.005, 0, .004), (.005, 0, .004), (.0035, 0, -.024), (-.0035, 0, -.024))]
tv = [bm.verts.new(q) for q in P]
for v in tv:
    for g, x in W.items(): v[dl][g] = x
tf = bm.faces.new(tv); tf.material_index = 3
tf.normal_update()
if tf.normal.dot(n) < 0: tf.normal_flip()
bmesh.ops.delete(bm, geom=[f for p in buttons for f in p], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free()
def mat(name, hexc, rough=.9, metal=0, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    if img:
        im = bpy.data.images.load(img); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
        m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color'])
    h = hexc.lstrip('#'); lin = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
    bs.inputs['Base Color'].default_value = (*lin, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*lin, 1); m.use_backface_culling = False; return m
for i, m in enumerate((mat('cj_canvas', TAN, .9, 0, BODY), mat('cj_collar', BROWN), mat('cj_zip', SILVER, .5, 0, ZIP), mat('cj_pull', SILVER, .35, 0))):
    old = me.materials[i]; me.materials[i] = m; bpy.data.materials.remove(old); m.name = m.name.split('.')[0]
print('CJ tris', sum(len(p.vertices) - 2 for p in me.polygons),
      'by mat', [sum(len(p.vertices) - 2 for p in me.polygons if p.material_index == i) for i in range(4)])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
