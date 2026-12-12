# ------------------------------------------------------------------ butterfly stretch (soles together, knees fall open, spine long)
BF=dict(ay=-0.38,az=0.06,x=0.04,lean=9.0)
@fast
def butterfly(P,g,e):
    lean=BF['lean']+4*e
    p=dict(hip=V((0,0,0.11+CAL.get('bf',0.0))),rot=Rx(lean),spine=(-3,0,0),neck=(-lean*0.7+1.5*e,0,2.0*math.sin(math.pi*e)),breath=1.0*e,legs={},arms=dummy_arms())
    for sd,sg in (('L',1),('R',-1)):
        p['legs'][sd]=dict(ankle=V((sg*BF['x'],BF['ay'],BF['az']+CAL.get('bf_foot'+sd,0.0))),pole=(sg,0,0.1),foot=(V((0,-1,0.45)),V((sg,0,0.3))))
    P.apply(p)
    for sd,sg in (('L',1),('R',-1)):
        A=P.head('foot.'+sd); T_=P.head('toe2-1.'+sd)
        p['arms'][sd]=dict(wrist=A+(T_-A)*0.45+V((sg*0.11,0.03,0.04)),pole=(sg,0.4,-0.2),hand=(V((-sg*0.1,-0.85,-0.45)),V((-sg,0,0))),clav=2,curl=100,unsplay=1.08,even=1,thumb=-0.6,contact=1)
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
    p['arms']['R']=dict(wrist=V((SR.x,SR.y-A*0.96,0.040)),pole=(0,0.3,1),hand=(V((0,-1,0)),V((0,0,-1))),clav=2,curl=12,unsplay=0.8,planted=1)
    p['arms']['L']=dict(wrist=V((SL.x+0.02,SL.y-0.30,0.035)),pole=(0,0.6,1),hand=(V((0.0,-1,0)),V((0,0,-1))),clav=2,curl=12,unsplay=0.8,planted=1)
    return p
def cal_clam(P,g,meas): M7.cal_knee('clam',clamshell)(P,g,meas)
