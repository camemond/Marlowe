"""Preview renders of the storyline NPCs on the new 3D body and clothes (13 Dec 2026, not approved yet).
Builds the same body the game uses (rigged base + story parts + the six thrift pants), then for each NPC in npcs.json
shows its top, pants, hair and beard, sets its colours (textured cloth is tinted like the 3D page does) and, for the
heavy body, moves every body/clothing vertex by Manny's belly field (blender/story/fatten.py; head, shoes, hair kept).
Usage: python3 -I render_npcs.py <models dir> <npcs.json> <outdir> [keys,comma,separated]"""
import bpy, math, sys, os, json
from mathutils import Vector as V
MD, SPEC, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
NPC = json.load(open(SPEC)); NPC.pop('_note', None)
ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else list(NPC)
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend')
RIG = bpy.data.objects['Marlowe_rig']
for o in list(bpy.data.objects):
    if o.type == 'MESH' and (o.name in ('Head', 'Face', 'Bottom_jeans') or o.name.startswith(('Hair_', 'Beard_'))): bpy.data.objects.remove(o)
    elif o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def grab(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (s, d):
        d.objects = [n for n in (names or s.objects) if n != 'Marlowe_rig']
    out = []
    for o in d.objects:
        if o is None or o.type != 'MESH': continue
        bpy.context.scene.collection.objects.link(o); o.parent = RIG; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = RIG
        out.append(o)
    return out
grab(MD + '/Marlowe player story parts.blend', None)
bpy.data.objects['Bottom_jeans'].name = 'Bottom_jeans_old'
for f, n in (('thrift pants', 'Bottom_jeans'), ('thrift ripped jeans', 'Bottom_ripped'), ('thrift cargo pants', 'Bottom_cargo'),
             ('thrift track pants', 'Bottom_track'), ('thrift chinos', 'Bottom_chinos'), ('thrift shorts', 'Bottom_shorts')):
    grab(MD + '/Marlowe player %s.blend' % f, [n])
bpy.data.objects.remove(bpy.data.objects['Bottom_jeans_old'])
# Hawaiian shirt (13 Dec, Manny; not approved yet): models/Marlowe player hawaiian.blend from hawaii/
if os.path.exists(MD + '/Marlowe player hawaiian.blend'): grab(MD + '/Marlowe player hawaiian.blend', ['Top_hawaii', 'Skin_hawaii'])
# hats (13 Dec): cut only the hair the hat touches, hair-coloured scalp patch, like export3d.py
HATF = {'snap': ('thrift snapback', 'Hat_snap', True), 'beanie': ('thrift beanie', 'Hat_beanie', False),
        'bucket': ('thrift bucket', 'Hat_bucket', False), 'mail': ('mail cap', 'Hat_mail', True)}
NEED = {NPC[k].get('hat') for k in ONLY} - {None}
if NEED:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'thrift_hats', 'cap_hair.py')).read())
    from mathutils.bvhtree import BVHTree as _BVH
    _hd = bpy.data.objects['Head']
    THD = _BVH.FromPolygons([v.co.copy() for v in _hd.data.vertices], [list(p.vertices) for p in _hd.data.polygons])
    for hk in NEED:
        f, hn, bill = HATF[hk]; h = grab(MD + '/Marlowe player %s.blend' % f, [hn])[0]
        T = hat_bvh(h, False, bill)
        for o in [o for o in bpy.data.objects if o.name.startswith('Hair_')]:
            cut_key(o, T, THD, hn)
            sp = scalp_patch(_hd, removed_points(o, hn), THD, 'Scalp_' + hn[4:] + '_' + o.name[5:])
            if sp:
                sp.parent = RIG; sp.modifiers.new('Armature', 'ARMATURE').object = RIG
                if 'hair' in bpy.data.materials: sp.data.materials[0] = bpy.data.materials['hair']
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
MESH = [o for o in bpy.data.objects if o.type == 'MESH']
# ---- heavy body: Manny's belly field (fatten.py), as a reversible vertex move
def g(d2, s): return math.exp(-d2 / (2 * s * s))
def cl(x, a=0, b=1): return max(a, min(b, x))
def sm(x): x = cl(x); return x * x * (3 - 2 * x)
def body(co):
    x, y, z = co; k = g(x * x * .5 + (z - 1.08) ** 2, .14) * (1 - sm((abs(x) - .26) / .06))
    if y < .03: y -= .1 * k * cl((.03 - y) / .12)
    x *= 1 + .16 * k; y *= 1 + .06 * k
    return V((x, y, z))
FAT = [o for o in MESH if o.name not in ('Head', 'Face', 'Shoes') and not o.name.startswith(('Hair_', 'Beard_'))]
ORIG = {o.name: [v.co.copy() for v in o.data.vertices] for o in FAT}
def heavy(on):
    for o in FAT:
        for v, c in zip(o.data.vertices, ORIG[o.name]): v.co = body(c) if on else c
        o.data.update()
# ---- colours (sRGB hex -> linear), tints for textured cloth
def lin(h, f=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 * f for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)
def mix(a, b, t):
    a = a.lstrip('#'); b = b.lstrip('#')
    return '#' + ''.join('%02x' % round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4))
def shc(a, f): a = a.lstrip('#'); return '#' + ''.join('%02x' % min(255, round(int(a[i:i + 2], 16) * f)) for i in (0, 2, 4))
TINT = {}
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bs = nt.nodes.get('Principled BSDF')
    if not bs: continue
    tx = [x for x in nt.nodes if x.type == 'TEX_IMAGE']
    if bs.inputs['Base Color'].is_linked and tx and m.name.split('.')[0] not in ('gtee_print', 'hawaii', 'hawaii_collar'):
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        nt.links.new(tx[0].outputs['Color'], mx.inputs['A']); nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
        TINT[m.name] = mx.inputs['B']
