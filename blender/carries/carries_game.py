"""Put Cam's picked job items (17 Dec 2026: fish lo with painted eyes, bottle lo, can lo, scrap hi, radio hi, lamp hi, toaster lo,
clothes hi, body lo, urn lo) into the game's held items:  python3 -I carries_game.py <models dir> <job items preview blend>
Adds Held_job_<name> to "Marlowe held items.blend" (no bone: the page places them by the hands while a job motion plays)."""
import bpy, sys, os
from mathutils import Matrix
MD, TB = sys.argv[-2:]
PICK = {'fish': 'lo', 'bottle': 'lo', 'can': 'lo', 'scrap': 'hi', 'radio': 'hi', 'lamp': 'hi', 'toaster': 'lo', 'clothes': 'hi', 'body': 'lo', 'urn': 'lo'}
bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe held items.blend'))
for n in PICK:
    old = bpy.data.objects.get('Held_job_' + n)
    if old: bpy.data.objects.remove(old)
with bpy.data.libraries.load(TB, link=False) as (src, dst): dst.objects = ['Carry_%s_%s' % kv for kv in PICK.items()]
for n, o in zip(PICK, dst.objects):
    bpy.context.scene.collection.objects.link(o); o.name = 'Held_job_' + n; o.data.name = o.name; o.matrix_world = Matrix.Identity(4)
    print(o.name, len(o.data.polygons), 'tris')
bpy.ops.wm.save_mainfile()
