import json,sys
m=sys.argv[1]; J=json.load(open(f'joints_{m}.json'))
for k in sys.argv[2:]:
    for sd in (('.L','.R') if k+'.L' in J['0.0'] else ('',)): print(m,k+sd,[J[t][k+sd] for t in J])
