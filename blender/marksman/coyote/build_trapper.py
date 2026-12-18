"""Coyote fur trapper ("bomber") cap, level-40 Marksmanship head (17 Dec 2026; preview). Cam's reference photo: a coyote fur
trapper with the front flap turned up, long ear flaps and a back flap, a darker fur lining and leather ties. Built by Claude
from that photo (the cap shape and fur are Claude's own build; no other reference).
Made like the thrift Beanie: the crown is cast onto the head (rays from the middle of the skull find the buzz hair or the
skin) and stands off it by the fur's depth. A front brim turns up from the band; one skirt runs from ear to ear round the
back and hangs over the ears and nape (longest over the ears, rounded at the front corners), with an outer fur face, a
lining face and a bottom edge; tufted edges. Two leather ties hang from the ear flaps.
  VAR A: all coyote fur, flaps down.   VAR B: tawny leather crown (as jacket B) with the fur brim and flaps, flaps down.
  VAR C: all fur, flaps turned up against the crown and tied over the top.
N = columns round the head (16 | 12 | 10). Weighted 100% to the head bone. Materials: trap_fur (outer fur / leather crown),
trap_in (lining), both on one texture (tex_trapper.py).
Atlas (v up): crown v .52-1, brim + flap outer v .22-.50, lining v .09-.20, ties v 0-.07.
Usage: python3 -I build_trapper.py <models dir> <out.blend> <texture.png>   env VAR, N"""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MD, OUT, TEX = sys.argv[-3:]
VAR = os.environ.get('VAR', 'A'); N = int(os.environ.get('N', 16)); UP = VAR == 'C'
NAME = 'Hat_trapper'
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
def hrad(az, z):   # how far the head (ears, jaw, neck) reaches out from the axis at height z, along az
    a = math.radians(az); dv = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((C.x, C.y, z))
    h = TH.ray_cast(o + dv * .3, -dv, .3); return (h[0] - o).length if h[0] else 0
def bandz(az):
    a = math.radians(az); return 1.640 + .045 * math.cos(a) + .012 * math.cos(2 * a)
def el_at(az, z):
    lo, hi = -40.0, 85.0
    for _ in range(30):
        m = (lo + hi) / 2; p = C + D(az, m) * rfit(az, m)
        if p.z > z: hi = m
        else: lo = m
    return (lo + hi) / 2
def onhead(az, z, out):
    el = el_at(az, z); return C + D(az, el) * (rfit(az, el) + out)
AZ = [k * 360 / N for k in range(N)]
FUR = .022
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); mt = bm.faces.layers.int.new('m')
def face(vs, uvs, m=0):
    f = bm.faces.new(vs)
    for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
    f[mt] = m; return f
def grid(rows, us, vs, m=0, closed=False):   # rows[i][k] points; quads between rows; us per column, vs per row
    V = [[bm.verts.new(p) for p in r] for r in rows]; n = len(rows[0])
    for i in range(len(rows) - 1):
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n; u0 = us[k]; u1 = us[k + 1] if k + 1 < len(us) else 1.
            face([V[i][k], V[i][k2], V[i + 1][k2], V[i + 1][k]], [(u0, vs[i]), (u1, vs[i]), (u1, vs[i + 1]), (u0, vs[i + 1])], m)
    return V
# ---- crown (fur stands off the head; fuller toward the top)
TS = [0, .3, .6, .85] if N >= 12 else [0, .4, .8]
def crown(az, t):
    e0 = el_at(az, bandz(az) + .004); el = e0 + (90 - e0) * t
    return C + D(az, el) * (rfit(az, el) + FUR + .010 * math.sin(t * math.pi))
rows = [[crown(az, t) for az in AZ] for t in TS]
us = [k / N for k in range(N)] + [1.]
CR = grid(rows, us, [.52 + .46 * t for t in TS], 0, True)
top = bm.verts.new(sum(rows[-1], Vector()) / N + Vector((0, 0, .004)))
for k in range(N):
    k2 = (k + 1) % N; face([CR[-1][k], CR[-1][k2], top], [(k / N, .52 + .46 * TS[-1]), ((k + 1) / N, .52 + .46 * TS[-1]), ((k + .5) / N, 1.)])
def cols(a0, a1):
    m = max(2, round((a1 - a0) / (360 / N))) + 1; return [a0 + (a1 - a0) * i / (m - 1) for i in range(m)]
def tuft(i, amt): return amt * (1 if i % 2 else -.6)
# ---- front brim, turned up: from the band, rising 6.5 cm and leaning a little forward
BA = cols(-58, 58)
def brim(az, h, out): return onhead(az, bandz(az) + h * (.45 + .55 * min(1, (58 - abs(az)) / 22)), out)   # lower at the ends: no horns
bo = [[brim(az, 0, FUR + .004) for az in BA], [brim(az, .040, FUR + .016) for az in BA],
      [brim(az, .066, FUR + .022) + Vector((0, 0, tuft(i, .004) if 0 < i < len(BA) - 1 else 0)) for i, az in enumerate(BA)]]
