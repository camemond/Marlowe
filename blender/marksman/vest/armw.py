import bpy, sys, math
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1] + '/Marlowe player story parts.blend')
for t in ('longsleeve', 'plain', 'bomber', 'puffer'):
    o = bpy.data.objects['Top_' + t]; gname = {g.index: g.name for g in o.vertex_groups}
    rows = {}
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        if abs(p.x) > .26 or p.z < 1.0: continue
        tot = sum(g.weight for g in v.groups) or 1
        aw = sum(g.weight for g in v.groups if gname[g.group].startswith(('upper_arm', 'forearm', 'shoulder'))) / tot
        phi = math.degrees(math.atan2(abs(p.x), -(p.y - .003)))
        zb = round(p.z * 50) / 50; pb = int(phi // 20) * 20
        rows.setdefault((zb, pb), []).append(aw)
    print(t, 'arm+shoulder weight share by height (rows) and angle from the front (cols 0..160 step 20)')
    for z in sorted({k[0] for k in rows}, reverse=True):
        if z < 1.08 or z > 1.46: continue
        print('  z %.2f ' % z + ' '.join('%4s' % (('%.2f' % (sum(rows[(z, p)]) / len(rows[(z, p)])))[1:] if (z, p) in rows else '  - ') for p in range(0, 180, 20)))
