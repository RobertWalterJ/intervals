# Batch 3C moves (skater_hop, split_jump, seated_tibialis, heel_walk, toe_walk, atg_split_squat, patrick_step, backward_walk, heel_squat, nordic_curl).
# Written like moves9 and moves10: each is fn(P,g,e) giving the whole pose for an eased phase e (0 = first frame, 1 = last).
import math
from mathutils import Vector as V,Matrix
from pose import Rx,Ry,Rz
import bpy
import moves3d as M
import moves7 as M7
import moves8 as M8
import moves9 as M9
import moves10 as M10
from moves7 import SOFT,CAL,MEM,fast,put,sweep,nlerp,ARM,LG,az0,ballz,f0,rad,dummy_legs,dummy_arms,back_leg
from moves8 import ss
from moves9 import _ext
from moves10 import _chair,_boxes,_ballankle,_dflex
I3=Matrix.Identity(3); flat=M.flat
def _st(o=None):
    o=bpy.data.objects.get('st_wall')
    return o
def _hull(setting,pts):
    """One solid mesh named st_wall from the convex hull of the given points."""
    import bmesh
    o=bpy.data.objects.get('st_wall')
    if not o:
        me=bpy.data.meshes.new('st_wall'); o=bpy.data.objects.new('st_wall',me); bpy.context.scene.collection.objects.link(o); me.materials.append(M8._mat(setting))
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm,input=vs)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.update(); o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,1,1)
    return o
def _part_ext(sd,ax,fn,pref=('wrist','metacarpal','finger')):
    """Extreme world coordinate of one hand (vertices weighted to the hand bones of side sd)."""
    body=None
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.name.startswith('st_') and o.vertex_groups.get('body'): body=o; break
    st=[(m,m.show_viewport) for m in body.modifiers if m.type in('MASK','SUBSURF')]
    for m,_ in st: m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=body.evaluated_get(dg); me=ev.to_mesh(); W=ev.matrix_world
    names={g.index:g.name for g in body.vertex_groups}; vs=body.data.vertices; best=None
    for i,v in enumerate(me.vertices):
        w=sum(g.weight for g in vs[i].groups if names[g.group].endswith('.'+sd) and names[g.group].startswith(pref))
        if w<0.5: continue
        x=(W@v.co)[ax]; best=x if best is None else fn(best,x)
    ev.to_mesh_clear()
    for m,s_ in st: m.show_viewport=s_
    return best
TH_IN=0.36
def _thigh_hands(P,p,sides=(('L',1,'L'),('R',-1,'R')),fr=0.62,off=0.11,dx=0.0,curl=55):
    """Hands resting on the front of the thighs. sides: (arm side, sign, thigh side)."""
    P.apply(p)
    for sd,sg,ts in sides:
        Hh=P.head('upperleg01.'+ts); Kk=P.head('lowerleg01.'+ts); d=(Kk-Hh).normalized(); n=d.cross(V((1,0,0))).normalized()
        if n.z<0: n=-n
        W=Hh.lerp(Kk,fr)+n*off+V((dx*sg,0,0)); fd=(d-V((sg*TH_IN,0,0))).normalized()      # fingers angle in a little along the thigh, in line with the forearm (no ulnar bend)
        p['arms'][sd]=dict(wrist=W,pole=(sg*0.7,1,-0.1),hand=(fd,-n),clav=2,curl=curl,unsplay=1.0,even=1,thumb=-0.3,contact=1)
    return p
# ------------------------------------------------------------------ seated tibialis raise (on a chair, heels down, toes lift)
STB=dict(half=0.12,lam=0.0,thang=3.0,toe=4.0,lift=19.0)
def _stb_hip(P,g):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; l=rad(STB['lam']); a=rad(STB['thang'])
    kn=V((0,-sh*math.sin(l),az+sh*math.cos(l))); return az,kn+V((0,th*math.cos(a),th*math.sin(a)))
