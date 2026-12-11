import math,copy
from mathutils import Vector as V,Matrix
from pose import Rx,Ry,Rz,lerp
I3=Matrix.Identity(3)
def flat(P,sd,R=I3):
    f0=(P.h('toe2-1.'+sd)-P.h('foot.'+sd)).normalized(); return (R@f0,R@V((0,0,1)))
def hang(sg,R=I3,out=0.10,fwd=0.12):
    return dict(upper=R@V((sg*out,0.02,-1)),fore=R@V((sg*out*0.6,-fwd,-1)),pole=R@V((0,1,0)))
def hips_hands(hip,R=I3):
    a={}
    for sd,sg in (('L',1),('R',-1)):
        a[sd]=dict(wrist=V(hip)+R@V((sg*0.185,0.03,0.135)),pole=R@V((sg*0.8,1,-0.1)),hand=(R@V((-sg*0.30,-0.76,-0.58)),R@V((-sg*0.80,0.05,-0.60))),clav=4,curl=100,unsplay=1.08,even=1,thumb=-0.9,contact=1)
    return a
def xform(p,R,t):
    q=copy.deepcopy(p)
    q['rot']=R@p.get('rot',I3); q['hip']=R@V(p['hip'])+t
    for part in ('legs','arms'):
        for sd in 'LR':
            d=q[part][sd]
            for k in ('ankle','wrist'):
                if k in d: d[k]=R@V(d[k])+t
            for k in ('pole','thigh','shin','upper','fore'):
                if k in d: d[k]=R@V(d[k])
            for k in ('foot','hand'):
                if k in d: d[k]=(R@V(d[k][0]),R@V(d[k][1]))
    return q
# ---------------------------------------------------------------- split squat
def split_squat(P,g):
    az=P.h('foot.L').z+g; ks=[]; th=P.L['L']['thigh']; shn=P.L['L']['shin']; fl=P.L['R']['foot']
    for top in (1,0):
        hy=0.0
        hz=(az+shn+0.015) if not top else 0.80+g
        hip=V((0,hy,hz)); lean=4 if top else 7
        legs={'L':dict(ankle=(0.105,hy-th+0.02,az),pole=(0,-1,0.1),foot=flat(P,'L'))}
        p=50 if top else 70
        R=Rx(p); fd,fu=flat(P,'R',R); ball=V((-0.105,hy+0.02+shn*0.93+0.075,P.h('toe2-1.R').z+g+0.004))
        legs['R']=dict(ball=ball,pitch=p,pole=(0,-0.25,-1))
        ks.append(dict(hip=hip,rot=Rx(lean*0.5),spine=(lean*0.5,0,0),neck=(-lean*0.8,0,0),legs=legs,arms=hips_hands(hip,Rx(lean*0.5))))
    return ks
# ---------------------------------------------------------------- tibialis raise
def tib_raise(P,g):
    az=P.h('foot.L').z+g; ks=[]
    lean=21; Rb=Rx(-lean)
    for lift in (0,30):
        legs={}
        for sd,sg in (('L',1),('R',-1)):
            a0=P.h('foot.'+sd); heel0=V((a0.x,a0.y+0.05,0)); R=Rx(-lift)
            heel=V((sg*0.11,-0.43,g)); dz=0.04*math.sin(math.radians(lift))-a0.z*(1-math.cos(math.radians(lift)))
            ank=heel+(a0-heel0)+V((0,0,dz))   # ankle stays put; the foot turns about it and the heel stays on the floor
            legs[sd]=dict(ankle=ank,pole=(0,-1,0.3),foot=flat(P,sd,R))
        L=(P.L['L']['thigh']+P.L['L']['shin'])*0.992
        hip=V((0,-0.48+0.02+L*math.sin(math.radians(lean)),az+L*math.cos(math.radians(lean))+0.012+dz))
        arms={'L':hang(1,Rb@Rx(10),0.16,0.16),'R':hang(-1,Rb@Rx(10),0.16,0.16)}
        for a in arms.values(): a['curl']=100
        ks.append(dict(hip=hip,rot=Rb,spine=(6,0,0),neck=(14,0,0),legs=legs,arms=arms))
    return ks
