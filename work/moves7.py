# Batch 1 moves. Each is a function of the eased phase e (0 = start, 1 = peak), so contact points are pinned exactly on every frame.
import math
from mathutils import Vector as V,Matrix
from pose import Rx,Ry,Rz
import moves3d as M
I3=M.I3; flat=M.flat
CAL={}; MEM={}
import bpy,functools
def fast(fn):
    """Meshes are hidden from the viewport while a pose is being solved, so each bone update is cheap."""
    @functools.wraps(fn)
    def w(*a,**k):
        ob=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('st_') and not o.hide_viewport]
        for o in ob: o.hide_viewport=True
        try: return fn(*a,**k)
        finally:
            for o in ob: o.hide_viewport=False
    return w
SOFT=0.9957; FIX=dict(bridge_arm=0.96,hs_arm=0.975,plank_roll=16.0,bd_bend=0.012,hs_yaw=0.45,hs_lag=1.8)
def rad(a): return math.radians(a)
def f0(P,sd='L'): return (P.h('toe2-1.'+sd)-P.h('foot.'+sd)).normalized()
def LG(P): return P.L['L']['thigh']+P.L['L']['shin']
def ARM(P): return P.L['L']['upper']+P.L['L']['fore']
def ballz(P,g): return P.h('toe2-1.L').z+g+0.004
def az0(P,g): return P.h('foot.L').z+g+(0.0055 if g==0 else 0.0)   # bare soles sit 4.5 mm below the ankle rest height
def nlerp(a,b,t):
    v=V(a).lerp(V(b),t); return v.normalized() if v.length>1e-6 else V(a)
def planted(w,sg,pole=(0,0.2,1),cl=0,yaw=0.08): return dict(wrist=V(w),pole=pole,hand=(V((sg*yaw,-1,0)),V((0,0,-1))),clav=cl,clav_fwd=0,curl=0,unsplay=0.75,planted=1)
def sweep(sg,a,out=0.06,curl=60,bend=8):
    """Straight arm swung in the sagittal plane: a = 0 hangs down, 90 points forward, 180 points up."""
    d=lambda x:V((sg*out,-math.sin(rad(x)),-math.cos(rad(x))))
    return dict(upper=d(a),fore=d(a+bend),pole=V((0,1,0)),curl=curl,unsplay=1.0)
def dummy_legs(): return {sd:dict(dir=(0,-0.2,-1),pole=(0,-1,0)) for sd in 'LR'}
def dummy_arms(): return {'L':M.hang(1),'R':M.hang(-1)}
def put(P,p,bone,target,axes=(1,2),n=3):
    """Translate the whole body so a joint lands on a target (y and z by default)."""
    for it in range(n):
        P.apply(p); d=V(target)-P.head(bone); s=V((0,0,0))
        for a in axes: s[a]=d[a]
        p['hip']=V(p['hip'])+s
    return p
def kneel_leg(P,g,sd,sg,K,pitch=72):
    """Kneeling leg with tucked toes: knee at K on the floor, ball of the foot on the floor behind it."""
    sh=P.L[sd]['shin']; fl=P.L[sd]['foot']; fd=Rx(pitch)@f0(P,sd); az=ballz(P,g)-fd.z*fl
    dz=az-K.z; dy=math.sqrt(max(sh*sh-dz*dz,1e-6)); A=K+V((0,dy,dz))
    return dict(K=K,A=A,fd=fd,fu=Rx(pitch)@V((0,0,1)),pitch=pitch)
