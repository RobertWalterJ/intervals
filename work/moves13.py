# Batch 3E moves (soleus_stretch, doorway_chest, cross_body_shoulder, lat_wall, kneeling_shin, supine_hamstring_wall, pnf_hamstring, sun_salute_a, malasana).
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
# ------------------------------------------------------------------ malasana (garland pose: deep squat, palms together, elbows in the knees)
@fast
def malasana(P,g,e):
    s=dict(M9.DS); M9.DS.update(half=0.21,toe=30,lam=38,thang=-8,lean=27.0-5.0*e)
    try: return M9.deep_squat_hold(P,g,e)
    finally: M9.DS.clear(); M9.DS.update(s)
# ------------------------------------------------------------------ kneeling shin stretch (tops of the feet down, sit back toward the heels)
KS=dict(b0=4.0,b1=44.0)
@fast
def kneeling_shin(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; kz=0.050+CAL.get('ksh',0.0); azt=0.045+CAL.get('ksh_foot',0.0); b=KS['b0']+(KS['b1']-KS['b0'])*ss(0.0,1.0,e)
    hx=abs(P.h('upperleg01.L').x); KL=V((hx,0,kz)); HL=KL+V((0,th*math.sin(rad(b)),th*math.cos(rad(b))))
    p=dict(hip=V((0,0,HL.z)),rot=Rx(3.0),spine=(0,0,0),neck=(-3.0,0,0),breath=1.0*e,legs=dummy_legs(),arms=dummy_arms())
    put(P,p,'upperleg01.L',HL); P.apply(p); dz=azt-kz
    for sd,sg in (('L',1),('R',-1)):
        K=V((sg*hx,0,kz)); H=P.head('upperleg01.'+sd)
        p['legs'][sd]=dict(thigh=K-H,shin=V((0,math.sqrt(sh*sh-dz*dz),dz)),foot=(V((0,1,-0.10)),V((0,0,-1))))
    k=ss(0.0,1.0,e); p['arms']={'L':sweep(1,-18*k,out=0.09,curl=50,bend=20),'R':sweep(-1,-18*k,out=0.09,curl=50,bend=20)}; return p      # arms hang relaxed, soft elbows, drifting back as the body leans back
# ------------------------------------------------------------------ cross body shoulder stretch (left arm across the chest, right hand pulls above the elbow)
CBS=dict(half=0.11,a0=(-0.45,-0.85,-0.30),a1=(-0.88,-0.42,-0.12),bend=10.0,rot=12.0)
@fast
def cross_body_shoulder(P,g,e):
    az=az0(P,g); k=ss(0.0,1.0,e); H=V((0,0.01,az+LG(P)*SOFT))
    u=nlerp(V(CBS['a0']),V(CBS['a1']),k); fo=(Rz(CBS['bend'])@u).normalized()
    p=dict(hip=V((0,0,H.z)),rot=Rx(2.0),spine=(0,0,0),neck=(0,0,CBS['rot']*k),breath=0.6*e,
           legs={sd:dict(ankle=V((sg*CBS['half'],0,az)),pole=(sg*0.1,-1,0),foot=flat(P,sd,Rz(sg*6))) for sd,sg in (('L',1),('R',-1))},
           arms={'L':dict(upper=u,fore=fo,pole=V((0,0,1)),curl=40,unsplay=1.0),'R':M.hang(-1)})
    put(P,p,'upperleg01.L',H); P.apply(p)
    S=P.head('upperarm01.L'); E=P.head('lowerarm01.L'); Q=S.lerp(E,0.80)+V((0,-0.065,0.0))
    p['arms']['R']=dict(wrist=Q+V((-0.03,-0.01,-0.01)),pole=(-0.5,0.2,-1),hand=(V((1,0.15,0.30+0.40*k)).normalized(),V((0,1,0))),clav=2,curl=45,unsplay=1.0,even=1,thumb=-0.3,contact=1)
    return p
from moves9 import _wall
from moves8 import supine,cal_supine,floor_arm
# ------------------------------------------------------------------ bent knee calf stretch (left toes up on the wall, heel down, knees bend toward the wall; hands on the wall)
SOL=dict(half=0.11,yl=-0.22,heel=26.0,c0=5.0,c1=13.0,k0=30.0,k1=42.0,rext=0.95,lean=12.0)
def _sol_body(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); k=ss(0.0,1.0,e); hx=SOL['half']
    A0=V((hx,SOL['yl'],az)); heel=V((hx,SOL['yl']+0.05,g)); R=Rx(-SOL['heel']); AL=heel+R@(A0-heel)
    c=rad(SOL['c0']+(SOL['c1']-SOL['c0'])*k); kf=rad(SOL['k0']+(SOL['k1']-SOL['k0'])*k); KL=AL+V((0,-sh*math.sin(c),sh*math.cos(c))); b=kf-c
    HL=KL+V((0,th*math.sin(b),th*math.cos(b))); Lr=LG(P)*SOL['rext']; ay=HL.y+math.sqrt(max(Lr*Lr-(HL.z-az)**2,0.01))
    mk=('sol',id(P))
    if mk not in MEM: MEM[mk]=ay
    lean=SOL['lean']*(0.6+0.4*k); Rt=Rx(lean)
    p=dict(hip=V((0,0,HL.z)),rot=Rt,spine=(2,0,0),neck=(-lean*0.8,0,0),breath=0.8*e,
           legs={'L':dict(ankle=AL,pole=(0.05,-1,0.1),foot=(R@f0(P,'L'),R@V((0,0,1)))),'R':dict(ankle=V((-hx,MEM[mk],az)),pole=(-0.05,-1,0),foot=flat(P,'R',Rz(-6)))},arms=dummy_arms())
    put(P,p,'upperleg01.L',HL); return p
@fast
def soleus_stretch(P,g,e):
    p=_sol_body(P,g,e); P.apply(p); wy=CAL.get('sol_wall',-0.40)
    for sd,sg in (('L',1),('R',-1)):
        S=P.head('upperarm01.'+sd); W=V((S.x+sg*0.15,wy+0.030,S.z+0.30)); d=V((-sg*0.14,0,1)).normalized()      # hands up and out on the wall, fingers in line with the arm
        p['arms'][sd]=dict(wrist=W,pole=(sg*0.2,0.4,-1),hand=(d,V((0,-1,0))),clav=3,curl=15,unsplay=0.9)      # elbows point down so the forearm meets the wall from below
    return p
def cal_sol(P,g,meas):
    P.apply(_sol_body(P,g,0.0)); CAL['sol_wall']=_part_ext('L',1,min,pref=('toe','foot'))-0.001; print('CAL soleus wall y',round(CAL['sol_wall'],4),flush=True)
def sol_wall(setting): return _wall(setting,CAL['sol_wall'],7.0,4.0,1)
# ------------------------------------------------------------------ doorway chest stretch (right forearm on the door frame, staggered stance, the chest moves forward through the door)
DC=dict(half=0.11,yl=-0.18,yr=0.05,y0=0.08,y1=-0.03,l0=2.0,l1=10.0,tw=8.0,sg=1.0,ext=0.97)
def _dc_body(P,g,e):
    az=az0(P,g); k=ss(0.0,1.0,e); Lr=LG(P)*DC['ext']; hy=DC['y0']+(DC['y1']-DC['y0'])*k
    hz=az+math.sqrt(max(Lr*Lr-max(abs(hy-DC['yl']),abs(hy-DC['yr']))**2,0.01)); lean=DC['l0']+(DC['l1']-DC['l0'])*k
    p=dict(hip=V((0,0,hz)),rot=Rx(lean),spine=(0,0,-DC['sg']*DC['tw']*k),neck=(-lean*0.6,0,0),breath=0.8*e,
           legs={'L':dict(ankle=V((DC['half'],DC['yl'],az)),pole=(0.05,-1,0),foot=flat(P,'L',Rz(4))),'R':dict(ankle=V((-DC['half'],DC['yr'],az)),pole=(-0.05,-1,0),foot=flat(P,'R',Rz(-8)))},arms=dummy_arms())
    put(P,p,'upperleg01.L',V((abs(P.h('upperleg01.L').x),hy,hz)),axes=(1,2)); return p
def _dc_hand(P,g):
    mk=('dc',id(P))
    if mk not in MEM:
        p=_dc_body(P,g,0.5); P.apply(p); S=P.head('upperarm01.R'); MEM[mk]=V((S.x-0.30,S.y+0.06,S.z+0.24))
    return MEM[mk]
@fast
def doorway_chest(P,g,e):
    p=_dc_body(P,g,e); P.apply(p); W=_dc_hand(P,g)
    p['arms']['R']=dict(wrist=W,pole=(-1,0.3,-0.4),hand=(V((0,0,1)),V((0,-1,0))),clav=3,curl=20,unsplay=0.9)      # goal-post arm: palm faces forward
    p['arms']['L']=sweep(1,6.0,out=0.07,curl=55,bend=16); return p      # free arm hangs relaxed
def cal_dc(P,g,meas):
    P.apply(doorway_chest(P,g,0.5)); CAL['dc_face']=_part_ext('R',1,max,pref=('wrist','lowerarm'))+0.001; CAL['dc_x']=_dc_hand(P,g).x
    print('CAL doorway jamb face y',round(CAL['dc_face'],4),'x',round(CAL['dc_x'],4),flush=True)
def dc_jamb(setting):
    y=CAL['dc_face']; x=CAL['dc_x']
    return _boxes(setting,[(x-0.02,y+0.07,1.05,0.14,0.14,2.10),(x-1.0,y+0.07,2.15,2.2,0.14,0.10)])
# ------------------------------------------------------------------ wall lat stretch (hands on the wall, hips sink back and down, arms stay long)
LW=dict(half=0.11,wz=1.32,wy=-0.55,k0=8.0,k1=26.0,y0=0.02,y1=0.20,wx=0.16)
@fast
def lat_wall(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); k=ss(0.0,1.0,e); A=ARM(P)
    hy=LW['y0']+(LW['y1']-LW['y0'])*k; d=_dflex(th,sh,LW['k0']+(LW['k1']-LW['k0'])*k); hz=az+math.sqrt(max(d*d-hy*hy,0.01)); Wl=V((LW['wx'],LW['wy'],LW['wz']))
    def body(lean):
        p=dict(hip=V((0,0,hz)),rot=Rx(lean*0.8),spine=(lean*0.2,0,0),neck=(-lean*0.55,0,0),breath=0.6*e,
               legs={sd:dict(ankle=V((sg*LW['half'],0,az)),pole=(sg*0.1,-1,0),foot=flat(P,sd,Rz(sg*6))) for sd,sg in (('L',1),('R',-1))},arms=dummy_arms())
        return put(P,p,'upperleg01.L',V((abs(P.h('upperleg01.L').x),hy,hz)),axes=(1,2))
    lo,hi=0.0,100.0
    for it in range(14):
        m=(lo+hi)/2; p=body(m); P.apply(p); dd=(P.head('upperarm01.L')-Wl).length
        if dd>A*0.955: lo=m
        else: hi=m
    p=body((lo+hi)/2)
    for sd,sg in (('L',1),('R',-1)):
        p['arms'][sd]=dict(wrist=V((sg*LW['wx'],LW['wy'],LW['wz'])),pole=(sg*0.6,0.3,-1),hand=(V((sg*0.05,-0.15,1)).normalized(),V((0,-1,0))),clav=4,curl=15,unsplay=0.95)
    return p
def cal_lw(P,g,meas):
    P.apply(lat_wall(P,g,0.5)); CAL['lw_wall']=min(_part_ext(sd,1,min) for sd in 'LR')-0.001; print('CAL lat wall face y',round(CAL['lw_wall'],4),flush=True)
def lw_wall(setting): return _wall(setting,CAL['lw_wall'],7.0,4.0,1)
# ------------------------------------------------------------------ hamstring stretches on the wall (lying in a doorway: left leg up the wall, right leg through the door)
def _shw(P,g,e,key,b,kf,dy=0.0):
    p,S0=supine(P,key,e,spine=(0,0,0),neck=(0,0,0),breath=1.0*e); P.apply(p)
    fa=rad(b+kf+9.0)      # the foot follows the shin (about 5 of dorsiflexion whatever the leg angle)
    p['legs']['L']=dict(thigh=V((0.02,-math.tan(rad(b)),1)),shin=V((0.01,-math.tan(rad(b+kf)),1)),foot=(V((0,math.cos(fa),math.sin(fa))),V((0,math.sin(fa),-math.cos(fa)))),pole=(0,-1,0))
    p['legs']['R']=dict(thigh=V((-0.03,-1,0.05)),shin=V((-0.03,-1,-0.06)),foot=(V((0,-0.15,1)).normalized(),V((0,1,0.15)).normalized()),pole=(0,0,1))
    for sd,sg in (('L',1),('R',-1)):
        p['arms'][sd]=floor_arm(S0,P,sg,out=0.16,up=False); p['arms'][sd]['wrist']=V((sg*(abs(S0.x)+0.16),S0.y-ARM(P)*0.90,0.034)); p['arms'][sd]['pole']=(sg,0,0.25)      # soft elbows pointing out, palms down
    return M.xform(p,I3,V((0,dy,0))) if dy else p
SHW=dict(b=9.0,kf=7.0)
@fast
def supine_hamstring_wall(P,g,e): return _shw(P,g,e,'shw',SHW['b']-1.0*e,SHW['kf'])
PNF=dict(b0=24.0,b1=7.0,k0=12.0,k1=7.0)
@fast
def pnf_hamstring(P,g,e):
    k=ss(0.0,1.0,e); b=PNF['b0']+(PNF['b1']-PNF['b0'])*k; Lg=LG(P)*0.99
    return _shw(P,g,e,'pnf',b,PNF['k0']+(PNF['k1']-PNF['k0'])*k,-Lg*(math.sin(rad(PNF['b0']))-math.sin(rad(b))))
def _wall_cal(key,fn):
    def cal(P,g,meas):
        cal_supine(key,fn,None,(('_z','upper',1.0),))(P,g,meas)
        ys=[]
        for e in (0.0,0.5,1.0): P.apply(fn(P,g,e)); ys.append(_ext(1,min,(0.30,3.0)))
        CAL[key+'_wall']=min(ys); print('CAL',key,'wall y',round(CAL[key+'_wall'],4),flush=True)
    return cal
def _door_wall(key):
    def mk(setting):
        y=CAL[key+'_wall']-0.002; return _boxes(setting,[(1.80,y-0.03,1.2,3.5,0.06,2.4)])
    return mk
# ------------------------------------------------------------------ sun salutation A, standing half (mountain, arms up, swan dive to a forward fold, half lift); the ping-pong rises back up
SUN=dict(half=0.10,fy=-0.10,fx=0.20,kf=26.0,sp=28.0,lift=72.0,b0=-8.0)
SUN_DEV=-34.0
def _sun_body(P,g,pitch,sp,kf,hy):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g); d=_dflex(th,sh,kf); hz=az+math.sqrt(max(d*d-hy*hy,0.01))
    p=dict(hip=V((0,0,hz)),rot=Rx(pitch),spine=(sp,0,0),neck=(-0.3*max(pitch,0)+0.5*min(sp,0),0,0),breath=0.0,
           legs={sd:dict(ankle=V((sg*SUN['half'],0,az)),pole=(sg*0.1,-1,0),foot=flat(P,sd,Rz(sg*4))) for sd,sg in (('L',1),('R',-1))},arms=dummy_arms())
    return put(P,p,'upperleg01.L',V((abs(P.h('upperleg01.L').x),hy,hz)),axes=(1,2))
