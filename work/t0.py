import bpy
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.targetservice import TargetService
print(TargetService.get_default_macro_info_dict())
