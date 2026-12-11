# Limit-fix re-renders: same recipe and encode as before, read from rawfix (13 frames from render_v8.py, loop box framed at 86%).
import sys,os,json
os.environ['RAWA']='rawfix'
import treat_b1 as B1
import treat_b2 as B
B.PFX='fix'
if __name__=='__main__':
    for m in sys.argv[1:]: B.one(m)