def _sun_fold(P,g):
    mk=('sun',id(P))
    if mk in MEM: return MEM[mk]
    A=ARM(P); Wf=V((SUN['fx'],SUN['fy'],0.035)); lo,hi=60.0,100.0      # capped: a deeper fold curled the head down to the shins
    for it in range(14):
        m=(lo+hi)/2; p=_sun_body(P,g,m,SUN['sp'],SUN['kf'],0.10); P.apply(p); dd=(P.head('upperarm01.L')-Wf).length
        if dd>A*0.95: lo=m
        else: hi=m
    MEM[mk]=(lo+hi)/2; print('SUN fold pitch',round(MEM[mk],1),flush=True); return MEM[mk]
@fast
def sun_salute_a(P,g,e):
    A=ARM(P); pf=_sun_fold(P,g); u=e
    a_up=ss(0.0,0.25,u); dive=ss(0.25,0.70,u); lift=ss(0.85,1.0,u)
    pitch=pf*dive+(SUN['lift']-pf)*lift; sp=SUN['b0']*a_up*(1-dive)+SUN['sp']*dive*(1-lift)-8*lift; kf=8+(SUN['kf']-8)*dive; hy=0.01+0.09*dive
    p=_sun_body(P,g,pitch,sp,kf,hy); P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        S=P.head('upperarm01.'+sd); al=rad(5+170*a_up-pitch*0.0)
        tr=Rx(pitch)@V((0,0,1)); up_dir=(tr*1.0).normalized()      # overhead in line with the trunk
        side=V((sg*0.06,-math.sin(al),-math.cos(al))).normalized(); over=(up_dir+V((sg*0.08,0,0))).normalized()
        dvec=nlerp(side,over,ss(0.15,0.25,u)*(1-0)) if u<0.25 else over
        Wa=S+dvec*A*0.96; Wf=V((sg*SUN['fx'],SUN['fy'],0.035))
        Ks=P.head('lowerleg01.'+sd); An=P.head('foot.'+sd); Wl=Ks.lerp(An,0.45)+V((0,-0.07,0))
        W=Wa.lerp(Wf,ss(0.45,0.70,u)); W=W.lerp(Wl,lift)
        dw=W-S
        if dw.length>A*0.97: W=S+dw.normalized()*A*0.97
        hd=(W-S).normalized(); hn=V((-sg,0,0))      # palms face in toward the body all the way through (neutral forearm)
        th_=rad(-sg*SUN_DEV*ss(0.25,0.60,u)*(1-lift)); hd=(hd*math.cos(th_)+hn.cross(hd)*math.sin(th_)).normalized()      # dive: fingers turn in the palm plane so the wrist stays straight
        hn=(hn-hd*hn.dot(hd)).normalized()
        p['arms'][sd]=dict(wrist=W,pole=(sg*0.15,-hd.z,hd.y),hand=(hd,hn),clav=4 if u<0.4 else 2,curl=20,unsplay=1.0)      # elbow direction turns with the arm (back when down, down when forward), so the forearm stays neutral
    return p
