"""Slides (16 Dec 2026, Cam picked them as the next piece; the 2D shoe option `slides`: bare foot, a band in the shoe colour across
it, a sole). Designed by Claude from the 2D drawing, no reference, no brand marks. The player has no bare foot, so this piece
carries one: per foot ONE loft of rings from the foot's outline on the sole up over the toes and instep into the ankle. The top ring (z .15, inside
every pants hem) is the shorts' bare leg's own ankle ring, same places and weights, and below it the ankle is wider than that leg's end), a flat foam sole on the sneakers' footprint and one wide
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
NA, NT, NO = {'hi': (12, 7, 12), 'mid': (8, 5, 8), 'lo': (6, 4, 6)}[LEVEL]   # points round the foot, band arch points, sole points
TH = [math.pi * j / (NT - 1) for j in range(NT)]
X0, YT, YH, HW = .105, -.165, .085, .050
ZS = .022                                   # sole thickness
def interp(x, xs, ys):
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]: t = (x - xs[i]) / (xs[i + 1] - xs[i]); return ys[i] + (ys[i + 1] - ys[i]) * max(0, min(1, t))
    return ys[-1]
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
    # foot and ankle: ONE loft of rings round the leg's axis (Cam, 16 Dec: "make a seamless transition between ankle and foot"),
    # from the foot's outline on the sole up over the toes and instep into the ankle. The ankle ring at z .11 is wider than the
    # end of the shorts' bare leg and the top ring is slimmer than that leg, so the leg's slanted end is covered and the two
    # meet in one level line ("fix the notch").
    TA = [2 * math.pi * k / NA for k in range(NA)]
    def fo(t):
        c = (YT + YH) / 2; hl = (YH - YT) / 2 - .005; s_, k = math.sin(t), math.cos(t)
        w = .044 * ((1 - k ** 4) ** .5 if k > 0 else .78 * abs(s_) ** .8)
        return V((math.copysign(w, s_), c - hl * k))
    AK = V((0, .017))
    def an(t, rx, ry): return V((AK.x + rx * math.sin(t), AK.y - ry * math.cos(t)))
    SIDE = [(0, ZS), (-.04, ZS + .016), (.42, ZS + .040), (1, .105), (1, .150)]
    FRONT = [(0, ZS), (.04, ZS + .020), (.60, ZS + .036), (1, .105), (1, .150)]
    RAD = [(.038, .042)] * 4 + [(.036, .038)]
    def rp(t, r):
        A = fo(t); B = an(t, *RAD[r]); k = math.cos(t)
        g, z = SIDE[r]; S_ = A.lerp(B, g); side_ = V((S_.x, S_.y, z))
        if k <= 0: return side_
        g, z = FRONT[r]; F = A.lerp(B, g); w = min(1, k * 1.6)
        return V((F.x, F.y, z)) * w + side_ * (1 - w)
    rings = [[P(*rp(t, r)) for t in TA] for r in range(5)]
    def fuv(v): return ((v.co.y - YT) / (YH - YT) * 1.0, (abs(v.co.x) - X0 + .05) / .10)
    for r in range(4):
        for k in range(NA):
            q = (rings[r][k], rings[r][(k + 1) % NA], rings[r + 1][(k + 1) % NA], rings[r + 1][k])
            face(q, 0, [fuv(v) for v in q])
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromBMesh(bm)
    # sole
    TS = [2 * math.pi * k / NO for k in range(NO)]
    top = [P(sole_outline(t).x, sole_outline(t).y, ZS) for t in TS]; bot = [P(sole_outline(t).x * .96, sole_outline(t).y, 0) for t in TS]
    for k in range(NO): face((top[k], bot[k], bot[(k + 1) % NO], top[(k + 1) % NO]), 2)
    face(top, 2); face(list(reversed(bot)), 2)
    # band over the forefoot: arch 5 mm outside the foot (rays out from the foot's middle line), from sole edge to sole edge
    ba = []
    for y in (-.118, -.052):
        row = []
        for t in TH:
            o = V((X0 * side, y, ZS + .001)); dr = V((math.cos(t) * side, 0, math.sin(t)))
            L = 0
            for dy in (-.03, -.015, 0, .015, .03):      # clear the foot over the whole width of the band, not only at this row
                o2 = V((o.x, min(-.052, max(-.118, y + dy)), o.z)); h = bvh.ray_cast(o2 + dr * .2, -dr, .2)[0]
                L = max(L, ((h - o2).length if h else .04) + .005)
            if t in (TH[0], TH[-1]): L = max(L, .047)
            row.append(bm.verts.new(o + dr * L - V((0, 0, .001))))
        ba.append(row)
    for j in range(NT - 1): face((ba[0][j], ba[1][j], ba[1][j + 1], ba[0][j + 1]), 1)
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
# the top ring IS the shorts' bare leg's ring at the ankle: same places and weights, so the two skins meet in one line
with bpy.data.libraries.load(MD + '/Marlowe player thrift shorts.blend', link=False) as (src, dst): dst.objects = ['Bottom_shorts']
SH = dst.objects[0]; sme = SH.data
si = [i for i, m in enumerate(sme.materials) if m.name.startswith('skin')][0]
legv = sorted({vi for p in sme.polygons if p.material_index == si for vi in p.vertices if .13 < sme.vertices[vi].co.z < .17})
TOPW = {}
for v in me.vertices:
    if v.co.z > .14:
        n = min(legv, key=lambda i: (sme.vertices[i].co - v.co).length); assert (sme.vertices[n].co - v.co).length < .012, (v.co, sme.vertices[n].co)
        v.co = sme.vertices[n].co.copy(); TOPW[v.index] = [(SH.vertex_groups[g.group].name, g.weight) for g in sme.vertices[n].groups if g.weight > 0]
for v in me.vertices:
    if v.index in TOPW:
        for n, w in TOPW[v.index]: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
        continue
    s = 'L' if v.co.x > 0 else 'R'; k = sm((v.co.z - .095) / .07) * .75
    for n, w in (('foot.' + s, 1 - k), ('shin.' + s, k)):
        if w > 0: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons))
# the top ring takes the leg's own normals there (nearest leg point), so the shading runs on across the join
me.update(); sme.update()
nr = [v.normal.copy() for v in me.vertices]
for v in me.vertices:
    if v.index in TOPW:
        n = min(legv, key=lambda i: (sme.vertices[i].co - v.co).length); nr[v.index] = sme.vertices[n].normal.copy()
me.normals_split_custom_set_from_vertices(nr)
bpy.data.objects.remove(SH)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
