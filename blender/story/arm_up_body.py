"""Raised-arm key for the skin body (14 Dec 2026, Cam: "...the armpit clips"). Goes with pit_bones.py and arm_up_keys.py.
With the arm raised high, the body's armpit and arm root (weighted partly to the upper arm) ride up and out through the shirt's
side, which stays on the chest. This adds ArmUp_L / ArmUp_R to Head (the head + body mesh): the armpit zone (|x| XA..XB, z ZA..ZB,
faded at the edges) drawn up to D m inward (the torso side toward the spine, the arm root toward the arm line), where every top covers it. The page turns the key on
with the tops' ArmUp keys as the arm is raised. The basis and the Fit_ keys are not changed.
usage: python3 -I arm_up_body.py <in.blend> <out.blend>     env D (.10)"""
import bpy, os, sys
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
D = float(os.environ.get('D', .10)); XA, XB, ZA, ZB = .11, .30, 1.19, 1.405   # stops short of the body's arm ring at |x| .305, which short sleeves show
bpy.ops.wm.open_mainfile(filepath=a[0]); o = bpy.data.objects['Head']; me = o.data; kb = me.shape_keys.key_blocks; base = kb[0]
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
for sd, sg in (('L', 1), ('R', -1)):
    old = kb.get('ArmUp_' + sd)
    if old: o.shape_key_remove(old)
    k = o.shape_key_add(name='ArmUp_' + sd, from_mix=False); k.value = 0; n = 0
    for v in me.vertices:
        p = base.data[v.index].co; x = sg * p.x
        w = ss(XA, XA + .05, x) * (1 - ss(XB - .06, XB, x)) * ss(ZA, ZA + .06, p.z) * (1 - ss(ZB - .02, ZB, p.z))
        if w <= .001: continue
        # the torso side goes straight in toward the spine, the arm root in toward the arm line; blended between |x| .24 and .30
        t = ss(.24, .30, x); C = V((sg * .05, .01, p.z + .02)).lerp(V((p.x, .01, 1.41)), t)
        d = C - p; L = d.length
        if L < 1e-6: continue
        k.data[v.index].co = p + d / L * min(D, L * .7) * w; n += 1
    print('Head ArmUp_' + sd, 'points', n)
bpy.ops.wm.save_as_mainfile(filepath=a[1])
