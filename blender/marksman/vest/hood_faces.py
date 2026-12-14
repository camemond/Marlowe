# shared: the hoodie's hood. The hood (and its drawstrings) are loose parts of Top_hooded lying on the upper back,
# whole above z 1.25 (the body of the hoodie reaches down to the hem).
def hood_faces(o):
    if o.name != 'Top_hooded': return set()
    me = o.data; vz = [(o.matrix_world @ v.co).z for v in me.vertices]
    vf = {}
    for p in me.polygons:
        for v in p.vertices: vf.setdefault(v, []).append(p.index)
    seen = set(); out = set()
    for p in me.polygons:
        if p.index in seen: continue
        st = [p.index]; comp = []; seen.add(p.index)
        while st:
            f = st.pop(); comp.append(f)
            for v in me.polygons[f].vertices:
                for g in vf[v]:
                    if g not in seen: seen.add(g); st.append(g)
        if min(vz[v] for f in comp for v in me.polygons[f].vertices) > 1.25: out |= set(comp)
    return out
