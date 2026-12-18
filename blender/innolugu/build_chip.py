"""Innolugu's eye chip and the wired weapons (18 Dec 2026, Cam: drop "A": his eye chip, combined with a tier-40 weapon to make an
improved one). Designed by Claude, no reference. The chip: a small green circuit board pulled from behind his eyes, a black
processor, gold traces and contacts, a cracked round lens with a cyan glint, one lit LED (emissive). The wired weapons are the
game's Held_machete and Held_cbow unchanged, with the chip bound on by turns of copper wire: on the machete's blade just above the
grip, on the bow's riser just above the hand.
python3 -I build_chip.py <models dir> <out dir>   writes chip_{A,B,C}.glb, mwired_{A,B,C}.glb, bwired_{A,B,C}.glb"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw
MD, OUT = sys.argv[-2:]; os.makedirs(OUT, exist_ok=True); TMP = os.path.join(OUT, 'tex'); os.makedirs(TMP, exist_ok=True)
# --- chip face texture (and its LED map)
W, H = 64, 48
im = Image.new('RGB', (W, H), (28, 84, 48)); d = ImageDraw.Draw(im)
for y in (6, 14, 34, 41): d.line([2, y, W - 3, y], fill=(176, 142, 60))
for x in (8, 54): d.line([x, 4, x, H - 5], fill=(176, 142, 60))
d.rectangle([24, 8, 42, 24], fill=(18, 18, 20)); d.rectangle([26, 10, 40, 22], outline=(46, 46, 50))                 # processor
for x in range(25, 42, 3): d.line([x, 6, x, 8], fill=(190, 190, 194)); d.line([x, 24, x, 26], fill=(190, 190, 194))
for x in range(4, W - 4, 4): d.rectangle([x, H - 5, x + 2, H - 2], fill=(214, 172, 70))                                  # contacts
d.ellipse([6, 22, 22, 38], fill=(40, 70, 86)); d.ellipse([8, 24, 20, 36], fill=(70, 150, 170))                            # lens
d.line([9, 27, 15, 31], fill=(210, 240, 250)); d.line([15, 31, 13, 36], fill=(210, 240, 250)); d.line([15, 31, 20, 29], fill=(210, 240, 250))  # crack
d.rectangle([47, 27, 51, 31], fill=(255, 70, 50))                                                                         # LED
d.rectangle([0, 0, W - 1, H - 1], outline=(20, 60, 34))
im.save(os.path.join(TMP, 'chip.png'))
le = Image.new('RGB', (W, H), (0, 0, 0)); dl = ImageDraw.Draw(le); dl.rectangle([47, 27, 51, 31], fill=(255, 60, 40)); dl.ellipse([10, 26, 14, 30], fill=(60, 160, 170))
le.save(os.path.join(TMP, 'chip_led.png'))
def mats():
    m = bpy.data.materials.new('chip'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Metallic'].default_value = 0
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TMP, 'chip.png')); t.image.pack(); t.interpolation = 'Closest'; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    e = nt.nodes.new('ShaderNodeTexImage'); e.image = bpy.data.images.load(os.path.join(TMP, 'chip_led.png')); e.image.pack(); e.interpolation = 'Closest'
    nt.links.new(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    def col(n, c):
        q = bpy.data.materials.new(n); q.use_nodes = True; bb = q.node_tree.nodes['Principled BSDF']
        bb.inputs['Base Color'].default_value = (*[(k / 255) ** 2.2 for k in c], 1); bb.inputs['Roughness'].default_value = 1; bb.inputs['Metallic'].default_value = 0; return q
    return [m, col('chip_edge', (24, 66, 38)), col('chip_lens', (70, 150, 170)), col('chip_wire', (176, 100, 52)), col('chip_ic', (20, 20, 22))]
CW, CH, CT = .042, .031, .003      # board size (m)
def chip_geo(bm, uvl, ver, M):
    """board in its own frame: x across, y up the face, z out of the face; M places it"""
    P = lambda x, y, z: bm.verts.new(M @ V((x, y, z)))
    x0, x1, y0, y1 = -CW / 2, CW / 2, -CH / 2, CH / 2
    v = [P(x0, y0, 0), P(x1, y0, 0), P(x1, y1, 0), P(x0, y1, 0), P(x0, y0, CT), P(x1, y0, CT), P(x1, y1, CT), P(x0, y1, CT)]
    f = bm.faces.new([v[4], v[5], v[6], v[7]]); f.material_index = 0
    for lp, q in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): lp[uvl].uv = q
    for idx in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)) + (((3, 2, 1, 0),) if ver == 'A' else ()):
        f = bm.faces.new([v[i] for i in idx]); f.material_index = 1
    if ver in ('A', 'B'):   # the lens stands up off the board (a low 6-sided dome), over its painted spot
        cx, cy = x0 + CW * 14 / 64, y1 - CH * 30 / 48; r = CW * 7 / 64; n = 6 if ver == 'A' else 4
        ring = [P(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), CT + .0004) for k in range(n)]
        top = P(cx, cy, CT + (.0035 if ver == 'A' else .0025))
        for k in range(n): f = bm.faces.new([ring[k], ring[(k + 1) % n], top]); f.material_index = 2
    if ver == 'A':          # the processor stands up too
        a, b2 = (x0 + CW * 25 / 64, y1 - CH * 23 / 48), (x0 + CW * 41 / 64, y1 - CH * 9 / 48)
        q = [P(a[0], a[1], CT + .0012), P(b2[0], a[1], CT + .0012), P(b2[0], b2[1], CT + .0012), P(a[0], b2[1], CT + .0012),
             P(a[0], a[1], CT), P(b2[0], a[1], CT), P(b2[0], b2[1], CT), P(a[0], b2[1], CT)]
        for idx in ((0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)): f = bm.faces.new([q[i] for i in idx]); f.material_index = 4
def wire_band(bm, ctr, axis, rad, sides, w, M=Matrix.Identity(4)):
    """a flat band of wire turns round a part (axis = the part's length direction)"""
    axis = axis.normalized(); a = axis.cross(V((0, 0, 1)) if abs(axis.z) < .9 else V((1, 0, 0))).normalized(); b = axis.cross(a)
    rings = [[bm.verts.new(ctr + axis * s + (a * math.cos(2 * math.pi * k / sides) * rad[0] + b * math.sin(2 * math.pi * k / sides) * rad[1])) for k in range(sides)] for s in (-w / 2, w / 2)]
    for k in range(sides):
        f = bm.faces.new([rings[0][k], rings[0][(k + 1) % sides], rings[1][(k + 1) % sides], rings[1][k]]); f.material_index = 3
def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True)
def new_obj(name, bm, ML):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in ML: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o, sum(len(p.vertices) - 2 for p in me.polygons)
for ver in 'ABC':
    # 1) the chip on its own (the drop and its icon): lying flat
    bpy.ops.wm.read_factory_settings(use_empty=True); ML = mats()
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); chip_geo(bm, uvl, ver, Matrix.Identity(4))
    o, t = new_obj('chip_' + ver, bm, ML); print('chip', ver, t, 'tris'); export([o], os.path.join(OUT, f'chip_{ver}.glb'))
    # 2) the wired weapons
    for wk, obj in (('mwired', 'Held_machete'), ('bwired', 'Held_cbow')):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe held items.blend'))
        for x in [x for x in bpy.data.objects if x.name != obj]: bpy.data.objects.remove(x)
        base = bpy.data.objects[obj]; ML = mats(); bvh = BVHTree.FromPolygons([v.co.copy() for v in base.data.vertices], [tuple(p.vertices) for p in base.data.polygons])
        if wk == 'mwired':   # blade along +X, flat faces +-Z: chip on the +Z face just past the grip, long side along the blade
            at = V((.135, -.012, .2)); h = bvh.ray_cast(at, V((0, 0, -1)), 1.); surf = h[0] if h[0] else V((.135, -.012, .004))
            M = Matrix.Translation(surf + V((0, 0, .0004))) @ Matrix.Rotation(0, 4, 'Z')
            bands = [V((.135 - CW / 2 + .006, -.012, 0)), V((.135 + CW / 2 - .006, -.012, 0))]
        else:                # bow up +Z, string toward +X, riser sides +-Y: chip on the +Y side above the hand
            at = V((-.025, .3, .12)); h = bvh.ray_cast(at, V((0, -1, 0)), 1.); surf = h[0] if h[0] else V((-.025, .01, .12))
            M = Matrix.Translation(surf + V((0, .0004, 0))) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'Z')
            bands = [V((-.025, .003, .12 - CW / 2 + .006)), V((-.025, .003, .12 + CW / 2 - .006))]
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); chip_geo(bm, uvl, ver, M)
        sides = {'A': 6, 'B': 4, 'C': 4}[ver]
        for c in (bands if ver != 'C' else bands[:1]):
            if wk == 'mwired': wire_band(bm, c, V((1, 0, 0)), (.031, .012), sides, .005)
            else: wire_band(bm, c, V((0, 0, 1)), (.02, .037), sides, .005)
        add, t = new_obj(wk + '_add', bm, ML); print(wk, ver, '+', t, 'tris, total', t + sum(len(p.vertices) - 2 for p in base.data.polygons))
        export([base, add], os.path.join(OUT, f'{wk}_{ver}.glb'))
