"""p64c (17 Dec 2026): standing still with the machete plays the pipe's hold (Hold_pipe): the machete has the pipe's grip, so
no new clip is keyed (the animations are final)."""
T = '3d-test/template.html'; t = open(T, encoding='utf-8').read()
a = "  const k=(w==='slingshot'&&(am==='washers'||am==='nuts'))||(w==='rocket'&&am==='bearings')?am:w;\n"
assert t.count(a) == 1
t = t.replace(a, "  const k=(w==='slingshot'&&(am==='washers'||am==='nuts'))||(w==='rocket'&&am==='bearings')?am:w==='machete'?'pipe':w;\n")
open(T, 'w', encoding='utf-8').write(t); print('p64c ok')