@fast
def seated_tibialis(P,g,e):
    az,H=_stb_hip(P,g); lift=STB['lift']*ss(0.0,1.0,e); legs={}
    for sd,sg in (('L',1),('R',-1)):
        A0=V((sg*STB['half'],0,az)); heel=V((A0.x,0.05,g)); R=Rx(-lift)
        legs[sd]=dict(ankle=heel+R@(A0-heel),pole=(sg*0.1,-1,0),foot=flat(P,sd,R@Rz(sg*STB['toe'])))
    p=dict(hip=V((0,0,H.z)),rot=Rx(4.0),spine=(0,0,0),neck=(-3.0-1.0*e,0,0),breath=0.8*e,legs=legs,arms=dummy_arms())
    put(P,p,'upperleg01.L',H); return _thigh_hands(P,p,fr=0.58)
def cal_stib(P,g,meas):
    m=meas(seated_tibialis(P,g,0.0)); CAL['stib_seat']=m['pelv']-0.0015
    P.apply(seated_tibialis(P,g,0.0)); CAL['stib_rear']=_ext(1,max,(CAL['stib_seat'],CAL['stib_seat']+0.30))
    print('CAL seated tibialis seat',round(CAL['stib_seat'],4),'rear',round(CAL['stib_rear'],4),flush=True)
def stib_chair(setting):
    r=CAL['stib_rear']+0.05; return _chair(setting,CAL['stib_seat'],r-0.46,r)
# ------------------------------------------------------------------ heel elevated squat (feet on a slant board, knees travel forward)
HSQ=dict(half=0.13,toe=6.0,pitch=14.0,lam=40.0,thang=-6.0,lean=26.0,arm=86.0,lip=0.012)
def _hsq_ball(P,sd,sg):
    yb=f0(P,sd).y*P.L[sd]['foot']; y0=yb-0.08; return V((sg*HSQ['half'],yb,0.0)),y0
