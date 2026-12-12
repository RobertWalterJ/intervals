# Batch 3B moves (sit_to_stand, step_up, bulgarian_split, sl_rdl, good_morning, bent_knee_calf, fire_hydrant, chair_dip, mountain_climber, squat_jump).
# Written like moves9: each is fn(P,g,e) giving the whole pose for an eased phase e (0 = first frame, 1 = last).
# Dynamic moves (mountain_climber, squat_jump) undo the cosine easing of render_v8 (_t) so that the frames are evenly spaced in time.
import math
from mathutils import Vector as V,Matrix
from pose import Rx,Ry,Rz
import bpy
import moves3d as M
import moves7 as M7
import moves8 as M8
import moves9 as M9
from moves7 import SOFT,FIX,CAL,MEM,fast,put,planted,sweep,nlerp,ARM,LG,az0,ballz,f0,rad,dummy_legs,dummy_arms,back_leg
from moves8 import tab,cal_tab,ss,DEG
from moves9 import _ext
I3=Matrix.Identity(3); flat=M.flat
def _t(e):
    """render_v8 eases the phase as e = 0.5 - 0.5 cos(pi t); this returns the plain time t (0 to 1)."""
    return math.acos(max(-1.0,min(1.0,1.0-2.0*e)))/math.pi
def _boxes(setting,boxes):
    """One solid mesh named st_wall (like the other props) made of axis aligned boxes (cx,cy,cz,sx,sy,sz)."""
    import bmesh
    o=bpy.data.objects.get('st_wall')
    if not o:
        me=bpy.data.meshes.new('st_wall'); o=bpy.data.objects.new('st_wall',me); bpy.context.scene.collection.objects.link(o); me.materials.append(M8._mat(setting))
    bm=bmesh.new()
    for cx,cy,cz,sx,sy,sz in boxes:
        bmesh.ops.create_cube(bm,size=1.0,matrix=Matrix.Translation((cx,cy,cz))@Matrix.Diagonal((sx,sy,sz,1.0)))
    bm.to_mesh(o.data); bm.free(); o.data.update(); o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,1,1)
    return o
def _chair(setting,top,front,rear,w=0.46,back=0.36):
    """Plain chair: seat slab, four legs, a backrest panel behind the rear edge. top = seat top height, y runs front (smaller) to rear."""
    t=0.04; lg=0.035; yc=(front+rear)/2; d=rear-front; bx=[(0,yc,top-t/2,w,d,t)]
    for sx in (-1,1):
        for y in (front+0.03,rear-0.03): bx.append((sx*(w/2-0.03),y,(top-t)/2,lg,lg,top-t))
    bx.append((0,rear+0.015,top+back/2,w,0.03,back))
    return _boxes(setting,bx)
def _block(setting,top,y0,y1,w):
    """A solid step or bench: top height, y from y0 to y1, width w, standing on the floor."""
    return _boxes(setting,[(0,(y0+y1)/2,top/2,w,y1-y0,top)])
from pose import perp
def _knee(P,sd,H,A,pole):
    th=P.L[sd]['thigh']; sh=P.L[sd]['shin']; d=A-H; D=min(d.length,(th+sh)*0.9995); dn=d.normalized(); a=(th*th-sh*sh+D*D)/(2*D); hh=math.sqrt(max(th*th-a*a,0))
    return H+dn*a+perp(V(pole),dn).normalized()*hh,H+dn*D
def _footrel(P,sd,H,A,pole,dorsi):
    """Foot orientation (dir, up) that gives the requested ankle angle (dorsiflexion positive) for a leg posed with hip H, ankle A and knee pole."""
    K_,A_=_knee(P,sd,H,A,pole); sv=(A_-K_).normalized(); ar=(P.h('foot.'+sd)-P.h('lowerleg01.'+sd)).angle(P.h('toe2-1.'+sd)-P.h('foot.'+sd))
    fd=Rx(-math.degrees(ar+math.radians(dorsi)))@sv; return fd,V((0,fd.z,-fd.y)),sv,ar
