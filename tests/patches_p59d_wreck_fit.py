"""p59d (17 Dec 2026): the pickups' footprints match their models (upright 7.3 x 2.3 m, on its side with the spilled load
8 x 3.5 m), and the page centres each model on its footprint (the models' origins are not at their middles)."""
def rep(s, a, b):
    assert s.count(a) == 1, a[:90]; return s.replace(a, b)
P = 'index.html'; h = open(P, encoding='utf-8').read()
h = rep(h, " TW(99,79,{x2:103,y2:80,v:0,", " TW(98,78,{x2:104,y2:79,v:0,")
h = rep(h, " TW(99,82,{x2:104,y2:83,v:1,", " TW(98,81,{x2:104,y2:83,v:1,")
open(P, 'w', encoding='utf-8').write(h)
T = '3d-test/template.html'; t = open(T, encoding='utf-8').read()
t = rep(t, "const o=g.scene;o.position.set(cx_(p),base(p),cz_(p));o.scale.setScalar(S/1.15);\n",
        "const o=g.scene;o.position.set(cx_(p),base(p),cz_(p));o.scale.setScalar(S/1.15);\n"
        "    o.updateMatrixWorld(true);{const c=new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3());o.position.x+=cx_(p)-c.x;o.position.z+=cz_(p)-c.z;}\n")
open(T, 'w', encoding='utf-8').write(t); print('p59d ok')
