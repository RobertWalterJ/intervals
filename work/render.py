import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,studio as S,pose,moves3d as M
from mathutils import Vector as V
def dress(name,body,rig,cat):
    J=S.joints(rig); V3=V
    base=name.split('_')[0]
    hip=J['upperleg01.L'][0].z; knee=J['lowerleg01.L'][0].z; ank=J['foot.L'][0].z
    sh=J['upperarm01.L'][0]; el=J['lowerarm01.L'][0]; wr=J['wrist.L'][0]; nk=J['neck01'][0]; hd=J['head'][0]
    def arm_d(p):
        q=V3((abs(p.x),p.y,p.z)); a=V3((abs(sh.x)+0.0,sh.y,sh.z+0.005))
        return min(S.seg_dist(q,a,V3((abs(el.x),el.y,el.z))),S.seg_dist(q,V3((abs(el.x),el.y,el.z)),V3((abs(wr.x)+0.1,wr.y-0.1,wr.z-0.1))))
    def neck_d(p,r=0.068,scoop=0.078,drop=0.0):
        return min(S.seg_dist(p,V3((0,nk.y,nk.z-0.02)),V3((0,hd.y,hd.z+0.3)))-r,(p-V3((0,nk.y-0.075,nk.z+0.005-drop))).length-scoop,nk.z+0.04-p.z)
    def edge(d,w=0.012): return max(0.0,min(1.0,(w-d)/0.004))
    old=bpy.data.objects.get(base+'.female_sportsuit01')
    if old:
        for m in list(body.modifiers):
            if m.type=='MASK' and 'sportsuit' in (m.vertex_group or ''): body.modifiers.remove(m)
        bpy.data.objects.remove(old)
    if base=='kai':
        waist=hip+0.105; hem=hip-(hip-knee)*0.42
        f=lambda p: min(waist-p.z,p.z-hem,0.3-abs(p.x))
        S.garment(body,rig,'shorts',f,lambda p,d: max(edge(waist-p.z,0.034),edge(d,0.010)),S.fabric('shorts','#1B1D21','#0E0F11'),offset=0.006)
        th=hip+0.035
        f=lambda p: min(p.z-th,arm_d(p)-0.066,neck_d(p),0.3-abs(p.x))
        S.garment(body,rig,'tank',f,lambda p,d: edge(d),S.fabric('tank','#E9EAEC' if False else '#5C6570','#3E454E'),offset=0.010,smooth=5)
    else:
        waist=hip+0.135; hem=ank+0.075
        f=lambda p: min(waist-p.z,p.z-hem,0.3-abs(p.x))
        S.garment(body,rig,'leggings',f,lambda p,d: edge(waist-p.z,0.046),S.fabric('leggings','#1B1D21','#101114'),offset=0.004,smooth=1)
        bh=J['spine02'][0].z-0.015
        f=lambda p: min(p.z-bh,arm_d(p)-0.062,neck_d(p,0.066,0.085,0.015),0.3-abs(p.x))
        S.garment(body,rig,'bra',f,lambda p,d: max(edge(p.z-bh,0.030),edge(d)),S.fabric('bra','#2A2D33','#15171A'),offset=0.011,smooth=6)
        S.tint(bpy.data.objects['ana.rehmanpolanski_hair_bun_brown'],0.28,0.7)
    shoe=bpy.data.objects.get(base+'.shoes05')
    if shoe:
        S.trim_socks(body,shoe)
        a=shoe.data.attributes.new('gt','FLOAT','POINT'); a.data.foreach_set('value',[1.0 if v.co.z<0.022 else 0.0 for v in shoe.data.vertices])
        shoe.data.materials.clear(); shoe.data.materials.append(S.fabric('shoe','#AEB3BA','#DCDEE1',rough=0.7,alpha=False))
    S.fill_g()
AZS=os.environ.get('E_AZ','')
def main(move,ts,size,samples,settings,tag,modes=('real','clay')):
    mv=M.MOVES[move]; name=mv['char']
    body,rig=S.load(name)
    co,vals,isb=S.muscle_attr(body,rig,mv['mus'])
    for o in bpy.data.objects:
        if o.type=='MESH' and o is not body and ('sportsuit' in o.name or 'shoes' in o.name): S.transfer_attr(co,vals,isb,o)
    dress(name,body,rig,mv['cat'])
    g=0.0 if name.endswith('bare') else 0.013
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
            P.apply(p)
            if mv.get('post'): mv['post'](P,p,g)
            if mv.get('wall'): S.wall(body,setting)
            t0=time.time()
            sc.render.filepath=f'{S.HERE}/raw/{move}-{setting}-{tag}{int(round(t*100)):03d}.png'
            if 'real' in modes: bpy.ops.render.render(write_still=True)
            if si==0: S.render_mask(f'{S.HERE}/raw/{move}-mask-{tag}{int(round(t*100)):03d}.png')
            if 'clay' in modes: S.render_clay(f'{S.HERE}/raw/{move}-clay{setting}-{AZS}{tag}{int(round(t*100)):03d}.png')
            print('rendered',sc.render.filepath,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    main(a[0],[float(x) for x in a[1].split(',')],int(a[2]),int(a[3]),a[4].split(','),a[5] if len(a)>5 else '',tuple(a[6].split(',')) if len(a)>6 else ('real','clay'))
