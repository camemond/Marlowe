"""p101 (Cam, 18 Dec): with the coyote jacket on, the body also wears Coy_back (export3d: blender/marksman/coyote/coy_back_key.py),
which pulls the back and shoulders in where they came out through the jacket in the bow draw."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '3d-test/template.html'
s = open(P, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
rep("  /* coyote arm guard (p65): the bracer has Fit_<top> keys",
    "  /* p101: the coyote jacket's own body key on top of Fit_track (the back came through it in the bow draw) */\n"
    "  {const coy=Object.values(eq||{}).includes('coy_jacket');root.traverse(o=>{if(o.morphTargetDictionary&&(o.name==='Head'||(o.parent&&o.parent.name==='Head'))){const i=o.morphTargetDictionary.Coy_back;if(i!==undefined)o.morphTargetInfluences[i]=coy?1:0;}});}\n"
    "  /* coyote arm guard (p65): the bracer has Fit_<top> keys")
open(P, 'w', encoding='utf-8').write(s); print('p101 ok')
