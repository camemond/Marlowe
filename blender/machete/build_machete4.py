"""Titanium machete with the plate carrier's finish (17 Dec 2026, Cam: "can you copy the finish from the plate carrier?").
Shape: Cam's pick (C's clip-point blade, A's black rubber grip, 70 tris, from build_machete.py). Blade material: the carrier's own
'tiB_base' material and texture (finish B, heat-tinted, lighter blue; blender/titanium/ti_build.py), appended from the titanium
blend and laid on with the same box projection (ti_build.box_uv, scale 1.6). The more-detail size is made too, for comparison.
Usage: blender -b --factory-startup --python blender/run_bpy.py -- blender/machete/build_machete4.py <ti.blend> <out dir>"""
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
TI, OUT = sys.argv[-2:]; os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__))
r1 = open(os.path.join(D, 'build_machete.py'), encoding='utf-8').read()
exec(r1[r1.index('import bpy'):r1.index('def tint_image')].replace("OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)", ""))
exec(r1[r1.index('def stations('):r1.index('def machete_a(')])
tb = open(os.path.join(D, '..', 'titanium', 'ti_build.py'), encoding='utf-8').read()
exec(tb[tb.index('def box_uv('):tb.index('def tris(')])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
# Cam then: "more cyan colored": the carrier's own texture code (ti_build.tex, finish B), with the base and the heat ramp turned
# toward cyan and the heat patches a little stronger, so the cyan shows on a 4 cm blade. The armor keeps its own material.
TB = {'bpy': bpy, 'np': np}   # its own namespace: ti_build's mat() would replace the mesh builder's
exec(tb[tb.index('def lin('):tb.index('FIN = {')]
     .replace("('#7d8894', '#a8966a', '#7e6a88', '#6a90bc', '#86aed0')", "('#7a9aa2', '#a8966a', '#6e7c98', '#4aa8c0', '#6cd0dc')")
     .replace("m = np.clip(t * 3, 0, 1)[..., None] * .85", "m = np.clip(t * 3 + .35, 0, 1)[..., None] * .85"), TB)
TIM = TB['mat']('tiM_cyan', '#6e98a2', .45, TB['tex']('tiM_cyan', '#6e98a2', heat=True))
for hi in (False, True):
    b = B(); uvs = {}
    L = Z0 + .40
    prof = [(Z0, .013, -.030), (Z0 + .04, .013, -.034), (Z0 + .25, .013, -.040), (Z0 + .32, .013, -.041), (L - .05, .013, -.040),
            (L - .045, .006, -.040), (L, -.034, -.034)]
    blade(b, stations(prof, 9) if hi else [prof[0], prof[2], prof[4], prof[5], prof[6]], .005, uvs)
    n = 8 if hi else 6
    b.tube([(-.009, 0, -.068), (-.009, 0, -.06), (-.009, 0, -.02), (-.009, 0, .03), (-.009, 0, .062), (-.009, 0, .072)] if hi else
           [(-.009, 0, -.068), (-.009, 0, .0), (-.009, 0, .072)],
           [(.021, .015), (.017, .013), (.0155, .0125), (.0165, .013), (.016, .0125), (.017, .013)] if hi else [(.021, .015), (.0155, .0125), (.017, .013)], n, 'rubber')
    lev = 'hi' if hi else 'lo'; o = b.done('Tool_carrier_%s' % lev)
    for i, s in enumerate(o.data.materials):
        if s and s.name == 'tool_blade_ti': o.data.materials[i] = TIM
    box_uv(o)
    for q in bpy.data.objects: q.select_set(q is o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'tool_carrier_%s.glb' % lev), use_selection=True, export_yup=True, export_apply=True)
    print('TOOL carrier', lev, len(o.data.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Marlowe machete carrier finish.blend'))
