# cap how far the clip passes moved the vest's sides under the arms (Cam: fins on the bomber/puffer when jogging)
import bpy, sys
A, B, OUT = sys.argv[-3:]; CAP = .02
bpy.ops.wm.open_mainfile(filepath=A); ka = {kb.name: [d.co.copy() for d in kb.data] for kb in bpy.data.objects['Vest_base'].data.shape_keys.key_blocks}
bpy.ops.wm.open_mainfile(filepath=B); v = bpy.data.objects['Vest_base']; n = 0
for kb in v.data.shape_keys.key_blocks:
    a = ka[kb.name]
    for i, d in enumerate(kb.data):
        p0 = a[i]
        if abs(p0.x) > .15 and p0.z < 1.30:
            dv = d.co - p0
            if dv.length > CAP: d.co = p0 + dv.normalized() * CAP; n += 1
    if kb.name == 'Basis':
        for i, d in enumerate(kb.data): v.data.vertices[i].co = d.co
print('capped', n); bpy.ops.wm.save_as_mainfile(filepath=OUT)
