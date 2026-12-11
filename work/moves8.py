# Batch 2 moves, written like moves7: each is fn(P,g,e) giving the whole pose for an eased phase e.
import math
from mathutils import Vector as V,Matrix
from pose import Rx,Ry,Rz
import bpy
import moves3d as M
import moves7 as M7
from moves7 import SOFT,FIX,CAL,MEM,fast,put,planted,sweep,nlerp,ARM,LG,az0,ballz,f0,rad,dummy_legs,dummy_arms,back_leg
I3=Matrix.Identity(3); flat=M.flat
TAB={}
import os as _os,json as _json
def tab(key,e):
    T=TAB.get(key)
    if not T: return 0.0
    x=min(max(e,0.0),1.0)*10; i=min(int(x),9); return T[i]+(T[i+1]-T[i])*(x-i)
def cal_tab(P,g,meas,key,fn,what,target=0.002,gain=1.0,its=3):
    T=TAB.setdefault(key,[0.0]*11)
    for k in range(11):
        if k: T[k]=T[k-1]
        for it in range(its):
            m=meas(fn(P,g,k/10)); T[k]+=(target-m[what])*gain
    print('TAB',key,[round(x*1000,1) for x in T],flush=True)
def ss(a,b,x):
    t=min(max((x-a)/(b-a),0.0),1.0); return t*t*(3-2*t)
DEG=math.degrees(1/0.5)
def supine(P,key,e,tilt=0.0,spine=(0,0,0),neck=(0,0,0),breath=0.0,roll=0.0,bone='upperarm01.L',x=None,chest=0.0):
    """On the back, head toward +y. The shoulder line is pinned; its height and the pelvis tilt are calibrated so both rest on the floor."""
    S0=V((P.h(bone).x if x is None else x,0.55,0.105+CAL.get(key,0.0)+tab(key+'_z',e)))
    rot=Rx(-tilt-CAL.get(key+'_t',0.0)-tab(key+'_tt',e))@Ry(roll)@Rx(-90)
    if spine=='flat':
        # the chest stays flat on the floor whatever the pelvis does: the spine takes up the whole difference
        eu=(rot.inverted()@(Ry(chest)@Rx(-90))).to_euler('XYZ'); spine=(math.degrees(eu.x),math.degrees(eu.y),math.degrees(eu.z))
    p=dict(hip=V((0,0,0.12)),rot=rot,spine=spine,neck=neck,legs=dummy_legs(),arms=dummy_arms(),breath=breath)
    put(P,p,bone,S0,axes=(0,1,2)); return p,S0
def cal_supine(key,fn,extra=None,tabs=()):
    def cal(P,g,meas):
        for it in range(4):
            m=meas(fn(P,g,0.0)); CAL[key]=CAL.get(key,0.0)+(0.002-m['upper']); CAL[key+'_t']=CAL.get(key+'_t',0.0)+DEG*(0.002-m['pelv'])
            if extra: extra(P,g,m)
            print('CAL',key,it,{k:round(v*1000,1) for k,v in m.items()},flush=True)
        for sfx,what,gain in tabs: cal_tab(P,g,meas,key+sfx,fn,what,gain=gain)
    return cal
def floor_arm(S0,P,sg,out=0.11,up=True):
    return dict(wrist=V((sg*(abs(S0.x)+out),S0.y-ARM(P)*0.955,0.034)),pole=(sg,0,0.6),hand=(V((sg*0.2,-1,0)),V((0,0,1 if up else -1))),clav=0,curl=70 if up else 0,unsplay=0.9,planted=1)
