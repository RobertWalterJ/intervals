import moves8
p=mv['param'](P,g,0.0)
for b in (0.0,1.6,4.0):
    p['breath']=b; P.apply(p); co=posed(body); bi=[i for i in ST['bodyidx'] if i not in ST['armset']]
    ch=[co[i] for i in bi if 0.38<co[i].z<0.50]
    print('B',b,'chest front y',round(min(c.y for c in ch),4),'back y',round(max(c.y for c in ch),4),'width',round(max(c.x for c in ch)-min(c.x for c in ch),4),[round(x,3) for x in rig.pose.bones['spine02'].scale],[round(x,3) for x in rig.pose.bones['spine03'].scale],flush=True)
