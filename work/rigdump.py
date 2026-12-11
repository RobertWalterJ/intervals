import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import studio as S,pose
for n in ('ana_bare','ana','kai_v6','kai_v6_bare'):
    body,rig=S.load(n); P=pose.Poser(rig)
    print(n,{k:round(v,3) for k,v in P.L['L'].items()})
    for b in ('spine05','upperleg01.L','lowerleg01.L','foot.L','toe2-1.L','upperarm01.L','lowerarm01.L','wrist.L','neck01','head','spine01','root'):
        print('  ',b,[round(x,3) for x in P.h(b)])
