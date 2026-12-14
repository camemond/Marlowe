"""Held-item grips moved onto the slim hands (14 Dec 2026, Cam: "lets do the weapons"). The grips were set on the old, thicker fist
(the melee handles ran beside the slim hand, under the palm at the thumb edge; the brick swallowed the hand; the washer was hidden
inside the fingers). Only the grip positions move (in the hand bone's unscaled rest frame); the held poses and the Swing are unchanged.
Usage: python3 -I regrip.py <held items blend in> <out>   env MPOS (melee handle point), BRICK (offset), WASH (washer point)"""
import bpy, sys, os
from mathutils import Matrix, Vector
IN, OUT = sys.argv[-2:]
vec = lambda k, d: Vector(tuple(float(x) for x in os.environ.get(k, d).split(',')))
MPOS = vec('MPOS', '-.004,.088,-.002'); BRICK = vec('BRICK', '0,.05,0'); WASH = vec('WASH', '.004,.112,-.016')
bpy.ops.wm.open_mainfile(filepath=IN)
def get(o, k): g = list(o[k]); return Matrix([g[0:4], g[4:8], g[8:12], g[12:16]])
def put(o, k, M): o[k] = [M[i][j] for i in range(4) for j in range(4)]
for n in ('bat', 'pipe', 'rebar'):
    o = bpy.data.objects['Held_' + n]; M = get(o, 'grip'); d = MPOS - M.translation
    M.translation = MPOS; put(o, 'grip', M)
    if 'grip_punch' in o:
        P = get(o, 'grip_punch'); P.translation = P.translation + d; put(o, 'grip_punch', P)
o = bpy.data.objects['Held_brick']; M = get(o, 'grip'); M.translation = M.translation + BRICK; put(o, 'grip', M)
o = bpy.data.objects['Held_washers']; M = get(o, 'grip'); M.translation = WASH; put(o, 'grip', M)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('regripped')
