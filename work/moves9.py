# Batch 3A moves (tempo_squat, glute_bridge_march, pushup, wall_sit, deep_squat_hold, cobra, legs_up_wall, butterfly, clamshell, superman).
# Written like moves7 and moves8: each is fn(P,g,e) giving the whole pose for an eased phase e (0 = first frame, 1 = last).
import math
from mathutils import Vector as V,Matrix
from pose import Rx,Ry,Rz
import bpy
import moves3d as M
import moves7 as M7
import moves8 as M8
from moves7 import SOFT,FIX,CAL,MEM,fast,put,planted,sweep,nlerp,ARM,LG,az0,ballz,f0,rad,dummy_legs,dummy_arms,back_leg
from moves8 import tab,cal_tab,ss,DEG,supine,cal_supine,floor_arm,_box
I3=Matrix.Identity(3); flat=M.flat
ARMG=('wrist','metacarpal','finger','lowerarm','upperarm')
def _ext(ax,fn,zr=(-9.0,9.0)):
    """Extreme world coordinate (axis ax: 0 x, 1 y, 2 z) of the posed body mesh, arms left out. fn is min or max."""
    body=None
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.name.startswith('st_') and o.vertex_groups.get('body'): body=o; break
    st=[(m,m.show_viewport) for m in body.modifiers if m.type in('MASK','SUBSURF')]
    for m,_ in st: m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=body.evaluated_get(dg); me=ev.to_mesh()
    W=ev.matrix_world; bi=body.vertex_groups['body'].index; vs=body.data.vertices; names={g.index:g.name for g in body.vertex_groups}; best=None
    for i,v in enumerate(me.vertices):
        gr=vs[i].groups
        if not any(g.group==bi for g in gr): continue
        if sum(g.weight for g in gr if names[g.group].startswith(ARMG))>0.3: continue
        q=W@v.co
        if not (zr[0]<q.z<zr[1]): continue
        x=q[ax]; best=x if best is None else fn(best,x)
    ev.to_mesh_clear()
    for m,s_ in st: m.show_viewport=s_
    return best
def _wall(setting,y,w,h,face):
    """Plain vertical panel whose face (the side the figure is on) sits at y; face=+1 when the figure is on the +y side of it."""
    return _box(setting,(w,0.06,h),(0,y-face*0.032,h/2))
# ------------------------------------------------------------------ tempo squat (slow down, pause, drive up)
@fast
def tempo_squat(P,g,e): return M7._squat(P,g,e,0.13,30,0,38,92,6,-6,-22,40)
# ------------------------------------------------------------------ wall sit (back flat on the wall, thighs level, shins vertical)
WS=dict(half=0.12,thang=0.0,lam=0.0,lean=-4.0,neck=1.0)
@fast
def wall_sit(P,g,e):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']; kz=az+sh*0.997
    H=V((0,th*math.cos(rad(WS['thang'])),kz+th*math.sin(rad(WS['thang']))))
    p=dict(hip=V((0,0,H.z)),rot=Rx(WS['lean']),spine=(0.0,0,0),neck=(WS['neck']+1.5*e,0,2.5*math.sin(math.pi*e)),breath=1.0*e,
           legs={sd:dict(ankle=V((sg*WS['half'],0,az)),pole=(sg*0.05,-1,0),foot=flat(P,sd,Rz(sg*3))) for sd,sg in (('L',1),('R',-1))},arms=dummy_arms())
    put(P,p,'upperleg01.L',H); P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        Hh=P.head('upperleg01.'+sd); K=P.head('lowerleg01.'+sd)
        W=V((sg*(abs(Hh.x)+0.07),Hh.y-th*0.55,K.z+0.105))
        p['arms'][sd]=dict(wrist=W,pole=(sg*0.7,1,-0.1),hand=(V((sg*0.02,-1,0)),V((0,0,-1))),clav=3,curl=60,unsplay=1.0,even=1,thumb=-0.3,contact=1)
    return p
def cal_ws(P,g,meas):
    # back flat on the wall: tip the trunk and the head until pelvis, shoulder blades and back of the head all reach the same plane
    for it in range(6):
        P.apply(wall_sit(P,g,0.5)); yp=_ext(1,max,(0.40,0.70)); yb=_ext(1,max,(0.85,1.20)); yh=_ext(1,max,(1.30,3.0))
        WS['lean']-=math.degrees(math.atan2(yp-yb,0.50))*0.9; WS['neck']-=math.degrees(math.atan2(yp-yh,0.15))*0.5
        print('CAL wall sit back',it,round((yp-yb)*1000,1),round((yp-yh)*1000,1),round(WS['lean'],2),round(WS['neck'],2),flush=True)
    ys=[]
    for e in (0.0,0.5,1.0): P.apply(wall_sit(P,g,e)); ys.append(_ext(1,max,(0.4,3.0)))
    CAL['ws_wall']=max(ys); print('CAL wall sit wall y',round(CAL['ws_wall'],4),flush=True)
