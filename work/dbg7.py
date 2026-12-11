import sys,os,json
sys.argv=sys.argv[:1]+sys.argv[1:]
import render_v8 as R
from render_v8 import *
import moves7,moves8
def setup(move):
    global body,rig
    mv=M.MOVES[move]; name=mv['char']; body,rig=S.load(name); S.muscle_attr(body,rig,mv['mus']); g=0.0 if name.endswith('bare') else 0.013
    gk=prep(name,body,rig); P=pose.Poser(rig); ST['wall']=False
    def meas(p):
        P.apply(p); setkeys(rig,move,gk,0.0); co=posed(body); gi_={g_.index:g_.name for g_ in body.vertex_groups}
        fs_={}
        for v in body.data.vertices:
            for g_ in v.groups:
                n_=gi_[g_.group]
                if g_.weight>0.3 and n_.startswith(('foot','toe')): fs_[v.index]=n_[-1]
        idx=[i for i in ST['bodyidx'] if i not in ST['armset'] and i not in fs_]
        j=min(idx,key=lambda i:co[i].z)
        return dict(body=co[j].z,at=tuple(round(x,3) for x in co[j]),footL=min(co[i].z for i,s_ in fs_.items() if s_=='L'),footR=min(co[i].z for i,s_ in fs_.items() if s_=='R'),
                    arm=min(co[i].z for i in ST['armset']))
    return mv,P,g,meas
if __name__=='__main__':
    mv,P,g,meas=setup(sys.argv[1])
    exec(open(sys.argv[2]).read())