# ------------------------------------------------------------------ final rest
@fast
def savasana(P,g,e):
    p,S0=supine(P,'savasana',e,spine=(0,0,0),neck=(0,0,0),breath=1.3*e); P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        H=P.head('upperleg01.'+sd); hz=0.05+g+CAL.get('savasana_heel',0.0); dx=0.045; Lr=LG(P)*0.997
        p['legs'][sd]=dict(ankle=V((H.x+sg*dx,H.y-math.sqrt(Lr*Lr-(H.z-hz)**2-dx*dx),hz)),pole=(sg*0.5,0,1),foot=(V((sg*0.42,-0.22,0.9)),V((0,-1,0.2))))
        p['arms'][sd]=floor_arm(S0,P,sg)
    return p
def _sav_extra(P,g,m): CAL['savasana_heel']=CAL.get('savasana_heel',0.0)+(0.002-min(m['footL'],m['lower']))
# ------------------------------------------------------------------ seated breathing
@fast
def seated_breath(P,g,e):
    p=dict(hip=V((0,0,0.11+CAL.get('seated',0.0))),rot=Rx(-2.0),spine=(-2-7*e,0,0),neck=(2+5*e,0,0),breath=1.3*e,legs={},arms=dummy_arms())
    za=lambda sd:0.050+CAL.get('seated_foot'+sd,0.0)
    p['legs']['L']=dict(ankle=V((-0.08,-0.43,za('L'))),pole=(1,-0.3,0.22),foot=(V((-1,-0.25,-0.05)),V((0.1,-0.75,-0.65))))
    p['legs']['R']=dict(ankle=V((0.10,-0.25,za('R'))),pole=(-1,-0.3,0.22),foot=(V((1,-0.25,-0.05)),V((-0.1,-0.75,-0.65))))
    P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        K=P.head('lowerleg01.'+sd)
        p['arms'][sd]=dict(wrist=K+V((-sg*0.035,0.075,0.085)),pole=(sg*0.7,1,-0.25),hand=(V((sg*0.35,-0.9,-0.28)),V((sg*0.1,-0.3,-1))),clav=1+7*e,curl=45,unsplay=1.0,contact=1)
    return p
def cal_seated(P,g,meas):
    for it in range(4):
        m=meas(seated_breath(P,g,0.0)); CAL['seated']=CAL.get('seated',0.0)+(0.002-m['pelv'])
        for sd in 'LR': CAL['seated_foot'+sd]=CAL.get('seated_foot'+sd,0.0)+(0.002-m['foot'+sd])
        print('CAL seated',it,{k:round(v*1000,1) for k,v in m.items()},flush=True)
# ------------------------------------------------------------------ dead bug (left leg and right arm reach)
# The keyframed joint angles are targets only: spring_pass.py makes each joint chase its target as a spring-damper, so the limbs
# ease, overshoot a touch and settle, and the loop is a true cycle (BUG['n'] frames at 24 fps) instead of a ping-pong.
import spring_pass as SP
def _bug_setup():
    # the target moves quickly between the two poses and holds; the slow springs make the motion, so it eases in, overshoots a touch and settles
    T=5.5; t0=0.25; D=0.8; H=1.95; lag=0.12
    R=dict(hip=(85.4,17.0),knee=(96.0,167.0),ankle=(0.0,10.0),shoulder=(0.0,76.0),elbow=(158.0,166.0),wrist=(0.0,-10.0))
    tg={k:SP.ramp(t0+(lag if k in('shoulder','elbow','wrist') else 0.0),D,H-(lag if k in('shoulder','elbow','wrist') else 0.0),a,b) for k,(a,b) in R.items()}
    Z=0.72
    J=dict(hip=dict(f=0.62,zeta=Z,lo=5,hi=120),shoulder=dict(f=0.62,zeta=Z,lo=-20,hi=170),knee=dict(f=0.55,zeta=Z,lo=40,hi=175),
           elbow=dict(f=0.55,zeta=Z,lo=40,hi=175),ankle=dict(f=0.48,zeta=Z,lo=-25,hi=35),wrist=dict(f=0.48,zeta=Z,lo=-40,hi=40))
    out=SP.spring_pass(tg,T,J,fps=24,hz=240,cycles=2); out['src']=SP.unique_frames(out,0.12); out['range']=R; out['cal_hip']=(85.4,13.5)
    out['timing']=dict(period=T,target_start=t0,target_move=D,target_hold=H,arm_lag=lag,target_profile='sine')
    return out