def ws_wall(setting): return _wall(setting,CAL['ws_wall']+0.002,7.0,4.0,-1)
# ------------------------------------------------------------------ deep squat hold (heels down, hands together at the chest, elbows inside the knees)
DS=dict(half=0.20,toe=26,lam=38,thang=-8,lean=26)
@fast
def deep_squat_hold(P,g,e):
    az=az0(P,g); th=P.L['L']['thigh']; sh=P.L['L']['shin']
    kn=V((0,-sh*math.sin(rad(DS['lam'])),az+sh*math.cos(rad(DS['lam'])))); H=kn+V((0,th*math.cos(rad(DS['thang'])),th*math.sin(rad(DS['thang']))))
    lean=DS['lean']+1.5*e
    p=dict(hip=V((0,0,H.z)),rot=Rx(lean),spine=(-4,0,0),neck=(-20-2*e,0,3*math.sin(math.pi*e)),breath=1.0*e,
           legs={sd:dict(ankle=V((sg*DS['half'],0,az)),pole=(sg*0.65,-1,0),foot=flat(P,sd,Rz(sg*DS['toe']))) for sd,sg in (('L',1),('R',-1))},arms=dummy_arms())
    put(P,p,'upperleg01.L',H); P.apply(p)
    R=Rx(lean-4); fw=R@V((0,-1,0)); up=R@V((0,0,1)); S=(P.head('upperarm01.L')+P.head('upperarm01.R'))/2
    for sd,sg in (('L',1),('R',-1)):
        p['arms'][sd]=dict(wrist=S+fw*0.20-up*0.17+V((sg*0.045,0,0)),pole=(sg*1.0,0.2,-0.5),hand=(V((0,-0.64,0.77)),V((-sg,0,0))),clav=2,curl=45,unsplay=1.0)
    P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        fdr=(P.head('wrist.'+sd)-P.head('lowerarm01.'+sd)).normalized(); hd=(fdr*0.85+V((0,0,1))*0.15).normalized()
        p['arms'][sd]['hand']=(hd,V((-sg,0,0)))
    return p
# ------------------------------------------------------------------ bridge march (hips high, one knee then the other toward the chest)
GM=dict(t=38.0,f=14.0)
@fast
def glute_bridge_march(P,g,e):
    key='gbm'; th=P.L['L']['thigh']; sh=P.L['L']['shin']; az=az0(P,g)
    S0=V((P.h('upperarm01.L').x,0.55,0.105+CAL.get(key,0.0)))
    p=dict(hip=V((0,0,0.12)),rot=Rx(-90-GM['t']),spine=(GM['f'],0,0),neck=(GM['t']-GM['f']-3,0,0),legs=dummy_legs(),breath=0.9*e,
           arms={sd:dict(wrist=V((sg*(S0.x+0.09),S0.y-ARM(P)*0.90,0.030)),pole=(sg,0,0.35),hand=(V((0,-1,0)),V((0,0,-1))),clav=0,curl=25,unsplay=0.85,planted=1) for sd,sg in (('L',1),('R',-1))})
    put(P,p,'upperarm01.L',S0); P.apply(p); Hs={sd:P.head('upperleg01.'+sd) for sd in 'LR'}
    ay=Hs['L'].y-math.sqrt(max(th*th-(az+sh-Hs['L'].z)**2,0.01))
    lamb={'L':ss(0.5,1.0,e),'R':1-ss(0.0,0.5,e)}
    fdl=V((0,-0.47,0.88)); ful=V((0,0.88,0.47))
    for sd,sg in (('L',1),('R',-1)):
        H=Hs[sd]; l=lamb[sd]; Ap=V((sg*0.11,ay,az))
        tl=V((sg*0.03,0.41,0.91)).normalized(); sl=V((sg*0.02,-0.97,-0.15)).normalized(); Al=H+tl*th+sl*sh
        A=Ap.lerp(Al,l)+V((0,0,0.03*math.sin(math.pi*min(l*1.0,1.0))*0))
        p['legs'][sd]=dict(ankle=A,pole=(0,-0.15,1),foot=(nlerp(f0(P,sd),fdl,l),nlerp(V((0,0,1)),ful,l)))
    return p
