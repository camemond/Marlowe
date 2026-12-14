import bpy, sys, math
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1] + '/Marlowe player story parts.blend')
for t in ('longsleeve','plain','tee','collared','flannel','track','hooded','bomber','leather','varsity','puffer','denim'):
    o = bpy.data.objects['Top_' + t]; gn = {g.index: g.name for g in o.vertex_groups}
    nk = 0; hi = []; mats = [m.name for m in o.data.materials]
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        w = {gn[g.group]: g.weight for g in v.groups}
        if w.get('neck', 0) > .2: nk += 1
        if p.z > 1.45 and abs(p.x) < .14: hi.append(p)
    zs = sorted(p.z for p in hi)
    print(t, 'neck-weighted', nk, 'pts above 1.45 near neck', len(hi), 'zmax %.3f' % (zs[-1] if zs else 0), 'r range %.3f-%.3f' % (min(math.hypot(p.x, p.y) for p in hi), max(math.hypot(p.x, p.y) for p in hi)) if hi else '', mats)
