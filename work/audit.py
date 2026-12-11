# Joint audit of the shipped moves against joint_limits.ROM. Reads joints_<move>.json (render_v8.py, tag j).
import json,glob,os,sys
import joint_limits as JL
HERE=os.path.dirname(os.path.abspath(__file__))
# straight limbs the pose itself asks for (weight-bearing or the stretch): reported, but marked as needed
NEEDS={('plank','knee'),('side_plank','knee'),('downward_dog','knee'),('downward_dog','elbow'),('half_split','knee.L'),('half_split','knee.R'),
       ('warrior_1','knee.R'),('warrior_2','knee.R'),('low_lunge','knee.R'),('cat_cow','elbow'),('bird_dog','elbow'),('bird_dog','knee'),('sl_calf_raise','knee'),('tibialis_raise','knee'),
       ('side_plank','elbow'),('incline_pushup','knee'),('reverse_lunge','knee'),('supine_twist','elbow'),('warrior_2','elbow'),('warrior_1','elbow')}
rows=[]; ok=[]
for f in sorted(glob.glob(f'{HERE}/joints_*.json')):
    m=os.path.basename(f)[7:-5]
    if m.endswith('_v2'): continue
    d=json.load(open(f)); ts=sorted(d,key=float); names=list(d[ts[0]]); n0=len(rows)
    for k in names:
        v=[(d[t][k],t) for t in ts if d[t].get(k) is not None]
        if not v: continue
        lo,hi=JL.limits(k,m); tag=JL.context(k,m); tol=5.0 if JL.base(k) in('mcp','pip','dip','thumb_mcp','thumb_ip') else JL.TOL
        mn=min(v); mx=max(v)
        if mx[0]>hi+tol: rows.append((m,k,'over',f'{mx[0]:.0f}',f'max {hi}'+(f' ({tag})' if tag else ''),f'{mx[0]-hi:+.0f}',','.join(t for x,t in v if x>hi+tol)))
        if mn[0]<lo-tol: rows.append((m,k,'under',f'{mn[0]:.0f}',f'min {lo}'+(f' ({tag})' if tag else ''),f'{mn[0]-lo:+.0f}',','.join(t for x,t in v if x<lo-tol)))
        if JL.base(k) in('knee_flex','elbow_flex') and mn[0]<JL.LOCK:
            j=k.split('_')[0]; sd=k.split('.')[1]; need=(m,j) in NEEDS or (m,j+'.'+sd) in NEEDS
            rows.append((m,k,'lock, pose needs it' if need else 'lock',f'{mn[0]:.1f}',f'under {JL.LOCK:.0f} from straight','',','.join(t for x,t in v if x<JL.LOCK)))
    if len(rows)==n0: ok.append(m)
json.dump(dict(rows=rows,clean=ok),open(f'{HERE}/audit_table.json','w'),indent=0)
w=[max(len(str(r[i])) for r in rows+[('move','joint','finding','value','limit','by','frames (t)')]) for i in range(7)]
for r in [('move','joint','finding','value','limit','by','frames (t)')]+rows: print('  '.join(str(x).ljust(w[i]) for i,x in enumerate(r)))
print('clean:',', '.join(ok)); print('moves audited:',len(glob.glob(f'{HERE}/joints_*.json'))-len(glob.glob(f'{HERE}/joints_*_v2.json')))
