"""glb for the chain viewer: ../export_view.py with Manny's parts only (Hawaiian shirt, jeans, Head, Hands, Shoes) plus the chain
builds listed in env CHAINS (tag=blend,tag=blend...), each object renamed Chain_<tag>. The chains are built on the heavy body, so
they get no Heavy key. Usage: CHAINS=... python3 -I export_chain_view.py <models dir> <out.glb>"""
import os, bpy
CH = [c.split('=') for c in os.environ['CHAINS'].split(',')]
os.environ['KEEP'] = 'Top_hawaii,Bottom_jeans,' + ','.join('Chain_' + t for t, b in CH)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'export_view.py')).read()
hook = '''
for _t, _b in CH:
    with bpy.data.libraries.load(_b, link=False) as (_s, _d): _d.objects = ['Chain_gold']
    _o = _d.objects[0]; bpy.context.scene.collection.objects.link(_o); _o.name = 'Chain_' + _t; _o.data.name = 'Chain_' + _t
    _o.parent = RIG; _o.matrix_parent_inverse.identity()
    for _m in _o.modifiers:
        if _m.type == 'ARMATURE': _m.object = RIG
    for _i, _m in enumerate(_o.data.materials): _m.name = _m.name.split('.')[0] + '_' + _t
for _o in list(bpy.data.objects):
    if _o.type == 'ARMATURE' and _o is not RIG: bpy.data.objects.remove(_o)
def g(d2, s): return math.exp'''
a = 'def g(d2, s): return math.exp'; assert src.count(a) == 1; src = src.replace(a, hook)
a = "o.name.startswith(('Hair_', 'Beard_', 'Hat_', 'Scalp_'))"; assert src.count(a) == 1; src = src.replace(a, "o.name.startswith(('Hair_', 'Beard_', 'Hat_', 'Scalp_', 'Chain_'))")
exec(compile(src, 'export_view.py', 'exec'))
