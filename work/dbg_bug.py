import moves8 as M8
n=M8.BUG['n']
def ang(a,b,c): return round(math.degrees((a-b).angle(c-b)),1)
for i in range(0,n,6):
    p=mv['param'](P,g,i/n); m=meas(p); o=[]
    for q in ('lower','pelv','upper','arm','footL'): o.append((q,round(m[q]*1000,1)))
    print('E',i,o,'knee',ang(P.head('upperleg01.L'),P.head('lowerleg01.L'),P.head('foot.L')),'elbow',ang(P.head('upperarm01.R'),P.head('lowerarm01.R'),P.head('wrist.R')),'kneeR',ang(P.head('upperleg01.R'),P.head('lowerleg01.R'),P.head('foot.R')),'elbowL',ang(P.head('upperarm01.L'),P.head('lowerarm01.L'),P.head('wrist.L')),flush=True)
