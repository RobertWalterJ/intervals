# Plaster v3: adult proportions for Ana, sculpted garment edges in the same surface, hand poses with collision checks.
import sys,os,time,math,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,studio as S,pose,moves3d as M,render_v2 as R2
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
RAW='raw5'
GL={'split_squat':(0.08,0.18),'tibialis_raise':(0,0),'downward_dog':(0.5,0.62),'side_plank':(0,0),'pigeon':(0.4,0.5)}
ST={}
def garments(name,body,rig,co):
    J=S.joints(rig); base=name.split('_')[0]
    hip=J['upperleg01.L'][0].z; knee=J['lowerleg01.L'][0].z; ank=J['foot.L'][0].z
    sh=J['upperarm01.L'][0]; el=J['lowerarm01.L'][0]; wr=J['wrist.L'][0]; nk=J['neck01'][0]; hd=J['head'][0]
    def arm_d(p):
        q=V((abs(p.x),p.y,p.z)); a=V((abs(sh.x),sh.y,sh.z+0.005)); e=V((abs(el.x),el.y,el.z))
        return min(S.seg_dist(q,a,e),S.seg_dist(q,e,V((abs(wr.x)+0.1,wr.y-0.1,wr.z-0.1))))
    def neck_d(p,r=0.068,scoop=0.078,drop=0.0):
        return min(S.seg_dist(p,V((0,nk.y,nk.z-0.02)),V((0,hd.y,hd.z+0.3)))-r,(p-V((0,nk.y-0.075,nk.z+0.005-drop))).length-scoop,nk.z+0.04-p.z)
    if base=='kai':
        waist=hip+0.105; hem=hip-(hip-knee)*0.42; th=hip+0.035
        f2=lambda p: min(waist-p.z,p.z-hem,0.3-abs(p.x))
        f1=lambda p: min(p.z-th,arm_d(p)-0.066,neck_d(p),0.3-abs(p.x))
    else:
        waist=hip+0.125; hem=ank+0.075; bh=ST['tipz']-(0.085 if os.environ.get('V3') else 0.092)
        f2=lambda p: min(waist-p.z,p.z-hem,0.3-abs(p.x))
        f1=lambda p: min(p.z-bh,arm_d(p)-0.060,neck_d(p,0.066,0.088,0.02),0.3-abs(p.x))
    bi=body.vertex_groups['body'].index
    isb=[any(g.group==bi for g in v.groups) for v in body.data.vertices]
    for nm,f in (('h1',f1),('h2',f2)):
        a=body.data.attributes.new(nm,'FLOAT','POINT')
        a.data.foreach_set('value',[max(-0.05,min(0.05,f(co[i]))) if isb[i] else -0.05 for i in range(len(co))])
def clay_bump():
    m=bpy.data.materials.get('claymat') or S.clay_mat(); nt=m.node_tree; N=nt.nodes; L=nt.links
    if N.get('hembump'): return
    def mr(src,a,b,lo,hi):
        n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'
        n.inputs['From Min'].default_value=a; n.inputs['From Max'].default_value=b; n.inputs['To Min'].default_value=lo; n.inputs['To Max'].default_value=hi
        L.new(src,n.inputs['Value']); return n.outputs[0]
    def mt(op,a,b):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L.new(x,n.inputs[i])
        return n.outputs[0]
    tot=None
    for nm in ('h1','h2'):
        at=N.new('ShaderNodeAttribute'); at.attribute_name=nm; d=at.outputs['Fac']
        step=mr(d,-0.004,0.006,0.0,0.0040)                       # garment thickness
        ridge=mt('MULTIPLY',mr(d,-0.002,0.007,0.0,0.0030),mr(d,0.011,0.024,1.0,0.0))   # soft raised hem
        h=mt('ADD',step,ridge); tot=h if tot is None else mt('ADD',tot,h)
    b=N.new('ShaderNodeBump'); b.name='hembump'; b.inputs['Strength'].default_value=1.0; b.inputs['Distance'].default_value=1.0
    L.new(tot,b.inputs['Height']); L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
