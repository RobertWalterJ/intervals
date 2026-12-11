for k in range(11):
    m=meas(mv['param'](P,g,k/10)); o={}
    for q in ('lower','pelv','upper','arm','body','footL','footR','handL','handR'): o[q]=round(m[q]*1000,1)
    print('E',k/10,o,flush=True)
