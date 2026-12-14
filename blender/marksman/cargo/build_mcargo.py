"""Marksmanship Cargo pants (mlg_cargo, 14 Dec 2026, preview options; made from build_cargo.py, the approved thrift cargo).
env DESIGN A (field cargo: straighter leg, calf pocket, gathered ankles) | B (rag-sewn: the baggy thrift cut, ragged hem);
env LEVEL mid (all rings) | lo (fewer leg rings and one pelvis ring less). Object Pants_cargo, material mcargo (texture baked, not tinted).
--- from the thrift cargo: Thrift store Cargo pants, built from scratch (13 Dec 2026, 300-600 tris; Cam: "a little baggier", "relaxed fit", "baggier still", then approved at 560).
Baggy, roomy cut (wide thighs and seat; the front of the knees and shins stays a little trimmer so every leg guard set fits over them) lofted from rings along the player skeleton (half pelvis + left leg, mirrored at x=0). A bellows
cargo pocket on the outside of each thigh is real geometry: the side faces are pushed out with walls round them,
bulging most in the middle. Material 'cargo_twill' uses a grey cotton twill texture tinted by the page.
Usage: python3 -I build_cargo.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys, os, random
DESIGN = os.environ.get('DESIGN', 'A'); LEVEL = os.environ.get('LEVEL', 'mid')
from mathutils import Vector
MD, OUT, TEX = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def se(c, n): return math.copysign(abs(c) ** (2.0 / n), c)
K = 8
PEL = [  # mid rise, roomy seat (the leg rings below are what make them baggy): z, W, F, B, n (theta 0 front centre .. 180 back centre)
    (1.065, .136, .084, .086, 2.3),
    (0.970, .149, .088, .090, 2.4),
    (0.915, .168, .095, .110, 2.5),
    (0.855, .174, .095, .111, 2.5),
]
if LEVEL == 'lo': PEL = [PEL[0], PEL[2], PEL[3]]
def pel(z, W, F, B, n, th):
    s, c = math.sin(th), math.cos(th)
    return Vector((W * se(s, n), -(F if c > 0 else B) * se(c, n), z))
CR = [Vector((0, .062, .818)), Vector((0, -.004, .797)), Vector((0, -.062, .818))]
C = len(CR); L = K + 1 + C
PHI = [-30 + 30 * k for k in range(K + 1)] + [240, 270, 300]  # 0 front, 90 outer side, 180 back, 270 inseam
LEG = [  # baggy relaxed fit (Cam: "a little baggier", "relaxed fit", then "baggier still"; shins stay trimmer at the front so the leg guards fit over them): z0, tilt, cx, cy, Wo, Wi, F, B, n
    (.765, 0, .092, .000, .092, .082, .096, .101, 2.4),
    (.700, 0, .097, -.002, .090, .079, .093, .097, 2.3),
    (.620, 0, .100, -.004, .087, .076, .089, .092, 2.3),
    (.540, 0, .102, -.005, .081, .074, .082, .088, 2.3),
    (.460, 0, .102, -.004, .074, .073, .075, .088, 2.3),
    (.370, 0, .103, .002, .072, .072, .074, .089, 2.3),
    (.250, 0, .103, .010, .067, .070, .066, .088, 2.3),
    (.140, .006, .105, .018, .077, .071, .080, .093, 2.4),
    (.075, .016, .106, .022, .083, .073, .086, .098, 2.4),
]
if DESIGN == 'A':
    # field cargo: straighter below the knee, ankle gathered in like bloused trousers
    def trim(r, f): z0, t, cx, cy, Wo, Wi, F, B, n = r; return (z0, t, cx, cy, Wo * f, Wi * f, F * f, B * f, n)
    LEG = [trim(r, 1 if r[0] > .55 else .93) for r in LEG]
    LEG[-2] = trim(LEG[-2], .98); LEG[-1] = (LEG[-1][0], LEG[-1][1], LEG[-1][2], LEG[-1][3]) + tuple(v * .84 for v in LEG[-1][4:8]) + (LEG[-1][8],)
if LEVEL == 'lo':
    # fewer leg rings: interpolate the profile at these heights (the cargo pocket bands .700-.540 stay)
    def at(z):
        for a, b in zip(LEG, LEG[1:]):
            if b[0] - 1e-9 <= z <= a[0] + 1e-9:
                t = (z - b[0]) / (a[0] - b[0]) if a[0] != b[0] else 0
                return tuple(b[i] + (a[i] - b[i]) * t for i in range(9))
    LEG = [at(z) for z in (.765, .700, .620, .540, .400, .280, .075)]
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
# rip tags on the left-half faces (picked per side after the mirror): leg band index -> {phi start: tag}
RIPS = {2: {60: 1, 90: 1}, 3: {60: 1, 90: 1}}  # cargo pocket: outer side (phi 60-120), bands .700-.620 and .620-.540
if DESIGN == 'A': RIPS[6 if LEVEL == 'mid' else 5] = {60: 2, 90: 2}  # field cargo: a smaller bellows pocket on the outer calf
for i in range(len(rings_l) - 1):
    up, lo = rings_l[i], rings_l[i + 1]
    for k in range(L):
        k2 = (k + 1) % L
        us = [ul(PHI[k]), ul(PHI[k2])]
        if us[1] < us[0] - 0.5: us[1] += 1
        if us[0] > us[1] + 0.5: us[0] -= 1
        uvs = [(us[0], vl(up[k].co.z)), (us[1], vl(up[k2].co.z)), (us[1], vl(lo[k2].co.z)), (us[0], vl(lo[k].co.z))]
        t = RIPS.get(i, {}).get(PHI[k], 0) if i > 0 else 0
        face([lo[k], lo[k2], up[k2], up[k]], [uvs[3], uvs[2], uvs[1], uvs[0]], t)
if DESIGN == 'B':
    # rag-sewn: a ragged, uneven hem (frayed in the texture too)
    rr = random.Random(5)
    for v in rings_l[-1]: v.co.z += rr.uniform(-.009, .006)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis='X', merge_dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
# ---- cargo pockets: push the tagged side faces out, keeping walls round them
def axis_at(z, side):
    for a, b in zip(LEG, LEG[1:]):
        if b[0] <= z <= a[0]:
            t = (z - b[0]) / (a[0] - b[0]); cx = b[2] + (a[2] - b[2]) * t; cy = b[3] + (a[3] - b[3]) * t
            return Vector((cx * side, cy, z))
    return Vector((.1 * side, 0, z))
OUTZ = {.700: .012, .620: .017, .540: .013}  # bellows: fullest in the middle
OUTC = .009
for side, T in ((1, 1), (-1, 1), (1, 2), (-1, 2)):
    fs = [f for f in bm.faces if f[tag] == T and (f.calc_center_median().x * side) > 0]
    if not fs: continue
    res = bmesh.ops.extrude_face_region(bm, geom=fs)
    nv = [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in nv:
        a = axis_at(v.co.z, side); dvec = v.co - a; dvec.z = 0
        out = min(OUTZ.items(), key=lambda kv: abs(kv[0] - v.co.z))[1] if T == 1 else OUTC
        v.co += dvec.normalized() * out
    nvs = set(nv)
    for f in [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]:
        f[tag] = 10 if all(v in nvs for v in f.verts) else 11
    for f in fs:
        if f.is_valid: bm.faces.remove(f)
bm.normal_update()
me = bpy.data.meshes.new('Pants_cargo'); bm.to_mesh(me)
fmat = [f[tag] for f in bm.faces]; bm.free()
ob = bpy.data.objects.new('Pants_cargo', me); bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new('mcargo'); mat.use_nodes = True
nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
img = bpy.data.images.load(TEX); img.pack()
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .95
me.materials.append(mat)
for p, t in zip(me.polygons, fmat): p.use_smooth = t not in (10, 11)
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
