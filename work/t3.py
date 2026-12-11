import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio as S
body,rig=S.load('ana')
for m in body.modifiers: print(m.type,m.name,getattr(m,'vertex_group',None),getattr(m,'invert_vertex_group',None))
print([g.name for g in body.vertex_groups if 'elete' in g.name or 'shoe' in g.name or 'sport' in g.name])
sh=bpy.data.objects['ana.shoes05']; zs=[v.co.z for v in sh.data.vertices]; print(min(zs),max(zs),sh.matrix_world)
J=S.joints(rig)
for k in ('foot.L','toe1-1.L','lowerleg01.L','upperleg01.L','spine05','spine01','neck01','head','upperarm01.L','lowerarm01.L','wrist.L','root','clavicle.L','shoulder01.L','upperleg02.L','lowerleg02.L','pelvis.L','spine03'): print(k,[round(x,3) for x in J[k][0]],[round(x,3) for x in J[k][1]], rig.data.bones[k].parent.name if rig.data.bones[k].parent else None)