@fast
def heel_squat(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; bz=ballz(P,g); tp=math.tan(rad(HSQ['pitch'])); legs={}; As=None
    for sd,sg in (('L',1),('R',-1)):
        b,y0=_hsq_ball(P,sd,sg); ball=V((b.x,b.y,bz+HSQ['lip']+(b.y-y0)*tp))
        A,fd,fu=_ballankle(P,sd,ball,HSQ['pitch']); fd=Rz(sg*HSQ['toe'])@fd; fu=Rz(sg*HSQ['toe'])@fu
        legs[sd]=dict(ankle=A,pole=(sg*0.12,-1,0),foot=(fd,fu),toes=0.0)
        if sd=='L': As=A
    l=rad(HSQ['lam']); a=rad(HSQ['thang']); kn=As+V((0,-sh*math.sin(l),sh*math.cos(l))); H1=kn+V((0,th*math.cos(a),th*math.sin(a)))
    H0=V((0,As.y+0.01,As.z+LG(P)*SOFT)); k=e; H=H0.lerp(H1,k)
    p=dict(hip=V((0,0,H.z)),rot=Rx(HSQ['lean']*k),spine=(-6*k,0,0),neck=(-20*k,0,0),legs=legs,
           arms={sd:sweep(sg,HSQ['arm']*k+4,curl=100-55*k) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.L',V((0,H.y,H.z)))
def cal_hsq(P,g,meas):
    b,y0=_hsq_ball(P,'L',1); CAL['hsq_y0']=y0; print('CAL heel squat board front y',round(y0,4),flush=True)
def hsq_board(setting):
    y0=CAL['hsq_y0']; y1=y0+0.34; tp=math.tan(rad(HSQ['pitch'])); w=0.62; h0=HSQ['lip']; h1=h0+(y1-y0)*tp; pts=[]
    for x in (-w/2,w/2): pts+=[(x,y0,0.0),(x,y1,0.0),(x,y0,h0),(x,y1,h1)]
    return _hull(setting,pts)
# ------------------------------------------------------------------ ATG split squat (front foot flat, knee travels far past the toes, rear knee sinks toward the floor)
ATG=dict(half=0.11,fy=-0.40,lam=40.0,k1=134.0,kz=0.075,pitch=62.0,kf0=20.0,rr=0.985,l0=6.0,l1=16.0)
def _atg_geom(P,g):
    mk=('atg',id(P))
    if mk in MEM: return MEM[mk]
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); hxj=abs(P.h('upperleg01.L').x); Af=V((ATG['half'],ATG['fy'],az))
    l=rad(ATG['lam']); Kf=Af+V((0,-sh*math.sin(l),sh*math.cos(l))); an=rad(ATG['lam']+180-ATG['k1']); H1=Kf+V((0,th*math.sin(an),-th*math.cos(an)))
    dz=H1.z-ATG['kz']; dx=ATG['half']-hxj; KR=V((-ATG['half'],H1.y+math.sqrt(max(th*th-dz*dz-dx*dx,1e-4)),ATG['kz']))
    kl=M7.kneel_leg(P,g,'R',-1,KR,pitch=ATG['pitch']); Ar=kl['A']
    df=_dflex(th,sh,ATG['kf0']); Lr=LG(P)*ATG['rr']
    zf=lambda y: Af.z+math.sqrt(max(df*df-(y-Af.y)**2,0.0)); zr=lambda y: Ar.z+math.sqrt(max(Lr*Lr-(y-Ar.y)**2-dx*dx,0.0))
    lo,hi=Af.y,Ar.y
    for it in range(40):
        m=(lo+hi)/2
        if zf(m)>zr(m): lo=m
        else: hi=m
    y0=(lo+hi)/2; H0=V((H1.x,y0,min(zf(y0),zr(y0))))
    MEM[mk]=dict(Af=Af,Ar=Ar,fd=kl['fd'],fu=kl['fu'],H0=H0,H1=H1); return MEM[mk]
@fast
def atg_split_squat(P,g,e):
    G=_atg_geom(P,g); k=ss(0.0,1.0,e); H=G['H0'].lerp(G['H1'],k); Lr=ATG['l0']+(ATG['l1']-ATG['l0'])*k; R=Rx(Lr*0.6)
    p=dict(hip=V((0,0,H.z)),rot=R,spine=(Lr*0.4,0,0),neck=(-Lr*0.8,0,0),breath=0.6*e,
           legs={'L':dict(ankle=G['Af'],pole=(0.04,-1,0.1),foot=flat(P,'L')),'R':dict(ankle=G['Ar'],pole=(0,-0.3,-1),foot=(G['fd'],G['fu']),toes=ATG['pitch'])},arms=dummy_arms())
    put(P,p,'upperleg01.L',V((0,H.y,H.z)))
    # arms hang relaxed and drift forward for balance at the bottom (hands on the hips pulled the shoulders back and creased the chest)
    a_=8.0+30.0*k; p['arms']={'L':sweep(1,a_,out=0.07,curl=55,bend=14),'R':sweep(-1,a_,out=0.07,curl=55,bend=14)}; return p
# ------------------------------------------------------------------ nordic hamstring curl (kneeling, body in one line, lowers forward from the knees)
NC=dict(a1=58.0)
@fast
def nordic_curl(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; kz=0.050+CAL.get('nord',0.0); azt=0.045+CAL.get('nord_foot',0.0); a=NC['a1']*ss(0.0,1.0,e)
    hx=abs(P.h('upperleg01.L').x); HL=V((hx,0,kz))+V((0,-th*math.sin(rad(a)),th*math.cos(rad(a)))); R=Rx(a)
    arms={}
    for sd,sg in (('L',1),('R',-1)):
        arms[sd]=dict(upper=R@V((sg*0.30,-0.25,-0.92)),fore=R@V((sg*0.12,-1.0,0.45)),pole=R@V((sg*0.4,1,0)),curl=35,unsplay=1.0)
    p=dict(hip=V((0,0,HL.z)),rot=R,spine=(0,0,0),neck=(-a*0.35,0,0),breath=0.0,legs=dummy_legs(),arms=arms)
    put(P,p,'upperleg01.L',HL); P.apply(p); dz=azt-kz
    for sd,sg in (('L',1),('R',-1)):
        K=V((sg*hx,0,kz)); H=P.head('upperleg01.'+sd)
        p['legs'][sd]=dict(thigh=K-H,shin=V((0,math.sqrt(sh*sh-dz*dz),dz)),foot=(V((0,1,-0.10)),V((0,0,-1))))
    return p
# ------------------------------------------------------------------ nordic bar (heels anchored under a low padded bar)
def cal_nord(P,g,meas):
    M7.cal_knee('nord',nordic_curl,'footL')(P,g,meas)
    P.apply(nordic_curl(P,g,0.0)); CAL['nord_bar']=max(_part_ext('L',2,max,pref=('foot',)),_part_ext('R',2,max,pref=('foot',))); CAL['nord_ay']=P.head('foot.L').y
    print('CAL nordic bar bottom',round(CAL['nord_bar'],4),'ankle y',round(CAL['nord_ay'],4),flush=True)
def nord_bar(setting):
    z0=CAL['nord_bar']+0.002; y=CAL['nord_ay']+0.01; t=0.07
    return _boxes(setting,[(0,y,z0+t/2,0.56,t,t)]+[(sx*0.30,y,(z0+t)/2,0.04,0.05,z0+t) for sx in (-1,1)])
# ------------------------------------------------------------------ walks in place (heel walk, toe walk, backward walk): one seamless step cycle
# These are cycle moves (e = plain time, 0 to 1 is one full stride of both legs). treat_b2 encodes them through one_cycle from cycle_<move>.json.
CYC=dict(n=24,fps=20)
def _cyc_json(move,peak):
    import json,os
    n=CYC['n']; J=dict(n=n,fps=CYC['fps'],src=list(range(n)),peak=peak,frames={'phase':[i/n for i in range(n)]},range={'phase':[0.0,1.0]})
    json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'cycle_{move}.json'),'w'))
