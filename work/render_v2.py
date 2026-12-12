# Plaster v2: one continuous sculpted body (no clothing shells), volume-preserving skinning, glute corrective.
import sys,os,time,gzip,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio as S,pose,moves3d as M
from mathutils import Vector as V
TG=os.environ.get('MPFB_TARGETS','/root/.config/blender/5.0/extensions/user_default/mpfb/data/targets/')
GL={'split_squat':(0.08,0.18),'tibialis_raise':(0,0),'downward_dog':(0.5,0.62),'side_plank':(0,0),'pigeon':(0.4,0.5)}
def add_target(body,name,path):
    k=body.shape_key_add(name=name,from_mix=False)
    with gzip.open(TG+path,'rt') as f:
        for ln in f:
            a=ln.split()
            if len(a)==4 and not ln.startswith('#'):
                i=int(a[0]); x,y,z=[float(t)*0.1 for t in a[1:]]
                if i<len(k.data): k.data[i].co=k.data[i].co+V((x,-z,y))
    return k
TAIL={}
def tail(rig):
    # ponytail gathered at the crown, hanging with gravity; rebuilt for each pose
    if not TAIL: return
    import bmesh
    from mathutils import Matrix
    old=bpy.data.objects.get('tail')
    if old: bpy.data.objects.remove(old)
    pb=rig.pose.bones['head']; D=rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()
    p=D@TAIL['a']; d=(D.to_3x3()@TAIL['d']).normalized(); n=18; L=0.205
    pts=[p.copy()]
    for i in range(n):
        d=(d*(1-0.27)+V((0,0,-1))*0.27).normalized()
        p=p+d*(L/n)
        if p.z<0.02: p.z=0.02; d.z=max(d.z,0); d.normalize()
        pts.append(p.copy())
    bm=bmesh.new(); rings=[]; m=16
    for i,q in enumerate(pts):
        t=i/n; r=0.016+0.012*math.sin(min(1,t*2.2)*math.pi/2)-0.02*max(0,t-0.45)**1.5/0.55**1.5*1.0
        r=max(r,0.006)
        tg=(pts[min(i+1,n)]-pts[max(i-1,0)]).normalized()
        u=tg.orthogonal().normalized() if i==0 else (u-tg*u.dot(tg)).normalized()
        w=tg.cross(u)
        rings.append([bm.verts.new(q+(u*math.cos(2*math.pi*k/m)*1.12+w*math.sin(2*math.pi*k/m)*0.9)*r) for k in range(m)])
    for i in range(n):
        for k in range(m): bm.faces.new((rings[i][k],rings[i][(k+1)%m],rings[i+1][(k+1)%m],rings[i+1][k]))
    c0=bm.verts.new(pts[0]-(pts[1]-pts[0])*0.6); c1=bm.verts.new(pts[-1]+(pts[-1]-pts[-2])*0.5)
    for k in range(m): bm.faces.new((c0,rings[0][(k+1)%m],rings[0][k])); bm.faces.new((c1,rings[n][k],rings[n][(k+1)%m]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('tail'); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth=True
    o=bpy.data.objects.new('tail',me); bpy.context.scene.collection.objects.link(o)
    sd=o.modifiers.new('sd','SUBSURF'); sd.levels=sd.render_levels=2
def prep(name,body,rig):
    base=name.split('_')[0]
    for m in body.modifiers:
        if m.type=='ARMATURE': m.use_deform_preserve_volume=True
    co,no=S.rest_mesh(body); J=S.joints(rig)
    hip=J['upperleg01.L'][0].z; knee=J['lowerleg01.L'][0].z
    # nipples relaxed into the chest surface, as a shape key
    import bmesh
    bm=bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); dl=bm.verts.layers.deform.verify()
    bi=body.vertex_groups['body'].index; z0=J['spine02'][0].z; z1=J['neck01'][0].z-0.05; sel=set()
    for sx in (1,-1):
        cand=[i for i,p in enumerate(co) if bi in bm.verts[i][dl] and z0<p.z<z1 and 0.04<p.x*sx<0.17]
        tip=min(cand,key=lambda i:co[i].y)
        sel|=set(i for i in cand if (co[i]-co[tip]).length<0.042)
        print('nipple tip',sx,tuple(round(c,3) for c in co[tip]),flush=True)
    pos={i:co[i].copy() for i in range(len(co))}
    for it in range(300):
        new={i:sum((pos[e.other_vert(bm.verts[i]).index] for e in bm.verts[i].link_edges),V())/len(bm.verts[i].link_edges) for i in sel}
        pos.update(new)
    bm.free()
    k=body.shape_key_add(name='relax',from_mix=False)
    for i in sel: k.data[i].co=k.data[i].co+(pos[i]-co[i])
    k.value=1.0
    g=add_target(body,'glute','buttocks/buttocks-volume-incr.target.gz'); g.value=0
    # corrective smooth around the hips only
    vg=body.vertex_groups.new(name='cs')
    for i,p in enumerate(co):
        w=S.ss(knee+0.05,knee+0.2,p.z)*(1-S.ss(hip+0.16,hip+0.30,p.z))*(1.0 if abs(p.x)<0.3 else 0.0)
        if w>0.01: vg.add([i],w,'REPLACE')
    cs=body.modifiers.new('cs','CORRECTIVE_SMOOTH'); cs.iterations=14; cs.factor=0.6; cs.rest_source='ORCO'; cs.vertex_group='cs'; cs.smooth_type='LENGTH_WEIGHTED'
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_move_to_index(modifier='cs',index=1)
    sh=bpy.data.objects.get(base+'.shoes05')
    if sh:
        S.trim_socks(body,sh,0.098)
        dg=body.vertex_groups.get('Delete.shoes05')
        if dg: dg.remove([v.index for v in body.data.vertices if v.co.z>0.062])
    hair=bpy.data.objects.get(base+'.ponytail01')
    if hair:
        # keep the scalp cap of the system ponytail, replace the rigid tail with a bun made here
        from mathutils.kdtree import KDTree
        bi=body.vertex_groups['body'].index
        idx=[i for i,v in enumerate(body.data.vertices) if any(gp.group==bi for gp in v.groups) and co[i].z>J['neck01'][0].z]
        kd=KDTree(len(idx))
        for i in idx: kd.insert(co[i],i)
        kd.balance()
        bm=bmesh.new(); bm.from_mesh(hair.data)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if kd.find(v.co)[2]>0.02],context='VERTS'); bm.to_mesh(hair.data); bm.free()
        h0,h1=J['head']; TAIL['a']=V((0,h0.y+0.088,h0.z+0.105)); TAIL['d']=V((0,0.9,0.3)).normalized()
    S.fill_g(); return g