BUG=_bug_setup()
_json.dump(BUG,open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'spring_dead_bug.json'),'w'))
def _bug_pose(P,a,u):
    """a: joint angles in degrees; u: how far the leg has gone (0 rest, 1 full reach), for the floor contact tables."""
    p,S0=supine(P,'dead_bug',min(max(u,0.0),1.0),spine=(5,0,0),neck=(0,0,0)); d2=lambda q,x=0.0:V((x,-math.cos(math.radians(q)),math.sin(math.radians(q))))
    psi=a['hip']-(180-a['knee'])
    p['legs']={'L':dict(thigh=d2(a['hip']),shin=d2(psi),ankle_flex=a['ankle']),'R':dict(thigh=V((0,-0.08,1)),shin=V((0,-1,0.03)))}
    up=lambda q,x:V((x,math.sin(math.radians(q)),math.cos(math.radians(q))))
    ph=a['shoulder']; pf=ph+(180-a['elbow']); k=ph/76.0
    p['arms']={'L':dict(upper=up(-3,0.03),fore=up(17,0.03),pole=V((1,0,0)),curl=35,unsplay=1.0),
               'R':dict(upper=up(ph,-0.03-0.03*k),fore=up(pf,-0.03-0.03*k),pole=V((-1,0,0)),curl=35,unsplay=1.0,wrist_flex=a['wrist'])}
    return p
@fast
def bug_static(P,g,e):
    R=BUG['range']; h0,h1=BUG['cal_hip']; w=e*(h1-h0)/(R['hip'][1]-R['hip'][0]); return _bug_pose(P,{k:a+(b-a)*w for k,(a,b) in R.items()},e)
@fast
def dead_bug(P,g,e):
    i=int(round(e*BUG['n']))%BUG['n']; a={k:v[i] for k,v in BUG['frames'].items()}; h0,h1=BUG['cal_hip']
    return _bug_pose(P,a,(a['hip']-h0)/(h1-h0))
# ------------------------------------------------------------------ happy baby (rocks side to side)
# v3: back flat and head resting on the floor, pelvis curled so the knees come wide toward the armpits, shins near vertical, soles up.
# Each hand hooks the outside edge of its own foot with a bent elbow and a neutral wrist. A true cycle: a slow side-to-side rock,
# a head roll that follows it through the spring pass (so it lags), and two breaths per loop.
import joint_limits as JL
BABY=dict(rock=2.0,tilt=6,tx=0.67,ty=0.74,tz=0.05,sx=-0.03,sy=0.1,along=0.85,out=0.10,wy=0.03,dz=-0.03,lean=0.0,ny=-0.5,cf=0,clav=0,thumb=-0.3,topp=-10,fc=150,
          px=1.0,py=-0.5,pz=-1.0,neck=0.0,headroll=7.0,hsign=1.0,breath=0.25,T=6.5,fps=12)
if _os.environ.get('BABY'): BABY.update(_json.loads(_os.environ['BABY']))
def _hb_setup():
    T=BABY['T']; w=2*math.pi/T
    tg={'neck_rot':lambda t:BABY['headroll']*math.sin(w*t)}
    out=SP.spring_pass(tg,T,{'neck_rot':dict(f=0.6,zeta=0.72,**JL.spring_limits('neck_rot'))},fps=BABY['fps'],hz=240,cycles=3); n=out['n']
    out['rock']=[BABY['rock']*math.sin(2*math.pi*i/n) for i in range(n)]; out['breath']=[BABY['breath']*(0.5-0.5*math.cos(4*math.pi*i/n)) for i in range(n)]
    out['src']=list(range(n)); out['peak']=n//4; return out