def _gait_foot(P,g,sd,sg,ph,G):
    az=az0(P,g); bz=ballz(P,g); s=G['step']; d=G['dir']; du=G['duty']; hx=G['half']; fl=P.L[sd]['foot']
    if ph<du: u=ph/du; y=d*(-s/2+s*u); lift=0.0; sw=None
    else: u=(ph-du)/(1-du); y=d*(s/2-s*ss(0.0,1.0,u)); lift=G['lift']*math.sin(math.pi*u); sw=u
    if G['style']=='heel':
        R=Rx(-G['pitch']*(1-math.sin(math.pi*sw)) + G['relax']*math.sin(math.pi*sw)) if sw is not None else Rx(-G['pitch']); A0=V((sg*hx,y,az))      # swing: the foot relaxes toes down while the knee bends; heel=V((A0.x,y+0.05,g)); A=heel+R@(A0-heel)+V((0,0,lift)); return A,(R@f0(P,sd),R@V((0,0,1))),0.0
    if G['style']=='toe': p=G['pitch']
    else:
        p=G['pitch']*(max(0.9*math.sin(math.pi*sw),ss(0.55,1.0,sw)) if sw is not None else 1.0-ss(0.0,0.30,ph/du))      # swing: the heel stays up so the bent leg does not over flex the ankle     # backward: the toes reach back and land first, then the heel lowers
    ball=V((sg*hx,y+f0(P,sd).y*fl,bz+lift)); A,fd,fu=_ballankle(P,sd,ball,p); return A,(fd,fu),(p*0.9 if (sw is None and p>0) else 0.0)
def _gait(P,g,t,G):
    phs={'L':t%1.0,'R':(t+0.5)%1.0}; legs={}; zs=[]
    for sd,sg in (('L',1),('R',-1)):
        A,ft,tz=_gait_foot(P,g,sd,sg,phs[sd],G); legs[sd]=dict(ankle=A,pole=(sg*0.1,-1,0),foot=ft,toes=tz)
    mk=('gait',id(P),G['style'],G['dir'])
    if mk not in MEM:
        A,_,_=_gait_foot(P,g,'L',1,0.0,G); A2,_,_=_gait_foot(P,g,'L',1,G['duty']*0.999,G)
        MEM[mk]=min(a.z+math.sqrt(max((LG(P)*G['ext'])**2-a.y**2,0.01)) for a in (A,A2))
    z=MEM[mk]-G['bob']*(0.5+0.5*math.cos(4*math.pi*t)); x=G['sway']*math.sin(2*math.pi*t)
    aL=G['arm']*math.cos(2*math.pi*(t+0.5))*G['dir']; R=Rx(G['lean'])
    p=dict(hip=V((0,0,z)),rot=R,spine=(0,0,0),neck=(-G['lean']*0.7,0,0),breath=0.0,legs=legs,
           arms={'L':sweep(1,aL+4,out=0.07,curl=70,bend=14),'R':sweep(-1,-aL+4,out=0.07,curl=70,bend=14)})
    return put(P,p,'upperleg01.L',V((x+abs(P.h('upperleg01.L').x),0.0,z)),axes=(0,1,2))
