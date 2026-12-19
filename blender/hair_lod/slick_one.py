"""One-piece slick, preview only (Cam, 18 Dec: "slick 1000 looks fine but maybe we could make the hair 1 cohesive unit piece?").
The slick is already one closed mesh; at 1000 triangles the grooves between its locks read as separate pieces.
Rebuilds it as one smooth shell (voxel remesh, a light smooth that keeps the volume), then decimates to each target.
Writes tiles like preview.py and, with HAIR_GLB set, viewer models hair_slick_one<N>.glb.
blender -b --factory-startup --python blender/run_bpy.py -- blender/hair_lod/slick_one.py <story parts.blend> <out dir>"""
import bpy, sys, os, math, mathutils
a = sys.argv[1:] if '--' not in sys.argv else sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]; GLB = os.environ.get('HAIR_GLB')
CUT = a[2] if len(a) > 2 else 'slick'   # spiked and sidepart too (Cam, 18 Dec)
TARGETS = [1000, 600]; VOX = float(os.environ.get('VOX', '.003')); THK = float(os.environ.get('THK', '.006')); PUSH = float(os.environ.get('PUSH', '.0015')); SNAP = float(os.environ.get('SNAP', '.004'))
bpy.ops.wm.open_mainfile(filepath=SRC); sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
for o in sc.objects:
    if o.type == 'MESH': o.hide_render = o.name not in ('Head', 'Face'); o.hide_viewport = False
head, face = bpy.data.objects['Head'], bpy.data.objects['Face']
for o in (head, face):
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value = 0
if head.parent and head.parent.type == 'ARMATURE': head.parent.data.pose_position = 'REST'
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def apply(o, m):
    bpy.context.view_layer.objects.active = o
    for s in bpy.context.selected_objects: s.select_set(False)
    o.select_set(True); bpy.ops.object.modifier_apply(modifier=m.name)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.2; sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
engs = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engs else 'BLENDER_EEVEE_NEXT'
camd = bpy.data.cameras.new('cam'); camd.lens = 85; cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = sc.render.resolution_y = 320
bpy.context.view_layer.update()
hb = [head.matrix_world @ mathutils.Vector(v.co) for v in head.data.vertices]; top = max(v.z for v in hb)
up = [v for v in hb if v.z > top - .25]; HC = mathutils.Vector((sum(v.x for v in up) / len(up), sum(v.y for v in up) / len(up), top - .11))
src = bpy.data.objects['Hair_' + CUT]
for t in TARGETS:
    h = src.copy(); h.data = src.data.copy(); sc.collection.objects.link(h); h.hide_render = False
    for m in list(h.modifiers):
        if m.type != 'ARMATURE': h.modifiers.remove(m)
    arm = [m for m in h.modifiers if m.type == 'ARMATURE']
    for m in arm: m.show_viewport = m.show_render = False   # remesh in rest space
    so = h.modifiers.new('so', 'SOLIDIFY'); so.thickness = THK; so.offset = -1; so.use_even_offset = True; apply(h, so)   # inward: the outside stays where it was
    r = h.modifiers.new('rm', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = VOX; r.use_smooth_shade = False
    bpy.ops.object.select_all(action='DESELECT'); h.modifiers.move(len(h.modifiers) - 1, 0) if False else None
    apply(h, r)
    import bmesh   # keep only the main shell: thin flaps come out of the remesh as loose bits
    bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); seen = set(); isl = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(grp)
    isl.sort(key=len); print('islands', [len(g) for g in isl][-4:])
    for g in isl[:-1]: bmesh.ops.delete(bm, geom=g, context='VERTS')
    bm.to_mesh(h.data); bm.free()
    sm = h.modifiers.new('sm', 'LAPLACIANSMOOTH'); sm.iterations = 4; sm.lambda_factor = .6; sm.use_volume_preserve = True; apply(h, sm)
    d = h.modifiers.new('dec', 'DECIMATE'); d.ratio = t / max(1, tris(h)); d.use_collapse_triangulate = True; apply(h, d)
    from mathutils.bvhtree import BVHTree   # anything the rebuild pushed off the hair (thin flaps turn into fins) goes back onto it
    bt = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get()) if False else None
    sb = bmesh.new(); sb.from_mesh(src.data); bt = BVHTree.FromBMesh(sb); moved = 0
    for v in h.data.vertices:
        loc, nrm, idx, dist = bt.find_nearest(v.co)
        if loc is not None and dist > SNAP: v.co = loc; moved += 1
    sb.free(); print('snapped', moved)
    dp = h.modifiers.new('dp', 'DISPLACE'); dp.strength = PUSH; dp.mid_level = 0; apply(h, dp)   # just off the scalp after the smoothing
    for m in arm: m.show_viewport = m.show_render = True
    print('ONE', CUT, t, tris(h))
    for name, yaw in (('front', 30), ('back', 200)):
        tt = math.radians(yaw); cam.location = HC + mathutils.Vector((-1.15 * math.sin(tt), -1.15 * math.cos(tt), .12))
        cam.rotation_euler = (HC - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, 'tiles', f'{CUT}_one{t}_{name}.png'); bpy.ops.render.render(write_still=True)
    if GLB:
        for s in bpy.context.selected_objects: s.select_set(False)
        for o in (head, face, h): o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, f'hair_{CUT}_one{t}.glb'), export_format='GLB', use_selection=True, export_apply=True,
                                  export_skins=False, export_animations=False, export_morph=False, export_yup=True)
    bpy.data.objects.remove(h)
