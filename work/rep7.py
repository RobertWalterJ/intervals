import json,sys
for m in sys.argv[1:]:
    try: d=json.load(open(f'motion_{m}.json'))
    except Exception as e: print(m,'missing'); continue
    ts=sorted(d,key=float)
    def dr(bn): 
        ps=[d[t][bn] for t in ts]; return round(1000*max(max(p[i] for p in ps)-min(p[i] for p in ps) for i in range(3)),1)
    def rng(k,s=1): v=[d[t][k]*s for t in ts]; return f'{min(v):.1f}..{max(v):.1f}'
    def se(k,s=1000): return f'{d[ts[0]][k]*s:.1f}/{d[ts[-1]][k]*s:.1f}'
    print(m,'| drift mm toeL',dr('toe2-1.L'),'toeR',dr('toe2-1.R'),'ankL',dr('foot.L'),'ankR',dr('foot.R'),'wrL',dr('wrist.L'),'wrR',dr('wrist.R'),'kneeL',dr('lowerleg01.L'),'kneeR',dr('lowerleg01.R'))
    print('   knee L',rng('kneeang.L'),'R',rng('kneeang.R'),'elbow L',rng('elbow.L'),'R',rng('elbow.R'))
    print('   mm bodymin',rng('bodymin',1000),'handL',rng('handmin.L',1000),'handR',rng('handmin.R',1000),'heelL',rng('heelback.L',1000),'heelR',rng('heelback.R',1000),'toeL',rng('toemin.L',1000),'toeR',rng('toemin.R',1000))
