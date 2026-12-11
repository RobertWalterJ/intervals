mv['calib'](P,g,meas)
for e in (0,0.25,0.5,0.75,1):
    p=mv['param'](P,g,e); m=meas(p); H=P.head('upperleg01.L'); K=P.head('lowerleg01.L'); A=P.head('foot.L'); S=P.head('upperarm01.L')
    import math
    ka=math.degrees((H-K).angle(A-K))
    print('E',e,{k:(round(v*1000,1) if isinstance(v,float) else v) for k,v in m.items()},'knee',round(K.z*1000),'hip',round(H.z*1000),'sh',round(S.z*1000),round(S.y*1000),'kneeang',round(ka,1),flush=True)