def tabletop(P,g,sp,nk,key):
    """Hands and knees: knees pinned under the hips, wrists pinned, arms straight (the trunk pitch is solved)."""
    kz=0.050+g*0+CAL.get(key,0.0); th=P.L['L']['thigh']; A=ARM(P)*0.992
    kl={sd:kneel_leg(P,g,sd,sg,V((sg*0.10,0.0,kz))) for sd,sg in (('L',1),('R',-1))}
    def build(pitch,sp_,nk_,wy):
        p=dict(hip=V((0,0,kz+th)),rot=Rx(pitch),spine=(sp_,0,0),neck=(nk_,0,0),legs=dummy_legs(),
               arms={sd:planted((sg*0.17,wy,0.035),sg) for sd,sg in (('L',1),('R',-1))})
        put(P,p,'upperleg01.L',kl['L']['K']+V((0,0,th)))
        return p
    def solve(sp_,nk_,wy):
        lo,hi=20.0,135.0
        for it in range(13):
            m=(lo+hi)/2; p=build(m,sp_,nk_,wy); P.apply(p); d=(P.head('upperarm01.L')-V((0.17,wy,0.035))).length
            if d<A: hi=m
            else: lo=m
        return build((lo+hi)/2,sp_,nk_,wy)
    mk=(key,id(P))
    if mk not in MEM:
        wy=-0.55
        for it in range(4):
            p=solve(-3,-6,wy); P.apply(p); wy=P.head('upperarm01.L').y
        MEM[mk]=wy
    p=solve(sp,nk,MEM[mk]); P.apply(p)
    for sd in 'LR':
        k=kl[sd]; H=P.head('upperleg01.'+sd)
        p['legs'][sd]=dict(thigh=k['K']-H,shin=k['A']-k['K'],foot=(k['fd'],k['fu']),toes=k['pitch'])
    p['_kl']=kl
    return p
# ------------------------------------------------------------------ cat cow
@fast
def cat_cow(P,g,e):
    p=tabletop(P,g,-32+104*e,-28+40*e,'cat_cow'); p.pop('_kl'); return p
def cal_knee(key,fn,foot=None):
    def cal(P,g,meas):
        for it in range(3):
            m=meas(fn(P,g,0.0)); CAL[key]=CAL.get(key,0.0)+(0.002-m['body'])
            if foot: CAL[key+'_foot']=CAL.get(key+'_foot',0.0)+(0.002-m[foot])
            print('CAL',key,it,round(m['body']*1000,1),round(CAL[key]*1000,1),foot and round(m[foot]*1000,1),flush=True)
    return cal
# ------------------------------------------------------------------ bird dog
@fast
def bird_dog(P,g,e):
    p=tabletop(P,g,-3,-6-8*e,'bird_dog'); kl=p.pop('_kl'); P.apply(p)
    # left leg reaches back level with the hip
    H=P.head('upperleg01.L'); k=kl['L']; A1=H+V((0,LG(P)*0.9985,0.0))
    p['legs']['L']=dict(ankle=k['A'].lerp(A1,e)+V((0,0,0.03*math.sin(math.pi*e))),pole=(0,-0.25,-1),
                        foot=(nlerp(k['fd'],(0,0.25,-1),e),nlerp(k['fu'],(0,-1,-0.25),e)),toes=k['pitch']*(1-e))
    # right arm reaches forward level with the shoulder
    S=P.head('upperarm01.R'); W0=V(p['arms']['R']['wrist']); W1=S+V((0,-ARM(P)*0.992,0.0))
    d0=(W0-S).normalized(); d1=(W1-S).normalized(); om=math.acos(max(-1,min(1,d0.dot(d1)))); dd=(d0*math.sin((1-e)*om)+d1*math.sin(e*om))/math.sin(om)
    a=dict(p['arms']['R']); a['wrist']=S+dd*((W0-S).length*(1-e)+(W1-S).length*e-FIX['bd_bend']*math.sin(math.pi*e)); a['pole']=(-1,0.2,0.0); a['hand']=(nlerp((-0.08,-1,0),(0,-1,0),e),V((0,0,-1)))
    if e>0.001: a.pop('planted')
    p['arms']['R']=a; p['arms']['L']['pole']=(1,0.2,0.0)
    return p
