import joint_limits as JL, moves8 as M8, math
for e in (0.25,0.5,0.75,1.0):
    p=mv['param'](P,g,e); P.apply(p); bpy.context.view_layer.update()
    W=rig.matrix_world; pb=rig.pose.bones; B=rig.data.bones
    Rp=(W.to_3x3()@pb['root'].matrix.to_3x3()@B['root'].matrix_local.to_3x3().inverted())
    o=JL.measure(rig); r=[]
    for sd,sg in (('L',1),('R',-1)):
        t=((W@pb['lowerleg01.'+sd].head)-(W@pb['upperleg01.'+sd].head)).normalized(); lat=(Rp@V((1,0,0)))*sg
        r.append(round(math.degrees(math.asin(t.dot(lat))),1))
    kL=W@pb['lowerleg01.L'].head; kR=W@pb['lowerleg01.R'].head; aL=W@pb['foot.L'].head; aR=W@pb['foot.R'].head; sR=W@pb['upperarm01.R'].head
    print('TWIST e',e,'abd L,R',r,'spine_rot',o['spine_rot'],'hipflex',o['hip_flex.L'],o['hip_flex.R'],'knee',o['knee_flex.L'],o['knee_flex.R'],'kneeL z',round(kL.z,3),'kneeR',round(kR.z,3),'ankL z',round(aL.z,3),'ankR z',round(aR.z,3),'shR z',round(sR.z,3),'elbow',o['elbow_flex.L'],o['elbow_flex.R'],flush=True)