# ---------------------------------------------------------------- downward dog
def down_dog(P,g):
    az=P.h('foot.L').z+g; ks=[]
    fl=P.L['L']['foot']
    def arms(y,pole,cl):
        return {sd:dict(wrist=(sg*0.17,y,0.035+g),pole=pole,hand=(V((sg*0.08,-1,0)),V((0,0,-1))),clav=cl,clav_fwd=0,curl=0,unsplay=0.75,planted=1) for sd,sg in (('L',1),('R',-1))}
    # tabletop
    legs={}
    for sd,sg in (('L',1),('R',-1)):
        R=Rx(72); fd,fu=flat(P,sd,R); ball=V((sg*0.10,0.38,P.h('toe2-1.L').z+g+0.004))
        legs[sd]=dict(ball=ball,pitch=72,pole=(0,-1,-0.6))
    ks.append(dict(hip=V((0,-0.03,0.505+g)),rot=Rx(80),spine=(14,0,0),neck=(-5,0,0),legs=legs,arms=arms(-0.50,(0,0.2,1),0)))
    legs={}
    for sd,sg in (('L',1),('R',-1)):
        ball=V((sg*0.10,0.38,P.h('toe2-1.L').z+g+0.004))
        legs[sd]=dict(ball=ball,pitch=DOG_PITCH,pole=(0,-1,-0.4))
    ks.append(dict(hip=V((0,0.10,0.83+g)),rot=Rx(141),spine=(-3,0,0),neck=(DOG_NECK,0,0),legs=legs,arms=arms(-0.50,(0,-0.6,-0.8),DOG_CLAV)))
    return ks
def dog_solve(P,p,g):
    A=(P.L['L']['upper']+P.L['L']['fore'])*0.992; Lg=(P.L['L']['thigh']+P.L['L']['shin']); f0=(P.h('toe2-1.L')-P.h('foot.L')).normalized()
    W=V(p['arms']['L']['wrist'])
    if p['rot'].to_euler().x<math.radians(110):
        # tabletop: hips stay over the knees; tilt the trunk until the arms are straight
        lo,hi=55.0,88.0
        for it in range(9):
            m=(lo+hi)/2; p['rot']=Rx(m); P.apply(p); d=(P.head('upperarm01.L')-W).length
            if d<A: hi=m
            else: lo=m
        return p
    # peak: arms continue the line of the trunk, hands stay where they are, and the feet are placed
    # where straight legs reach the floor (the walk back is animated as explicit steps)
    best=None
    for ang in range(116,154):
        p['rot']=Rx(ang); P.apply(p); Hj=P.head('upperleg01.L'); S=P.head('upperarm01.L')
        u=S-Hj; u.x=0; u.normalize(); sh=W-(S+u*A); sh.x=0
        lg=p['legs']['L']; fd=Rx(lg['pitch'])@f0; az_=V(lg['ball']).z-fd.z*P.L['L']['foot']
        c=(Hj.z+sh.z-az_)/(Lg*DOG_EXT)
        if abs(c)>1: continue
        phi=math.degrees(math.acos(c))
        if best is None or abs(phi-DOG_PHI)<abs(best[0]-DOG_PHI): best=(phi,ang,sh.copy(),Hj+sh,az_,fd)
    phi,ang,sh,Hj,az_,fd=best
    p['rot']=Rx(ang); p['hip']=V(p['hip'])+sh
    ay=Hj.y+Lg*DOG_EXT*math.sin(math.radians(phi))
    for sd in 'LR':
        b=V(p['legs'][sd]['ball']); p['legs'][sd]['ball']=V((b.x,ay+fd.y*P.L['L']['foot'],b.z))
    P.apply(p); print('DOG peak trunk',ang,'leg from vertical',round(phi,1),'ball y',round(p['legs']['L']['ball'].y,3),'hip',[round(x,3) for x in p['hip']],flush=True)
    return p
DOG_CLAV=28.0; DOG_NECK=0.0; DOG_PITCH=4.0; DOG_PHI=34.0; DOG_EXT=0.9993
# ---------------------------------------------------------------- side plank
SP_SIDE=28.0; SP_ROLL=29.0; SP_YAW=22.0
def side_plank(P,g):
    az=P.h('foot.L').z; ks=[]
    for side,lx,ang in ((SP_SIDE,0.0,4),(0,0.0,16)):
        Lr=(P.L['R']['thigh']+P.L['R']['shin'])*0.9993; hip=V((0,0,az+(0.02 if lx else 0)+math.sqrt(Lr*Lr-(lx-0.052-P.h('upperleg01.R').x)**2)+P.h('spine05').z-P.h('upperleg01.R').z))   # supporting leg straight
        legs={sd:dict(ankle=(sg*0.052+lx,0.0,az+(0.02 if lx else 0)),pole=(0,-1,0),foot=flat(P,sd)) for sd,sg in (('L',1),('R',-1))}
        arms=hips_hands(hip)
        p=dict(hip=hip,spine=(0,side,0),neck=(0,-side*0.35,0),legs=legs,arms=arms)
        p=xform(p,Ry(-(90-ang)),V((0,0,0)))
        r_=math.radians(SP_ROLL); p['arms']['R']=dict(upper=(0.0,0,-1),fore=(0,-1,0.0),hand=(V((0,-1,0)),V((math.sin(r_),0,-math.cos(r_)))),clav=6,curl=45,unsplay=0.9,planted=1)   # forearm rolled a little toward thumb up
        if side:
            hd,hn=p['arms']['L']['hand']; p['arms']['L']['hand']=(Matrix.Rotation(math.radians(SP_YAW),3,V(hn).normalized())@V(hd),V(hn))     # top hand turns with the forearm as the trunk bends
        ks.append(p)
    return ks
