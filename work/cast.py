# Builds the cast with MPFB2 and saves one .blend per character.
import bpy,sys,os,math
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
U='/root/.config/blender/5.0/extensions/.user/user_default/mpfb/data'
HERE=os.path.dirname(os.path.abspath(__file__))
CAST={
 'ana':dict(macro=dict(gender=0.0,age=0.5,muscle=0.72,weight=0.38,proportions=0.85,height=0.62,cupsize=0.92,firmness=0.58),
            race={'asian':0.25,'caucasian':0.25,'african':0.5},skin='young_african_female',
            hair='hair/ponytail01',brow='eyebrow006',eyes='brown',
            targets={'torso/measure-waist-circ-decr':0.55,'torso/torso-vshape-incr':0.2,'stomach/stomach-tone-incr':0.5,'neck/measure-neck-height-incr':0.45,
                     'neck/measure-neck-circ-decr':0.25,'torso/measure-shoulder-dist-incr':0.2,'arms/l-upperarm-shoulder-muscle-incr':0.45,'arms/r-upperarm-shoulder-muscle-incr':0.45,
                     'arms/l-upperarm-muscle-incr':0.3,'arms/r-upperarm-muscle-incr':0.3,'torso/torso-muscle-dorsi-incr':0.15},
            clothes=[],shoes='clothes/shoes05'),
 'kai':dict(macro=dict(gender=1.0,age=0.5,muscle=0.78,weight=0.42,proportions=0.85,height=0.6,cupsize=0.5,firmness=0.5),
            race={'asian':0.6,'caucasian':0.4,'african':0.0},skin='young_asian_male',
            hair='hair/short04',brow='eyebrow001',eyes='brown',
            targets={'torso/measure-shoulder-dist-incr':0.35,'torso/torso-vshape-incr':0.45,'torso/measure-waist-circ-decr':0.35,'torso/torso-muscle-pectoral-incr':0.55,
                     'torso/torso-muscle-dorsi-incr':0.3,'stomach/stomach-tone-incr':0.5,'neck/measure-neck-height-incr':0.4,
                     'arms/l-upperarm-shoulder-muscle-incr':0.4,'arms/r-upperarm-shoulder-muscle-incr':0.4,'arms/l-upperarm-muscle-incr':0.3,'arms/r-upperarm-muscle-incr':0.3},
            clothes=[],shoes='clothes/shoes05'),
 'kai6':dict(macro=dict(gender=1.0,age=0.5,muscle=0.90,weight=0.46,proportions=0.85,height=0.6,cupsize=0.5,firmness=0.5),
            race={'asian':0.6,'caucasian':0.4,'african':0.0},skin='young_asian_male',
            hair='hair/short04',brow='eyebrow001',eyes='brown',
            targets={'torso/measure-shoulder-dist-incr':0.45,'torso/torso-vshape-incr':0.45,'torso/measure-waist-circ-decr':0.35,'torso/torso-muscle-pectoral-incr':0.75,
                     'torso/torso-muscle-dorsi-incr':0.3,'stomach/stomach-tone-incr':0.5,'neck/measure-neck-height-incr':0.4,
                     'arms/l-upperarm-shoulder-muscle-incr':0.95,'arms/r-upperarm-shoulder-muscle-incr':0.95,'arms/l-upperarm-muscle-incr':0.85,'arms/r-upperarm-muscle-incr':0.85,'arms/measure-upperarm-circ-incr':0.35,'arms/l-lowerarm-muscle-incr':0.35,'arms/r-lowerarm-muscle-incr':0.35,'torso/measure-bust-circ-incr':0.15},
            clothes=[],shoes='clothes/shoes05'),
}
def mh(p): 
    n=p.split('/')[-1]; return f'{U}/{p}/{n}.mhclo'
def build(name,shoes=True):
    c=CAST[name]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    m=TargetService.get_default_macro_info_dict(); m.update(c['macro']); m['race']=c['race']
    b=HumanService.create_human(scale=0.1,macro_detail_dict=m,feet_on_ground=True)
    TD=os.path.dirname(os.path.dirname(TargetService.__module__ and __import__('bl_ext.user_default.mpfb',fromlist=['x']).__file__))
    for t,v in c.get('targets',{}).items():
        TargetService.load_target(b,'/root/.config/blender/5.0/extensions/user_default/mpfb/data/targets/'+t+'.target.gz',weight=v,name=t.split('/')[-1])
    b.name=name
    HumanService.set_character_skin(f"{U}/skins/{c['skin']}/{c['skin']}.mhmat",b,skin_type='ENHANCED_SSS')
    rig=HumanService.add_builtin_rig(b,'default'); rig.name=name+'.rig'
    def add(path,kind,**k):
        o=HumanService.add_mhclo_asset(path,b,asset_type=kind,**k); 
        return o
    add(f'{U}/eyes/high-poly/high-poly.mhclo','Eyes')
    add(f"{U}/eyebrows/{c['brow']}/{c['brow']}.mhclo",'Eyebrows')
    add(f'{U}/eyelashes/eyelashes01/eyelashes01.mhclo','Eyelashes')
    add(mh(c['hair']),'Hair')
    for cl in c['clothes']: add(mh(cl),'Clothes')
    if shoes and c.get('shoes'): add(mh(c['shoes']),'Clothes')
    return b,rig
if __name__=='__main__':
    for n in sys.argv[1:]:
        for shoes in (True,False):
            b,rig=build(n,shoes)
            print(n,[(o.name,o.type,[m.type for m in o.modifiers],[s.material.name for s in o.material_slots if s.material]) for o in bpy.data.objects])
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=f"{HERE}/{n}{'' if shoes else '_bare'}.blend")