HW=dict(style='heel',dir=1,step=0.12,duty=0.6,lift=0.05,pitch=12.0,relax=10.0,half=0.10,ext=0.975,bob=0.008,sway=0.012,arm=16.0,lean=2.0)
TW=dict(style='toe',dir=1,step=0.22,duty=0.6,lift=0.05,pitch=36.0,half=0.10,ext=0.975,bob=0.008,sway=0.012,arm=16.0,lean=1.0)
BW=dict(style='flat',dir=-1,step=0.24,duty=0.6,lift=0.05,pitch=16.0,half=0.10,ext=0.97,bob=0.010,sway=0.012,arm=14.0,lean=4.0)
@fast
def heel_walk(P,g,e): return _gait(P,g,e,HW)
@fast
def toe_walk(P,g,e): return _gait(P,g,e,TW)
@fast
def backward_walk(P,g,e): return _gait(P,g,e,BW)
def cal_hw(P,g,meas): _cyc_json('heel_walk',int(CYC['n']*0.8))
def cal_tw(P,g,meas): _cyc_json('toe_walk',int(CYC['n']*0.8))
def cal_bw(P,g,meas): _cyc_json('backward_walk',int(CYC['n']*0.8))
# ------------------------------------------------------------------ patrick step (left foot on the step, right heel lowers to tap the floor in front, left knee over the toes)
PS=dict(step=0.20,half=0.105,k0=8.0,k1=76.0,kr=8.0,hy=-0.24,heel=16.0,hang=20.0,lean=6.0)
def _circ(c1,r1,c2,r2):
    d=(c2-c1).length; a=(r1*r1-r2*r2+d*d)/(2*d); h=math.sqrt(max(r1*r1-a*a,0.0)); m=c1+(c2-c1)*(a/d); n=V((-(c2-c1).y,(c2-c1).x)).normalized()*h
    s1=m+n; s2=m-n; return s1 if s1.y>s2.y else s2      # 2D (y,z) as Vector((y,z)): keep the higher one
def _ps_geom(P,g):
    mk=('ps',id(P))
    if mk in MEM: return MEM[mk]
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); hx=PS['half']; hxj=abs(P.h('upperleg01.L').x); ox=(hx-hxj)
    AL=V((hx,0,az+PS['step'])); R=Rx(-PS['heel']); A0=V((-hx,PS['hy'],az)); heel=V((-hx,PS['hy']+0.05,g)); ARb=heel+R@(A0-heel)
    rL=math.sqrt(_dflex(th,sh,PS['k1'])**2-ox*ox); rR=math.sqrt(_dflex(th,sh,PS['kr'])**2-ox*ox)
    s=_circ(V((AL.y,AL.z)),rL,V((ARb.y,ARb.z)),rR); H1=V((hxj,s.x,s.y))
    d0=_dflex(th,sh,PS['k0']); H0=V((hxj,AL.y+0.02,AL.z+math.sqrt(d0*d0-0.02**2-ox*ox)))
    MEM[mk]=dict(AL=AL,ARb=ARb,H0=H0,H1=H1,hxj=hxj); return MEM[mk]