# ------------------------------------------------------------------ push up (floor, toes tucked, hands under the shoulders)
PU=dict(pt=62,wz=0.04,clear=0.05,dyw=0.015,neck=-16,top=0.96,yaw=-0.22)
def _pu_pose(P,g,al,W=None):
    hx=P.h('upperleg01.L').x; bz=ballz(P,g); R=Rx(al); d=R@V((0,0,-1)); sd_=Rx(al+7)@V((0,0,-1)); pt=PU['pt']
    p=dict(hip=V((0,0,0.8)),rot=R,spine=(0,0,0),neck=(PU['neck'],0,0),legs={sd:dict(thigh=d,shin=sd_,foot=(Rx(pt)@f0(P,sd),Rx(pt)@V((0,0,1))),toes=pt) for sd in 'LR'},arms=dummy_arms())
    put(P,p,'toe2-1.L',V((hx,0.95,bz)))
    if W is not None:
        p['arms']={sd:dict(wrist=V((sg*W[0],W[1],W[2])),pole=(sg*0.55,0.75,0.45),hand=(V((sg*PU['yaw'],-1,0)),V((0,0,-1))),clav=2,curl=12,unsplay=0.8,planted=1) for sd,sg in (('L',1),('R',-1))}
    return p
def _pu_setup(P,g):
    mk=('pu',id(P))
    if mk in MEM: return MEM[mk]
    A=ARM(P); lo,hi=50.0,89.0
    for it in range(14):
        m=(lo+hi)/2; P.apply(_pu_pose(P,g,m)); S=P.head('upperarm01.L')
        if S.z>PU['wz']+A*PU['top']: lo=m
        else: hi=m
    a1=(lo+hi)/2; P.apply(_pu_pose(P,g,a1)); S=P.head('upperarm01.L'); W=(S.x+0.03,S.y-PU['dyw'],PU['wz'])
    MEM[mk]=(a1,W); return MEM[mk]
@fast
def pushup(P,g,e):
    a1,W=_pu_setup(P,g); a0=CAL.get('pu_a0',a1+8.0); return _pu_pose(P,g,a1+(a0-a1)*e,W)
def cal_pu(P,g,meas):
    a1,W=_pu_setup(P,g); lo,hi=a1,89.5
    for it in range(12):
        m=(lo+hi)/2; v=meas(_pu_pose(P,g,m,W))['body']
        if v>PU['clear']: lo=m
        else: hi=m
    CAL['pu_a0']=(lo+hi)/2; print('CAL push up angles',round(a1,2),round(CAL['pu_a0'],2),flush=True)
# ------------------------------------------------------------------ prone lying (cobra, superman)
def _pl(P,key,e,tilt,ext,neck,br,pf,lift,kf=6.0):
    """Prone, head toward -y. Pelvis tilted up by `tilt`, spine extended by `ext`; both ankles lifted `lift` metres above their lying height,
    legs straight to a few degrees (the knee bends the right way), tops of the feet down. Floor heights come from the calibration (CAL, tab)."""
    hz=0.12+CAL.get(key,0.0)+tab(key+'_z',e)
    p=dict(hip=V((0,0,hz)),rot=Rx(90-tilt),spine=(-ext,0,0),neck=(neck,0,0),legs=dummy_legs(),arms=dummy_arms(),breath=br)
    P.apply(p); Lr=LG(P)*0.9975; az=0.065+CAL.get(key+'_foot',0.0)+lift
    for sd,sg in (('L',1),('R',-1)):
        H=P.head('upperleg01.'+sd); dz=az-H.z; Ly=math.sqrt(max(Lr*Lr-dz*dz-0.01*0.01,0.01)); A=V((sg*0.105,H.y+Ly,az))
        sl=math.degrees(math.asin(max(-1,min(1,dz/Lr)))); el=sl-(90-pf); c_=math.cos(rad(el)); s_=math.sin(rad(el))
        p['legs'][sd]=dict(ankle=A,pole=(0,0,-1),foot=(V((sg*0.06,c_,s_)),V((0,s_,-c_))))
    return p
CB=dict(tilt=16.0,ext=40.0,neck=-20.0,pf=64.0)
def _cobra_base(P,e):
    k=ss(0.0,1.0,e); return _pl(P,'cobra',e,CB['tilt']*k,CB['ext']*k,CB['neck']*k-2*(1-k),0.8*e,CB['pf'],0.0)