HB=_hb_setup()
_json.dump(HB,open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'spring_happy_baby.json'),'w'))
def _hb_pose(P,rho,roll,br,u):
    key='happy_baby'; Rr=Ry(rho)
    S0=V((-0.13*rad(rho),0.55,0.105+CAL.get(key,0.0)+tab(key+'_z',u)))
    rot=Rx(-BABY['tilt'])@Ry(rho)@Rx(-90); eu=(rot.inverted()@(Ry(rho)@Rx(-90))).to_euler('XYZ')
    p=dict(hip=V((0,0,0.12)),rot=rot,spine=(math.degrees(eu.x),math.degrees(eu.y),math.degrees(eu.z)),neck=(BABY['neck'],0,BABY['hsign']*roll),legs=dummy_legs(),arms=dummy_arms(),breath=br)
    put(P,p,'spine01',S0,axes=(0,1,2))
    for sd,sg in (('L',1),('R',-1)):
        p['legs'][sd]=dict(thigh=Rr@V((sg*BABY['tx'],BABY['ty'],BABY['tz'])),shin=Rr@V((sg*BABY['sx'],BABY['sy'],1)),foot=(Rr@V((0,1,0.05)),Rr@V((0,0.05,-1))))
    P.apply(p)
    for it in range(2):
        for sd,sg in (('L',1),('R',-1)):
            A=P.head('foot.'+sd); T_=P.head('toe2-1.'+sd); mid=A+(T_-A)*BABY['along']
            if it==0: hd=Rr@V((-sg*BABY['lean'],0,1))
            else: hd=(P.head('wrist.'+sd)-P.head('lowerarm01.'+sd)).normalized()       # the hand carries on along the forearm: a neutral wrist
            hn=Rr@V((-sg,BABY['ny'],0)); hn=(hn-hd*hn.dot(hd)).normalized()
            p['arms'][sd]=dict(wrist=mid+Rr@V((sg*BABY['out'],BABY['wy'],BABY['dz'])),pole=Rr@V((sg*BABY['px'],BABY['py'],BABY['pz'])),hand=(hd,hn),clav=BABY['clav'],clav_fwd=BABY['cf'],
                               curl=95,thumb=BABY['thumb'],thumb_opp=BABY['topp'],unsplay=1.0,even=1,contact=1,grip=1,grip_reuse=1,neutral=1,gfc=(BABY['fc'],)*4,gfc_max=(200,212,222,190),
                               gdirs=(hn.copy(),Rr@V((0,0,-1))))
        P.apply(p)
    return p
@fast
def hb_static(P,g,e): return _hb_pose(P,BABY['rock']*(2*e-1),0.0,0.0,e)
@fast
def happy_baby(P,g,e):
    i=int(round(e*HB['n']))%HB['n']; rho=HB['rock'][i]
    return _hb_pose(P,rho,HB['frames']['neck_rot'][i],HB['breath'][i],(rho+BABY['rock'])/(2*BABY['rock']))
def cal_baby(P,g,meas):
    cal_tab(P,g,meas,'happy_baby_z',hb_static,'trunk')
