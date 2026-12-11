import json,sys
T='0,0.0833,0.1667,0.25,0.3333,0.4167,0.5,0.5833,0.6667,0.75,0.8333,0.9167,1'
for m in sys.argv[1:]:
    d=json.load(open(f'motion_{m}.json')); ts=sorted(d,key=float); print('==',m)
    def drift(bn):
        ps=[d[t][bn] for t in ts]; return [round(max(p[i] for p in ps)-min(p[i] for p in ps),3) for i in range(3)]
    for bn in ('toe2-1.L','toe2-1.R','foot.L','foot.R','wrist.L','wrist.R','lowerarm01.R','spine05','head','lowerleg01.L','lowerleg01.R'): print(f'  drift {bn:13s}',drift(bn))
    for k in ('heelback.L','heelback.R','toemin.L','toemin.R','bodymin','kneeang.L','kneeang.R','elbow.L','elbow.R'): print('  ',k,[d[t][k] for t in ts])
    print('   kneeZ.L',[d[t]['lowerleg01.L'][2] for t in ts]); print('   hip',[d[t]['spine05'] for t in (ts[0],ts[len(ts)//2],ts[-1])])
