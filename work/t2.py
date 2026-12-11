import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio as S
name,setting=sys.argv[1],sys.argv[2]
body,rig=S.load(name)
J=S.joints(rig)
if name.startswith('kai'):
    hip=J['upperleg01.L'][0].z; knee=J['lowerleg01.L'][0].z
    waist=hip+0.11; hem=hip-(hip-knee)*0.45
    S.shell(body,rig,'shorts',('pelvis','upperleg','spine05','spine04','root'),[((0,0,waist),(0,0,1)),((0,0,hem),(0,0,-1))],S.fabric('shorts','#16181B'))
    sh=J['upperarm01.L'][0]; nk=J['neck01'][0]
    pl=[((0,0,waist-0.03),(0,0,-1)),((0,nk.y-0.02,nk.z-0.05),(0,-0.75,1))]
    for s in (1,-1): pl.append(((s*(abs(sh.x)-0.045),0,sh.z),(s*1,0,-0.25)))
    S.shell(body,rig,'tank',('spine','breast','clavicle','shoulder','upperarm01','neck'),pl,S.fabric('tank','#FF2D8A'),offset=0.006)
else:
    S.recolor(bpy.data.objects['ana.female_sportsuit01'],'#1A1B1E',0.7)
sc=S.scene(setting,500,40)
import time;t=time.time()
for i,(az,nm) in enumerate(((25,'a'),(90,'b'),(160,'c'))):
    S.camera((0,0,0.92),2.1,az,6)
    sc.render.filepath=f'{S.HERE}/t2_{name}_{setting}_{nm}.png'; bpy.ops.render.render(write_still=True)
print('time',time.time()-t)