TW=dict(armR=0.03,roll=52.0,chest=8.0,arm=0.996,rx=0.0,ry=0.0,rz=-0.13,sx=0.0,sz=0.0)
# ------------------------------------------------------------------ lying spinal twist (knees to the left)
@fast
def supine_twist(P,g,e):
    phi=TW['roll']*e      # the spine takes 44 at most, spread over its segments; the hips give the rest of the twist
    p,S0=supine(P,'supine_twist',e,spine='flat',neck=(0,0,MEM.get('neck_sign',1)*40*e),roll=phi,bone='spine01',x=0.0,chest=TW['chest']*e)
    c=CAL.get('twist_c',0.0); t1=V((0.86,-0.50,c)); s1=V((-0.28,-0.95,c*0.5-0.02)); t2=t1+V((TW['rx'],TW['ry'],TW['rz']))
    p['legs']={'L':dict(thigh=nlerp(V((0.0,-0.12,1)),t1,e),shin=nlerp(V((0,-1,0.0)),s1,e)),
               'R':dict(thigh=nlerp(V((0.0,-0.12,1)),t2,e),shin=nlerp(V((0,-1,0.0)),s1+V((TW['sx'],0,TW['sz'])),e))}
    mk=('twist_arm',id(P))
    if mk not in MEM:
        q,_=supine(P,'supine_twist',0.0,spine=(4,0,0),bone='spine01',x=0.0); P.apply(q); MEM[mk]={sd:P.head('upperarm01.'+sd).copy() for sd in 'LR'}
    for sd,sg in (('L',1),('R',-1)):
        Sh=MEM[mk][sd]; p['arms'][sd]=dict(wrist=V((Sh.x+sg*ARM(P)*(TW['arm']-(TW['armR'] if sd=='R' else 0.0)),Sh.y+0.01,0.034)),pole=((0,1,0.05) if sd=='R' else (0,-0.4,1)),hand=(V((sg,0,0)),V((0,0,-1))),clav=0,curl=0,unsplay=0.8,planted=1)
    return p
def cal_twist(P,g,meas):
    for s in (1,-1):
        MEM['neck_sign']=s; P.apply(supine_twist(P,g,1.0))
        if (P.tail('head')-P.head('head')).x<0: break       # the face turns away from the knees
    for it in range(4):
        m=meas(supine_twist(P,g,0.0)); CAL['supine_twist']=CAL.get('supine_twist',0.0)+(0.002-m['upper']); CAL['supine_twist_t']=CAL.get('supine_twist_t',0.0)+DEG*(0.002-m['pelv'])
    for rnd in range(3):
        cal_tab(P,g,meas,'supine_twist_tt',supine_twist,'pelv',gain=DEG)
        for it in range(5):
            m=meas(supine_twist(P,g,1.0)); CAL['twist_c']=CAL.get('twist_c',0.0)+(0.002-m['lower'])/0.6
        cal_tab(P,g,meas,'supine_twist_z',supine_twist,'upper')
        if 1: print('CAL twist c',rnd,it,round(CAL['twist_c'],3),{k:round(v*1000,1) for k,v in m.items() if k in('lower','pelv','upper')},flush=True)
# ------------------------------------------------------------------ bridges (two legs in moves7; here the single leg version)
@fast
def sl_glute_bridge(P,g,e):
    key='slb'; th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g)
    S0=V((P.h('upperarm01.L').x,0.55,0.105+CAL.get(key,0.0)))
    def body(e_):
        t=32*e_+CAL.get(key+'_t0',0.0)*(1-e_); f=14*e_; S=S0+V((0,0,tab(key,e_)))
        p=dict(hip=V((0,0,0.12)),rot=Rx(-90-t),spine=(f,0,0),neck=(t-f,0,0),legs=dummy_legs(),
               arms={sd:dict(wrist=V((sg*(S0.x+0.09),S0.y-ARM(P)*FIX['bridge_arm'],0.030)),pole=(sg,0,0.35),hand=(V((0,-1,0)),V((0,0,-1))),clav=0,curl=25,unsplay=0.85,planted=1) for sd,sg in (('L',1),('R',-1))})
        return put(P,p,'upperarm01.L',S)
    mk=(key,id(P),round(S0.z,5),round(tab(key,1.0),5),round(CAL.get(key+'_t0',0.0),4))
    if mk not in MEM:
        p=body(1.0); P.apply(p); H=P.head('upperleg01.L'); kz=az+sh; MEM[mk]=H.y-math.sqrt(max(th*th-(kz-H.z)**2,0.01))
    ay=MEM[mk]; p=body(e)
    p['legs']['L']=dict(ankle=V((0.10,ay,az)),pole=(0,-0.1,1),foot=flat(P,'L')); P.apply(p)
    d=(P.head('lowerleg01.L')-P.head('upperleg01.L')).normalized(); p['legs']['R']=dict(thigh=d,shin=Rx(9)@d)      # lifted knee soft, not locked
    return p
