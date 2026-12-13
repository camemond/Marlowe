"""Thrift store Track pants, built from scratch (13 Dec 2026, 200-600 tris; Cam: "Put them in" at 528).
Athletic cut: elastic drawcord waist, roomy seat and thigh, tapered to a narrow ankle with ankle zips (in the texture).
Lofted from rings along the player skeleton (half pelvis + left leg, mirrored at x=0). A side stripe runs from the
waistband to the hem down each outer side as its own faces (pelvis theta 80-100, legs phi 80-100) with material
'trackp_stripe'; two drawcord ends hang at the front as small quads. Material 'trackp_poly' uses a grey polyester tricot
texture tinted by the page; the stripe reads the same image (its own near-white band), tinted by a light mix.
(Material names track, track_trim, track_zip and track_pull belong to an existing track jacket.)
Usage: python3 -I build_track.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
MD, OUT, TEX = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def se(c, n): return math.copysign(abs(c) ** (2.0 / n), c)
K = 9
PEL = [  # elastic drawcord waist, roomy seat: z, W, F, B, n (theta 0 front centre .. 180 back centre)
    (1.060, .133, .082, .084, 2.3),
    (0.975, .148, .088, .091, 2.4),
    (0.915, .162, .091, .105, 2.5),
    (0.855, .168, .091, .106, 2.5),
]
def pel(z, W, F, B, n, th):
    s, c = math.sin(th), math.cos(th)
    return Vector((W * se(s, n), -(F if c > 0 else B) * se(c, n), z))
CR = [Vector((0, .062, .818)), Vector((0, -.004, .797)), Vector((0, -.062, .818))]
C = len(CR); L = K + 1 + C
PHI = [-30, 0, 30, 60, 80, 100, 120, 150, 180, 210] + [240, 270, 300]  # stripe between 80 and 100  # 0 front, 90 outer side, 180 back, 270 inseam
LEG = [  # athletic taper: z0, tilt, cx, cy, Wo, Wi, F, B, n
    (.765, 0, .091, .000, .084, .076, .088, .094, 2.4),
    (.680, 0, .095, -.003, .079, .071, .082, .087, 2.3),
    (.580, 0, .099, -.005, .073, .066, .076, .080, 2.3),
    (.470, 0, .101, -.004, .068, .063, .070, .076, 2.3),
    (.375, 0, .102, .001, .065, .061, .067, .074, 2.3),
    (.240, 0, .103, .010, .061, .058, .063, .073, 2.3),
    (.140, .006, .104, .016, .058, .056, .062, .074, 2.4),
    (.085, .014, .105, .021, .060, .058, .068, .080, 2.4),
]
def leg(z0, t, cx, cy, Wo, Wi, F, B, n, ph):
    p = math.radians(ph); s, c = math.sin(p), math.cos(p)
    return Vector((cx + (Wo if s > 0 else Wi) * se(s, n), cy - (F if c > 0 else B) * se(c, n), z0 + t * c))
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); tag = bm.faces.layers.int.new('rip')
V = {}
def vert(key, co):
    if key not in V: V[key] = bm.verts.new(co)
    return V[key]
rings_p = []
for i, r in enumerate(PEL):
    key = (lambda k: ('p', i, k)) if i < len(PEL) - 1 else (lambda k: ('j', k))
    rings_p.append([vert(key(k), pel(*r, math.pi * k / K)) for k in range(K + 1)])
j = [V[('j', k)] for k in range(K + 1)] + [vert(('c', i), CR[i]) for i in range(C)]
rings_l = [j] + [[vert(('l', i, k), leg(*r, PHI[k])) for k in range(L)] for i, r in enumerate(LEG)]
def vp(z): return .785 + (z - .855) / (1.065 - .855) * .205
def vl(z): return .02 + (z - .05) * .95
def face(vs, uvs, t=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[tag] = t; return f
for i in range(len(rings_p) - 1):
    up, lo = rings_p[i], rings_p[i + 1]
    for k in range(K):
        a, b, c, d = up[k], up[k + 1], lo[k + 1], lo[k]
        uvs = [(k / K, vp(a.co.z)), ((k + 1) / K, vp(b.co.z)), ((k + 1) / K, vp(c.co.z)), (k / K, vp(d.co.z))]
        face([d, c, b, a], uvs[::-1], 2 if k == 4 else 0)
def ul(ph): return ((ph - 270) % 360) / 360.0
for i in range(len(rings_l) - 1):
    up, lo = rings_l[i], rings_l[i + 1]
    for k in range(L):
        k2 = (k + 1) % L
        us = [ul(PHI[k]), ul(PHI[k2])]
        if us[1] < us[0] - 0.5: us[1] += 1
        if us[0] > us[1] + 0.5: us[0] -= 1
        uvs = [(us[0], vl(up[k].co.z)), (us[1], vl(up[k2].co.z)), (us[1], vl(lo[k2].co.z)), (us[0], vl(lo[k].co.z))]
        t = 2 if PHI[k] == 80 else 0
        face([lo[k], lo[k2], up[k2], up[k]], [uvs[3], uvs[2], uvs[1], uvs[0]], t)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# ---- drawcord ends: two thin quads hanging just in front of the waist, facing forward
def pf(z):
    for a, b in zip(PEL, PEL[1:]):
        if b[0] <= z <= a[0]: t = (z - b[0]) / (a[0] - b[0]); return b[2] + (a[2] - b[2]) * t
    return PEL[0][2]
for sx in (1, -1):
    top, bot = 1.030, .945; xt, xb = .016 * sx, .024 * sx; w = .0035
    vs = [bm.verts.new((xt - w, -pf(top) - .004, top)), bm.verts.new((xt + w, -pf(top) - .004, top)),
          bm.verts.new((xb + w, -pf(bot) - .006, bot)), bm.verts.new((xb - w, -pf(bot) - .006, bot))]
    f = bm.faces.new(vs); f.normal_update()
    if f.normal.y > 0: f.normal_flip()
    for lo in f.loops: lo[uvl].uv = (.50 + (lo.vert.co.x - (xt + xb) / 2) * 2, .40 + (lo.vert.co.z - .99) * .5)
    f[tag] = 3
bm.normal_update()
me = bpy.data.meshes.new('Bottom_track'); bm.to_mesh(me)
fmat = [f[tag] for f in bm.faces]; bm.free()
ob = bpy.data.objects.new('Bottom_track', me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
for nm, rough in (('trackp_poly', .55), ('trackp_stripe', .5)):
    mat = bpy.data.materials.new(nm); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough
    me.materials.append(mat)
for p, t in zip(me.polygons, fmat): p.use_smooth = t != 3; p.material_index = 1 if t in (2, 3) else 0
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
G = {n: ob.vertex_groups.new(name=n) for n in ('hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R')}
for v in me.vertices:
    x, y, z = v.co; w = {}
    if z > .84 or abs(x) < .002:
        h = ss(.80, .98, z) if abs(x) > .002 or z > .84 else .5
        lw = min(1, max(0, .5 + x / .06 * .5))
        w['hips'] = h; w['thigh.L'] = (1 - h) * lw; w['thigh.R'] = (1 - h) * (1 - lw)
    else:
        s = 'L' if x > 0 else 'R'
        sh = 1 - ss(.46, .58, z); hp = ss(.70, .86, z) * .5
        w['hips'] = hp; w['thigh.' + s] = (1 - hp) * (1 - sh); w['shin.' + s] = (1 - hp) * sh
    tot = sum(w.values())
    for n, a in w.items():
        if a > 1e-4: G[n].add([v.index], a / tot, 'REPLACE')
ob.parent = RIG
md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