@fast
def cobra(P,g,e):
    p=_cobra_base(P,e); mk=('cobra',id(P),round(CAL.get('cobra',0),5),round(tab('cobra_z',1.0),5))
    if mk not in MEM: P.apply(_cobra_base(P,1.0)); MEM[mk]=P.head('upperarm01.L').copy()
    S1=MEM[mk]
    p['arms']={sd:dict(wrist=V((sg*(S1.x+0.015),S1.y+0.03,0.035)),pole=(sg*0.5,1.0,0.35),hand=(V((-sg*0.03,-1,0)),V((0,0,-1))),clav=3,curl=12,unsplay=0.8,planted=1) for sd,sg in (('L',1),('R',-1))}
    return p
def cal_cobra(P,g,meas):
    M7.cal_knee('cobra',cobra,'footL')(P,g,meas)
    cal_tab(P,g,meas,'cobra_z',cobra,'body')
SMN=dict(ext=15.0,lift=0.17,arm=22.0,pf=60.0)
@fast
def superman(P,g,e):
    p=_pl(P,'superman',e,0.0,SMN['ext']*e,-2.0,0.9*e,SMN['pf']-12*e,SMN['lift']*e)
    a=rad(-5.0+(SMN['arm']+5.0)*e)
    for sd,sg in (('L',1),('R',-1)):
        up=V((sg*0.14,-math.cos(a),math.sin(a))).normalized(); fo=V((sg*0.12,-math.cos(a-0.10),math.sin(a-0.10))).normalized()
        p['arms'][sd]=dict(upper=up,fore=fo,pole=V((0,0,-1)),hand=(V((sg*0.08,-math.cos(a),math.sin(a))),V((0,-math.sin(a),-math.cos(a)))),clav=4,curl=20,unsplay=0.9)
    return p
def cal_superman(P,g,meas):
    M7.cal_knee('superman',superman,'footL')(P,g,meas)
    cal_tab(P,g,meas,'superman_z',superman,'body')
# ------------------------------------------------------------------ legs up the wall (rest: no white muscle)
LU=dict(lean=-0.10,kf=8.0,out=0.22,hs=-3.0)
@fast
def legs_up_wall(P,g,e):
    p,S0=supine(P,'luw',e,spine=(0,0,0),neck=(0,0,0),breath=1.2*e); P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        p['legs'][sd]=dict(thigh=V((sg*0.02,LU['lean'],1)),shin=V((sg*0.01,LU['lean']-math.tan(rad(LU['kf'])),1)),foot=(V((0,0.92,0.39)),V((0,0.39,-0.92))),pole=(0,-1,0))
        p['arms'][sd]=dict(floor_arm(S0,P,sg,out=LU['out']),wrist=V((sg*(abs(S0.x)+LU['out']),S0.y-ARM(P)*0.86,0.034)),hand=(V((sg*0.2,-1,0)),V((-sg*LU['hs'],0,1))))
    return p
def _luw_extra(P,g,m): pass
def cal_luw(P,g,meas):
    cal_supine('luw',legs_up_wall,None,(('_z','upper',1.0),))(P,g,meas)
    ys=[]
    for e in (0.0,0.5,1.0): P.apply(legs_up_wall(P,g,e)); ys.append(_ext(1,min,(0.3,3.0)))
    CAL['luw_wall']=min(ys); print('CAL legs up wall wall y',round(CAL['luw_wall'],4),flush=True)
def luw_wall(setting): return _wall(setting,CAL['luw_wall']-0.002,7.0,4.0,1)
# ------------------------------------------------------------------ butterfly stretch (soles together, knees fall open, spine long)
BF=dict(ay=-0.33,az=0.06,x=0.04,lean=4.0)
@fast
def butterfly(P,g,e):
    lean=BF['lean']+4*e
    p=dict(hip=V((0,0,0.11+CAL.get('bf',0.0))),rot=Rx(lean),spine=(-3,0,0),neck=(-lean*0.7+1.5*e,0,2.0*math.sin(math.pi*e)),breath=1.0*e,legs={},arms=dummy_arms())
    for sd,sg in (('L',1),('R',-1)):
        p['legs'][sd]=dict(ankle=V((sg*BF['x'],BF['ay'],BF['az']+CAL.get('bf_foot'+sd,0.0))),pole=(sg,0,0.1),foot=(V((0,-1,0.45)),V((sg,0,0.3))))
    P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        Hh=P.head('upperleg01.'+sd); Kk=P.head('lowerleg01.'+sd); W=Hh.lerp(Kk,0.62)+V((0,0,0.115))
        fd=V((sg*0.05,-1,0))
        p['arms'][sd]=dict(wrist=W,pole=(sg*0.7,1,-0.1),hand=(fd,V((0,0,-1))),clav=2,curl=55,unsplay=1.0,even=1,thumb=-0.3,contact=1)
    return p
