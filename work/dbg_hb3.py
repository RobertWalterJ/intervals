import joint_limits as JL
p=mv['param'](P,g,0.0); lg={}; fix_hands(P,body,rig,move,gk,p,0.0,lg); print('B',lg,flush=True)
bpy.context.view_layer.update(); a=JL.measure(rig); o=[]
for k_ in ('spine_flex','neck_flex','neck_rot','shoulder_elev.L','elbow_flex.L','forearm_rot.L','wrist_flex.L','wrist_dev.L','hip_flex.L','knee_flex.L','ankle_dorsi.L','mcp2.L','pip2.L','mcp5.L','pip5.L','thumb_mcp.L','clavicle.L'): o.append((k_,a[k_]))
print('B',o,flush=True); print('B over',JL.check(a),flush=True)
for bn in ('upperarm01.L','lowerarm01.L','wrist.L','lowerleg01.L','foot.L','head','upperleg01.L'): print('B',bn,[round(x,3) for x in P.head(bn)],flush=True)
m=meas(p); o=[]
for q in ('lower','pelv','upper','arm'): o.append((q,round(m[q]*1000,1)))
print('B',o,flush=True)
