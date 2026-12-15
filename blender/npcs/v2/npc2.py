"""Yard boss, his rail yard crew (scrappers) and the camp scrappers on the new base clothing and body (15 Dec 2026, Cam:
"Redesign yardboss and his workers and the scrappers using our new clothing and body templates. Retain their unique features.
... keep triangles on each clothes piece under 800 triangles"). Preview builds, not in the game yet.
Body: the story parts Head (approved face + skin body) with the worn top's Fit_<top> key baked in and the body faces the top always
covers deleted (an NPC never takes his top off, so nothing can poke through it). Hands = the slim joined hands. Pants = the new
thrift jeans / cargo (tinted copies of their textures). Tops = reduce_top.py copies of the approved bases under 800 tris.
python3 -I npc2.py <models dir> <key: vet|scrap|cscrap> <reduced top blend> <out blend> <work dir for textures>"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
MD, KEY, TOPB, OUT, WD = A[:5]
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
def srgb(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def lin(h): return tuple(c ** 2.2 for c in srgb(h)) + (1,)
def shadeh(h, f): return '#%02x%02x%02x' % tuple(max(0, min(255, int(c * 255 * f))) for c in srgb(h))
LOOKS = {
 # the yard boss: dark olive canvas work jacket with a near-black collar, dark jeans, black boots, buzz cut, full beard, the scar
 # down through his left brow, and he stands 1.12 times as big as the rest
 'vet': dict(name='Yard boss', fit='Fit_collared', pants=('thrift pants', 'Bottom_jeans', 'thrift_jeans.png', '#22242a'),
   hair='Hair_buzz', beard='Beard_full', scars=True, scale=1.12,
   top=dict(canvas='#2e3a2e', collar='#1c1a16', zip_tape='#283228', zip_metal='#6a6e72'),
   cols={'skin': '#a87a56', 'hair': '#2a2420', 'beard': '#2c2622', 'brow': '#2a2420', 'shoe': '#1e1a16', 'sole': '#121010', 'laces': '#2a2420'}),
 # rail yard scrapper (the yard boss's crew): orange hoodie with a hi-vis band round the chest, tan work gloves, slate jeans,
 # brown boots, textured crop and stubble
 'scrap': dict(name='Scrapper', fit='Fit_hooded', pants=('thrift pants', 'Bottom_jeans', 'thrift_jeans.png', '#3a4250'),
   hair='Hair_crop', beard='Beard_stubble', gloves='#b08a58', scale=1.0, stripe=True,
   top=dict(hoodie='#c06a1e'),
   cols={'skin': '#b8865e', 'hair': '#5a4a3a', 'beard_stubble': '#7a5e44', 'brow': '#4a3a2a', 'shoe': '#5a4430', 'sole': '#2a221a', 'laces': '#3a2e22'}),
 # camp scrapper (the end of Old Sable Road, "out here a long time"): faded burnt-orange hoodie, navy cargo pants, a long-grown
 # full beard and a rag wrap pulled up over the face, bare hands, worn dark boots
 'cscrap': dict(name='Camp scrapper', fit='Fit_hooded', pants=('thrift cargo pants', 'Bottom_cargo', 'thrift_cargo.png', '#2e3440'),
   hair='Hair_crop', beard='Beard_full', gaiter='#6a5a48', scale=1.0,
   top=dict(hoodie='#a8561a'),
   cols={'skin': '#b8865e', 'hair': '#3a2e22', 'beard': '#3a2e22', 'brow': '#3a2e22', 'shoe': '#2a221a', 'sole': '#16120e', 'laces': '#2a221a'}),
  # street punk: a kid in a dirty maroon hoodie with the hood up (the hoodie's lying hood dropped, Hood_up from punk/build_hoodup.py,
  # env HOODUP), dark jeans, off-white sneakers, buzz cut, no beard
 'punk': dict(name='Street punk', fit='Fit_hooded', pants=('thrift pants', 'Bottom_jeans', 'thrift_jeans.png', '#2a2a30'),
   hair='Hair_buzz', scale=1.0, top=dict(hoodie='#7a2626'),
   cols={'skin': '#c99a76', 'hair': '#1a1a1a', 'brow': '#1a1a1a', 'shoe': '#b8b2a6', 'sole': '#3a3632', 'laces': '#8a847a'}),
  # the camp brute ("Scrapper in a gas mask"): dark red coveralls (the zip work jacket over double-knee work pants, both in the
  # coverall red), black gloves and boots, a black gas mask with grey lenses and a filter canister, a red crowbar; 1.3 times as big
 'brute': dict(name='Scrapper in a gas mask', fit='Fit_collared', pants=('double-knee pants', 'Pants_dk', 'preview/mdk.png', '#6a2420', True),
   hair='Hair_buzz', gloves='#262626', scale=1.3, mask=True,
   top=dict(canvas='#6a2420', collar='#561c18', zip_tape='#4a1814', zip_metal='#5a5c5e'),
   cols={'skin': '#a8764e', 'hair': '#1a1a1c', 'brow': '#1a1a1c', 'shoe': '#151515', 'sole': '#0c0c0c', 'laces': '#151515'}),
}
L = LOOKS[KEY]
bpy.ops.wm.open_mainfile(filepath=MD + '/Marlowe player rigged.blend'); sc = bpy.context.scene
rig = bpy.data.objects['Marlowe_rig']
for o in list(sc.objects):
    if o.type == 'MESH' and o.name not in ('Hands', 'Shoes'): bpy.data.objects.remove(o)
def bring(f, names):
    with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = names
    for o in b.objects:
        sc.collection.objects.link(o); o.parent = rig; o.matrix_parent_inverse.identity()
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = rig
    for a in list(bpy.data.objects):
        if a.type == 'ARMATURE' and a is not rig: bpy.data.objects.remove(a)
    return b.objects
head, face = bring(MD + '/Marlowe player story parts.blend', ['Head', 'Face'])
hair = bring(MD + '/Marlowe player story parts.blend', [L['hair']] + ([L['beard']] if L.get('beard') else []))
with bpy.data.libraries.load(TOPB) as (_a, _b): TOPN = [n for n in _a.objects if n.startswith('Top_')][0]
top = bring(TOPB, [TOPN])[0]
PANTSB = os.environ.get('PANTSB')   # a pants blend built for this NPC (texture already coloured), object PANTSO
pants = bring(PANTSB, [os.environ.get('PANTSO', 'Pants_padded')])[0] if PANTSB else bring(MD + '/Marlowe player %s.blend' % L['pants'][0], [L['pants'][1]])[0]
extra = []
if L.get('gloves'): extra += bring(MD + '/Marlowe player marksman gloves.blend', ['Gloves_marksman'])
if L.get('gaiter'): extra += bring(MD + '/Marlowe player neck gaiter.blend', ['Neck_gaiter'])
if os.environ.get('HOODUP'): extra += bring(os.environ['HOODUP'], ['Hood_up'])
if L.get('mask'):   # gas mask and crowbar from their own builds (env GMASK, CROW: blend files)
    gm = bring(os.environ['GMASK'], ['Gas_mask'])[0]; cb = bring(os.environ['CROW'], ['Crowbar'])[0]
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def bake_key(o, k):
    """make shape key k the mesh and drop every key"""
    if not o.data.shape_keys: return
    kb = o.data.shape_keys.key_blocks
    if k in kb:
        for v, d in zip(o.data.vertices, kb[k].data): v.co = d.co.copy()
    o.shape_key_clear()
bake_key(head, L['fit'])
for o in extra:
    if o.name == 'Neck_gaiter': bake_key(o, L['fit'])
# body faces the top always covers: below its neckline and inside its cuffs (an NPC never shows them)
bm = bmesh.new(); bm.from_mesh(top.data)
bd = [v.co for e in bm.edges if e.is_boundary for v in e.verts]
NECKZ = min(c.z for c in bd if abs(c.x) < .12 and c.z > 1.25)
CUFFX = min(abs(c.x) for c in bd if abs(c.x) > .45)
bm.free()
TA = head.data.attributes['torso'].data
from mathutils.bvhtree import BVHTree
TB = BVHTree.FromPolygons([v.co.copy() for v in top.data.vertices], [tuple(p.vertices) for p in top.data.polygons])
head.data.update(); bm = bmesh.new(); bm.from_mesh(head.data); bm.verts.ensure_lookup_table(); bm.normal_update()
def covered(v):
    # the top lies over this point: straight out along its normal, and also a little up, it meets the cloth within 6 cm
    if not TA[v.index].value or abs(v.co.x) > CUFFX - .03: return False
    for d in (v.normal, (v.normal + V((0, 0, .5))).normalized()):
        h = TB.ray_cast(v.co + d * .0005, d, .06)
        if h[0] is None: return False
    return True
cov = {v.index for v in bm.verts if covered(v)}
dead = [f for f in bm.faces if all(v.index in cov for v in f.verts)]
bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(head.data); bm.free()
print('BODY cut', len(dead), 'covered faces; cuffs at |x|', round(CUFFX, 3))
if L.get('mask'):
    bpy.data.objects.remove(face); face = None
    MB = BVHTree.FromPolygons([v.co.copy() for v in gm.data.vertices], [tuple(p.vertices) for p in gm.data.polygons])
    CC = V((0, .005, 1.62)); bm = bmesh.new(); bm.from_mesh(head.data)
    cov = {v.index for v in bm.verts if v.co.z > 1.50 and v.co.y < .02 and MB.ray_cast(CC, (v.co - CC).normalized(), (v.co - CC).length + .05)[0] is not None
           and (MB.ray_cast(CC, (v.co - CC).normalized(), 1.0)[3] or 0) >= (v.co - CC).length - .0005}
    dead = [f for f in bm.faces if all(v.index in cov for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(head.data); bm.free(); print('UNDER MASK cut', len(dead), 'head faces')
# textures: tinted copies (sRGB multiply, as the page tints the player's) or new ones
from PIL import Image
def tinted(src, hexc, out, grey=False):
    im = Image.open(src).convert('RGB')
    if grey:  # recolour a coloured texture: its brightness relative to its mean, times the new colour
        g = im.convert('L'); import statistics; mu = max(1, statistics.mean(g.getdata()))
        c = srgb(hexc); im = Image.merge('RGB', [g.point(lambda x, k=k: max(0, min(255, int(x / mu * c[k] * 255)))) for k in range(3)])
    else:
        c = srgb(hexc); im = Image.merge('RGB', [ch.point(lambda x, k=k: int(x * c[k])) for k, ch in enumerate(im.split())])
    im.save(out); return out
def setimg(m, path):
    m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    t = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
    t = t[0] if t else nt.nodes.new('ShaderNodeTexImage')
    im = bpy.data.images.load(path, check_existing=False); im.pack(); t.image = im
    nt.links.new(t.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Base Color'].default_value = (1, 1, 1, 1)
def newmat(name, hexc, rough=.85, img=None, metal=0):
    m = bpy.data.materials.new(KEY + '_' + name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = lin(hexc); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if img: setimg(m, img)
    m.diffuse_color = lin(hexc); return m
# own copy of every material, recoloured
done = {}
def own(o):
    for i, m in enumerate(o.data.materials):
        if m is None: continue
        if m.name not in done:
            n = m.copy(); n.name = KEY + '_' + m.name; done[m.name] = n
            base = m.name.split('.')[0]; bs = n.node_tree.nodes.get('Principled BSDF')
            c = L['cols']
            if base == 'lip': bs.inputs['Base Color'].default_value = lin(shadeh(c['skin'], .62))
            elif base == 'eye': pass
            elif base in c: bs.inputs['Base Color'].default_value = lin(c[base])
        o.data.materials[i] = done[m.name]
for o in [head, face, *hair]:
    if o: own(o)
for o in sc.objects:
    if o.type == 'MESH' and o.name in ('Hands', 'Shoes'): own(o)
# pants
pm = pants.data.materials[0]; pm2 = pm.copy(); pm2.name = KEY + '_' + pm.name; pants.data.materials[0] = pm2
if not PANTSB: setimg(pm2, tinted(MD + '/' + L['pants'][2], L['pants'][3], WD + '/%s_pants.png' % KEY, grey=len(L['pants']) > 4 and L['pants'][4]))
pants.name = 'Bottom_' + KEY
# top
T = L['top']; me = top.data
if 'canvas' in T:
    PO = WD + '/%s_canvas.png' % KEY; os.system('python3 -I "%s" "%s" "%s"' % (REPO + '/blender/marksman/cjacket/tex_pocket.py', PO, T['canvas']))
    ZP = WD + '/%s_zip.png' % KEY; os.system('python3 -I "%s" "%s" "%s"' % (REPO + '/blender/marksman/cjacket/tex_zip.py', ZP, T['zip_tape']))
    # the zip's silver teeth read as a bright stripe on a dark jacket: dull them to gunmetal
    zi = Image.open(ZP).convert('RGB'); px = zi.load(); mc = srgb(T['zip_metal'])
    for y in range(zi.size[1]):
        for x in range(zi.size[0]):
            r, g, b = px[x, y]
            if min(r, g, b) > 120: l = (r + g + b) / 3 / 200; px[x, y] = tuple(int(min(255, c * 255 * l)) for c in mc)
    zi.save(ZP)
    MM = {'cj_canvas': newmat('canvas', T['canvas'], .9, PO), 'cj_collar': newmat('collar', T['collar'], .95),
          'cj_zip': newmat('zip', T['zip_tape'], .6, ZP), 'cj_pull': newmat('pull', T['zip_metal'], .45)}
    for i, m in enumerate(me.materials): me.materials[i] = MM[m.name.split('.')[0]]
    # the front's pocket mapping again (decimating moved the points): front faces flat, u (x+.2)/.4, v (z-1)/.5
    uvl = me.uv_layers.active
    for p in me.polygons:
        if p.material_index != 0: continue
        fr = p.normal.y < -.2 and abs(p.center.x) < .2
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x + .2) / .4, (co.z - 1.0) / .5) if fr else (.99, .99)
else:
    H = T['hoodie']; rib = shadeh(H, .72)
    if L.get('stripe'):
        # hi-vis band painted, no extra triangles: a tall strip texture read by height on the torso (v = (z - .90) / .70)
        S = 512; im = Image.new('RGB', (8, S), tuple(int(c * 255) for c in srgb(H))); d = im.load()
        Z0, Z1 = 1.215, 1.262; zp = lambda z: int((1 - (z - .90) / .70) * S)
        for y in range(zp(Z1), zp(Z0) + 1):
            t = (y - zp(Z1)) / max(1, zp(Z0) - zp(Z1))
            col = (200, 202, 204) if .38 < t < .62 else (232, 210, 74)   # silver reflective line in the middle of the yellow
            for x in range(8): d[x, y] = col
        im.save(WD + '/scrap_hivis.png')
        mH = newmat('hoodie', H, .85, WD + '/scrap_hivis.png')
        uvl = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            # every face reads the strip by height: the T-posed arms and the hood lie above the band, so only the torso gets it
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uvl.data[li].uv = (.5, (co.z - .90) / .70)
    else: mH = newmat('hoodie', H, .85)
    MM = {'hoodie': mH, 'hoodie_rib': newmat('hoodie_rib', rib, .9)}
    for i, m in enumerate(me.materials): me.materials[i] = MM[m.name.split('.')[0]]
top.name = 'Top_' + KEY
if 'Hood_up' in bpy.data.objects:
    hm = bpy.data.objects['Hood_up'].data
    for i, m in enumerate(hm.materials):
        hm.materials[i] = MM['hoodie'] if m.name.startswith('hoodie') else newmat('hood_in', shadeh(T['hoodie'], .35), .95)
if L.get('gloves'):
    g = bpy.data.objects['Gloves_marksman']; m = g.data.materials[0].copy(); g.data.materials[0] = m; m.name = KEY + '_gloves'
    src = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; src.filepath_raw; sp = WD + '/mglove_src.png'
    src.save(filepath=sp) if src.packed_file else None
    if not src.packed_file: sp = bpy.path.abspath(src.filepath)
    setimg(m, tinted(sp, L['gloves'], WD + '/%s_gloves.png' % KEY, grey=True))
    bpy.data.objects['Hands'].hide_render = True; bpy.data.objects.remove(bpy.data.objects['Hands'])
if L.get('gaiter'):
    g = bpy.data.objects['Neck_gaiter']
    for i, m in enumerate(g.data.materials):
        m2 = m.copy(); m2.name = KEY + '_' + m.name; g.data.materials[i] = m2
        ims = [n.image for n in m2.node_tree.nodes if n.type == 'TEX_IMAGE']
        if ims:
            sp = WD + '/gaiter_src.png'; ims[0].save(filepath=sp)
            setimg(m2, tinted(sp, L['gaiter'], WD + '/%s_gaiter.png' % KEY, grey=True))
        else: m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin(shadeh(L['gaiter'], .55))
# scar: down through his left brow onto the cheek (pale quads cast onto the face)
if L.get('scars'):
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    bm = bmesh.new()
    def scar(pts, w=.0028):
        vs = []
        for k in range(len(pts)):
            p = V(pts[k]); a = V(pts[max(k - 1, 0)]); b = V(pts[min(k + 1, len(pts) - 1)]); t = (b - a).normalized()
            hits = [h for h in (face.ray_cast(p + V((0, -.3, 0)), V((0, 1, 0))), head.ray_cast(p + V((0, -.3, 0)), V((0, 1, 0)))) if h[0]]
            ok, loc, nor, _ = min(hits, key=lambda h: h[1].y)
            loc = loc + nor * .0012; side = t.cross(nor).normalized() * w
            vs.append((bm.verts.new(loc + side), bm.verts.new(loc - side)))
        for k in range(len(vs) - 1): bm.faces.new((vs[k][0], vs[k + 1][0], vs[k + 1][1], vs[k][1]))
    scar([(.041, 0, 1.697), (.045, 0, 1.672), (.049, 0, 1.645), (.053, 0, 1.618)], .0022)
    rig.data.pose_position = 'POSE'
    me2 = bpy.data.meshes.new('scars'); bm.to_mesh(me2); bm.free()
    so = bpy.data.objects.new('Scars', me2); sc.collection.objects.link(so); so.parent = rig
    so.vertex_groups.new(name='head').add(list(range(len(me2.vertices))), 1, 'REPLACE')
    so.modifiers.new('a', 'ARMATURE').object = rig
    me2.materials.append(newmat('scar', '#c89a86', .6))
rig.scale = (L['scale'],) * 3
rig.animation_data_create(); rig.animation_data.action = bpy.data.actions['Relaxed']; sc.frame_set(1)
CL = {}
for o in sc.objects:
    if o.type == 'MESH': CL[o.name] = tris(o); o.hide_render = False; o.hide_set(False)
print('PIECES', KEY, CL)
print('TOTAL', KEY, sum(CL.values()), 'without hair', sum(v for k, v in CL.items() if not k.startswith(('Hair_', 'Beard_'))))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
