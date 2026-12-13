# Builds "Marlowe player story parts.blend": today's approved story pieces made ready for the 3D game (12 Dec 2026, Cam:
# "Put our clothes in first yes, then delete the old"). Nothing is reshaped: each piece is copied from its approved model,
# its parts joined into one object and its materials renamed to the game's colour slots (applyLook in 3d-test/template.html).
#   Head, Face: approved 18:42 face on the base head shape (models/story/hair/crop/crop_base_nobeard.blend)
#   Bottom_jeans: pants v2 from the story base body
#   Hair_<style>: the 7 approved cuts on the base head shape (models/story/hair/<style>/<style>_base_nobeard.blend)
#   Beard_<style>: the 5 approved facial hair styles rebuilt on the approved face (facial_hair.py on the base head, see HOW)
#   Top_<key> + Skin_<key>: the approved tops (garment parts joined; Skin_ = the bare arms / open chest that go with it)
# Usage: python3 -I game_parts.py <models/story dir> <beards dir> <out.blend>
import bpy, sys, os
S, BD, OUT = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
TOPS = {  # key: (blend, {source material: game material})
 'tee':       ('graphic_tee/gtee.blend', {'gtee': 'tee', 'gtee_trim': 'gtee_print'}),
 'plain':     ('fitted_crew_600_v3/bw_d1_600.blend', {'tee_d1': 'tee'}),
 'longsleeve':('fitted_long_sleeve_600/bw_d6_600.blend', {'tee_d6': 'tee'}),
 'collared':  ('collared_shirt_600/bw_d7_600.blend', {'tee_d6': 'shirt', 'collar': 'shirt', 'buttons': 'shirt_button'}),
 'flannel':   ('flannel_600/flannel_sal.blend', {'sal_flannel': 'flannel', 'sal_flannel_trim': 'flannel_band', 'sal_flannel_button': 'flannel_button'}),  # regular body (Cam 12 Dec: "Move it to regular body"; Manny's heavy belly is NPC-only)
 'track':     ('quarter_zip_wen/qzip_wen.blend', {'wen_track': 'track', 'wen_track_trim': 'track_trim', 'wen_track_zip': 'track_zip', 'wen_zip_pull': 'track_pull'}),
 'hooded':    ('hoodie/hoodie_fitted.blend', {'hoodie': 'hoodie', 'hoodie_trim': 'hoodie_rib'}),
 'bomber':    ('bomber/bomber.blend', {'bomber_track': 'bomber', 'bomber_track_trim': 'bomber_rib', 'bomber_track_zip': 'bomber_zip', 'bomber_zip_pull': 'bomber_pull'}),
 'leather':   ('leather/leather.blend', {'leather': 'leather', 'leather_zip': 'leather_zip', 'tee_white': 'undershirt'}),
 'varsity':   ('varsity/varsity.blend', {'bomber_track': 'varsity', 'bomber_track_trim': 'varsity_rib', 'bomber_track_zip': 'varsity_snap', 'bomber_zip_pull': 'varsity_snap', 'varsity_sleeve': 'varsity_sleeve'}),
 'puffer':    ('puffer/puffer.blend', {'puffer_track': 'puffer', 'puffer_track_trim': 'puffer_band', 'puffer_track_zip': 'puffer_zip', 'puffer_zip_pull': 'puffer_zip'}),
 'denim':     ('denim/denim.blend', {'denim': 'denim', 'denim_trim': 'denim_trim', 'denim_stitch': 'denim_stitch', 'denim_button': 'denim_button', 'tee_white': 'undershirt'}),
}
BODY = {'Bottom_jeans', 'Hands', 'Shoes', 'Head', 'Face', 'Hair_buzz', 'Top_hoodie'}
SKIN = {'Arms', 'Chest_skin'}
RIG = None

def load(path, names=None):
    global RIG
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if (names is None or n in names)]
    got = []
    for o in dst.objects:
        if o is None: continue
        if o.type == 'ARMATURE':
            if RIG is None: RIG = o; sc.collection.objects.link(o)
            else: bpy.data.objects.remove(o)
            continue
        if o.type != 'MESH': bpy.data.objects.remove(o); continue
        sc.collection.objects.link(o); got.append(o)
    for o in got:
        o.parent = RIG; o.matrix_parent_inverse.identity()
        for md in o.modifiers:
            if md.type == 'ARMATURE': md.object = RIG
        o.hide_render = False; o.hide_viewport = False
    for o in list(bpy.data.objects):
        if o.type == 'ARMATURE' and o is not RIG: bpy.data.objects.remove(o)
    return got

def mat(name, like):
    """the one material called `name` (made from `like` the first time)"""
    m = bpy.data.materials.get(name)
    if m is None or m is like:
        like.name = name; return like
    return m

def rename_mats(o, table, strip=True):
    for i, m in enumerate(o.data.materials):
        if m is None: continue
        base = m.name.split('.')[0] if strip else m.name
        to = table.get(base, table.get(m.name))
        if to: o.data.materials[i] = mat(to, m)

def join(objs, name):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    return o

