"""Long hair arrays -> Blender objects: python3 -I long_blend.py <models dir> <out.blend> <name=hair.pkl> [...]
Each hair becomes an object <name> (Hair_swept ...) on Marlowe_rig: material 'hair' (the page tints it) and 'hair_tie' (dark band),
shape keys Basis, Fit_<top>, Vest, Carrier, Hat_<hat>, weights from the arrays. Custom property gone_<Hat_x> = the points that
ended under the scalp for that hat (export makes the hair-coloured scalp patch from them)."""
import bpy, sys, os, json, math, pickle, numpy as np
a = sys.argv[sys.argv.index('-I') + 2:] if False else [x for x in sys.argv if x.endswith('.blend') or '=' in x or os.path.isdir(x)]
M = [x for x in a if os.path.isdir(x)][0]; OUT = [x for x in a if x.endswith('.blend')][0]; HS = [x.split('=') for x in a if '=' in x]
bpy.ops.wm.open_mainfile(filepath=os.path.join(M, 'Marlowe player rigged.blend'))
rig = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o is not rig: bpy.data.objects.remove(o)
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c] + [1]
def mat(n, col):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; pb = m.node_tree.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value = lin(col); pb.inputs['Roughness'].default_value = 1.; pb.inputs['Specular IOR Level'].default_value = 0.; return m
MH = mat('hair', '#5e4330'); MT = mat('hair_tie', '#1c1c1e')
for name, path in HS:
    H = pickle.load(open(path, 'rb')); me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in H['V']], [], [tuple(f) for f in H['F']]); me.update()
    me.materials.append(MH); me.materials.append(MT)
    for p, m in zip(me.polygons, H['mat']): p.material_index = m; p.use_smooth = True
    try: me.set_sharp_from_angle(angle=math.radians(50))
    except Exception as e: print('sharp', e)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = rig
    for b, bn in enumerate(H['bones']):
        idx = np.nonzero(H['W'][:, b] > 0)[0]
        if not len(idx): continue
        g = ob.vertex_groups.new(name=bn)
        for i in idx: g.add([int(i)], float(H['W'][i, b]), 'REPLACE')
    ob.modifiers.new('Armature', 'ARMATURE').object = rig
    ob.shape_key_add(name='Basis', from_mix=False)
    for k, P in H['K'].items():
        kb = ob.shape_key_add(name=k, from_mix=False); kb.data.foreach_set('co', np.asarray(P, np.float32).ravel())
    for hat, idx in H.get('gone', {}).items(): ob['gone_' + hat] = json.dumps([int(i) for i in idx])
    ob['tris'] = int(H['tris']); ob['style'] = H['style']; ob['level'] = H['level']
    print('HAIR', name, 'tris', H['tris'], 'keys', len(H['K']))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
