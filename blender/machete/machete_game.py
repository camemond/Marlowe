"""Put the titanium machete into "Marlowe held items.blend" as Held_machete (17 Dec 2026, Cam: "Put it in").
Mesh: Cam's pick at the fewer-triangle size with the plate carrier's finish and the ground edge B, heat fade (Tool_groundB_lo from
build_machete5.py, 70 tris; Cam: "B heat fade"). env OBJ picks another object (Tool_carrier_lo in build_machete4's blend).
Grip: the same hammer grip as the bat, pipe and rebar (their 'bone', 'grip' and 'grip_punch' are copied from Held_pipe), so it
swings like them. The machete's frame (blade up +Z, grip middle at the origin) is turned onto the pipe's (length along +X, hand at
the origin): a quarter turn about Y, then ROLL degrees about the length so the edge leads the swing.
Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/machete/machete_game.py <models dir> <machete blend>   env ROLL"""
import bpy, sys, os, math
from mathutils import Matrix
MD, MB = sys.argv[-2:]; ROLL = float(os.environ.get('ROLL', '83'))   # measured in the game (Hold_pipe): puts the edge straight down
bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'Marlowe held items.blend'))
old = bpy.data.objects.get('Held_machete')
if old: bpy.data.objects.remove(old)
with bpy.data.libraries.load(MB, link=False) as (s, d): d.objects = [os.environ.get('OBJ', 'Tool_groundB_lo')]
o = d.objects[0]; bpy.context.scene.collection.objects.link(o); o.name = o.data.name = 'Held_machete'
o.data.transform(Matrix.Rotation(math.radians(ROLL), 4, 'X') @ Matrix.Rotation(math.radians(90), 4, 'Y'))
o.matrix_world = Matrix.Identity(4)
p = bpy.data.objects['Held_pipe']
for k in ('bone', 'grip', 'grip_punch'): o[k] = p[k]
xs = [v.co.x for v in o.data.vertices]; print('Held_machete', len(o.data.polygons), 'tris, x', round(min(xs), 3), round(max(xs), 3), 'roll', ROLL)
bpy.ops.wm.save_mainfile()