def grey(img):
    """grey copy of a plaid texture, so the game's top colour tints it (like the old flannel_plaid.png)"""
    g = img.copy(); g.name = img.name.split('.')[0] + '_grey'
    px = list(img.pixels); n = len(px) // 4
    lum = [0.299 * px[4*i] + 0.587 * px[4*i+1] + 0.114 * px[4*i+2] for i in range(n)]
    hi = max(lum) or 1
    out = []
    for i in range(n):
        v = min(1, lum[i] / hi); out += [v, v, v, px[4*i+3]]
    g.pixels = out; g.pack(); return g

# body: approved face and head, pants v2 jeans
head = load(os.path.join(S, 'hair/crop/crop_base_nobeard.blend'), ['Head', 'Face', 'Marlowe_rig'])
for o in head: rename_mats(o, {'skin': 'skin', 'eye': 'eye', 'brow': 'brow', 'lip': 'lip', 'eye_black': 'eye_black'})
# the approved head's neck flares lower than the old head's (to z 1.32), and the game's older tops and jackets (sweatshirt,
# canvas jacket, padded jacket: all fitted to the old sweatshirt) let that flare poke through at the front. Only the parts
# of it outside the old sweatshirt are drawn in to 4 mm inside it; the face and everything above the collar is untouched.
def tuck_neck(h, envelope_blend):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as V
    with bpy.data.libraries.load(envelope_blend, link=False) as (src, dst): dst.objects = ['Top_hoodie']
    t = dst.objects[0]
    T = BVHTree.FromPolygons([v.co.copy() for v in t.data.vertices], [tuple(p.vertices) for p in t.data.polygons])
    ys = [v.co.y for v in h.data.vertices if 1.40 < v.co.z < 1.50]; yc = (min(ys) + max(ys)) / 2
    moved = 0
    for v in h.data.vertices:
        if v.co.z > 1.47: continue
        a = V((0, yc, v.co.z)); d = v.co - a; d.z = 0
        if d.length < 1e-4: continue
        hit = T.ray_cast(a, d.normalized())
        if hit[0] is None: continue
        lim = (hit[0] - a).length - .004
        if d.length > lim: v.co = a + d.normalized() * lim + V((0, 0, 0)); moved += 1
    bpy.data.objects.remove(t)
    print('TUCK', h.name, moved)
for o in head:
    if o.name == 'Head': tuck_neck(o, os.path.join(os.path.dirname(S), 'Marlowe player rigged.blend'))
jeans = load(os.path.join(S, 'Marlowe player rigged (story base).blend'), ['Bottom_jeans'])
for o in jeans: rename_mats(o, {'jeans': 'jeans', 'jeans_seam': 'jeans_seam'})
# hair
for st in ('buzz', 'crop', 'fade', 'slick', 'spiked', 'afro', 'sidepart'):
    (h,) = load(os.path.join(S, f'hair/{st}/{st}_base_nobeard.blend'), [f'Hair_{st}'])
    rename_mats(h, {f'hair_{st}': 'hair'})
# facial hair (Beard_stache = mustache and stubble: a name that isn't Beard_mustache + '_...', which the page would also show)
for st, nm in (('stubble', 'stubble'), ('full', 'full'), ('goatee', 'goatee'), ('mustache', 'mustache'), ('mustache_stubble', 'stache')):
    (b,) = load(os.path.join(BD, f'beard_{st}.blend'), [f'Beard_{st}'])
    rename_mats(b, {'beard_full': 'beard', 'beard_goatee': 'beard', 'beard_mustache': 'beard', 'beard_stubble': 'beard_stubble', 'beard_mustache_stubble': 'beard_stubble'})
    b.name = f'Beard_{nm}'; b.data.name = b.name
# tops
greys = {}
for key, (path, table) in TOPS.items():
    objs = load(os.path.join(S, path))
    keep, skin = [], []
    for o in objs:
        if o.name.split('.')[0] in BODY: bpy.data.objects.remove(o); continue
        (skin if o.name.split('.')[0] in SKIN else keep).append(o)
    for o in keep: rename_mats(o, table)
    for o in skin: rename_mats(o, {'skin': 'skin'})
    if key == 'flannel':  # grey plaid, tinted in game
        for m in {m for o in keep for m in o.data.materials if m and m.name.startswith('flannel') and m.node_tree}:
            for nd in m.node_tree.nodes:
                if nd.type == 'TEX_IMAGE' and nd.image:
                    if nd.image.name not in greys: greys[nd.image.name] = grey(nd.image)
                    nd.image = greys[nd.image.name]
    t = join(keep, f'Top_{key}')
    if skin: join(skin, f'Skin_{key}')
# tidy: one material per game name
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
tris = {}
for o in sc.objects:
    if o.type == 'MESH':
        o.data.calc_loop_triangles(); tris[o.name] = len(o.data.loop_triangles)
print('PARTS', sorted(tris.items()))
print('MATS', sorted(m.name for m in bpy.data.materials))
print('IMGS', [(i.name, bool(i.packed_file)) for i in bpy.data.images])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