def cal_slb(P,g,meas):
    key='slb'; T=TAB.setdefault(key,[0.0]*11); fn=sl_glute_bridge
    for it in range(3):
        m=meas(fn(P,g,0.0)); CAL[key]=CAL.get(key,0.0)+(0.002-m['body'])
    for it in range(3):
        m=meas(fn(P,g,1.0)); T[10]+=0.002-m['body']
    for it in range(3):
        m=meas(fn(P,g,0.1)); T[1]+=0.002-m['body']
    T[0]=T[1]
    for it in range(4):
        m=meas(fn(P,g,0.0)); CAL[key+'_t0']=CAL.get(key+'_t0',0.0)+DEG*(0.002-m['body'])
    for k in range(1,10):
        if k>1: T[k]=T[k-1]+(T[10]-T[k-1])/(11-k)
        for it in range(3):
            m=meas(fn(P,g,k/10)); T[k]+=0.002-m['body']
    print('CAL slb',round(CAL[key+'_t0'],2),[round(x*1000,1) for x in T],flush=True)
# ------------------------------------------------------------------ warrior one (left leg forward)
@fast
def warrior_1(P,g,e):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; hx=P.h('upperleg01.L').x; Lr=LG(P)*0.999; a=0.46; dz=0.10
    y1=-a+math.sqrt(th*th-dz*dz); z1=az+sh+dz; b=y1+math.sqrt(Lr*Lr-(z1-az)**2); y0=(b-a)/2
    y0-=0.6*(Lr*Lr-(Lr*SOFT/0.999)**2)/(2*(a+b))     # start a touch toward the front foot: front knee soft
    y=y0+(y1-y0)*e; z=az+math.sqrt(Lr*Lr-(b-y)**2)
    p=dict(hip=V((0,0,z)),rot=Rx(4+5*e),spine=(-4-10*e,0,0),neck=(-10*e,0,0),
           legs={'L':dict(ankle=V((hx+0.01,-a,az)),pole=(0.03,-1,0.2),foot=flat(P,'L')),'R':dict(ankle=V((-hx-0.03,b,az)),pole=(-0.1,-1,0),foot=flat(P,'R',Rz(-38)))},
           arms={sd:sweep(sg,5+170*e,out=0.05+0.03*e,curl=100-70*e) for sd,sg in (('L',1),('R',-1))})
    return put(P,p,'upperleg01.R',V((0,y,z)))
# ------------------------------------------------------------------ reverse lunge (right foot steps back)
@fast
def reverse_lunge(P,g,e):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; hx=P.h('upperleg01.L').x; fl=P.L['R']['foot']; fz=f0(P,'R'); bz=ballz(P,g)
    by0=fz.y*fl; B0=V((-hx,by0,bz)); B1=V((-hx-0.02,by0+0.62+CAL.get('rl_back',0.0),bz)); s1=ss(0.0,0.62,e); s2=ss(0.12,1.0,e)
    B=B0.lerp(B1,s1)+V((0,0,0.06*math.sin(math.pi*s1))); H0=V((0,0.012,az+LG(P)*0.999)); H1=V((0,0.25,az+sh+0.012)); H=H0.lerp(H1,s2); R=Rx(7*s2)
    p=dict(hip=V((0,0,H.z)),rot=R,spine=(3*s2,0,0),neck=(-8*s2,0,0),
           legs={'L':dict(ankle=V((hx,0,az)),pole=(0.03,-1,0.1),foot=flat(P,'L')),'R':dict(ball=B,pitch=60*ss(0.1,0.7,e),pole=(0,-0.3,-1))},arms=dummy_arms())
    put(P,p,'upperleg01.L',H); p['arms']=M.hips_hands(p['hip'],R); return p