def setcol(C):
    for m in bpy.data.materials:
        n = m.name.split('.')[0]
        if n not in C or not m.use_nodes: continue
        bs = m.node_tree.nodes.get('Principled BSDF')
        if not bs: continue
        if m.name in TINT: TINT[m.name].default_value = lin(C[n])
        elif not bs.inputs['Base Color'].is_linked: bs.inputs['Base Color'].default_value = lin(C[n])
def colours(L):
    top, t2, leg, sk, sh = L['topC'], L.get('top2') or shc(L['topC'], .7), L['legC'], L['skin'], L['shoe']
    h = L.get('hairC') or '#2a2a2a'; b = L.get('beardC') or h
    return {'skin': sk, 'lip': mix(sk, '#2e1814', .7), 'hair': h, 'brow': shc(h, .68), 'beard': mix(b, shc(b, .55), .35), 'beard_stubble': mix(sk, b, .42),
            'shoe': sh, 'laces': shc(sh, .86), 'sole': '#8e8a84' if sh == '#e8e4dc' else shc(sh, .6),
            'jeans': leg, 'jeans_seam': shc(leg, .82), 'ripped': leg, 'rip_fray': mix(leg, '#e8e2d6', .8), 'cargo_twill': leg, 'trackp_poly': leg,
            'trackp_stripe': mix(leg, '#f2efe8', .85), 'chino_twill': leg, 'shorts_canvas': leg,
            'tee': top, 'tee_rib': shc(top, .84), 'flannel': top, 'flannel_band': shc(top, .88), 'flannel_button': '#e8e0c8',
            'shirt': top, 'shirt_button': shc(top, .75), 'bomber': top, 'bomber_rib': t2, 'leather': top, 'hoodie': top, 'hoodie_rib': shc(top, .84),
            'track': top, 'track_trim': t2, 'track_zip': '#c8c4bc', 'varsity': top, 'varsity_sleeve': t2, 'varsity_rib': t2,
            'puffer': top, 'puffer_band': shc(top, .6), 'puffer_zip': '#151518', 'denim': top, 'denim_trim': shc(top, .72), 'denim_stitch': shc(top, 1.25),
            'undershirt': L.get('under') or '#e8e4dc', **hatcol(L.get('hatC') or '#a8282a')}
def hatcol(c):
    return {'cap_crown': c, 'cap_under': shc(c, .72), 'cap_strap': shc(c, .6), 'cap_band': '#2a2a2a', 'beanie_knit': c, 'beanie_in': shc(c, .7),
            'bucket': c, 'bucket_under': shc(c, .8), 'bucket_band': '#2a2a2a', 'mcap_crown': c, 'mcap_under': shc(c, .72), 'mcap_strap': shc(c, .6),
            'mcap_band': '#2a2a2a', 'mcap_slide': '#b8902e', 'mcap_patch': '#e6dcc0'}
def show(L):
    want = {'Head', 'Face', 'Hands', 'Shoes', 'Top_' + L['top'], 'Skin_' + L['top'],
            {'jeans': 'Bottom_jeans', 'ripped': 'Bottom_ripped', 'cargo': 'Bottom_cargo', 'trackp': 'Bottom_track', 'chinos': 'Bottom_chinos', 'shorts': 'Bottom_shorts'}[L['legs']]}
    if L.get('hair'): want.add('Hair_' + L['hair'])
    if L.get('beard'): want.add('Beard_' + L['beard'])
    hn = HATF[L['hat']][1] if L.get('hat') else None
    if hn:
        want.add(hn)
        if L.get('hair') and ('Scalp_' + hn[4:] + '_' + L['hair']) in bpy.data.objects: want.add('Scalp_' + hn[4:] + '_' + L['hair'])
    for o in MESH:
        if o.name.startswith('Hair_') and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value = 1.0 if kb.name == hn else 0.0
    for o in MESH: o.hide_render = o.name not in want
    missing = want - {o.name for o in MESH}
    assert not missing, missing
# ---- pose, lights, camera
act = bpy.data.actions['Relaxed']; RIG.animation_data_create(); RIG.animation_data.action = act
try: RIG.animation_data.action_slot = act.slots[0]
except Exception: pass
sc = bpy.context.scene; sc.frame_set(1)
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 3.2; s.rotation_euler = (math.radians(50), 0, math.radians(25))
bpy.ops.object.light_add(type='SUN'); s = bpy.context.object; s.data.energy = 1.2; s.rotation_euler = (math.radians(60), 0, math.radians(200))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .21, .24, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; m = bpy.data.materials.new('fl'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.06, .06, .07, 1); fl.data.materials.append(m)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 40)); sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Standard'
cam.ortho_scale = float(os.environ.get('OS', 2.05)); sc.render.resolution_x = 520; sc.render.resolution_y = 1000
ANGS = [int(a) for a in os.environ.get('ANGS', '0,35,180').split(',')]
for key in ONLY:
    L = NPC[key]; show(L); setcol(colours(L)); heavy(bool(L.get('heavy')))
    for o in MESH:
        if o.name in os.environ.get('HIDE', '').split(','): o.hide_render = True  # e.g. HIDE=Top_hawaii to see the body under it
    for k, ang in enumerate(ANGS):
        r = math.radians(ang - 90); dd = 6; el = math.radians(84)
        co.location = (dd * math.cos(r), dd * math.sin(r), float(os.environ.get('CZ', .95)) + dd * math.cos(el)); co.rotation_euler = (el, 0, r + math.pi / 2)
        sc.render.filepath = os.path.join(OUT, '%s_%d.png' % (key, k)); bpy.ops.render.render(write_still=True)
    heavy(False)
    print('rendered', key, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'npc_preview.blend'))
print('done')