NEW={
 'malasana':dict(mus=('adduct','glutes'),param=malasana,char='ana_bare',cam=(None,None,24,8)),
 'kneeling_shin':dict(mus=('tib',),param=kneeling_shin,calib=M7.cal_knee('ksh',kneeling_shin,'footL'),char='ana_bare',cam=(None,None,72,10)),
 'cross_body_shoulder':dict(mus=('delts.L',),param=cross_body_shoulder,char='kai_v6',cam=(None,None,22,8)),
 'soleus_stretch':dict(mus=('calfwide.L',),param=soleus_stretch,calib=cal_sol,char='ana',cam=(None,None,100,6),prop=sol_wall),
 'doorway_chest':dict(mus=('pecs.R',),param=doorway_chest,calib=cal_dc,char='kai_v6',cam=(None,None,-58,10),prop=dc_jamb),
 'lat_wall':dict(mus=('back',),param=lat_wall,calib=cal_lw,char='kai_v6',cam=(None,None,98,6),prop=lw_wall),
 'supine_hamstring_wall':dict(mus=('hams.L',),param=supine_hamstring_wall,calib=_wall_cal('shw',supine_hamstring_wall),char='ana',cam=(None,None,-110,14),prop=_door_wall('shw')),
 'pnf_hamstring':dict(mus=('hams.L',),param=pnf_hamstring,calib=_wall_cal('pnf',pnf_hamstring),char='kai_v6',cam=(None,None,-110,14),prop=_door_wall('pnf')),
 'sun_salute_a':dict(mus=('hams','back'),param=sun_salute_a,char='ana_bare',cam=(None,None,80,6)),
}
M.MOVES.update(NEW)