def cal_rl(P,g,meas):
    lo,hi=-0.12,0.30       # the further back the foot, the lower the back knee
    for it in range(8):
        CAL['rl_back']=(lo+hi)/2; m=meas(reverse_lunge(P,g,1.0))
        if m['body']>0.035: lo=CAL['rl_back']
        else: hi=CAL['rl_back']
    print('CAL reverse lunge',round(CAL['rl_back'],3),round(m['body']*1000,1),flush=True)
# ------------------------------------------------------------------ knee to wall ankle rock (half kneeling, left foot forward)
@fast
def ankle_rocker(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); kz=0.050+CAL.get('ankle_rocker',0.0); K=V((-P.h('upperleg01.L').x,0.30,kz)); lam=38
    def body(e_):
        phi=-4+26*e_; R=Rx(3*e_)
        p=dict(hip=V((0,0.3,0.5)),rot=R,spine=(2*e_,0,0),neck=(4*e_,0,0),legs=dummy_legs(),arms=dummy_arms())
        put(P,p,'upperleg01.R',K+V((0,-th*math.sin(rad(phi)),th*math.cos(rad(phi))))); p['arms']=M.hips_hands(p['hip'],R); return p
    mk=('rocker',id(P),round(kz,5))
    if mk not in MEM:
        p=body(1.0); P.apply(p); H=P.head('upperleg01.L'); kzf=az+sh*math.cos(rad(lam)); MEM[mk]=H.y-math.sqrt(max(th*th-(kzf-H.z)**2,0.01))+sh*math.sin(rad(lam))
    p=body(e); P.apply(p); back_leg(P,g,p,K,0.045+CAL.get('ankle_rocker_foot',0.0))
    p['legs']['L']=dict(ankle=V((P.h('upperleg01.L').x+0.01,MEM[mk],az)),pole=(0.03,-1,0.3),foot=flat(P,'L'))
    return p
def cal_rocker(P,g,meas):
    M7.cal_knee('ankle_rocker',ankle_rocker,'footR')(P,g,meas)
    m=meas(ankle_rocker(P,g,1.0)); CAL['rocker_wall']=m['front']; print('CAL rocker wall y',round(m['front'],4),flush=True)