def prep(name,body,rig):
    gk=R2.prep(name,body,rig); base=name.split('_')[0]
    if not os.environ.get('V3'): body.data.shape_keys.key_blocks['relax'].value=0.0
    co,no=S.rest_mesh(body); J=S.joints(rig)
    bi=body.vertex_groups['body'].index; z0=J['spine02'][0].z; z1=J['neck01'][0].z-0.05
    isb=[any(g.group==bi for g in v.groups) for v in body.data.vertices]
    cand=[i for i,p in enumerate(co) if isb[i] and z0<p.z<z1 and 0.04<p.x<0.17]
    tip=co[min(cand,key=lambda i:co[i].y)]; ST['tipz']=tip.z
    ST['grav']=[]
    hr=bpy.data.objects.get(base+'.short04')
    if hr:
        # keep the hair cap close to the scalp so no loose card strands stick out at the nape
        from mathutils.kdtree import KDTree
        idx=[i for i in range(len(co)) if isb[i] and co[i].z>J['neck01'][0].z]
        kd=KDTree(len(idx))
        for i in idx: kd.insert(co[i],i)
        kd.balance(); bm=bmesh.new(); bm.from_mesh(hr.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if kd.find(v.co)[2]>0.013 or v.co.z<J['head'][0].z+0.035],context='VERTS'); bm.to_mesh(hr.data); bm.free()
    if base=='ana':
        # bust settles a little with gravity in each pose
        for ax in range(3):
            k=body.shape_key_add(name='bg%d'%ax,from_mix=False); k.slider_min=-2; k.slider_max=2
            for i,p in enumerate(co):
                if not isb[i]: continue
                d=(V((abs(p.x),p.y,p.z))-tip).length; w=1-S.ss(0.02,0.095,d)
                if w>0.003 and p.y<tip.y+0.09:
                    o=V((0,0,0)); o[ax]=0.011*w; k.data[i].co=k.data[i].co+o
            ST['grav'].append(k)
    mi=[i for i,sl in enumerate(body.material_slots) if sl.material and 'nipple' in sl.material.name]
    if mi:
        bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
        sel=set(v.index for f in bm.faces if f.material_index in mi for v in f.verts)
        ST['nip']=set(sel)
        for r in range(5 if os.environ.get('V3') else 3): sel|=set(e.other_vert(bm.verts[i]).index for i in list(sel) for e in bm.verts[i].link_edges)
        pos={i:co[i].copy() for i in range(len(co))}
        for it in range(400):
            pos.update({i:sum((pos[e.other_vert(bm.verts[i]).index] for e in bm.verts[i].link_edges),V())/len(bm.verts[i].link_edges) for i in sel})
        bm.free(); k=body.shape_key_add(name='relax2',from_mix=False)
        for i in sel: k.data[i].co=k.data[i].co+(pos[i]-co[i])
        k.value=1.0; print('nipple verts',len(sel),flush=True)
        ST['r2']={i:pos[i]-co[i] for i in sel}
    if base=='kai':
        body.data.shape_keys.key_blocks['relax2'].value=0.0
        bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
        nb=lambda i:[e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges]
        cap=set(ST['nip']); cap|=set(j for i in list(cap) for j in nb(i))
        p0={i:co[i].copy() for i in cap|set(j for i in cap for j in nb(i))}
        for it in range(200): p0.update({i:sum((p0[j] for j in nb(i)),V())/len(nb(i)) for i in cap})
        bm.free(); k=body.shape_key_add(name='cap',from_mix=False)
        for i in cap: k.data[i].co=k.data[i].co+(p0[i]-co[i])
        k.value=1.0
    if base=='ana' and not os.environ.get('V3'):
        # one continuous compressive top: bridge the valley between the two forms
        co0=co; body.data.shape_keys.key_blocks['relax2'].value=0.0
        bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
        nb=lambda i:[e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges]
        cap=set(ST['nip']); cap|=set(j for i in list(cap) for j in nb(i))
        p0={i:co0[i].copy() for i in range(len(co0))}
        for it in range(200): p0.update({i:sum((p0[j] for j in nb(i)),V())/len(nb(i)) for i in cap})
        k=body.shape_key_add(name='join',from_mix=False); reg=[]; pos={}
        tipy=min(p0[i].y for i in cap)
        for i,p in p0.items():
            if not isb[i] or abs(p.x)>tip.x*2.0 or not (tip.z-0.11<p.z<tip.z+0.11) or p.y>tip.y+0.12: continue
            reg.append(i)
            yb=tipy+0.012+((p.z-tip.z)/0.08)**2*0.05; w=1-S.ss(tip.x*0.7,tip.x*1.0,abs(p.x))
            pos[i]=V((p.x,p.y+w*(min(p.y,yb)-p.y),p.z))
        rs=set(reg); inner=[i for i in reg if all(j in rs for j in nb(i))]
        for it in range(6):
            pos.update({i:pos[i].lerp(sum((pos[j] for j in nb(i)),V())/len(nb(i)),0.5) for i in inner})
        bm.free()
        for i in reg: k.data[i].co=k.data[i].co+(pos[i]-co0[i])
        k.value=1.0; co=co0
        chk,_=S.rest_mesh(body); print('CHEST miny before',round(min(co0[i].y for i in reg),4),'cap',round(tipy,4),'after',round(min(chk[i].y for i in reg),4),'r2n',len(ST['r2']),len(reg),flush=True)
    garments(name,body,rig,co)
    # vertex sets for the hand checks
    gi={g.index:g.name for g in body.vertex_groups}
    def wsum(v,pred): return sum(g.weight for g in v.groups if pred(gi[g.group]))
    ST['hand']={}; ST['fing']={}; ST['tree_polys']={}
    for sd in 'LR':
        ish=lambda n:n.endswith('.'+sd) and (n.startswith('wrist') or n.startswith('metacarpal') or n.startswith('finger'))
        isa=lambda n:ish(n) or (n.endswith('.'+sd) and n.startswith('lowerarm'))
        ST['hand'][sd]=[v.index for v in body.data.vertices if isb[v.index] and wsum(v,ish)>0.6]
        ST['fing'][sd]={f:[v.index for v in body.data.vertices if isb[v.index] and wsum(v,lambda n:n.endswith('.'+sd) and n.startswith('finger%d-'%f))>0.5] for f in range(1,6)}
        ex=set(v.index for v in body.data.vertices if wsum(v,isa)>0.03)
        ST['tree_polys'][sd]=[tuple(p.vertices) for p in body.data.polygons if all(isb[i] and i not in ex for i in p.vertices)]
    ST['bodyidx']=[i for i in range(len(co)) if isb[i]]
    ST['armset']=set(v.index for v in body.data.vertices if wsum(v,lambda n:n.startswith(('wrist','metacarpal','finger','lowerarm','upperarm')))>0.3)
    ST['wallc']={}
    return gk
