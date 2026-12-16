"""Slides (16 Dec 2026, Cam picked them as the next piece; the 2D shoe option `slides`: bare foot, a band in the shoe colour across
it, a sole). Designed by Claude from the 2D drawing, no reference, no brand marks. The player has no bare foot, so this piece
carries one: per foot a loft of half-ellipse arches from the toes to the heel standing on the sole, an ankle tube up to z .165
(inside every pants hem, and slimmer than the shorts' own bare leg, which comes down over it), a flat foam sole on the sneakers' footprint and one wide
band over the forefoot. Object NAME (Boots_slide: the page's shoe traverse shows/hides Boots_*). Materials: foot_skin (white with
painted toe lines, tinted with the skin colour), slide (band, tinted with the shoe colour), slide_sole (sole, a darker shade of it).
Weights: foot bone, the ankle tube easing onto the shin.  LEVEL hi | mid | lo.
Usage: python3 -I build_slides.py <models dir> <tex dir> <out blend>   (tex dir gets foot_skin.png)"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V
MD, TEX, OUT = sys.argv[-3:]; LEVEL = os.environ.get('LEVEL', 'hi'); NAME = os.environ.get('NAME', 'Boots_slide')
from PIL import Image, ImageDraw
im = Image.new('L', (128, 128), 255); d = ImageDraw.Draw(im)
for k in range(1, 5): d.line((0, 128 * k / 5, 17, 128 * k / 5 + (k - 2.5) * 2), fill=165, width=2)   # toe gaps: u 0-.13 (toes), v across
im.convert('RGB').save(TEX + '/foot_skin.png')
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' or o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
NS, NT, NK, NO = {'hi': (8, 7, 8, 14), 'mid': (6, 5, 6, 10), 'lo': (5, 4, 5, 8)}[LEVEL]   # stations, arch points, ankle sides, sole points
X0, YT, YH, HW = .105, -.165, .085, .050
ZS = .022                                   # sole thickness
def interp(x, xs, ys):
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]: t = (x - xs[i]) / (xs[i + 1] - xs[i]); return ys[i] + (ys[i + 1] - ys[i]) * max(0, min(1, t))
    return ys[-1]
FY = [-.158, -.150, -.120, -.085, -.040, .000, .050, .076]            # foot: y, half width, height over the sole
FW = [.020, .034, .043, .044, .038, .034, .030, .018]
FH = [.010, .020, .026, .032, .048, .066, .058, .022]
def sole_outline(t):
    c = (YT + YH) / 2; hl = (YH - YT) / 2 + .006; s, k = math.sin(t), math.cos(t)
    w = (HW + .003) * ((1 - k ** 4) ** .5 if k > 0 else .86 * (1 - k ** 4) ** .5)
    return V((math.copysign(w, s), c - hl * k))
def mat(n, col, png=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = col; bs.inputs['Roughness'].default_value = .85; m.diffuse_color = col
    if png:
        tx = m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(TEX + '/' + png); tx.image.pack()
        m.node_tree.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
    return m
MATS = [mat('foot_skin', (.8, .6, .45, 1), 'foot_skin.png'), mat('slide', (.1, .1, .12, 1)), mat('slide_sole', (.06, .06, .07, 1))]
def build(side):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    def P(x, y, z): return bm.verts.new(V((X0 * side + x * side, y, z)))
    def face(vs, m, uv=None):
        f = bm.faces.new(vs); f.material_index = m
        for i, l in enumerate(f.loops): l[uvl].uv = uv[i] if uv else (.9, .5)
        return f
    # foot arches
    ys = [YT + .007 + (YH - .009 - YT - .007) * (i / (NS - 1)) ** 1.15 for i in range(NS)]
    TH = [math.pi * j / (NT - 1) for j in range(NT)]
    arch = []
    for y in ys:
        w, h = interp(y, FY, FW), interp(y, FY, FH)
        arch.append([P(w * math.cos(t), y, ZS + h * math.sin(t) ** .8) for t in TH])
    for i in range(NS - 1):
        u0, u1 = i / (NS - 1), (i + 1) / (NS - 1)
        for j in range(NT - 1):
            v0, v1 = j / (NT - 1), (j + 1) / (NT - 1)
            face((arch[i][j], arch[i + 1][j], arch[i + 1][j + 1], arch[i][j + 1]), 0, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    face(list(reversed(arch[0])), 0, [(0, j / (NT - 1)) for j in reversed(range(NT))]); face(arch[-1], 0)
    # ankle tube (rises out of the instep)
    AK = (0, .017); r0 = [P(AK[0] + .028 * math.sin(a), AK[1] - .031 * math.cos(a), ZS + .040) for a in [2 * math.pi * k / NK for k in range(NK)]]
    r1 = [P(AK[0] + .028 * math.sin(a), AK[1] - .031 * math.cos(a), .165) for a in [2 * math.pi * k / NK for k in range(NK)]]
    for k in range(NK): face((r0[k], r0[(k + 1) % NK], r1[(k + 1) % NK], r1[k]), 0)
    # sole
    TS = [2 * math.pi * k / NO for k in range(NO)]
    top = [P(sole_outline(t).x, sole_outline(t).y, ZS) for t in TS]; bot = [P(sole_outline(t).x * .96, sole_outline(t).y, 0) for t in TS]
    for k in range(NO): face((top[k], bot[k], bot[(k + 1) % NO], top[(k + 1) % NO]), 2)
    face(top, 2); face(list(reversed(bot)), 2)
    # band over the forefoot: arch 4 mm outside the foot, from sole edge to sole edge
    yb = [-.118, -.052]; NB = NT
    ba = []
    for y in yb:
        w, h = interp(y, FY, FW) + .005, interp(y, FY, FH) + .005
        ba.append([P(w * math.cos(t), y, ZS + h * math.sin(t) ** .8) for t in TH])
    for j in range(NB - 1): face((ba[0][j], ba[1][j], ba[1][j + 1], ba[0][j + 1]), 1)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return bm
me = bpy.data.meshes.new(NAME); bm = bmesh.new()
for side in (1, -1):
    b = build(side); tmp = bpy.data.meshes.new('t'); b.to_mesh(tmp); b.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:   # outward from each foot's middle line
    c = f.calc_center_median(); ax = V((math.copysign(X0, c.x), min(.06, max(-.13, c.y)), .04 if c.z < .09 else c.z))
    if f.calc_area() > 1e-8 and (c - ax).length > 1e-4 and (c - ax).dot(f.normal) < 0: f.normal_flip()
bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
for m in MATS: me.materials.append(m)
for p in me.polygons: p.use_smooth = p.material_index != 2
def sm(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
for v in me.vertices:
    s = 'L' if v.co.x > 0 else 'R'; k = sm((v.co.z - .095) / .07) * .75
    for n, w in (('foot.' + s, 1 - k), ('shin.' + s, k)):
        if w > 0: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
