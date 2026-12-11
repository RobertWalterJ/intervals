import mathutils
import joint_limits as JL
vgi={}
for g_ in body.vertex_groups: vgi[g_.name]=g_.index
SETS={}
for key,names in (('tor',['spine01','spine02','spine03','spine04','spine05','breast.L','breast.R']),('L',['upperleg01.L','upperleg02.L','lowerleg01.L','lowerleg02.L']),('R',['upperleg01.R','upperleg02.R','lowerleg01.R','lowerleg02.R'])):
    ix=[]
    for n_ in names:
        if n_ in vgi: ix.append(vgi[n_])
    s=set()
    for v_ in body.data.vertices:
        for gg in v_.groups:
            if gg.group in ix and gg.weight>0.5: s.add(v_.index)
    SETS[key]=s
print('PENSIZES',len(SETS['tor']),len(SETS['L']),len(SETS['R']),flush=True)
polys=[]
for f in body.data.polygons:
    ok=True
    for i in f.vertices:
        if i not in SETS['tor']: ok=False
    if ok: polys.append(tuple(f.vertices))
worst=9000.0
for e_ in (0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0):
    p=mv['param'](P,g,e_); lg={}; fix_hands(P,body,rig,move,gk,p,e_,lg)
    bpy.context.view_layer.update(); co=posed(body)
    bt=mathutils.bvhtree.BVHTree.FromPolygons(list(co),polys)
    res={}
    for sd in 'LR':
        hj=P.head('upperleg01.'+sd); mn=9.0; mf=9.0; wi=-1; wd=0.0
        for i in SETS[sd]:
            loc,nor,idx,dist=bt.find_nearest(co[i])
            if loc is None: continue
            dd=dist if dist>=0.05 else (dist if nor.dot(co[i]-loc)>=0 else -dist)
            hd_=(co[i]-hj).length
            if hd_<0.08:
                if dd<mn: mn=dd
            else:
                if dd<mf: mf=dd; wi=i; wd=hd_
        res[sd]=(round(mn*1000,1),round(mf*1000,1),round(wd*100,1),tuple(round(c,2) for c in co[wi]) if wi>=0 else None)
    jm=JL.measure(rig)
    print('PEN',e_,res,'hip',round(jm['hip_flex.L'],1),round(jm['hip_flex.R'],1),'knee',round(jm['knee_flex.L'],1),round(jm['knee_flex.R'],1),'elb',round(jm['elbow_flex.L'],1),round(jm['elbow_flex.R'],1),'abd',jm['hip_abd.L'],jm['hip_abd.R'],flush=True)
    for sd in 'LR':
        if res[sd][1]<worst: worst=res[sd][1]
print('PENMIN_mm',worst,flush=True)