def posed(body):
    st=[(m,m.show_viewport) for m in body.modifiers if m.type in('MASK','SUBSURF')]
    for m,_ in st: m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=body.evaluated_get(dg); me=ev.to_mesh()
    co=[ev.matrix_world@v.co for v in me.vertices]; ev.to_mesh_clear()
    for m,v in st: m.show_viewport=v
    return co
def setkeys(rig,move,gk,e):
    gk.value=GL[move][0]+(GL[move][1]-GL[move][0])*e
    if ST['grav']:
        bpy.context.view_layer.update()
        pb=rig.pose.bones['spine02']; D=(rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()).to_3x3()
        gl=D.inverted()@V((0,0,-1)); off=gl-V((0,0,-1))
        for ax in range(3): ST['grav'][ax].value=off[ax]*0.55
def clearance(co,sd,idx):
    tr=BVHTree.FromPolygons(co,ST['tree_polys'][sd]); best=(0.08,None,None)
    for i in idx:
        loc,nor,fi,dist=tr.find_nearest(co[i],0.08)
        if loc is None: continue
        s=dist if (co[i]-loc).dot(nor)>=0 else -dist
        if s<best[0]: best=(s,nor.copy(),i)
    return best
def fix_hands(P,body,rig,move,gk,p,e,log,bisect=True):
    for sd in 'LR':
        arm=p['arms'][sd]; hand=ST['hand'][sd]; fg=ST['fing'][sd]
        fset=set(i for f in range(1,6) for i in fg[f]); palm=[i for i in hand if i not in fset]
        def shift(vec):
            if 'wrist' in arm: arm['wrist']=V(arm['wrist'])+vec
            else:
                Lr=P.L[sd]['upper']+P.L[sd]['fore']
                arm['upper']=V(arm['upper']).normalized()+vec/Lr; arm['fore']=V(arm['fore']).normalized()+vec/Lr
        def ev():
            P.apply(p); setkeys(rig,move,gk,e); return posed(body)
        for it in range(18):
            co=ev(); moved=False
            zmin=min(co[i].z for i in hand)
            if arm.get('planted'):
                if abs(zmin-0.0015)>0.0007: shift(V((0,0,0.0015-zmin))); moved=True
            elif zmin<0.001: shift(V((0,0,0.002-zmin))); moved=True
            if ST.get('wall'):
                hs=set(hand); ys=sorted(co[i].y for i in ST['bodyidx'] if co[i].z>0.6 and i not in ST['armset'])
                wy=ys[int(len(ys)*0.995)]; hy=max(co[i].y for i in hand); ST['wallc'][sd]=wy-hy
                if wy-hy<0.004: shift(V((0,-(0.006-(wy-hy)),0))); moved=True
            m,n,_=clearance(co,sd,palm if arm.get('contact') else hand)
            if n is not None and arm.get('planted'):
                n=V((n.x,n.y,0)); n=n.normalized() if n.length>0.15 else V((1 if sd=='L' else -1,0,0))
            if n is not None:
                if arm.get('contact'):
                    if m<0.001 or (bisect and m>0.004): shift(n*(0.0025-m)*0.9); moved=True
                elif m<0.003: shift(n*(0.0045-m)); moved=True
            if not moved: break
        if arm.get('contact'):
            if bisect:
                arm['thumb']=-0.9; co=ev()
                if clearance(co,sd,fg[1])[0]<0.0015:
                    lo=-0.9; hi=0.5
                    for it in range(6):
                        arm['thumb']=(lo+hi)/2; co=ev()
                        if clearance(co,sd,fg[1])[0]<0.0015: lo=arm['thumb']
                        else: hi=arm['thumb']
                    arm['thumb']=hi
                lo=55.0; hi=125.0
                for it in range(7):
                    q=(lo+hi)/2; arm['fc']=(q,q,q,q); co=ev()
                    m=min(clearance(co,sd,fg[f])[0] for f in range(2,6))
                    if m<0.0015: hi=q
                    else: lo=q
                arm['fc']=(lo,lo,lo,lo)
            for it in range(6):
                co=ev(); m,n,_=clearance(co,sd,hand)
                if m>=0.001 or n is None: break
                shift(n*(0.002-m))
        co=ev(); m,n,_=clearance(co,sd,hand); zmin=min(co[i].z for i in hand)
        if ST.get('wall'): log[sd+'_wall_mm']=round(ST['wallc'][sd]*1000,1)
        log[sd]=dict(body_mm=round(m*1000,1) if n is not None else None,floor_mm=round(zmin*1000,1),thumb=arm.get('thumb'),fc=[round(x) for x in arm.get('fc',())],curl=arm.get('curl',90))
        c=sum((co[i] for i in hand),V())/len(hand)
        ST.setdefault('hc',{})[(e,sd)]=(c,n.copy() if (n is not None and m<0.03) else None)