@fast
def patrick_step(P,g,e):
    G=_ps_geom(P,g); k=ss(0.0,1.0,e); HL=G['H0'].lerp(G['H1'],k); HR=HL-V((2*G['hxj'],0,0)); th=P.L['R']['thigh']; sh=P.L['R']['shin']
    Ah=HR+V((0,-0.20,-1)).normalized()*_dflex(th,sh,PS['hang']); A=Ah.lerp(G['ARb'],ss(0.0,1.0,e)); dv=A-HR
    if dv.length>LG(P)*0.995: A=HR+dv.normalized()*LG(P)*0.995
    pr=PS['hang']*(1-k)-PS['heel']*k; Rr=Rx(pr); Lr=PS['lean']*(0.5+0.5*k); R=Rx(Lr*0.6)
    p=dict(hip=V((0,0,HL.z)),rot=R,spine=(Lr*0.4,0,0),neck=(-Lr*0.6,0,0),breath=0.5*e,
           legs={'L':dict(ankle=G['AL'],pole=(0.06,-1,0.1),foot=flat(P,'L')),'R':dict(ankle=A,pole=(-0.05,-1,0.1),foot=(Rr@f0(P,'R'),Rr@V((0,0,1))))},arms=dummy_arms())
    put(P,p,'upperleg01.L',HL,axes=(1,2)); p['arms']=M.hips_hands(p['hip'],R); return p
def ps_step(setting): return _boxes(setting,[(0.15,0.02,PS['step']/2,0.36,0.40,PS['step'])])
# ------------------------------------------------------------------ skater hop (lateral bound from the left leg to the right; the ping-pong plays it back the other way)
SK=dict(wa=0.36,k0=60.0,k1=14.0,h=0.14,lean0=30.0,lean1=14.0,pt=36.0,pa=26.0,cross=0.08,back=0.26,lift=0.12,km=50.0,arm0=-25.0,arm1=70.0,armm=22.0)
def _sk_half(P,g,u,sg):
    """Pose for u in 0 to 0.5 of the bound, pushing off the leg on side sg (+1 left). At u = 0.5 the pose is mirror symmetric."""
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); bz=ballz(P,g); hxj=abs(P.h('upperleg01.L').x)
    st,fr=('L','R') if sg>0 else ('R','L')
    def ground(v):
        k=SK['k0']+(SK['k1']-SK['k0'])*ss(0.0,0.25,v); pt=SK['pt']*ss(0.10,0.25,v)
        ball=V((sg*SK['wa'],f0(P,st).y*P.L[st]['foot'],bz)); A,fd,fu=_ballankle(P,st,ball,pt); dL=_dflex(th,sh,k)
        Hs=V((A.x,A.y+0.04,A.z+math.sqrt(max(dL*dL-0.04**2,0.01)))); return A,(fd,fu),pt,Hs
    A_to,ft_to,pt_to,Hs_to=ground(0.25)
    dmid=_dflex(th,sh,SK['km']); rel_mid=V((0,0.06,-dmid))
    if u<=0.25:
        A,ft,pt,Hs=ground(u); C=Hs-V((sg*hxj,0,0)); stance=dict(ankle=A,pole=(sg*0.15,-1,0),foot=ft,toes=pt)
    else:
        w=(u-0.25)/0.25; C0=Hs_to-V((sg*hxj,0,0)); C=V((C0.x*(1-w),C0.y,C0.z+SK['h']*(1-(1-w)**2)))
        Hs=C+V((sg*hxj,0,0)); rel=(A_to-Hs_to).lerp(rel_mid,ss(0.0,1.0,w)); p_=pt_to+(SK['pa']-pt_to)*w; Rf=Rx(p_)
        stance=dict(ankle=Hs+rel,pole=(sg*0.15,-1,0),foot=(Rf@f0(P,st),Rf@V((0,0,1))),toes=pt_to*(1-ss(0.0,0.3,w)))
    Hf=C-V((sg*hxj,0,0)); Hf_to=Hs_to-V((2*sg*hxj,0,0))
    Af_g=Hs_to+V((0,0,-dmid))*0+V((sg*SK['cross'],SK['back'],0))+V((0,0,-(Hs_to.z-az-SK['lift'])))      # crossed behind the stance leg
    rel0=Af_g-Hf_to; rel0=rel0.normalized()*min(rel0.length,_dflex(th,sh,30.0)); w2=ss(0.25,0.5,u); rel=rel0.lerp(rel_mid,w2); Af=Hf+rel; pf=SK['pa']; Rp=Rx(pf)      # the crossed leg keeps a soft knee (never locked)
    free=dict(ankle=Af,pole=(-sg*0.05,-1,0),foot=(Rp@f0(P,fr),Rp@V((0,0,1))))
    lean=SK['lean0']+(SK['lean1']-SK['lean0'])*ss(0.15,0.5,u)
    aS=SK['arm0']+(SK['armm']-SK['arm0'])*ss(0.05,0.5,u); aF=SK['arm1']+(SK['armm']-SK['arm1'])*ss(0.05,0.5,u)
    p=dict(hip=V((0,0,C.z)),rot=Rx(lean),spine=(-4,0,0),neck=(-lean*0.7,0,0),breath=0.0,legs={st:stance,fr:free},
           arms={st:sweep(sg,aS,out=0.10,curl=70,bend=14),fr:sweep(-sg,aF,out=0.10,curl=70,bend=14)})
    return put(P,p,'upperleg01.'+st,Hs,axes=(0,1,2))
