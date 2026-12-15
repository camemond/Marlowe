"""Raised-arm sleeve keys (14 Dec 2026, Cam: "at the furthest extention of punches/swings/etc the tricep of the shirt sags way down
and the armpit clips"). Goes with pit_bones.py (the armpit helper bones).
Every sleeve is modelled with a deep web under the arm (it folds into the armpit when the arm hangs). Even when the web follows a
raised arm (the helper bone), it still hangs 15-19 cm below it. This adds two shape keys to each listed top, ArmUp_L and ArmUp_R:
the sleeve's underside drawn up into a plain tube round the arm (an ellipse under the arm line: depth R, the sleeve's own depth at
the elbow ring + a little, growing 25% toward the shoulder; width A, the sleeve's own width). Fades out toward the torso
(|x| X0..X1), so the side seam stays where it is. The 3D page turns the key on with the helper as the arm is raised (pitPost).
The basis is not changed.
usage: python3 -I arm_up_keys.py <in.blend> <out.blend> <object> [...]     env X0 X1 (.21 .29), RMIN (.058), RK (1.12)"""
import bpy, math, os, sys
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
src, out, names = a[0], a[1], a[2:]
X0 = float(os.environ.get('X0', .21)); X1 = float(os.environ.get('X1', .29)); RMIN = float(os.environ.get('RMIN', .058)); RK = float(os.environ.get('RK', 1.12))
AY, AZ = .01, 1.41       # the arm line in the T-pose
bpy.ops.wm.open_mainfile(filepath=src)
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
for nm in names:
    o = bpy.data.objects[nm]; me = o.data
    if not me.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    kb = me.shape_keys.key_blocks; base = kb[0]
    for sd, sg in (('L', 1), ('R', -1)):
        old = kb.get('ArmUp_' + sd)
        if old: o.shape_key_remove(old)
        P = [(v.index, sg * base.data[v.index].co.x, base.data[v.index].co.y - AY, base.data[v.index].co.z - AZ) for v in me.vertices]
        el = [-dz for _, x, dy, dz in P if .44 <= x <= .475 and dz < 0]
        R0 = max(RMIN, (max(el) if el else 0) * RK)
        wd = [abs(dy) for _, x, dy, dz in P if .30 <= x <= .45] or [abs(dy) for _, x, dy, dz in P if x >= .28]
        A = max(wd) * 1.08 if wd else .08
        k = o.shape_key_add(name='ArmUp_' + sd, from_mix=False); k.value = 0; n = 0; mx = 0
        for i, x, dy, dz in P:
            if x <= X0 or dz >= 0: continue
            R = R0 * (1 + .25 * ss(.46, .26, x)); lim = R * math.sqrt(max(.04, 1 - (dy / A) ** 2))
            if -dz <= lim: continue
            nz = dz + (-lim - dz) * ss(X0, X1, x); c = k.data[i].co; c.z = AZ + nz; n += 1; mx = max(mx, nz - dz)
        print(nm, sd, 'R %.3f A %.3f points %d biggest lift %.0f mm' % (R0, A, n, mx * 1000))
bpy.ops.wm.save_as_mainfile(filepath=out)
