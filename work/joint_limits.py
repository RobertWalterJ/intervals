"""Joint range-of-motion table for the MPFB2 rig, the measuring function, and the clamp used by the spring pass.

ROM holds standard clinical ranges in degrees (AAOS / Norkin and White style values). Every angle is anatomical, measured from
the posed skeleton itself (not from the rest pose, except ankle, toes and wrist, whose neutral is the rest pose):
  measure(rig)        -> {joint: degrees} for the current pose (needs Blender)
  check(angles)       -> list of (joint, value, lo, hi) outside the table
  clamp(name, value)  -> value held inside the table
  spring_limits(name, margin=0) -> dict(lo=, hi=) to hand to spring_pass.spring_pass
Rule for new renders: every driven joint is clamped to this table, through the spring pass.
"""
import math
# joint: (lo, hi, bones, note). Flexion positive, extension negative, unless the name says otherwise.
ROM={
 'elbow_flex':      (0,145,'upperarm01/02, lowerarm01','0 = straight; never hyperextended'),
 'forearm_rot':     (0,80,'lowerarm01/02, wrist','pronation or supination from neutral (thumb up), 80 each way'),
 'wrist_flex':      (-65,75,'wrist','flexion 75, extension 65'),
 'wrist_dev':       (-20,30,'wrist','ulnar 30 (+), radial 20 (-)'),
 'shoulder_elev':   (0,175,'clavicle, shoulder01, upperarm01','flexion or abduction, arm from the side of the trunk'),
 'shoulder_ext':    (0,60,'upperarm01','arm behind the trunk'),
 'clavicle':        (0,30,'clavicle','elevation or protraction from rest'),
 'hip_flex':        (0,125,'upperleg01/02','thigh from the pelvis, forward'),
 'hip_ext':         (0,30,'upperleg01/02','thigh behind the pelvis'),
 'hip_abd':         (-30,45,'upperleg01/02','abduction 45 (+), adduction 30 (-); read only below 60 of flexion'),
 'knee_flex':       (0,140,'lowerleg01/02','0 = straight; never hyperextended'),
 'ankle_dorsi':     (-50,20,'foot','dorsiflexion 20 (+), plantarflexion 50 (-)'),
 'toe_ext':         (-40,70,'toe*-1','extension at the ball of the foot 70, flexion 40'),
 'neck_flex':       (-45,45,'neck01-03, head','flexion 45 (+), extension 45 (-)'),
 'neck_side':       (-45,45,'neck01-03, head','side bend'),
 'neck_rot':        (-70,70,'neck01-03, head','rotation'),
 'spine_flex':      (-45,90,'spine05-01','thoracolumbar: flexion 90 (+), extension 45 (-)'),
 'spine_side':      (-40,40,'spine05-01','side bend'),
 'spine_rot':       (-45,45,'spine05-01','rotation'),
 'mcp':             (0,90,'finger2..5-1','knuckle'),
 'pip':             (0,100,'finger2..5-2','middle finger joint'),
 'dip':             (0,80,'finger2..5-3','end finger joint'),
 'thumb_mcp':       (0,60,'finger1-2','thumb knuckle'),
 'thumb_ip':        (0,80,'finger1-3','thumb end joint'),
}
# each spine and neck segment takes its share of the totals (the weights the poser spreads a bend with)
SPINE_SHARE={'spine05':.15,'spine04':.2,'spine03':.25,'spine02':.2,'spine01':.2}; NECK_SHARE={'neck01':.25,'neck02':.25,'neck03':.2,'head':.3}
LOCK=5.0      # knee and elbow: closer than this to dead straight counts as locked
TOL=2.0       # measuring slack before a value counts as over the limit (fingers: 5)
# Widened rows for loaded and weight-bearing joints. Each is tagged and applies only where MOVE_CTX names it for a move and joint.
CONTEXT={
 'wrist_loaded':     ('wrist_flex',-95,75,'hand flat and bearing weight: extension to 95'),
 'ankle_loaded':     ('ankle_dorsi',-50,45,'foot loaded (squat, lunge, plank, down dog): dorsiflexion to 45'),
 'foot_top_floor':   ('ankle_dorsi',-70,20,'top of the foot resting on the floor: plantarflexion to 70'),
 'hip_deep_stretch': ('hip_flex',0,145,'deep passive stretch: hip flexion to 145'),
 'hip_deep_squat':   ('hip_flex',0,130,'deep squat: hip flexion to 130'),
 'hip_back_leg':     ('hip_ext',0,45,'back leg of a lunge or warrior: hip extension to 45'),
 'hip_warrior2':     ('hip_abd',-30,55,'warrior 2 stance: hip abduction to 55'),
 'hip_cross_body':   ('hip_abd',-50,45,'passive cross-body adduction of the top leg in a lying twist: adduction to 50'),
}
_B=('L','R')
def _ctx(tag,sides=_B): return {CONTEXT[tag][0]+'.'+sd:tag for sd in sides}
MOVE_CTX={
 'bird_dog':      {**_ctx('wrist_loaded'),**_ctx('ankle_loaded')},
 'cat_cow':       {**_ctx('wrist_loaded'),**_ctx('ankle_loaded')},
 'downward_dog':  {**_ctx('wrist_loaded'),**_ctx('ankle_loaded')},
 'incline_pushup':{**_ctx('wrist_loaded'),**_ctx('ankle_loaded')},
 'plank':         {**_ctx('ankle_loaded')},
 'side_plank':    {**_ctx('wrist_loaded')},
 'half_split':    {**_ctx('wrist_loaded'),**_ctx('foot_top_floor','R'),**_ctx('hip_deep_stretch','L')},
 'pigeon':        {**_ctx('wrist_loaded'),**_ctx('foot_top_floor','R'),**_ctx('hip_deep_stretch','L'),**_ctx('hip_back_leg','R')},
 'low_lunge':     {**_ctx('foot_top_floor','R'),**_ctx('hip_back_leg','R'),**_ctx('ankle_loaded','L')},
 'ankle_rocker':  {**_ctx('ankle_loaded','L'),**_ctx('foot_top_floor','R')},
 'seated_breath': {**_ctx('foot_top_floor')},
 'squat_bw':      {**_ctx('ankle_loaded'),**_ctx('hip_deep_squat')},
 'chair_pose':    {**_ctx('ankle_loaded')},
 'split_squat':   {**_ctx('ankle_loaded')},
 'reverse_lunge': {**_ctx('ankle_loaded'),**_ctx('hip_back_leg','R')},
 'warrior_1':     {**_ctx('ankle_loaded'),**_ctx('hip_back_leg','R')},
 'warrior_2':     {**_ctx('ankle_loaded'),**_ctx('hip_warrior2')},
 'supine_twist':  {**_ctx('hip_cross_body','R')},
 'happy_baby':    {**_ctx('hip_deep_stretch')},
 # batch 3A
 'tempo_squat':   {**_ctx('ankle_loaded'),**_ctx('hip_deep_squat')},
 'pushup':        {**_ctx('wrist_loaded'),**_ctx('ankle_loaded')},
 'deep_squat_hold':{**_ctx('ankle_loaded')},
 'clamshell':     {**_ctx('wrist_loaded','L')},
 'cobra':         {**_ctx('wrist_loaded')},
}
def base(name): return name.split('.')[0].rstrip('2345') if name.startswith(('mcp','pip','dip')) else name.split('.')[0]
def limits(name,move=None):
    """(lo, hi) for a joint; with a move, the widened row applies where MOVE_CTX tags that joint for that move."""
    tag=MOVE_CTX.get(move,{}).get(name) if move else None
    return CONTEXT[tag][1:3] if tag else ROM[base(name)][:2]
