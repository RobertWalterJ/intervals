import bpy,sys,os,math
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
U='/root/.config/blender/5.0/extensions/.user/user_default/mpfb/data'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def make(gender,race,muscle=0.75,weight=0.42,x=0):
    m=TargetService.get_default_macro_info_dict()
    m.update(gender=gender,age=0.5,muscle=muscle,weight=weight,proportions=0.8,height=0.6,cupsize=0.4,firmness=0.7)
    m['race']=race
    b=HumanService.create_human(scale=0.1,macro_detail_dict=m,feet_on_ground=True)
    b.location.x=x
    return b
f=make(0.0,{'asian':0.2,'caucasian':0.2,'african':0.6},muscle=0.7,weight=0.4,x=-0.5)
mm=make(1.0,{'asian':0.5,'caucasian':0.5,'african':0.0},muscle=0.75,weight=0.45,x=0.5)
for b,g,sk in ((f,'female','young_african_female'),(mm,'male','young_asian_male')):
    print(b.name,b.dimensions[:],len(b.data.vertices),[k.name for k in (b.data.shape_keys.key_blocks if b.data.shape_keys else [])][:8])
    HumanService.set_character_skin(f'{U}/skins/{sk}/{sk}.mhmat',b,skin_type='ENHANCED_SSS')
    rig=HumanService.add_builtin_rig(b,'default')
    print(rig, len(rig.data.bones) if rig else None)
print([ (o.name,o.type,o.parent.name if o.parent else None) for o in bpy.data.objects])
print([m.type for m in f.modifiers],[vg.name for vg in f.vertex_groups][:400])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('t1.blend'))
