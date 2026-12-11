import bpy,math
from mathutils import Vector,Matrix,Quaternion
V=Vector
def Rx(a): return Matrix.Rotation(math.radians(a),3,'X')
def Ry(a): return Matrix.Rotation(math.radians(a),3,'Y')
def Rz(a): return Matrix.Rotation(math.radians(a),3,'Z')
def perp(u,v):
    v=v.normalized(); return u-v*u.dot(v)
def frame(v,u):
    y=v.normalized(); x=perp(u,y)
    if x.length<1e-6: x=perp(V((1,0,0)),y)
    x.normalize(); z=x.cross(y)
    return Matrix((x,y,z)).transposed()
def frame_rot(v0,u0,v1,u1): return frame(v1,u1)@frame(v0,u0).transposed()
def swing(a,b):
    a=a.normalized(); b=b.normalized(); return a.rotation_difference(b).to_matrix()
def twist_about(R,axis):
    q=R.to_quaternion(); axis=axis.normalized(); p=V((q.x,q.y,q.z)).dot(axis)
    t=Quaternion((q.w,*(axis*p)))
    if t.magnitude<1e-9: return Quaternion()
    t.normalize(); return t
SPINE=[('spine05',.15),('spine04',.2),('spine03',.25),('spine02',.2),('spine01',.2)]
NECK=[('neck01',.25),('neck02',.25),('neck03',.2),('head',.3)]
class Poser:
    def __init__(s,rig):
        s.rig=rig; s.pb=rig.pose.bones
        s.r={b.name:(b.head_local.copy(),b.tail_local.copy(),b.matrix_local.to_3x3()) for b in rig.data.bones}
        s.h=lambda n: s.r[n][0]
        s.hip0=s.h('spine05').copy()
        s.L={}
        for sd in 'LR':
            s.L[sd]=dict(thigh=(s.h('lowerleg01.'+sd)-s.h('upperleg01.'+sd)).length,shin=(s.h('foot.'+sd)-s.h('lowerleg01.'+sd)).length,
                         upper=(s.h('lowerarm01.'+sd)-s.h('upperarm01.'+sd)).length,fore=(s.h('wrist.'+sd)-s.h('lowerarm01.'+sd)).length,
                         foot=(s.h('toe2-1.'+sd)-s.h('foot.'+sd)).length)
    def upd(s): bpy.context.view_layer.update()
    def setR(s,name,R,pos=None):
        s.upd(); pb=s.pb[name]
        M=(R@s.r[name][2]).to_4x4(); M.translation=pos if pos is not None else pb.head.copy()
        pb.matrix=M; s.G[name]=R
    def head(s,name): s.upd(); return s.pb[name].head.copy()
    def tail(s,name): s.upd(); return s.pb[name].tail.copy()
    def apply(s,p):
        for pb in s.pb: pb.matrix_basis=Matrix.Identity(4)
        s.G={}
        Rb=p.get('rot',Matrix.Identity(3)); hip=V(p['hip'])
        s.setR('root',Rb,Rb@(s.h('root')-s.hip0)+hip)
        fl,sd_,tw=p.get('spine',(0,0,0)); acc=0; Rs=Rb
        for n,w in SPINE:
            acc+=w; Rs=Rb@(Rz(tw*acc)@Ry(sd_*acc)@Rx(fl*acc)); s.setR(n,Rs)
        br=p.get('breath',0.0)
        if br:
            # breathing: the rib cage and belly swell a little around the spine; the bones that hang from them are set after this and keep their size
            for n,k in (('spine02',0.10),('spine03',0.05)):
                pb=s.pb[n]; s.upd(); M=pb.matrix.copy(); R3=M.to_3x3(); R3=R3@Matrix.Diagonal((1+k*br,1.0,1+k*br)); M2=R3.to_4x4(); M2.translation=M.translation; pb.matrix=M2
        fl,sd_,tw=p.get('neck',(0,0,0)); acc=0
        for n,w in NECK:
            acc+=w; s.setR(n,Rs@(Rz(tw*acc)@Ry(sd_*acc)@Rx(fl*acc)))
        for sd in 'LR': s.setR('orbicularis03.'+sd,s.G['head']@Rx(p.get('lids',5)))
        for sd in 'LR':
            sg=1 if sd=='L' else -1
            leg=p['legs'][sd]; Ls=s.L[sd]
            H=s.head('upperleg01.'+sd)
            v0=s.h('lowerleg01.'+sd)-s.h('upperleg01.'+sd); w0=s.h('foot.'+sd)-s.h('lowerleg01.'+sd)
            if 'ball' in leg:
                # foot pinned at the ball: the ankle follows from the foot pitch, so the contact never slides
                f0=(s.h('toe2-1.'+sd)-s.h('foot.'+sd)).normalized(); Rp=Rx(leg['pitch']); fd=Rp@f0
                leg=dict(leg,ankle=V(leg['ball'])-fd*Ls['foot'],foot=(fd,Rp@V((0,0,1))),toes=leg['pitch'])
            if 'dir' in leg: leg=dict(leg,ankle=H+V(leg['dir']).normalized()*(Ls['thigh']+Ls['shin'])*leg.get('ext',0.997))
            if 'ankle' in leg:
                A=V(leg['ankle']); d=A-H; D=min(d.length,(Ls['thigh']+Ls['shin'])*0.9995); dn=d.normalized()
                a=(Ls['thigh']**2-Ls['shin']**2+D*D)/(2*D); hh=math.sqrt(max(Ls['thigh']**2-a*a,0))
                pole=perp(V(leg.get('pole',Rb@V((0,-1,0)))),dn).normalized()
                K=H+dn*a+pole*hh; A=H+dn*D
            else:
                K=H+V(leg['thigh']).normalized()*Ls['thigh']; A=K+V(leg['shin']).normalized()*Ls['shin']; pole=V(leg.get('pole',Rb@V((0,-1,0))))
            t=K-H; sh=A-K
            u1=-perp(sh,t)
            if u1.length<0.02: u1=pole
            Rt=frame_rot(v0,V((0,-1,0))+0.0*v0,t,u1)
            if 'twist' in leg: Rt=Matrix.Rotation(math.radians(leg['twist']),3,t.normalized())@Rt
            s.setR('upperleg01.'+sd,Rt)
            Rsh=swing(Rt@w0,sh)@Rt; s.setR('lowerleg01.'+sd,Rsh)
            f0=s.h('toe2-1.'+sd)-s.h('foot.'+sd)
            if 'foot' in leg:
                fd,fu=leg['foot']; Rf=frame_rot(f0,V((0,0,1)),V(fd),V(fu))
            else: Rf=Rsh@Rx(leg.get('ankle_flex',0))
            s.setR('foot.'+sd,Rf)
            tb=leg.get('toes',0)
            if tb:
                for i in range(1,6): s.setR(f'toe{i}-1.{sd}',Rf@Rx(-tb))
        s.setR('spine01',s.G['spine01'])
        for sd in 'LR':
            sg=1 if sd=='L' else -1
            arm=p['arms'][sd]; Ls=s.L[sd]
            Rs1=s.G['spine01']
            cl=arm.get('clav',0); cf=arm.get('clav_fwd',0)
            if cl or cf: s.setR('clavicle.'+sd,Rs1@(Rz(-sg*cf)@Ry(-sg*cl)))
            Sh=s.head('upperarm01.'+sd)
            v0=s.h('lowerarm01.'+sd)-s.h('upperarm01.'+sd); w0=s.h('wrist.'+sd)-s.h('lowerarm01.'+sd)
            if 'wrist' in arm:
                W=V(arm['wrist']); d=W-Sh; D=min(d.length,(Ls['upper']+Ls['fore'])*0.9995); dn=d.normalized()
                a=(Ls['upper']**2-Ls['fore']**2+D*D)/(2*D); hh=math.sqrt(max(Ls['upper']**2-a*a,0))
                pole=perp(V(arm['pole']),dn).normalized()
                E=Sh+dn*a+pole*hh; W=Sh+dn*D
            else:
                E=Sh+V(arm['upper']).normalized()*Ls['upper']; W=E+V(arm['fore']).normalized()*Ls['fore']; pole=V(arm.get('pole',(0,1,0)))
            t=E-Sh; fo=W-E
            u1=perp(fo,t)
            if u1.length<0.03: u1=-pole
            Ru=frame_rot(v0,perp(w0,v0),t,u1)
            s.setR('upperarm01.'+sd,Ru)
            Rfo=swing(Ru@w0,fo)@Ru
            k=lambda n:s.h(n+'.'+sd)
            h0=k('finger3-1')-k('wrist'); n0=(k('finger2-1')-k('wrist')).cross(k('finger5-1')-k('wrist'))*sg
            if n0.z>0: n0=-n0
            if 'hand' in arm:
                hd,hn=arm['hand']; Rh=frame_rot(h0,n0,V(hd),V(hn))
            else:
                Rh=Rfo@Matrix.Rotation(math.radians(arm.get('wrist_flex',0)),3,(Rfo.inverted()@Rfo@h0.cross(n0)).normalized()) if arm.get('wrist_flex') else Rfo
            s.setR('lowerarm01.'+sd,Rfo)
            tq=twist_about(Rh@Rfo.transposed(),fo)
            half=Quaternion().slerp(tq,0.6).to_matrix()
            s.setR('lowerarm02.'+sd,half@Rfo)
            s.setR('wrist.'+sd,Rh)
            # fingers: absolute inclination of each segment below the palm plane, so a flat hand is flat
            # curl is a percentage of the relaxed hanging hand (MCP 20/30/40/45, PIP 30/40/50/55, DIP 20)
            c=arm.get('curl',90); sp=arm.get('unsplay',1.12); nn=n0.normalized(); fc=arm.get('fc',(c,c,c,c))
            d3=perp(s.r[f'finger3-1.{sd}'][1]-s.r[f'finger3-1.{sd}'][0],nn).normalized()
            MCP={2:20,3:30,4:40,5:45}; PIP={2:30,3:40,4:50,5:55}; DIP=20
            s.dbg=getattr(s,'dbg',{})
            for f in range(1,6):
                df=perp(s.r[f'finger{f}-1.{sd}'][1]-s.r[f'finger{f}-1.{sd}'][0],nn).normalized()
                a=math.atan2(d3.cross(df).dot(nn),d3.dot(df))
                if f==1:
                    k=min(1.0,c/100.0); th=arm.get('thumb',0.0)
                    U=Matrix.Rotation(-a*(0.25+0.4*k+th),3,nn)
                    for jn in (1,2,3):
                        rj=(s.r[f'finger1-{jn}.{sd}'][1]-s.r[f'finger1-{jn}.{sd}'][0]).normalized(); ru=U@rj
                        inc=math.degrees(math.asin(max(-1,min(1,ru.dot(nn))))); kt=perp(ru,nn).normalized().cross(nn)
                        tg_=inc*k+3*(1-k)+arm.get('thumb_opp',0)
                        s.setR(f'finger1-{jn}.{sd}',Rh@Matrix.Rotation(math.radians(tg_-inc),3,kt)@Matrix.Rotation(-math.copysign(math.radians(9*k*(jn-1)),a),3,nn)@U)
                    continue
                U=Matrix.Rotation(-a*sp,3,nn); dd=(U@df).normalized(); q=fc[f-2]/100.0
                if arm.get('even'): Mc={2:18,3:20,4:22,5:24}[f]; Pp=25; Dd=12
                else: Mc=MCP[f]; Pp=PIP[f]; Dd=DIP
                tgt=[Mc*q-3*(1-min(1,q)), (Mc+Pp)*q-3*(1-min(1,q)), (Mc+Pp+Dd)*q-2*(1-min(1,q))]
                for jn in (1,2,3):
                    rj=(s.r[f'finger{f}-{jn}.{sd}'][1]-s.r[f'finger{f}-{jn}.{sd}'][0]).normalized(); ru=U@rj
                    th_=math.radians(tgt[jn-1]); want=dd*math.cos(th_)+nn*math.sin(th_)
                    s.setR(f'finger{f}-{jn}.{sd}',Rh@swing(ru,want)@U)
                    s.dbg[f'finger{f}-{jn}.{sd}']=round(tgt[jn-1],1)
        s.upd()
def lerp(a,b,t):
    if isinstance(a,dict): return {k:(lerp(a[k],b[k],t) if k in b else a[k]) for k in a}
    if isinstance(a,Matrix): return a.to_quaternion().slerp(b.to_quaternion(),t).to_matrix()
    if isinstance(a,(tuple,list)): return tuple(lerp(x,y,t) for x,y in zip(a,b))
    if isinstance(a,Vector): return a.lerp(b,t)
    if isinstance(a,str): return a
    return a+(b-a)*t
