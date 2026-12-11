import math
HSRC=open('/home/claude/work/blender/heads.py').read();exec(HSRC[:HSRC.index("# light, camera")])
exec(HSRC[HSRC.index("# light, camera"):HSRC.index("HD=[]")])
HS=[]
for i,m in enumerate(('flat','smile')):
    P=dict(HEADS[1]);P['mouth']=m;k=P['k'];ctr=V((0,-.005,1.548+P['s'][2]*k*.98-.04))
    h=make_head(P,ctr);HS.append(h)
    for o in HS:o.hide_render=o is not h
    print('HEAD',m,tris(h))
    for a in(0,25,90):shoot(OUT+'mouth_%s_%d.png'%(m,a),V((0,-.02,ctr.z-.03)),.36,a,(420,420),88)
