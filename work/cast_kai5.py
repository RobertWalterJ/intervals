import cast,bpy
b,rig=cast.build('kai',True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=cast.HERE+'/kai_v5.blend')
