"""Marksman's gloves (lgloves, 14 Dec 2026, Marksmanship 10 hands; preview). Cam: "Same size as hands".
The approved slim Hands from the rigged base, exact shape (no geometry change), as `Gloves_marksman` with UVs round the hand axis and one
baked material `mglove` (tex_mglove.py: brown stitched leather, cuff, strap and snap). Gloves replace the bare hands (EQ_REPL lgloves: Hands).
Usage: python3 -I build_mglove.py <models dir> <texture.png> <out.blend>"""
import bpy, bmesh, math, sys, os
NAME = os.environ.get('NAME', 'Gloves_marksman'); MAT = os.environ.get('MAT', 'mglove')   # NAME=Gloves_work MAT=wglove: the work gloves
MD, TEX, OUT = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name != 'Hands': bpy.data.objects.remove(o)
ob = bpy.data.objects['Hands']; ob.name = NAME; ob.data = ob.data.copy(); ob.data.name = NAME
bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.verify()
AY, AZ = -.005, 1.41
for f in bm.faces:
    uvs = []
    for lo in f.loops:
        c = lo.vert.co; a = math.atan2(c.y - AY, c.z - AZ)
        uvs.append([(abs(c.x) - .703) / .147, .5 + a / (2 * math.pi)])
    vs = [u[1] for u in uvs]
    if max(vs) - min(vs) > .5:
        for u in uvs:
            if u[1] < .5: u[1] += 1
    for lo, u in zip(f.loops, uvs): lo[uvl].uv = u
bm.to_mesh(ob.data); bm.free()
m = bpy.data.materials.new(MAT); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
im = bpy.data.images.load(TEX); im.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
m.node_tree.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .7
ob.data.materials.clear(); ob.data.materials.append(m)
print('GLOVE tris', sum(len(p.vertices) - 2 for p in ob.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
