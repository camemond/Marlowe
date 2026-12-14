import bpy, sys
def keys(p):
    bpy.ops.wm.open_mainfile(filepath=p); v = bpy.data.objects['Vest_base']
    return {kb.name: [d.co.copy() for d in kb.data] for kb in v.data.shape_keys.key_blocks}
A = keys(sys.argv[-2]); B = keys(sys.argv[-1])
for t in ('hooded', 'longsleeve', 'bomber'):
    a, b, l = A['Fit_' + t], B['Fit_' + t], B['Fit_longsleeve']
    mv = sorted(((b[i] - a[i]).length, i) for i in range(len(a)))[-5:]
    hi = sorted((b[i].z, i) for i in range(len(b)))[-4:]
    print(t, 'biggest FIX moves mm', [(round(m * 1000), i, tuple(round(c, 3) for c in b[i])) for m, i in mv])
    print('   highest points', [(round(z, 3), i, round(b[i].z - l[i].z, 3)) for z, i in hi])