# ------------------------------------------------------------------ forearm plank
@fast
def plank(P,g,e):
    """Forearm plank. Starts with the knees down (shoulders a little behind the elbows), then the knees lift into one straight line."""
    Lu=P.L['L']['upper']; th=P.L['L']['thigh']; sh=P.L['L']['shin']; E=V((P.h('upperarm01.L').x,-0.80,0.048+g+CAL.get('plank_arm',0.0))); pitch=66; fl=P.L['L']['foot']; fd=Rx(pitch)@f0(P); bz=ballz(P,g)
    kz=0.052+g+CAL.get('plank',0.0); Lr=LG(P)*0.9985
    def body(beta,a):
        ua=V((0,-math.sin(rad(a)),-math.cos(rad(a))))
        p=dict(hip=V((0,0,0.3)),rot=Rx(90-beta),spine=(0,0,0),neck=(-10,0,0),legs=dummy_legs(),
               arms={sd:dict(upper=ua,fore=V((0,-1,0)),hand=(V((0,-1,0)),V((-sg*math.sin(rad(FIX['plank_roll'])),0,-math.cos(rad(FIX['plank_roll']))))),clav=4,curl=45,unsplay=0.9,planted=1) for sd,sg in (('L',1),('R',-1))})
        return put(P,p,'upperarm01.L',E-ua*Lu)
    mk=('plank',id(P),round(kz,5),round(E.z,5))
    if mk not in MEM:
        az=bz-fd.z*fl; lo,hi=0.0,25.0
        for it in range(12):
            m=(lo+hi)/2; p=body(m,0); P.apply(p); H=P.head('upperleg01.L'); sl=math.degrees(math.asin(max(-1,min(1,(H.z-az)/Lr))))
            if sl>m: lo=m       # hips still too high for a straight line: tilt more
            else: hi=m
        b1=(lo+hi)/2; p=body(b1,0); P.apply(p); H=P.head('upperleg01.L'); ay=H.y+math.sqrt(Lr**2-(H.z-az)**2)
        by=ay+fd.y*fl; K=V((H.x,ay-math.sqrt(sh*sh-(az-kz)**2),kz)); a0=9.0
        for a0 in (9.0,12.0,15.0,18.0):
            lo,hi=b1,40.0
            for it in range(14):
                m=(lo+hi)/2; p=body(m,a0); P.apply(p); H=P.head('upperleg01.L'); d=math.hypot(H.y-K.y,H.z-K.z)
                if d>th: lo=m
                else: hi=m
            if hi<39.9: break
        MEM[mk]=(b1,(lo+hi)/2,by,a0)
    b1,b0,by,a0=MEM[mk]
    p=body(b0+(b1-b0)*e,a0*(1-e)); p['legs']={sd:dict(ball=V((sg*0.09,by,bz)),pitch=pitch,pole=(0,-0.2,-1)) for sd,sg in (('L',1),('R',-1))}
    return p
def cal_plank(P,g,meas):
    for it in range(3):
        m=meas(plank(P,g,0.0)); CAL['plank']=CAL.get('plank',0.0)+(0.002-m['body']); CAL['plank_arm']=CAL.get('plank_arm',0.0)+(0.002-m['arm'])
        print('CAL plank',it,round(m['body']*1000,1),round(m['arm']*1000,1),MEM and [round(x,2) for x in list(MEM.values())[-1]],flush=True)