def main(move,ts,size,samples,settings,tag):
    mv=M.MOVES[move]; name=mv['char']
    body,rig=S.load(name)
    S.muscle_attr(body,rig,mv['mus'])
    g=0.0 if name.endswith('bare') else 0.013
    gk=prep(name,body,rig)
    P=pose.Poser(rig); ks=mv['fn'](P,g)
    if mv.get('solve'): ks=[mv['solve'](P,k,g) for k in ks]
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
            e=0.5-0.5*math.cos(math.pi*t)
            p=pose.lerp(ks[0],ks[1],e) if 0<t<1 else ks[int(t)]
            P.apply(p); gk.value=GL[move][0]+(GL[move][1]-GL[move][0])*e
            bpy.context.view_layer.update(); tail(rig)
            if mv.get('wall'): S.wall(body,setting)
            n=f'{tag}{int(round(t*100)):03d}'; t0=time.time()
            if si==0: S.render_mask(f'{S.HERE}/raw2/{move}-mask-{n}.png')
            S.render_clay(f'{S.HERE}/raw2/{move}-clay{setting}-{os.environ.get("E_AZ","")}{n}.png')
            print('rendered',move,setting,n,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]; main(a[0],[float(x) for x in a[1].split(',')],int(a[2]),int(a[3]),a[4].split(','),a[5])
