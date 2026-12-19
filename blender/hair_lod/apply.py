"""Put Cam's lighter short haircuts into a blend (18 Dec 2026, FPS fix 2).
Cam's picks: buzz 500, crop 500, fade 500, afro 1000 (plain decimate); slick one piece 600, spiked one piece 1000, sidepart one piece 600.
Each Hair_<cut> object in the blend keeps its name, parent, modifiers and material; only its mesh is replaced. Plain decimate keeps the
UVs and weights; a one-piece shell (built as in slick_one.py) gets them copied from the old hair (nearest face, interpolated).
Used on models/Marlowe player story parts.blend (the game's cuts) and on the Marlowe NPC blends (enemies wearing buzz or crop).
blender -b --factory-startup --python blender/run_bpy.py -- blender/hair_lod/apply.py <in blend> <out blend>"""
import bpy, bmesh, sys
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = a[0], a[1]
PICK = {'buzz': ('dec', 500), 'crop': ('dec', 500), 'fade': ('dec', 500), 'afro': ('dec', 1000),
        'slick': ('one', 600), 'spiked': ('one', 1000), 'sidepart': ('one', 600)}
VOX, THK, PUSH, SNAP = .003, .006, .0015, .004
bpy.ops.wm.open_mainfile(filepath=SRC)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def apply(o, m):
    bpy.context.view_layer.objects.active = o
    for s in bpy.context.selected_objects: s.select_set(False)
    o.select_set(True); bpy.ops.object.modifier_apply(modifier=m.name)
def work_copy(src):
    h = src.copy(); h.data = src.data.copy(); bpy.context.scene.collection.objects.link(h)
    h.parent = None; h.matrix_world = src.matrix_world.copy()
    for m in list(h.modifiers): h.modifiers.remove(m)
    if h.data.shape_keys: h.shape_key_clear()
    return h
def one_piece(src, h, t):
    so = h.modifiers.new('so', 'SOLIDIFY'); so.thickness = THK; so.offset = -1; so.use_even_offset = True; apply(h, so)
    r = h.modifiers.new('rm', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = VOX; r.use_smooth_shade = False; apply(h, r)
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
    isl.sort(key=len)
    for g in isl[:-1]: bmesh.ops.delete(bm, geom=g, context='VERTS')
    bm.to_mesh(h.data); bm.free()
    sm = h.modifiers.new('sm', 'LAPLACIANSMOOTH'); sm.iterations = 4; sm.lambda_factor = .6; sm.use_volume_preserve = True; apply(h, sm)
    d = h.modifiers.new('dec', 'DECIMATE'); d.ratio = t / max(1, tris(h)); d.use_collapse_triangulate = True; apply(h, d)
    sb = bmesh.new(); sb.from_mesh(src.data); bt = BVHTree.FromBMesh(sb)
    for v in h.data.vertices:
        loc, nrm, idx, dist = bt.find_nearest(v.co)
        if loc is not None and dist > SNAP: v.co = loc
    sb.free()
    dp = h.modifiers.new('dp', 'DISPLACE'); dp.strength = PUSH; dp.mid_level = 0; apply(h, dp)
    # weights and UVs from the old hair (same local space: the work copy kept the source's transform)
    for g in src.vertex_groups: h.vertex_groups.new(name=g.name)
    if src.data.uv_layers and not h.data.uv_layers: h.data.uv_layers.new(name=src.data.uv_layers[0].name)
    dt = h.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = src
    dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    if src.data.uv_layers:
        dt.use_loop_data = True; dt.data_types_loops = {'UV'}; dt.loop_mapping = 'POLYINTERP_NEAREST'
    apply(h, dt)
    for i, m in enumerate(src.data.materials):
        if i < len(h.data.materials): h.data.materials[i] = m
        else: h.data.materials.append(m)
    for p in h.data.polygons: p.material_index = 0
    for p in h.data.polygons: p.use_smooth = src.data.polygons[0].use_smooth if src.data.polygons else False
done = []
for cut, (kind, t) in PICK.items():
    src = bpy.data.objects.get('Hair_' + cut)
    if not src or src.type != 'MESH': continue
    n0 = tris(src)
    if n0 <= t * 1.05: print('SKIP', cut, n0, '(already light)'); continue
    h = work_copy(src)
    if kind == 'dec':
        d = h.modifiers.new('dec', 'DECIMATE'); d.ratio = t / n0; d.use_collapse_triangulate = True; apply(h, d)
    else:
        one_piece(src, h, t)
    old = src.data; new = h.data; new.name = old.name + '_lod'
    bpy.data.objects.remove(h)
    src.data = new   # object, parent, modifiers (armature), groups by name all kept
    missing = [g.name for g in src.vertex_groups if not any(vg.group == g.index for v in new.vertices[:50] for vg in v.groups)]
    print('HAIR', cut, kind, n0, '->', tris(src), 'uv', len(new.uv_layers), 'mats', [m.name if m else None for m in new.materials])
    if old.users == 0: bpy.data.meshes.remove(old)
    done.append(cut)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT, done)
