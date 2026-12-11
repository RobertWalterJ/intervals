import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio as S,pose,moves3d as M
body,rig=S.load('kai'); P=pose.Poser(rig); ks=M.side_plank(P,0.013); k=M.plank_solve(P,ks[1],0.013)
for b in ('upperarm01.R','lowerarm01.R','wrist.R','foot.R','foot.L','head','neck01','spine05','upperarm01.L'): print(b,[round(x,3) for x in P.head(b)])
print(k['arms']['R'], P.L['R'])
