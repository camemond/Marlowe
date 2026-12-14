"""glb for the torso viewer (13 Dec 2026, Cam: "Give me a 3d viewer so we can work on the torso connected to the player torso
under shirts. Use Manny as the player model and allow me to toggle his shirt on and off").
Runs ../export_view.py with only Manny's parts (Hawaiian shirt, its skin patch, jeans) and, before the export, gives the
Head's torso faces (point attribute 'torso' from blender/story/torso_add.py) their own material 'torso_skin' so the viewer
can tint them. Usage: python3 -I export_manny.py <models dir> <out.glb>"""
import os, sys, bpy
# every shirt (13 Dec, Cam: "Include a normal body type and shirt changer drop down")
os.environ['KEEP'] = ','.join(['Top_' + k for k in ('tee', 'plain', 'longsleeve', 'collared', 'flannel', 'track', 'hooded', 'bomber',
                                                   'leather', 'varsity', 'puffer', 'denim', 'hawaii')] + ['Bottom_jeans'])
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'export_view.py')).read()
hook = """
_h = bpy.data.objects['Head']; _me = _h.data; _ta = _me.attributes.get('torso')
if _ta:
    _sk = bpy.data.materials['skin']; _tm = _sk.copy(); _tm.name = 'torso_skin'; _me.materials.append(_tm); _ti = len(_me.materials) - 1
    _n = 0
    for p in _me.polygons:
        if all(_ta.data[v].value for v in p.vertices): p.material_index = _ti; _n += 1
    print('torso faces', _n)
for o in bpy.data.objects: o.select_set(False)
"""
a = 'for o in bpy.data.objects: o.select_set(False)\n'
assert src.count(a) == 1
exec(compile(src.replace(a, hook), 'export_view.py', 'exec'))
