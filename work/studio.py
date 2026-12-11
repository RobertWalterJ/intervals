import bpy,bmesh,os,math,sys
from mathutils import Vector,Matrix,Quaternion
HERE=os.path.dirname(os.path.abspath(__file__))
def hexc(h,a=1.0):
    h=h.lstrip('#');r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c: c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
    return (f(r),f(g),f(b),a)
def load(name):
    bpy.ops.wm.open_mainfile(filepath=f'{HERE}/{name}.blend')
    base=name.split('_')[0]
    body=bpy.data.objects[base]; rig=bpy.data.objects[base+'.rig']
    if not any(m.type=='SUBSURF' for m in body.modifiers):
        m=body.modifiers.new('sub','SUBSURF'); m.levels=1; m.render_levels=1
    for o in bpy.data.objects:
        if o.type=='MESH':
            for p in o.data.polygons: p.use_smooth=True
    skin_setup(body)
    return body,rig
def fabric(name,col,trim=None,rough=0.82,alpha=True):
    """Knit fabric: sheen, fine bump, slight heather; alpha-cut by the garment field 'g', trim band from 'gt'."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']; out=N['Material Output']
    b.inputs['Roughness'].default_value=rough
    for k,v in (('Sheen Weight',0.12),('Sheen Roughness',0.5),('Specular IOR Level',0.2)):
        if k in b.inputs: b.inputs[k].default_value=v
    uv=N.new('ShaderNodeTexCoord')
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2600; nz.inputs['Detail'].default_value=2
    L.new(uv.outputs['UV'],nz.inputs['Vector'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.22; bp.inputs['Distance'].default_value=0.0006
    L.new(nz.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs['Normal'],b.inputs['Normal'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=420; L.new(uv.outputs['UV'],n2.inputs['Vector'])
    mx=N.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs['Color1'].default_value=hexc(col)
    rmp=N.new('ShaderNodeMapRange'); rmp.inputs['To Min'].default_value=0.86; rmp.inputs['To Max'].default_value=1.1
    L.new(n2.outputs['Fac'],rmp.inputs['Value']); L.new(rmp.outputs[0],mx.inputs['Color2']); mx.inputs['Fac'].default_value=1
    tr=N.new('ShaderNodeMixRGB'); tr.inputs['Color2'].default_value=hexc(trim or col)
    at=N.new('ShaderNodeAttribute'); at.attribute_name='gt'
    L.new(mx.outputs[0],tr.inputs['Color1']); L.new(at.outputs['Fac'],tr.inputs['Fac']); L.new(tr.outputs[0],b.inputs['Base Color'])
    if alpha:
        ag=N.new('ShaderNodeAttribute'); ag.attribute_name='g'
        gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0.0; L.new(ag.outputs['Fac'],gt.inputs[0])
        tp=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader')
        L.new(gt.outputs[0],ms.inputs['Fac']); L.new(tp.outputs[0],ms.inputs[1]); L.new(b.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],out.inputs['Surface'])
    return m
def recolor(obj,col,rough=None):
    for s in obj.material_slots:
        nt=s.material.node_tree
        for n in nt.nodes:
            if n.type=='BSDF_PRINCIPLED':
                for l in list(n.inputs['Base Color'].links): nt.links.remove(l)
                n.inputs['Base Color'].default_value=hexc(col)
                if rough is not None:
                    for l in list(n.inputs['Roughness'].links): nt.links.remove(l)
                    n.inputs['Roughness'].default_value=rough
def shell(body,rig,name,keep_groups,planes,mat,offset=0.004):
    """Fitted garment cut from the body surface. planes: list of (point, normal); geometry on the normal side is removed."""
    o=body.copy(); o.data=body.data.copy(); o.name=name
    bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers):
        if m.type in('MASK','SUBSURF'): o.modifiers.remove(m)
    if o.data.shape_keys:
        bpy.context.view_layer.objects.active=o
        for ob in bpy.data.objects: ob.select_set(ob==o)
        bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    gi={g.index:g.name for g in o.vertex_groups}
    bm=bmesh.new(); bm.from_mesh(o.data); dl=bm.verts.layers.deform.verify()
    kill=[]
    for v in bm.verts:
        w=v[dl]; names={gi[k]:x for k,x in w.items()}
        if 'body' not in names: kill.append(v); continue
        bw={k:x for k,x in names.items() if k in rig.data.bones}
        tot=sum(bw.values()) or 1
        if sum(x for k,x in bw.items() if any(k.startswith(p) for p in keep_groups))/tot<0.5: kill.append(v)
    bmesh.ops.delete(bm,geom=kill,context='VERTS')
    for p,n in planes:
        g=bm.verts[:]+bm.edges[:]+bm.faces[:]
        bmesh.ops.bisect_plane(bm,geom=g,plane_co=Vector(p),plane_no=Vector(n).normalized(),clear_outer=True,dist=1e-5)
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*offset
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(mat)
    s=o.modifiers.new('sol','SOLIDIFY'); s.thickness=0.004; s.offset=1
    ss=o.modifiers.new('sub','SUBSURF'); ss.levels=1; ss.render_levels=1
    return o
def joints(rig):
    return {b.name:(rig.matrix_world@b.head_local,rig.matrix_world@b.tail_local) for b in rig.data.bones}
def scene(setting,size=600,samples=48):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
    _dev=os.environ.get('CYCLES_DEVICE')   # OPTIX or CUDA on an NVIDIA machine; unset keeps the CPU
    if _dev:
        _pr=bpy.context.preferences.addons['cycles'].preferences; _pr.compute_device_type=_dev; _pr.get_devices()
        for _d in _pr.devices: _d.use = _d.type == _dev
        sc.cycles.device='GPU'
    sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.03
    sc.render.threads_mode='AUTO'; sc.render.resolution_x=sc.render.resolution_y=size; sc.render.resolution_percentage=100
    sc.render.film_transparent=True; sc.cycles.transparent_max_bounces=24; sc.cycles.max_bounces=6
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=-1.2 if setting=='light' else -0.5
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    bg=w.node_tree.nodes['Background']
    for o in [o for o in bpy.data.objects if o.name.startswith('st_')]: bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); fl=bpy.context.object; fl.name='st_floor'; fl.is_shadow_catcher=True
    def area(n,loc,power,size,col=(1,1,1),shadow=True):
        d=bpy.data.lights.new(n,'AREA'); d.energy=power; d.size=size; d.color=col; d.use_shadow=shadow
        o=bpy.data.objects.new('st_'+n,d); sc.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
    if setting=='light':
        bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=0.42
        area('key',(-3.2,-4,4.2),1500,5.0,(1,0.985,0.96)); area('fill',(4.5,-3,2.0),260,6.0,(0.96,0.98,1),shadow=False); area('top',(0.5,2,6),520,6.0)
    else:
        bg.inputs[0].default_value=(0.6,0.7,1,1); bg.inputs[1].default_value=0.035
        area('key',(-3,-3.5,4),520,3.0,(1,0.96,0.92)); area('rimL',(3.5,3,3),420,2.0,(0.85,0.92,1),shadow=False); area('rimR',(-3.5,3.5,2.5),260,2.0,(0.85,0.92,1),shadow=False); area('fill',(3,-4,1.5),60,4.0,shadow=False)
    return sc
def camera(target,width,az,el,dist=12):
    sc=bpy.context.scene
    c=bpy.data.cameras.new('cam'); c.type='PERSP'; c.lens=170
    o=bpy.data.objects.new('cam',c); sc.collection.objects.link(o); sc.camera=o
    a,e=math.radians(az),math.radians(el); t=Vector(target)
    d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    # distance so that the frame is `width` metres wide at the target
    dist=width*c.lens/c.sensor_width
    o.location=t+d*dist; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); return o
def wall(body,setting):
    dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh()
    ys=sorted((ev.matrix_world@v.co).y for v in me.vertices if (ev.matrix_world@v.co).z>0.6); ev.to_mesh_clear()
    y=ys[int(len(ys)*0.995)]
    o=bpy.data.objects.get('st_wall')
    if not o:
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name='st_wall'
        m=bpy.data.materials.new('wall'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=hexc('#D4D6DA' if setting=='light' else '#2A2C30'); b.inputs['Roughness'].default_value=0.9; o.data.materials.append(m)
    o.scale=(1.0,0.10,2.05); o.location=(0,y+0.05,1.025)

def trim_socks(body,shoe,z=0.105):
    bm=bmesh.new(); bm.from_mesh(shoe.data)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector((0,0,z)),plane_no=Vector((0,0,1)),clear_outer=True)
    bm.to_mesh(shoe.data); bm.free()
    g=body.vertex_groups.get('Delete.'+shoe.name.split('.')[-1])
    if g: g.remove([v.index for v in body.data.vertices if v.co.z>z-0.012])
def tint(obj,value=0.5,sat=1.0):
    for s in obj.material_slots:
        nt=s.material.node_tree
        for n in list(nt.nodes):
            if n.type=='BSDF_PRINCIPLED':
                for l in list(n.inputs['Base Color'].links):
                    h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=value; h.inputs['Saturation'].default_value=sat
                    src=l.from_socket; nt.links.remove(l); nt.links.new(src,h.inputs['Color']); nt.links.new(h.outputs[0],n.inputs['Base Color'])
# ------------------------------------------------------------ muscle mask
def ss(a,b,x):
    t=max(0.0,min(1.0,(x-a)/(b-a))); return t*t*(3-2*t)
def rest_mesh(body):
    st=[(m,m.show_viewport) for m in body.modifiers]
    for m,_ in st: m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh()
    co=[v.co.copy() for v in me.vertices]; no=[v.normal.copy() for v in me.vertices]; ev.to_mesh_clear()
    for m,v in st: m.show_viewport=v
    return co,no
def muscle_attr(body,rig,regions):
    J=joints(rig); co,no=rest_mesh(body)
    hip=J['upperleg01.L'][0].z; knee=J['lowerleg01.L'][0].z; ank=J['foot.L'][0].z; shj=J['upperarm01.L'][0]; elb=J['lowerarm01.L'][0]
    def band(z,a,b,f=0.05): return ss(a,a+f,z)*(1-ss(b-f,b,z))
    def w(name,p,n):
        nm,_,side=name.partition('.'); sg=1 if p.x>0 else -1
        if side and ((side=='L')!=(p.x>0)): return 0
        leg=abs(p.x)<0.30
        if nm=='quads': return leg*ss(0.0,0.45,-n.y)*band(p.z,knee+0.03,hip-0.02,0.08)
        if nm=='glutes': return leg*ss(0.1,0.55,n.y)*band(p.z,hip-0.14,hip+0.10,0.06)
        if nm=='hams': return leg*ss(0.1,0.55,n.y)*band(p.z,knee+0.04,hip-0.10,0.07)
        if nm=='calves': return leg*ss(0.1,0.55,n.y)*band(p.z,ank+0.13,knee-0.02,0.07)
        if nm=='calfwide': return leg*ss(-0.45,0.2,n.y)*band(p.z,ank+0.10,knee-0.02,0.07)
        if nm=='tib':
            d=n.dot(Vector((sg*0.45,-0.9,0)).normalized()); return leg*ss(0.35,0.8,d)*band(p.z,ank+0.07,knee-0.05,0.07)
        if nm=='delts':
            c=Vector((sg*(abs(shj.x)+0.025),shj.y,shj.z)); return (1-ss(0.055,0.095,(p-c).length))*ss(-0.03,0.01,sg*p.x-abs(shj.x))
        if nm=='obliques': return (abs(p.x)<0.25)*ss(0.3,0.75,sg*n.x)*band(p.z,hip+0.03,hip+0.30,0.07)
        if nm=='hipout': return leg*ss(0.3,0.7,sg*n.x)*band(p.z,hip-0.30,hip+0.09,0.08)
        if nm=='abs': return (abs(p.x)<0.15)*ss(0.25,0.7,-n.y)*band(p.z,hip+0.03,hip+0.36,0.07)
        if nm=='back': return (abs(p.x)<0.14)*(p.y>0.02)*ss(0.25,0.7,n.y)*band(p.z,hip+0.08,hip+0.46,0.08)
        if nm=='erect': return (abs(p.x)<0.125)*ss(0.05,0.45,n.y)*band(p.z,hip+0.05,hip+0.43,0.07)
        if nm=='adduct':
            d=n.dot(Vector((-sg*0.92,0.38,0)).normalized()); return leg*ss(0.35,0.8,d)*band(p.z,knee+0.09,hip-0.03,0.07)
        if nm=='adductm':     # mid inner thigh only: starts above the knee and fades out well short of the groin
            d=n.dot(Vector((-sg*0.92,0.38,0)).normalized()); L_=hip-knee; return leg*ss(-0.6,0.1,d)*band(p.z,hip-0.80*L_-0.035,hip-0.35*L_+0.035,0.035)
        if nm=='hamsinm':
            d=n.dot(Vector((-sg*0.55,0.83,0)).normalized()); return 0.9*leg*ss(0.3,0.75,d)*band(p.z,knee+0.08,hip-0.18,0.09)
        if nm=='hamsin':
            d=n.dot(Vector((-sg*0.55,0.83,0)).normalized()); return 0.9*leg*ss(0.55,0.9,d)*band(p.z,knee+0.12,hip-0.10,0.07)
        if nm=='pecs': return (abs(p.x)<0.21)*ss(0.2,0.6,-n.y)*band(p.z,shj.z-0.22,shj.z+0.03,0.05)
        if nm=='uparm':
            e0=Vector((sg*abs(elb.x),elb.y,elb.z)); s0=Vector((sg*abs(shj.x),shj.y,shj.z)); ab=e0-s0; tt=(p-s0).dot(ab)/ab.dot(ab)
            return (1-ss(0.05,0.075,(p-(s0+ab*min(max(tt,0),1))).length))*band(tt,0.18,1.0,0.12)
        if nm=='hipflex': return leg*ss(0.3,0.7,-n.y)*band(p.z,hip-0.14,hip+0.07,0.06)
        return 0
    at=body.data.attributes.get('mus') or body.data.attributes.new('mus','FLOAT','POINT')
    vals=[max(w(r,p,n) for r in regions) for p,n in zip(co,no)]
    bi=body.vertex_groups['body'].index
    isb=[any(g.group==bi for g in v.groups) for v in body.data.vertices]
    vals=[v if b else 0.0 for v,b in zip(vals,isb)]
    at.data.foreach_set('value',vals)
    return co,vals,isb
def transfer_attr(co,vals,isb,obj):
    from mathutils.kdtree import KDTree
    idx=[i for i,b in enumerate(isb) if b]; kd=KDTree(len(idx))
    for i in idx: kd.insert(co[i],i)
    kd.balance()
    at=obj.data.attributes.get('mus') or obj.data.attributes.new('mus','FLOAT','POINT')
    at.data.foreach_set('value',[vals[kd.find(v.co)[1]] for v in obj.data.vertices])
def mask_mat():
    m=bpy.data.materials.new('maskmat'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='mus'
    e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(a.outputs['Fac'],e.inputs['Color']); nt.links.new(e.outputs[0],o.inputs['Surface']); return m
def render_mask(path):
    sc=bpy.context.scene; vl=bpy.context.view_layer
    old=(sc.cycles.samples,sc.view_settings.exposure,sc.cycles.use_denoising)
    mm=bpy.data.materials.get('maskmat') or mask_mat()
    vl.material_override=mm; fl=bpy.data.objects['st_floor']; fl.hide_render=True
    sc.cycles.samples=6; sc.view_settings.exposure=0; sc.cycles.use_denoising=False
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    vl.material_override=None; fl.hide_render=False
    sc.cycles.samples,sc.view_settings.exposure,sc.cycles.use_denoising=old

def world_verts(body):
    dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh()
    r=[ev.matrix_world@v.co for v in list(me.vertices)[::7]]; ev.to_mesh_clear(); return r
def autoframe(pts,az,el,fill=0.8):
    a,e=math.radians(az),math.radians(el)
    d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    right=(-d).cross(Vector((0,0,1))); right.normalize(); up=right.cross(-d)
    xs=[p.dot(right) for p in pts]; ys=[p.dot(up) for p in pts]; ds=[p.dot(d) for p in pts]
    cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2; cd=(min(ds)+max(ds))/2
    w=max(max(xs)-min(xs),max(ys)-min(ys))/fill
    # keep the floor in the lower part of the frame
    return (right*cx+up*cy+d*cd, max(w,1.35))

# ------------------------------------------------------------ fitted garments (body-shell offsets)
def seg_dist(p,a,b):
    ab=b-a; t=max(0.0,min(1.0,(p-a).dot(ab)/ab.length_squared)); return (p-(a+ab*t)).length
def garment(body,rig,name,sdf,trim,mat,offset=0.007,smooth=3):
    o=body.copy(); o.data=body.data.copy(); o.name=name
    bpy.context.scene.collection.objects.link(o)
    for m in list(o.modifiers):
        if m.type in('MASK','SUBSURF'): o.modifiers.remove(m)
    if o.data.shape_keys:
        bpy.context.view_layer.objects.active=o
        for ob in bpy.data.objects: ob.select_set(ob==o)
        bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    bi=o.vertex_groups['body'].index
    bm=bmesh.new(); bm.from_mesh(o.data); dl=bm.verts.layers.deform.verify()
    lg=bm.verts.layers.float.get('g') or bm.verts.layers.float.new('g'); lt=bm.verts.layers.float.get('gt') or bm.verts.layers.float.new('gt')
    kill=[]; cov={}
    for v in bm.verts:
        if bi not in v[dl]: kill.append(v); continue
        d=sdf(v.co); cov[v.index]=d
        if d<-0.05: kill.append(v); continue
        v[lg]=d; v[lt]=trim(v.co,d)
    bmesh.ops.delete(bm,geom=kill,context='VERTS')
    ng=[o.vertex_groups[n].index for n in ('nipple','nippleTip') if n in o.vertex_groups]
    sel=set(v for v in bm.verts if any(k in v[dl] for k in ng))
    for ring in range(6): sel|=set(e.other_vert(v) for v in list(sel) for e in v.link_edges)
    for it in range(120):
        new={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in sel if v.link_edges}
        for v,c in new.items(): v.co=c
    bm.normal_update()
    for v in bm.verts: v.co+=v.normal*offset
    for i in range(smooth): bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear(); o.data.materials.append(mat)
    ss_=o.modifiers.new('sub','SUBSURF'); ss_.levels=1; ss_.render_levels=2
    # hide the skin well inside the garment so nothing pokes through
    at=body.data.attributes.get('cov') or body.data.attributes.new('cov','FLOAT','POINT')
    old=[0.0]*len(body.data.vertices); at.data.foreach_get('value',old)
    at.data.foreach_set('value',[max(old[i],cov.get(i,-1.0)) for i in range(len(old))])
    return o
def skin_setup(body):
    for sl in body.material_slots:
        nt=sl.material.node_tree; N=nt.nodes; L=nt.links
        out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]
        for n in N:
            if n.type=='GROUP':
                for k,v in (('Clearcoat',0.0),('SSS strength',0.42),('Pore strength',0.38)):
                    if k in n.inputs: n.inputs[k].default_value=v
                if 'Roughness' in n.inputs:
                    tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=55; nz.inputs['Detail'].default_value=3
                    mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=0.46; mr.inputs['To Max'].default_value=0.74
                    L.new(tc.outputs['UV'],nz.inputs['Vector']); L.new(nz.outputs['Fac'],mr.inputs['Value']); L.new(mr.outputs[0],n.inputs['Roughness'])
        lk=out.inputs['Surface'].links
        if lk and not N.get('covmix'):
            src=lk[0].from_socket
            a=N.new('ShaderNodeAttribute'); a.attribute_name='cov'
            lt=N.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0.014; L.new(a.outputs['Fac'],lt.inputs[0])
            tp=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader'); ms.name='covmix'
            L.new(lt.outputs[0],ms.inputs['Fac']); L.new(tp.outputs[0],ms.inputs[1]); L.new(src,ms.inputs[2]); L.new(ms.outputs[0],out.inputs['Surface'])
def fill_g():
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.data.attributes.get('g'):
            a=o.data.attributes.new('g','FLOAT','POINT'); a.data.foreach_set('value',[1.0]*len(o.data.vertices))
def clay_mat():
    m=bpy.data.materials.new('claymat'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']; out=N['Material Output']
    b.inputs['Base Color'].default_value=(0.78,0.78,0.78,1); b.inputs['Roughness'].default_value=0.92
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value=0.15
    if 'Subsurface Weight' in b.inputs:
        b.inputs['Subsurface Weight'].default_value=0.0
    ag=N.new('ShaderNodeAttribute'); ag.attribute_name='g'
    gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0.0; L.new(ag.outputs['Fac'],gt.inputs[0])
    ac=N.new('ShaderNodeAttribute'); ac.attribute_name='cov'
    lt=N.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0.014; L.new(ac.outputs['Fac'],lt.inputs[0])
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(gt.outputs[0],mu.inputs[0]); L.new(lt.outputs[0],mu.inputs[1])
    tp=N.new('ShaderNodeBsdfTransparent'); ms=N.new('ShaderNodeMixShader')
    L.new(mu.outputs[0],ms.inputs['Fac']); L.new(tp.outputs[0],ms.inputs[1]); L.new(b.outputs[0],ms.inputs[2]); L.new(ms.outputs[0],out.inputs['Surface'])
    return m
def render_clay(path):
    sc=bpy.context.scene; vl=bpy.context.view_layer
    mm=bpy.data.materials.get('claymat') or clay_mat(); fill_g()
    hid=[o for o in bpy.data.objects if ('eyebrow' in o.name or 'eyelash' in o.name) and not o.hide_render]
    for o in hid: o.hide_render=True
    wall=bpy.data.objects.get('st_wall'); fl=bpy.data.objects['st_floor']
    # override everything except the props
    keep={}
    for o in (wall,fl):
        if o: keep[o]=[s.material for s in o.material_slots]
    vl.material_override=mm
    # props keep their look: temporarily exclude by giving them 'g' and accepting clay (the wall reads as plaster too)
    ex=sc.view_settings.exposure; sc.view_settings.exposure=ex-0.95; sm=sc.cycles.samples; sc.cycles.samples=min(sm,40)
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)
    sc.view_settings.exposure=ex; sc.cycles.samples=sm
    vl.material_override=None
    for o in hid: o.hide_render=False
