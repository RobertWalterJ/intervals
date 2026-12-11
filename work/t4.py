import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,studio as S,render as R
name=sys.argv[1]
body,rig=S.load(name); R.dress(name,body,rig,'#FF2D8A')
for s in body.material_slots[:1]:
    for n in s.material.node_tree.nodes: print(n.type,n.name,[ (i.name, i.default_value[:] if hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if not i.is_linked and hasattr(i,'default_value')][:40])
for vt,look,ex in (('AgX','AgX - Medium High Contrast',-0.6),('Standard','None',-0.9)):
    sc=S.scene('light',420,32); sc.view_settings.view_transform=vt; sc.view_settings.look=look; sc.view_settings.exposure=ex
    S.camera((0,0,1.55 if name=='ana' else 1.62),0.6,28,3)
    sc.render.filepath=f'{S.HERE}/t4_{name}_{vt}.png'; bpy.ops.render.render(write_still=True)
