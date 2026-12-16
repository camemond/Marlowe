"""High-top sneakers (16 Dec 2026, Cam: "start on high tops"; the 2D shoe option `hightops`, Ida's red ones). Designed by Claude from
the 2D drawing (taller shoe in the shoe colour, white sole, white lace stripe), no reference, no brand marks. Built like the work
boots (build_boots.py) on the sneakers' footprint: a loft of rings from the sole (z .024) up a low round toe, a sloping instep and
a slim ankle shaft to the collar (z .155), a turned-in collar, and a flat rubber sole. The rings have points at +-TL round the front
so the lace strip is its own column. Object NAME (Boots_hitop: the page's shoe traverse shows/hides Boots_*), materials
hitop (greyscale canvas, tinted with the shoe colour), hitop_rubber (sole, toe cap, foxing; off-white, not tinted),
hitop_lace (tongue and laces, not tinted). Weights: foot bone, easing onto the shin up the shaft.
LEVEL hi | mid | lo.  Usage: python3 -I build_hitops.py <models dir> <tex dir> <out blend>"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V
MD, TEX, OUT = sys.argv[-3:]; LEVEL = os.environ.get('LEVEL', 'hi'); NAME = os.environ.get('NAME', 'Boots_hitop')
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' or o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
TL = .30
NS = {'hi': 12, 'mid': 9, 'lo': 7}[LEVEL]         # points round the sides and heel, between the lace strip's two edges
T = ([0] if LEVEL == 'hi' else []) + [TL + (2 * math.pi - 2 * TL) * i / (NS + 1) for i in range(NS + 2)]
if LEVEL == 'hi': T = [T[0]] + T[1:] + [2 * math.pi - 0.0]; T = T[:-1]
NA = len(T)
RI = {'hi': [0, 1, 2, 3, 4, 5], 'mid': [0, 1, 2, 3, 5], 'lo': [0, 1, 3, 5]}[LEVEL]
VV = [0, .14, .34, .56, .80, 1]                   # texture v of each ring
X0, YT, YH, HW = .105, -.168, .086, .053
def foot_outline(t):
    c = (YT + YH) / 2; hl = (YH - YT) / 2; s, k = math.sin(t), math.cos(t)
    y = c - hl * k
    w = HW * ((1 - k ** 5) ** .5 if k > 0 else .84 * abs(s) ** .85)   # blunt round toe, narrower heel
    return V((math.copysign(w, s), y))
ANK = V((0, .014)); SX, SY = .043, .051
def collar(t): return V((SX * math.sin(t), ANK.y - SY * math.cos(t)))
ZW, ZC = .024, .155
SIDE = [(0, ZW), (.10, .046), (.36, .066), (.66, .092), (.88, .124), (1, ZC)]
FRONT = [(0, ZW), (.17, .056), (.46, .068), (.84, .096), (.97, .126), (1, ZC)]   # toe cap top, vamp, instep, front of the ankle
def ring_pt(t, r):
    A = foot_outline(t); B = collar(t); k = math.cos(t)
    g, z = SIDE[r]; S = A.lerp(B, g); side = V((S.x, S.y, z))
    if k <= 0: return side
    g, z = FRONT[r]; F = A.lerp(B, g); front = V((F.x, F.y, z)); w = min(1, k * 1.6)
    return front * w + side * (1 - w)
def mat(n, png, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(TEX + '/' + png); tx.image.pack()
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = r; return m
MATS = [mat('hitop', 'hitop.png', .85), mat('hitop_rubber', 'hitop_rubber.png', .6), mat('hitop_lace', 'hitop_lace.png', .8)]
def lace(i):   # is the column from T[i] to T[i+1] part of the lace strip?
    a, b = T[i], T[(i + 1) % NA] if i + 1 < NA else 2 * math.pi
    m = (a + b) / 2; return m < TL or m > 2 * math.pi - TL
def build(side):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    def P(p, z=None): return V((X0 * side + p.x * side, p.y, p.z if z is None else z))
    rings = [[bm.verts.new(P(ring_pt(t, r))) for t in T] for r in RI]
    def quad(a, b, c, d, uv, m):
        f = bm.faces.new((a, b, c, d)); f.material_index = m
        for l, u in zip(f.loops, uv): l[uvl].uv = u
    def uu(i): return (T[i] if i < NA else 2 * math.pi) / (2 * math.pi)
    def ul(i):
        t = T[i] if i < NA else 2 * math.pi
        if t > math.pi: t -= 2 * math.pi
        return (t + TL) / (2 * TL)
    for r in range(len(RI) - 1):
        v0, v1 = VV[RI[r]], VV[RI[r + 1]]
        for i in range(NA):
            j = (i + 1) % NA; km = math.cos((T[i] + (T[i + 1] if i + 1 < NA else 2 * math.pi)) / 2)
            if r == 0 and km > .3:      # rubber toe cap
                quad(rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i], [(.1, .5), (.9, .5), (.9, .9), (.1, .9)], 1)
            elif r > 0 and lace(i):
                a, b = ul(i), ul(i + 1)
                if i == NA - 1 and LEVEL != 'hi': a, b = 0, 1
                if LEVEL == 'hi': a, b = (.5, 1) if T[i] < 1 else (0, .5)
                quad(rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i], [(a, v0), (b, v0), (b, v1), (a, v1)], 2)
            else:
                u0, u1 = uu(i), uu(i + 1)
                quad(rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0)
    inner = []
    for i, t in enumerate(T):
        p = rings[-1][i].co; c = V((X0 * side, ANK.y, p.z)); dd = (p - c); dd.z = 0
        inner.append(bm.verts.new(p - dd.normalized() * .007 - V((0, 0, .010))))
    for i in range(NA):
        j = (i + 1) % NA
        quad(rings[-1][j], rings[-1][i], inner[i], inner[j], [(uu(i + 1), 1), (uu(i), 1), (uu(i), .95), (uu(i + 1), .95)], 0)
    # rubber sole: foxing band standing 4 mm proud of the upper (hi, mid: a lip then the band; lo: one slanted band), flat bottom
    def out(t, d, z):
        a = foot_outline(t); n = V((a.x, (a.y - (YT + YH) / 2) * .6)).normalized(); return P(V((a.x + n.x * d, a.y + n.y * d, 0)), z)
    bt = [bm.verts.new(out(t, .004, 0)) for t in T]
    if LEVEL == 'lo':
        for i in range(NA):
            j = (i + 1) % NA; quad(rings[0][i], bt[i], bt[j], rings[0][j], [(0, .95), (0, 0), (1, 0), (1, .95)], 1)
    else:
        wt = [bm.verts.new(out(t, .004, ZW + .004)) for t in T]
        for i in range(NA):
            j = (i + 1) % NA
            quad(rings[0][i], wt[i], wt[j], rings[0][j], [(0, .9), (0, 1), (1, 1), (1, .9)], 1)
            quad(wt[i], bt[i], bt[j], wt[j], [(0, .95), (0, 0), (1, 0), (1, .95)], 1)
    f = bm.faces.new(list(reversed(bt))); f.material_index = 1
    for l in f.loops: l[uvl].uv = (.5, .1)
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm
me = bpy.data.meshes.new(NAME); bm = bmesh.new()
for side in (1, -1):
    b = build(side); tmp = bpy.data.meshes.new('t'); b.to_mesh(tmp); b.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    c = f.calc_center_median(); ax = V((math.copysign(X0, c.x), -.04, c.z))
    if f.calc_area() > 1e-7 and c.z > .002 and (c - ax).dot(f.normal) < 0 and abs(f.normal.z) < .9: f.normal_flip()
bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
for m in MATS: me.materials.append(m)
for p in me.polygons: p.use_smooth = p.material_index != 1 or p.center.z > ZW
def sm(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
for v in me.vertices:
    s = 'L' if v.co.x > 0 else 'R'; k = sm((v.co.z - .095) / .07) * .75
    for n, w in (('foot.' + s, 1 - k), ('shin.' + s, k)):
        if w > 0: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index], w, 'REPLACE')
ob.parent = RIG; ob.modifiers.new('Armature', 'ARMATURE').object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
