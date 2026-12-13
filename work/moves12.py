# Batch 3D moves (sissy_squat, deep_lunge_hold, couch_stretch, open_book, worlds_greatest, hip_9090, ankle_circles, cossack_squat, wall_slide, short_foot).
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
from moves11 import _hull,_part_ext,_thigh_hands
import moves11 as M11
# ------------------------------------------------------------------ assisted sissy squat (right hand on a wall, heels rise, knees forward, body leans back in one line)
SSQ=dict(half=0.11,k0=8.0,k1=100.0,sa=0.55,pt=34.0,neck=0.6)
def _ssq_body(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; bz=ballz(P,g); k=SSQ['k0']+(SSQ['k1']-SSQ['k0'])*ss(0.0,1.0,e); pt=SSQ['pt']*ss(0.0,1.0,e)
    a=rad(k*SSQ['sa']); b=k*(1-SSQ['sa']); legs={}; HL=None
    for sd,sg in (('L',1),('R',-1)):
        ball=V((sg*SSQ['half'],f0(P,sd).y*P.L[sd]['foot'],bz)); A,fd,fu=_ballankle(P,sd,ball,pt)
        legs[sd]=dict(ankle=A,pole=(sg*0.1,-1,0),foot=(fd,fu),toes=pt)
        if sd=='L': Kn=A+V((0,-sh*math.sin(a),sh*math.cos(a))); HL=Kn+V((0,th*math.sin(rad(b)),th*math.cos(rad(b))))
    R=Rx(-b*0.95)
    p=dict(hip=V((0,0,HL.z)),rot=R,spine=(-b*0.05,0,0),neck=(b*SSQ['neck'],0,0),breath=0.6*e,legs=legs,arms=dummy_arms())
    put(P,p,'upperleg01.L',HL); return p,R
def _ssq_wall_hand(P,g):
    mk=('ssq',id(P))
    if mk not in MEM:
        S=[]
        for e in (0.0,1.0):
            p,_=_ssq_body(P,g,e); P.apply(p); S.append(P.head('upperarm01.R').copy())
        Sm=(S[0]+S[1])/2; W=Sm+V((-0.30,-0.16,-0.10)); A=ARM(P)*0.95
        for it in range(20):
            if max((W-s).length for s in S)<=A: break
            W=Sm+(W-Sm)*0.95
        MEM[mk]=W
    return MEM[mk]
@fast
def sissy_squat(P,g,e):
    p,R=_ssq_body(P,g,e); P.apply(p); W=_ssq_wall_hand(P,g)
    p['arms']['L']=M.hips_hands(p['hip'],R)['L']
    f,n=_ssq_grip(P,W)
    p['arms']['R']=dict(wrist=W,pole=(-0.3,0.9,-0.15),hand=(f,n),clav=2,curl=78,unsplay=0.6,thumb=0.6)      # elbow points back so the thumb-up grip is a neutral forearm
    return p
SSQ_PALM=-1.0
SSQ_DEV=-25.0
def _ssq_grip(P,W):
    # the right hand grips a vertical post, thumb up, wrist straight: fingers run along the shoulder-to-hand line, the palm faces the post
    f=(W-P.head('upperarm01.R')).normalized(); n=V((0,0,1)).cross(f).normalized(); n=f.cross(n).normalized()*SSQ_PALM; f=(f*math.cos(rad(SSQ_DEV))+n.cross(f)*math.sin(rad(SSQ_DEV))).normalized(); return f,n      # palm a quarter turn from facing forward; fingers turned in the palm plane to keep the wrist straight
def cal_ssq(P,g,meas):
    p=sissy_squat(P,g,0.5); P.apply(p); W=_ssq_wall_hand(P,g); f,n=_ssq_grip(P,W); CAL['ssq_post']=tuple(W+n*0.035)
    print('CAL sissy squat post',[round(c,4) for c in CAL['ssq_post']],flush=True)
def ssq_wall(setting):
    x,y,_=CAL['ssq_post']; return M8._box(setting,(0.045,0.045,1.7),(x,y,0.85))
# ------------------------------------------------------------------ deep lunge hold (right knee down, left knee forward over the toes, hands on the front knee)
DL=dict(p0=24.0,p1=33.0,lam=14.0)
@fast
def deep_lunge_hold(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); kz=0.050+CAL.get('dlh',0.0); K=V((-P.h('upperleg01.L').x,0.30,kz)); l=rad(DL['lam'])
    def body(e_):
        phi=DL['p0']+(DL['p1']-DL['p0'])*e_
        p=dict(hip=V((0,0.3,0.5)),rot=Rx(5.0),spine=(-2.0-2.0*e_,0,0),neck=(-7.0,0,0),breath=1.0*e_,legs=dummy_legs(),arms=dummy_arms())
        return put(P,p,'upperleg01.R',K+V((0,-th*math.sin(rad(phi)),th*math.cos(rad(phi)))))
    mk=('dlh',id(P),round(kz,5))
    if mk not in MEM:
        p=body(1.0); P.apply(p); H=P.head('upperleg01.L'); kzf=az+sh*math.cos(l); MEM[mk]=H.y-math.sqrt(max(th*th-(kzf-H.z)**2,0.01))+sh*math.sin(l)
    p=body(e); P.apply(p); back_leg(P,g,p,K,0.045+CAL.get('dlh_foot',0.0))
    p['legs']['L']=dict(ankle=V((P.h('upperleg01.L').x+0.01,MEM[mk],az)),pole=(0.05,-1,0.3),foot=flat(P,'L'))
    p=_thigh_hands(P,p,sides=(('L',1,'L'),),fr=0.80,off=0.10,dx=0.045,curl=60); p['arms']['R']=M.hips_hands(p['hip'],p['rot'])['R']; return p      # right hand on the right hip
# ------------------------------------------------------------------ cossack squat (wide stance, sit to the left, right leg straight with the toes up)
CK=dict(ax=0.40,z1=0.60,back=0.07,toeL=28.0,toeR=26.0,lean=26.0,roll=16.0,side=-12.0,arm=80.0,heel=40.0)
@fast
def cossack_squat(P,g,e):
    az=az0(P,g); hxj=abs(P.h('upperleg01.L').x); k=ss(0.0,1.0,e); Lg=LG(P)
    z0=az+math.sqrt((Lg*0.975)**2-(CK['ax']-hxj)**2); Hz=z0+(az+CK['z1']-z0)*k; LR=Lg*(0.975+0.02*k)
    xr=-CK['ax']+math.sqrt(max(LR*LR-(Hz-az)**2,1e-4))
    hr=rad(CK['heel']*k); R=Rx(-math.degrees(hr))@Rz(-CK['toeR'])
    A0=V((-CK['ax'],0,az)); heel=V((A0.x,0.05,g)); AR=heel+Rx(-math.degrees(hr))@(A0-heel)
    rot=Ry(CK['roll']*k)@Rx(CK['lean']*k)
    p=dict(hip=V((0,0,Hz)),rot=rot,spine=(-4*k,CK['side']*k,0),neck=(-14*k,0,0),breath=0.6*e,
           legs={'L':dict(ankle=V((CK['ax'],0,az)),pole=(0.6,-1,0.1),foot=flat(P,'L',Rz(CK['toeL']))),
                 'R':dict(ankle=AR,pole=(-0.2,-1,0.2),foot=(R@f0(P,'R'),R@V((0,0,1))))},
           arms={sd:sweep(sg,CK['arm']*k+5,out=0.08,curl=100-50*k) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.R',V((xr,CK['back']*k,Hz)),axes=(0,1,2))      # hips sit back a little so the bent leg's shin stays upright
from moves9 import _wall
from moves8 import supine,cal_supine,floor_arm
def _cyc(move,n,fps,peak):
    import json,os
    J=dict(n=n,fps=fps,src=list(range(n)),peak=peak,frames={'phase':[i/n for i in range(n)]},range={'phase':[0.0,1.0]})
    json.dump(J,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f'cycle_{move}.json'),'w'))
# ------------------------------------------------------------------ couch stretch (right knee at the wall, shin up the wall, left foot forward, torso rises to upright)
CCH=dict(c=24.0,b0=20.0,b1=28.0,lam=6.0,l0=18.0,l1=2.0,fa=25.0)
@fast
def couch_stretch(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); kz=0.050+CAL.get('cch',0.0); k=ss(0.0,1.0,e); b=rad(CCH['b0']+(CCH['b1']-CCH['b0'])*k); c=rad(CCH['c'])
    hx=abs(P.h('upperleg01.L').x); KR=V((-hx,0.30,kz)); HR=KR+V((0,-th*math.sin(b),th*math.cos(b))); lean=CCH['l0']+(CCH['l1']-CCH['l0'])*k
    p=dict(hip=V((0,0,HR.z)),rot=Rx(lean),spine=(-2*k,0,0),neck=(-lean*0.7,0,0),breath=1.0*e,legs=dummy_legs(),arms=dummy_arms())
    put(P,p,'upperleg01.R',HR); P.apply(p); H=P.head('upperleg01.R'); a=c-rad(CCH['fa'])
    p['legs']['R']=dict(thigh=KR-H,shin=V((0,math.sin(c),math.cos(c))),foot=(V((0,math.sin(a),math.cos(a))),V((0,math.cos(a),-math.sin(a)))))
    mk=('cch',id(P),round(kz,5))
    if mk not in MEM:
        q=couch_stretch.__wrapped__(P,g,1.0) if False else None
        HL=H+V((2*hx,0,0)); l=rad(CCH['lam']); kzf=az+sh*math.cos(l); MEM[mk]=HL.y-math.sqrt(max(th*th-(kzf-HL.z)**2,0.01))+sh*math.sin(l)
    p['legs']['L']=dict(ankle=V((P.h('upperleg01.L').x+0.01,MEM[mk],az)),pole=(0.05,-1,0.3),foot=flat(P,'L'))
    p=_thigh_hands(P,p,sides=(('L',1,'L'),),fr=0.82-0.25*k,off=0.10,dx=0.045,curl=60); p['arms']['R']=M.hips_hands(p['hip'],p['rot'])['R']; return p      # right hand on the right hip (reaching across turned the forearm too far)
def cal_cch(P,g,meas):
    M7.cal_knee('cch',couch_stretch,'footL')(P,g,meas)
    ys=[]
    for e in (0.0,0.5,1.0): P.apply(couch_stretch(P,g,e)); ys.append(_ext(1,max,(0.12,0.9)))
    CAL['cch_wall']=max(ys); print('CAL couch stretch wall y',round(CAL['cch_wall'],4),flush=True)
def cch_wall(setting): return _wall(setting,CAL['cch_wall']+0.002,7.0,4.0,-1)
# ------------------------------------------------------------------ open book (lying on the right side, knees stacked, top arm opens over to the floor behind)
OB=dict(hf=70.0,t0=-22.0,t1=155.0,tw=0.30,twmax=42.0,sg=1.0,neck=0.40)
@fast
def open_book(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; k=ss(0.0,1.0,e); t=OB['t0']+(OB['t1']-OB['t0'])*k; tw=min(OB['twmax'],max(0.0,t)*OB['tw'])
    p=dict(hip=V((0,0,0.17+CAL.get('obk',0.0))),rot=Ry(-90),spine=(0,0,OB['sg']*tw),neck=(0,8,OB['sg']*min(60.0,max(0.0,t)*OB['neck'])),breath=0.8*e,legs=dummy_legs(),arms=dummy_arms())
    P.apply(p); H={sd:P.head('upperleg01.'+sd) for sd in 'LR'}; c=math.cos(rad(OB['hf'])); s=math.sin(rad(OB['hf']))
    tR=V((c,-s,0)); sR=V((s,c,0)); AR=H['R']+tR*th+sR*sh
    p['legs']['R']=dict(thigh=tR,shin=sR,pole=(0,-1,0)); p['legs']['L']=dict(ankle=AR+V((0,0,0.085)),pole=(0,-1,0))
    SR=P.head('upperarm01.R'); SL=P.head('upperarm01.L'); A=ARM(P)
    p['arms']['R']=dict(wrist=V((SR.x,SR.y-A*0.96,0.040)),pole=(0,0.3,1),hand=(V((0,-1,0)),V((-0.6,0,-0.8))),clav=2,curl=12,unsplay=0.8,planted=1)
    d=V((0,-math.cos(rad(t)),math.sin(rad(t)))); W=SL+d*A*0.95; W.z=max(W.z,0.10)
    p['arms']['L']=dict(wrist=W,pole=(0.3,0.4,1),hand=(d,V((0,-math.sin(rad(t)),-math.cos(rad(t))))),clav=2,curl=25,unsplay=1.0)
    return p
def cal_obk(P,g,meas): M7.cal_knee('obk',open_book)(P,g,meas)
# ------------------------------------------------------------------ world's greatest stretch (right knee down lunge, right hand on the floor inside the left foot, left arm rotates up to the ceiling)
WG=dict(phi=60.0,lam=10.0,hx=-0.03,a0=8.0,a1=172.0,tw=36.0,sg=1.0)
@fast
def worlds_greatest(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); kz=0.050+CAL.get('wgs',0.0); hxj=abs(P.h('upperleg01.L').x); K=V((-hxj,0.30,kz)); k=ss(0.0,1.0,e)
    HR=K+V((0,-th*math.sin(rad(WG['phi'])),th*math.cos(rad(WG['phi'])))); A=ARM(P); tw=WG['tw']*k*WG['sg']
    def body(lean):
        p=dict(hip=V((0,0.3,0.5)),rot=Rx(lean),spine=(6,0,tw),neck=(-18,0,tw*1.3),breath=0.0,legs=dummy_legs(),arms=dummy_arms())
        return put(P,p,'upperleg01.R',HR)
    mk=('wgs',id(P),round(kz,5))
    if mk not in MEM:
        p=body(55.0); P.apply(p); HL=P.head('upperleg01.L'); l=rad(WG['lam']); kzf=az+sh*math.cos(l); MEM[mk]=HL.y-math.sqrt(max(th*th-(kzf-HL.z)**2,0.01))+sh*math.sin(l)
    ay=MEM[mk]; Wr=V((WG['hx'],ay+0.10,0.035)); lo,hi=20.0,75.0      # hand beside the instep, within reach of a 45 degree trunk
    for it in range(14):
        m=(lo+hi)/2; p=body(m); P.apply(p); d=(P.head('upperarm01.R')-Wr).length
        if d>A*0.955: lo=m
        else: hi=m
    p=body((lo+hi)/2); P.apply(p); back_leg(P,g,p,K,0.045+CAL.get('wgs_foot',0.0))
    p['legs']['L']=dict(ankle=V((P.h('upperleg01.L').x+0.01,ay,az)),pole=(0.05,-1,0.3),foot=flat(P,'L'))
    p['arms']['R']=dict(wrist=Wr+V((0,0,0.05)),pole=(-0.5,1,0.2),hand=(V((0.5*0.866,-0.5*0.866,-0.87*0.866)).normalized(),V((0,0.87,-0.5))),clav=2,curl=40,unsplay=0.9)      # fingertip support (a flat palm bent the wrist back past its range)
    a=rad(WG['a0']+(WG['a1']-WG['a0'])*k); d=V((math.sin(a),-0.15*math.sin(a),-math.cos(a))).normalized(); d2=V((math.sin(a+0.1),-0.15*math.sin(a),-math.cos(a+0.1))).normalized()
    p['arms']['L']=dict(upper=d,fore=d2,pole=V((0,1,0)),curl=50,unsplay=1.0)
    return p
def cal_wgs(P,g,meas): M7.cal_knee('wgs',worlds_greatest,'footR')(P,g,meas)
# ------------------------------------------------------------------ 90 90 hip switch (seated, both knees drop to the left, rise, and drop to the right; mirror half played back)
H9=dict(lean=-6.0,tw=10.0,ky=-0.06,kz=0.06,az=0.055,my=-0.62,mx=0.20,lift=0.0)
def _h9_half(P,g,u,sg):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; hz=0.105+CAL.get('h99',0.0); w=ss(0.0,0.5,u)
    p=dict(hip=V((0,0,hz)),rot=Rx(H9['lean']-8.0*w),spine=(4,0,sg*H9['tw']*(1-w)),neck=(-4,0,-sg*6*(1-w)),breath=0.0,legs=dummy_legs(),arms=dummy_arms())
    P.apply(p); fr,bk=('L','R') if sg>0 else ('R','L')
    ends={}
    H=P.head('upperleg01.'+fr); td=V((sg*0.70,-0.70,0)).normalized(); K=V((H.x,H.y,H9['kz']))+td*math.sqrt(max(th*th-(H.z-H9['kz'])**2,0.01)); sd_=V((-sg*0.70,-0.70,0)).normalized()
    ends[fr]=(V((K.x,K.y,H9['az']))+sd_*sh,td,sd_)
    H=P.head('upperleg01.'+bk); td=V((sg*0.10,-1.0,0)).normalized(); K=V((H.x,H.y,H9['kz']))+td*math.sqrt(max(th*th-(H.z-H9['kz'])**2,0.01)); sd_=V((-sg*1.0,0.25,0)).normalized()
    ends[bk]=(V((K.x,K.y,H9['az']))+sd_*sh,td,sd_)
    az=az0(P,g)
    for sd,sgl in (('L',1),('R',-1)):
        A0,td,sd_=ends[sd]; A1=V((sgl*H9['mx'],H9['my'],az)); A=A0.lerp(A1,w)+V((0,0,0.05*math.sin(math.pi*w)))
        pole=nlerp(V((td.x,td.y,-0.2)),V((sgl*0.2,-0.4,1)),w)
        fp=V((-sd_.y,sd_.x,0)).normalized()
        if fp.y>0: fp=-fp
        fd=nlerp(fp,f0(P,sd),w); fu=nlerp(V((0,0,1)),V((0,0,1)),w)
        fu=(fu-fd*fu.dot(fd)).normalized()
        p['legs'][sd]=dict(ankle=A,pole=pole,foot=(fd,fu))
    P.apply(p)
    for sd,sgl in (('L',1),('R',-1)): p['arms'][sd]=sweep(sgl,62.0,out=0.10,curl=60,bend=38)      # arms forward for balance (hands-free switch)
    return p
@fast
def hip_9090(P,g,e): return _h9_half(P,g,e,1) if e<=0.5 else _h9_half(P,g,1.0-e,-1)
def cal_h99(P,g,meas):
    for it in range(3):
        m=meas(hip_9090(P,g,0.0)); CAL['h99']=CAL.get('h99',0.0)+(0.002-m['pelv']); print('CAL 90 90',it,round(m['pelv']*1000,1),round(m['body']*1000,1),flush=True)
# ------------------------------------------------------------------ ankle circles (seated on the chair, left leg out, the foot draws slow circles; cycle move)
AC=dict(amp_p=11.0,amp_i=14.0,kf=38.0,base=-6.0,n=24,fps=12)
@fast
def ankle_circles(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az,H=M11._stb_hip(P,g); a=2*math.pi*e
    legs={'L':dummy_legs()['L'],'R':dict(ankle=V((-M11.STB['half'],0,az)),pole=(-0.1,-1,0),foot=flat(P,'R',Rz(-4.0)))}
    p=dict(hip=V((0,0,H.z)),rot=Rx(4.0),spine=(0,0,0),neck=(-6.0,0,0),breath=0.0,legs=legs,arms=dummy_arms())
    put(P,p,'upperleg01.L',H); P.apply(p); HL=P.head('upperleg01.L'); kf=rad(AC['kf'])
    K=HL+V((0,-math.cos(rad(6)),math.sin(rad(6))))*th; sv=V((0,-math.cos(kf),-math.sin(kf))); A=K+sv*sh
    fd0=V((0,-math.sin(kf),math.cos(kf))); fu0=-sv
    Rb=Matrix.Rotation(rad(-AC['base']),3,V((1,0,0)))
    R=Matrix.Rotation(rad(AC['amp_p']*math.sin(a)),3,V((1,0,0)))@Matrix.Rotation(rad(AC['amp_i']*math.cos(a)),3,fd0)@Rb
    p['legs']['L']=dict(ankle=A,pole=(0.05,-0.3,1),foot=(R@fd0,R@fu0))
    p=_thigh_hands(P,p,sides=(('R',-1,'R'),),fr=0.45); p['arms']['L']=M.hips_hands(p['hip'],p['rot'])['L']; return p      # left hand on the hip (the raised working thigh turned the forearm)
def cal_ac(P,g,meas): M11.cal_stib(P,g,meas); _cyc('ankle_circles',AC['n'],AC['fps'],AC['n']//4)
# ------------------------------------------------------------------ wall angel (back flat on the wall, arms slide from goal posts up to a Y)
WSL=dict(half=0.11,kf=10.0,a0=84.0,a1=145.0,f0=94.0,f1=36.0,lean=-2.0,neck=2.0,yb=0.0)
@fast
def wall_slide(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); k=ss(0.0,1.0,e); d=_dflex(th,sh,WSL['kf']); H=V((0,0.03,az+math.sqrt(d*d-0.03**2)))
    a=WSL['a0']+(WSL['a1']-WSL['a0'])*k; f=WSL['f0']+(WSL['f1']-WSL['f0'])*k; yb=WSL['yb']+CAL.get('wsl_y',0.0); arms={}
    for sd,sg in (('L',1),('R',-1)):
        u=V((sg*math.sin(rad(a)),yb,-math.cos(rad(a)))).normalized(); fo=V((sg*math.sin(rad(a+f)),yb,-math.cos(rad(a+f)))).normalized()
        arms[sd]=dict(upper=u,fore=fo,pole=V((0,1,0)),hand=(fo,V((0,-1,0))),curl=30,unsplay=1.0)
    p=dict(hip=V((0,0,H.z)),rot=Rx(WSL['lean']),spine=(0,0,0),neck=(WSL['neck'],0,0),breath=0.6*e,
           legs={sd:dict(ankle=V((sg*WSL['half'],0,az)),pole=(sg*0.1,-1,0),foot=flat(P,sd,Rz(sg*6))) for sd,sg in (('L',1),('R',-1))},arms=arms)
    return put(P,p,'upperleg01.L',H)
def cal_wsl(P,g,meas):
    for it in range(5):
        P.apply(wall_slide(P,g,0.5)); yp=_ext(1,max,(0.70,1.00)); yb=_ext(1,max,(1.15,1.40)); yh=_ext(1,max,(1.50,3.0))
        WSL['lean']-=math.degrees(math.atan2(yp-yb,0.45))*0.9; WSL['neck']-=math.degrees(math.atan2(yp-yh,0.15))*0.5
        print('CAL wall angel back',it,round((yp-yb)*1000,1),round((yp-yh)*1000,1),round(WSL['lean'],2),round(WSL['neck'],2),flush=True)
    ys=[]
    for e in (0.0,0.5,1.0): P.apply(wall_slide(P,g,e)); ys.append(_ext(1,max,(0.4,3.0)))
    CAL['wsl_wall']=max(ys)
    for it in range(3):
        am=max(max(_part_ext(sd,1,max,pref=('upperarm','lowerarm','wrist')) for sd in 'LR') for e in (0.0,1.0) if P.apply(wall_slide(P,g,e)) or True)
        CAL['wsl_y']=CAL.get('wsl_y',0.0)+(CAL['wsl_wall']-0.004-am)/0.30
        print('CAL wall angel arms',it,round((am-CAL['wsl_wall'])*1000,1),round(CAL['wsl_y'],3),flush=True)
    print('CAL wall angel wall y',round(CAL['wsl_wall'],4),flush=True)
def wsl_wall(setting): return _wall(setting,CAL['wsl_wall']+0.002,7.0,4.0,-1)
# ------------------------------------------------------------------ short foot (standing; the left foot shortens: toes press, arch lifts a little; close low camera on the feet)
SF=dict(half=0.11,toe=-20.0,roll=8.0)
@fast
def short_foot(P,g,e):
    az=az0(P,g); k=ss(0.0,1.0,e); H=V((0,0.01,az+LG(P)*SOFT)); R=Matrix.Rotation(rad(SF['roll']*k),3,f0(P,'L'))
    p=dict(hip=V((0,0,H.z)),rot=Rx(2.0),spine=(0,0,0),neck=(-4.0,0,0),breath=0.6*e,
           legs={'L':dict(ankle=V((SF['half'],0,az+0.002*k)),pole=(0.1,-1,0),foot=(R@f0(P,'L'),R@V((0,0,1))),toes=SF['toe']*k),
                 'R':dict(ankle=V((-SF['half'],0,az)),pole=(-0.1,-1,0),foot=flat(P,'R'))},arms=dummy_arms())
    return put(P,p,'upperleg01.L',H)
def _sf_frame(pts): return [q for q in pts if q.z<0.32 and q.x>-0.02]
NEW={
 'sissy_squat':dict(mus=('quads',),param=sissy_squat,calib=cal_ssq,char='ana',cam=(None,None,70,6),prop=ssq_wall),
 'deep_lunge_hold':dict(mus=('quads.L','hipflex.R'),param=deep_lunge_hold,calib=M7.cal_knee('dlh',deep_lunge_hold,'footR'),char='ana_bare',cam=(None,None,74,6)),
 'cossack_squat':dict(mus=('adduct.R','quads.L'),param=cossack_squat,char='ana',cam=(None,None,10,8)),
 'couch_stretch':dict(mus=('hipflex.R','quads.R'),param=couch_stretch,calib=cal_cch,char='ana_bare',cam=(None,None,76,6),prop=cch_wall),
 'open_book':dict(mus=('pecs.L',),param=open_book,calib=cal_obk,char='ana',cam=(None,None,-14,40)),
 'worlds_greatest':dict(mus=('hipflex.R','obliques.L'),param=worlds_greatest,calib=cal_wgs,char='ana_bare',cam=(None,None,40,20)),
 'hip_9090':dict(mus=('hipout',),param=hip_9090,calib=cal_h99,char='ana',cam=(None,None,10,24)),
 'ankle_circles':dict(mus=('tib.L','calves.L'),param=ankle_circles,cycle=True,calib=cal_ac,char='kai_v6',cam=(None,None,50,8),prop=M11.stib_chair,prop_frame=True),
 'wall_slide':dict(mus=('back','delts'),param=wall_slide,calib=cal_wsl,char='kai_v6',cam=(None,None,20,6),prop=wsl_wall),
 'short_foot':dict(mus=('tib.L',),param=short_foot,char='ana_bare',cam=(None,None,40,10),frame_pts=_sf_frame),
}
M.MOVES.update(NEW)