# ------------------------------------------------------------------ sit to stand (off a chair, no hands)
STS=dict(half=0.115,lam=6.0,thang=3.0,toe=6.0,lean=30.0)
def _sts_hips(P,g):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; l=rad(STS['lam']); a=rad(STS['thang'])
    kn=V((0,-sh*math.sin(l),az+sh*math.cos(l))); H0=kn+V((0,th*math.cos(a),th*math.sin(a))); H1=V((0,0.012,az+LG(P)*SOFT)); return az,H0,H1
@fast
def sit_to_stand(P,g,e):
    az,H0,H1=_sts_hips(P,g)
    yk=ss(0.0,0.70,e); zk=ss(0.12,1.0,e)
    H=V((0,H0.y+(H1.y-H0.y)*yk,H0.z+(H1.z-H0.z)*zk))
    L=8.0*(1-ss(0.3,1.0,e))+STS['lean']*math.sin(math.pi*ss(0.0,0.8,e))*(1-ss(0.72,1.0,e))
    arm=60+25*math.sin(math.pi*e)
    p=dict(hip=V((0,0,H.z)),rot=Rx(L*0.55),spine=(L*0.45,0,0),neck=(-L*0.6,0,0),breath=0.0,
           legs={sd:dict(ankle=V((sg*STS['half'],0,az)),pole=(sg*0.12,-1,0),foot=flat(P,sd,Rz(sg*STS['toe']))) for sd,sg in (('L',1),('R',-1))},
           arms={sd:sweep(sg,arm,out=0.06,curl=60) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.L',H)
def cal_sts(P,g,meas):
    m=meas(sit_to_stand(P,g,0.0)); CAL['sts_seat']=m['pelv']-0.0015
    P.apply(sit_to_stand(P,g,0.0)); CAL['sts_rear']=_ext(1,max,(CAL['sts_seat'],CAL['sts_seat']+0.30))
    print('CAL sit to stand seat top',round(CAL['sts_seat'],4),'body rear y',round(CAL['sts_rear'],4),flush=True)
def sts_chair(setting):
    r=CAL['sts_rear']+0.05; return _chair(setting,CAL['sts_seat'],r-0.46,r)
# ------------------------------------------------------------------ step up (left foot on the step, right knee drives up)
SU=dict(step=0.24,half=0.105,yr=0.40,lean=12.0,el=0.18,pin=35.0,hang=25.0,kf=62.0)
def _dflex(th,sh,f): return math.sqrt(th*th+sh*sh+2*th*sh*math.cos(rad(f)))
def _ballankle(P,sd,ball,pitch):
    fl=P.L[sd]['foot']; fd=Rx(pitch)@f0(P,sd); return V(ball)-fd*fl,fd,Rx(pitch)@V((0,0,1))
@fast
def step_up(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); zs=SU['step']; hx=SU['half']; yr=SU['yr']; bz=ballz(P,g)
    z0=az+_dflex(th,sh,12.0); z1=az+zs+math.sqrt(_dflex(th,sh,9.0)**2-0.02**2)
    H=V((0,yr+(0.02-yr)*ss(0.0,1.0,e),z0+(z1-z0)*ss(0.1,1.0,e)))
    # right foot: ball of the foot pinned while the heel rises, then it swings up to a hanging position under the lifted knee
    ball=V((-hx,yr+f0(P,'R').y*P.L['R']['foot'],bz)); el=SU['el']
    A0=V((-hx,yr,az)); Apin=lambda pt: _ballankle(P,'R',ball,pt)[0]-_ballankle(P,'R',ball,0.0)[0]+A0
    pt=SU['pin']*ss(0.0,el,e)
    if e<=el:
        A=Apin(pt); fd=Rx(pt)@f0(P,'R'); fu=Rx(pt)@V((0,0,1)); tb=pt
    else:
        K1=V((0,0.02,z1))+V((0,-math.sin(rad(SU['kf'])),-math.cos(rad(SU['kf']))))*th; A1=K1+V((0,0.12,-1)).normalized()*sh+V((-hx,0,0))
        s=ss(el,1.0,e); A=Apin(SU['pin']).lerp(A1,s)+V((0,0,0.08*math.sin(math.pi*s)))
        b=SU['pin']+(SU['hang']-SU['pin'])*s; fd=Rx(b)@f0(P,'R'); fu=Rx(b)@V((0,0,1)); tb=b*(1-s)
    Lr=SU['lean']*(1-ss(0.2,1.0,e)); R=Rx(Lr*0.6)
    p=dict(hip=V((0,0,H.z)),rot=R,spine=(Lr*0.4,0,0),neck=(-Lr*0.5,0,0),
           legs={'L':dict(ankle=V((hx,0,az+zs)),pole=(0.12,-1,0.1),foot=flat(P,'L')),'R':dict(ankle=A,pole=(-0.1,-1,0),foot=(fd,fu),toes=tb)},arms=dummy_arms())
    put(P,p,'upperleg01.L',H); p['arms']=M.hips_hands(p['hip'],R); return p
def su_step(setting): return _block(setting,SU['step'],-0.24,0.10,0.5)
# ------------------------------------------------------------------ bulgarian split squat (rear foot on a bench)
BG=dict(bench=0.45,half=0.115,lam=18.0,thang=6.0,ft=38.0,fr=115.0,l0=6.0,l1=16.0,td=0.24)
def _bg_geom(P,g):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); l=rad(BG['lam']); a=rad(BG['thang'])
    yf=sh*math.sin(l)-th*math.cos(a); zb=az+sh*math.cos(l)+th*math.sin(a); zt=az+math.sqrt(_dflex(th,sh,BG['ft'])**2-yf*yf)
    azr=BG['bench']+0.045+CAL.get('bg_foot',0.0); ya=math.sqrt(_dflex(th,sh,BG['fr'])**2-(zb-azr)**2)
    return az,yf,zb,zt,azr,ya
@fast
def bulgarian_split(P,g,e):
    az,yf,zb,zt,azr,ya=_bg_geom(P,g); h=BG['half']; H=V((0,0,zt+(zb-zt)*ss(0.0,1.0,e))); Lr=BG['l0']+(BG['l1']-BG['l0'])*ss(0.0,1.0,e); R=Rx(Lr*0.5)
    p=dict(hip=V((0,0,H.z)),rot=R,spine=(Lr*0.5,0,0),neck=(-Lr*0.7,0,0),
           legs={'L':dict(ankle=V((h,yf,az)),pole=(0.03,-1,0.1),foot=flat(P,'L')),'R':dict(ankle=V((-h,ya,azr)),pole=(0,-0.2,-1),foot=(V((0,1,-BG['td'])),V((0,BG['td'],-1))))},arms=dummy_arms())
    put(P,p,'upperleg01.L',V((0,0,H.z)),axes=(2,)); put(P,p,'upperleg01.L',V((0,0,H.z)),axes=(1,2)) if False else None
    P.apply(p); d=V((0,0,0))
    H0=P.head('upperleg01.L'); p['hip']=V(p['hip'])+V((0,-H0.y,0)); P.apply(p)
    p['arms']=M.hips_hands(p['hip'],R); return p
def cal_bg(P,g,meas):
    for it in range(3):
        m=meas(bulgarian_split(P,g,0.0)); CAL['bg_foot']=CAL.get('bg_foot',0.0)+(BG['bench']+0.002-m['footR'])
        print('CAL bulgarian rear foot',it,round(m['footR']*1000,1),round(CAL['bg_foot']*1000,1),flush=True)
    CAL['bg_ya']=_bg_geom(P,g)[5]
def bg_bench(setting): y=CAL['bg_ya']; return _block(setting,BG['bench'],y+0.02,y+0.42,0.5)
# ------------------------------------------------------------------ single leg Romanian deadlift (stands on the left leg, right leg floats back)
RD=dict(xa=0.15,ps0=24.0,ps1=80.0,t1=80.0,f0=8.0,f1=18.0,back=0.08)
@fast
def sl_rdl(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); k=ss(0.0,1.0,e)
    T=2.0+(RD['t1']-2.0)*k; psi=RD['ps0']+(RD['ps1']-RD['ps0'])*k; fl=RD['f0']+(RD['f1']-RD['f0'])*k; dy=0.02+RD['back']*k
    H=V((RD['xa'],dy,az+math.sqrt(_dflex(th,sh,fl)**2-dy*dy)))
    d=V((-0.03,math.sin(rad(psi)),-math.cos(rad(psi))))
    p=dict(hip=V((0,0,H.z)),rot=Rx(T*0.9),spine=(T*0.1,0,0),neck=(-T*0.35,0,0),breath=0.0,
           legs={'L':dict(ankle=V((RD['xa'],0,az)),pole=(0.05,-1,0.1),foot=flat(P,'L')),'R':dict(dir=d,ext=0.995,pole=(0,-0.2,-1))},
           arms={sd:sweep(sg,3.0,out=0.07,curl=100,bend=6) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.L',H,axes=(0,1,2))
# ------------------------------------------------------------------ good morning (hands behind the head, hips travel back, back stays flat)
GMN=dict(half=0.115,T=46.0,f0=7.0,f1=24.0,back=0.15,wx=0.088,wy=0.08,wz=0.0,ha=1.0,hb=0.1,hc=0.0,pa=0.0,pc=0.0,py=0.4,pz=-0.2)
import os as _os,json as _json
if _os.environ.get('GMN'): GMN.update(_json.loads(_os.environ['GMN']))
GMOFF={}
def _gm_off(sd,e):
    T=GMOFF.get(sd)
    if not T: return V((0,0,0))
    x=min(max(e,0.0),1.0)*10; i=min(int(x),9); f=x-i; return T[i]*(1-f)+T[i+1]*f
@fast
def good_morning(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); k=ss(0.0,1.0,e)
    T=GMN['T']*k; fl=GMN['f0']+(GMN['f1']-GMN['f0'])*k; dy=0.01+GMN['back']*k; H=V((0,dy,az+math.sqrt(_dflex(th,sh,fl)**2-dy*dy)))
    R=Rx(T)
    p=dict(hip=V((0,0,H.z)),rot=R,spine=(0,0,0),neck=(-T*0.45,0,3.0*math.sin(math.pi*e)),breath=1.0*e,
           legs={sd:dict(ankle=V((sg*GMN['half'],0,az)),pole=(sg*0.1,-1,0),foot=flat(P,sd,Rz(sg*8))) for sd,sg in (('L',1),('R',-1))},arms=dummy_arms())
    put(P,p,'upperleg01.L',H); P.apply(p)
    Hd=P.head('head'); Rn=Rx(T*0.55)
    for sd,sg in (('L',1),('R',-1)):
        W=Hd+Rn@V((sg*GMN['wx'],GMN['wy'],GMN['wz']+sg*0.025))+_gm_off(sd,e); hd=Rn@V((-sg*GMN['ha'],GMN['hb'],GMN['hc'])).normalized(); hn=Rn@V((GMN['pa']*sg,-1,GMN['pc'])); hn=(hn-hd*hn.dot(hd)).normalized()
        p['arms'][sd]=dict(wrist=W,pole=(sg,GMN['py'],GMN['pz']),hand=(hd,hn),clav=3,curl=70,unsplay=1.0,even=1,thumb=-0.3)
    return p
def _gm_gap(sd):
    """Nearest pair between the posed hand and the head: (vector hand to head, distance, hand is inside the head)."""
    from mathutils.kdtree import KDTree
    body=None
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.name.startswith('st_') and o.vertex_groups.get('body'): body=o; break
    st=[(m,m.show_viewport) for m in body.modifiers if m.type in('MASK','SUBSURF')]
    for m,_ in st: m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=body.evaluated_get(dg); me=ev.to_mesh(); Wm=ev.matrix_world; R3=Wm.to_3x3()
    names={g_.index:g_.name for g_ in body.vertex_groups}; vs=body.data.vertices; hand=[]; head=[]
    for i,v in enumerate(me.vertices):
        gr=vs[i].groups; wh=0.0; wd=0.0
        for g_ in gr:
            n_=names[g_.group]
            if n_.endswith('.'+sd) and n_.startswith(('wrist','metacarpal','finger')): wh+=g_.weight
            elif n_=='head': wd+=g_.weight
        if wh>0.5: hand.append(Wm@v.co)
        if wd>0.5: head.append((Wm@v.co,(R3@v.normal).normalized()))
    kd=KDTree(len(head))
    for j,(p_,n_) in enumerate(head): kd.insert(p_,j)
    kd.balance(); best=None
    for q in hand:
        co,j,d=kd.find(q)
        if best is None or d<best[0]: best=(d,q,head[j])
    ev.to_mesh_clear()
    for m,s_ in st: m.show_viewport=s_
    d,q,(p_,n_)=best; v=p_-q; return v,d,(q-p_).dot(n_)<0
def cal_gm(P,g,meas):
    for sd in 'LR': GMOFF[sd]=[V((0,0,0)) for _ in range(11)]
    for it in range(4):
        rep=[]
        for k in range(11):
            e=k/10; P.apply(good_morning(P,g,e))
            for sd in 'LR':
                v,d,ins=_gm_gap(sd); sh=v.normalized()*((-d if ins else d)-0.003); GMOFF[sd][k]=GMOFF[sd][k]+sh*0.9
                if it==3: rep.append(round((-d if ins else d)*1000,1))
        print('CAL good morning hand gap mm',it,rep,flush=True)
# ------------------------------------------------------------------ bent knee calf raise (knees stay bent about 30 degrees, heels rise)
BK=dict(half=0.115,flex=34.0,pitch=42.0)
@fast
def bent_knee_calf(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); bz=ballz(P,g); pt=BK['pitch']*ss(0.0,1.0,e); hx=BK['half']
    H0=V((0,0.01,az+math.sqrt(_dflex(th,sh,BK['flex'])**2-0.01**2))); legs={}; dA=None
    for sd,sg in (('L',1),('R',-1)):
        ball=V((sg*hx,f0(P,sd).y*P.L[sd]['foot'],bz)); A0=V((sg*hx,0,az))
        A=_ballankle(P,sd,ball,pt)[0]-_ballankle(P,sd,ball,0.0)[0]+A0; dA=A-A0
        legs[sd]=dict(ankle=A,pole=(sg*0.12,-1,0),foot=(Rx(pt)@f0(P,sd),Rx(pt)@V((0,0,1))),toes=pt)
    R=Rx(3.0+1.0*e)
    p=dict(hip=V((0,0,H0.z)),rot=R,spine=(0,0,0),neck=(-2.0+1.0*e,0,2.0*math.sin(math.pi*e)),breath=0.8*e,legs=legs,arms=dummy_arms())
    put(P,p,'upperleg01.L',H0+dA); p['arms']=M.hips_hands(p['hip'],R); return p
def _tabletop(P,g,sp,nk,key,af):
    """moves7.tabletop with soft elbows: the arms are af times full length instead of 0.992."""
    kz=0.050+CAL.get(key,0.0); th=P.L['L']['thigh']; A=ARM(P)*af
    kl={sd:M7.kneel_leg(P,g,sd,sg,V((sg*0.10,0.0,kz))) for sd,sg in (('L',1),('R',-1))}
    def build(pitch,sp_,nk_,wy):
        p=dict(hip=V((0,0,kz+th)),rot=Rx(pitch),spine=(sp_,0,0),neck=(nk_,0,0),legs=dummy_legs(),arms={sd:planted((sg*0.17,wy,0.035),sg) for sd,sg in (('L',1),('R',-1))})
        put(P,p,'upperleg01.L',kl['L']['K']+V((0,0,th))); return p
    def solve(sp_,nk_,wy):
        lo,hi=20.0,135.0
        for it in range(13):
            m=(lo+hi)/2; p=build(m,sp_,nk_,wy); P.apply(p); d=(P.head('upperarm01.L')-V((0.17,wy,0.035))).length
            if d<A: hi=m
            else: lo=m
        return build((lo+hi)/2,sp_,nk_,wy)
    mk=(key,id(P),af)
    if mk not in MEM:
        wy=-0.55
        for it in range(4):
            p=solve(-3,-6,wy); P.apply(p); wy=P.head('upperarm01.L').y
        MEM[mk]=wy
    p=solve(sp,nk,MEM[mk]); P.apply(p)
    for sd in 'LR':
        k=kl[sd]; H=P.head('upperleg01.'+sd); p['legs'][sd]=dict(thigh=k['K']-H,shin=k['A']-k['K'],foot=(k['fd'],k['fu']),toes=k['pitch'])
    p['_kl']=kl; return p
# ------------------------------------------------------------------ fire hydrant (all fours, left knee opens out to the side)
FH=dict(ab=75.0,dors=-22.0,af=0.955,roll=8.0,tw=-8.0)
import os as _os,json as _json
if _os.environ.get('FH'): FH.update(_json.loads(_os.environ['FH']))
@fast
def fire_hydrant(P,g,e):
    p=_tabletop(P,g,-3,-6,'fire_hydrant',FH['af']); kl=p.pop('_kl'); p['rot']=Ry(-FH['roll']*ss(0.0,1.0,e))@p['rot']; p['spine']=(-3.0,0,FH['tw']*ss(0.0,1.0,e)); P.apply(p)
    put(P,p,'upperleg01.R',kl['R']['K']+V((0,0,P.L['R']['thigh'])),axes=(1,2))
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; H=P.head('upperleg01.L'); k=kl['L']; a=FH['ab']*ss(0.0,1.0,e); Rr=Ry(-a)
    s0=(k['A']-k['K']).normalized(); K1=H+Rr@V((0,0,-1))*th; A1=K1+Rr@s0*sh
    pole=Rr@V((0,0.3,-1)); fdr,fur,_,_=_footrel(P,'L',H,A1,pole,FH['dors']); w=ss(0.0,0.5,e)
    p['legs']['L']=dict(ankle=A1,pole=pole,foot=(nlerp(k['fd'],fdr,w),nlerp(k['fu'],fur,w)),toes=k['pitch']*(1-w))
    p['legs']['R']=dict(thigh=kl['R']['K']-P.head('upperleg01.R'),shin=kl['R']['A']-kl['R']['K'],foot=(kl['R']['fd'],kl['R']['fu']),toes=kl['R']['pitch'])
    p['breath']=0.8*e; p['neck']=(-6.0-1.5*e,0,2.0*math.sin(math.pi*e)); return p
def cal_fh(P,g,meas): M7.cal_knee('fire_hydrant',fire_hydrant)(P,g,meas)
# ------------------------------------------------------------------ chair dip (hands on the seat behind the hips, elbows bend back)
CDP=dict(seat=0.46,wx=0.20,wy=0.25,sy=-0.03,ya=-0.58,half=0.11,f1=14.0,f2=72.0,yw=0.0,sdy=0.14,tilt=34.0)
import os as _os,json as _json
if _os.environ.get('CDP'): CDP.update(_json.loads(_os.environ['CDP']))
def _cd_dz(P,f,e):
    u=P.L['L']['upper']; fo=P.L['L']['fore']; D=math.sqrt(u*u+fo*fo+2*u*fo*math.cos(rad(f))); dy=CDP['wy']-CDP['sy']-CDP['sdy']*e; return math.sqrt(D*D-dy*dy)
@fast
def chair_dip(P,g,e):
    az=az0(P,g); wz=CDP['seat']+0.04+CAL.get('cd_w',0.0); k=ss(0.0,1.0,e); dz=_cd_dz(P,CDP['f1']+(CDP['f2']-CDP['f1'])*k,k)
    p=dict(hip=V((0,0,0.55)),rot=Rx(0.0),spine=(0,0,0),neck=(0.0,0,2.0*math.sin(math.pi*e)),breath=1.0*e,
           legs={sd:dict(ankle=V((sg*CDP['half'],CDP['ya'],az)),pole=(sg*0.1,-1,0),foot=flat(P,sd,Rz(sg*6))) for sd,sg in (('L',1),('R',-1))},
           arms={sd:dict(wrist=V((sg*CDP['wx'],CDP['wy'],wz)),pole=(sg*0.3,1,0.0),hand=(V((sg*math.sin(rad(CDP['yw']))*math.cos(rad(CDP['tilt'])),-math.cos(rad(CDP['yw']))*math.cos(rad(CDP['tilt'])),-math.sin(rad(CDP['tilt'])))),V((0,math.sin(rad(CDP['tilt'])),-math.cos(rad(CDP['tilt']))))),clav=2,curl=75,unsplay=0.9) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperarm01.L',V((0,CDP['sy']+CDP['sdy']*k,wz+dz)),axes=(1,2))
def cal_cd(P,g,meas):
    t0=CDP['tilt']; CDP['tilt']=0.0       # the flat hand sets the seat height; the tilted hand then keeps its heel on that plane
    for it in range(3):
        m=meas(chair_dip(P,g,0.0)); CAL['cd_w']=CAL.get('cd_w',0.0)+(CDP['seat']+0.0015-min(m['handL'],m['handR']))
        print('CAL chair dip hand',it,round(m['handL']*1000,1),round(CAL['cd_w']*1000,1),flush=True)
    CDP['tilt']=t0
def cd_chair(setting): ye=CDP['wy']-0.10; return _chair(setting,CDP['seat'],ye,ye+0.44,w=0.54,back=0.34)
# ------------------------------------------------------------------ mountain climber (high plank, knees drive in alternately)
MC=dict(yin=0.16,zin=0.19,dors=-18.0,alt=80.0,dsoft=8.0,lift=0.13,pz=0.5,pe=0.5)
import os as _os,json as _json
if _os.environ.get('MC'): MC.update(_json.loads(_os.environ['MC']))
def _mc_base(P,g):
    mk=('mc',id(P))
    if mk in MEM: return MEM[mk]
    a1,W=M9._pu_setup(P,g); p0=M9._pu_pose(P,g,a1,W); P.apply(p0); S=P.head('upperarm01.L').copy()
    p=dict(p0); p['rot']=Rx(MC['alt']); p['hip']=V((0,0,0.5)); p['legs']=dummy_legs(); put(P,p,'upperarm01.L',S,axes=(1,2))
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; bz=ballz(P,g); pt=M9.PU['pt']; H={}; A={}
    for sd,sg in (('L',1),('R',-1)):
        H[sd]=P.head('upperleg01.'+sd); ball=V((sg*0.11,0,bz)); Az=_ballankle(P,sd,ball,pt)[0].z
        dy=math.sqrt(_dflex(th,sh,MC['dsoft'])**2-(H[sd].z-Az)**2); A[sd]=V((H[sd].x,H[sd].y+dy,Az))
    d=dict(p=p,H=H,A=A); MEM[mk]=d; return d
@fast
def mountain_climber(P,g,e):
    B=_mc_base(P,g); p=dict(B['p']); t=_t(e); aL=ss(0.0,1.0,t); amt={'L':aL,'R':1.0-aL}; legs={}
    for sd,sg in (('L',1),('R',-1)):
        s_=ss(0.0,1.0,amt[sd]); H=B['H'][sd]; A0=B['A'][sd]; A1=V((A0.x,H.y+MC['yin'],MC['zin']))
        A=A0.lerp(A1,s_)+V((0,0,MC['lift']*math.sin(math.pi*s_)))
        pole=nlerp(V((sg*0.05,0,-1)),V((sg*0.05,-1,MC['pz'])),s_**MC['pe']); fdp=Rx(M9.PU['pt'])@f0(P,sd); fup=Rx(M9.PU['pt'])@V((0,0,1))
        _,_,sv,ar=_footrel(P,sd,H,A,pole,0.0)
        d0=math.degrees(sv.angle(fdp)-ar); dors=d0+(MC['dors']-d0)*ss(0.0,0.6,amt[sd]); fdr,fur,_,_=_footrel(P,sd,H,A,pole,dors)
        w=ss(0.0,0.15,amt[sd]); legs[sd]=dict(ankle=A,pole=pole,foot=(nlerp(fdp,fdr,w),nlerp(fup,fur,w)),toes=M9.PU['pt']*(1-s_))
    p['legs']=legs; return p
# ------------------------------------------------------------------ squat jump (dip, drive, leave the floor, soft landing; played back and forth so the landing mirrors the take-off)
SJ=dict(half=0.13,toe=8.0,lam=28.0,thang=6.0,lean=36.0,H=0.30)
#      frame: 0    1     2     3     4    5     6     7     8     9     10    11    12
SJQ=[0.0,0.08,0.35,0.75,1.0,0.45,0.07,0.0,0.0,0.01,0.02,0.04,0.06]       # squat depth (0 standing, 1 bottom)
SJP=[0.0,0.0,0.0,0.0,0.0,6.0,32.0,46.0,44.0,40.0,36.0,33.0,30.0]          # heel raise (foot pitch)
SJJ=[0.0]*8+[0.36,0.64,0.84,0.96,1.0]                                       # share of the jump height
SJA=[6.0,-4.0,-20.0,-34.0,-38.0,35.0,120.0,155.0,166.0,170.0,172.0,172.0,172.0]   # arm angle (0 down, 90 forward, 180 up)
SJL=[0.0,0.2,0.55,0.9,1.0,0.5,0.1,0.0,0.0,0.0,0.0,0.0,0.0]                  # trunk lean share
def _row(tab_,u):
    u=min(max(u,0.0),12.0); i=min(int(u),11); f=u-i; return tab_[i]+(tab_[i+1]-tab_[i])*f
@fast
def squat_jump(P,g,e):
    u=_t(e)*12.0; az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; l=rad(SJ['lam']); a=rad(SJ['thang']); bz=ballz(P,g); hx=SJ['half']
    kn=V((0,-sh*math.sin(l),az+sh*math.cos(l))); H1=kn+V((0,th*math.cos(a),th*math.sin(a))); H0=V((0,0.01,az+LG(P)*SOFT))
    q=_row(SJQ,u); pt=_row(SJP,u); J=SJ['H']*_row(SJJ,u); arm=_row(SJA,u); L=SJ['lean']*_row(SJL,u); H=H0.lerp(H1,q); legs={}; Dv=V((0,0,J))
    for sd,sg in (('L',1),('R',-1)):
        ball=V((sg*hx,f0(P,sd).y*P.L[sd]['foot'],bz)); A0=V((sg*hx,0,az)); dA=_ballankle(P,sd,ball,pt)[0]-_ballankle(P,sd,ball,0.0)[0]; Dv=dA+V((0,0,J))
        legs[sd]=dict(ankle=A0+Dv,pole=(sg*0.12,-1,0),foot=(Rx(pt)@f0(P,sd),Rx(pt)@V((0,0,1))),toes=pt*(0.9-0.4*min(J/0.05,1.0)))
    p=dict(hip=V((0,0,H.z)),rot=Rx(L*0.95),spine=(-6.0*_row(SJL,u),0,0),neck=(-L*0.6,0,0),legs=legs,
           arms={sd:sweep(sg,arm,out=0.06,curl=60,bend=8) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.L',H+Dv)
NEW={
 'sit_to_stand':dict(mus=('quads','glutes'),param=sit_to_stand,calib=cal_sts,char='kai_v6',cam=(None,None,62,6),prop=sts_chair,prop_frame=True),
 'sl_rdl':dict(mus=('hams.L','glutes.L'),param=sl_rdl,char='ana',cam=(None,None,78,6)),
 'good_morning':dict(mus=('hams','glutes'),param=good_morning,calib=cal_gm,char='kai_v6',cam=(None,None,84,6)),
 'bent_knee_calf':dict(mus=('calfwide',),param=bent_knee_calf,char='kai_v6',cam=(None,None,112,5)),
 'fire_hydrant':dict(mus=('hipout.L',),param=fire_hydrant,calib=cal_fh,char='ana',cam=(None,None,180,20)),
 'chair_dip':dict(mus=('uparm',),param=chair_dip,calib=cal_cd,char='kai_v6',cam=(None,None,90,4),prop=cd_chair,prop_frame=True),
 'mountain_climber':dict(mus=('abs','hipflex'),param=mountain_climber,char='kai_v6',cam=(None,None,62,9)),
 'squat_jump':dict(mus=('quads','glutes'),param=squat_jump,char='ana',cam=(None,None,62,6)),
 'step_up':dict(mus=('quads.L','glutes.L'),param=step_up,char='ana',cam=(None,None,70,6),prop=su_step,prop_frame=True),
 'bulgarian_split':dict(mus=('quads.L','glutes.L'),param=bulgarian_split,calib=cal_bg,char='kai_v6',cam=(None,None,62,6),prop=bg_bench,prop_frame=True),
}
M.MOVES.update(NEW)
