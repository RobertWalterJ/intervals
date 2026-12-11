for e_ in (0.5,):
    p=mv['param'](P,g,e_); lg={}; fix_hands(P,body,rig,move,gk,p,e_,lg); print('B',e_,lg['L'],flush=True)
    for bn in ('wrist.L','finger3-1.L','finger3-3.L','finger1-1.L','finger1-3.L'): print('B',bn,[round(x,3) for x in P.head(bn)],flush=True)
