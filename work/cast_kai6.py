import cast,bpy
b,rig=cast.build('kai6',True); b.name='kai'; rig.name='kai.rig'
for o in bpy.data.objects:
    if o.name.startswith('kai6'): o.name='kai'+o.name[4:]
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=cast.HERE+'/kai_v6.blend')
print([o.name for o in bpy.data.objects])
