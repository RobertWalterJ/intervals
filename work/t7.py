import bpy,inspect
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
for n in ('load_target','set_target_value','target_full_path','bulk_load_targets','get_shape_key_as_dict'):
    f=getattr(T,n,None)
    if f: print(n,inspect.signature(f)); print((f.__doc__ or '')[:300])
