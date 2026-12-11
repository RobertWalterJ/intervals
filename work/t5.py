import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio as S,render as R,pose
from pose import Rx
name=sys.argv[1]
body,rig=S.load(name); co,vals,isb=S.muscle_attr(body,rig,('tib',)); R.dress(name,body,rig,'#FF2D8A')
sc=S.scene('light',400,32); S.camera((0,-0.05,1.56 if name=='ana' else 1.63),0.5,35,2)
P=pose.Poser(rig)
for a in (0,10,-10):
    for pb in rig.pose.bones: pb.matrix_basis.identity()
    P.G={}
    for sd in 'LR': P.setR('orbicularis03.'+sd,Rx(a))
    sc.render.filepath=f'{S.HERE}/t5_{name}_{a}.png'; bpy.ops.render.render(write_still=True)
