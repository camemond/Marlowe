"""Thrift store Chinos, built from scratch (13 Dec 2026, 200-600 tris; Cam: "Put them in" at 528).
Slim-straight cut, mid rise, lofted from rings along the player skeleton (half pelvis + left leg, mirrored at x=0).
The hem is a real turned-up cuff: a small outward step 5 cm above the hem, then the cuff face down to the hem.
Material 'chino_twill' uses a grey fine cotton twill texture tinted by the page (pressed front crease, slant pockets,
welt back pockets with buttons, belt loops, cuff fold lines).
Usage: python3 -I build_chinos.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
MD, OUT, TEX = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def se(c, n): return math.copysign(abs(c) ** (2.0 / n), c)
K = 8
PEL = [  # mid rise, neat seat: z, W, F, B, n (theta 0 front centre .. 180 back centre)
    (1.052, .135, .083, .085, 2.3),
    (0.970, .148, .088, .090, 2.4),
    (0.915, .160, .090, .101, 2.5),
    (0.855, .166, .090, .103, 2.5),
]
def pel(z, W, F, B, n, th):
    s, c = math.sin(th), math.cos(th)
    return Vector((W * se(s, n), -(F if c > 0 else B) * se(c, n), z))
CR = [Vector((0, .062, .818)), Vector((0, -.004, .797)), Vector((0, -.062, .818))]
C = len(CR); L = K + 1 + C
PHI = [-30 + 30 * k for k in range(K + 1)] + [240, 270, 300]  # 0 front, 90 outer side, 180 back, 270 inseam
LEG = [  # slim-straight: z0, tilt, cx, cy, Wo, Wi, F, B, n
    (.765, 0, .090, .000, .079, .073, .084, .089, 2.4),
    (.680, 0, .094, -.004, .072, .066, .077, .081, 2.3),
    (.580, 0, .098, -.007, .066, .061, .070, .072, 2.3),
    (.470, 0, .101, -.006, .063, .059, .066, .069, 2.3),
    (.375, 0, .102, .000, .062, .058, .065, .069, 2.3),
    (.240, 0, .103, .008, .061, .058, .064, .070, 2.3),
    (.135, .006, .105, .016, .061, .058, .066, .073, 2.4),   # top of the cuff, inside
    (.135, .006, .105, .016, .066, .063, .071, .078, 2.4),   # cuff fold: steps out 5 mm
    (.085, .014, .105, .022, .066, .063, .073, .082, 2.4),   # hem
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
        face([d, c, b, a], uvs[::-1])
def ul(ph): return ((ph - 270) % 360) / 360.0
for i in range(len(rings_l) - 1):
    up, lo = rings_l[i], rings_l[i + 1]
    for k in range(L):
        k2 = (k + 1) % L
        us = [ul(PHI[k]), ul(PHI[k2])]
        if us[1] < us[0] - 0.5: us[1] += 1
        if us[0] > us[1] + 0.5: us[0] -= 1
        uvs = [(us[0], vl(up[k].co.z)), (us[1], vl(up[k2].co.z)), (us[1], vl(lo[k2].co.z)), (us[0], vl(lo[k].co.z))]
        t = 0
        face([lo[k], lo[k2], up[k2], up[k]], [uvs[3], uvs[2], uvs[1], uvs[0]], t)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.normal_update()
me = bpy.data.meshes.new('Bottom_chinos'); bm.to_mesh(me)
fmat = [f[tag] for f in bm.faces]; bm.free()
ob = bpy.data.objects.new('Bottom_chinos', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('chino_twill'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .9
me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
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
