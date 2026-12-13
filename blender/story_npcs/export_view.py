"""glb for the storyline NPC viewer (13 Dec 2026): the game's body (rigged base + story parts + the six thrift pants) with a
'Heavy' shape key (Manny's belly field from blender/story/fatten.py) on every body and clothing mesh, and Relaxed/Walk/Jog.
The viewer shows and colours parts per NPC from npcs.json, the way the 3D page does for the player.
Usage: python3 -I export_view.py <models dir> <out.glb>"""
import bpy, math, sys, os
from mathutils import Vector as V
MD, OUT = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and (o.name in ('Head', 'Face', 'Bottom_jeans', 'Top_hoodie') or o.name.startswith(('Hair_', 'Beard_'))): bpy.data.objects.remove(o)
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def grab(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (s, d):
        d.objects = [n for n in (names or s.objects) if n != 'Marlowe_rig']
    for o in d.objects:
        if o is None or o.type != 'MESH': continue
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
        for i, m in enumerate(o.data.materials):
            if m and '.' in m.name and m.name.split('.')[0] in bpy.data.materials and m.name.split('.')[0] != 'jeans':
                o.data.materials[i] = bpy.data.materials[m.name.split('.')[0]]
grab(MD + '/Marlowe player story parts.blend', None)
bpy.data.objects['Bottom_jeans'].name = 'Bottom_jeans_old'
for f, n in (('thrift pants', 'Bottom_jeans'), ('thrift ripped jeans', 'Bottom_ripped'), ('thrift cargo pants', 'Bottom_cargo'),
             ('thrift track pants', 'Bottom_track'), ('thrift chinos', 'Bottom_chinos'), ('thrift shorts', 'Bottom_shorts')):
    grab(MD + '/Marlowe player %s.blend' % f, [n])
old = bpy.data.objects['Bottom_jeans_old']; bpy.data.objects.remove(old)
if os.path.exists(MD + '/Marlowe player hawaiian.blend'): grab(MD + '/Marlowe player hawaiian.blend', ['Top_hawaii', 'Skin_hawaii'])  # Manny (13 Dec, not approved yet)
for m in bpy.data.materials:
    if m.name.startswith('jeans.'):  # the new Jeans' own textured material
        if 'jeans' in bpy.data.materials: bpy.data.materials['jeans'].name = 'jeans_old'
        m.name = 'jeans'
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
# hats (13 Dec): HATS env lists the hats to add (snap, beanie, bucket, mail); each Hair_* gets a shape key named after the hat and a
# Scalp_<hat>_<cut> patch, as in export3d.py
HATF = {'snap': ('thrift snapback', 'Hat_snap', True), 'beanie': ('thrift beanie', 'Hat_beanie', False),
        'bucket': ('thrift bucket', 'Hat_bucket', False), 'mail': ('mail cap', 'Hat_mail', True)}
if os.environ.get('HATS'):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thrift_hats', 'cap_hair.py')).read())
    from mathutils.bvhtree import BVHTree as _BVH
    _hd = bpy.data.objects['Head']
    THD = _BVH.FromPolygons([v.co.copy() for v in _hd.data.vertices], [list(p.vertices) for p in _hd.data.polygons])
    for hk in os.environ['HATS'].split(','):
        f, hn, bill = HATF[hk]; grab(MD + '/Marlowe player %s.blend' % f, [hn]); h = bpy.data.objects[hn]
        T = hat_bvh(h, False, bill)
        for o in [o for o in bpy.data.objects if o.name.startswith('Hair_')]:
            cut_key(o, T, THD, hn)
            sp = scalp_patch(_hd, removed_points(o, hn), THD, 'Scalp_' + hn[4:] + '_' + o.name[5:])
            if sp:
                sp.parent = RIG; sp.modifiers.new('Armature', 'ARMATURE').object = RIG
                if 'hair' in bpy.data.materials: sp.data.materials[0] = bpy.data.materials['hair']
    for o in list(bpy.data.objects):
        if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
def g(d2, s): return math.exp(-d2 / (2 * s * s))
def cl(x, a=0, b=1): return max(a, min(b, x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)
def body(co):
    x, y, z = co; k = g(x * x * .5 + (z - 1.08) ** 2, .14) * (1 - sm((abs(x) - .26) / .06))
    if y < .03: y -= .1 * k * cl((.03 - y) / .12)
    x *= 1 + .16 * k; y *= 1 + .06 * k
    return V((x, y, z))
MESH = [o for o in bpy.data.objects if o.type == 'MESH']
import os
if os.environ.get('KEEP'):  # only the parts the NPCs use, to keep the viewer small
    KEEP = set(os.environ['KEEP'].split(','))
    for o in list(MESH):
        if o.name not in KEEP and o.name not in ('Head', 'Face', 'Hands', 'Shoes'): MESH.remove(o); bpy.data.objects.remove(o)
for o in MESH:
    if o.name in ('Head', 'Face', 'Shoes') or o.name.startswith(('Hair_', 'Beard_', 'Hat_', 'Scalp_')): continue
    if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    k = o.shape_key_add(name='Heavy', from_mix=False)
    for p in k.data: p.co = body(p.co)
RIG.animation_data_create(); RIG.animation_data.action = None
for tr in list(RIG.animation_data.nla_tracks): RIG.animation_data.nla_tracks.remove(tr)
with bpy.data.libraries.load(MD + '/Marlowe player animations.blend', link=False) as (s, d2):
    d2.actions = [a for a in ('Jog', 'Walk') if a not in bpy.data.actions]
for n in ('Relaxed', 'Walk', 'Jog'):
    a = bpy.data.actions[n]; tr = RIG.animation_data.nla_tracks.new(); tr.name = n; tr.strips.new(n, 1, a)
for o in bpy.data.objects: o.select_set(False)
for o in MESH + [RIG]: o.hide_set(False); o.hide_render = False; o.select_set(True)
bpy.context.view_layer.objects.active = RIG
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_morph=True)
print('ok', [o.name for o in MESH])
