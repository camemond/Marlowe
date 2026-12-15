"""Elbow fix (14 Dec 2026, Cam: "the animations all seem to be deforming the tricep of the shirts and causing clipping at the elbows").
Cause: the sleeves had rings at |x| .457 (25% forearm) and .518 (100%), so a bent elbow folded the sleeve in one sharp corner, while
the body's arm (in Head) has a ring at .48 that follows the forearm 50% and poked out through that corner.
Fix: every sleeve gets rings at the planes PLANES (where none sits within 6 mm), and every sleeve and the body share one smooth
elbow blend: forearm share = smoothstep(X0, X1, |x|) of the arm's upper_arm + forearm weight (other bones untouched). Points at
the same |x| then move the same way on the body and on every shirt, so the body stays inside the sleeve as it bends.
usage: python3 -I elbow_fix.py <in.blend> <out.blend> <object> [<object> ...]   (objects without '!' get rings; '!Head' only reweights)
env X0, X1 (default .43 .515), PLANES (default .48,.50)
Run before arm_up_keys.py: this cuts new rings with bmesh, so the top must not have shape keys yet."""
import bpy, bmesh, os, sys
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
src, out, names = a[0], a[1], a[2:]
X0 = float(os.environ.get('X0', .43)); X1 = float(os.environ.get('X1', .515))
PLANES = [float(p) for p in os.environ.get('PLANES', '.48,.50').split(',')]
bpy.ops.wm.open_mainfile(filepath=src)
def ss(x):
    t = min(1, max(0, (x - X0) / (X1 - X0))); return t * t * (3 - 2 * t)
for nm in names:
    rings = not nm.startswith('!'); nm = nm.lstrip('!')
    o = bpy.data.objects[nm]; me = o.data; n0 = len(me.polygons)
    if rings:
        assert not me.shape_keys, nm + ' has shape keys'
        bm = bmesh.new(); bm.from_mesh(me)
        for sg in (1, -1):
            for p in PLANES:
                if any(abs(sg * v.co.x - p) < .006 for v in bm.verts): continue
                geom = [f for f in bm.faces if any(sg * v.co.x > .36 for v in f.verts)]
                geom = list({e for f in geom for e in f.edges}) + geom + list({v for f in geom for v in f.verts})
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(sg * p, 0, 0), plane_no=(1, 0, 0))
        bm.to_mesh(me); bm.free()
    g = {vg.name: vg for vg in o.vertex_groups}
    for sd, sg in (('L', 1), ('R', -1)):
        up, fo = g.get('upper_arm.' + sd), g.get('forearm.' + sd)
        if not up or not fo: continue
        for v in me.vertices:
            x = sg * v.co.x
            if x < X0 - .03 or x > X1 + .05: continue
            w = {gr.group: gr.weight for gr in v.groups}
            tot = w.get(up.index, 0) + w.get(fo.index, 0)
            if tot <= 0: continue
            f = ss(x); up.add([v.index], tot * (1 - f), 'REPLACE'); fo.add([v.index], tot * f, 'REPLACE')
    print(nm, 'faces', n0, '->', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=out)