def main(move,ts,size,samples,settings,tag):
    mv=M.MOVES[move]; name=mv['char']
    if os.environ.get('V3'): name='ana_v3'
    if name=='kai' and os.environ.get('KAI'): name=os.environ['KAI']
    if tag=='r' and os.environ.get('REFCHAR'): name=os.environ['REFCHAR']
    body,rig=S.load(name)
    S.muscle_attr(body,rig,mv['mus'])
    g=0.0 if name.endswith('bare') else 0.013
    gk=prep(name,body,rig); clay_bump()
    P=pose.Poser(rig); ks=mv['fn'](P,g)
    if mv.get('solve'): ks=[mv['solve'](P,k,g) for k in ks]
    PIN=None
    if mv.get('pin'):
        PIN=mv['pin_ref'](P,ks[1]); ks=[mv['pin'](P,k,PIN) for k in ks]
    ST['wall']=bool(mv.get('wall'))
    if move=='side_plank':
        for k in ks: k['arms']['L']['unsplay']=1.28
    rep={}
    for i,k in enumerate(ks):
        rep['start' if i==0 else 'peak']={}; fix_hands(P,body,rig,move,gk,k,float(i),rep['start' if i==0 else 'peak'])
    print('HANDS',move,json.dumps(rep),flush=True)
    json.dump(dict(rep=rep,dbg={k:v for k,v in getattr(P,'dbg',{}).items()}),open(f'{S.HERE}/hands_{move}.json','w'))
    FR={}
    def setpose(t):
        e=0.5-0.5*math.cos(math.pi*t)
        if t<=0 or t>=1: p=ks[int(t)]
        else:
            key=round(t,4)
            if key not in FR:
                p=pose.lerp(ks[0],ks[1],e); lg={}
                if PIN: p=mv['pin'](P,p,PIN)
                for sd in 'LR':
                    a0,a1=ks[0]['arms'][sd],ks[1]['arms'][sd]
                    if 'wrist' in a0 and 'wrist' in a1 and a0.get('planted') and (V(a0['wrist'])-V(a1['wrist'])).length>0.3:
                        # a planted hand that travels far lifts off and arcs over instead of sliding through the leg
                        arm=p['arms'][sd]; arm.pop('planted',None); arm['wrist']=V(arm['wrist'])+V((0,0,0.16*math.sin(math.pi*e)))
                fix_hands(P,body,rig,move,gk,p,e,lg,bisect=False); FR[key]=p
                print('MID',move,key,json.dumps(lg),flush=True)
            p=FR[key]
        P.apply(p); setkeys(rig,move,gk,e)
        bpy.context.view_layer.update(); R2.tail(rig)
    if tag=='c':
        out={}
        for t in ts:
            setpose(t); bpy.context.view_layer.update(); co=posed(body); r={}
            for bn in ('foot.L','foot.R','toe2-1.L','toe2-1.R','lowerleg01.L','lowerleg01.R','upperleg01.L','upperleg01.R','wrist.L','wrist.R','lowerarm01.L','lowerarm01.R','upperarm01.L','upperarm01.R','head','spine05','neck01'):
                pb=rig.pose.bones[bn]; r[bn]=[round(x,4) for x in (rig.matrix_world@pb.head)]
                if bn.startswith('toe'): r[bn+'_tail']=[round(x,4) for x in (rig.matrix_world@pb.tail)]
            for sd in 'LR':
                gi=body.vertex_groups['foot.'+sd].index; ti=[body.vertex_groups[n].index for n in body.vertex_groups.keys() if n.startswith('toe') and n.endswith('.'+sd)]
                fv=[v.index for v in body.data.vertices if any(g.group==gi and g.weight>0.5 for g in v.groups)]
                tv=[v.index for v in body.data.vertices if sum(g.weight for g in v.groups if g.group in ti)>0.5]
                hl=min(fv,key=lambda i:co[i].z); r['heelmin.'+sd]=[round(x,4) for x in co[hl]]
                r['heelback.'+sd]=round(min(co[i].z for i in fv),4); r['toemin.'+sd]=round(min(co[i].z for i in tv),4) if tv else None
            fs_=set(v.index for v in body.data.vertices if any(body.vertex_groups[g.group].name.startswith(('foot','toe')) and g.weight>0.3 for g in v.groups))
            r['bodymin']=round(min(co[i].z for i in ST['bodyidx'] if i not in ST['armset'] and i not in fs_),4)
            r['kneeang.L']=round(math.degrees((V(r['upperleg01.L'])-V(r['lowerleg01.L'])).angle(V(r['foot.L'])-V(r['lowerleg01.L']))),1); r['kneeang.R']=round(math.degrees((V(r['upperleg01.R'])-V(r['lowerleg01.R'])).angle(V(r['foot.R'])-V(r['lowerleg01.R']))),1)
            r['elbow.L']=round(math.degrees((V(r['upperarm01.L'])-V(r['lowerarm01.L'])).angle(V(r['wrist.L'])-V(r['lowerarm01.L']))),1); r['elbow.R']=round(math.degrees((V(r['upperarm01.R'])-V(r['lowerarm01.R'])).angle(V(r['wrist.R'])-V(r['lowerarm01.R']))),1)
            out[round(t,4)]=r
        json.dump(out,open(f'{S.HERE}/motion_{move}.json','w')); return
    if tag=='r':
        # standing reference of the character: profile and three-quarter
        st=dict(hip=P.hip0+V((0,0,g)),legs={sd:dict(ankle=P.h('foot.'+sd)+V((0,0,g)),pole=(0,-1,0),foot=M.flat(P,sd)) for sd in 'LR'},arms={'L':M.hang(1),'R':M.hang(-1)})
        P.apply(st); setkeys(rig,move,gk,0.0); gk.value=0; bpy.context.view_layer.update(); R2.tail(rig)
        sc=S.scene('light',size,samples); pts=S.world_verts(body)
        for nm,a2 in (('profile',90),('threeq',40)):
            fr=S.autoframe(pts,a2,6,0.86); S.camera(fr[0],fr[1],a2,6)
            S.render_mask(f'{S.HERE}/{RAW}/ref-mask-{nm}{os.environ.get("V3","")}{os.environ.get("REFTAG","")}100.png'); S.render_clay(f'{S.HERE}/{RAW}/ref-claylight-{nm}{os.environ.get("V3","")}{os.environ.get("REFTAG","")}100.png')
        return
    if tag=='h':
        sc=S.scene('light',400,samples); tg,wd,az,el=mv['cam']
        for t in ([0.0,1.0] if move=='pigeon' else [1.0]):
            setpose(t)
            if mv.get('wall'): S.wall(body,'light')
            for sd in 'LR':
                c,n=ST['hc'][(t,sd)]
                dg=bpy.context.evaluated_depsgraph_get(); views=[]
                for da,e2 in ((0,el),(45,14),(-45,14),(90,14),(-90,14),(135,14),(-135,14),(180,14),(0,50),(90,50),(-90,50),(180,50)):
                    a_=math.radians(az+da); e_=math.radians(e2); d=V((math.sin(a_)*math.cos(e_),-math.cos(a_)*math.cos(e_),math.sin(e_)))
                    hit,loc,*_r=bpy.context.scene.ray_cast(dg,c+d*3.0,-d)
                    if (not hit) or (loc-c).length<0.05: views.append(('ab'[len(views)],az+da,e2))
                    if len(views)==2: break
                for vn,a2,e2 in views:
                    S.camera(c,0.30,a2,e2); n_=f'h{sd}{vn}{int(t*100):03d}'
                    S.render_mask(f'{S.HERE}/{RAW}/{move}-mask-{n_}.png'); S.render_clay(f'{S.HERE}/{RAW}/{move}-claylight-{n_}.png')
        return
    for si,setting in enumerate(settings):
        sc=S.scene(setting,size,samples); tg,wd,az,el=mv['cam']
        if si==0:
            pts=[]
            for k in ks:
                P.apply(k); pts+=S.world_verts(body)
            fr=S.autoframe(pts,az,el,mv.get('fill',0.78))
        S.camera(fr[0],fr[1],az,el)
        if os.environ.get('E_AZ'):
            az2,el2=float(os.environ['E_AZ']),float(os.environ.get('E_EL',8)); fr2=S.autoframe(pts,az2,el2,0.8); S.camera(fr2[0],fr2[1],az2,el2)
        for t in ts:
            setpose(t)
            if mv.get('wall'): S.wall(body,setting)
            n=f'{tag}{int(round(t*100)):03d}'; t0=time.time()
            if os.environ.get('SKIP') and os.path.exists(f'{S.HERE}/{RAW}/{move}-clay{setting}-{n}.png'): continue
            if si==0: S.render_mask(f'{S.HERE}/{RAW}/{move}-mask-{n}.png')
            S.render_clay(f'{S.HERE}/{RAW}/{move}-clay{setting}-{os.environ.get("E_AZ","")}{n}.png')
            print('rendered',move,setting,n,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]; main(a[0],[float(x) for x in a[1].split(',')],int(a[2]),int(a[3]),a[4].split(','),a[5])