# ------------------------------------------------------------------ bodyweight squat and chair pose
def _squat(P,g,e,half,lam,thang,lean,arm_a,toe,sp,nk,curl):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']
    ay=0.0; kn=V((0,ay-sh*math.sin(rad(lam)),az+sh*math.cos(rad(lam)))); H1=kn+V((0,th*math.cos(rad(thang)),th*math.sin(rad(thang))))
    H0=V((0,ay+0.01,az+LG(P)*SOFT)); H=H0.lerp(H1,e)      # standing start with soft knees, not locked
    p=dict(hip=V((0,0,H.z)),rot=Rx(lean*e),spine=(sp*e,0,0),neck=(nk*e,0,0),
           legs={sd:dict(ankle=V((sg*half,ay,az)),pole=(sg*0.12,-1,0),foot=flat(P,sd,Rz(sg*toe))) for sd,sg in (('L',1),('R',-1))},
           arms={sd:sweep(sg,arm_a*e+4,curl=100+(curl-100)*e) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.L',H)
@fast
def squat_bw(P,g,e): return _squat(P,g,e,0.15,30,0,40,84,8,-6,-24,45)
@fast
def chair_pose(P,g,e): return _squat(P,g,e,0.075,25,38,27,148,0,-5,-10,25)
# ------------------------------------------------------------------ warrior two
@fast
def warrior_2(P,g,e):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; hx=P.h('upperleg01.L').x; Lr=LG(P)*0.999
    zH=az+sh-0.03; a=math.sqrt(th*th-0.03**2); b=math.sqrt(Lr*Lr-(zH-az)**2); w=(a+2*hx+b)/2
    x0=(Lr*Lr-(Lr*SOFT/0.999)**2)/(4*w)*0.6     # at the start the hips sit a touch toward the front foot, so the front knee is soft
    xc=x0+(w-a-hx-x0)*e; z=az+math.sqrt(Lr*Lr-(xc-hx+w)**2)
    b_=8+82*e
    def arm(sg):
        d=V((sg*math.sin(rad(b_)),0,-math.cos(rad(b_)))); f=V((sg*math.sin(rad(b_)),-0.07,-math.cos(rad(b_))))
        return dict(upper=d,fore=f,pole=V((0,1,0)),hand=(d,V((-sg*math.cos(rad(b_)),0.05,-math.sin(rad(b_))))),curl=100-75*e,unsplay=1.0)
    p=dict(hip=V((xc,0,z)),rot=I3,spine=(0,0,0),neck=(0,0,62*e),
           legs={'L':dict(ankle=V((w,0,az)),pole=(1,-0.08,0.3),foot=flat(P,'L',Rz(88))),'R':dict(ankle=V((-w,0,az)),pole=(-0.3,-1,0),foot=flat(P,'R',Rz(14)))},
           arms={'L':arm(1),'R':arm(-1)})
    for it in range(3):
        P.apply(p); H=P.head('upperleg01.R'); p['hip']=V(p['hip'])+V((0,0,az+math.sqrt(max(Lr*Lr-(H.x+w)**2,0.01))-H.z))
    return p
# ------------------------------------------------------------------ bridge pose
BT=[0.0]*11
def btab(e):
    x=min(max(e,0.0),1.0)*10; i=min(int(x),9); return BT[i]+(BT[i+1]-BT[i])*(x-i)
@fast
def bridge_pose(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g)
    S0=V((P.h('upperarm01.L').x,0.55,0.105+CAL.get('bridge_pose',0.0)))
    def body(e_):
        t=34*e_+CAL.get('bridge_t0',0.0)*(1-e_); f=15*e_; S=S0+V((0,0,btab(e_)))
        p=dict(hip=V((0,0,0.12)),rot=Rx(-90-t),spine=(f,0,0),neck=(t-f,0,0),legs=dummy_legs(),
               arms={sd:dict(wrist=V((sg*(S0.x+0.09),S0.y-ARM(P)*FIX['bridge_arm'],0.030)),pole=(sg,0,0.35),hand=(V((0,-1,0)),V((0,0,-1))),clav=0,curl=25,unsplay=0.85,planted=1) for sd,sg in (('L',1),('R',-1))})
        return put(P,p,'upperarm01.L',S)
    mk=('bridge',id(P),round(S0.z,5),round(btab(1.0),5),round(CAL.get('bridge_t0',0.0),4))
    if mk not in MEM:
        p=body(1.0); P.apply(p); H=P.head('upperleg01.L'); kz=az+sh; MEM[mk]=H.y-math.sqrt(max(th*th-(kz-H.z)**2,0.01))
    ay=MEM[mk]; p=body(e)
    p['legs']={sd:dict(ankle=V((sg*0.11,ay,az)),pole=(0,-0.1,1),foot=flat(P,sd)) for sd,sg in (('L',1),('R',-1))}
    return p
def cal_bridge(P,g,meas):
    for it in range(3):
        m=meas(bridge_pose(P,g,0.0)); CAL['bridge_pose']=CAL.get('bridge_pose',0.0)+(0.002-m['body'])
        print('CAL bridge',it,round(m['body']*1000,1),flush=True)
    # the shoulders and head stay on the floor through the whole lift: the top first (it fixes the feet), then the frames between
    for it in range(3):
        m=meas(bridge_pose(P,g,1.0)); BT[10]+=0.002-m['body']
    # lying flat, the shoulders sit a little higher than the seat: find how far they drop once the hips leave the floor,
    # start them there, and tip the pelvis a degree or two so the seat still rests on the floor
    for it in range(3):
        m=meas(bridge_pose(P,g,0.1)); BT[1]+=0.002-m['body']
    BT[0]=BT[1]
    for it in range(4):
        m=meas(bridge_pose(P,g,0.0)); CAL['bridge_t0']=CAL.get('bridge_t0',0.0)+math.degrees((0.002-m['body'])/0.5)
    print('CAL bridge t0',round(CAL['bridge_t0'],2),round(m['body']*1000,1),flush=True)
    for k in range(1,10):
        if k>1: BT[k]=BT[k-1]+(BT[10]-BT[k-1])/(11-k)
        for it in range(3):
            m=meas(bridge_pose(P,g,k/10)); BT[k]+=0.002-m['body']
    print('CAL bridge table',[round(x*1000,1) for x in BT],flush=True)
# ------------------------------------------------------------------ low lunge and half split (right knee down)
def back_leg(P,g,p,K,az_top=0.045):
    sh=P.L['R']['shin']; H=P.head('upperleg01.R'); dz=az_top+g*0-K.z
    p['legs']['R']=dict(thigh=K-H,shin=V((0,math.sqrt(sh*sh-dz*dz),dz)),foot=(V((0,1,-0.10)),V((0,0,-1))))
@fast
def low_lunge(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); kz=0.050+CAL.get('low_lunge',0.0); K=V((-P.h('upperleg01.L').x,0.30,kz))
    def body(e_):
        phi=5+33*e_
        p=dict(hip=V((0,0.3,0.5)),rot=Rx(-5*e_),spine=(-8*e_,0,0),neck=(-4-8*e_,0,0),legs=dummy_legs(),
               arms={sd:sweep(sg,5+168*e_,out=0.05+0.04*e_,curl=100-65*e_) for sd,sg in (('L',1),('R',-1))})
        return put(P,p,'upperleg01.R',K+V((0,-th*math.sin(rad(phi)),th*math.cos(rad(phi)))))
    mk=('lunge',id(P),round(kz,5))
    if mk not in MEM:
        p=body(1.0); P.apply(p); H=P.head('upperleg01.L'); MEM[mk]=H.y-math.sqrt(max(th*th-(az+sh-H.z)**2,0.01))
    p=body(e); P.apply(p); back_leg(P,g,p,K,0.045+CAL.get('low_lunge_foot',0.0))
    p['legs']['L']=dict(ankle=V((P.h('upperleg01.L').x+0.01,MEM[mk],az)),pole=(0.05,-1,0.3),foot=flat(P,'L'))
    return p
@fast
def half_split(P,g,e):
    th=P.L['L']['thigh']; az=az0(P,g); kz=0.050+CAL.get('half_split',0.0); K=V((-P.h('upperleg01.L').x,0.25,kz)); A=ARM(P)
    hz=0.062+CAL.get('half_split_heel',0.0)
    p=dict(hip=V((0,0.3,0.5)),rot=Rx(12+66*e),spine=(4+18*e,0,0),neck=(-10+16*e,0,0),legs=dummy_legs(),arms=dummy_arms())
    put(P,p,'upperleg01.R',K+V((0,th*math.sin(rad(7)),th*math.cos(rad(7)))))
    back_leg(P,g,p,K,0.045+CAL.get('half_split_foot',0.0)); H=P.head('upperleg01.L'); Lr=LG(P)*0.9975
    fd=Rx(-62)@f0(P); p['legs']['L']=dict(ankle=V((H.x+0.02,H.y-math.sqrt(Lr*Lr-(H.z-hz)**2),hz)),pole=(0,-0.2,1),foot=(fd,Rx(-62)@V((0,0,1))))
    mk=('hs',id(P),round(kz,5))
    if mk not in MEM:
        q=dict(p); q['rot']=Rx(78); q['spine']=(22,0,0); P.apply(q); S1=P.head('upperarm01.L').copy()
        q['rot']=Rx(12); q['spine']=(4,0,0); P.apply(q); S0=P.head('upperarm01.L').copy(); MEM[mk]=(S0,S1)
    S0,S1=MEM[mk]; P.apply(p)
    for sd,sg,x1 in (('L',1,H.x+0.02+0.17),('R',-1,H.x+0.02-0.17)):
        W0=V((sg*(abs(S0.x)+0.03),S0.y-0.06,S0.z-A*0.97)); W1=V((x1,S1.y-0.03,0.035+g))
        Wm=W0.lerp(W1,e); Sj=P.head('upperarm01.'+sd); dm=Wm-Sj
        if dm.length>A*FIX['hs_arm']: Wm=Sj+dm.normalized()*A*FIX['hs_arm']
        a=dict(wrist=Wm,pole=(sg*0.7,1,0.2),hand=(nlerp((0,-0.25,-1),((0.05 if sd=='L' else FIX['hs_yaw']),-1,0),e**FIX['hs_lag']),nlerp((-sg,0,0),(0,0,-1),e**FIX['hs_lag'])),clav=0,curl=100*(1-e),unsplay=1.0-0.25*e)
        if e>0.999: a['planted']=1
        p['arms'][sd]=a
    return p
def cal_split(P,g,meas):
    for it in range(3):
        m=meas(half_split(P,g,0.0)); CAL['half_split']=CAL.get('half_split',0.0)+(0.002-m['body']); CAL['half_split_heel']=CAL.get('half_split_heel',0.0)+(0.0015-m['footL']); CAL['half_split_foot']=CAL.get('half_split_foot',0.0)+(0.002-m['footR'])
        print('CAL half_split',it,round(m['body']*1000,1),round(m['footL']*1000,1),round(m['footR']*1000,1),flush=True)
# ------------------------------------------------------------------ single leg calf raise (left leg)
@fast
def sl_calf_raise(P,g,e):
    fl=P.L['L']['foot']; pitch=38*e; B=V((0.06,-0.12,ballz(P,g))); A=B-(Rx(pitch)@f0(P))*fl
    p=dict(hip=V((0,0,1.0)),rot=I3,spine=(0,0,0),neck=(0,0,0),
           legs={'L':dict(ball=B,pitch=pitch,pole=(0,-1,0)),'R':dict(thigh=(-0.03,-0.30,-1),shin=(0,0.88,-0.47))},
           arms={sd:dict(M.hang(sg,I3,0.17,0.10),curl=100) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.L',V((A.x,A.y+0.012,A.z+LG(P)*0.999)),axes=(0,1,2))
NEW={
 'cat_cow':dict(mus=('erect',),param=cat_cow,calib=cal_knee('cat_cow',cat_cow),char='ana_bare',cam=(None,None,84,6)),
 'bird_dog':dict(mus=('glutes.L','back'),param=bird_dog,calib=cal_knee('bird_dog',bird_dog),char='kai_v6',cam=(None,None,82,6)),
 'plank':dict(mus=('abs',),param=plank,calib=cal_plank,char='kai_v6',cam=(None,None,76,7)),
 'squat_bw':dict(mus=('quads','glutes'),param=squat_bw,char='ana',cam=(None,None,70,5),gl=(0.05,0.3)),
 'chair_pose':dict(mus=('quads','glutes'),param=chair_pose,char='kai_v6_bare',cam=(None,None,72,5)),
 'warrior_2':dict(mus=('quads.L','delts'),param=warrior_2,char='kai_v6_bare',cam=(None,None,12,5)),
 'bridge_pose':dict(mus=('glutes','hams'),param=bridge_pose,calib=cal_bridge,char='ana_bare',cam=(None,None,78,8),gl=(0.1,0.3)),
 'low_lunge':dict(mus=('hipflex.R','quads.R'),param=low_lunge,calib=cal_knee('low_lunge',low_lunge,'footR'),char='ana_bare',cam=(None,None,76,6)),
 'half_split':dict(mus=('hams.L',),param=half_split,calib=cal_split,char='ana_bare',cam=(None,None,76,6)),
 'sl_calf_raise':dict(mus=('calves.L',),param=sl_calf_raise,char='kai_v6',cam=(None,None,100,5)),
}
M.MOVES.update(NEW)