def context(name,move): return MOVE_CTX.get(move,{}).get(name)
def clamp(name,v,move=None):
    lo,hi=limits(name,move); return min(max(v,lo),hi)
def spring_limits(name,margin=0.0,move=None):
    lo,hi=limits(name,move); return dict(lo=lo+margin,hi=hi-margin)
def check(angles,move=None):
    out=[]
    for k,v in angles.items():
        if v is None: continue
        lo,hi=limits(k,move); tol=5.0 if base(k) in('mcp','pip','dip','thumb_mcp','thumb_ip') else TOL
        if v<lo-tol or v>hi+tol: out.append((k,round(v,1),lo,hi))
    return out
def measure(rig):
    from mathutils import Vector as V
    W=rig.matrix_world; pb=rig.pose.bones; B=rig.data.bones
    H=lambda n:W@pb[n].head; Tl=lambda n:W@pb[n].tail
    h0=lambda n:B[n].head_local.copy(); t0=lambda n:B[n].tail_local.copy()
    R=lambda n:(W.to_3x3()@pb[n].matrix.to_3x3()@B[n].matrix_local.to_3x3().inverted())
    deg=math.degrees
    def ang(a,b):
        a=a.normalized(); b=b.normalized(); return deg(math.acos(max(-1.0,min(1.0,a.dot(b)))))
    def sang(a,b,k): return deg(math.atan2(a.cross(b).dot(k),a.dot(b)))
    o={}
    Rp=R('root'); Rc=R('spine01'); Rh=R('head')
    e=(Rp.inverted()@Rc).to_euler('XYZ'); o['spine_flex']=deg(e.x); o['spine_side']=deg(e.y); o['spine_rot']=deg(e.z)
    e=(Rc.inverted()@Rh).to_euler('XYZ'); o['neck_flex']=deg(e.x); o['neck_side']=deg(e.y); o['neck_rot']=deg(e.z)
    for sd,sg in (('L',1),('R',-1)):
        s=lambda n:n+'.'+sd
        # ---- arm
        Sh,El,Wr=H(s('upperarm01')),H(s('lowerarm01')),H(s('wrist')); u=(El-Sh).normalized(); f=(Wr-El).normalized()
        down=-(Rc@V((0,0,1))); fwd=-(Rc@V((0,1,0)))
        o[s('shoulder_elev')]=ang(u,down); o[s('shoulder_ext')]=deg(math.asin(max(0.0,min(1.0,-u.dot(fwd))))) if ang(u,down)<100 else 0.0
        o[s('clavicle')]=ang(Tl(s('clavicle'))-H(s('clavicle')),Rc@(t0(s('clavicle'))-h0(s('clavicle'))))
        o[s('elbow_flex')]=ang(u,f)
        def hand(get):
            w=get(s('wrist')); hd=(get(s('finger3-1'))-w).normalized(); n=(get(s('finger2-1'))-w).cross(get(s('finger5-1'))-w).normalized()
            return w,hd,n,(get(s('finger5-1'))-get(s('finger2-1'))).normalized()
        w_,hd0,n0,p0=hand(h0); flip=-1.0 if n0.z>0 else 1.0; n0=n0*flip
        w_,hd,n,pk=hand(H); n=n*flip
        def wrist(fv,hd,n,pk):
            r=n.cross(hd).normalized(); r=r if r.dot(pk)>0 else -r
            return deg(math.atan2(-fv.dot(n),fv.dot(hd))),deg(math.asin(max(-1.0,min(1.0,-fv.dot(r)))))      # deviation as the out-of-plane angle: stable at 90 of flexion
        f0=(h0(s('wrist'))-h0(s('lowerarm01'))).normalized(); a0=wrist(f0,hd0,n0,p0); a1=wrist(f,hd,n,pk)
        o[s('wrist_flex')]=a1[0]-a0[0]; o[s('wrist_dev')]=a1[1]-a0[1]
        if ang(u,f)>20:
            # pronation from the line across the knuckles (index to little finger), which stays square to the forearm however far the wrist bends;
            # the palm normal lines up with the forearm at 90 of wrist extension and gave inflated readings there
            ax=u.cross(f).normalized()*sg; npj=(pk-f*pk.dot(f)); r0=f.cross(ax)*sg
            th=deg(math.atan2(npj.dot(r0),npj.dot(ax)))
            if th<-90: th+=360.0
            o[s('forearm_rot')]=abs(th-90.0) if npj.length>0.3 else None      # 0 neutral (thumb up), 90 palm down or palm up, unfolded past 90
        else: o[s('forearm_rot')]=None
        k=hd.cross(n).normalized()
        for fi in (2,3,4,5):
            m=(Tl(s(f'metacarpal{fi-1}'))-H(s(f'metacarpal{fi-1}'))); d=[Tl(s(f'finger{fi}-{j}'))-H(s(f'finger{fi}-{j}')) for j in (1,2,3)]
            o[s(f'mcp{fi}')]=sang(m,d[0],k); o[s(f'pip{fi}')]=sang(d[0],d[1],k); o[s(f'dip{fi}')]=sang(d[1],d[2],k)
        d=[Tl(s(f'finger1-{j}'))-H(s(f'finger1-{j}')) for j in (1,2,3)]; o[s('thumb_mcp')]=ang(d[0],d[1]); o[s('thumb_ip')]=ang(d[1],d[2])
        # ---- leg
        Hp,Kn,An=H(s('upperleg01')),H(s('lowerleg01')),H(s('foot')); t=(Kn-Hp).normalized(); sh=(An-Kn).normalized()
        down=-(Rp@V((0,0,1))); fwd=-(Rp@V((0,1,0))); lat=(Rp@V((1,0,0)))*sg; el=ang(t,down)
        if t.dot(fwd)>=0 or abs(t.dot(lat))>abs(t.dot(fwd)): o[s('hip_flex')]=el if t.dot(fwd)>=0 else 0.0; o[s('hip_ext')]=0.0
        else: o[s('hip_flex')]=0.0; o[s('hip_ext')]=deg(math.asin(max(0.0,min(1.0,-t.dot(fwd)))))
        o[s('hip_abd')]=deg(math.asin(max(-1.0,min(1.0,t.dot(lat))))) if el<60 else None
        o[s('knee_flex')]=ang(t,sh)
        ft=(H(s('toe2-1'))-An).normalized(); a_rest=ang(h0(s('foot'))-h0(s('lowerleg01')),h0(s('toe2-1'))-h0(s('foot')))
        o[s('ankle_dorsi')]=a_rest-ang(sh,ft) if False else ang(sh,ft)-a_rest
        td=(Tl(s('toe2-1'))-H(s('toe2-1'))); td0=t0(s('toe2-1'))-h0(s('toe2-1')); ft0=h0(s('toe2-1'))-h0(s('foot'))
        o[s('toe_ext')]=ang(ft,td)-ang(ft0,td0)       # bend at the ball of the foot away from its rest angle (extension in every move here)
    return {k:(None if v is None else round(v,2)) for k,v in o.items()}
