# copy one Fit_ key from blend A into blend B (same topology): python3 -I swapkey.py <from> <into> <out> <top>
import bpy, sys
A, B, OUT, T = sys.argv[-4:]
bpy.ops.wm.open_mainfile(filepath=A); co = [v.co.copy() for v in bpy.data.objects['Vest_base'].data.shape_keys.key_blocks['Fit_' + T].data]
bpy.ops.wm.open_mainfile(filepath=B); kb = bpy.data.objects['Vest_base'].data.shape_keys.key_blocks['Fit_' + T]
assert len(kb.data) == len(co)
for d, c in zip(kb.data, co): d.co = c
bpy.ops.wm.save_as_mainfile(filepath=OUT)