@fast
def skater_hop(P,g,e):
    u=M10._t(e); return _sk_half(P,g,u,1) if u<=0.5 else _sk_half(P,g,1.0-u,-1)
# ------------------------------------------------------------------ split jump (left foot forward lunge, jump, switch, land in a right foot forward lunge)
SPJ=dict(half=0.11,fy=-0.34,by=0.44,lam=8.0,ta=6.0,pt=56.0,ptt=62.0,fpt=30.0,kto=14.0,h=0.20,km=62.0,pa=30.0,lean=8.0,arm0=-30.0,arm1=55.0,armm=12.0,rr=0.98)
def _spj_half(P,g,u,sg):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); bz=ballz(P,g); hxj=abs(P.h('upperleg01.L').x); hx=SPJ['half']
    fr_,rr_=('L','R') if sg>0 else ('R','L')
    def feet(v):
        fp=SPJ['fpt']*ss(0.15,0.30,v); rp=SPJ['pt']+(SPJ['ptt']-SPJ['pt'])*ss(0.0,0.30,v)
        bf=V((sg*hx,SPJ['fy']+f0(P,fr_).y*P.L[fr_]['foot'],bz)); Af,fdf,fuf=_ballankle(P,fr_,bf,fp)
        br=V((-sg*hx,SPJ['by'],bz)); Ar,fdr,fur=_ballankle(P,rr_,br,rp); return (Af,(fdf,fuf),fp),(Ar,(fdr,fur),rp)
    mk=('spj',id(P),sg)
    if mk not in MEM:
        (Af,_,_),(Ar,_,_)=feet(0.0); l=rad(SPJ['lam']); a=rad(SPJ['ta'])
        Kf=Af+V((0,-sh*math.sin(l),sh*math.cos(l))); Hb=Kf+V((0,th*math.cos(a),th*math.sin(a)))
        (Af2,_,_),(Ar2,_,_)=feet(0.30); df=_dflex(th,sh,SPJ['kto']); Lr=LG(P)*SPJ['rr']; ox=hx-hxj
        best=None
        for i in range(81):
            y=Af2.y+(Ar2.y-Af2.y)*i/80; zf=Af2.z+math.sqrt(max(df*df-(y-Af2.y)**2-ox*ox,0)); zr=Ar2.z+math.sqrt(max(Lr*Lr-(y-Ar2.y)**2-ox*ox,0)); z=min(zf,zr)
            if best is None or z>best[1]: best=(y,z)
        MEM[mk]=(V((sg*hxj,Hb.y,Hb.z)),V((sg*hxj,best[0],best[1])))
    Hb,Hto=MEM[mk]; dmid=_dflex(th,sh,SPJ['km']); rel_mid=V((0,0.04,-dmid))
    (Af,ftf,fp),(Ar,ftr,rp)=feet(min(u,0.30))
    if u<=0.30:
        Hf=Hb.lerp(Hto,ss(0.0,0.30,u))
        legs={fr_:dict(ankle=Af,pole=(sg*0.05,-1,0.1),foot=ftf,toes=fp),rr_:dict(ankle=Ar,pole=(0,-0.3,-1),foot=ftr,toes=rp)}
    else:
        w=(u-0.30)/0.20; Hf=V((Hto.x,Hto.y*(1-w),Hto.z+SPJ['h']*(1-(1-w)**2))); Hr=Hf-V((2*sg*hxj,0,0)); Hr_to=Hto-V((2*sg*hxj,0,0)); s_=ss(0.0,1.0,w)
        relf=(Af-Hto).lerp(rel_mid,s_); relr=(Ar-Hr_to).lerp(rel_mid,s_); pf=fp+(SPJ['pa']-fp)*w; pr=rp+(SPJ['pa']-rp)*w; Rf=Rx(pf); Rr=Rx(pr)
        legs={fr_:dict(ankle=Hf+relf,pole=(sg*0.05,-1,0),foot=(Rf@f0(P,fr_),Rf@V((0,0,1))),toes=fp*(1-s_)),
              rr_:dict(ankle=Hr+relr,pole=(0,-1,-0.3*(1-s_)),foot=(Rr@f0(P,rr_),Rr@V((0,0,1))),toes=rp*(1-ss(0.0,0.4,w)))}
    aF=SPJ['arm0']+(SPJ['armm']-SPJ['arm0'])*ss(0.05,0.5,u); aR=SPJ['arm1']+(SPJ['armm']-SPJ['arm1'])*ss(0.05,0.5,u)
    p=dict(hip=V((0,0,Hf.z)),rot=Rx(SPJ['lean']),spine=(0,0,0),neck=(-SPJ['lean']*0.7,0,0),breath=0.0,legs=legs,
           arms={fr_:sweep(sg,aF,out=0.07,curl=70,bend=14),rr_:sweep(-sg,aR,out=0.07,curl=70,bend=14)})
    return put(P,p,'upperleg01.'+fr_,Hf,axes=(0,1,2))
