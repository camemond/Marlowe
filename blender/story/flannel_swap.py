# Swap the player's flannel in "Marlowe player story parts.blend" from Manny's (heavy belly) to the same approved flannel on
# the regular body (flannel_sal.blend; plaid and colours come from the game, so only the shape changes). 12 Dec 2026, Cam:
# "Move it to regular body" (the heavy body is NPC-only). Does what game_parts.py does for this one top, nothing else.
# Usage: python3 -I flannel_swap.py <models/story dir> <story parts.blend in> <out.blend>
import bpy, sys, os
S, IN, OUT = sys.argv[-3:]
src = open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'game_parts.py')).read()
helpers = src[src.index('BODY = {'):src.index('# body: approved face')]
bpy.ops.wm.open_mainfile(filepath=IN); sc = bpy.context.scene
for n in ('Top_flannel', 'Skin_flannel'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
exec(helpers); RIG = bpy.data.objects['Marlowe_rig']
TOPS = {}
exec(src[src.index("TOPS = {"):src.index("}\n", src.index("TOPS = {")) + 2])
path, table = TOPS['flannel']
objs = load(os.path.join(S, path)); keep, skin = [], []
for o in objs:
    if o.name.split('.')[0] in BODY: bpy.data.objects.remove(o); continue
    (skin if o.name.split('.')[0] in SKIN else keep).append(o)
for o in keep: rename_mats(o, table)   # the game's flannel materials (grey plaid) are already in the file and are reused
for o in skin: rename_mats(o, {'skin': 'skin'})
join(keep, 'Top_flannel'); join(skin, 'Skin_flannel')
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
t = bpy.data.objects['Top_flannel']
print('FLANNEL', len(t.data.vertices), 'verts', [m.name for m in t.data.materials], 'skin', len(bpy.data.objects['Skin_flannel'].data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
