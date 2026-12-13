"""Thrift store Bucket hat, built from scratch (13 Dec 2026, Cam: same rules as the Snapback, 200-600 tris).
Cotton canvas bucket hat: a crown cast onto the head (rays from the middle of the skull find the buzz-cut hair or the
skin) that stands a little off it, rises into straight-ish sides and a flattened top; a sloped brim all the way round,
two layers with a rolled outer edge; a dark sweatband inside. The band sits just above the brows in front, over the
ear tops at the sides and low on the nape, like the Beanie. Weighted 100% to the head bone.
Materials: bucket (crown and brim top, canvas texture the page tints with the hat colour), bucket_under (brim
underside, a darker shade), bucket_band (sweatband, dark grey).
Usage: python3 -I build_bucket.py <models dir> <out.blend> <texture.png>"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT, TEX = sys.argv[1:4]
NAME = 'Hat_bucket'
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
    if h[0]: return (h[0] - C).length + .006
    h = TH.ray_cast(C + d * .4, -d, .5)
    return (h[0] - C).length + .008 if h[0] else .12
def bandz(az):
    a = math.radians(az); return 1.668 + .042 * math.cos(a) + .012 * math.cos(2 * a)
def el_at(az, z):
    lo, hi = -40.0, 85.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > z: hi = m
        else: lo = m
    return (lo + hi) / 2
N = 20; AZ = [k * 360 / N for k in range(N)]
def smooth(row, n=3, keep=.002):
    R = [math.hypot(p.x - C.x, p.y - C.y) for p in row]; Z = [p.z for p in row]; R0 = R[:]
    for _ in range(n):
        R = [R[k] * .5 + (R[k - 1] + R[(k + 1) % N]) * .25 for k in range(N)]
        Z = [Z[k] * .5 + (Z[k - 1] + Z[(k + 1) % N]) * .25 for k in range(N)]
    R = [max(R[k], R0[k] - keep) for k in range(N)]
    return [Vector((C.x + math.sin(math.radians(AZ[k])) * R[k], C.y - math.cos(math.radians(AZ[k])) * R[k], Z[k])) for k in range(N)]
TOPZ = C.z + rfit(0, 90) + .008                      # flattened crown top
TT = [0, .22, .45, .66, .82]
def crown(az, t):
    e0 = el_at(az, bandz(az)); el = e0 + (90 - e0) * t
    p = C + D(az, el) * (rfit(az, el) + .010 + .008 * t)
    return p
CR = [smooth([crown(az, t) for az in AZ]) for t in TT]
for i in range(1, len(TT)):                          # straighter sides: rows keep most of the band's width, top flattened
    for k in range(N):
        p = CR[i][k]; b = CR[0][k]
        h = Vector((p.x - C.x, p.y - C.y, 0)); hb = Vector((b.x - C.x, b.y - C.y, 0))
        w = max(h.length, hb.length * (1 - .20 * TT[i] ** 1.4))
        z = min(p.z, TOPZ - .004 * (1 - TT[i]))
        CR[i][k] = Vector((C.x, C.y, 0)) + h.normalized() * w + Vector((0, 0, z))
cz = TOPZ + .003; tc = sum(CR[-1], Vector()) / N; TOP = Vector((tc.x, tc.y, cz))
# Cam (13 Dec): crown (not the brim) tilted 30 degrees toward the back of the head in side view, and the back of the
# crown 25% shorter (front height kept). Heights over the band are scaled per side, then the crown is turned about
# each column's own band point (so the brim and band stay where they are); any point that would end up inside the head or hair is pushed back out.
TILT = math.radians(30); PIV = sum(CR[0], Vector()) / N
def hscale(az): return 1 - .25 * (1 - math.cos(math.radians(az))) / 2
def tilt(p, base_z, sc, piv=None):
    piv = piv or PIV
    q = Vector((p.x, p.y, base_z + (p.z - base_z) * sc)) - piv
    y = q.y * math.cos(TILT) + q.z * math.sin(TILT); z = -q.y * math.sin(TILT) + q.z * math.cos(TILT)
    return piv + Vector((q.x, y, z))
def clear(p, gap=.008):
    d = p - C; az = math.degrees(math.atan2(d.x, -d.y)); el = math.degrees(math.asin(max(-1, min(1, d.z / d.length))))
    r = rfit(az, el) + gap
    return p if d.length >= r else C + d.normalized() * r
for i in range(1, len(TT)):
    CR[i] = [clear(tilt(CR[i][k], CR[0][k].z, hscale(AZ[k]), CR[0][k])) for k in range(N)]
TOP = sum(CR[-1], Vector()) / N + Vector((0, 0, .003))
def inside(p, gap=.010):
    d = p - C; az = math.degrees(math.atan2(d.x, -d.y)); el = math.degrees(math.asin(max(-1, min(1, d.z / d.length))))
    return rfit(az, el) + gap - d.length
def lift_needed():   # how far the top rows must rise so the crown's upper faces clear the head and hair
    need = 0
    rows = CR[-2:] 
    for k in range(N):
        k2 = (k + 1) % N
        for a in (0, .5, 1):
            for b in (.25, .5, .75, 1):
                pr = rows[0][k].lerp(rows[0][k2], a).lerp(rows[1][k].lerp(rows[1][k2], a), b)
                need = max(need, inside(pr))
                pt = rows[1][k].lerp(rows[1][k2], a).lerp(TOP, b)
                need = max(need, inside(pt))
    return need
for _ in range(12):
    n = lift_needed()
    if n <= 0: break
    for i in range(2, len(TT)):
        w = (TT[i] - TT[1]) / (TT[-1] - TT[1])
        CR[i] = [p + Vector((0, 0, (n + .002) * w)) for p in CR[i]]
    TOP = TOP + Vector((0, 0, n + .002))
# Cam (13 Dec, 04:13): in side view, lower the top back corner by 25%, so the back side is shorter. The drop is 25% of
# the back's height over the band, full at the back and fading to nothing at the front; the top follows the rows.
HB = CR[-1][N // 2].z - CR[0][N // 2].z
for i in range(1, len(TT)):
    w = TT[i] / TT[-1]
    CR[i] = [p - Vector((0, 0, .25 * HB * w * (1 - math.cos(math.radians(AZ[k]))) / 2)) for k, p in enumerate(CR[i])]
TOP = sum(CR[-1], Vector()) / N + Vector((0, 0, .003))
print('BACK', round(HB * 1000), 'mm ->', round((CR[-1][N // 2].z - CR[0][N // 2].z) * 1000), 'mm; FRONT', round((CR[-1][0].z - CR[0][0].z) * 1000), 'mm')
# The lower back makes the flat top dip onto the head, so the top gets an inner ring (half way in) that rises,
# point by point, just enough to clear the head and hair: a soft dome, with the rim and the back corner left low.
IR = [CR[-1][k].lerp(TOP, .5) for k in range(N)]
def dome_check():
    worst = 0; per = [0.] * N; ptop = 0.
    for k in range(N):
        k2 = (k + 1) % N
        for a in (0, .5, 1):
            for b in (.25, .5, .75, 1):
                q = CR[-1][k].lerp(CR[-1][k2], a).lerp(IR[k].lerp(IR[k2], a), b); n = inside(q)
                if n > 0: per[k] = max(per[k], n * b); per[k2] = max(per[k2], n * b * a)
                q = IR[k].lerp(IR[k2], a).lerp(TOP, b); n = inside(q)
                if n > 0: ptop = max(ptop, n * b); per[k] = max(per[k], n * (1 - b)); per[k2] = max(per[k2], n * (1 - b) * a)
                worst = max(worst, n)
    return worst, per, ptop
for _ in range(40):
    worst, per, ptop = dome_check()
    if worst <= 0: break
    IR = [p + Vector((0, 0, per[k] + .001)) for k, p in enumerate(IR)]
    TOP = TOP + Vector((0, 0, ptop + .001))
print('DOME left', round(dome_check()[0] * 1000, 1), 'mm')
# brim: from the band, sloping down 28 degrees, 55 mm wide at the sides and front, a little wider at the back
B0 = CR[0]
def brimpt(k, f, dz=0.):
    b = B0[k]; h = Vector((b.x - C.x, b.y - C.y, 0)).normalized(); W = .056 + .006 * max(0, math.cos(math.radians(AZ[k] - 180)))
    s = f * W; ang = 22 + BACKANG * (1 - math.cos(math.radians(AZ[k]))) / 2   # Cam: back of the brim angled down like the front
    drop = s * math.tan(math.radians(ang)) * (1 + .2 * f)   # curves down toward the edge
    return b + h * s - Vector((0, 0, drop - dz))
BACKANG = float(os.environ.get('BACKANG', 20))
TH2 = .004
BT = [B0, [brimpt(k, .5) for k in range(N)], [brimpt(k, 1.) for k in range(N)]]
BB = [[p - Vector((0, 0, TH2)) for p in row] for row in BT]
BB[0] = [p + Vector((0, 0, 0)) for p in [brimpt(k, .0, -TH2) for k in range(N)]]
EDGE = [brimpt(k, 1.04, -TH2 / 2) for k in range(N)]  # rolled edge
SB = [b - Vector((b.x - C.x, b.y - C.y, 0)).normalized() * .009 + Vector((0, 0, .007)) for b in B0]   # sweatband top
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); mt = bm.faces.layers.int.new('m')
def V(row): return [bm.verts.new(p) for p in row]
def face(vs, uvs, m=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[mt] = m; return f
def strip(r0, r1, v0, v1, m=0, u0=0., u1=1.):
    for k in range(N):
        k2 = (k + 1) % N; a = u0 + (u1 - u0) * k / N; b = u0 + (u1 - u0) * (k + 1) / N
        face([r0[k], r0[k2], r1[k2], r1[k]], [(a, v0), (b, v0), (b, v1), (a, v1)], m)
vC = [V(r) for r in CR]
# atlas (v up): crown sides v .46-.88, top .88-1, brim top v .22-.44 (inner .44 -> edge .22), edge .20-.22,
# brim underside v 0-.18 (bucket_under), sweatband .44-.46 (bucket_band)
VC = [.46 + .42 * t / TT[-1] for t in TT]
for i in range(len(TT) - 1): strip(vC[i], vC[i + 1], VC[i], VC[i + 1])
vI = V(IR); strip(vC[-1], vI, .88, .94)
vt = bm.verts.new(TOP)
for k in range(N):
    k2 = (k + 1) % N; face([vI[k], vI[k2], vt], [(k / N, .94), ((k + 1) / N, .94), ((k + .5) / N, 1.)])
vBT = [vC[0]] + [V(r) for r in BT[1:]]; vBB = [V(r) for r in BB]; vE = V(EDGE); vSB = V(SB)
strip(vBT[1], vBT[0], .33, .44); strip(vBT[2], vBT[1], .22, .33)
strip(vE, vBT[2], .20, .22); strip(vBB[2], vE, .18, .20, 1)
strip(vBB[1], vBB[2], .09, .18, 1); strip(vBB[0], vBB[1], 0, .09, 1)
strip(vSB, vBB[0], .44, .46, 2)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    c = f.calc_center_median()
    if f[mt] == 0 and c.z > bandz(0) - .001 and (c - C).dot(f.normal) < 0: f.normal_flip()
    if f[mt] == 1 and f.normal.z > 0: f.normal_flip()
me = bpy.data.meshes.new(NAME); fm = [f[mt] for f in bm.faces]; bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
for nm, rough in (('bucket', .9), ('bucket_under', .9), ('bucket_band', .95)):
    mat = bpy.data.materials.get(nm) or bpy.data.materials.new(nm); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough
    mat.use_backface_culling = False; me.materials.append(mat)
for p, m in zip(me.polygons, fm): p.material_index = m; p.use_smooth = True
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRIS', sum(len(p.vertices) - 2 for p in me.polygons), 'VERTS', len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