bi = [[brim(az, .062, FUR + .008) for az in BA], [brim(az, .010, FUR - .004) for az in BA]]
bu = [i / (len(BA) - 1) * .4 for i in range(len(BA))]
grid(bo, bu, [.22, .40, .50], 0)                                   # outer fur, standing up
grid([bo[-1], bi[0]], bu, [.20, .14], 1)                           # rolled top: lining shows
grid(bi, bu, [.14, .09], 1)                                         # lining face toward the crown
# ---- skirt: ear flaps and back flap in one piece (az 62..298 round the back)
SA = cols(62, 298)
def L(az):
    a = math.radians(az); l = .072 + .055 * math.sin(a) ** 2       # longest over the ears
    end = min(az - 62, 298 - az); return l * (.55 + .45 * min(1, end / 30))   # rounded front corners
def skirt(az, s, out):
    """a point s metres down the flap from the band (flaps down), or folded up over the crown (VAR C)"""
    z0 = bandz(az); a = math.radians(az); dv = Vector((math.sin(a), -math.cos(a), 0))
    if UP: return onhead(az, z0 + s * .85, FUR + .016 + out)
    p0 = onhead(az, z0, FUR + out); r0 = Vector((p0.x - C.x, p0.y - C.y, 0)).length
    z = z0 - s; r = max(r0 + .35 * s, hrad(az, z) + FUR * .8 + out)
    return Vector((C.x, C.y, z)) + dv * r
SF = [0, .5, 1.]
so = [[skirt(az, L(az) * f, .004) for az in SA] for f in SF]
so[-1] = [p + Vector((0, 0, (1 if not UP else -1) * tuft(i, -.005))) for i, p in enumerate(so[-1])]
si = [[skirt(az, L(az) * f, -.008) for az in SA] for f in reversed(SF)]
su = [.4 + i / (len(SA) - 1) * .6 for i in range(len(SA))]
O = grid(so, su, [.50, .36, .22], 0)
grid([so[-1], si[0]], su, [.20, .17], 1)
grid(si, su, [.17, .13, .09], 1)
# front edges of the ear flaps
for k in (0, len(SA) - 1):
    a = [skirt(SA[k], L(SA[k]) * f, .004) for f in SF]; b = [skirt(SA[k], L(SA[k]) * f, -.008) for f in SF]
    va = [bm.verts.new(p) for p in a]; vb = [bm.verts.new(p) for p in b]
    for i in range(2): face([va[i], va[i + 1], vb[i + 1], vb[i]], [(.98, .5), (.98, .22), (1, .22), (1, .5)], 0)
# ---- leather ties
def ribbon(pts, w, normal_side):
    vs = []
    for p, q in zip(pts, pts[1:] + [pts[-1] + (pts[-1] - pts[-2])]):
        t = (q - p).normalized(); s = t.cross(normal_side).normalized() * w / 2
        vs.append((bm.verts.new(p - s), bm.verts.new(p + s)))
    for i in range(len(vs) - 1):
        v0 = i / (len(vs) - 1) * .07; v1 = (i + 1) / (len(vs) - 1) * .07
        face([vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]], [(0, v0), (.15, v0), (.15, v1), (0, v1)], 0)
if not UP:
    for az in (90, 270):
        p = skirt(az, L(az) * .92, .0); x = 1 if az == 90 else -1
        ribbon([p, p + Vector((0, -.012, -.06)), p + Vector((-x * .004, -.006, -.13))], .012, Vector((x, 0, 0)))
else:   # tied over the crown: one strap from flap to flap across the top
    pts = []
    for i in range(7):
        az, t = (90, 1 - i / 3) if i <= 3 else (270, (i - 3) / 3)
        e0 = el_at(az, bandz(az) + L(az) * .85); el = e0 + (90 - e0) * (1 - t) if i != 3 else 90
        pts.append(C + D(az, el) * (rfit(az, el) + FUR + .012))   # lies on the fur
    ribbon(pts, .013, Vector((0, 1, 0)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new(NAME); fm = [f[mt] for f in bm.faces]; bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new(NAME, me); bpy.context.scene.collection.objects.link(ob)
img = bpy.data.images.load(TEX); img.pack()
for nm in ('trap_fur', 'trap_in'):
    mat = bpy.data.materials.new(nm); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 1.0
    mat.use_backface_culling = False; me.materials.append(mat)
for p, m in zip(me.polygons, fm): p.material_index = m; p.use_smooth = True
g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
ob.parent = RIG; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = RIG
for o in d.objects:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
print('TRAPPER', VAR, N, 'tris', sum(len(p.vertices) - 2 for p in me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
