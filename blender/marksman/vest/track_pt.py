import bpy, sys
for p in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=p); kb = bpy.data.objects['Vest_base'].data.shape_keys.key_blocks
    print(p.split('/')[-1], [tuple(round(c, 3) for c in kb['Fit_bomber'].data[i].co) for i in (67, 122)], 'basis67', tuple(round(c, 3) for c in kb['Basis'].data[67].co))
