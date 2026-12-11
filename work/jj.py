import json,sys
import joint_limits as JL
for m in sys.argv[1:]:
    J=json.load(open(f'joints_{m}.json')); ts=list(J); print(m,ts)
    for k in J[ts[0]]:
        if k[:3] in('mcp','pip','dip','thu'): continue
        vals=[J[t][k] for t in ts]; bad=[]
        lo,hi=JL.limits(k.split('.')[0] if False else k,m)[:2] if True else (0,0)
        for v in vals:
            if v is None: continue
            if v<lo-JL.TOL or v>hi+JL.TOL: bad.append(v)
        lock=k.startswith(('elbow_flex','knee_flex')) and any(v is not None and v<JL.LOCK for v in vals)
        if bad or lock or '-a' in sys.argv: print('   ',k,vals,(lo,hi),'LOCK' if lock else '')