def plank_solve(P,p,g):
    """Rigidly move the posed body in the X-Z plane so the elbow and the lower foot sit on the floor."""
    for it in range(3):
        P.apply(p)
        e=P.head('lowerarm01.R'); a=P.head('foot.R')
        te,ta=0.048+g,0.045+g+0.02
        d=a-e; L=math.hypot(d.x,d.z); cur=math.atan2(d.z,d.x); want=math.asin(max(-1,min(1,(ta-te)/L)))
        if d.x<0: want=math.pi-want
        R=Ry(-math.degrees(want-cur))
        t=V((e.x,0,te))-R@e; t.y=0
        p2=xform(p,R,t)
        p2['arms']['R']=p['arms']['R']
        p=p2
    P.apply(p); return p
def plank_ref(P,p):
    P.apply(p); return dict(E=P.head('lowerarm01.R'),F=P.head('foot.R'))
def plank_pin(P,p,ref):
    """Feet and elbow stay fixed: the body pivots about the feet and the upper arm tilts to keep the elbow where it is."""
    E,F=ref['E'],ref['F']; Lu=P.L['R']['upper']
    def place(q,phi):
        P.apply(q); f0=P.head('foot.R'); R=Ry(phi); r=xform(q,R,F-R@f0); r['arms']['R']=dict(q['arms']['R'])
        P.apply(r); S=P.head('upperarm01.R'); return r,S
    f=lambda phi:(place(p,phi)[1]-E).length-Lu
    a,b=0.0,1.5; fa,fb=f(a),f(b)
    for it in range(7):
        if abs(fb-fa)<1e-7: break
        c=b-fb*(b-a)/(fb-fa); c=max(-25,min(25,c)); a,fa,b,fb=b,fb,c,f(c)
        if abs(fb)<0.0004: break
    r,S=place(p,b); r['arms']['R']['upper']=(E-S).normalized(); r['arms']['R']['fore']=V((0,-1,0))
    return r
# ---------------------------------------------------------------- pigeon
def pigeon(P,g):
    ks=[]
    for tilt,sp,nk,fold in ((44,-7,-18,0),(66,18,16,1)):
        hip=V((0,0,0.125+g))
        legs={'L':dict(thigh=(0.42,-0.9,-0.10),shin=(-0.92,0.38,0.02)),
              'R':dict(dir=(0.0,1,-0.075),pole=(0,0,-1),foot=(V((0,1,-0.06)),V((0,0,-1))))}
        if not fold:
            arms={sd:dict(wrist=(sg*0.25+0.03,-0.45,0.035+g),pole=(sg*0.3,1,0.2),hand=(V((0,-1,0)),V((0,0,-1))),clav=6,curl=0,unsplay=0.75,planted=1) for sd,sg in (('L',1),('R',-1))}
        else:
            arms={sd:dict(wrist=(sg*0.16,-0.90,0.035+g),pole=(sg*0.5,0,-1),hand=(V((0,-1,0)),V((0,0,-1))),clav=30,curl=0,unsplay=0.75,planted=1) for sd,sg in (('L',1),('R',-1))}
        ks.append(dict(hip=hip,rot=Rx(tilt),spine=(sp,0,0),neck=(nk,0,0),legs=legs,arms=arms))
    return ks
MOVES={
 'split_squat':dict(mus=('quads.L','glutes.L'),fn=split_squat,char='ana',cam=((0,0.0,0.80),2.0,72,5),cat='#FF2D8A'),
 'tibialis_raise':dict(mus=('tib',),fn=tib_raise,char='kai',cam=((0,-0.05,0.90),2.15,68,5),cat='#A6F20D',wall=True),
 'downward_dog':dict(step={'L':(0.3333,0.5833),'R':(0.5833,0.8333)},mus=('hams','calves','delts'),fn=down_dog,solve=dog_solve,char='ana_bare',cam=((0,-0.05,0.50),1.75,84,6),cat='#C9A8FF'),
 'side_plank':dict(mus=('obliques',),fn=side_plank,char='kai',cam=((-0.55,0,0.42),2.15,30,14),cat='#FF2D8A',solve=plank_solve,pin=plank_pin,pin_ref=plank_ref),
 'pigeon':dict(mus=('glutes.L','hipout.L'),fill=0.9,fn=pigeon,char='ana_bare',cam=((0,-0.12,0.42),2.25,76,9),cat='#C9A8FF'),
}