# batch 3B (tagged widened rows, per move and joint)
MOVE_CTX.update({
 'sit_to_stand':  {**_ctx('ankle_loaded')},
 'chair_dip':     {**_ctx('wrist_loaded')},
 'fire_hydrant':  {**_ctx('wrist_loaded'),**_ctx('ankle_loaded')},
 'mountain_climber':{**_ctx('wrist_loaded')},
 'squat_jump':    {**_ctx('ankle_loaded')},
})
# batches 3C to 3E
MOVE_CTX.update({
 'skater_hop':      {**_ctx('ankle_loaded')},
 'split_jump':      {**_ctx('ankle_loaded'),**_ctx('hip_back_leg')},
 'atg_split_squat': {**_ctx('ankle_loaded'),**_ctx('hip_back_leg'),**_ctx('hip_deep_squat',('L',))},
 'patrick_step':    {**_ctx('ankle_loaded')},
 'heel_squat':      {**_ctx('ankle_loaded'),**_ctx('hip_deep_squat')},
 'nordic_curl':     {**_ctx('foot_top_floor')},
 'sissy_squat':     {**_ctx('ankle_loaded')},
 'deep_lunge_hold': {**_ctx('ankle_loaded',('L',)),**_ctx('foot_top_floor',('R',)),**_ctx('hip_back_leg'),**_ctx('hip_deep_squat',('L',))},
 'cossack_squat':   {**_ctx('ankle_loaded'),**_ctx('hip_deep_squat')},
 'couch_stretch':   {**_ctx('ankle_loaded',('L',)),**_ctx('foot_top_floor',('R',)),**_ctx('hip_back_leg',('R',))},
 'worlds_greatest': {**_ctx('ankle_loaded',('L',)),**_ctx('foot_top_floor',('R',)),**_ctx('hip_back_leg',('R',)),**_ctx('hip_deep_stretch',('L',)),**_ctx('wrist_loaded')},
 'hip_9090':        {**_ctx('wrist_loaded')},
 'malasana':        {**_ctx('ankle_loaded'),**_ctx('hip_deep_squat')},
 'kneeling_shin':   {**_ctx('foot_top_floor')},
 'soleus_stretch':  {**_ctx('ankle_loaded')},
 'lat_wall':        {**_ctx('wrist_loaded')},
 'sun_salute_a':    {**_ctx('hip_deep_stretch'),**_ctx('wrist_loaded')},
})
