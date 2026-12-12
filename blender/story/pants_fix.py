# Raise the split between the pant legs. python3 -I pants_fix.py <in.blend> <out.blend>  env: UP (.05), ZC crotch (.72), OUT inner push (.006)
import bpy,sys,os,numpy as np
E_=lambda k,d:float(os.environ.get(k,d))
UP,ZC,OUTP,XW=E_('UP',.05),E_('ZC',.72),E_('OUT',.006),E_('XW',.075)
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);o=bpy.data.objects['Bottom_jeans']
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
P=np.array([v.co[:] for v in o.data.vertices]);x,z=P[:,0],P[:,2]
wx=1-ss(0,XW,np.abs(x))
ZB,ZT=ZC-.30,E_('ZT',1.05)
g=np.where(z<ZC,UP*ss(ZB,ZC,z),UP*(1-ss(ZC,ZT,z)))
P[:,2]=z+wx*g
# open the inner thighs a little where the new split is
wo=(1-ss(.02,.06,np.abs(x)))*ss(ZC-.20,ZC-.05,z)*(1-ss(ZC+.02,ZC+UP,z))
P[:,0]=x+np.sign(x)*OUTP*wo
# smooth the moved area so no creases form
mv=((np.abs(wx*g)>1e-4)|(wo>1e-3))&(P[:,2]>ZC+UP+E_('SMZ',.01))
nb=[set() for _ in P]
for e in o.data.edges:a,b=e.vertices;nb[a].add(b);nb[b].add(a)
for it in range(int(E_('SM',6))):
    Q=P.copy()
    for i in np.where(mv)[0]:
        if nb[i]:Q[i]=P[i]+E_('LAM',.35)*(P[list(nb[i])].mean(0)-P[i])
    # keep it mirror-even across x=0 by not drifting x sign
    P=Q
for v,p in zip(o.data.vertices,P):v.co=p
print('moved',(np.abs(wx*g)>1e-4).sum())
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