def _mat(setting):
    m=bpy.data.materials.get('wall')
    if not m:
        m=bpy.data.materials.new('wall'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value=M7_hex('#D4D6DA' if setting=='light' else '#2A2C30'); b.inputs['Roughness'].default_value=0.9
    return m
def M7_hex(h):
    import studio as S; return S.hexc(h)
def _box(setting,scale,loc):
    o=bpy.data.objects.get('st_wall')
    if not o:
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name='st_wall'; o.data.materials.append(_mat(setting))
    o.scale=scale; o.location=loc; return o
def rocker_wall(setting): return _box(setting,(0.74,0.08,1.16),(0.04,CAL['rocker_wall']-0.002-0.04,0.58))
# ------------------------------------------------------------------ incline push up (hands on a box)
@fast
def incline_pushup(P,g,e):
    hx=P.h('upperleg01.L').x; A=ARM(P); pt=52; fz=f0(P); bz=ballz(P,g)
    def body(al):
        R=Rx(al); d=R@V((0,0,-1))
        p=dict(hip=V((0,0,0.8)),rot=R,spine=(0,0,0),neck=(-14,0,0),legs={sd:dict(thigh=d,shin=d,foot=(Rx(pt)@f0(P,sd),Rx(pt)@V((0,0,1))),toes=pt) for sd in 'LR'},arms=dummy_arms())
        return put(P,p,'toe2-1.L',V((hx,0.95,bz)))
    mk=('ipu',id(P))
    if mk not in MEM:
        a1=48.0; p=body(a1); P.apply(p); S1=P.head('upperarm01.L').copy(); W=S1+V((0,-0.10,-1)).normalized()*A*0.985
        lo,hi=a1,80.0
        for it in range(14):
            m_=(lo+hi)/2; P.apply(body(m_)); S=P.head('upperarm01.L'); dd=math.hypot(S.y-W.y,S.z-W.z)
            if dd>0.27: lo=m_
            else: hi=m_
        MEM[mk]=(a1,(lo+hi)/2,W.copy(),S1.x)
    a1,a0,W,sx=MEM[mk]; p=body(a1+(a0-a1)*e)
    p['arms']={sd:dict(wrist=V((sg*(sx+0.035),W.y,W.z)),pole=(sg*FIX.get('ipu_px',0.33),FIX.get('ipu_py',0.82),FIX.get('ipu_pz',-0.45)),hand=(V((sg*FIX.get('ipu_yaw',-0.10),-1,0)),V((0,0,-1))),clav=2,curl=0,unsplay=0.8) for sd,sg in (('L',1),('R',-1))}
    return p
def cal_ipu(P,g,meas):
    m=meas(incline_pushup(P,g,0.0)); W=MEM[('ipu',id(P))][2]; CAL['ipu_y']=W.y
    m1=meas(incline_pushup(P,g,1.0)); CAL['ipu_top']=(min(m['handL'],m['handR'])+min(m1['handL'],m1['handR']))/2-0.0015; print('CAL incline push up: box top',round(CAL['ipu_top'],4),'hands at bottom mm above box',round((min(m1['handL'],m1['handR'])-CAL['ipu_top'])*1000,1),flush=True)
def ipu_box(setting):
    top=CAL['ipu_top']; return _box(setting,(0.80,0.40,top),(0,CAL['ipu_y']-0.09,top/2))
NEW={
 'seated_breath':dict(mus=('abs',),param=seated_breath,calib=cal_seated,char='ana_bare',cam=(None,None,38,12)),
 'savasana':dict(mus=('abs',),param=savasana,calib=cal_supine('savasana',savasana,_sav_extra,(('_z','upper',1.0),)),char='ana_bare',cam=(None,None,35,40)),
 'warrior_1':dict(mus=('quads.L','delts'),param=warrior_1,char='kai_v6_bare',cam=(None,None,74,5)),
 'supine_twist':dict(mus=('hipout.R','obliques.R','glutes.R'),param=supine_twist,calib=cal_twist,char='ana_bare',cam=(None,None,32,32)),
 'happy_baby':dict(mus=('adductm.R',),param=happy_baby,cycle=True,calib=cal_baby,char='ana_bare',cam=(None,None,float(_os.environ.get('BAZ',108)),float(_os.environ.get('BEL',15)))),
 'ankle_rocker':dict(mus=('calfwide.L',),param=ankle_rocker,calib=cal_rocker,char='kai_v6_bare',cam=(None,None,120,7),prop=rocker_wall,prop_frame=True),
 'incline_pushup':dict(mus=('pecs','uparm'),param=incline_pushup,calib=cal_ipu,char='kai_v6',cam=(None,None,58,9),prop=ipu_box,prop_frame=True),
 'reverse_lunge':dict(mus=('quads.L','glutes.L'),param=reverse_lunge,calib=cal_rl,char='ana',cam=(None,None,68,5)),
 'dead_bug':dict(mus=('abs',),param=dead_bug,cycle=True,calib=cal_supine('dead_bug',bug_static,tabs=(('_tt','pelv',DEG),('_z','upper',1.0))),char='kai_v6',cam=(None,None,55,28)),
 'sl_glute_bridge':dict(mus=('glutes.L','hams.L'),param=sl_glute_bridge,calib=cal_slb,char='ana',cam=(None,None,62,20)),
}
M.MOVES.update(NEW)
