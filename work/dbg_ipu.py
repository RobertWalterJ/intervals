import joint_limits as JL, moves7 as M7x
for px,py,pz in ((0.45,0.75,-0.45),(0.2,0.9,-0.45),(0.0,1.0,-0.3),(0.8,0.5,-0.3),(1.0,0.2,-0.2)):
    for yaw in (0.08,-0.30,-0.6):
        M7x.FIX['ipu_px']=px; M7x.FIX['ipu_py']=py; M7x.FIX['ipu_pz']=pz; M7x.FIX['ipu_yaw']=yaw; row=[]
        for e in (0.25,0.5,0.75,1.0):
            p=mv['param'](P,g,e); P.apply(p); bpy.context.view_layer.update(); o=JL.measure(rig)
            row.append((o['forearm_rot.L'],o['wrist_dev.L'],o['wrist_flex.L'],o['elbow_flex.L'],o['shoulder_elev.L']))
        print('IPU pole',px,py,pz,'yaw',yaw,'rot/dev/flex/elbow/elev',row,flush=True)
