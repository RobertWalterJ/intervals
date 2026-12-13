# Plaster v3: adult proportions for Ana, sculpted garment edges in the same surface, hand poses with collision checks.
import sys,os,time,math,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,studio as S,pose,moves3d as M,render_v2 as R2
import moves7,moves8,moves9
try: import moves10
except Exception as _ex10: print('MOVES10 import failed',repr(_ex10),flush=True)
try: import moves11
except Exception as _ex11: print('MOVES11 import failed',repr(_ex11),flush=True)
try: import moves12
except Exception as _ex12: print('MOVES12 import failed',repr(_ex12),flush=True)
try: import moves13
except Exception as _ex13: print('MOVES13 import failed',repr(_ex13),flush=True)
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
Rx_=pose.Rx
RAW=os.environ.get('RAW','raw6')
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
def render_ao(path):
    """Ambient occlusion alone (material override), for separating overlapping forms in the app copies."""
    sc=bpy.context.scene; vl=bpy.context.view_layer
    m=bpy.data.materials.get('aomat')
    if not m:
        m=bpy.data.materials.new('aomat'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
        ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=16; ao.inputs['Distance'].default_value=0.22
        em=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(ao.outputs['AO'],em.inputs['Color']); nt.links.new(em.outputs[0],o.inputs['Surface'])
    old=(sc.cycles.samples,sc.view_settings.exposure,sc.view_settings.view_transform,sc.view_settings.look)
    hid=[o for o in bpy.data.objects if ('eyebrow' in o.name or 'eyelash' in o.name) and not o.hide_render]
    for o in hid: o.hide_render=True
    fl=bpy.data.objects['st_floor']; fl.is_shadow_catcher=False       # the floor occludes too, so feet and hands ground
    vl.material_override=m; sc.cycles.samples=24; sc.view_settings.exposure=0; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    vl.material_override=None; fl.is_shadow_catcher=True
    for o in hid: o.hide_render=False
    sc.cycles.samples,sc.view_settings.exposure,sc.view_settings.view_transform,sc.view_settings.look=old
def render_aux(path,kind):
    """Camera-space normals (rgb = n*0.5+0.5) or depth (grey = (z-zc+2)/4, zc = camera distance to its target), 16-bit, raw."""
    sc=bpy.context.scene; vl=bpy.context.view_layer; nm='aux_'+kind
    m=bpy.data.materials.get(nm)
    if not m:
        m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
        em=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],o.inputs['Surface'])
        if kind=='normal':
            g=nt.nodes.new('ShaderNodeNewGeometry'); vt=nt.nodes.new('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='WORLD'; vt.convert_to='CAMERA'
            ma=nt.nodes.new('ShaderNodeVectorMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=(0.5,0.5,0.5); ma.inputs[2].default_value=(0.5,0.5,0.5)
            nt.links.new(g.outputs['Normal'],vt.inputs[0]); nt.links.new(vt.outputs[0],ma.inputs[0]); nt.links.new(ma.outputs[0],em.inputs['Color'])
        else:
            cd=nt.nodes.new('ShaderNodeCameraData'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.name='zr'
            mr.inputs['To Min'].default_value=0; mr.inputs['To Max'].default_value=1
            nt.links.new(cd.outputs['View Z Depth'],mr.inputs['Value']); nt.links.new(mr.outputs[0],em.inputs['Color'])
    if kind=='depth':
        zc=(sc.camera.location-ST['camtarget']).length; mr=m.node_tree.nodes['zr']; mr.inputs['From Min'].default_value=zc-2; mr.inputs['From Max'].default_value=zc+2
    old=(sc.cycles.samples,sc.view_settings.exposure,sc.view_settings.view_transform,sc.view_settings.look,sc.cycles.use_denoising,sc.render.image_settings.color_depth)
    hid=[o for o in bpy.data.objects if ('eyebrow' in o.name or 'eyelash' in o.name) and not o.hide_render]
    for o in hid: o.hide_render=True
    fl=bpy.data.objects['st_floor']; fl.hide_render=True
    vl.material_override=m; sc.cycles.samples=8; sc.view_settings.exposure=0; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.cycles.use_denoising=False
    sc.render.image_settings.color_depth='16'
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    vl.material_override=None; fl.hide_render=False
    for o in hid: o.hide_render=False
    sc.cycles.samples,sc.view_settings.exposure,sc.view_settings.view_transform,sc.view_settings.look,sc.cycles.use_denoising,sc.render.image_settings.color_depth=old
def mask_std(path):
    sc=bpy.context.scene; old=(sc.view_settings.view_transform,sc.view_settings.look)
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    S.render_mask(path); sc.view_settings.view_transform,sc.view_settings.look=old
def app_light(sc):
    """App pass: same key from the upper left, softer fill, lower exposure and AgX so the plaster never clips."""
    sc.view_settings.view_transform='AgX'
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception as ex: print('LOOK',ex,flush=True)
    sc.view_settings.exposure=float(os.environ.get('APPEXP','-0.55')); sc.render.dither_intensity=0.0
    for n,k in (('st_fill',0.55),('st_top',0.6)):
        o=bpy.data.objects.get(n)
        if o: o.data.energy*=k
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=0.26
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
    gl_=M.MOVES[move].get('gl') or GL.get(move,(0,0)); gk.value=gl_[0]+(gl_[1]-gl_[0])*e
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
def fast_apply(P,p):
    """Pose with the meshes hidden from the viewport, so the many bone updates inside a pose do not each re-evaluate the mesh."""
    ob=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('st_') and not o.hide_viewport]
    for o in ob: o.hide_viewport=True
    try: P.apply(p)
    finally:
        for o in ob: o.hide_viewport=False
def fix_hands(P,body,rig,move,gk,p,e,log,bisect=True):
    for sd in 'LR':
        arm=p['arms'][sd]; hand=ST['hand'][sd]; fg=ST['fing'][sd]
        if arm.get('grip'):
            # a hooked hand settles onto what it holds: in along the palm normal until the palm side meets it, then down until the fingers rest on it
            med,dn=[V(x) for x in arm['gdirs']]; W0=[V(arm['wrist']).copy()]; arm['fc']=tuple(arm.get('gfc',(110,110,110,110)))
            palm_=[i for i in hand if i not in set(j for f in range(1,6) for j in fg[f])]
            def cl(a_,b_):
                arm['wrist']=W0[0]+med*a_+dn*b_; fast_apply(P,p); setkeys(rig,move,gk,e); return clearance(posed(body),sd,hand)[0]
            def ap():
                arm['wrist']=W0[0].copy(); fast_apply(P,p)
            def bis(f,lo,hi,tol):
                for it in range(7):
                    x=(lo+hi)/2
                    if f(x)>=tol: lo=x
                    else: hi=x
                return lo
            def align():
                # neutral wrist: the hand carries on along the forearm, palm still turned to what it holds
                if not arm.get('neutral'): return
                fd=(P.head('wrist.'+sd)-P.head('lowerarm01.'+sd)).normalized(); hn=V(arm['hand'][1]); hn=(hn-fd*hn.dot(fd)).normalized(); arm['hand']=(fd,hn)
            ck_=ST.setdefault('gripc',{}).get(sd); done_=False
            if arm.get('grip_reuse') and ck_:
                # the grip is rigid with the foot: reuse the settled offsets and finger curls, and only check the clearance
                arm['fc']=ck_[2]; W0[0]=W0[0]+med*(ck_[0]-0.006)+dn*(ck_[1]-0.006); ap(); align(); ap(); align()
                def bis4(f,lo,hi,tol):
                    for it in range(4):
                        x=(lo+hi)/2
                        if f(x)>=tol: lo=x
                        else: hi=x
                    return lo
                if cl(0,0)>=0.0015:
                    a_=bis4(lambda x:cl(x,0),0.0,0.014,0.0015); b_=bis4(lambda x:cl(a_,x),0.0,0.014,0.0015); m=cl(a_,b_)
                else: m=cl(-bis(lambda x:-cl(-x,-x)+0.003,0.0,0.03,0.0015),0)
                log[sd]=dict(body_mm=round(m*1000,1),reused=1); done_=True
            if not done_:
                c0=cl(0,0); tot=[0.0,0.0]
                for rnd,(ra,rb) in enumerate(((0.12,0.12),(0.03,0.03),(0.02,0.02))):
                    if rnd:
                        W0[0]=V(arm['wrist'])-med*ra*0.5-dn*rb*0.5; tot[0]-=ra*0.5; tot[1]-=rb*0.5; arm['fc']=tuple(arm.get('gfc',(110,110,110,110))); cl(0,0); align()
                    a_=bis(lambda x:cl(x,0),0.0,ra,0.002); b_=bis(lambda x:cl(a_,x),0.0,rb,0.0015); a_=bis(lambda x:cl(x,b_),max(a_-0.012,0.0),a_+0.02,0.0015); cl(a_,b_); tot[0]+=a_; tot[1]+=b_
                fc_=list(arm['fc'])
                for f in range(2,6):
                    gm_=arm.get('gfc_max',240); lo_,hi_=fc_[f-2],float(gm_[f-2] if isinstance(gm_,(tuple,list)) else gm_)
                    for it in range(7):
                        q_=(lo_+hi_)/2; fc_[f-2]=q_; arm['fc']=tuple(fc_); fast_apply(P,p); setkeys(rig,move,gk,e)
                        if clearance(posed(body),sd,fg[f])[0]>=0.0015: lo_=q_
                        else: hi_=q_
                    fc_[f-2]=lo_; arm['fc']=tuple(fc_)
                ST.setdefault('gripc',{})[sd]=(tot[0],tot[1],tuple(arm['fc']))
                P.apply(p); setkeys(rig,move,gk,e); co_=posed(body); m=clearance(co_,sd,hand)[0]; gap=(P.head('wrist.'+sd)-V(arm['wrist'])).length
                log[sd]=dict(fc=[round(x) for x in arm['fc']],body_mm=round(m*1000,1),start_mm=round(c0*1000,1),a=round(tot[0]*1000,1),b=round(tot[1]*1000,1),reach_gap_mm=round(gap*1000,1),
                             palm_mm=round(clearance(co_,sd,palm_)[0]*1000,1),fing_mm=[round(clearance(co_,sd,fg[f])[0]*1000,1) for f in range(1,6)])
            continue
        fset=set(i for f in range(1,6) for i in fg[f]); palm=[i for i in hand if i not in fset]
        def shift(vec):
            if 'wrist' in arm: arm['wrist']=V(arm['wrist'])+vec
            else:
                Lr=P.L[sd]['upper']+P.L[sd]['fore']
                arm['upper']=V(arm['upper']).normalized()+vec/Lr; arm['fore']=V(arm['fore']).normalized()+vec/Lr
        def ev():
            P.apply(p); setkeys(rig,move,gk,e); return posed(body)
        w0_=V(arm['wrist']).copy() if 'wrist' in arm else None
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
                    if m<0.001 or ((bisect or arm.get('grip')) and m>0.004): shift(n*(0.0025-m)*0.9); moved=True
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
        if bisect and w0_ is not None: arm['_shift']=V(arm['wrist'])-w0_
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
    P=pose.Poser(rig); ST['wall']=False
    def meas(p):
        P.apply(p); setkeys(rig,move,gk,0.0); co=posed(body); gi_={g_.index:g_.name for g_ in body.vertex_groups}
        fs_={}
        for v in body.data.vertices:
            for g_ in v.groups:
                n_=gi_[g_.group]
                if g_.weight>0.3 and n_.startswith(('foot','toe')): fs_[v.index]=n_[-1]
        if 'sets8' not in ST:
            lo_=set(); pv_=set()
            for v in body.data.vertices:
                wl=sum(g_.weight for g_ in v.groups if gi_[g_.group].startswith(('lowerleg','foot','toe'))); wp=sum(g_.weight for g_ in v.groups if gi_[g_.group].startswith(('root','pelvis','upperleg','spine05','spine04')))
                if wl>0.5: lo_.add(v.index)
                elif wp>0.5: pv_.add(v.index)
            ST['sets8']=(lo_,pv_)
        lo_,pv_=ST['sets8']; bi_=[i for i in ST['bodyidx'] if i not in ST['armset']]
        x8=dict(lower=min(co[i].z for i in bi_ if i in lo_),pelv=min(co[i].z for i in bi_ if i in pv_),upper=min(co[i].z for i in bi_ if i not in lo_ and i not in pv_),
                front=min(co[i].y for i in bi_),handL=min(co[i].z for i in ST['hand']['L']),handR=min(co[i].z for i in ST['hand']['R']))
        x8['trunk']=min(x8['pelv'],x8['upper'])
        return dict(x8,body=min(co[i].z for i in ST['bodyidx'] if i not in ST['armset'] and i not in fs_),
                    footL=min(co[i].z for i,s_ in fs_.items() if s_=='L'),footR=min(co[i].z for i,s_ in fs_.items() if s_=='R'),arm=min(co[i].z for i in ST['armset']))
    if mv.get('param'):
        if mv.get('calib'): mv['calib'](P,g,meas)
        if os.environ.get('DBG'): exec(open(os.environ['DBG']).read()); return
        ks=[mv['param'](P,g,0.0),mv['param'](P,g,1.0)]
    else: ks=mv['fn'](P,g)
    if mv.get('solve'): ks=[mv['solve'](P,k,g) for k in ks]
    PIN=None
    if mv.get('pin'):
        PIN=mv['pin_ref'](P,ks[1]); ks=[mv['pin'](P,k,PIN) for k in ks]
    def bodymin():
        fs_=set(v.index for v in body.data.vertices if any(body.vertex_groups[g_.group].name.startswith(('foot','toe')) and g_.weight>0.3 for g_ in v.groups))
        co=posed(body); return min(co[i].z for i in ST['bodyidx'] if i not in ST['armset'] and i not in fs_)
    if move=='side_plank':
        # the start rests on the floor: bend the trunk sideways until the hip just touches
        lo,hi=6.0,float(os.environ.get('SPMAX',40.0))      # side bend stays inside the 40 degree limit
        for it in range(9):
            M.SP_SIDE=(lo+hi)/2; k0=mv['pin'](P,mv['solve'](P,mv['fn'](P,g)[0],g),PIN); P.apply(k0); setkeys(rig,move,gk,0.0); bz=bodymin()
            print('PLANK side',round(M.SP_SIDE,2),'bodymin mm',round(bz*1000,1),flush=True)
            if bz>0.0015: lo=M.SP_SIDE
            else: hi=M.SP_SIDE
        M.SP_SIDE=lo; ks[0]=mv['pin'](P,mv['solve'](P,mv['fn'](P,g)[0],g),PIN)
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
        e=t if mv.get('cycle') else 0.5-0.5*math.cos(math.pi*t)
        if t<=0 or t>=1: p=ks[int(t)]
        else:
            key=round(t,4)
            if key not in FR:
                p=mv['param'](P,g,e) if mv.get('param') else pose.lerp(ks[0],ks[1],e); lg={}
                if PIN:
                    # legs keep their length while the body pivots (a straight lerp of the ankles would shorten them)
                    if 'legr' not in ST:
                        ST['legr']=[]
                        for k in ks:
                            P.apply(k); ST['legr'].append({sd:(V(k['legs'][sd]['ankle'])-P.head('upperleg01.'+sd)).length for sd in 'LR'})
                    P.apply(p)
                    for sd in 'LR':
                        H=P.head('upperleg01.'+sd); a=V(p['legs'][sd]['ankle']); L_=ST['legr'][0][sd]+(ST['legr'][1][sd]-ST['legr'][0][sd])*e
                        p['legs'][sd]['ankle']=H+(a-H).normalized()*L_
                    p=mv['pin'](P,p,PIN)
                if mv.get('step'):
                    Lg=P.L['L']['thigh']+P.L['L']['shin']; Aa=(P.L['L']['upper']+P.L['L']['fore'])*0.997; f0=(P.h('toe2-1.L')-P.h('foot.L')).normalized(); air={}
                    for sd in 'LR':
                        t0,t1=mv['step'][sd]; s_=(t-t0)/(t1-t0); s_=0.0 if s_<0.01 else 1.0 if s_>0.99 else s_; air[sd]=0<s_<1
                        b0,b1=V(ks[0]['legs'][sd]['ball']),V(ks[1]['legs'][sd]['ball']); sm=s_*s_*(3-2*s_)
                        p['legs'][sd]['ball']=b0.lerp(b1,sm)+V((0,0,0.07*math.sin(math.pi*s_)))
                    def alen(k): P.apply(k); return (P.head('upperarm01.L')-V(k['arms']['L']['wrist'])).length
                    if 'dogA' not in ST: ST['dogA']=(alen(ks[0]),alen(ks[1])); P.apply(ks[0]); ST['dogK']=P.head('lowerleg01.L').z
                    At=ST['dogA'][0]+(ST['dogA'][1]-ST['dogA'][0])*e; kz0=ST['dogK']
                    for it in range(60):
                        P.apply(p); ok=True
                        Wr=V(p['arms']['L']['wrist']); d=P.head('upperarm01.L')-Wr
                        if abs(d.length-At)>0.0005: p['hip']=V(p['hip'])+V((0,d.y,d.z)).normalized()*(At-d.length); ok=False; P.apply(p)   # arms stay straight
                        for sd in 'LR':
                            lg=p['legs'][sd]; a=V(lg['ball'])-(Rx_(lg['pitch'])@f0)*P.L[sd]['foot']; h=P.head('upperleg01.'+sd)
                            if (h-a).length>Lg*0.9985:
                                ok=False
                                if air[sd]: lg['ball']=V(lg['ball'])+(h-a).normalized()*((h-a).length-Lg*0.9985)
                                else: lg['pitch']=lg['pitch']+1.0
                        kz=min(P.head('lowerleg01.L').z,P.head('lowerleg01.R').z)
                        if kz<kz0-0.0005: p['hip']=V(p['hip'])+V((0,0,(kz0-kz)*0.8)); ok=False      # knees never sink below where they rest
                        if ok: break
                    print('STEP',key,it,[round(p['legs'][sd]['pitch'],1) for sd in 'LR'],air,flush=True)
                for sd in 'LR':
                    a0,a1=ks[0]['arms'][sd],ks[1]['arms'][sd]
                    if not mv.get('param') and 'wrist' in a0 and 'wrist' in a1 and a0.get('planted') and (V(a0['wrist'])-V(a1['wrist'])).length>0.3:
                        # a planted hand that travels far lifts off and arcs over instead of sliding through the leg
                        arm=p['arms'][sd]; arm.pop('planted',None); arm['wrist']=V(arm['wrist'])+V((0,0,0.16*math.sin(math.pi*e)))
                for sd in 'LR':
                    # a gripping hand keeps the grip found at the two ends of the loop
                    a0,a1=ks[0]['arms'][sd],ks[1]['arms'][sd]; arm=p['arms'][sd]
                    if 0 and arm.get('grip') and 'fc' in a0 and 'fc' in a1:
                        arm['fc']=tuple(x+(y-x)*e for x,y in zip(a0['fc'],a1['fc'])); arm['thumb']=a0.get('thumb',0)+(a1.get('thumb',0)-a0.get('thumb',0))*e
                        arm['wrist']=V(arm['wrist'])+V(a0['_shift']).lerp(V(a1['_shift']),e)
                fix_hands(P,body,rig,move,gk,p,e,lg,bisect=False); FR[key]=p
                print('MID',move,key,json.dumps(lg,default=str),flush=True)
            p=FR[key]
        P.apply(p); setkeys(rig,move,gk,e)
        bpy.context.view_layer.update(); R2.tail(rig)
    if tag=='j':
        # joint audit: every measured joint angle for each requested frame
        import joint_limits as JL; out={}
        for t in ts:
            setpose(t); bpy.context.view_layer.update(); out[str(round(t,4))]=JL.measure(rig)
        json.dump(out,open(f'{S.HERE}/joints_{move}.json','w')); print('JOINTS',move,len(out),flush=True); return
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
                my_=max(co[i].y for i in fv); r['heelrear.'+sd]=round(min(co[i].z for i in fv if co[i].y>my_-0.045),4); r['heelback.'+sd]=round(min(co[i].z for i in fv),4); r['toemin.'+sd]=round(min(co[i].z for i in tv),4) if tv else None
            fs_=set(v.index for v in body.data.vertices if any(body.vertex_groups[g.group].name.startswith(('foot','toe')) and g.weight>0.3 for g in v.groups))
            for sd in 'LR': r['handmin.'+sd]=round(min(co[i].z for i in ST['hand'][sd]),4)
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
            mask_std(f'{S.HERE}/{RAW}/ref-mask-{nm}{os.environ.get("V3","")}{os.environ.get("REFTAG","")}100.png'); S.render_clay(f'{S.HERE}/{RAW}/ref-claylight-{nm}{os.environ.get("V3","")}{os.environ.get("REFTAG","")}100.png')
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
                    mask_std(f'{S.HERE}/{RAW}/{move}-mask-{n_}.png'); S.render_clay(f'{S.HERE}/{RAW}/{move}-claylight-{n_}.png')
        return
    for si,setting in enumerate(settings):
        sc=S.scene(setting,size,samples); tg,wd,az,el=mv['cam']
        if tag=='a': app_light(sc)
        if si==0 and mv.get('param'):
            # one square for the whole loop: the box of every mesh over all frames fills 86 % of it
            pts=[]; dg=bpy.context.evaluated_depsgraph_get()
            for t in ts:
                setpose(t); dg=bpy.context.evaluated_depsgraph_get(); dg.update()
                for o in bpy.data.objects:
                    if o.type!='MESH' or o.name.startswith('st_') or o.hide_render or 'eyebrow' in o.name or 'eyelash' in o.name: continue
                    ev=o.evaluated_get(dg); me=ev.to_mesh(); pts+=[ev.matrix_world@v.co for v in list(me.vertices)[::5]]; ev.to_mesh_clear()
            if mv.get("frame_pts"): pts=mv["frame_pts"](pts)      # optional close framing (moves12 short_foot)
            a_,e_=math.radians(az),math.radians(el); d_=V((math.sin(a_)*math.cos(e_),-math.cos(a_)*math.cos(e_),math.sin(e_)))
            rt=(-d_).cross(V((0,0,1))); rt.normalize(); up=rt.cross(-d_)
            if mv.get('prop') and mv.get('prop_frame'):
                o=mv['prop'](setting); bpy.context.view_layer.update(); pts+=[o.matrix_world@V(c) for c in o.bound_box]
            xs=[q.dot(rt) for q in pts]; ys=[q.dot(up) for q in pts]; ds=[q.dot(d_) for q in pts]
            wbox=max(xs)-min(xs); hbox=max(ys)-min(ys)
            fr=(rt*((min(xs)+max(xs))/2)+up*((min(ys)+max(ys))/2)+d_*((min(ds)+max(ds))/2),max(wbox,hbox)/0.86)
            json.dump(dict(fill=0.86,box_w=round(wbox,3),box_h=round(hbox,3)),open(f'{S.HERE}/{RAW}/{move}-meta.json','w'))
            print('FRAME',move,round(wbox,3),round(hbox,3),flush=True)
        elif si==0:
            pts=[]
            for k in ks:
                P.apply(k); pts+=S.world_verts(body)
            fr=S.autoframe(pts,az,el,mv.get('fill',0.78))
        cam=S.camera(fr[0],fr[1],az,el)
        ST['camtarget']=V(fr[0])
        if tag=='a' and not mv.get('param'):
            # app copies: same camera, zoomed and shifted to the square that holds the figure over the whole loop at 85 % fill
            import glob as _g, numpy as _np
            from PIL import Image as _I
            src='raw6' if _g.glob(f'{S.HERE}/raw6/{move}-mask-f*.png') else 'raw5'
            u=_np.max([_np.asarray(_I.open(f_).convert('RGBA'))[...,3] for f_ in sorted(_g.glob(f'{S.HERE}/{src}/{move}-mask-f*.png'))],axis=0)>127
            ys_,xs_=_np.where(u); n0=u.shape[0]; side=max(xs_.max()+1-xs_.min(),ys_.max()+1-ys_.min())/0.85
            cx_=(xs_.min()+xs_.max()+1)/2/n0-0.5; cy_=(ys_.min()+ys_.max()+1)/2/n0-0.5; z_=n0/side
            cam.data.lens*=z_; cam.data.shift_x=cx_*z_; cam.data.shift_y=-cy_*z_
            print('APPCAM',move,src,round(side,1),round(cx_,4),round(cy_,4),flush=True)
        if os.environ.get('E_AZ'):
            az2,el2=float(os.environ['E_AZ']),float(os.environ.get('E_EL',8)); fr2=S.autoframe(pts,az2,el2,0.8); S.camera(fr2[0],fr2[1],az2,el2)
        for t in ts:
            setpose(t)
            if mv.get('wall'): S.wall(body,setting)
            if mv.get('prop'): mv['prop'](setting)
            n=f'{tag}{int(round(t*(1000 if mv.get("cycle") else 100))):03d}'; t0=time.time()
            if tag=='a' and (mv.get('wall') or mv.get('prop')):
                w_=bpy.data.objects.get('st_wall'); w_.hide_render=True
                mask_std(f'{S.HERE}/{RAW}/{move}-fig-{n}.png'); w_.hide_render=False
            if os.environ.get('FIGONLY'):
                # figure-only matte (wall hidden), so the wall can be treated separately in the app copies
                w_=bpy.data.objects.get('st_wall')
                if w_: w_.hide_render=True
                mask_std(f'{S.HERE}/{RAW}/{move}-fig-{n}.png')
                if w_: w_.hide_render=False
                continue
            if os.environ.get('MASKONLY'):
                mask_std(f'{S.HERE}/{RAW}/{move}-mask-{n}.png'); print('mask',move,n,flush=True); continue
            if os.environ.get('SKIP') and os.path.exists(f'{S.HERE}/{RAW}/{move}-clay{setting}-{n}.png'): continue
            if si==0: mask_std(f'{S.HERE}/{RAW}/{move}-mask-{n}.png')
            if tag=='a': render_ao(f'{S.HERE}/{RAW}/{move}-ao-{n}.png')
            if tag=='a' and os.environ.get('AUX'):
                render_aux(f'{S.HERE}/{RAW}/{move}-normal-{n}.png','normal'); render_aux(f'{S.HERE}/{RAW}/{move}-depth-{n}.png','depth')
            S.render_clay(f'{S.HERE}/{RAW}/{move}-clay{setting}-{os.environ.get("E_AZ","")}{n}.png')
            print('rendered',move,setting,n,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]; main(a[0],[float(x) for x in a[1].split(',')],int(a[2]),int(a[3]),a[4].split(','),a[5])
