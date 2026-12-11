import numpy as np
p=mv['param'](P,g,0.5); P.apply(p)
setkeys(rig,move,gk,0.5); co=posed(body); gn={}
for g_ in body.vertex_groups: gn[g_.index]=g_.name
fv=[]
for v in body.data.vertices:
    w_=0
    for g_ in v.groups:
        n_=gn[g_.group]
        if n_.endswith('.L') and n_.startswith(('foot','toe')): w_+=g_.weight
    if w_>0.6: fv.append(co[v.index])
fv=np.array(fv); print('B footL verts min',fv.min(0).round(3),'max',fv.max(0).round(3),flush=True)
for y0 in (0.47,0.50,0.55,0.60,0.65,0.70):
    s=fv[abs(fv[:,1]-y0)<0.012]
    if len(s): print('B slice y',y0,'x',s[:,0].min().round(3),s[:,0].max().round(3),'z',s[:,2].min().round(3),s[:,2].max().round(3),'z at xmax',s[s[:,0].argmax(),2].round(3),flush=True)
tr=BVHTree.FromPolygons(co,ST['tree_polys']['L'])
for f in range(1,6):
    best=None
    for i in ST['fing']['L'][f]:
        loc,nor,fi,dist=tr.find_nearest(co[i],0.08)
        if loc is not None and (best is None or dist<best[0]): best=(dist,co[i].copy(),loc.copy())
    if best: print('B finger',f,round(best[0]*1000,1),[round(x,3) for x in best[1]],'->',[round(x,3) for x in best[2]],flush=True)
