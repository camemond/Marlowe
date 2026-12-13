"""NPC mail carrier cap (Ray), built from scratch (13 Dec 2026, budget 200-600 tris; designed by Claude, no reference).
A soft, low six-panel work cap, not a tall structured snapback: the front panels sit close to the forehead, the
bill is short and pre-curved down at the sides, the back closes with a cloth strap and a brass slide, and a small
round embroidered patch (a plain envelope, no real postal emblem) sits on the front. Built from the Snapback script.
Weighted 100% to the head bone. Materials: mcap_crown, mcap_under, mcap_strap, mcap_band (tinted like the Snapback's cap_*), mcap_slide
(brass), mcap_patch (cream patch, not tinted by the hat colour).
Usage: python3 -I build_mailcap.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
MD, OUT, TEX = A[:3]; BACK = False
NAME = 'Hat_mail'
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(MD + '/Marlowe player story parts.blend', link=False) as (s, d):
    d.objects = ['Head', 'Hair_buzz']
for o in d.objects:
    bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers): o.modifiers.remove(m)
dg = bpy.context.evaluated_depsgraph_get()
TH = BVHTree.FromObject(d.objects[0], dg); TB = BVHTree.FromObject(d.objects[1], dg)
C = Vector((0, 0.0, 1.66))
def D(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
def rfit(az, el):
    d = D(az, el); h = TB.ray_cast(C + d * .4, -d, .5)
    if h[0]: return (h[0] - C).length + .007
    h = TH.ray_cast(C + d * .4, -d, .5)
    return (h[0] - C).length + .009 if h[0] else .12
def bandz(y):  # the band follows a gently tilted plane: on the forehead above the brows, low on the nape
    return 1.676 - .22 * y if not BACK else 1.672 - .14 * y
def band_el(az):  # elevation where the fitted surface meets the band plane
    lo, hi = -30.0, 80.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > bandz(p.y): hi = m
        else: lo = m
    return (lo + hi) / 2
AZ = [k * 30 for k in range(12)]          # columns; panel seams on multiples of 60
T = [0, .17, .36, .56, .74, .89]           # rows from the band up; then the pole
ROT = 180 if BACK else 0                   # the cap's own front, in head angles
def capaz(az): return (az + ROT) % 360     # head angle of a cap angle
def front_w(caz):                          # how much a cap angle belongs to the front panels
    a = abs(((caz + 180) % 360) - 180); return max(0., math.cos(math.radians(min(a, 90) * 1.0)) ** 1.5) if a < 90 else 0.
def arch(caz):                             # opening above the strap at the cap's back (degrees of lift)
    a = abs(((caz + 180) % 360) - 180); return {180: 12, 150: 4}.get(int(round(a)), 0)
BE = {az: band_el(az) for az in AZ}
def pt(caz, t):
    az = capaz(caz); el0 = BE[az] + arch(caz) * (1 - t)
    el = el0 + (90 - el0) * t; r = rfit(az, el)
    r += .003 * math.sin(math.radians(el)) ** 2           # structured crown stands a little off the head
    w = front_w(caz)
    if w > 0 and t < .8:                                  # tall upright front: push out to a near-vertical plane
        p = C + D(az, el) * r
        fy = C.y + D(az, BE[az]).y * rfit(az, BE[az]) * 1.0 - .004
        if BACK: fy = C.y + D(az, BE[az]).y * rfit(az, BE[az]) + .004
        lean = (p.z - (C.z + D(az, BE[az]).z * rfit(az, BE[az]))) * .42
        dy = D(az, el).y
        if abs(dy) > .05:
            target = (fy + (lean if not BACK else -lean) - C.y) / dy
            if target > r: r = r + (target - r) * .28 * w * (1 - t / .8) ** .6
    return C + D(az, el) * r
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); mt = bm.faces.layers.int.new('m')
def face(vs, uvs, m=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[mt] = m; return f
N = len(AZ)
P = [[pt(AZ[k], t) for k in range(N)] for t in T]
def az_el(p):
    d = (p - C).normalized(); return math.degrees(math.atan2(d.x, -d.y)) % 360, math.degrees(math.asin(max(-1, min(1, d.z))))
for i in range(1, len(T)):                 # smooth the radii round each row (never inside the fitted surface)
    R = [(p - C).length for p in P[i]]; DR = [(p - C).normalized() for p in P[i]]
    for _ in range(3):
        R = [R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25 for k in range(N)]
    for k in range(N):
        az, el = az_el(P[i][k]); R[k] = max(R[k], rfit(az, el) + .002)
    P[i] = [C + DR[k] * R[k] for k in range(N)]
G = [[bm.verts.new(p) for p in row] for row in P]
tc = sum(P[-1], Vector()) / N
top = bm.verts.new(Vector((tc.x, tc.y, max(tc.z + .006, C.z + rfit(0, 90) + .006))))
def cu(k): return k / N
def cv(t): return .42 + .58 * t * .95
for i in range(len(T) - 1):
    for k in range(N):
        k2 = (k + 1) % N; u0, u1 = cu(k), cu(k + 1)
        face([G[i][k], G[i][k2], G[i + 1][k2], G[i + 1][k]], [(u0, cv(T[i])), (u1, cv(T[i])), (u1, cv(T[i + 1])), (u0, cv(T[i + 1]))])
for k in range(N):
    k2 = (k + 1) % N
    face([G[-1][k], G[-1][k2], top], [(cu(k), cv(T[-1])), (cu(k + 1), cv(T[-1])), ((k + .5) / N, .995)])
# sweatband: the band row turned in and up inside the crown
inner = []
for k in range(N):
    p = G[0][k].co; o = Vector((p.x - C.x, p.y - C.y, 0)).normalized()
    inner.append(bm.verts.new(p - o * .006 + Vector((0, 0, .013))))
for k in range(N):
    k2 = (k + 1) % N; u0 = .7 + .3 * k / N; u1 = .7 + .3 * (k + 1) / N
    face([G[0][k2], G[0][k], inner[k], inner[k2]], [(u1, .32), (u0, .32), (u0, .39), (u1, .39)], 3)
# covered button on the top
bc = top.co; nrm = D(0, 90)
ring = [bm.verts.new(bc + Vector((math.cos(a) * .0065, math.sin(a) * .0065, .001))) for a in [i * math.pi / 3 for i in range(6)]]
cap = bm.verts.new(bc + Vector((0, 0, .0045)))
for i in range(6):
    i2 = (i + 1) % 6; face([ring[i], ring[i2], cap], [(.47, .97), (.53, .97), (.5, .99)])
# bill: flat, slightly pitched down, D-shaped; inner edge on the band across the front panels
BS = [-75 + 18.75 * i for i in range(9)]
def bandpt(caz):  # point on the band (crown bottom row) at a cap angle, between columns
    az = capaz(caz); el = band_el(az); return C + D(az, el) * (rfit(az, el) + .004)
fwd = Vector((0, -1, 0)) if not BACK else Vector((0, 1, 0))
side = Vector((1, 0, 0)) if not BACK else Vector((-1, 0, 0))
P0 = bandpt(0)
def outer(s, ip):
    L = .070 * math.sqrt(max(0., 1 - .62 * s * s))
    q = Vector((P0.x, P0.y, P0.z)) + side * (s * .098) + fwd * (L + .002)
    q.z = P0.z - .014 - .024 * s * s; q -= side * (s * .010); return q
IN = [bandpt(c) for c in BS]
TH2 = .005
topin = [bm.verts.new(p) for p in IN]
topmid = []; topout = []
for i, c in enumerate(BS):
    s = c / 75; o = outer(s, IN[i]); m = (IN[i] + o) / 2; m.z -= .0025 + .004 * s * s
    topmid.append(bm.verts.new(m)); topout.append(bm.verts.new(o))
botin = [bm.verts.new(p.co - Vector((0, 0, TH2))) for p in topin]
botmid = [bm.verts.new(p.co - Vector((0, 0, TH2))) for p in topmid]
botout = [bm.verts.new(p.co - Vector((0, 0, TH2))) for p in topout]
nb = len(BS)
def bu(i): return .02 + .46 * i / (nb - 1)
for i in range(nb - 1):
    for (r0, r1, v0, v1) in ((topin, topmid, .29, .16), (topmid, topout, .16, .02)):
        face([r0[i + 1], r0[i], r1[i], r1[i + 1]], [(bu(i + 1), v0), (bu(i), v0), (bu(i), v1), (bu(i + 1), v1)])
    for (r0, r1, v0, v1) in ((botin, botmid, .29, .16), (botmid, botout, .16, .02)):
        face([r0[i], r0[i + 1], r1[i + 1], r1[i]], [(.5 + .78 * bu(i), v0), (.5 + .78 * bu(i + 1), v0), (.5 + .78 * bu(i + 1), v1), (.5 + .78 * bu(i), v1)], 1)
    face([topout[i + 1], topout[i], botout[i], botout[i + 1]], [(bu(i + 1), .01), (bu(i), .01), (bu(i), .0), (bu(i + 1), .0)], 1)
for (a, b, c, e) in ((topin[0], topmid[0], topout[0], 0), (topin[-1], topmid[-1], topout[-1], 1)):
    bi, bmid, bo = (botin[0], botmid[0], botout[0]) if e == 0 else (botin[-1], botmid[-1], botout[-1])
    f1 = [a, b, bmid, bi] if e == 0 else [bi, bmid, b, a]; f2 = [b, c, bo, bmid] if e == 0 else [bmid, bo, c, b]
    face(f1, [(0, .3), (0, .16), (0, .16), (0, .3)], 1); face(f2, [(0, .16), (0, .02), (0, .02), (0, .16)], 1)
# strap across the arched opening, two layers (outside and inside)
SA = [135 + 15 * i for i in range(7)]
so, si = [], []
for c in SA:
    az = capaz(c); el = BE[az] if az in BE else band_el(az); r = rfit(az, el) + .003
    p = C + D(az, el) * r; o = Vector((p.x - C.x, p.y - C.y, 0)).normalized()
    so.append((bm.verts.new(p + o * .002), bm.verts.new(p + o * .002 + Vector((0, 0, .016)))))
    si.append((bm.verts.new(p - o * .001), bm.verts.new(p - o * .001 + Vector((0, 0, .016)))))
for i in range(len(SA) - 1):
    u0, u1 = .02 + .66 * i / 6, .02 + .66 * (i + 1) / 6
    face([so[i][0], so[i + 1][0], so[i + 1][1], so[i][1]], [(u0, .315), (u1, .315), (u1, .395), (u0, .395)], 2)
    face([si[i + 1][0], si[i][0], si[i][1], si[i + 1][1]], [(u1, .315), (u0, .315), (u0, .395), (u1, .395)], 2)
# brass slide on the strap at the centre back: a small box round both strap layers
mid = len(SA) // 2
a0, a1 = so[mid][0].co, so[mid][1].co; o = Vector((a0.x - C.x, a0.y - C.y, 0)).normalized(); tg = Vector((-o.y, o.x, 0))
cz = (a0 + a1) / 2
corn = []
for dz in (-.011, .011):
    for dt in (-.009, .009):
        for dn in (-.004, .0045):
            corn.append(bm.verts.new(cz + Vector((0, 0, dz)) + tg * dt + o * dn))
def cv8(i, j, k): return corn[i * 4 + j * 2 + k]
for q in ((cv8(0,0,1), cv8(0,1,1), cv8(1,1,1), cv8(1,0,1)), (cv8(0,1,0), cv8(0,0,0), cv8(1,0,0), cv8(1,1,0)),
          (cv8(0,0,0), cv8(0,0,1), cv8(1,0,1), cv8(1,0,0)), (cv8(0,1,1), cv8(0,1,0), cv8(1,1,0), cv8(1,1,1)),
          (cv8(1,0,1), cv8(1,1,1), cv8(1,1,0), cv8(1,0,0)), (cv8(0,0,0), cv8(0,1,0), cv8(0,1,1), cv8(0,0,1))):
    face(list(q), [(.05, .05)] * 4, 4)
# embroidered patch on the front, 2 mm proud of the crown
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
crown = bmesh.new()
for f in [f for f in bm.faces if f[mt] == 0]:
    vs = [crown.verts.new(v.co) for v in f.verts]; crown.faces.new(vs)
CB = BVHTree.FromBMesh(crown)
pc0 = (P[1][0] + P[2][0]) / 2 * .45 + P[1][0] * .55
NP = 10; RP = .019; pts = [pc0] + [pc0 + Vector((math.cos(2 * math.pi * i / NP) * RP, 0, math.sin(2 * math.pi * i / NP) * RP)) for i in range(NP)]
pv = []
for p in pts:
    hit = CB.ray_cast(p + Vector((0, -.05, 0)), Vector((0, 1, 0)), .1)
    q = hit[0] if hit[0] else p; nn = (q - C).normalized()  # (FromBMesh normals are unset here)
    pv.append(bm.verts.new(q + nn * (.0045 if p is not pts[0] else .006)))
crown.free()
PU, PV_, PR = .94, .25, .045
for i in range(NP):
    i2 = (i + 1) % NP; a, b = 2 * math.pi * i / NP, 2 * math.pi * i2 / NP
    face([pv[0], pv[1 + i2], pv[1 + i]], [(PU, PV_), (PU - math.cos(b) * PR, PV_ + math.sin(b) * PR), (PU - math.cos(a) * PR, PV_ + math.sin(a) * PR)], 5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:   # make sure crown faces point away from the head centre (recalc can flip the open shell)
    if f[mt] == 0 and (f.calc_center_median() - C).dot(f.normal) < 0 and f.calc_center_median().z > 1.6: f.normal_flip()
me = bpy.data.meshes.new(NAME); fm = [f[mt] for f in bm.faces]; bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
for nm, rough in (('mcap_crown', .85), ('mcap_under', .85), ('mcap_strap', .8), ('mcap_band', .95), ('mcap_slide', .35), ('mcap_patch', .9)):
    mat = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough
    mat.use_backface_culling = False; me.materials.append(mat)
for p, m in zip(me.polygons, fm):
    p.material_index = m; p.use_smooth = m == 0
for nm in ('mcap_slide',):
    bpy.data.materials[nm].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .9
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
