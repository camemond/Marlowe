# Rock outcrop at the south end of Marlowe Park (prop 'crag', tiles x 15-27, y 82-85; cave mouth on the south face at
# x 21.5). 15 Dec 2026, designed by Claude from the 2D drawing (a hump of grey stone, tallest in the middle, a dark
# arched mouth on the south face). PREVIEW, waiting on Cam's pick.
#   blender -b --factory-startup --python blender/run_bpy.py -- blender/npcs/park/build_crag.py <out dir> <hi|lo>
# Frame: metres, origin at tile corner (15,82) on the ground, +X = tile x, -Y = tile y. 1 tile = 1.15 m. Exported y-up,
# so in three.js x = tile x, z = tile y. The mouth faces south (+tile y).
import bpy, bmesh, sys, math, os
from mathutils import Vector as V, noise
OUT, LEVEL = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
T = 1.15; W, D = 13 * T, 4 * T; MX = (21.5 - 15) * T
MW, MH = 2.0, 2.3                                     # mouth: wide and tall enough to walk into
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)


def mat(n, h, r=.95):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(h); p.inputs['Roughness'].default_value = r; m.diffuse_color = lin(h); return m


MAT = [mat('crag_rock', '#6b675e'), mat('crag_side', '#57534b'), mat('crag_dark', '#0c0a08')]
NX, NY = (36, 12) if LEVEL == 'hi' else (20, 7)
bm = bmesh.new(); G = {}


def height(x, y):
    u, v = x / W, y / D
    e = 1 - abs(x - W / 2) / (W / 2)
    ev = max(0, math.sin(math.pi * min(1, max(0, v)))) ** .5
    eu = max(0, math.sin(math.pi * min(1, max(0, u)))) ** .4
    n = noise.noise(V((x * .5, y * .5, 3.1))) * .8 + noise.noise(V((x * 1.3, y * 1.3, 7.7))) * .35
    h = (.9 + e * 2.7 + n) * ev * eu
    # round the mouth: a rough cliff of at least the arch's height + 0.6 m out to the south edge, fading 2.6 m east and west
    dx = abs(x - MX)
    if v > .45:
        need = (MH + .6 + n * .5) * max(0, 1 - max(0, dx - MW * .6) / 2.6) ** .7
        h = max(h, need * min(1, (v - .45) / .2) if v < .65 else need)
    return max(0, h)


for j in range(NY + 1):
    for i in range(NX + 1):
        x, y = i / NX * W, j / NY * D
        # a slight outward bow on the long sides
        yb = y + (.35 * math.sin(math.pi * i / NX)) * (1 if j == NY else -1 if j == 0 else 0)
        G[i, j] = bm.verts.new(V((x, -yb, height(x, y))))
for j in range(NY):
    for i in range(NX):
        bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]))
# skirt: boundary straight down into the ground (the mouth's cliff is this skirt on the south side)
ring = [G[i, 0] for i in range(NX + 1)] + [G[NX, j] for j in range(1, NY + 1)] + [G[i, NY] for i in range(NX - 1, -1, -1)] + [G[0, j] for j in range(NY - 1, 0, -1)]
low = [bm.verts.new(V((v.co.x, v.co.y, -.05))) for v in ring]
for k in range(len(ring)):
    a, b = ring[k], ring[(k + 1) % len(ring)]; la, lb = low[k], low[(k + 1) % len(ring)]
    if a.co.z < .02 and b.co.z < .02: continue
    bm.faces.new((a, la, lb, b))
bm.normal_update()
for f in bm.faces:
    if f.calc_center_median().z > 0 and f.normal.z < 0: f.normal_flip()
me = bpy.data.meshes.new('crag'); bm.to_mesh(me); bm.free()
for m in MAT: me.materials.append(m)
for p in me.polygons: p.material_index = 1 if p.normal.z < .4 else 0
ob = bpy.data.objects.new('Crag', me); sc.collection.objects.link(ob)
me.validate(); me.update()
# the mouth: a dark arch laid 2 cm in front of the south cliff, with a darker stone lip 7 cm proud of it round the arch
ys = -(D + .35) - .02   # the south side bows out .35 at the middle; the mouth is at the middle
K = 12 if LEVEL == 'hi' else 6


def arch(scale, y):
    pts = [V((MX + MW / 2 * scale, y, 0))]
    for k in range(K + 1):
        a = math.pi * k / K
        pts.append(V((MX + math.cos(a) * MW / 2 * scale, y, (MH - MW / 2) + math.sin(a) * MW / 2 * scale)))
    pts.append(V((MX - MW / 2 * scale, y, 0)))
    return pts


bm = bmesh.new()
inn = [bm.verts.new(p) for p in arch(1, ys - .03)]
out = [bm.verts.new(p) for p in arch(1.22, ys - .03)]
bm.faces.new(inn[::-1])
for i in range(len(inn) - 1):
    f = bm.faces.new((out[i], out[i + 1], inn[i + 1], inn[i]))
me2 = bpy.data.meshes.new('mouth'); bm.to_mesh(me2); bm.free()
for m in MAT: me2.materials.append(m)
for p in me2.polygons: p.material_index = 2 if len(p.vertices) > 4 else 1
ob2 = bpy.data.objects.new('Mouth', me2); sc.collection.objects.link(ob2)
for p in me2.polygons:
    if p.normal.y > 0: p.flip()
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); ob2.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.join()
for p in ob.data.polygons: p.use_smooth = False
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
tris = len(ob.data.polygons); print('TRIS crag', LEVEL, tris)
bpy.ops.export_scene.gltf(filepath=OUT + '/crag_%s.glb' % LEVEL, use_selection=True, export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/crag_%s.blend' % LEVEL)
# a quick picture from the south-east, like the 2D camera
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.0; s.rotation_euler = (math.radians(50), 0, math.radians(30))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .37, .42, 1)
bpy.ops.mesh.primitive_plane_add(size=60, location=(W / 2, -D / 2, 0)); fl = bpy.context.object; fm = mat('g', '#3f5a2e'); fl.data.materials.append(fm)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 18; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (W / 2 + 12, -D / 2 - 16, 13); co.rotation_euler = (math.radians(58), 0, math.radians(37))
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 640, 400
sc.render.filepath = OUT + '/crag_%s.png' % LEVEL; bpy.ops.render.render(write_still=True)