@fast
def split_jump(P,g,e):
    u=M10._t(e); return _spj_half(P,g,u,1) if u<=0.5 else _spj_half(P,g,1.0-u,-1)
def _floor_pad(pts):
    # one extra point under the chair: a wider floor margin (the bottom corners decoded 1 off when the chair legs sat 30 px from the edge)
    z0=min(p.z for p in pts); cx=sum(p.x for p in pts)/len(pts); cy=sum(p.y for p in pts)/len(pts)
    return pts+[type(pts[0])((cx,cy,z0-0.10))]
NEW={
 'seated_tibialis':dict(mus=('tib',),param=seated_tibialis,calib=cal_stib,char='kai_v6',cam=(None,None,64,6),prop=stib_chair,prop_frame=True,frame_pts=_floor_pad),
 'heel_squat':dict(mus=('quads',),param=heel_squat,calib=cal_hsq,char='ana',cam=(None,None,66,6),prop=hsq_board,prop_frame=True),
 'atg_split_squat':dict(mus=('quads.L','glutes.L'),param=atg_split_squat,char='kai_v6',cam=(None,None,66,6)),
 'nordic_curl':dict(mus=('hams',),param=nordic_curl,calib=cal_nord,char='kai_v6',cam=(None,None,90,6),prop=nord_bar,prop_frame=True),
 'heel_walk':dict(mus=('tib',),param=heel_walk,cycle=True,calib=cal_hw,char='kai_v6',cam=(None,None,72,6)),
 'toe_walk':dict(mus=('calves',),param=toe_walk,cycle=True,calib=cal_tw,char='ana',cam=(None,None,72,6)),
 'backward_walk':dict(mus=('quads',),param=backward_walk,cycle=True,calib=cal_bw,char='kai_v6',cam=(None,None,74,6)),
 'patrick_step':dict(mus=('quads.L',),param=patrick_step,char='ana',cam=(None,None,70,6),prop=ps_step,prop_frame=True),
 'skater_hop':dict(mus=('glutes','quads'),param=skater_hop,char='kai_v6',cam=(None,None,0,16)),
 'split_jump':dict(mus=('quads','glutes'),param=split_jump,char='ana',cam=(None,None,72,6)),
}
M.MOVES.update(NEW)