def cal_bf(P,g,meas):
    for it in range(4):
        m=meas(butterfly(P,g,0.0)); CAL['bf']=CAL.get('bf',0.0)+(0.002-m['body'])
        for sd in 'LR': CAL['bf_foot'+sd]=CAL.get('bf_foot'+sd,0.0)+(0.002-m['foot'+sd])
        print('CAL butterfly',it,{k:round(m[k]*1000,1) for k in('body','footL','footR')},flush=True)
# ------------------------------------------------------------------ clamshell (lying on the right side, left knee opens, heels stay together)
CS=dict(phi=32.0,neck=8.0,gap=0.165,hf=45.0)
@fast
def clamshell(P,g,e):
    th=P.L['L']['thigh']; sh=P.L['L']['shin']; phi=CS['phi']*e
    p=dict(hip=V((0,0,0.17+CAL.get('clam',0.0))),rot=Ry(-90),spine=(0,0,0),neck=(0,CS['neck'],0),breath=0.8*e,legs=dummy_legs(),arms=dummy_arms())
    P.apply(p); H={sd:P.head('upperleg01.'+sd) for sd in 'LR'}
    c=math.cos(rad(CS['hf'])); s=math.sin(rad(CS['hf']))
    tR=V((c,-s,0)); sR=V((c,s,0)); KR=H['R']+tR*th; AR=KR+sR*sh
    AL=AR+V((0,0,0.085))
    p['legs']['R']=dict(thigh=tR,shin=sR,pole=(0,-1,0))
    p['legs']['L']=dict(ankle=AL,pole=(0,-math.cos(rad(phi)),math.sin(rad(phi))))
    S=H['L']; SR=P.head('upperarm01.R'); SL=P.head('upperarm01.L'); A=ARM(P)
    p['arms']['R']=dict(wrist=V((SR.x,SR.y-A*0.96,0.040)),pole=(0,0.3,1),hand=(V((0,-1,0)),V((-0.6,0,-0.8))),clav=2,curl=12,unsplay=0.8,planted=1)
    p['arms']['L']=dict(wrist=V((SL.x+0.02,SL.y-0.30,0.035)),pole=(0,0.6,1),hand=(V((0.0,-1,0)),V((0,0,-1))),clav=2,curl=12,unsplay=0.8,planted=1)
    return p
def cal_clam(P,g,meas): M7.cal_knee('clam',clamshell)(P,g,meas)

NEW={
 'tempo_squat':dict(mus=('quads','glutes'),param=tempo_squat,char='kai_v6',cam=(None,None,62,6),gl=(0.05,0.3)),
 'wall_sit':dict(mus=('quads','glutes'),param=wall_sit,calib=cal_ws,char='ana',cam=(None,None,62,6),prop=ws_wall),
 'deep_squat_hold':dict(mus=('adduct','glutes'),param=deep_squat_hold,char='ana_bare',cam=(None,None,30,10)),
 'glute_bridge_march':dict(mus=('glutes','hams'),param=glute_bridge_march,calib=M7.cal_knee('gbm',glute_bridge_march),char='ana',cam=(None,None,78,10),gl=(0.1,0.3)),
 'pushup':dict(mus=('pecs','uparm'),param=pushup,calib=cal_pu,char='kai_v6',cam=(None,None,62,9)),
 'cobra':dict(mus=('erect','back'),param=cobra,calib=cal_cobra,char='ana_bare',cam=(None,None,72,22)),
 'butterfly':dict(mus=('adduct',),param=butterfly,calib=cal_bf,char='ana_bare',cam=(None,None,22,20)),
 'clamshell':dict(mus=('hipout.L',),param=clamshell,calib=cal_clam,char='ana',cam=(None,None,-14,28)),
 'superman':dict(mus=('back','erect','glutes'),param=superman,calib=cal_superman,char='kai_v6',cam=(None,None,100,30)),
 'legs_up_wall':dict(mus=('quads',),param=legs_up_wall,calib=cal_luw,char='kai_v6_bare',cam=(None,None,118,10),prop=luw_wall),
}
M.MOVES.update(NEW)
