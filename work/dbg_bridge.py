mv['calib'](P,g,meas)
for e in (0,0.02,0.05,0.1,0.15,0.3,0.5,0.75,0.9,1):
    p=mv['param'](P,g,e); m=meas(p)
    print('E',e,{k:(round(v*1000,1) if isinstance(v,float) else v) for k,v in m.items()},flush=True)
